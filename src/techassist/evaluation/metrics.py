"""Deterministic component metrics and annotation-gated E2E evaluation metrics."""

from __future__ import annotations

import math
import re
import statistics
import unicodedata
from collections import Counter
from typing import Any

from langchain_core.documents import Document

from techassist.evaluation.models import EvalQuestion, PerQuestionResult

_RE_NON_ALNUM = re.compile(r"[^\w\s]+", re.UNICODE)


def _normalize_tokens(text: str) -> list[str]:
    norm = unicodedata.normalize("NFKC", text).casefold()
    clean = _RE_NON_ALNUM.sub(" ", norm).replace("_", " ")
    return [t for t in clean.split() if t]


def compute_token_f1_em(prediction: str, reference: str) -> tuple[float, float]:
    """Compute SQuAD-style normalized token F1 and exact match cleanly."""
    pred_toks = _normalize_tokens(prediction)
    ref_toks = _normalize_tokens(reference)
    em = 1.0 if (pred_toks and pred_toks == ref_toks) or (not pred_toks and not ref_toks) else 0.0
    if not pred_toks or not ref_toks:
        return (1.0 if pred_toks == ref_toks else 0.0), em
    common = Counter(pred_toks) & Counter(ref_toks)
    num_same = sum(common.values())
    if num_same == 0:
        return 0.0, em
    prec = num_same / len(pred_toks)
    rec = num_same / len(ref_toks)
    f1 = (2.0 * prec * rec) / (prec + rec)
    return round(f1, 4), em


def get_relevance_granularity(question: EvalQuestion) -> str:
    """Return explicit relevance granularity ('page' when reference_pages exist, else 'doc')."""
    return "page" if question.reference_pages else "doc"


def evaluate_retrieval_for_question(
    question: EvalQuestion,
    retrieved_doc_ids: list[str],
    retrieved_pages: list[tuple[str, int | None]],
    ks: list[int],
    *,
    source_page_sets: list[set[tuple[str, int]]] | None = None,
) -> dict[str, float]:
    """Compute Recall@K, Precision@K, HitRate@K, MRR@K, and nDCG@K for one question."""
    # Prefer page-level gold targets when the benchmark provides page references.
    use_pages = bool(question.reference_pages)
    if use_pages:
        targets: set[Any] = set(question.reference_pages)
        ranked_items: list[Any] = (
            [set(pages) for pages in source_page_sets]
            if source_page_sets is not None
            else [
                {(doc_id, page)} if page is not None else {(doc_id, -1)}
                for doc_id, page in retrieved_pages
            ]
        )
    else:
        targets = set(question.reference_doc_ids)
        ranked_items = [{doc_id} for doc_id in retrieved_doc_ids]

    if not targets:
        return {}

    metrics: dict[str, float] = {}
    for k in ks:
        top_items = ranked_items[:k]
        # Deduplicate hits for document/evidence-level recall while preserving top ranking.
        hit_positions = [idx + 1 for idx, item in enumerate(top_items) if item & targets]
        unique_hits: set[Any] = set()
        rels: list[int] = []
        for item in top_items:
            new_hits = (item & targets) - unique_hits
            if new_hits:
                unique_hits.update(new_hits)
                rels.append(1)
            else:
                rels.append(0)

        recall = len(unique_hits) / len(targets)
        precision = sum(1 for item in top_items if item & targets) / max(k, 1)
        unique_precision = min(len(unique_hits), k) / max(k, 1)
        hit_rate = 1.0 if unique_hits else 0.0
        mrr = (1.0 / hit_positions[0]) if hit_positions else 0.0

        dcg = sum(rel / math.log2(rank + 1) for rank, rel in enumerate(rels, start=1))
        ideal_len = min(len(targets), k)
        idcg = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_len + 1))
        ndcg = (dcg / idcg) if idcg > 0 else 0.0

        metrics[f"recall@{k}"] = round(recall, 4)
        metrics[f"precision@{k}"] = round(precision, 4)
        metrics[f"unique_precision@{k}"] = round(unique_precision, 4)
        metrics[f"hit_rate@{k}"] = round(hit_rate, 4)
        metrics[f"mrr@{k}"] = round(mrr, 4)
        metrics[f"ndcg@{k}"] = round(ndcg, 4)

    return metrics


