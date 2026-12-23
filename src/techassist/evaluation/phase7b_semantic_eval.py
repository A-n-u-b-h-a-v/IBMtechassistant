"""Phase 7B Bounded Matched Semantic Evaluation across V0, V1, V1.2, and V2 Candidate."""

from __future__ import annotations

import argparse
import gc
import json
import os
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from qdrant_client import QdrantClient, models

from techassist.chunking.chunker import EmbeddingTruncationError
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.evaluation.baseline_stats import compute_paired_comparison
from techassist.evaluation.cache import sha256_text
from techassist.evaluation.calibrate_judge import compute_spearman_rho
from techassist.evaluation.circuit_breaker import (
    ProviderCircuitBreaker,
    ProviderQuotaCircuitOpenError,
)
from techassist.evaluation.judge_v2 import GeminiDecisionsJudgeV2, deterministic_citation_precheck
from techassist.evaluation.metrics import (
    aggregate_retrieval_metrics,
    compute_citation_metrics,
    compute_token_f1_em,
    evaluate_retrieval_for_question,
)
from techassist.evaluation.models import EvalConfig, EvalQuestion
from techassist.evaluation.ragas_adapter import run_ragas_evaluation
from techassist.evaluation.run_baseline_v0_v1 import (
    ALL_SUITES,
    OFFICIAL_SUITES,
    load_suite_questions,
    sample_representative_dev,
)
from techassist.experiments.gemini_decisions import (
    DecisionResponseCache,
    GeminiDecisionsClient,
    GeminiDecisionsError,
    load_gemini_api_key,
)
from techassist.experiments.v2_phase6_full_corpus_eval import _verify_frozen_collections
from techassist.indexing.embeddings import (
    CachedBM25SparseEmbeddings,
    CachedFastEmbedEmbeddings,
    SQLiteEmbeddingCache,
)
from techassist.indexing.ollama_embeddings import OllamaVoyageEmbeddings
from techassist.indexing.rerankers import dedup_ranked_chunks
from techassist.indexing.technical_bm25 import TechnicalBM25Index
from techassist.llm.adapter import PinnedChatModel
from techassist.rag.models import RetrievedChunk
from techassist.rag.pipeline import load_baseline_config, load_llm_pin_config
from techassist.rag.prompts import (
    PROMPT_VERSION,
    assemble_context,
    build_grounded_prompt,
    compute_prompt_sha256,
    config_sha256,
    is_abstention,
)


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _p50_p95(vals: list[float]) -> dict[str, float]:
    if not vals:
        return {"p50_ms": 0.0, "p95_ms": 0.0}
    s = sorted(vals)
    idx95 = min(len(s) - 1, max(0, int(0.95 * (len(s) - 1))))
    return {"p50_ms": round(statistics.median(s), 2), "p95_ms": round(s[idx95], 2)}


def _cid_from_pt(pt: Any) -> str:
    return str(((pt.payload or {}).get("metadata") or {}).get("chunk_id") or pt.id)


def _chunk_from_pt(pt: Any, *, corpus_id: str, cfg_sha: str, pipeline_id: str) -> RetrievedChunk:
    pl = pt.payload or {}
    meta = pl.get("metadata") or {}
    return RetrievedChunk(
        rank=1,
        score=float(getattr(pt, "score", 0.0) or 0.0),
        chunk_id=str(meta.get("chunk_id") or pt.id),
        doc_id=str(meta.get("doc_id") or ""),
        evidence_id=str(meta.get("evidence_id") or "unknown"),
        corpus_id=str(meta.get("corpus_id") or corpus_id),
        dataset_version=str(meta.get("dataset_version") or "v1.1"),
        source_format=meta.get("source_format", "txt"),
        page=meta.get("page"),
        section=meta.get("section"),
        passage_id=meta.get("passage_id"),
        headings=[str(h) for h in (meta.get("headings") or [])],
        retrieval_mode="hybrid_rrf",
        pipeline_id=pipeline_id,
        config_sha256=cfg_sha,
        page_content=str(pl.get("page_content") or ""),
    )


def _load_sample_72(repo_root: Path, eval_cfg: EvalConfig) -> list[EvalQuestion]:
    out: list[EvalQuestion] = []
    for sid in ALL_SUITES:
        out.extend(
            sample_representative_dev(
                load_suite_questions(eval_cfg.suites[sid], "dev", repo_root=repo_root),
                eval_cfg.suites[sid].representative_dev_sample_size,
                seed=eval_cfg.execution.seed,
            )
        )
    return out


