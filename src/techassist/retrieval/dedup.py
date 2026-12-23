"""Deterministic pure-Python ranked chunk deduplication (extracted from legacy rerankers)."""

from __future__ import annotations

from typing import Any

from techassist.rag.models import RetrievedChunk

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
    """Deterministically deduplicate ranked chunks by (doc_id, page) or max chunks per doc."""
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
