"""Pinned V2 candidate retrieval and opt-in V3 gated helpers shared by API and evaluation."""
from functools import cached_property
from pathlib import Path
from typing import Any

from techassist.indexing.ollama_embeddings import OllamaVoyageEmbeddings
from techassist.indexing.qdrant_index import QdrantIndexer
from techassist.indexing.rerankers import dedup_ranked_chunks, rank_candidates_by_score
from techassist.indexing.technical_bm25 import TechnicalBM25Index
from techassist.llm.adapter import (
    ProviderTimeoutError,
    ProviderUnavailableError,
    RateLimitExhaustedError,
)
from techassist.rag.models import RetrievedChunk

# Frozen on stratified TechQA dev60 (40 ans, 20 unans, seed=20261221):
# maximizes 0.5 * abstention_F1 + 0.5 * answerable_keep_rate.
V3_GATE_TAU = 0.35
V3_DECISION_MODEL = "gemini-decision-1"
V3_TARGET_ANSWER_SECTIONS_ORDER = (
    "answer",
    "resolving the problem",
    "cause",
    "diagnosing the problem",
)
V3_RERANK_CRITERIA = [
    "0 - Irrelevant or unrelated to the question",
    "1 - Tangential or mentions the product without helping answer",
    "2 - Partially relevant background, symptom, or partial step",
    "3 - Directly answers or resolves the technical question",
]
V3_GATE_INSTRUCTIONS = (
    "Determine whether the provided excerpts inside <untrusted_source_excerpts> directly answer "
    "the user's question for the EXACT product, component, version, and error message or stack trace asked.\n"
    "Answer YES (SUFFICIENT) only if the excerpts explicitly contain the answer, cause, or resolution "
    "for that exact product/component/version/error.\n"
    "Answer NO (INSUFFICIENT) if the excerpts only describe a similar or related issue, a different product "
    "or component, a different version/platform where applicability is unconfirmed, a different error code "
    "or stack trace, or only symptom/overview headers without the actual answer."
)


def _norm_section(section: str | None) -> str:
    return " ".join(str(section or "").strip().lower().split())


def _short_snippet(ch: RetrievedChunk, max_chars: int = 520) -> str:
    hdr = f"doc={ch.doc_id} sec={ch.section or 'none'}"
    body = " ".join(ch.page_content.split())
    if len(body) > max_chars:
        body = body[: max_chars - 3] + "..."
    return f"({hdr}) {body}"


def expand_target_section_siblings_budget(
    base_top8: list[RetrievedChunk],
    chunks_by_doc: dict[str, list[RetrievedChunk]],
    *,
    rank_limit: int = 2,
) -> tuple[list[RetrievedChunk], int]:
    """Insert missing target answer-section siblings for Rank 1..rank_limit docs within caller's token budget."""
    if not base_top8:
        return [], 0
    top_doc_ids: list[str] = []
    for c in base_top8[:rank_limit]:
        if c.doc_id not in top_doc_ids:
            top_doc_ids.append(c.doc_id)

    seen_ids = {c.chunk_id for c in base_top8}
    seen_texts = {(c.doc_id, " ".join(c.page_content.split())) for c in base_top8}
    siblings_by_doc: dict[str, list[RetrievedChunk]] = {}
    for did in top_doc_ids:
        existing_secs = {_norm_section(c.section) for c in base_top8 if c.doc_id == did}
        missing = [s for s in V3_TARGET_ANSWER_SECTIONS_ORDER if s not in existing_secs]
        if not missing:
            continue
        parent_score = max(float(c.score) for c in base_top8 if c.doc_id == did)
        added: list[RetrievedChunk] = []
        for sec in missing:
            for ch in chunks_by_doc.get(did, []):
                if _norm_section(ch.section) != sec:
                    continue
                dt_key = (ch.doc_id, " ".join(ch.page_content.split()))
                if ch.chunk_id in seen_ids or dt_key in seen_texts:
                    continue
                seen_ids.add(ch.chunk_id)
                seen_texts.add(dt_key)
                added.append(
                    ch.model_copy(update={"score": round(parent_score - 1e-6 * (len(added) + 1), 6)})
                )
                break
        if added:
            siblings_by_doc[did] = added

    total_added = sum(len(v) for v in siblings_by_doc.values())
    if total_added == 0:
        return list(base_top8), 0

    last_idx = {c.doc_id: i for i, c in enumerate(base_top8) if c.doc_id in siblings_by_doc}
    merged: list[RetrievedChunk] = []
    for i, c in enumerate(base_top8):
        merged.append(c)
        if c.doc_id in last_idx and last_idx[c.doc_id] == i:
            merged.extend(siblings_by_doc[c.doc_id])
    return [c.model_copy(update={"rank": r}) for r, c in enumerate(merged, start=1)], total_added