def _load_verified_historical_traces(
    repo_root: Path,
    *,
    condition: str,
    sample_qs: list[EvalQuestion],
) -> list[dict[str, Any]]:
    """Reuse compatible historical answers; mark reconstructed contexts as inexact."""
    s2_dir = repo_root / ".cache" / "evaluation" / "baseline_v0_v1" / "stage2_generation"
    cur_prompt_sha = compute_prompt_sha256()
    config_path = repo_root / "configs" / f"{condition}.yaml"
    expected_config_sha = config_sha256(load_baseline_config(config_path).model_dump())
    by_key: dict[tuple[str, str], dict[str, Any]] = {}
    for p in sorted(s2_dir.glob(f"*__{condition}.jsonl")):
        for ln in p.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                r = json.loads(ln)
                by_key[(str(r["suite_id"]), str(r["question_id"]))] = r

    records: list[dict[str, Any]] = []
    for q in sample_qs:
        r = by_key.get((q.suite_id, q.question_id))
        if r is None:
            records.append(
                {
                    "condition": condition,
                    "suite_id": q.suite_id,
                    "question_id": q.question_id,
                    "retrieval_status": "missing_historical_trace",
                    "completion_status": "infra_error",
                    "packed_context": "",
                    "answer": "",
                    "reused_historical": False,
                }
            )
            continue
        if (r.get("model_id") != "sensenova-6.8-flash-lite"
                or r.get("prompt_hash") != cur_prompt_sha
                or r.get("pipeline_config_sha256") != expected_config_sha):
            raise RuntimeError(
                f"Historical trace incompatibility for {condition}/{q.question_id}: "
                "model, prompt, or configuration identity differs"
            )
        chunks = list(r.get("included_chunk_texts") or [])
        exact_context = r.get("packed_context")
        context_exact = isinstance(exact_context, str) and sha256_text(exact_context) == r.get("context_hash")
        packed_ctx = exact_context if context_exact else "\n\n".join(f"[S{i}] {str(txt).strip()}" for i, txt in enumerate(chunks, start=1))
        ret_ok = bool(chunks) and str(r.get("completion_status")) in {"complete", "ok"}
        records.append(
            {
                "condition": condition,
                "suite_id": q.suite_id,
                "question_id": q.question_id,
                "is_unanswerable": bool(q.is_unanswerable),
                "retrieval_status": "ok" if chunks else "failed_query_token_limit",
                "completion_status": "complete" if ret_ok else str(r.get("completion_status") or "infra_error"),
                "abstained": bool(r.get("abstained", False)),
                "packed_context": packed_ctx,
                "packed_context_exact": context_exact,
                "retrieval_ids_are_supplied": "raw_retrieved_doc_ids" not in r,
                "answer": str(r.get("answer") or ""),
                "retrieved_doc_ids": list(r.get("raw_retrieved_doc_ids", r.get("retrieved_doc_ids")) or []),
                "supplied_doc_ids": list(r.get("retrieved_doc_ids") or []),
                "retrieved_pages": [tuple(p) for p in (r.get("raw_retrieved_pages", r.get("retrieved_pages")) or [])],
                "supplied_pages": list(r.get("retrieved_pages") or []),
                "gold_in_assembled_context": r.get("gold_in_assembled_context"),
                "citation_doc_precision": r.get("citation_doc_precision"),
                "invalid_citation_refs": list(r.get("invalid_citation_refs") or []),
                "token_f1": float(r.get("token_f1") or 0.0),
                "prompt_tokens": int(r.get("prompt_tokens") or 0),
                "completion_tokens": int(r.get("completion_tokens") or 0),
                "generation_latency_ms": float(r.get("generation_latency_ms") or 0.0),
                "retrieval_latency_ms": float(r.get("retrieval_latency_ms") or 0.0),
                "retry_count": 0,
                "reused_historical": True,
                "cost_usd": 0.0,
            }
        )
    return records