def aggregate_retrieval_metrics(per_q_metrics: list[dict[str, float]]) -> dict[str, float]:
    """Average deterministic retrieval metrics across answerable evaluated questions."""
    valid = [m for m in per_q_metrics if m]
    if not valid:
        return {}
    keys = sorted(valid[0].keys())
    return {
        k: round(sum(row[k] for row in valid) / len(valid), 4)
        for k in keys
    }


def compute_parsing_metrics(documents: list[Document]) -> dict[str, Any]:
    """Compute parsing yield, blank rate, and evidence-preservation integrity metrics."""
    if not documents:
        return {"document_count": 0, "evidence_preservation_rate": 0.0}
    valid_evidence = 0
    total_chars = 0
    blank_count = 0
    ocr_count = 0
    for d in documents:
        meta = d.metadata
        has_id = bool(meta.get("doc_id")) and bool(meta.get("evidence_id"))
        fmt = meta.get("source_format")
        fmt_ok = (
            (meta.get("page") is not None and int(meta["page"]) >= 1)
            if fmt == "pdf"
            else (bool(meta.get("section")) and bool(meta.get("passage_id")))
        )
        if has_id and fmt_ok:
            valid_evidence += 1
        if meta.get("ocr_applied"):
            ocr_count += 1
        txt = d.page_content.strip()
        total_chars += len(txt)
        if not txt or meta.get("blank_page"):
            blank_count += 1
    n = len(documents)
    return {
        "document_count": n,
        "evidence_preservation_rate": round(valid_evidence / n, 4),
        "non_empty_rate": round((n - blank_count) / n, 4),
        "blank_page_count": blank_count,
        "ocr_applied_count": ocr_count,
        "avg_chars_per_document": round(total_chars / n, 1),
    }


def compute_chunk_coverage_metrics(
    chunks: list[Document],
    reference_snippets: list[str] | None = None,
) -> dict[str, Any]:
    """Compute chunk size stats, fragmentation ratio, and optional snippet coverage."""
    if not chunks:
        return {"chunk_count": 0, "fragmentation_ratio": 0.0, "evidence_coverage": None}
    sources: dict[str, int] = {}
    token_lens: list[int] = []
    for c in chunks:
        ev = str(c.metadata.get("evidence_id") or c.metadata.get("doc_id") or "unknown")
        sources[ev] = sources.get(ev, 0) + 1
        if "chunk_content_tokens" in c.metadata:
            token_lens.append(int(c.metadata["chunk_content_tokens"]))

    avg_chunks_per_unit = len(chunks) / max(len(sources), 1)
    coverage: float | None = None
    if reference_snippets:
        chunk_texts = [" ".join(c.page_content.lower().split()) for c in chunks]
        matched = sum(
            1
            for snip in reference_snippets
            if (" ".join(snip.lower().split()) in " \n ".join(chunk_texts))
        )
        coverage = round(matched / len(reference_snippets), 4)

    return {
        "chunk_count": len(chunks),
        "source_units": len(sources),
        "fragmentation_ratio": round(avg_chunks_per_unit, 3),
        "avg_content_tokens": round(sum(token_lens) / len(token_lens), 1) if token_lens else 0.0,
        "max_content_tokens": max(token_lens) if token_lens else 0,
        "evidence_coverage": coverage,
    }


def compute_citation_metrics(
    cited_doc_ids: list[str],
    cited_evidence_ids: list[str],
    reference_doc_ids: list[str],
    reference_evidence_ids: list[str],
    *,
    invalid_citation_refs: list[str] | None = None,
) -> tuple[float | None, float | None]:
    """Return (citation_precision, reference_evidence_coverage) for one answer."""
    invalid_count = len(invalid_citation_refs or [])
    total_refs = len(cited_doc_ids) + invalid_count
    gold_docs = set(reference_doc_ids)
    gold_ev = set(reference_evidence_ids)
    if total_refs == 0:
        cov = 0.0 if reference_doc_ids else None
        return (None, cov)
    if not gold_docs:
        return (None, None)

    valid_cites = sum(1 for d in cited_doc_ids if d in gold_docs)
    cite_prec = round(valid_cites / total_refs, 4)

    # Use evidence_id match if gold includes page/section suffix, else fallback to doc_id match.
    if any("#" in ev for ev in gold_ev):
        matched_ev = sum(1 for ev in gold_ev if ev in set(cited_evidence_ids))
        cov = round(matched_ev / len(gold_ev), 4)
    else:
        matched_docs = sum(1 for d in gold_docs if d in set(cited_doc_ids))
        cov = round(matched_docs / len(gold_docs), 4)
    return cite_prec, cov