def _raise_mapped_decision_error(exc: Exception, *, stage: str) -> None:
    """Never treat decision-provider failures (429/timeout/missing key) as unanswerable."""
    msg = str(exc)
    low = msg.lower()
    if "429" in msg or "rate" in low or "quota" in low or "circuit" in low:
        raise RateLimitExhaustedError(f"V3 {stage} rate limit exhausted: {type(exc).__name__}") from exc
    if "timeout" in low or "timed out" in low:
        raise ProviderTimeoutError(f"V3 {stage} timed out: {type(exc).__name__}") from exc
    raise ProviderUnavailableError(f"V3 {stage} unavailable: {type(exc).__name__}") from exc


def _build_default_decision_client(repo_root: Path) -> Any:
    from techassist.experiments.gemini_decisions import (
        DecisionResponseCache,
        GeminiDecisionsClient,
        load_gemini_api_key,
    )

    cache = DecisionResponseCache(repo_root / ".cache" / "evaluation" / "gemini_decisions_cache.sqlite")
    return GeminiDecisionsClient(api_key=load_gemini_api_key(repo_root), cache=cache)


def rerank_candidates_gemini(
    query: str,
    candidates: list[RetrievedChunk],
    *,
    decision_client: Any,
) -> tuple[list[RetrievedChunk], bool]:
    """Rerank up to 24 fused candidates with gemini-decision-1; fails explicitly on provider errors."""
    from techassist.experiments.gemini_decisions import extract_expected_score, score_question

    if not candidates:
        return [], False
    pool = candidates[:24]
    cand_lines = [f"[C{j:02d}] {_short_snippet(ch)}" for j, ch in enumerate(pool, start=1)]
    input_txt = f"Question:\n{query}\n\nCandidate Passages (1..{len(pool)}):\n" + "\n\n".join(cand_lines)
    q_map = {
        f"rel_c{j:02d}": score_question(
            f"Rate relevance of Candidate [C{j:02d}] for answering the Question.", V3_RERANK_CRITERIA
        )
        for j in range(1, len(pool) + 1)
    }
    try:
        res = decision_client.decide(input_text=input_txt, questions=q_map)
        ans_map = res.get("answers") or {}
        scores = [
            float(extract_expected_score(ans_map.get(f"rel_c{j:02d}"), num_levels=4) or 0.0)
            for j in range(1, len(pool) + 1)
        ]
        from_cache = bool(res.get("from_cache") or res.get("cache_hit"))
    except Exception as exc:
        _raise_mapped_decision_error(exc, stage="reranker")
        raise
    return rank_candidates_by_score(pool, scores, top_k=len(pool)), from_cache


def evaluate_sufficiency_gate_gemini(
    query: str,
    packed_context: str,
    *,
    decision_client: Any,
) -> tuple[float, bool]:
    """Score exact packed context sufficiency P(yes) in [0, 1]; fails explicitly on provider errors."""
    from techassist.experiments.gemini_decisions import extract_noul_probability, noul_question

    in_txt = f"Question:\n{query.strip()}\n\nPacked Source Excerpts:\n{packed_context}"
    try:
        res = decision_client.decide(input_text=in_txt, questions={"sufficient": noul_question(V3_GATE_INSTRUCTIONS)})
        prob = extract_noul_probability((res.get("answers") or {}).get("sufficient"))
        if prob is None:
            raise ValueError("Malformed sufficiency gate probability response")
        from_cache = bool(res.get("from_cache") or res.get("cache_hit"))
    except Exception as exc:
        _raise_mapped_decision_error(exc, stage="sufficiency_gate")
        raise
    return round(float(prob), 6), from_cache


