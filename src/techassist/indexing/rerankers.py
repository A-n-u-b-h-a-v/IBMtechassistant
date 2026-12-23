"""Deterministic local cross-encoder & causal reranker wrappers for Phase 6 benchmarking."""

from __future__ import annotations

import gc
from typing import Any

from techassist.rag.models import RetrievedChunk


def rank_candidates_by_score(
    candidates: list[RetrievedChunk],
    scores: list[float],
    *,
    top_k: int = 8,
) -> list[RetrievedChunk]:
    """Sort candidates deterministically by (-score, chunk_id) and update rank/score."""
    if len(candidates) != len(scores):
        raise ValueError(f"Mismatch between candidates ({len(candidates)}) and scores ({len(scores)}).")
    order = sorted(
        range(len(candidates)),
        key=lambda i: (-float(scores[i]), candidates[i].chunk_id),
    )[:top_k]
    return [
        candidates[i].model_copy(update={"rank": rank, "score": round(float(scores[i]), 6)})
        for rank, i in enumerate(order, start=1)
    ]


_ANSWER_BEARING_SECTIONS = frozenset({
    "answer",
    "resolving the problem",
    "cause",
    "abstract",
    "solution",
    "workaround",
    "resolution",
    "summary",
})

_BOILERPLATE_SECTIONS = frozenset({
    "overview",
    "question",
    "symptom",
    "problem",
    "related information",
    "environment",
    "references",
})


def _section_priority_tier(section: str | None) -> int:
    """Rank answer-bearing sections (0) ahead of neutral (1) and header/echo sections (2)."""
    norm = " ".join(str(section or "").strip().lower().split())
    if norm in _ANSWER_BEARING_SECTIONS:
        return 0
    if norm in _BOILERPLATE_SECTIONS:
        return 2
    return 1


