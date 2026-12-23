"""Opt-in Voyage 4 Large retrieval and unified cross-corpus knowledge-base search.

Uses the three isolated, verified Phase 24B collections without modifying any frozen
V0/V1/V1.2/V2/V3 configs or collection registries:
- techqa_wholedoc_v4large_1024d  (nvidia_techqa_rag_eval_corpus, max_per_doc=1, pdf_page_dedup=False)
- watsonx_v2_v4large_1024d       (ibm_watsonx_docs_qa_corpus,    max_per_doc=2, pdf_page_dedup=False)
- redbooks_v2_v4large_1024d      (ibm_redbooks_pdfs,             max_per_doc=2, pdf_page_dedup=True)
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv
from qdrant_client import QdrantClient

from techassist.indexing.embeddings import SQLiteEmbeddingCache, text_sha256
from techassist.indexing.rerankers import dedup_ranked_chunks
from techassist.indexing.technical_bm25 import TechnicalBM25Index
from techassist.llm.adapter import (
    ProviderTimeoutError,
    ProviderUnavailableError,
    RateLimitExhaustedError,
)
from techassist.rag.models import RetrievedChunk
from techassist.rag.v2_retrieval import _raise_mapped_decision_error

V4_LARGE_MODEL = "voyage-4-large"
V4_LARGE_DIM = 1024
V4_LARGE_QUERY_CACHE_KEY = "voyage-4-large::dim=1024::api::query"
V4_LARGE_ENDPOINT = "https://api.voyageai.com/v1/embeddings"

POST_GEN_VERIFIER_TAU = 0.50
POST_GEN_VERIFIER_SUBCHECKS = (
    "applicability_mismatch",
    "unconfirmed_diagnosis_or_compat",
    "missing_prerequisite",
    "bad_abstention_summary",
)
POST_GEN_VERIFIER_PROMPTS = {
    "applicability_mismatch": (
        "Audit the Candidate Answer strictly against the Question and Source Excerpts.\n"
        "Answer YES if the Candidate Answer extends a documented fix, APAR, limitation, procedure, or "
        "platform/OS/version guidance to a DIFFERENT product, OS, version, fix pack, timeout, or error "
        "scenario without explicit confirmation in the excerpts — OR attributes a failure to an APAR "
        "that is already included in the user's installed fix pack. Otherwise answer NO."
    ),
    "unconfirmed_diagnosis_or_compat": (
        "Audit the Candidate Answer strictly against the Question and Source Excerpts.\n"
        "Answer YES if the Candidate Answer presents a plausible or related cause as a confirmed root "
        "cause without exact matching evidence (e.g., mismatched stack trace, different error, or "
        "unverified table-level cause) — OR treats related APARs/partial lists as confirmation of "
        "formal/certified compatibility. Otherwise answer NO."
    ),
    "missing_prerequisite": (
        "Audit the Candidate Answer strictly against the Question and Source Excerpts.\n"
        "Answer YES if the Candidate Answer recommends a command, workaround, or configuration change "
        "while omitting a critical prerequisite or restriction explicitly stated in the cited source "
        "(e.g., must run as root, required prior step, specific version/OS/crash condition, or "
        "unsupported reload assertion). Otherwise answer NO."
    ),
    "bad_abstention_summary": (
        "Audit the Candidate Answer strictly against the Source Excerpts.\n"
        "Answer YES ONLY if the Candidate Answer starts with INSUFFICIENT_EVIDENCE AND subsequently "
        "includes unverified, misleading, or over-broad technical claims/characterizations about "
        "the excerpts. Otherwise answer NO."
    ),
    "has_unsupported_claim": (
        "Overall claim-level grounding audit: compare every technical claim, causal statement, "
        "version/platform scope, compatibility claim, APAR recommendation, and command prerequisite "
        "in the Candidate Answer against the Question and Source Excerpts.\n"
        "Note: merely adding caveats does NOT fix an answer if it still recommends an inapplicable "
        "fix/APAR or implies unconfirmed root cause/compatibility.\n"
        "Answer YES if ANY technical claim is unsupported, overgeneralized, or misapplied. "
        "Answer NO only if all material technical claims are strictly grounded and properly scoped."
    ),
}


def verify_generated_answer_gemini(
    question: str,
    packed_context: str,
    candidate_answer: str,
    *,
    decision_client: Any,
) -> tuple[float, dict[str, float], bool]:
    """Run the frozen 5-check post-generation claim verifier; fails explicitly on provider errors."""
    from techassist.experiments.gemini_decisions import extract_noul_probability, noul_question

    in_txt = (
        f"Question:\n{question.strip()}\n\n"
        f"Source Excerpts:\n{packed_context}\n\n"
        f"Candidate Answer:\n{candidate_answer.strip()}"
    )
    q_map = {k: noul_question(prompt) for k, prompt in POST_GEN_VERIFIER_PROMPTS.items()}
    try:
        res = decision_client.decide(input_text=in_txt, questions=q_map)
        ans_map = res.get("answers") or {}
        probs: dict[str, float] = {}
        for k in POST_GEN_VERIFIER_PROMPTS:
            val = extract_noul_probability(ans_map.get(k))
            if val is None:
                raise ValueError(f"Malformed post-gen verifier probability for '{k}'")
            probs[k] = round(float(val), 4)
        max4 = max(probs[k] for k in POST_GEN_VERIFIER_SUBCHECKS)
        from_cache = bool(res.get("from_cache") or res.get("cache_hit"))
    except Exception as exc:
        _raise_mapped_decision_error(exc, stage="post_gen_verifier")
        raise
    return round(float(max4), 4), probs, from_cache

V4_LARGE_COLLECTIONS: dict[str, str] = {
    "nvidia_techqa_rag_eval_corpus": "techqa_wholedoc_v4large_1024d",
    "ibm_watsonx_docs_qa_corpus": "watsonx_v2_v4large_1024d",
    "ibm_redbooks_pdfs": "redbooks_v2_v4large_1024d",
}

V4_LARGE_CORPUS_RULES: dict[str, dict[str, Any]] = {
    "nvidia_techqa_rag_eval_corpus": {"max_per_doc": 1, "pdf_page_dedup": False, "max_context_tokens": 6000},
    "ibm_watsonx_docs_qa_corpus": {"max_per_doc": 2, "pdf_page_dedup": False, "max_context_tokens": 3000},
    "ibm_redbooks_pdfs": {"max_per_doc": 2, "pdf_page_dedup": True, "max_context_tokens": 3000},
}


class VoyageLargeQueryEmbedder:
    """Cached, fail-explicit client for voyage-4-large query embeddings (1024d)."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        cache: SQLiteEmbeddingCache | None = None,
        repo_root: Path | None = None,
        timeout_s: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._api_key = (api_key or "").strip()
        self._repo_root = repo_root or Path.cwd()
        self.cache = cache
        self.timeout_s = timeout_s
        self._transport = transport

    def _resolve_api_key(self) -> str:
        if self._api_key:
            return self._api_key
        env_key = os.environ.get("VOYAGE_API_KEY", "").strip()
        if not env_key:
            env_file = self._repo_root / ".env"
            if env_file.is_file():
                load_dotenv(env_file, override=False)
                env_key = os.environ.get("VOYAGE_API_KEY", "").strip()
        if not env_key:
            raise ProviderUnavailableError("VOYAGE_API_KEY is missing for v4_large retrieval.")
        return env_key

    def embed_query(self, query: str) -> list[float]:
        """Return validated 1024d L2-normalized query embedding after privacy redaction."""
        from techassist.observability.privacy import redact_sensitive_text

        safe_query = redact_sensitive_text(query)
        sha = text_sha256(safe_query)
        if self.cache is not None:
            cached = self.cache.get_dense_many(V4_LARGE_QUERY_CACHE_KEY, [sha])
            if sha in cached:
                return cached[sha]

        api_key = self._resolve_api_key()
        payload = {
            "model": V4_LARGE_MODEL,
            "input": [safe_query],
            "input_type": "query",
            "output_dimension": V4_LARGE_DIM,
        }
        try:
            with httpx.Client(timeout=self.timeout_s, transport=self._transport) as client:
                resp = client.post(
                    V4_LARGE_ENDPOINT,
                    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                    json=payload,
                )
        except httpx.TimeoutException as exc:
            raise ProviderTimeoutError(f"Voyage query embedding timed out: {type(exc).__name__}") from exc
        except httpx.HTTPError as exc:
            raise ProviderUnavailableError(f"Voyage query embedding HTTP error: {type(exc).__name__}") from exc

        if resp.status_code == 429:
            raise RateLimitExhaustedError("Voyage query embedding rate limit exhausted (HTTP 429).")
        if resp.status_code != 200:
            raise ProviderUnavailableError(
                f"Voyage query embedding failed (HTTP {resp.status_code})."
            )

        body = resp.json()
        data = body.get("data") or []
        if len(data) != 1:
            raise ProviderUnavailableError("Voyage query embedding returned unexpected payload count.")
        vec = [float(x) for x in data[0]["embedding"]]
        if len(vec) != V4_LARGE_DIM or not all(math.isfinite(x) for x in vec):
            raise ProviderUnavailableError("Voyage query embedding returned invalid vector values.")
        norm = math.sqrt(sum(x * x for x in vec))
        if abs(norm - 1.0) > 1e-2:
            raise ProviderUnavailableError("Voyage query embedding returned non-unit norm vector.")
        if self.cache is not None:
            self.cache.put_dense_many(V4_LARGE_QUERY_CACHE_KEY, {sha: vec})
        return vec