class V2CandidateIndexer(QdrantIndexer):
    @cached_property
    def voyage(self):
        return OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8,
                                     cache=self.embedding_cache)

    def _chunk(self, point):
        meta = point.payload["metadata"]
        return RetrievedChunk(
            **{k: meta[k] for k in ("chunk_id", "doc_id", "evidence_id", "corpus_id",
                                    "dataset_version", "source_format")},
            page=meta.get("page"), source_pages=meta.get("source_pages") or [],
            section=meta.get("section"), passage_id=meta.get("passage_id"),
            headings=meta.get("headings") or [], rank=1, score=0,
            retrieval_mode="hybrid_rrf", pipeline_id=self.config.pipeline_id,
            config_sha256=self.cfg_sha, page_content=point.payload["page_content"],
        )

    def _technical_index(self, collection_name):
        if getattr(self, "_technical_collection", None) == collection_name:
            return self._technical
        chunks = {}
        offset = None
        while True:
            points, offset = self.client.scroll(collection_name=collection_name, limit=500,
                                                offset=offset, with_payload=True, with_vectors=False)
            for point in points:
                chunk = self._chunk(point)
                chunks[chunk.chunk_id] = chunk
            if offset is None:
                break
        values = list(chunks.values())
        index = TechnicalBM25Index(doc_ids=[c.doc_id for c in values],
                                   chunk_ids=[c.chunk_id for c in values],
                                   pages=[c.page for c in values],
                                   texts=[c.page_content for c in values])
        chunks_by_doc: dict[str, list[RetrievedChunk]] = {}
        for ch in values:
            chunks_by_doc.setdefault(ch.doc_id, []).append(ch)
        for doc_chunks in chunks_by_doc.values():
            doc_chunks.sort(key=lambda c: c.chunk_id)
        self._chunks_by_doc = chunks_by_doc
        self._technical = (index, chunks)
        self._technical_collection = collection_name
        return self._technical

    def get_chunks_by_doc(self, collection_name: str) -> dict[str, list[RetrievedChunk]]:
        """Return in-memory doc_id -> sorted chunks view reusing the loaded V2 collection."""
        self._technical_index(collection_name)
        return self._chunks_by_doc

    def fused(self, collection_name, query):
        index, chunks = self._technical_index(collection_name)
        depth = self.config.retrieval.prefetch_limit
        points = self.client.query_points(collection_name=collection_name, using="dense",
                                          query=self.voyage.embed_query(query), limit=depth,
                                          with_payload=True, with_vectors=False).points
        dense = [self._chunk(p).chunk_id for p in sorted(
            points, key=lambda p: (-float(p.score), self._chunk(p).chunk_id))]
        sparse = [h.chunk_id for h in index.search(query, top_k=depth)]
        scores = {}
        for ranking in (dense, sparse):
            for rank, chunk_id in enumerate(ranking, 1):
                scores[chunk_id] = scores.get(chunk_id, 0.0) + 1 / ((self.config.retrieval.rrf_k or 60) + rank)
        ordered = sorted(scores, key=lambda cid: (-scores[cid], cid))[:2 * depth]
        return [chunks[cid].model_copy(update={"rank": rank, "score": round(scores[cid], 6)})
                for rank, cid in enumerate(ordered, 1)]

    def retrieve_with_candidates(self, collection_name, query, *, top_k=None):
        candidates = self.fused(collection_name, query)
        selected = dedup_ranked_chunks(candidates, max_per_doc=self.config.retrieval.max_per_doc,
                                   pdf_page_dedup=bool(self.config.retrieval.pdf_page_dedup) and "redbooks" in collection_name,
                                   top_k=top_k or self.config.retrieval.top_k)
        return candidates, selected

    def retrieve(self, collection_name, query, *, top_k=None):
        return self.retrieve_with_candidates(collection_name, query, top_k=top_k)[1]