def dedup_ranked_chunks(
    chunks: list[RetrievedChunk],
    *,
    max_per_doc: int | None = 2,
    pdf_page_dedup: bool = False,
    top_k: int = 8,
    dedup_exact_text: bool = False,
    preserve_distinct_same_page: bool = False,
    respect_max_per_doc: bool = False,
    section_priority: bool = False,
) -> list[RetrievedChunk]:
    """Deterministically deduplicate ranked chunks by (doc_id, page) or max chunks per doc.

    Default ``pdf_page_dedup=True`` preserves historical V2 selection behavior (page-key dedup
    without per-document cap). Opt-in flags support controlled ablations:
    - ``dedup_exact_text=True`` removes duplicate ``chunk_id`` and intra-doc whitespace-normalized text.
    - ``preserve_distinct_same_page=True`` keeps materially different passages on the same PDF page
      (implies exact-text deduplication).
    - ``respect_max_per_doc=True`` enforces ``max_per_doc`` even when ``pdf_page_dedup=True``.
    - ``section_priority=True`` (non-PDF only) keeps each document's original slot positions in
      top-k while upgrading the selected chunks within that document to prefer answer-bearing
      sections (Answer, Resolving The Problem, Cause, Abstract) over Overview/Question/Symptom.
    """
    if not chunks or top_k <= 0:
        return []
    ordered = sorted(chunks, key=lambda c: (c.rank, -float(c.score), c.chunk_id))
    out: list[RetrievedChunk] = []
    seen_chunk_ids: set[str] = set()
    seen_doc_texts: set[tuple[str, str]] = set()
    cap = max(1, max_per_doc) if max_per_doc is not None else None
    counts: dict[str, int] = {}

    if pdf_page_dedup:
        seen_pages: set[tuple[str, Any]] = set()
        use_exact = dedup_exact_text or preserve_distinct_same_page
        for c in ordered:
            doc_text_key = (c.doc_id, " ".join(c.page_content.split()))
            if use_exact and (c.chunk_id in seen_chunk_ids or doc_text_key in seen_doc_texts):
                continue
            if not preserve_distinct_same_page:
                key = (c.doc_id, c.page) if c.page is not None else (c.doc_id, c.chunk_id)
                if key in seen_pages:
                    continue
                seen_pages.add(key)
            cnt = counts.get(c.doc_id, 0)
            if respect_max_per_doc and cap is not None and cnt >= cap:
                continue
            seen_chunk_ids.add(c.chunk_id)
            seen_doc_texts.add(doc_text_key)
            counts[c.doc_id] = cnt + 1
            out.append(c.model_copy(update={"rank": len(out) + 1}))
            if len(out) >= top_k:
                break
        return out

    for c in ordered:
        doc_text_key = (c.doc_id, " ".join(c.page_content.split()))
        if c.chunk_id in seen_chunk_ids or doc_text_key in seen_doc_texts:
            continue
        cnt = counts.get(c.doc_id, 0)
        if cap is not None and cnt >= cap:
            continue
        seen_chunk_ids.add(c.chunk_id)
        seen_doc_texts.add(doc_text_key)
        counts[c.doc_id] = cnt + 1
        out.append(c.model_copy(update={"rank": len(out) + 1}))
        if len(out) >= top_k:
            break

    if not section_priority or not out:
        return out

    # Preserve each selected document's exact slot positions while preferring answer-bearing sections.
    slots_by_doc: dict[str, list[int]] = {}
    for idx, c in enumerate(out):
        slots_by_doc.setdefault(c.doc_id, []).append(idx)

    dedup_pool_by_doc: dict[str, list[RetrievedChunk]] = {}
    pool_seen_ids: set[str] = set()
    pool_seen_texts: set[tuple[str, str]] = set()
    for c in ordered:
        if c.doc_id not in slots_by_doc:
            continue
        dt_key = (c.doc_id, " ".join(c.page_content.split()))
        if c.chunk_id in pool_seen_ids or dt_key in pool_seen_texts:
            continue
        pool_seen_ids.add(c.chunk_id)
        pool_seen_texts.add(dt_key)
        dedup_pool_by_doc.setdefault(c.doc_id, []).append(c)

    upgraded = list(out)
    for doc_id, slot_idxs in slots_by_doc.items():
        pool = dedup_pool_by_doc.get(doc_id, [])
        prioritized = sorted(
            pool,
            key=lambda c: (_section_priority_tier(c.section), c.rank, -float(c.score), c.chunk_id),
        )
        for slot_i, chosen in zip(slot_idxs, prioritized[: len(slot_idxs)], strict=False):
            upgraded[slot_i] = chosen.model_copy(update={"rank": slot_i + 1})
    return upgraded


class FastEmbedReranker:
    """Wrapper around FastEmbed TextCrossEncoder (ONNX CPU, $0.00)."""

    def __init__(
        self,
        model_name: str,
        *,
        cache_dir: str = ".cache/fastembed",
        threads: int = 6,
    ) -> None:
        from fastembed.rerank.cross_encoder import TextCrossEncoder

        self.model_name = model_name
        self._model = TextCrossEncoder(
            model_name=model_name,
            cache_dir=cache_dir,
            threads=threads,
        )

    def score_pairs(self, query: str, passages: list[str]) -> list[float]:
        """Return relevance scores aligned with passages."""
        if not passages:
            return []
        return [float(s) for s in self._model.rerank(query, passages)]

    def close(self) -> None:
        """Release model weights from RAM."""
        self._model = None
        gc.collect()