def aggregate_citation_metrics(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute both macro-averaged and micro-averaged citation precision with explicit denominators."""
    per_answer_precs: list[float] = []
    total_with_gold = 0
    uncited_count = 0
    total_valid = 0
    total_in_range = 0
    total_invalid = 0

    for rec in records:
        gold_docs = set(rec.get("reference_doc_ids") or [])
        if not gold_docs:
            continue
        total_with_gold += 1
        cited_docs = list(rec.get("cited_doc_ids") or [])
        invalid_refs = list(rec.get("invalid_citation_refs") or [])
        denom = len(cited_docs) + len(invalid_refs)
        if denom == 0:
            uncited_count += 1
            continue
        valid = sum(1 for d in cited_docs if d in gold_docs)
        per_answer_precs.append(valid / denom)
        total_valid += valid
        total_in_range += len(cited_docs)
        total_invalid += len(invalid_refs)

    total_denom = total_in_range + total_invalid
    return {
        "total_answers_with_gold_docs": total_with_gold,
        "answers_with_citations": len(per_answer_precs),
        "uncited_answer_count": uncited_count,
        "citation_coverage": (
            round(len(per_answer_precs) / total_with_gold, 4) if total_with_gold > 0 else None
        ),
        "macro_citation_doc_precision": (
            round(sum(per_answer_precs) / len(per_answer_precs), 4)
            if per_answer_precs
            else None
        ),
        "micro_citation_doc_precision": (
            round(total_valid / total_denom, 4) if total_denom > 0 else None
        ),
        "total_valid_citations": total_valid,
        "total_in_range_citations": total_in_range,
        "total_invalid_citation_refs": total_invalid,
        "total_citations_denominator": total_denom,
    }


def compute_abstention_prf1(results: list[PerQuestionResult]) -> dict[str, Any] | None:
    """Annotation-gated abstention P/R/F1; returns None unless unanswerable labels exist."""
    labeled = [
        r
        for r in results
        if r.is_unanswerable is not None and not r.failure_category.startswith("infra_")
    ]
    if not labeled:
        return None
    if not any(r.is_unanswerable for r in labeled):
        return None

    tp = sum(1 for r in labeled if r.is_unanswerable and r.abstained)
    fp = sum(1 for r in labeled if (not r.is_unanswerable) and r.abstained)
    fn = sum(1 for r in labeled if r.is_unanswerable and (not r.abstained))
    tn = sum(1 for r in labeled if (not r.is_unanswerable) and (not r.abstained))

    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    return {
        "support_unanswerable": tp + fn,
        "support_answerable": tn + fp,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
    }


def compute_product_version_accuracy(results: list[PerQuestionResult]) -> float | None:
    """Annotation-gated product-version check across version-tagged non-infra results."""
    tagged = [
        r
        for r in results
        if r.product_version_tag
        and not r.is_unanswerable
        and not r.failure_category.startswith("infra_")
        and r.completion_status == "complete"
    ]
    if not tagged:
        return None
    hits = 0
    for r in tagged:
        tag_norm = r.product_version_tag.lower().strip()
        ans_norm = r.answer.lower()
        # Accept explicit token or concise version number like "8.5" vs "v8.5".
        aliases = {tag_norm}
        if tag_norm.startswith("was v"):
            aliases.add(tag_norm.replace("was ", ""))
        if any(a in ans_norm for a in aliases):
            hits += 1
    return round(hits / len(tagged), 4)


def compute_latency_percentiles(results: list[PerQuestionResult]) -> dict[str, Any]:
    """Compute latency P50/P95/mean excluding ALL cached responses and infra failures."""
    live_vals = sorted(
        float(r.total_latency_ms)
        for r in results
        if (not r.from_cache)
        and (not r.failure_category.startswith("infra_"))
        and r.total_latency_ms is not None
    )
    if not live_vals:
        return {
            "measured_uncached_count": 0,
            "excluded_cached_count": sum(1 for r in results if r.from_cache),
            "p50_ms": None,
            "p95_ms": None,
            "mean_ms": None,
        }
    p95_idx = min(len(live_vals) - 1, max(0, int(0.95 * (len(live_vals) - 1))))
    return {
        "measured_uncached_count": len(live_vals),
        "excluded_cached_count": sum(1 for r in results if r.from_cache),
        "p50_ms": round(statistics.median(live_vals), 2),
        "p95_ms": round(live_vals[p95_idx], 2),
        "mean_ms": round(statistics.mean(live_vals), 2),
    }
