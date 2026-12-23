"""EXP-01A: Zero-LLM retrieval optimization ablations on dev + untouched validation (TASK-EXP-01)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path
from typing import Any, Literal

from qdrant_client import QdrantClient, models

from techassist.api.service import load_collection_registry
from techassist.chunking.chunker import EmbeddingTruncationError
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.evaluation.baseline_stats import compute_numeric_summary, compute_paired_comparison
from techassist.evaluation.metrics import (
    aggregate_retrieval_metrics,
    evaluate_retrieval_for_question,
)
from techassist.evaluation.models import EvalConfig, EvalQuestion, EvalSplit
from techassist.evaluation.splits_guard import load_suite_questions
from techassist.evaluation.verify_eval_config import load_eval_config, verify_eval_config
from techassist.experiments.governance import (
    AdoptionDecision,
    ExperimentProposal,
    atomic_write_json,
    atomic_write_text,
    register_codex_rejected_experiments,
    utc_now,
)
from techassist.indexing.embeddings import CachedBM25SparseEmbeddings, CachedFastEmbedEmbeddings
from techassist.indexing.rerankers import dedup_ranked_chunks
from techassist.rag.models import RetrievedChunk
from techassist.rag.pipeline import load_baseline_config
from techassist.rag.prompts import assemble_context

OFFICIAL_SUITES = ("techqa_rag_eval_v1.1", "watsonx_docs_qa_v1.1")
PROVISIONAL_SUITES = ("redbooks_eval_v1",)
ALL_SUITES = (*OFFICIAL_SUITES, *PROVISIONAL_SUITES)

_GREETING_RE = re.compile(
    r"^\s*(hi|hello|dear\b|good\s+(morning|afternoon|evening)|thanks\b|thank you\b|"
    r"regards\b|best regards\b|sincerely\b|cheers\b).*$",
    re.IGNORECASE,
)
_TECH_SIGNAL_RE = re.compile(
    r"(\b[A-Z]{2,}[0-9]{2,}[A-Z0-9_-]*\b|exception|error|fail|status|code|ibm|websphere|"
    r"watsonx?|omnibus|datapower|itcam|swg\d+|\?)",
    re.IGNORECASE,
)


def normalize_query_text(
    query: str,
    *,
    mode: Literal["raw", "long_only", "normalize_all"],
    tokenizer: EmbeddingTokenizer,
    max_dense_content_tokens: int = 480,
) -> tuple[str, str, bool]:
    """Deterministically normalize ticket queries and bound dense text within BGE headroom."""
    if mode == "raw":
        return query, query, False

    if mode == "long_only":
        toks = tokenizer.count_content_tokens(query)
        if toks <= max_dense_content_tokens:
            return query, query, False
        cleaned = query
    else:
        lines = [ln.strip() for ln in query.splitlines() if ln.strip()]
        kept = [ln for ln in lines if not _GREETING_RE.match(ln)]
        cleaned = "\n".join(kept) if kept else " ".join(query.split())
        cleaned = re.sub(r"[ \t]+", " ", cleaned).strip()
        toks = tokenizer.count_content_tokens(cleaned)
        if toks <= max_dense_content_tokens:
            return cleaned, cleaned, cleaned != query

    # Over-limit long query compression: keep title + technical/error lines + tail question
    lines = [re.sub(r"[ \t]+", " ", ln.strip()) for ln in cleaned.splitlines() if ln.strip()]
    selected: list[str] = []
    if lines:
        selected.append(lines[0])
    for ln in lines[1:-1]:
        if _TECH_SIGNAL_RE.search(ln):
            selected.append(ln)
    if len(lines) > 1 and lines[-1] not in selected:
        selected.append(lines[-1])

    candidate = "\n".join(dict.fromkeys(selected)) if selected else cleaned
    if tokenizer.count_content_tokens(candidate) > max_dense_content_tokens:
        chunks = tokenizer.split_by_exact_tokens(
            candidate,
            max_content_tokens=max_dense_content_tokens,
            overlap_tokens=0,
        )
        candidate = chunks[0] if chunks else cleaned
        if tokenizer.count_content_tokens(candidate) > max_dense_content_tokens:
            chunks = tokenizer.split_by_exact_tokens(
                cleaned,
                max_content_tokens=max_dense_content_tokens,
                overlap_tokens=0,
            )
            candidate = chunks[0] if chunks else ""
    return candidate, cleaned, True


def point_to_retrieved_chunk(
    pt: Any,
    *,
    rank: int,
    score: float,
    retrieval_mode: str = "hybrid_rrf",
    pipeline_id: str = "v1_baseline",
    config_sha: str = "",
) -> RetrievedChunk:
    """Convert Qdrant ScoredPoint payload into a canonical RetrievedChunk."""
    payload = pt.payload or {}
    meta = payload.get("metadata") or {}
    text = str(payload.get("page_content") or "")
    return RetrievedChunk(
        rank=rank,
        score=round(float(score), 6),
        chunk_id=str(meta.get("chunk_id") or meta.get("evidence_id") or str(pt.id)),
        doc_id=str(meta.get("doc_id") or "unknown"),
        evidence_id=str(meta.get("evidence_id") or "unknown"),
        corpus_id=str(meta.get("corpus_id") or "unknown"),
        dataset_version=str(meta.get("dataset_version") or "v1.1"),
        source_format=meta.get("source_format", "txt"),
        page=meta.get("page"),
        section=meta.get("section"),
        passage_id=meta.get("passage_id"),
        headings=[str(h) for h in (meta.get("headings") or [])],
        retrieval_mode=retrieval_mode,  # type: ignore[arg-type]
        pipeline_id=pipeline_id,
        config_sha256=config_sha,
        page_content=text,
    )


def client_weighted_rrf(
    dense_chunks: list[RetrievedChunk],
    sparse_chunks: list[RetrievedChunk],
    *,
    dense_weight: float = 0.5,
    sparse_weight: float = 0.5,
    rrf_k: int = 60,
    top_k: int | None = None,
) -> list[RetrievedChunk]:
    """Deterministic weighted RRF fusion with canonical chunk_id ascending tie-breaking."""
    scores: dict[str, float] = {}
    by_cid: dict[str, RetrievedChunk] = {}

    for rank, c in enumerate(dense_chunks, start=1):
        by_cid.setdefault(c.chunk_id, c)
        scores[c.chunk_id] = scores.get(c.chunk_id, 0.0) + (dense_weight / (rrf_k + rank))

    for rank, c in enumerate(sparse_chunks, start=1):
        by_cid.setdefault(c.chunk_id, c)
        scores[c.chunk_id] = scores.get(c.chunk_id, 0.0) + (sparse_weight / (rrf_k + rank))

    ordered_ids = sorted(scores.keys(), key=lambda cid: (-round(scores[cid], 12), cid))
    if top_k is not None:
        ordered_ids = ordered_ids[:top_k]

    out: list[RetrievedChunk] = []
    for new_rank, cid in enumerate(ordered_ids, start=1):
        out.append(
            by_cid[cid].model_copy(
                update={"rank": new_rank, "score": round(scores[cid], 6)}
            )
        )
    return out


def corpus_aware_dedup(
    chunks: list[RetrievedChunk],
    *,
    is_pdf_suite: bool,
    non_pdf_max_per_doc: int = 2,
    final_limit: int = 8,
) -> list[RetrievedChunk]:
    """Granularity-safe dedup: (doc_id, page) for multi-page PDFs, bounded doc cap for TXT/HTML."""
    return dedup_ranked_chunks(
        chunks,
        max_per_doc=non_pdf_max_per_doc,
        pdf_page_dedup=is_pdf_suite,
        top_k=final_limit,
    )


def _gold_hit_in_chunks(q: EvalQuestion, chunks: list[RetrievedChunk]) -> float:
    if q.is_unanswerable:
        return 0.0
    if q.reference_pages:
        targets = {tuple(p) for p in q.reference_pages}
        return 1.0 if any((c.doc_id, c.page) in targets for c in chunks if c.page is not None) else 0.0
    if q.reference_doc_ids:
        targets_d = set(q.reference_doc_ids)
        return 1.0 if any(c.doc_id in targets_d for c in chunks) else 0.0
    return 0.0


def _score_variant_rows(
    questions_by_suite: dict[str, list[EvalQuestion]],
    per_suite_results: dict[str, list[dict[str, Any]]],
    *,
    tokenizer: EmbeddingTokenizer,
    context_budget: int = 3000,
) -> dict[str, Any]:
    """Compute per-suite and official-pooled retrieval + context-assembly metrics cleanly."""
    suite_summaries: dict[str, Any] = {}
    ans_rows_by_suite: dict[str, dict[str, dict[str, Any]]] = {}

    for sid in ALL_SUITES:
        qmap = {q.question_id: q for q in questions_by_suite[sid]}
        rows = per_suite_results[sid]
        ans_metrics: list[dict[str, float]] = []
        pool_hits: list[float] = []
        ctx_gold_hits: list[float] = []
        ctx_tokens: list[float] = []
        over_budget = 0
        lats: list[float] = []
        crash_count = 0
        per_q_scores: dict[str, dict[str, Any]] = {}

        for row in rows:
            q = qmap[row["question_id"]]
            status = row["status"]
            lats.append(float(row["latency_ms"]))
            if status != "ok":
                crash_count += 1
            pool_chunks: list[RetrievedChunk] = row["pool_chunks"]
            top8_chunks: list[RetrievedChunk] = row["final_chunks"]

            if top8_chunks:
                _, included, tok_cnt = assemble_context(
                    top8_chunks, tokenizer=tokenizer, max_context_tokens=context_budget
                )
            else:
                included, tok_cnt = [], 0
            if len(included) < len(top8_chunks):
                over_budget += 1
            ctx_tokens.append(float(tok_cnt))

            if not q.is_unanswerable:
                m = evaluate_retrieval_for_question(
                    q,
                    [c.doc_id for c in top8_chunks],
                    [(c.doc_id, c.page) for c in top8_chunks],
                    [1, 3, 5, 8],
                )
                p_hit = _gold_hit_in_chunks(q, pool_chunks)
                c_hit = _gold_hit_in_chunks(q, included)
                ans_metrics.append(m)
                pool_hits.append(p_hit)
                ctx_gold_hits.append(c_hit)
                per_q_scores[q.question_id] = {
                    **m,
                    "pool_hit": p_hit,
                    "context_gold_hit": c_hit,
                }
            else:
                per_q_scores[q.question_id] = {"context_tokens": float(tok_cnt)}

        ans_rows_by_suite[sid] = per_q_scores
        agg = aggregate_retrieval_metrics(ans_metrics)
        agg["pool_hit_at_prefetch"] = round(sum(pool_hits) / len(pool_hits), 4) if pool_hits else 0.0
        agg["context_gold_hit"] = (
            round(sum(ctx_gold_hits) / len(ctx_gold_hits), 4) if ctx_gold_hits else 0.0
        )
        suite_summaries[sid] = {
            "benchmark_status": (
                "provisional_pending_human_review"
                if sid in PROVISIONAL_SUITES
                else "official_approved"
            ),
            "questions": len(rows),
            "answerable_scored": len(ans_metrics),
            "query_token_limit_failures": crash_count,
            "metrics": agg,
            "context_tokens": compute_numeric_summary(ctx_tokens),
            "over_budget_rows": over_budget,
            "latency_ms": compute_numeric_summary(lats),
            "per_question": per_q_scores,
        }

    # Official pooled micro (TechQA + watsonx only; NEVER include provisional Redbooks!)
    off_ans_m = [
        suite_summaries[sid]["per_question"][qid]
        for sid in OFFICIAL_SUITES
        for qid, val in suite_summaries[sid]["per_question"].items()
        if "hit_rate@8" in val
    ]
    off_pool = aggregate_retrieval_metrics(off_ans_m)
    off_pool["pool_hit_at_prefetch"] = round(
        sum(m["pool_hit"] for m in off_ans_m) / len(off_ans_m), 4
    )
    off_pool["context_gold_hit"] = round(
        sum(m["context_gold_hit"] for m in off_ans_m) / len(off_ans_m), 4
    )
    off_toks = [
        tok
        for sid in OFFICIAL_SUITES
        for row in per_suite_results[sid]
        for tok in [
            assemble_context(
                row["final_chunks"], tokenizer=tokenizer, max_context_tokens=context_budget
            )[2]
            if row["final_chunks"]
            else 0
        ]
    ]
    off_lats = [float(r["latency_ms"]) for sid in OFFICIAL_SUITES for r in per_suite_results[sid]]
    official_pooled = {
        "suites_included": list(OFFICIAL_SUITES),
        "questions": sum(suite_summaries[sid]["questions"] for sid in OFFICIAL_SUITES),
        "answerable_scored": len(off_ans_m),
        "query_token_limit_failures": sum(
            suite_summaries[sid]["query_token_limit_failures"] for sid in OFFICIAL_SUITES
        ),
        "metrics": off_pool,
        "context_tokens": compute_numeric_summary([float(t) for t in off_toks]),
        "over_budget_rows": sum(suite_summaries[sid]["over_budget_rows"] for sid in OFFICIAL_SUITES),
        "latency_ms": compute_numeric_summary(off_lats),
    }

    return {
        "official_pooled": official_pooled,
        "suites": suite_summaries,
    }


def _compare_vs_control(
    control_eval: dict[str, Any],
    cand_eval: dict[str, Any],
) -> dict[str, Any]:
    """Paired statistical comparison (official pooled + provisional Redbooks separate) & gate eval."""
    off_ctrl_q: dict[str, dict[str, Any]] = {}
    off_cand_q: dict[str, dict[str, Any]] = {}
    for sid in OFFICIAL_SUITES:
        for qid, val in control_eval["suites"][sid]["per_question"].items():
            if "hit_rate@8" in val:
                off_ctrl_q[f"{sid}:{qid}"] = val
                off_cand_q[f"{sid}:{qid}"] = cand_eval["suites"][sid]["per_question"][qid]

    paired_off: dict[str, Any] = {}
    for metric, is_bin in (
        ("pool_hit", True),
        ("hit_rate@1", True),
        ("hit_rate@8", True),
        ("mrr@8", False),
        ("ndcg@8", False),
        ("context_gold_hit", True),
    ):
        paired_off[metric] = compute_paired_comparison(
            {k: float(v[metric]) for k, v in off_ctrl_q.items()},
            {k: float(v[metric]) for k, v in off_cand_q.items()},
            binary_metric=is_bin,
        )

    rb_ctrl_q = {
        qid: val
        for qid, val in control_eval["suites"]["redbooks_eval_v1"]["per_question"].items()
        if "hit_rate@8" in val
    }
    rb_cand_q = {
        qid: cand_eval["suites"]["redbooks_eval_v1"]["per_question"][qid]
        for qid in rb_ctrl_q
    }
    paired_rb: dict[str, Any] = {}
    for metric, is_bin in (
        ("pool_hit", True),
        ("hit_rate@1", True),
        ("hit_rate@8", True),
        ("mrr@8", False),
        ("context_gold_hit", True),
    ):
        paired_rb[metric] = compute_paired_comparison(
            {k: float(v[metric]) for k, v in rb_ctrl_q.items()},
            {k: float(v[metric]) for k, v in rb_cand_q.items()},
            binary_metric=is_bin,
        )

    ctrl_p95 = float(control_eval["official_pooled"]["latency_ms"]["p95"] or 0.0)
    cand_p95 = float(cand_eval["official_pooled"]["latency_ms"]["p95"] or 0.0)
    added_p95 = round(cand_p95 - ctrl_p95, 2)

    ctrl_tok = float(control_eval["official_pooled"]["context_tokens"]["mean"] or 0.0)
    cand_tok = float(cand_eval["official_pooled"]["context_tokens"]["mean"] or 0.0)
    delta_tok = round(cand_tok - ctrl_tok, 2)

    no_off_reg = float(paired_off["context_gold_hit"]["ci95_low"]) >= -0.005
    rb_losses = int(paired_rb["context_gold_hit"]["losses_v1"])
    rb_wins = int(paired_rb["context_gold_hit"]["wins_v1"])
    no_rb_loss = (rb_losses - rb_wins) <= 0 and rb_losses <= 1
    lat_ok = added_p95 <= 50.0

    pos_quality_ci = any(
        float(paired_off[m]["ci95_low"]) > 0.0
        for m in ("hit_rate@1", "hit_rate@8", "mrr@8", "context_gold_hit")
    )
    crash_fixed = (
        int(cand_eval["official_pooled"]["query_token_limit_failures"]) == 0
        and int(control_eval["official_pooled"]["query_token_limit_failures"]) > 0
        and float(paired_off["context_gold_hit"]["delta_v1_minus_v0"]) >= 0.0
    )
    tok_efficiency = (delta_tok <= -200.0) and float(paired_off["context_gold_hit"]["delta_v1_minus_v0"]) >= 0.0
    passes_gate = bool(no_off_reg and no_rb_loss and lat_ok and (pos_quality_ci or tok_efficiency or crash_fixed))

    return {
        "official_pooled_paired": paired_off,
        "provisional_redbooks_paired": paired_rb,
        "added_p95_latency_ms": added_p95,
        "delta_mean_context_tokens": delta_tok,
        "gate_checks": {
            "official_no_context_gold_regression": no_off_reg,
            "redbooks_no_net_page_loss": no_rb_loss,
            "added_p95_le_50ms": lat_ok,
            "positive_quality_ci_lower": pos_quality_ci,
            "material_token_efficiency_with_nonneg_quality": tok_efficiency,
            "long_query_crash_fixed_with_nonneg_quality": crash_fixed,
        },
        "passes_acceptance_gate": passes_gate,
    }


def _strip_per_q(eval_summary: dict[str, Any]) -> dict[str, Any]:
    return {
        "official_pooled": eval_summary["official_pooled"],
        "suites": {
            sid: {k: v for k, v in sval.items() if k != "per_question"}
            for sid, sval in eval_summary["suites"].items()
        },
    }


def _run_split_experiments(
    *,
    split: EvalSplit,
    cfg: EvalConfig,
    root: Path,
    client: QdrantClient,
    reg: dict[tuple[str, str], Any],
    tokenizer: EmbeddingTokenizer,
    dense_emb: CachedFastEmbedEmbeddings,
    sparse_emb: CachedBM25SparseEmbeddings,
    v1_cfg: Any,
    variants_to_run: set[str] | None = None,
) -> dict[str, Any]:
    """Execute paired retrieval variants on one authorized split (`dev` or `validation`)."""
    questions_by_suite = {
        sid: load_suite_questions(cfg.suites[sid], split, repo_root=root) for sid in ALL_SUITES
    }
    collections = {
        sid: reg[("v1_baseline", cfg.suites[sid].knowledge_corpus_id)].collection_name
        for sid in ALL_SUITES
    }
    dense_vec_name = v1_cfg.retrieval.dense_vector_name
    sparse_vec_name = v1_cfg.retrieval.sparse_vector_name or "sparse"
    cfg_sha = hashlib.sha256(json.dumps(v1_cfg.model_dump(), sort_keys=True).encode()).hexdigest()

    def _run_hybrid_qdrant(
        coll: str, dvec: list[float], svec: Any, prefetch_k: int, fusion_enum: models.Fusion, limit_k: int
    ) -> list[RetrievedChunk]:
        pts = client.query_points(
            collection_name=coll,
            prefetch=[
                models.Prefetch(using=dense_vec_name, query=dvec, limit=prefetch_k),
                models.Prefetch(
                    using=sparse_vec_name,
                    query=models.SparseVector(indices=svec.indices, values=svec.values),
                    limit=prefetch_k,
                ),
            ],
            query=models.FusionQuery(fusion=fusion_enum),
            limit=limit_k,
            with_payload=True,
            with_vectors=False,
        ).points
        return [
            point_to_retrieved_chunk(pt, rank=i, score=float(pt.score), config_sha=cfg_sha)
            for i, pt in enumerate(pts, start=1)
        ]

    def _run_single_leg_qdrant(
        coll: str, vec_name: str, q_vec: Any, limit_k: int
    ) -> list[RetrievedChunk]:
        pts = client.query_points(
            collection_name=coll,
            query=q_vec,
            using=vec_name,
            limit=limit_k,
            with_payload=True,
            with_vectors=False,
        ).points
        return [
            point_to_retrieved_chunk(pt, rank=i, score=float(pt.score), config_sha=cfg_sha)
            for i, pt in enumerate(pts, start=1)
        ]

    # Collect raw vectors + optional normalized vectors once per question
    all_target_variants = variants_to_run or {
        "v1_control",
        "prefetch_16_rrf",
        "prefetch_48_rrf",
        "prefetch_64_rrf",
        "fusion_dbsf",
        "fusion_wrrf_d65_s35_k60",
        "fusion_wrrf_d35_s65_k60",
        "fusion_wrrf_d50_s50_k30",
        "query_norm_long_only",
        "query_norm_all",
        "dedup_pdf_page_doc2",
        "dedup_pdf_page_doc1",
    }

    raw_rows_by_variant: dict[str, dict[str, list[dict[str, Any]]]] = {
        vid: {sid: [] for sid in ALL_SUITES} for vid in all_target_variants
    }

    for sid in ALL_SUITES:
        coll = collections[sid]
        is_pdf = sid in PROVISIONAL_SUITES
        qs = questions_by_suite[sid]
        print(f"[EXP-01A/{split}] Executing {sid} (n={len(qs)})...", flush=True)

        for q in qs:
            # 1) Embed raw query ONCE
            raw_dvec: list[float] | None = None
            raw_svec: Any | None = None
            raw_err = False
            t_emb0 = time.perf_counter()
            try:
                raw_dvec = dense_emb.embed_query(q.question)
                raw_svec = sparse_emb.embed_query(q.question)
            except EmbeddingTruncationError:
                raw_err = True
            raw_emb_ms = (time.perf_counter() - t_emb0) * 1000.0

            # 2) Same-run paired V1 control (prefetch=24, RRF, top8)
            t_ctrl0 = time.perf_counter()
            if raw_err:
                ctrl_pool: list[RetrievedChunk] = []
                ctrl_status = "query_token_limit"
                ctrl_ms = round(raw_emb_ms, 2)
            else:
                assert raw_dvec is not None and raw_svec is not None
                ctrl_pool = _run_hybrid_qdrant(coll, raw_dvec, raw_svec, 24, models.Fusion.RRF, 24)
                ctrl_status = "ok"
                ctrl_ms = round(raw_emb_ms + (time.perf_counter() - t_ctrl0) * 1000.0, 2)

            if "v1_control" in raw_rows_by_variant:
                raw_rows_by_variant["v1_control"][sid].append(
                    {
                        "question_id": q.question_id,
                        "status": ctrl_status,
                        "latency_ms": ctrl_ms,
                        "pool_chunks": ctrl_pool,
                        "final_chunks": ctrl_pool[:8],
                    }
                )

            # Track A1: Prefetch sweep
            for vid, pk in (("prefetch_16_rrf", 16), ("prefetch_48_rrf", 48), ("prefetch_64_rrf", 64)):
                if vid not in raw_rows_by_variant:
                    continue
                if raw_err:
                    raw_rows_by_variant[vid][sid].append(
                        {"question_id": q.question_id, "status": "query_token_limit", "latency_ms": round(raw_emb_ms, 2), "pool_chunks": [], "final_chunks": []}
                    )
                    continue
                t0 = time.perf_counter()
                pool = _run_hybrid_qdrant(coll, raw_dvec, raw_svec, pk, models.Fusion.RRF, pk)  # type: ignore[arg-type]
                ms = round(raw_emb_ms + (time.perf_counter() - t0) * 1000.0, 2)
                raw_rows_by_variant[vid][sid].append(
                    {"question_id": q.question_id, "status": "ok", "latency_ms": ms, "pool_chunks": pool, "final_chunks": pool[:8]}
                )

            # Track A2: DBSF native fusion
            if "fusion_dbsf" in raw_rows_by_variant:
                if raw_err:
                    raw_rows_by_variant["fusion_dbsf"][sid].append(
                        {"question_id": q.question_id, "status": "query_token_limit", "latency_ms": round(raw_emb_ms, 2), "pool_chunks": [], "final_chunks": []}
                    )
                else:
                    t0 = time.perf_counter()
                    pool = _run_hybrid_qdrant(coll, raw_dvec, raw_svec, 24, models.Fusion.DBSF, 24)  # type: ignore[arg-type]
                    ms = round(raw_emb_ms + (time.perf_counter() - t0) * 1000.0, 2)
                    raw_rows_by_variant["fusion_dbsf"][sid].append(
                        {"question_id": q.question_id, "status": "ok", "latency_ms": ms, "pool_chunks": pool, "final_chunks": pool[:8]}
                    )

            # Track A2: Client-side Weighted RRF (query dense top-24 and sparse top-24 once)
            wrrf_vids = [
                v for v in ("fusion_wrrf_d65_s35_k60", "fusion_wrrf_d35_s65_k60", "fusion_wrrf_d50_s50_k30")
                if v in raw_rows_by_variant
            ]
            if wrrf_vids:
                if raw_err:
                    for vid in wrrf_vids:
                        raw_rows_by_variant[vid][sid].append(
                            {"question_id": q.question_id, "status": "query_token_limit", "latency_ms": round(raw_emb_ms, 2), "pool_chunks": [], "final_chunks": []}
                        )
                else:
                    t0 = time.perf_counter()
                    d_hits = _run_single_leg_qdrant(coll, dense_vec_name, raw_dvec, 24)
                    s_hits = _run_single_leg_qdrant(
                        coll,
                        sparse_vec_name,
                        models.SparseVector(indices=raw_svec.indices, values=raw_svec.values),  # type: ignore[union-attr]
                        24,
                    )
                    q_ms = (time.perf_counter() - t0) * 1000.0
                    params = {
                        "fusion_wrrf_d65_s35_k60": (0.65, 0.35, 60),
                        "fusion_wrrf_d35_s65_k60": (0.35, 0.65, 60),
                        "fusion_wrrf_d50_s50_k30": (0.50, 0.50, 30),
                    }
                    for vid in wrrf_vids:
                        dw, sw, rk = params[vid]
                        tf0 = time.perf_counter()
                        fused_pool = client_weighted_rrf(d_hits, s_hits, dense_weight=dw, sparse_weight=sw, rrf_k=rk)
                        tot_ms = round(raw_emb_ms + q_ms + (time.perf_counter() - tf0) * 1000.0, 2)
                        raw_rows_by_variant[vid][sid].append(
                            {"question_id": q.question_id, "status": "ok", "latency_ms": tot_ms, "pool_chunks": fused_pool, "final_chunks": fused_pool[:8]}
                        )

            # Track A3: Deterministic query normalization
            if "query_norm_long_only" in raw_rows_by_variant:
                d_txt, s_txt, changed = normalize_query_text(q.question, mode="long_only", tokenizer=tokenizer)
                if not changed and not raw_err:
                    raw_rows_by_variant["query_norm_long_only"][sid].append(
                        {"question_id": q.question_id, "status": ctrl_status, "latency_ms": ctrl_ms, "pool_chunks": ctrl_pool, "final_chunks": ctrl_pool[:8]}
                    )
                else:
                    t0 = time.perf_counter()
                    ndvec = dense_emb.embed_query(d_txt)
                    nsvec = sparse_emb.embed_query(s_txt)
                    pool = _run_hybrid_qdrant(coll, ndvec, nsvec, 24, models.Fusion.RRF, 24)
                    ms = round((time.perf_counter() - t0) * 1000.0, 2)
                    raw_rows_by_variant["query_norm_long_only"][sid].append(
                        {"question_id": q.question_id, "status": "ok", "latency_ms": ms, "pool_chunks": pool, "final_chunks": pool[:8]}
                    )

            if "query_norm_all" in raw_rows_by_variant:
                d_txt, s_txt, changed = normalize_query_text(q.question, mode="normalize_all", tokenizer=tokenizer)
                if not changed and not raw_err:
                    raw_rows_by_variant["query_norm_all"][sid].append(
                        {"question_id": q.question_id, "status": ctrl_status, "latency_ms": ctrl_ms, "pool_chunks": ctrl_pool, "final_chunks": ctrl_pool[:8]}
                    )
                else:
                    t0 = time.perf_counter()
                    ndvec = dense_emb.embed_query(d_txt)
                    nsvec = sparse_emb.embed_query(s_txt)
                    pool = _run_hybrid_qdrant(coll, ndvec, nsvec, 24, models.Fusion.RRF, 24)
                    ms = round((time.perf_counter() - t0) * 1000.0, 2)
                    raw_rows_by_variant["query_norm_all"][sid].append(
                        {"question_id": q.question_id, "status": "ok", "latency_ms": ms, "pool_chunks": pool, "final_chunks": pool[:8]}
                    )

            # Track A4: Corpus-aware deduplication on same-run V1 top-16 candidate pool
            for vid, max_non_pdf in (("dedup_pdf_page_doc2", 2), ("dedup_pdf_page_doc1", 1)):
                if vid not in raw_rows_by_variant:
                    continue
                if raw_err:
                    raw_rows_by_variant[vid][sid].append(
                        {"question_id": q.question_id, "status": "query_token_limit", "latency_ms": round(raw_emb_ms, 2), "pool_chunks": [], "final_chunks": []}
                    )
                else:
                    td0 = time.perf_counter()
                    deduped = corpus_aware_dedup(
                        ctrl_pool[:16],
                        is_pdf_suite=is_pdf,
                        non_pdf_max_per_doc=max_non_pdf,
                        final_limit=8,
                    )
                    ms = round(ctrl_ms + (time.perf_counter() - td0) * 1000.0, 2)
                    raw_rows_by_variant[vid][sid].append(
                        {"question_id": q.question_id, "status": "ok", "latency_ms": ms, "pool_chunks": ctrl_pool, "final_chunks": deduped}
                    )

    evals = {
        vid: _score_variant_rows(questions_by_suite, raw_rows_by_variant[vid], tokenizer=tokenizer)
        for vid in all_target_variants
    }
    ctrl_eval = evals["v1_control"]
    comparisons = {
        vid: _compare_vs_control(ctrl_eval, ev)
        for vid, ev in evals.items()
        if vid != "v1_control"
    }
    return {
        "split": split,
        "held_out_locked": True,
        "llm_calls": 0,
        "cost_usd": 0.0,
        "control": _strip_per_q(ctrl_eval),
        "candidates": {
            vid: {**_strip_per_q(ev), "paired_vs_v1_control": comparisons[vid]}
            for vid, ev in evals.items()
            if vid != "v1_control"
        },
        "_raw_evals": evals,
        "_raw_rows": raw_rows_by_variant,
    }


def run_exp01a(
    *,
    repo_root: Path | None = None,
    output_json: Path = Path("reports/experiments/exp01a_retrieval_v1.json"),
    output_md: Path = Path("reports/experiments/exp01a_retrieval_report_current.md"),
) -> dict[str, Any]:
    """Execute full EXP-01A dev ablations + untouched validation confirmation ($0.00, 0 LLM)."""
    root = (repo_root or Path.cwd()).resolve()
    register_codex_rejected_experiments(repo_root=root)

    cfg = load_eval_config(root / "configs" / "eval.v1.yaml")
    verify_eval_config(root / "configs" / "eval.v1.yaml", repo_root=root)
    v1_cfg = load_baseline_config(root / cfg.v1_config)
    reg = load_collection_registry(root)

    client = QdrantClient(url=get_settings().qdrant_url, timeout=30.0, check_compatibility=False)
    tokenizer = EmbeddingTokenizer(
        v1_cfg.embedding.model_name, max_input_tokens=v1_cfg.embedding.max_input_tokens
    )
    dense_emb = CachedFastEmbedEmbeddings(
        model_name=v1_cfg.embedding.model_name, tokenizer=tokenizer, cache=None
    )
    sparse_emb = CachedBM25SparseEmbeddings(
        model_name=v1_cfg.retrieval.sparse_model_name or "Qdrant/bm25", cache=None
    )

    t0 = time.perf_counter()
    dev_res = _run_split_experiments(
        split="dev",
        cfg=cfg,
        root=root,
        client=client,
        reg=reg,
        tokenizer=tokenizer,
        dense_emb=dense_emb,
        sparse_emb=sparse_emb,
        v1_cfg=v1_cfg,
    )

    # Identify individual dev gate winners cleanly for Track A5 combination & Track A6 validation
    passing_dev = [
        vid
        for vid, cdata in dev_res["candidates"].items()
        if cdata["paired_vs_v1_control"]["passes_acceptance_gate"]
    ]

    # Select representative passing combination if >=2 distinct tracks passed (or top candidates for validation confirmation)
    combo_report: dict[str, Any] | None = None
    best_by_track: dict[str, str] = {}
    track_groups = {
        "A1_prefetch": ["prefetch_16_rrf", "prefetch_48_rrf", "prefetch_64_rrf"],
        "A2_fusion": [
            "fusion_dbsf",
            "fusion_wrrf_d65_s35_k60",
            "fusion_wrrf_d35_s65_k60",
            "fusion_wrrf_d50_s50_k30",
        ],
        "A3_query_norm": ["query_norm_long_only", "query_norm_all"],
        "A4_dedup": ["dedup_pdf_page_doc2", "dedup_pdf_page_doc1"],
    }
    for trk, vids in track_groups.items():
        passing_in_trk = [v for v in vids if v in passing_dev]
        if passing_in_trk:
            best_by_track[trk] = max(
                passing_in_trk,
                key=lambda v: (
                    dev_res["candidates"][v]["paired_vs_v1_control"]["official_pooled_paired"][
                        "context_gold_hit"
                    ]["delta_v1_minus_v0"],
                    dev_res["candidates"][v]["paired_vs_v1_control"]["official_pooled_paired"][
                        "mrr@8"
                    ]["delta_v1_minus_v0"],
                ),
            )

    # Check if Track A3 (query_norm) and Track A4 (corpus_aware_dedup) both passed -> combine cleanly on dev!
    if "A3_query_norm" in best_by_track and "A4_dedup" in best_by_track:
        q_vid = best_by_track["A3_query_norm"]
        d_vid = best_by_track["A4_dedup"]
        max_npdf = 2 if d_vid == "dedup_pdf_page_doc2" else 1
        combo_rows: dict[str, list[dict[str, Any]]] = {}
        for sid in ALL_SUITES:
            is_pdf = sid in PROVISIONAL_SUITES
            combo_rows[sid] = []
            for r in dev_res["_raw_rows"][q_vid][sid]:
                td0 = time.perf_counter()
                ded = corpus_aware_dedup(
                    r["pool_chunks"][:16],
                    is_pdf_suite=is_pdf,
                    non_pdf_max_per_doc=max_npdf,
                    final_limit=8,
                )
                combo_rows[sid].append(
                    {
                        "question_id": r["question_id"],
                        "status": r["status"],
                        "latency_ms": round(float(r["latency_ms"]) + (time.perf_counter() - td0) * 1000.0, 2),
                        "pool_chunks": r["pool_chunks"],
                        "final_chunks": ded,
                    }
                )
        q_by_s = {sid: load_suite_questions(cfg.suites[sid], "dev", repo_root=root) for sid in ALL_SUITES}
        combo_eval = _score_variant_rows(q_by_s, combo_rows, tokenizer=tokenizer)
        combo_comp = _compare_vs_control(dev_res["_raw_evals"]["v1_control"], combo_eval)
        combo_report = {
            "combo_id": f"{q_vid}__{d_vid}",
            "components": [q_vid, d_vid],
            **_strip_per_q(combo_eval),
            "paired_vs_v1_control": combo_comp,
        }

    # Track A6: Confirm passing candidates + top runner-up on untouched VALIDATION split!
    val_variants = {"v1_control", *passing_dev}
    if len(val_variants) == 1:
        # Even if zero passed dev gate, test top candidate on validation cleanly to verify behavior
        top_cand = max(
            dev_res["candidates"].keys(),
            key=lambda v: dev_res["candidates"][v]["paired_vs_v1_control"][
                "official_pooled_paired"
            ]["mrr@8"]["delta_v1_minus_v0"],
        )
        val_variants.add(top_cand)

    val_res = _run_split_experiments(
        split="validation",
        cfg=cfg,
        root=root,
        client=client,
        reg=reg,
        tokenizer=tokenizer,
        dense_emb=dense_emb,
        sparse_emb=sparse_emb,
        v1_cfg=v1_cfg,
        variants_to_run=val_variants,
    )

    decisions: list[dict[str, Any]] = []
    for vid, cdata in dev_res["candidates"].items():
        p_dev = bool(cdata["paired_vs_v1_control"]["passes_acceptance_gate"])
        val_entry = val_res["candidates"].get(vid)
        p_val = (
            bool(val_entry["paired_vs_v1_control"]["passes_acceptance_gate"])
            if val_entry
            else None
        )
        if p_dev and p_val:
            status: Any = "adopted_candidate_for_v2"
            reason = "Passed pre-registered dev gate and confirmed with zero regression on untouched validation."
        elif p_dev and p_val is False:
            status = "rejected"
            reason = "Passed dev gate but failed confirmation on untouched validation split."
        else:
            status = "rejected"
            reason = "Failed pre-registered dev acceptance thresholds vs same-run paired V1 control."

        dec = AdoptionDecision(
            experiment_id="EXP-01A",
            variant_id=vid,
            status=status,
            passes_dev_gate=p_dev,
            passes_validation_gate=p_val,
            rationale=reason,
        )
        decisions.append(dec.model_dump())

    proposal = ExperimentProposal(
        experiment_id="EXP-01A",
        track="retrieval_optimization",
        hypothesis=(
            "Tuning prefetch depth, fusion weights/DBSF, deterministic query normalization, and "
            "corpus-aware deduplication over V1 can improve Hit@1/Hit@8/context recall or token "
            "efficiency with <=50 ms added p95 latency and 0 Redbooks page losses."
        ),
        observed_baseline_evidence={
            "official_pooled_v1_hit8": 0.6697,
            "official_pooled_v1_hit1": 0.4625,
            "techqa_long_query_failures": ["DEV_Q067", "DEV_Q152", "TRAIN_Q083"],
            "codex_v1_pool_hit24": 0.7658,
        },
        single_variable_changed="Isolated per-track retrieval parameter over frozen V1",
        split_evaluated="dev",
        primary_metrics=[
            "pool_hit_at_prefetch",
            "hit_rate@1",
            "hit_rate@8",
            "mrr@8",
            "ndcg@8",
            "context_gold_hit",
            "mean_context_tokens",
            "p95_latency_ms",
        ],
        pinned_configs={
            "v1_config": cfg.v1_config,
            "eval_config": "configs/eval.v1.yaml",
            "experiment_config": "configs/experiments/exp01a_retrieval.v1.yaml",
        },
    )

    report = {
        "report_version": "v1",
        "experiment_id": "EXP-01A",
        "task_id": "TASK-EXP-01",
        "generated_at": utc_now(),
        "held_out_locked": True,
        "held_out_accessed": False,
        "llm_calls": 0,
        "cost_usd": 0.0,
        "wall_time_s": round(time.perf_counter() - t0, 2),
        "qdrant_compatibility": {
            "server_version": "1.13.4",
            "client_version": "1.15.1",
            "native_fusions": ["RRF", "DBSF"],
            "weighted_rrf_implementation": "client_side_deterministic_weighted_rrf",
        },
        "proposal": proposal.model_dump(),
        "dev_results": {
            "control": dev_res["control"],
            "candidates": dev_res["candidates"],
        },
        "dev_combination": combo_report,
        "untouched_validation_confirmation": {
            "control": val_res["control"],
            "candidates": val_res["candidates"],
        },
        "decisions": decisions,
    }

    out_j = output_json if output_json.is_absolute() else (root / output_json)
    atomic_write_json(out_j, report)

    md_lines = [
        "# EXP-01A: Zero-LLM Retrieval Optimization Ablations (TASK-EXP-01)",
        "",
        f"- **Generated:** {report['generated_at']} | **Cost:** `$0.00` (`0` LLM calls) | **Wall Time:** `{report['wall_time_s']}s`",
        "- **Held-out Split:** Locked & Untouched | **Control:** Same-run paired `v1_baseline` (`prefetch=24, RRF, top_k=8`)",
        "",
        "## 1. Dev Ablations (`n=522`, Official Pooled `n=333`, Provisional Redbooks `n=33`)",
        "",
        "| Variant | Off Pool@K | Off Hit@1 | Off Hit@8 (Δ) | Off MRR@8 | Off Ctx Gold (Δ) | Off Mean Tok | RB Page Ctx Δ (W/L) | +p95 ms | Gate |",
        "|---|---:|---:|---|---:|---|---:|---|---:|---|",
    ]
    c_off = dev_res["control"]["official_pooled"]
    md_lines.append(
        f"| `v1_control` | {c_off['metrics']['pool_hit_at_prefetch']:.4f} | {c_off['metrics']['hit_rate@1']:.4f} | "
        f"{c_off['metrics']['hit_rate@8']:.4f} (ctrl) | {c_off['metrics']['mrr@8']:.4f} | "
        f"{c_off['metrics']['context_gold_hit']:.4f} (ctrl) | {c_off['context_tokens']['mean']:.1f} | "
        f"{dev_res['control']['suites']['redbooks_eval_v1']['metrics']['context_gold_hit']:.4f} (ctrl) | 0.0 | control |"
    )
    for vid, cd in dev_res["candidates"].items():
        om = cd["official_pooled"]["metrics"]
        pv = cd["paired_vs_v1_control"]
        po = pv["official_pooled_paired"]
        pr = pv["provisional_redbooks_paired"]
        md_lines.append(
            f"| `{vid}` | {om['pool_hit_at_prefetch']:.4f} | {om['hit_rate@1']:.4f} | "
            f"{om['hit_rate@8']:.4f} ({po['hit_rate@8']['delta_v1_minus_v0']:+.4f}) | {om['mrr@8']:.4f} | "
            f"{om['context_gold_hit']:.4f} ({po['context_gold_hit']['delta_v1_minus_v0']:+.4f}) | "
            f"{cd['official_pooled']['context_tokens']['mean']:.1f} | "
            f"{pr['context_gold_hit']['delta_v1_minus_v0']:+.4f} ({pr['context_gold_hit']['wins_v1']}/{pr['context_gold_hit']['losses_v1']}) | "
            f"{pv['added_p95_latency_ms']:+.1f} | {'PASS' if pv['passes_acceptance_gate'] else 'FAIL'} |"
        )

    if combo_report:
        cm = combo_report["official_pooled"]["metrics"]
        cpv = combo_report["paired_vs_v1_control"]
        cpo = cpv["official_pooled_paired"]
        cpr = cpv["provisional_redbooks_paired"]
        md_lines.extend(
            [
                "",
                "## 2. Combined Passing Candidates (`dev`)",
                "",
                (
                    f"- **`{combo_report['combo_id']}`:** Hit@1 `{cm['hit_rate@1']:.4f}` ({cpo['hit_rate@1']['delta_v1_minus_v0']:+.4f}), "
                    f"Hit@8 `{cm['hit_rate@8']:.4f}` ({cpo['hit_rate@8']['delta_v1_minus_v0']:+.4f}), "
                    f"Ctx Gold `{cm['context_gold_hit']:.4f}` ({cpo['context_gold_hit']['delta_v1_minus_v0']:+.4f}), "
                    f"Mean Tok `{combo_report['official_pooled']['context_tokens']['mean']:.1f}`, "
                    f"RB Page Ctx `{cpr['context_gold_hit']['delta_v1_minus_v0']:+.4f}`, Gate `{'PASS' if cpv['passes_acceptance_gate'] else 'FAIL'}`."
                ),
            ]
        )

    md_lines.extend(
        [
            "",
            "## 3. Untouched Validation Confirmation (`n=276`: `228` TechQA + `18` watsonx + `30` provisional Redbooks)",
            "",
            "| Variant | Off Hit@1 (Δ) | Off Hit@8 (Δ) | Off MRR@8 (Δ) | Off Ctx Gold (Δ) | Off Mean Tok | RB Page Ctx Δ (W/L) | Val Gate |",
            "|---|---|---|---|---|---:|---|---|",
        ]
    )
    vc = val_res["control"]["official_pooled"]
    md_lines.append(
        f"| `v1_control` | {vc['metrics']['hit_rate@1']:.4f} | {vc['metrics']['hit_rate@8']:.4f} | "
        f"{vc['metrics']['mrr@8']:.4f} | {vc['metrics']['context_gold_hit']:.4f} | {vc['context_tokens']['mean']:.1f} | "
        f"{val_res['control']['suites']['redbooks_eval_v1']['metrics']['context_gold_hit']:.4f} | control |"
    )
    for vid, cd in val_res["candidates"].items():
        om = cd["official_pooled"]["metrics"]
        pv = cd["paired_vs_v1_control"]
        po = pv["official_pooled_paired"]
        pr = pv["provisional_redbooks_paired"]
        md_lines.append(
            f"| `{vid}` | {om['hit_rate@1']:.4f} ({po['hit_rate@1']['delta_v1_minus_v0']:+.4f}) | "
            f"{om['hit_rate@8']:.4f} ({po['hit_rate@8']['delta_v1_minus_v0']:+.4f}) | "
            f"{om['mrr@8']:.4f} ({po['mrr@8']['delta_v1_minus_v0']:+.4f}) | "
            f"{om['context_gold_hit']:.4f} ({po['context_gold_hit']['delta_v1_minus_v0']:+.4f}) | "
            f"{cd['official_pooled']['context_tokens']['mean']:.1f} | "
            f"{pr['context_gold_hit']['delta_v1_minus_v0']:+.4f} ({pr['context_gold_hit']['wins_v1']}/{pr['context_gold_hit']['losses_v1']}) | "
            f"{'PASS' if pv['passes_acceptance_gate'] else 'FAIL'} |"
        )

    out_m = output_md if output_md.is_absolute() else (root / output_md)
    atomic_write_text(out_m, "\n".join(md_lines) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Execute EXP-01A retrieval optimization ablations.")
    parser.parse_args(argv)
    rep = run_exp01a()
    print(
        json.dumps(
            {
                "experiment_id": rep["experiment_id"],
                "wall_time_s": rep["wall_time_s"],
                "cost_usd": rep["cost_usd"],
                "adopted_candidates": [
                    d["variant_id"] for d in rep["decisions"] if d["status"] == "adopted_candidate_for_v2"
                ],
                "dev_passing": [
                    d["variant_id"] for d in rep["decisions"] if d["passes_dev_gate"]
                ],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