class HFSequenceReranker:
    """HuggingFace AutoModelForSequenceClassification reranker (e.g. Ettin 32M/68M/150M)."""

    def __init__(
        self,
        model_name: str,
        *,
        max_length: int = 512,
        batch_size: int = 8,
    ) -> None:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self.model_name = model_name
        self.max_length = max_length
        self.batch_size = batch_size
        self._torch = torch
        self._tokenizer = AutoTokenizer.from_pretrained(model_name)
        self._model, loading_info = AutoModelForSequenceClassification.from_pretrained(
            model_name, output_loading_info=True
        )
        missing = loading_info.get("missing_keys") or []
        if missing:
            raise RuntimeError(
                f"Refusing to use '{model_name}' with randomly initialized weights: missing_keys={missing}"
            )
        self._model.eval()

    def score_pairs(self, query: str, passages: list[str]) -> list[float]:
        """Score (query, passage) pairs in bounded batches under torch.inference_mode()."""
        if not passages:
            return []
        scores: list[float] = []
        with self._torch.inference_mode():
            for i in range(0, len(passages), self.batch_size):
                batch_p = passages[i : i + self.batch_size]
                enc = self._tokenizer(
                    [query] * len(batch_p),
                    batch_p,
                    padding=True,
                    truncation=True,
                    max_length=self.max_length,
                    return_tensors="pt",
                )
                logits = self._model(**enc).logits
                if logits.ndim == 2 and logits.shape[1] == 1:
                    vals = logits.squeeze(-1).tolist()
                elif logits.ndim == 2 and logits.shape[1] >= 2:
                    probs = self._torch.softmax(logits, dim=-1)[:, -1]
                    vals = probs.tolist()
                else:
                    vals = logits.reshape(-1).tolist()
                if isinstance(vals, float):
                    vals = [vals]
                scores.extend(float(v) for v in vals)
        return scores

    def close(self) -> None:
        """Free model weights and tokenizer from RAM."""
        self._model = None
        self._tokenizer = None
        gc.collect()


class Qwen3CausalReranker:
    """Qwen3-Reranker-0.6B causal yes/no log-probability reranker (CPU, torch.inference_mode)."""

    def __init__(
        self,
        model_name: str = "Qwen/Qwen3-Reranker-0.6B",
        *,
        max_length: int = 1024,
        batch_size: int = 4,
    ) -> None:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.model_name = model_name
        self.max_length = max_length
        self.batch_size = batch_size
        self._torch = torch
        self._tokenizer = AutoTokenizer.from_pretrained(model_name, padding_side="left")
        if self._tokenizer.pad_token is None:
            self._tokenizer.pad_token = self._tokenizer.eos_token
        self._model = AutoModelForCausalLM.from_pretrained(model_name)
        self._model.eval()
        self._yes_id = self._tokenizer.convert_tokens_to_ids("yes")
        self._no_id = self._tokenizer.convert_tokens_to_ids("no")

    def _format_prompt(self, query: str, passage: str) -> str:
        return (
            "<|im_start|>system\n"
            "Judge whether the Document meets the requirements based on the Query and the Instruct provided. "
            'Note that the answer can only be "yes" or "no".<|im_end|>\n'
            "<|im_start|>user\n"
            "<Instruct>: Given a technical support query, retrieve relevant passages that answer the query\n"
            f"<Query>: {query}\n"
            f"<Document>: {passage}<|im_end|>\n"
            "<|im_start|>assistant\n<think>\n\n</think>\n\n"
        )

    def score_pairs(self, query: str, passages: list[str]) -> list[float]:
        """Return P(yes) probability over (yes, no) logits for each passage."""
        if not passages:
            return []
        prompts = [self._format_prompt(query, p) for p in passages]
        scores: list[float] = []
        with self._torch.inference_mode():
            for i in range(0, len(prompts), self.batch_size):
                batch = prompts[i : i + self.batch_size]
                enc = self._tokenizer(
                    batch,
                    padding=True,
                    truncation=True,
                    max_length=self.max_length,
                    return_tensors="pt",
                )
                logits = self._model(**enc).logits[:, -1, :]
                yes_l = logits[:, self._yes_id]
                no_l = logits[:, self._no_id]
                pair = self._torch.stack([no_l, yes_l], dim=-1)
                probs = self._torch.softmax(pair, dim=-1)[:, 1].tolist()
                if isinstance(probs, float):
                    probs = [probs]
                scores.extend(float(v) for v in probs)
        return scores

    def close(self) -> None:
        """Free model weights from RAM."""
        self._model = None
        self._tokenizer = None
        gc.collect()


def build_reranker(kind: str, model_name: str, *, cache_dir: str = ".cache/fastembed") -> Any:
    """Factory returning the requested local reranker."""
    if kind == "fastembed":
        return FastEmbedReranker(model_name, cache_dir=cache_dir)
    if kind == "hf_sequence":
        return HFSequenceReranker(model_name)
    if kind == "qwen3_causal":
        return Qwen3CausalReranker(model_name)
    raise ValueError(f"Unknown reranker kind: {kind!r}")