def _run_live_generation_condition(
    *,
    repo_root: Path,
    condition: str,
    sample_qs: list[EvalQuestion],
    eval_cfg: EvalConfig,
    client: QdrantClient,
    emb_cache: SQLiteEmbeddingCache,
    bge_tok: EmbeddingTokenizer,
) -> list[dict[str, Any]]:
    """Run resumable live retrieval + SenseNova generation for v1_2_fixed or v2_candidate."""
    if condition == "v1_2_fixed":
        from techassist.evaluation.phase9a_runner import run_shared_dev_condition
        return run_shared_dev_condition(repo_root, condition, sample_qs, eval_cfg.suites, client=client)

    cp_path = repo_root / ".cache" / "evaluation" / "phase7b" / f"{condition}.jsonl"
    cp_path.parent.mkdir(parents=True, exist_ok=True)
    cached_by_key: dict[tuple[str, str], dict[str, Any]] = {}
    if cp_path.is_file():
        for ln in cp_path.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                row = json.loads(ln)
                if row.get("completion_status") in {"complete", "failed_query_token_limit"}:
                    cached_by_key[(str(row["suite_id"]), str(row["question_id"]))] = row

    pending = [q for q in sample_qs if (q.suite_id, q.question_id) not in cached_by_key]
    if pending:
        v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
        cfg_sha = config_sha256(v12_cfg.model_dump())
        reg_path = (
            repo_root / "configs" / "collections.v1.2.yaml"
            if condition == "v1_2_fixed"
            else repo_root / "configs" / "collections.v2_cand.yaml"
        )
        reg_key = "v1_2_fixed" if condition == "v1_2_fixed" else "v2_cand_voyage1024"
        reg = yaml.safe_load(reg_path.read_text(encoding="utf-8"))["collections"][reg_key]

        bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)
        v1024_emb = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=emb_cache)
        sparse_emb = CachedBM25SparseEmbeddings(cache=emb_cache)

        llm_pin = load_llm_pin_config(repo_root / "configs" / "llm_pin.yaml")
        api_key = get_settings().freellmapi_api_key
        if api_key is None:
            raise RuntimeError("FREELLMAPI_API_KEY is required for live Phase 7B generation.")
        chat_model = PinnedChatModel(config=llm_pin, api_key=api_key.get_secret_value())
        prompt_tpl = build_grounded_prompt()
        breaker = ProviderCircuitBreaker(
            provider=llm_pin.provider_name,
            model_id=llm_pin.model_id,
            consecutive_limit_threshold=3,
            trip_immediately_on_provider_limit=True,
        )

        # Build TechnicalBM25Index lazily per suite only for v2_candidate
        tech_idx_cache: dict[str, tuple[TechnicalBM25Index, dict[str, RetrievedChunk]]] = {}

        def _get_tech(sid: str) -> tuple[TechnicalBM25Index, dict[str, RetrievedChunk]]:
            if sid not in tech_idx_cache:
                scfg = eval_cfg.suites[sid]
                coll = reg[scfg.knowledge_corpus_id]["collection_name"]
                c_map: dict[str, RetrievedChunk] = {}
                d_ids, c_ids, pgs, txts = [], [], [], []
                off = None
                while True:
                    pts, off = client.scroll(
                        collection_name=coll, limit=500, offset=off, with_payload=True, with_vectors=False
                    )
                    for pt in pts:
                        ch = _chunk_from_pt(
                            pt, corpus_id=scfg.knowledge_corpus_id, cfg_sha=cfg_sha, pipeline_id=condition
                        )
                        c_map[ch.chunk_id] = ch
                        d_ids.append(ch.doc_id)
                        c_ids.append(ch.chunk_id)
                        pgs.append(ch.page)
                        txts.append(ch.page_content)
                    if off is None:
                        break
                tech_idx_cache[sid] = (
                    TechnicalBM25Index(doc_ids=d_ids, chunk_ids=c_ids, pages=pgs, texts=txts),
                    c_map,
                )
            return tech_idx_cache[sid]

        consecutive_infra_errors = 0
        for idx, q in enumerate(pending, start=1):
            scfg = eval_cfg.suites[q.suite_id]
            coll = reg[scfg.knowledge_corpus_id]["collection_name"]
            is_page = q.suite_id == "redbooks_eval_v1"

            t_r0 = time.perf_counter()
            ret_status = "ok"
            top8: list[RetrievedChunk] = []
            try:
                if condition == "v1_2_fixed":
                    dv = bge_emb.embed_query(q.question)
                    sv = sparse_emb.embed_query(q.question)
                    d_pts = client.query_points(
                        collection_name=coll, using="dense", query=dv, limit=24, with_payload=True, with_vectors=False
                    ).points
                    s_pts = client.query_points(
                        collection_name=coll,
                        using="sparse",
                        query=models.SparseVector(indices=sv.indices, values=sv.values),
                        limit=24,
                        with_payload=True,
                        with_vectors=False,
                    ).points
                    sc: dict[str, float] = {}
                    ch_map: dict[str, RetrievedChunk] = {}
                    for r, pt in enumerate(sorted(d_pts, key=lambda p: (-float(p.score), _cid_from_pt(p))), start=1):
                        cid = _cid_from_pt(pt)
                        ch_map[cid] = _chunk_from_pt(pt, corpus_id=scfg.knowledge_corpus_id, cfg_sha=cfg_sha, pipeline_id=condition)
                        sc[cid] = sc.get(cid, 0.0) + (1.0 / (60 + r))
                    for r, pt in enumerate(sorted(s_pts, key=lambda p: (-float(p.score), _cid_from_pt(p))), start=1):
                        cid = _cid_from_pt(pt)
                        ch_map.setdefault(cid, _chunk_from_pt(pt, corpus_id=scfg.knowledge_corpus_id, cfg_sha=cfg_sha, pipeline_id=condition))
                        sc[cid] = sc.get(cid, 0.0) + (1.0 / (60 + r))
                    top8 = [
                        ch_map[c].model_copy(update={"rank": i, "score": round(sc[c], 6)})
                        for i, c in enumerate(sorted(sc.keys(), key=lambda x: (-sc[x], x))[:8], start=1)
                    ]
                else:
                    tech_idx, c_map = _get_tech(q.suite_id)
                    dv = v1024_emb.embed_query(q.question)
                    d_pts = client.query_points(
                        collection_name=coll, using="dense", query=dv, limit=24, with_payload=True, with_vectors=False
                    ).points
                    d_cids = [_cid_from_pt(p) for p in sorted(d_pts, key=lambda p: (-float(p.score), _cid_from_pt(p)))]
                    t_cids = [h.chunk_id for h in tech_idx.search(q.question, top_k=24)]
                    sc2: dict[str, float] = {}
                    for r, c in enumerate(d_cids, start=1):
                        sc2[c] = sc2.get(c, 0.0) + (1.0 / (60 + r))
                    for r, c in enumerate(t_cids, start=1):
                        sc2[c] = sc2.get(c, 0.0) + (1.0 / (60 + r))
                    fused = [
                        c_map[c].model_copy(update={"rank": i, "score": round(sc2[c], 6)})
                        for i, c in enumerate(sorted(sc2.keys(), key=lambda x: (-sc2[x], x))[:48], start=1)
                    ]
                    top8 = dedup_ranked_chunks(fused, max_per_doc=1, pdf_page_dedup=is_page, top_k=8)
            except EmbeddingTruncationError:
                ret_status = "failed_query_token_limit"
                top8 = []
            ret_ms = round((time.perf_counter() - t_r0) * 1000.0, 2)

            if ret_status != "ok":
                row = {
                    "condition": condition,
                    "suite_id": q.suite_id,
                    "question_id": q.question_id,
                    "is_unanswerable": bool(q.is_unanswerable),
                    "retrieval_status": ret_status,
                    "completion_status": "failed_query_token_limit",
                    "abstained": False,
                    "packed_context": "",
                    "answer": "",
                    "retrieved_doc_ids": [],
                    "retrieved_pages": [],
                    "gold_in_assembled_context": False,
                    "citation_doc_precision": None,
                    "invalid_citation_refs": [],
                    "token_f1": 0.0,
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "generation_latency_ms": 0.0,
                    "retrieval_latency_ms": ret_ms,
                    "retry_count": 0,
                    "reused_historical": False,
                    "cost_usd": 0.0,
                }
            else:
                packed_ctx, included, _ = assemble_context(
                    top8, tokenizer=bge_tok, max_context_tokens=3000, compact_headers=True
                )
                if is_page:
                    gold_in_ctx = any((c.doc_id, c.page) in set(q.reference_pages) for c in included)
                else:
                    gold_in_ctx = any(c.doc_id in set(q.reference_doc_ids) for c in included)

                try:
                    breaker.check_allowed()
                    msgs = prompt_tpl.format_messages(question=q.question, context=packed_ctx)
                    ai_msg, rec = chat_model.invoke(msgs)
                    breaker.record_success()
                    ans_txt = str(getattr(ai_msg, "content", ai_msg) or "")
                    comp_status = "complete" if rec.completion_status == "complete" else str(rec.completion_status)
                    abstained = is_abstention(ans_txt)
                    pre = deterministic_citation_precheck(
                        ans_txt,
                        packed_ctx,
                        is_abstention=abstained,
                        supplied_count=len(included),
                    )
                    cited_doc_ids = [
                        included[int(sid[1:]) - 1].doc_id
                        for sid in pre["cited_ids"]
                        if 1 <= int(sid[1:]) <= len(included)
                    ]
                    cited_ev_ids = [
                        included[int(sid[1:]) - 1].evidence_id
                        for sid in pre["cited_ids"]
                        if 1 <= int(sid[1:]) <= len(included)
                    ]
                    cite_prec, _ = compute_citation_metrics(
                        cited_doc_ids,
                        cited_ev_ids,
                        list(q.reference_doc_ids),
                        list(q.reference_evidence_ids),
                        invalid_citation_refs=list(pre["invalid_cited_ids"]),
                    )
                    tok_f1, _ = compute_token_f1_em(ans_txt, q.reference_answer)
                    row = {
                        "condition": condition,
                        "suite_id": q.suite_id,
                        "question_id": q.question_id,
                        "is_unanswerable": bool(q.is_unanswerable),
                        "retrieval_status": "ok",
                        "completion_status": comp_status,
                        "finish_reason": rec.finish_reason,
                        "reasoning_tokens": rec.reasoning_tokens,
                        "abstained": abstained,
                        "packed_context": packed_ctx,
                        "answer": ans_txt,
                        "retrieved_doc_ids": [c.doc_id for c in top8],
                        "retrieved_pages": [(c.doc_id, c.page) for c in top8],
                        "gold_in_assembled_context": gold_in_ctx,
                        "citation_doc_precision": cite_prec,
                        "invalid_citation_refs": pre["invalid_cited_ids"],
                        "token_f1": tok_f1,
                        "prompt_tokens": int(rec.prompt_tokens or 0),
                        "completion_tokens": int(rec.completion_tokens or 0),
                        "generation_latency_ms": float(rec.latency_ms or 0.0),
                        "retrieval_latency_ms": ret_ms,
                        "retry_count": int(getattr(rec, "retry_count", 0) or 0),
                        "reused_historical": False,
                        "cost_usd": 0.0,
                    }
                except Exception as exc:  # noqa: BLE001
                    breaker.record_failure(exc)
                    row = {
                        "condition": condition,
                        "suite_id": q.suite_id,
                        "question_id": q.question_id,
                        "is_unanswerable": bool(q.is_unanswerable),
                        "retrieval_status": "ok",
                        "completion_status": "blocked_provider_limit"
                        if isinstance(exc, ProviderQuotaCircuitOpenError)
                        else "infra_error",
                        "error_detail": f"{type(exc).__name__}: {exc}",
                        "abstained": False,
                        "packed_context": packed_ctx,
                        "answer": "",
                        "retrieved_doc_ids": [c.doc_id for c in top8],
                        "retrieved_pages": [(c.doc_id, c.page) for c in top8],
                        "gold_in_assembled_context": gold_in_ctx,
                        "citation_doc_precision": None,
                        "invalid_citation_refs": [],
                        "token_f1": 0.0,
                        "prompt_tokens": 0,
                        "completion_tokens": 0,
                        "generation_latency_ms": 0.0,
                        "retrieval_latency_ms": ret_ms,
                        "retry_count": 0,
                        "reused_historical": False,
                        "cost_usd": 0.0,
                    }

            cached_by_key[(q.suite_id, q.question_id)] = row
            with cp_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            if idx % 15 == 0 or idx == len(pending):
                print(f"[Gen {condition}] {idx}/{len(pending)} status={row['completion_status']}", flush=True)
            status_val = row.get("completion_status")
            if status_val == "infra_error":
                consecutive_infra_errors += 1
            else:
                consecutive_infra_errors = 0
            err_detail = str(row.get("error_detail", ""))
            if (
                status_val == "blocked_provider_limit"
                or "401" in err_detail
                or "AuthenticationError" in err_detail
                or consecutive_infra_errors >= 3
            ):
                print(
                    f"[Gen {condition}] Stopping early at {idx}/{len(pending)} "
                    f"(status={status_val}, consecutive_infra_errors={consecutive_infra_errors})",
                    flush=True,
                )
                break
            if idx < len(pending):
                if status_val == "infra_error" and "429" in err_detail:
                    print(f"[Gen {condition}] Hit 429 cooldown at {idx}/{len(pending)}; sleeping 65s...", flush=True)
                    time.sleep(65.0)
                elif ret_status == "ok":
                    time.sleep(8.0)

        tech_idx_cache.clear()
        gc.collect()

    return [cached_by_key[(q.suite_id, q.question_id)] for q in sample_qs if (q.suite_id, q.question_id) in cached_by_key]