class V4LargeUnifiedRetriever:
    """Single-corpus or unified multi-corpus hybrid (voyage-4-large + BM25 RRF) retriever."""

    def __init__(
        self,
        *,
        qdrant_client: QdrantClient,
        embedder: VoyageLargeQueryEmbedder,
        config_sha256: str = "",
        prefetch_limit: int = 24,
        rrf_k: int = 60,
    ) -> None:
        self.client = qdrant_client
        self.embedder = embedder
        self.config_sha256 = config_sha256
        self.prefetch_limit = prefetch_limit
        self.rrf_k = rrf_k
        self._indexes: dict[str, tuple[TechnicalBM25Index, dict[str, RetrievedChunk]]] = {}
        self._shared_index: tuple[TechnicalBM25Index, dict[str, RetrievedChunk]] | None = None

    @staticmethod
    def target_corpora(corpus_id: str) -> list[str]:
        if corpus_id == "all":
            return list(V4_LARGE_COLLECTIONS.keys())
        if corpus_id not in V4_LARGE_COLLECTIONS:
            raise ValueError(f"Unsupported v4_large corpus_id '{corpus_id}'.")
        return [corpus_id]

    @staticmethod
    def max_context_tokens_for(corpus_id: str) -> int:
        if corpus_id == "all":
            return 6000
        return int(V4_LARGE_CORPUS_RULES[corpus_id]["max_context_tokens"])

    @staticmethod
    def collection_label_for(corpus_id: str) -> str:
        if corpus_id == "all":
            return "unified_v4large_1024d"
        return V4_LARGE_COLLECTIONS[corpus_id]

    def _chunk_from_point(self, point: Any, corpus_id: str) -> RetrievedChunk:
        meta = point.payload["metadata"]
        return RetrievedChunk(
            chunk_id=meta["chunk_id"],
            doc_id=meta["doc_id"],
            evidence_id=meta["evidence_id"],
            corpus_id=str(meta.get("corpus_id") or corpus_id),
            dataset_version=meta["dataset_version"],
            source_format=meta["source_format"],
            page=meta.get("page"),
            source_pages=meta.get("source_pages") or [],
            section=meta.get("section"),
            passage_id=meta.get("passage_id"),
            headings=meta.get("headings") or [],
            rank=1,
            score=0.0,
            retrieval_mode="hybrid_rrf",
            pipeline_id="v4_large",
            config_sha256=self.config_sha256,
            page_content=point.payload["page_content"],
        )

    def _load_corpus_index(self, corpus_id: str) -> tuple[TechnicalBM25Index, dict[str, RetrievedChunk]]:
        if corpus_id in self._indexes:
            return self._indexes[corpus_id]
        col = V4_LARGE_COLLECTIONS[corpus_id]
        chunks: dict[str, RetrievedChunk] = {}
        offset = None
        while True:
            points, offset = self.client.scroll(
                collection_name=col,
                limit=500,
                offset=offset,
                with_payload=True,
                with_vectors=False,
            )
            for point in points:
                ch = self._chunk_from_point(point, corpus_id)
                chunks[ch.chunk_id] = ch
            if offset is None:
                break
        vals = list(chunks.values())
        bm25 = TechnicalBM25Index(
            doc_ids=[c.doc_id for c in vals],
            chunk_ids=[c.chunk_id for c in vals],
            pages=[c.page for c in vals],
            texts=[c.page_content for c in vals],
            enhanced_versions=True,
        )
        self._indexes[corpus_id] = (bm25, chunks)
        return self._indexes[corpus_id]

    def _load_shared_index(self) -> tuple[TechnicalBM25Index, dict[str, RetrievedChunk]]:
        """Build one shared enhanced-BM25 index across all 3 v4_large corpora (collision-safe keys)."""
        if self._shared_index is not None:
            return self._shared_index
        chunks_by_gkey: dict[str, RetrievedChunk] = {}
        doc_ids: list[str] = []
        gkeys: list[str] = []
        pages: list[int | None] = []
        texts: list[str] = []
        for corpus_id in V4_LARGE_COLLECTIONS:
            _, corpus_chunks = self._load_corpus_index(corpus_id)
            for ch in corpus_chunks.values():
                gkey = f"{ch.corpus_id}::{ch.chunk_id}"
                chunks_by_gkey[gkey] = ch
                doc_ids.append(f"{ch.corpus_id}::{ch.doc_id}")
                gkeys.append(gkey)
                pages.append(ch.page)
                texts.append(ch.page_content)
        shared_bm25 = TechnicalBM25Index(
            doc_ids=doc_ids,
            chunk_ids=gkeys,
            pages=pages,
            texts=texts,
            enhanced_versions=True,
        )
        self._shared_index = (shared_bm25, chunks_by_gkey)
        return self._shared_index

    @staticmethod
    def _dedup_unified_candidates(candidates: list[RetrievedChunk], *, top_k: int) -> list[RetrievedChunk]:
        """Deduplicate globally fused candidates using each corpus's own cap/page rules."""
        out: list[RetrievedChunk] = []
        seen_ids: set[tuple[str, str]] = set()
        seen_texts: set[tuple[str, str, str]] = set()
        seen_pdf_pages: set[tuple[str, str, Any]] = set()
        doc_counts: dict[tuple[str, str], int] = {}
        for c in candidates:
            id_key = (c.corpus_id, c.chunk_id)
            text_key = (c.corpus_id, c.doc_id, " ".join(c.page_content.split()))
            if id_key in seen_ids or text_key in seen_texts:
                continue
            rules = V4_LARGE_CORPUS_RULES.get(c.corpus_id, {"max_per_doc": 2, "pdf_page_dedup": False})
            if rules["pdf_page_dedup"]:
                pg_key = (c.corpus_id, c.doc_id, c.page if c.page is not None else c.chunk_id)
                if pg_key in seen_pdf_pages:
                    continue
                seen_pdf_pages.add(pg_key)
            else:
                d_key = (c.corpus_id, c.doc_id)
                cnt = doc_counts.get(d_key, 0)
                if cnt >= int(rules["max_per_doc"]):
                    continue
                doc_counts[d_key] = cnt + 1
            seen_ids.add(id_key)
            seen_texts.add(text_key)
            out.append(c.model_copy(update={"rank": len(out) + 1}))
            if len(out) >= top_k:
                break
        return out

    def _retrieve_one(
        self,
        corpus_id: str,
        query: str,
        query_vec: list[float],
        *,
        top_k: int,
    ) -> tuple[list[RetrievedChunk], list[RetrievedChunk]]:
        col = V4_LARGE_COLLECTIONS[corpus_id]
        rules = V4_LARGE_CORPUS_RULES[corpus_id]
        bm25, chunks = self._load_corpus_index(corpus_id)
        points = self.client.query_points(
            collection_name=col,
            using="dense",
            query=query_vec,
            limit=self.prefetch_limit,
            with_payload=True,
            with_vectors=False,
        ).points
        dense = [
            p.payload["metadata"]["chunk_id"]
            for p in sorted(points, key=lambda p: (-float(p.score), p.payload["metadata"]["chunk_id"]))
        ]
        sparse = [h.chunk_id for h in bm25.search(query, top_k=self.prefetch_limit)]
        scores: dict[str, float] = {}
        for ranking in (dense, sparse):
            for rank, cid in enumerate(ranking, start=1):
                scores[cid] = scores.get(cid, 0.0) + 1.0 / (self.rrf_k + rank)
        ordered = sorted(scores, key=lambda cid: (-scores[cid], cid))[: 2 * self.prefetch_limit]
        candidates = [
            chunks[cid].model_copy(update={"rank": rank, "score": round(scores[cid], 6)})
            for rank, cid in enumerate(ordered, start=1)
        ]
        selected = dedup_ranked_chunks(
            candidates,
            max_per_doc=int(rules["max_per_doc"]),
            pdf_page_dedup=bool(rules["pdf_page_dedup"]),
            top_k=top_k,
        )
        return candidates, selected

    def retrieve(
        self,
        corpus_id: str,
        query: str,
        *,
        top_k: int = 8,
    ) -> tuple[list[RetrievedChunk], list[RetrievedChunk]]:
        """Embed query once and retrieve from one corpus or via global unified dense+BM25+RRF."""
        corpora = self.target_corpora(corpus_id)
        query_vec = self.embedder.embed_query(query)
        if len(corpora) == 1:
            return self._retrieve_one(corpora[0], query, query_vec, top_k=top_k)

        shared_bm25, chunks_by_gkey = self._load_shared_index()
        # 1. Global dense candidate ranking across all three collections.
        dense_pool: list[tuple[float, str, str, str]] = []
        for cid in corpora:
            col = V4_LARGE_COLLECTIONS[cid]
            points = self.client.query_points(
                collection_name=col,
                using="dense",
                query=query_vec,
                limit=self.prefetch_limit,
                with_payload=True,
                with_vectors=False,
            ).points
            for p in points:
                meta = p.payload["metadata"]
                ch_cid = str(meta["chunk_id"])
                ch_corpus = str(meta.get("corpus_id") or cid)
                gkey = f"{ch_corpus}::{ch_cid}"
                if gkey in chunks_by_gkey:
                    dense_pool.append((float(p.score), ch_corpus, ch_cid, gkey))
        dense_pool.sort(key=lambda item: (-item[0], item[1], item[2]))
        global_dense = [item[3] for item in dense_pool[: self.prefetch_limit]]

        # 2. Shared global BM25 ranking across all three collections.
        global_sparse = [h.chunk_id for h in shared_bm25.search(query, top_k=self.prefetch_limit)]

        # 3. Single global RRF fusion step.
        rrf_scores: dict[str, float] = {}
        for ranking in (global_dense, global_sparse):
            for rank, gkey in enumerate(ranking, start=1):
                rrf_scores[gkey] = rrf_scores.get(gkey, 0.0) + 1.0 / (self.rrf_k + rank)

        ordered = sorted(
            rrf_scores,
            key=lambda gk: (-rrf_scores[gk], chunks_by_gkey[gk].corpus_id, chunks_by_gkey[gk].chunk_id),
        )[: 2 * self.prefetch_limit]
        fused_cands = [
            chunks_by_gkey[gk].model_copy(update={"rank": rank, "score": round(rrf_scores[gk], 6)})
            for rank, gk in enumerate(ordered, start=1)
        ]
        fused_sel = self._dedup_unified_candidates(fused_cands, top_k=top_k)
        return fused_cands, fused_sel