def _run_judge_over_records(
    *,
    repo_root: Path,
    records_by_cond: dict[str, list[dict[str, Any]]],
    q_map: dict[tuple[str, str], EvalQuestion],
) -> dict[tuple[str, str, str], dict[str, Any]]:
    """Run GeminiDecisionsJudgeV2 (rubrics v2.1) across all 4 conditions with JSONL + SQLite caching."""
    cp_path = repo_root / ".cache" / "evaluation" / "phase7b" / "judge_scores_phase9a.jsonl"
    cp_path.parent.mkdir(parents=True, exist_ok=True)
    scored: dict[tuple[str, str, str], dict[str, Any]] = {}
    if cp_path.is_file():
        for ln in cp_path.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                r = json.loads(ln)
                if r.get("eval_status") in {"ok", "unscorable"}:
                    scored[(str(r["condition"]), str(r["suite_id"]), str(r["question_id"]))] = r

    g_cache = DecisionResponseCache(repo_root / ".cache" / "evaluation" / "gemini_decisions_cache.sqlite")
    g_client = GeminiDecisionsClient(api_key=load_gemini_api_key(repo_root), cache=g_cache)
    judge = GeminiDecisionsJudgeV2(client=g_client, rubrics_path=repo_root / "configs" / "judge_rubrics.v2.1.yaml")

    try:
        for cond, rows in records_by_cond.items():
            for idx, r in enumerate(rows, start=1):
                key = (cond, str(r["suite_id"]), str(r["question_id"]))
                q = q_map[(str(r["suite_id"]), str(r["question_id"]))]
                identity = judge.evaluation_identity(question=q.question, is_unanswerable=bool(q.is_unanswerable), reference_answer=q.reference_answer, context=str(r.get("packed_context") or ""), candidate_answer=str(r.get("answer") or ""), supplied_count=len(r["supplied_chunk_ids"]) if "supplied_chunk_ids" in r else None)
                if scored.get(key, {}).get("evaluation_identity") == identity:
                    continue
                q = q_map[(str(r["suite_id"]), str(r["question_id"]))]
                if r.get("completion_status") != "complete" or not r.get("packed_context") or r.get("packed_context_exact") is False:
                    entry = {
                        "condition": cond,
                        "suite_id": r["suite_id"],
                        "question_id": r["question_id"],
                        "eval_status": "unscorable",
                        "unscorable_reason": str(r.get("completion_status") or r.get("retrieval_status") or "missing_context"),
                    }
                    scored[key] = entry
                    with cp_path.open("a", encoding="utf-8") as fh:
                        fh.write(json.dumps(entry) + "\n")
                    continue

                try:
                    jres = judge.evaluate(
                        question=q.question,
                        is_unanswerable=bool(q.is_unanswerable),
                        reference_answer=q.reference_answer,
                        context=str(r["packed_context"]),
                        candidate_answer=str(r["answer"]),
                        supplied_count=len(r["supplied_chunk_ids"]) if "supplied_chunk_ids" in r else None,
                    )
                    entry = {"condition": cond, "suite_id": r["suite_id"], "question_id": r["question_id"], "evaluation_identity": identity, **jres.model_dump()}
                except ProviderQuotaCircuitOpenError as exc:
                    entry = {
                        "condition": cond,
                        "suite_id": r["suite_id"],
                        "question_id": r["question_id"],
                        "eval_status": "blocked_provider_limit",
                        "error_detail": str(exc),
                    }
                    scored[key] = entry
                    break
                except (GeminiDecisionsError, RuntimeError, ValueError, OSError) as exc:
                    entry = {
                        "condition": cond,
                        "suite_id": r["suite_id"],
                        "question_id": r["question_id"],
                        "eval_status": "infra_error",
                        "error_detail": f"{type(exc).__name__}: {exc}",
                    }
                scored[key] = entry
                with cp_path.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(entry) + "\n")
                if idx % 24 == 0 or idx == len(rows):
                    print(f"[Judge7B {cond}] {idx}/{len(rows)} live={g_client.live_calls} cache={g_client.cache_hits}", flush=True)
    finally:
        g_client.close()
    return scored


def compute_production_economics(
    *,
    records_by_cond: dict[str, list[dict[str, Any]]],
    judge_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    """Separate synchronous online generation economics from offline asynchronous LLM-as-a-Judge cost."""
    # Reference API pricing (USD per 1M tokens) solely for production cost projection; experimental actual = $0.00.
    gen_in_rate_per_m = 0.15
    gen_out_rate_per_m = 0.60
    judge_in_rate_per_m = 0.10

    v2_rows = [r for r in records_by_cond.get("v2_candidate", []) if r.get("completion_status") == "complete"]
    gen_in = [int(r.get("prompt_tokens") or 0) for r in v2_rows]
    gen_out = [int(r.get("completion_tokens") or 0) for r in v2_rows]
    gen_retries = sum(int(r.get("retry_count") or 0) for r in v2_rows)
    gen_lats = [float(r.get("generation_latency_ms") or 0.0) for r in v2_rows]

    j_ok = [j for j in judge_rows if j.get("eval_status") == "ok"]
    j_in = [int(j.get("input_tokens") or 0) for j in j_ok if int(j.get("input_tokens") or 0) > 0]
    j_lats = [float(j.get("latency_ms") or 0.0) for j in j_ok if float(j.get("latency_ms") or 0.0) > 0]

    mean_gen_in = statistics.mean(gen_in) if gen_in else 0.0
    mean_gen_out = statistics.mean(gen_out) if gen_out else 0.0
    mean_j_in = statistics.mean(j_in) if j_in else 0.0

    est_gen_usd_per_ans = ((mean_gen_in * gen_in_rate_per_m) + (mean_gen_out * gen_out_rate_per_m)) / 1_000_000.0
    est_judge_usd_per_ans = (mean_j_in * judge_in_rate_per_m) / 1_000_000.0

    return {
        "actual_experimental_cost_usd": 0.0,
        "synchronous_online_generation_v2": {
            "execution_path": "synchronous_user_facing",
            "completed_calls": len(v2_rows),
            "retry_count": gen_retries,
            "mean_prompt_tokens": round(mean_gen_in, 1),
            "mean_completion_tokens": round(mean_gen_out, 1),
            "latency": _p50_p95(gen_lats),
            "est_paid_prod_usd_per_answer_ref_tier": round(est_gen_usd_per_ans, 6),
        },
        "asynchronous_offline_judge_evaluation": {
            "execution_path": "asynchronous_offline_batch_only",
            "completed_calls": len(j_ok),
            "mean_input_tokens_live_calls": round(mean_j_in, 1),
            "total_output_tokens": 0,
            "latency": _p50_p95(j_lats),
            "est_paid_prod_usd_per_answer_ref_tier": round(est_judge_usd_per_ans, 6),
            "recommendation": "Keep LLM-as-a-Judge strictly asynchronous outside synchronous request latency.",
        },
    }


def _aggregate_condition_suite_group(
    *,
    rows: list[dict[str, Any]],
    judge_map: dict[tuple[str, str, str], dict[str, Any]],
    q_map: dict[tuple[str, str], EvalQuestion],
    cond: str,
    suites: tuple[str, ...],
) -> dict[str, Any]:
    sub = [r for r in rows if r["suite_id"] in suites]
    ret_metrics_list: list[dict[str, float]] = []
    token_f1s: list[float] = []
    cite_precs: list[float] = []
    invalid_cites_cnt = 0
    completed = 0
    unscorable = 0
    blocked = 0
    infra_err = 0

    triad_ctx_rel, triad_faith, triad_ans_rel = [], [], []
    corr_vals, comp_vals, raw_cite_vals, comb_cite_vals = [], [], [], []
    abst_tp = abst_fp = abst_fn = 0

    for r in sub:
        q = q_map[(str(r["suite_id"]), str(r["question_id"]))]
        is_pg = r["suite_id"] == "redbooks_eval_v1"
        if (not q.is_unanswerable and r.get("retrieved_doc_ids") is not None
                and r.get("retrieval_status") not in {"unavailable", "unattempted"}):
            ret_metrics_list.append(
                evaluate_retrieval_for_question(
                    q,
                    list(r.get("retrieved_doc_ids") or []),
                    [tuple(p) for p in (r.get("retrieved_pages") or [])] if is_pg else [],
                    [1, 3, 5, 8],
                )
            )
        st = r.get("completion_status")
        if st == "complete":
            completed += 1
            if not q.is_unanswerable:
                token_f1s.append(float(r.get("token_f1") or 0.0))
            if r.get("citation_doc_precision") is not None:
                cite_precs.append(float(r["citation_doc_precision"]))
            if r.get("invalid_citation_refs"):
                invalid_cites_cnt += 1
            ab = bool(r.get("abstained"))
            if ab and q.is_unanswerable:
                abst_tp += 1
            elif ab and not q.is_unanswerable:
                abst_fp += 1
            elif (not ab) and q.is_unanswerable:
                abst_fn += 1

        j = judge_map.get((cond, str(r["suite_id"]), str(r["question_id"])))
        if not j:
            continue
        jst = j.get("eval_status")
        if jst == "ok":
            triad_ctx_rel.append(float(j["context_relevance"]))
            triad_faith.append(float(j["faithfulness"]))
            triad_ans_rel.append(float(j["relevance"]))
            corr_vals.append(float(j["correctness"]))
            comp_vals.append(float(j["technical_completeness"]))
            raw_cite_vals.append(float(j["raw_citation_support"]))
            comb_cite_vals.append(float(j["citation_support"]))
        elif jst == "unscorable":
            unscorable += 1
        elif jst == "blocked_provider_limit":
            blocked += 1
        else:
            infra_err += 1

    abst_prec = abst_tp / (abst_tp + abst_fp) if (abst_tp + abst_fp) > 0 else 0.0
    abst_rec = abst_tp / (abst_tp + abst_fn) if (abst_tp + abst_fn) > 0 else 0.0
    abst_f1 = (2 * abst_prec * abst_rec / (abst_prec + abst_rec)) if (abst_prec + abst_rec) > 0 else 0.0

    return {
        "total_questions": len(sub),
        "generation_completed": completed,
        "judge_scorable_ok": len(corr_vals),
        "unscorable_count": unscorable,
        "blocked_provider_limit_count": blocked,
        "infra_error_count": infra_err,
        "retrieval": aggregate_retrieval_metrics(ret_metrics_list) if ret_metrics_list else {},
        "deterministic_generation": {
            "token_f1_answerable": round(statistics.mean(token_f1s), 4) if token_f1s else 0.0,
            "citation_doc_precision": round(statistics.mean(cite_precs), 4) if cite_precs else 0.0,
            "responses_with_invalid_source_ids": invalid_cites_cnt,
            "abstention_f1": round(abst_f1, 4),
            "abstention_fp": abst_fp,
            "abstention_fn": abst_fn,
        },
        "rag_triad": {
            "context_relevance": round(statistics.mean(triad_ctx_rel), 4) if triad_ctx_rel else None,
            "groundedness_faithfulness": round(statistics.mean(triad_faith), 4) if triad_faith else None,
            "answer_relevance": round(statistics.mean(triad_ans_rel), 4) if triad_ans_rel else None,
        },
        "separate_semantic_metrics": {
            "correctness": round(statistics.mean(corr_vals), 4) if corr_vals else None,
            "technical_completeness": round(statistics.mean(comp_vals), 4) if comp_vals else None,
        },
        "citation_support_separation": {
            "raw_llm_citation_support": round(statistics.mean(raw_cite_vals), 4) if raw_cite_vals else None,
            "combined_det_plus_llm_citation_support": round(statistics.mean(comb_cite_vals), 4)
            if comb_cite_vals
            else None,
        },
    }


def audit_completeness_disagreements(repo_root: Path) -> dict[str, Any]:
    """Audit technical_completeness disagreements from Phase 7A v2.1 calibration."""
    v21 = json.loads((repo_root / "configs" / "benchmarks" / "judge_calibration_dev_60.v2.1.json").read_text(encoding="utf-8"))
    rep = json.loads((repo_root / "reports" / "evaluation" / "phase7a_judge_calibration_v2_1.json").read_text(encoding="utf-8"))
    cmap = {c["case_id"]: c for c in v21["cases"]}
    items = []
    buckets: dict[str, int] = {}
    for r in rep["per_case"]:
        c = cmap[r["case_id"]]
        if bool(r["verdicts"]["technical_completeness"]) == bool(c["expected_complete"]):
            continue
        fm = str(c["failure_mode"])
        if fm in {"version_confusion", "hallucinated_claim", "missed_abstention"}:
            cause = "synthetic_fault_copied_reference_steps_so_judge_rated_steps_covered"
        elif c["answer_source"] == "stage2_v1_baseline_real" and c["expected_complete"]:
            cause = "natural_answer_omitted_secondary_or_essential_detail_flagged_by_judge"
        else:
            cause = "borderline_optional_vs_essential_threshold"
        buckets[cause] = buckets.get(cause, 0) + 1
        items.append(
            {
                "case_id": r["case_id"],
                "answer_source": c["answer_source"],
                "failure_mode": fm,
                "expected_complete": c["expected_complete"],
                "judge_score": r["scores"]["technical_completeness"],
                "root_cause": cause,
            }
        )
    return {"total_disagreements": len(items), "by_root_cause": buckets, "items": items}


def run_phase7b(repo_root: Path | None = None, *, stage: str = "all") -> dict[str, Any]:
    """Run Phase 7B matched semantic evaluation across V0, V1, V1.2, and V2."""
    root = (repo_root or Path.cwd()).resolve()
    eval_cfg = EvalConfig.model_validate(
        yaml.safe_load((root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    )
    sample_qs = _load_sample_72(root, eval_cfg)
    q_map = {(q.suite_id, q.question_id): q for q in sample_qs}

    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)
    frozen_ok = _verify_frozen_collections(root, client)
    bge_tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
    emb_cache = SQLiteEmbeddingCache(root / ".cache" / "embeddings" / "embeddings_cache.sqlite")

    records_by_cond: dict[str, list[dict[str, Any]]] = {
        "v0_naive": _load_verified_historical_traces(root, condition="v0_naive", sample_qs=sample_qs),
        "v1_baseline": _load_verified_historical_traces(root, condition="v1_baseline", sample_qs=sample_qs),
    }

    for cond in ("v1_2_fixed", "v2_candidate"):
        cp_file = root / ".cache" / "evaluation" / "phase7b" / f"{cond}.jsonl"
        if stage in ("generate", "all") or not cp_file.is_file():
            records_by_cond[cond] = _run_live_generation_condition(
                repo_root=root,
                condition=cond,
                sample_qs=sample_qs,
                eval_cfg=eval_cfg,
                client=client,
                emb_cache=emb_cache,
                bge_tok=bge_tok,
            )
        else:
            by_k = {
                (r["suite_id"], r["question_id"]): r
                for r in (json.loads(ln) for ln in cp_file.read_text(encoding="utf-8").splitlines() if ln.strip())
            }
            records_by_cond[cond] = [by_k[(q.suite_id, q.question_id)] for q in sample_qs if (q.suite_id, q.question_id) in by_k]

    if stage in ("judge", "all"):
        judge_map = _run_judge_over_records(repo_root=root, records_by_cond=records_by_cond, q_map=q_map)
    else:
        cp_j = root / ".cache" / "evaluation" / "phase7b" / "judge_scores_v2_1.jsonl"
        judge_map = {}
        if cp_j.is_file():
            for ln in cp_j.read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    r = json.loads(ln)
                    judge_map[(r["condition"], r["suite_id"], r["question_id"])] = r

    # Bounded complementary Ragas evaluation (n=8 official answerables x {v1_2_fixed, v2_candidate} = 16 samples)
    ragas_cache = root / ".cache" / "evaluation" / "phase7b" / "ragas_v12_v2.json"
    if stage in ("ragas", "all"):
        ragas_samples = []
        ragas_meta = []
        off_ans = [q for q in sample_qs if q.suite_id in OFFICIAL_SUITES and not q.is_unanswerable][:8]
        for cond in ("v1_2_fixed", "v2_candidate"):
            rmap = {(r["suite_id"], r["question_id"]): r for r in records_by_cond[cond]}
            for q in off_ans:
                r = rmap.get((q.suite_id, q.question_id))
                if r and r.get("completion_status") == "complete" and r.get("packed_context"):
                    ragas_samples.append(
                        {
                            "user_input": q.question,
                            "retrieved_contexts": [str(r["packed_context"])],
                            "response": str(r["answer"]),
                            "reference": q.reference_answer,
                        }
                    )
                    ragas_meta.append((cond, q.suite_id, q.question_id))
        j_pin = load_llm_pin_config(root / "configs" / "judge_pin.yaml")
        j_key = get_settings().freellmapi_api_key
        if j_key is not None and ragas_samples:
            ragas_llm = PinnedChatModel(config=j_pin, api_key=j_key.get_secret_value()).as_langchain_model()
            bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)
            ragas_out = run_ragas_evaluation(
                ragas_samples, langchain_llm=ragas_llm, embeddings=bge_emb, max_workers=1, timeout_s=60
            )
            ragas_out["sample_keys"] = ragas_meta
            if ragas_out.get("status") == "ok":
                # Compute cross-framework Spearman vs JudgeV2 faithfulness on matched valid samples
                g_vals, j_vals = [], []
                for idx_s, key in enumerate(ragas_meta):
                    ps = ragas_out["per_sample"][idx_s]
                    fv = ps.get("faithfulness")
                    jv = judge_map.get(key)
                    if fv is not None and str(fv) != "nan" and jv and jv.get("eval_status") == "ok":
                        g_vals.append(float(fv))
                        j_vals.append(float(jv["faithfulness"]))
                ragas_out["cross_framework_faithfulness_spearman"] = (
                    compute_spearman_rho(g_vals, j_vals) if len(g_vals) >= 3 else None
                )
            ragas_out.pop("per_sample", None)
        else:
            ragas_out = {"status": "skipped", "reason": "missing_freellmapi_key_or_samples", "scores": {}}
        _atomic_write_json(ragas_cache, ragas_out)
    elif ragas_cache.is_file():
        ragas_out = json.loads(ragas_cache.read_text(encoding="utf-8"))
    else:
        ragas_out = {"status": "not_run", "scores": {}}

    # Matched intersection paired comparisons on official n=48 (all scorable across both arms)
    paired: dict[str, Any] = {}
    for base_c in ("v0_naive", "v1_baseline", "v1_2_fixed"):
        paired[f"v2_vs_{base_c}_official"] = {}
        for metric in ("correctness", "faithfulness", "relevance", "context_relevance", "citation_support"):
            a_map, b_map = {}, {}
            for q in sample_qs:
                if q.suite_id not in OFFICIAL_SUITES:
                    continue
                ja = judge_map.get((base_c, q.suite_id, q.question_id))
                jb = judge_map.get(("v2_candidate", q.suite_id, q.question_id))
                if ja and jb and ja.get("eval_status") == "ok" and jb.get("eval_status") == "ok":
                    kstr = f"{q.suite_id}:{q.question_id}"
                    a_map[kstr] = float(ja[metric])
                    b_map[kstr] = float(jb[metric])
            paired[f"v2_vs_{base_c}_official"][metric] = compute_paired_comparison(a_map, b_map, binary_metric=False)

    official_summary = {
        cond: _aggregate_condition_suite_group(
            rows=records_by_cond[cond], judge_map=judge_map, q_map=q_map, cond=cond, suites=OFFICIAL_SUITES
        )
        for cond in ("v0_naive", "v1_baseline", "v1_2_fixed", "v2_candidate")
    }
    redbooks_summary = {
        cond: _aggregate_condition_suite_group(
            rows=records_by_cond[cond], judge_map=judge_map, q_map=q_map, cond=cond, suites=("redbooks_eval_v1",)
        )
        for cond in ("v0_naive", "v1_baseline", "v1_2_fixed", "v2_candidate")
    }

    report = {
        "report_version": "phase7b_semantic_evaluation_v1",
        "generated_at": _utc_now(),
        "prompt_version": PROMPT_VERSION,
        "prompt_sha256": compute_prompt_sha256(),
        "rubric_version": "v2.1",
        "held_out_locked": True,
        "cost_usd": 0.0,
        "frozen_collections_verified": frozen_ok,
        "diagnostic_split_disclosure": "rubric_dev and judge_verify in calibration v2.1 are internal diagnostic splits, not untouched validation.",
        "official_benchmarks_n48": official_summary,
        "redbooks_provisional_n24": redbooks_summary,
        "paired_official_comparisons": paired,
        "ragas_complementary_run": ragas_out,
        "technical_completeness_disagreement_audit": audit_completeness_disagreements(root),
        "production_economics": compute_production_economics(
            records_by_cond=records_by_cond, judge_rows=list(judge_map.values())
        ),
    }

    _atomic_write_json(root / "reports" / "evaluation" / "phase7b_semantic_evaluation.json", report)

    lines = [
        "# Phase 7B Bounded Matched Semantic Evaluation (`V0`, `V1`, `V1.2`, `V2`)",
        "",
        f"- Generated: `{report['generated_at']}` | Prompt: `{PROMPT_VERSION}` | Rubric: `v2.1` | Paid cost: `$0.00` | `held_out`: locked",
        f"- Frozen collections verified intact: `v1.1`=`{frozen_ok['configs/collections.v1.1.yaml']}`, `v1.2`=`{frozen_ok['configs/collections.v1.2.yaml']}`.",
        "",
        "## 1. Official Benchmarks (`n=48`: 30 TechQA + 18 watsonx)",
        "",
        "| Condition | Scorable | Unscorable | Hit@8 | CtxRel | Groundedness | AnsRel | Correctness | Completeness | Raw Cite | Comb Cite | Abst F1 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for cond in ("v0_naive", "v1_baseline", "v1_2_fixed", "v2_candidate"):
        s = official_summary[cond]
        rt = s["rag_triad"]
        sm = s["separate_semantic_metrics"]
        cs = s["citation_support_separation"]
        dg = s["deterministic_generation"]
        lines.append(
            f"| `{cond}` | {s['judge_scorable_ok']}/{s['total_questions']} | {s['unscorable_count']} | "
            f"{s['retrieval'].get('hit_rate@8')} | {rt['context_relevance']} | {rt['groundedness_faithfulness']} | "
            f"{rt['answer_relevance']} | {sm['correctness']} | {sm['technical_completeness']} | "
            f"{cs['raw_llm_citation_support']} | {cs['combined_det_plus_llm_citation_support']} | {dg['abstention_f1']} |"
        )

    lines.extend(
        [
            "",
            "## 2. Provisional Redbooks Benchmark (`n=24`, Separate from Official)",
            "",
            "| Condition | Scorable | Unscorable | Hit@8 | CtxRel | Groundedness | AnsRel | Correctness | Completeness | Raw Cite | Comb Cite |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for cond in ("v0_naive", "v1_baseline", "v1_2_fixed", "v2_candidate"):
        s = redbooks_summary[cond]
        rt = s["rag_triad"]
        sm = s["separate_semantic_metrics"]
        cs = s["citation_support_separation"]
        lines.append(
            f"| `{cond}` | {s['judge_scorable_ok']}/{s['total_questions']} | {s['unscorable_count']} | "
            f"{s['retrieval'].get('hit_rate@8')} | {rt['context_relevance']} | {rt['groundedness_faithfulness']} | "
            f"{rt['answer_relevance']} | {sm['correctness']} | {sm['technical_completeness']} | "
            f"{cs['raw_llm_citation_support']} | {cs['combined_det_plus_llm_citation_support']} |"
        )

    econ = report["production_economics"]
    lines.extend(
        [
            "",
            "## 3. Complementary Ragas (`gemma-4-31b`, `n=16` Matched Official Samples)",
            "",
            f"- Status: `{ragas_out.get('status')}` | Scores: `{ragas_out.get('scores')}` | Cross-framework Faithfulness Spearman: `{ragas_out.get('cross_framework_faithfulness_spearman')}`",
            "",
            "## 4. Production Economics (Online Sync Generation vs Offline Async Judge)",
            "",
            f"- Online `v2_candidate` generation (`synchronous_user_facing`): calls=`{econ['synchronous_online_generation_v2']['completed_calls']}`, mean prompt/comp tokens=`{econ['synchronous_online_generation_v2']['mean_prompt_tokens']} / {econ['synchronous_online_generation_v2']['mean_completion_tokens']}`, p50/p95=`{econ['synchronous_online_generation_v2']['latency']}`, est ref paid cost=`${econ['synchronous_online_generation_v2']['est_paid_prod_usd_per_answer_ref_tier']}/answer`.",
            f"- Offline `gemini-decision-1` evaluation (`asynchronous_offline_batch_only`): calls=`{econ['asynchronous_offline_judge_evaluation']['completed_calls']}`, mean input tokens=`{econ['asynchronous_offline_judge_evaluation']['mean_input_tokens_live_calls']}`, output tokens=`0`, est ref paid cost=`${econ['asynchronous_offline_judge_evaluation']['est_paid_prod_usd_per_answer_ref_tier']}/answer`.",
        ]
    )
    _atomic_write_text(root / "reports" / "evaluation" / "phase7b_semantic_evaluation_report_current.md", "\n".join(lines) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Phase 7B bounded matched semantic evaluation.")
    parser.add_argument("--stage", default="all", choices=["generate", "judge", "ragas", "all"])
    args = parser.parse_args(argv)
    res = run_phase7b(stage=args.stage)
    print(
        json.dumps(
            {
                "official": {
                    c: {
                        "scorable": res["official_benchmarks_n48"][c]["judge_scorable_ok"],
                        "rag_triad": res["official_benchmarks_n48"][c]["rag_triad"],
                        "correctness": res["official_benchmarks_n48"][c]["separate_semantic_metrics"]["correctness"],
                    }
                    for c in ("v0_naive", "v1_baseline", "v1_2_fixed", "v2_candidate")
                },
                "ragas": res["ragas_complementary_run"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
