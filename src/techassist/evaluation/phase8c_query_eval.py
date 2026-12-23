"""Phase 8C Targeted Query Engineering & Retrieval Failure Analysis ($0.00)."""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import statistics
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
import yaml
from qdrant_client import QdrantClient

from techassist.chunking.chunker import EmbeddingTruncationError
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.evaluation.baseline_stats import compute_paired_comparison
from techassist.evaluation.circuit_breaker import ProviderCircuitBreaker
from techassist.evaluation.judge_v2 import GeminiDecisionsJudgeV2, deterministic_citation_precheck
from techassist.evaluation.metrics import (
    aggregate_retrieval_metrics,
    compute_citation_metrics,
    compute_token_f1_em,
    evaluate_retrieval_for_question,
)
from techassist.evaluation.models import EvalConfig, EvalQuestion
from techassist.evaluation.phase7b_semantic_eval import _chunk_from_pt, _cid_from_pt, _p50_p95
from techassist.evaluation.phase8a_context_selection import (
    compute_abstention_prf,
    compute_low_faithfulness_non_abstained_rate,
)
from techassist.evaluation.phase8b_prompt_eval import compute_generation_cache_key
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
from techassist.indexing.embeddings import SQLiteEmbeddingCache
from techassist.indexing.ollama_embeddings import OllamaVoyageEmbeddings
from techassist.indexing.rerankers import dedup_ranked_chunks
from techassist.indexing.technical_bm25 import TechnicalBM25Index
from techassist.llm.adapter import PinnedChatModel
from techassist.observability.tracer import ObservabilityEnvSettings, RAGObservabilityManager
from techassist.rag.models import RetrievedChunk
from techassist.rag.pipeline import (
    PROMPT_VERSION,
    assemble_context,
    build_grounded_prompt,
    compute_prompt_sha256,
    config_sha256,
    load_baseline_config,
    load_llm_pin_config,
)
from techassist.rag.prompts import is_abstention
from techassist.retrieval.query_engineering import (
    QueryTransformCache,
    QueryTransformResult,
    extract_technical_identifiers,
    generate_multi_queries_llm,
    normalize_query_deterministic,
    rewrite_query_llm,
)


def classify_retrieval_failure_8c(
    *,
    q: EvalQuestion,
    top48_doc_ids: list[str],
    top8_doc_ids: list[str],
    top48_pages: list[tuple[str, int | None]],
    top8_pages: list[tuple[str, int | None]],
    is_page: bool,
) -> list[str]:
    """Classify retrieval miss across the 8 Phase 8C failure categories."""
    if q.is_unanswerable:
        return []
    if is_page:
        hit8 = any(p in set(q.reference_pages) for p in top8_pages)
        hit48 = any(p in set(q.reference_pages) for p in top48_pages)
    else:
        hit8 = any(d in set(q.reference_doc_ids) for d in top8_doc_ids)
        hit48 = any(d in set(q.reference_doc_ids) for d in top48_doc_ids)
    if hit8:
        return []
    cats: list[str] = []
    if not hit48:
        cats.append("candidate_pool_miss")
    else:
        cats.append("ranking_failure")
    idents = extract_technical_identifiers(q.question)
    if idents:
        cats.append("exact_tech_id_or_error_code_miss")
    ql = q.question.lower()
    if any(v in ql for v in ("v8", "v9", "v10", "version", "release", "8.5", "8.0")):
        cats.append("product_version_mismatch")
    if len(q.question.split()) > 60:
        cats.append("long_or_noisy_question")
    if q.question.count("?") > 1 or " and " in ql or " vs " in ql:
        cats.append("ambiguous_or_multipart_question")
    if not idents:
        cats.append("vocabulary_terminology_mismatch")
    return cats


def _fuse_multi_query_rrf(
    *,
    queries: list[str],
    coll: str,
    client: QdrantClient,
    v1024_emb: OllamaVoyageEmbeddings,
    tech_idx: TechnicalBM25Index,
    c_map: dict[str, RetrievedChunk],
) -> tuple[list[RetrievedChunk], bool]:
    """Run dense + TechnicalBM25 RRF across 1..3 query strings and fuse deterministically."""
    sc: dict[str, float] = {}
    for q_txt in queries:
        try:
            dv = v1024_emb.embed_query(q_txt)
        except EmbeddingTruncationError:
            return [], False
        d_pts = client.query_points(collection_name=coll, using="dense", query=dv, limit=24, with_payload=True, with_vectors=False).points
        d_cids = [_cid_from_pt(p) for p in sorted(d_pts, key=lambda p: (-float(p.score), _cid_from_pt(p)))]
        t_cids = [h.chunk_id for h in tech_idx.search(q_txt, top_k=24)]
        for r, c in enumerate(d_cids, start=1):
            sc[c] = sc.get(c, 0.0) + (1.0 / (60 + r))
        for r, c in enumerate(t_cids, start=1):
            sc[c] = sc.get(c, 0.0) + (1.0 / (60 + r))
    fused = [
        c_map[c].model_copy(update={"rank": i, "score": round(sc[c], 6)})
        for i, c in enumerate(sorted(sc.keys(), key=lambda x: (-sc[x], x))[:48], start=1)
    ]
    return fused, True


def _eval_retrieval_list(
    *,
    qs: list[EvalQuestion],
    tr_map: dict[tuple[str, str], QueryTransformResult],
    eval_cfg: EvalConfig,
    reg: dict[str, Any],
    cfg_sha: str,
    client: QdrantClient,
    v1024_emb: OllamaVoyageEmbeddings,
    bge_tok: EmbeddingTokenizer,
) -> tuple[dict[str, Any], dict[tuple[str, str], dict[str, Any]]]:
    """Evaluate retrieval metrics + Recall@48 + packed evidence across a question list."""
    per_q: dict[tuple[str, str], dict[str, Any]] = {}
    ret_list, rec48_hits, gold_ctx, gold_chunks, lats, pres_rates = [], [], [], [], [], []
    fallbacks = 0

    for sid in ALL_SUITES:
        sub_qs = [q for q in qs if q.suite_id == sid]
        if not sub_qs:
            continue
        scfg = eval_cfg.suites[sid]
        coll = reg[scfg.knowledge_corpus_id]["collection_name"]
        is_pg = sid == "redbooks_eval_v1"
        c_map, d_ids, c_ids, pgs, txts = {}, [], [], [], []
        off = None
        while True:
            pts, off = client.scroll(collection_name=coll, limit=500, offset=off, with_payload=True, with_vectors=False)
            for pt in pts:
                ch = _chunk_from_pt(pt, corpus_id=scfg.knowledge_corpus_id, cfg_sha=cfg_sha, pipeline_id="v2_doc2")
                c_map[ch.chunk_id] = ch
                d_ids.append(ch.doc_id)
                c_ids.append(ch.chunk_id)
                pgs.append(ch.page)
                txts.append(ch.page_content)
            if off is None:
                break
        tech_idx = TechnicalBM25Index(doc_ids=d_ids, chunk_ids=c_ids, pages=pgs, texts=txts)
        for q in sub_qs:
            tr = tr_map[(q.suite_id, q.question_id)]
            pres_rates.append(tr.identifier_preservation_rate)
            if tr.fallback_used:
                fallbacks += 1
            t0 = time.perf_counter()
            fused, ok = _fuse_multi_query_rrf(
                queries=tr.transformed_queries,
                coll=coll,
                client=client,
                v1024_emb=v1024_emb,
                tech_idx=tech_idx,
                c_map=c_map,
            )
            top8 = dedup_ranked_chunks(fused, max_per_doc=2, pdf_page_dedup=is_pg, top_k=8) if ok else []
            packed_ctx, included, _ = assemble_context(top8, tokenizer=bge_tok, max_context_tokens=3000, compact_headers=True) if ok else ("", [], 0)
            ret_ms = round((time.perf_counter() - t0) * 1000.0 + tr.latency_ms, 2)
            lats.append(ret_ms)

            top48_docs = [c.doc_id for c in fused]
            top48_pgs = [(c.doc_id, c.page) for c in fused]
            top8_docs = [c.doc_id for c in top8]
            top8_pgs = [(c.doc_id, c.page) for c in top8]
            gold_in_ctx = False
            if not q.is_unanswerable:
                ret_list.append(evaluate_retrieval_for_question(q, top8_docs, top8_pgs if is_pg else [], [1, 3, 5, 8]))
                if is_pg:
                    rec48_hits.append(1 if any(p in set(q.reference_pages) for p in top48_pgs) else 0)
                    g_cnt = sum(1 for c in included if (c.doc_id, c.page) in set(q.reference_pages))
                else:
                    rec48_hits.append(1 if any(d in set(q.reference_doc_ids) for d in top48_docs) else 0)
                    g_cnt = sum(1 for c in included if c.doc_id in set(q.reference_doc_ids))
                gold_in_ctx = g_cnt > 0
                gold_ctx.append(1 if gold_in_ctx else 0)
                gold_chunks.append(g_cnt)
            per_q[(q.suite_id, q.question_id)] = {
                "packed_context": packed_ctx,
                "packed_context_sha256": hashlib.sha256(packed_ctx.encode("utf-8")).hexdigest(),
                "retrieved_doc_ids": top8_docs,
                "retrieved_pages": top8_pgs,
                "gold_in_assembled_context": gold_in_ctx,
                "retrieval_latency_ms": ret_ms,
                "top48_docs": top48_docs,
                "top48_pages": top48_pgs,
            }
        del tech_idx, c_map
        gc.collect()

    summary = {
        "n": len(qs),
        "answerable": len(ret_list),
        "retrieval": aggregate_retrieval_metrics(ret_list) if ret_list else {},
        "candidate_pool_recall@48": round(statistics.mean(rec48_hits), 4) if rec48_hits else 0.0,
        "gold_in_assembled_context_rate": round(statistics.mean(gold_ctx), 4) if gold_ctx else 0.0,
        "mean_gold_chunks_packed": round(statistics.mean(gold_chunks), 3) if gold_chunks else 0.0,
        "mean_identifier_preservation_rate": round(statistics.mean(pres_rates), 4) if pres_rates else 1.0,
        "fallback_count": fallbacks,
        "latency": _p50_p95(lats),
    }
    return summary, per_q


def run_phase8c(*, stage: str = "all", repo_root: Path | None = None) -> dict[str, Any]:
    """Execute Phase 8C retrieval failure analysis, query screening, and pipeline evaluation."""
    root = (repo_root or Path.cwd()).resolve()
    eval_cfg = EvalConfig.model_validate(yaml.safe_load((root / "configs/eval.v1.yaml").read_text(encoding="utf-8")))
    bge_tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5")
    all_qs = [q for sid in ALL_SUITES for q in load_suite_questions(eval_cfg.suites[sid], "dev", repo_root=root)]
    sample_qs = [
        q
        for sid in ALL_SUITES
        for q in sample_representative_dev(load_suite_questions(eval_cfg.suites[sid], "dev", repo_root=root), eval_cfg.suites[sid].representative_dev_sample_size)
    ]
    q_map = {(q.suite_id, q.question_id): q for q in sample_qs}

    v12_cfg = load_baseline_config(root / "configs/v1.2_fixed.yaml")
    cfg_sha = config_sha256(v12_cfg.model_dump())
    reg = yaml.safe_load((root / "configs/collections.v2_cand.yaml").read_text(encoding="utf-8"))["collections"]["v2_cand_voyage1024"]
    client = QdrantClient(url="http://localhost:6333")
    emb_cache = SQLiteEmbeddingCache(root / ".cache/embeddings/embeddings_cache.sqlite")
    v1024_emb = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=emb_cache)

    cache_dir = root / ".cache/evaluation/phase8c"
    cache_dir.mkdir(parents=True, exist_ok=True)
    analysis_path = cache_dir / "stage1_analysis_522.json"

    if analysis_path.is_file():
        analysis_data = json.loads(analysis_path.read_text(encoding="utf-8"))
    elif stage in {"analysis", "all"}:
        q0_all = {
            (q.suite_id, q.question_id): QueryTransformResult(strategy="Q0_control", original_query=q.question, transformed_queries=[q.question])
            for q in all_qs
        }
        q1_all = {(q.suite_id, q.question_id): normalize_query_deterministic(q.question) for q in all_qs}

        off_qs = [q for q in all_qs if q.suite_id in OFFICIAL_SUITES]
        rb_qs = [q for q in all_qs if q.suite_id == "redbooks_eval_v1"]

        q0_off_sum, q0_off_pq = _eval_retrieval_list(qs=off_qs, tr_map=q0_all, eval_cfg=eval_cfg, reg=reg, cfg_sha=cfg_sha, client=client, v1024_emb=v1024_emb, bge_tok=bge_tok)
        q1_off_sum, _ = _eval_retrieval_list(qs=off_qs, tr_map=q1_all, eval_cfg=eval_cfg, reg=reg, cfg_sha=cfg_sha, client=client, v1024_emb=v1024_emb, bge_tok=bge_tok)
        q0_rb_sum, q0_rb_pq = _eval_retrieval_list(qs=rb_qs, tr_map=q0_all, eval_cfg=eval_cfg, reg=reg, cfg_sha=cfg_sha, client=client, v1024_emb=v1024_emb, bge_tok=bge_tok)
        q1_rb_sum, _ = _eval_retrieval_list(qs=rb_qs, tr_map=q1_all, eval_cfg=eval_cfg, reg=reg, cfg_sha=cfg_sha, client=client, v1024_emb=v1024_emb, bge_tok=bge_tok)

        cat_counts: Counter[str] = Counter()
        for q in all_qs:
            pq = q0_off_pq.get((q.suite_id, q.question_id)) or q0_rb_pq.get((q.suite_id, q.question_id))
            if pq:
                for cat in classify_retrieval_failure_8c(
                    q=q,
                    top48_doc_ids=pq["top48_docs"],
                    top8_doc_ids=pq["retrieved_doc_ids"],
                    top48_pages=pq["top48_pages"],
                    top8_pages=pq["retrieved_pages"],
                    is_page=(q.suite_id == "redbooks_eval_v1"),
                ):
                    cat_counts[cat] += 1
        # Add incomplete_evidence_despite_doc_hit count from Phase 8A v2_doc2 72Q
        phase8b_report = root / "reports/evaluation/phase8b_prompt_ablation_current.json"
        if not phase8b_report.is_file():
            phase8b_report = root / "reports/evaluation/phase8b_prompt_ablation.json"
        p8b_tax = json.loads(phase8b_report.read_text(encoding="utf-8"))["phase8a_v2_doc2_failure_taxonomy"]["counts"]
        cat_counts["incomplete_evidence_despite_doc_hit_72q"] = int(p8b_tax.get("incomplete_evidence", 0))

        analysis_data = {
            "failure_taxonomy_522": dict(cat_counts),
            "official_482": {"Q0_control": q0_off_sum, "Q1_det_norm": q1_off_sum},
            "provisional_redbooks_40": {"Q0_control": q0_rb_sum, "Q1_det_norm": q1_rb_sum},
        }
        analysis_path.write_text(json.dumps(analysis_data, indent=2) + "\n", encoding="utf-8")
    else:
        analysis_data = {}

    # Stage 2: Component-level 72Q screening for Q0, Q1, Q2, Q3
    screen_path = cache_dir / "stage2_screen_72.json"
    llm_pin = load_llm_pin_config(root / "configs/llm_pin.yaml")
    api_key = get_settings().freellmapi_api_key
    if api_key is None:
        raise RuntimeError("FREELLMAPI_API_KEY is required.")
    chat_model = PinnedChatModel(config=llm_pin, api_key=api_key.get_secret_value())
    breaker = ProviderCircuitBreaker(provider=llm_pin.provider_name, model_id=llm_pin.model_id, consecutive_limit_threshold=3, trip_immediately_on_provider_limit=True)
    qt_cache = QueryTransformCache(cache_dir / "query_transform_cache.sqlite")

    tr_by_strategy: dict[str, dict[tuple[str, str], QueryTransformResult]] = {
        "Q0_control": {(q.suite_id, q.question_id): QueryTransformResult(strategy="Q0_control", original_query=q.question, transformed_queries=[q.question]) for q in sample_qs},
        "Q1_det_norm": {(q.suite_id, q.question_id): normalize_query_deterministic(q.question) for q in sample_qs},
    }

    if stage in {"screen", "pipeline_gen", "pipeline_judge", "all"}:
        for strat, fn in (("Q2_llm_rewrite", rewrite_query_llm), ("Q3_multi_query", generate_multi_queries_llm)):
            tr_map: dict[tuple[str, str], QueryTransformResult] = {}
            for idx, q in enumerate(sample_qs, start=1):
                res = fn(q.question, chat_model=chat_model, breaker=breaker, cache=qt_cache)
                tr_map[(q.suite_id, q.question_id)] = res
                if not res.from_cache and res.llm_calls > 0 and idx < len(sample_qs):
                    time.sleep(8.0)
                elif res.fallback_used and res.error_detail and "429" in res.error_detail:
                    time.sleep(65.0)
                if idx % 24 == 0 or idx == len(sample_qs):
                    print(f"[Phase8C Transform {strat}] {idx}/{len(sample_qs)}", flush=True)
            tr_by_strategy[strat] = tr_map

    screen_summary: dict[str, Any] = {}
    pq_by_strategy: dict[str, dict[tuple[str, str], dict[str, Any]]] = {}
    selected_strats: list[str] = []

    if screen_path.is_file() and stage not in {"screen", "all"}:
        s_loaded = json.loads(screen_path.read_text(encoding="utf-8"))
        screen_summary = s_loaded["official_n48"]
        selected_strats = s_loaded["selected_for_pipeline"]
    elif stage in {"screen", "pipeline_gen", "pipeline_judge", "all"}:
        off_72 = [q for q in sample_qs if q.suite_id in OFFICIAL_SUITES]
        rb_72 = [q for q in sample_qs if q.suite_id == "redbooks_eval_v1"]
        rb_screen: dict[str, Any] = {}
        for strat in ("Q0_control", "Q1_det_norm", "Q2_llm_rewrite", "Q3_multi_query"):
            s_off, pq_off = _eval_retrieval_list(qs=off_72, tr_map=tr_by_strategy[strat], eval_cfg=eval_cfg, reg=reg, cfg_sha=cfg_sha, client=client, v1024_emb=v1024_emb, bge_tok=bge_tok)
            s_rb, pq_rb = _eval_retrieval_list(qs=rb_72, tr_map=tr_by_strategy[strat], eval_cfg=eval_cfg, reg=reg, cfg_sha=cfg_sha, client=client, v1024_emb=v1024_emb, bge_tok=bge_tok)
            screen_summary[strat] = s_off
            rb_screen[strat] = s_rb
            pq_by_strategy[strat] = {**pq_off, **pq_rb}

        # Select promising strategies that improve over Q0_control (or best candidate if >= Q0)
        q0_score = (
            float(screen_summary["Q0_control"]["retrieval"]["hit_rate@8"])
            + float(screen_summary["Q0_control"]["retrieval"]["mrr@8"])
            + float(screen_summary["Q0_control"]["gold_in_assembled_context_rate"])
        )
        scored_cands = []
        for strat in ("Q1_det_norm", "Q2_llm_rewrite", "Q3_multi_query"):
            sc = (
                float(screen_summary[strat]["retrieval"]["hit_rate@8"])
                + float(screen_summary[strat]["retrieval"]["mrr@8"])
                + float(screen_summary[strat]["gold_in_assembled_context_rate"])
            )
            scored_cands.append((sc, strat))
        scored_cands.sort(reverse=True)
        selected_strats = [s for sc, s in scored_cands if sc > q0_score][:2] or [scored_cands[0][1]]
        screen_path.write_text(json.dumps({"official_n48": screen_summary, "provisional_redbooks_n24": rb_screen, "selected_for_pipeline": selected_strats}, indent=2) + "\n", encoding="utf-8")

    # Stage 3: Pipeline-level semantic eval (P0 prompt) for selected_strats
    v12_rows = [json.loads(ln) for ln in (root / ".cache/evaluation/phase7b/v1_2_fixed.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip() and json.loads(ln).get("completion_status") == "complete"]
    v2_p0_rows = [json.loads(ln) for ln in (root / ".cache/evaluation/phase8a/v2_doc2.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip() and json.loads(ln).get("completion_status") == "complete"]
    v2_p0_map = {(r["suite_id"], r["question_id"]): r for r in v2_p0_rows}

    judge_map: dict[tuple[str, str, str], dict[str, Any]] = {}
    for ln in (root / ".cache/evaluation/phase7b/judge_scores_v2_1.jsonl").read_text(encoding="utf-8").splitlines():
        if ln.strip():
            j = json.loads(ln)
            if j.get("condition") == "v1_2_fixed" and j.get("eval_status") == "ok":
                judge_map[("v1_2_fixed", j["suite_id"], j["question_id"])] = j
    for ln in (root / ".cache/evaluation/phase8a/judge_scores_v2_1.jsonl").read_text(encoding="utf-8").splitlines():
        if ln.strip():
            j = json.loads(ln)
            if j.get("condition") == "v2_doc2" and j.get("eval_status") == "ok":
                judge_map[("v2_doc2_P0", j["suite_id"], j["question_id"])] = j

    p0_sha = compute_prompt_sha256()
    p0_tpl = build_grounded_prompt()
    pipe_off: dict[str, Any] = {}
    pipe_rb: dict[str, Any] = {}
    paired: dict[str, Any] = {}
    langfuse_traces: list[dict[str, Any]] = []

    if stage in {"pipeline_gen", "pipeline_judge", "all"}:
        # Ensure pq_by_strategy is populated for selected_strats
        for strat in selected_strats:
            if strat not in pq_by_strategy:
                _, pq_off = _eval_retrieval_list(qs=[q for q in sample_qs if q.suite_id in OFFICIAL_SUITES], tr_map=tr_by_strategy[strat], eval_cfg=eval_cfg, reg=reg, cfg_sha=cfg_sha, client=client, v1024_emb=v1024_emb, bge_tok=bge_tok)
                _, pq_rb = _eval_retrieval_list(qs=[q for q in sample_qs if q.suite_id == "redbooks_eval_v1"], tr_map=tr_by_strategy[strat], eval_cfg=eval_cfg, reg=reg, cfg_sha=cfg_sha, client=client, v1024_emb=v1024_emb, bge_tok=bge_tok)
                pq_by_strategy[strat] = {**pq_off, **pq_rb}

        rows_by_strat: dict[str, list[dict[str, Any]]] = {}
        for strat in selected_strats:
            cp_path = cache_dir / f"pipeline_{strat}.jsonl"
            done_k: dict[str, dict[str, Any]] = {}
            if cp_path.is_file():
                for ln in cp_path.read_text(encoding="utf-8").splitlines():
                    if ln.strip():
                        r = json.loads(ln)
                        if r.get("completion_status") == "complete" and r.get("generation_cache_key"):
                            done_k[r["generation_cache_key"]] = r
            strat_rows: list[dict[str, Any]] = []
            if stage in {"pipeline_gen", "all"}:
                consec_infra = 0
                for idx, q in enumerate(sample_qs, start=1):
                    pq = pq_by_strategy[strat][(q.suite_id, q.question_id)]
                    tr = tr_by_strategy[strat][(q.suite_id, q.question_id)]
                    p_ctx = str(pq["packed_context"])
                    ctx_sha = str(pq["packed_context_sha256"])
                    g_key = compute_generation_cache_key(
                        question=q.question,
                        model_id=llm_pin.model_id,
                        temperature=llm_pin.temperature,
                        max_tokens=llm_pin.max_tokens,
                        seed=llm_pin.seed,
                        prompt_version=PROMPT_VERSION,
                        prompt_sha256=p0_sha,
                        packed_context_sha256=ctx_sha,
                    )
                    base_p0 = v2_p0_map[(q.suite_id, q.question_id)]
                    base_ctx_sha = hashlib.sha256(str(base_p0["packed_context"]).encode("utf-8")).hexdigest()
                    if g_key in done_k:
                        strat_rows.append(done_k[g_key])
                        continue
                    if ctx_sha == base_ctx_sha:
                        row = dict(base_p0)
                        row["condition"] = strat
                        row["generation_cache_key"] = g_key
                        row["reused_identical_context"] = True
                        row["transform_llm_calls"] = tr.llm_calls
                        row["transform_est_cost_usd"] = tr.est_cost_usd
                        row["retrieval_latency_ms"] = pq["retrieval_latency_ms"]
                        done_k[g_key] = row
                        with cp_path.open("a", encoding="utf-8") as fh:
                            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                        strat_rows.append(row)
                        continue
                    try:
                        breaker.check_allowed()
                        ai_msg, rec = chat_model.invoke(p0_tpl.format_messages(question=q.question, context=p_ctx))
                        breaker.record_success()
                        consec_infra = 0
                        ans = str(getattr(ai_msg, "content", ai_msg) or "")
                        abstained = is_abstention(ans)
                        d_ids = list(pq["retrieved_doc_ids"])
                        supplied_cnt = len(pq["supplied_chunk_ids"]) if "supplied_chunk_ids" in pq else len(d_ids)
                        pre = deterministic_citation_precheck(
                            ans,
                            p_ctx,
                            is_abstention=abstained,
                            supplied_count=supplied_cnt,
                        )
                        c_docs = [d_ids[int(s[1:]) - 1] for s in pre["cited_ids"] if 1 <= int(s[1:]) <= len(d_ids)]
                        cite_prec, _ = compute_citation_metrics(c_docs, [], list(q.reference_doc_ids), list(q.reference_evidence_ids), invalid_citation_refs=list(pre["invalid_cited_ids"]))
                        tok_f1, _ = compute_token_f1_em(ans, q.reference_answer)
                        row = {
                            "condition": strat,
                            "generation_cache_key": g_key,
                            "suite_id": q.suite_id,
                            "question_id": q.question_id,
                            "is_unanswerable": bool(q.is_unanswerable),
                            "completion_status": "complete" if rec.completion_status == "complete" else str(rec.completion_status),
                            "finish_reason": rec.finish_reason or "unknown",
                            "abstained": abstained,
                            "packed_context": p_ctx,
                            "answer": ans,
                            "retrieved_doc_ids": d_ids,
                            "retrieved_pages": pq["retrieved_pages"],
                            "gold_in_assembled_context": pq["gold_in_assembled_context"],
                            "citation_doc_precision": cite_prec,
                            "invalid_citation_refs": pre["invalid_cited_ids"],
                            "token_f1": tok_f1,
                            "prompt_tokens": int(rec.prompt_tokens or 0),
                            "completion_tokens": int(rec.completion_tokens or 0),
                            "generation_latency_ms": float(rec.latency_ms or 0.0),
                            "retrieval_latency_ms": pq["retrieval_latency_ms"],
                            "transform_llm_calls": tr.llm_calls,
                            "transform_est_cost_usd": tr.est_cost_usd,
                            "reused_identical_context": False,
                            "cost_usd": 0.0,
                        }
                    except Exception as exc:  # noqa: BLE001
                        breaker.record_failure(exc)
                        consec_infra += 1
                        row = {"condition": strat, "suite_id": q.suite_id, "question_id": q.question_id, "completion_status": "infra_error", "error_detail": str(exc)}
                    with cp_path.open("a", encoding="utf-8") as fh:
                        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                    if row["completion_status"] == "complete":
                        done_k[g_key] = row
                        strat_rows.append(row)
                    if consec_infra >= 3:
                        break
                    if idx < len(sample_qs):
                        time.sleep(65.0 if row["completion_status"] == "infra_error" and "429" in str(row.get("error_detail", "")) else 8.0)
            else:
                strat_rows = [json.loads(ln) for ln in cp_path.read_text(encoding="utf-8").splitlines() if ln.strip() and json.loads(ln).get("completion_status") == "complete"] if cp_path.is_file() else []
            rows_by_strat[strat] = strat_rows

        if stage in {"pipeline_judge", "all"}:
            cpj = cache_dir / "judge_scores_phase9a.jsonl"
            if cpj.is_file():
                for ln in cpj.read_text(encoding="utf-8").splitlines():
                    if ln.strip():
                        j = json.loads(ln)
                        if j.get("eval_status") == "ok":
                            judge_map[(j["condition"], j["suite_id"], j["question_id"])] = j
            g_client = GeminiDecisionsClient(api_key=load_gemini_api_key(root), cache=DecisionResponseCache(root / ".cache/evaluation/gemini_decisions_cache.sqlite"))
            judge = GeminiDecisionsJudgeV2(client=g_client, rubrics_path=root / "configs/judge_rubrics.v2.1.yaml")
            try:
                for strat, srows in rows_by_strat.items():
                    for r in srows:
                        key = (strat, r["suite_id"], r["question_id"])
                        q = q_map[(r["suite_id"], r["question_id"])]
                        identity = judge.evaluation_identity(question=q.question, is_unanswerable=bool(q.is_unanswerable), reference_answer=q.reference_answer, context=str(r["packed_context"]), candidate_answer=str(r["answer"]), supplied_count=len(r["supplied_chunk_ids"]) if "supplied_chunk_ids" in r else None)
                        if judge_map.get(key, {}).get("evaluation_identity") == identity:
                            continue
                        try:
                            jres = judge.evaluate(question=q.question, is_unanswerable=bool(q.is_unanswerable), reference_answer=q.reference_answer, context=str(r["packed_context"]), candidate_answer=str(r["answer"]), supplied_count=len(r["supplied_chunk_ids"]) if "supplied_chunk_ids" in r else None)
                            entry = {"condition": strat, "suite_id": r["suite_id"], "question_id": r["question_id"], **jres.model_dump()}
                        except GeminiDecisionsError as exc:
                            entry = {"condition": strat, "suite_id": r["suite_id"], "question_id": r["question_id"], "eval_status": "infra_error", "error_detail": str(exc)}
                        entry["evaluation_identity"] = identity
                        judge_map[key] = entry
                        with cpj.open("a", encoding="utf-8") as fh:
                            fh.write(json.dumps(entry) + "\n")
            finally:
                g_client.close()

        def _sum_pipe(cname: str, rows: list[dict[str, Any]], suites: tuple[str, ...]) -> dict[str, Any]:
            sub = [r for r in rows if r["suite_id"] in suites]
            ret_l, gold_c, cite_p, tok_f = [], [], [], []
            ctx_r, faith, ans_r, corr, comp, cite_s = [], [], [], [], [], []
            in_t, out_t, vis_t, lats, tr_costs = [], [], [], [], []
            tr_calls = abst_tp = abst_fp = abst_fn = 0
            for r in sub:
                q = q_map[(r["suite_id"], r["question_id"])]
                is_pg = r["suite_id"] == "redbooks_eval_v1"
                if not q.is_unanswerable:
                    ret_l.append(evaluate_retrieval_for_question(q, list(r.get("retrieved_doc_ids") or []), [tuple(p) for p in (r.get("retrieved_pages") or [])] if is_pg else [], [1, 3, 5, 8]))
                    gold_c.append(1 if r.get("gold_in_assembled_context") else 0)
                if r.get("completion_status") == "complete":
                    in_t.append(int(r.get("prompt_tokens") or 0))
                    out_t.append(int(r.get("completion_tokens") or 0))
                    vis_t.append(bge_tok.count_content_tokens(str(r.get("answer") or "")))
                    lats.append(float(r.get("generation_latency_ms") or 0.0) + float(r.get("retrieval_latency_ms") or 0.0))
                    tr_calls += int(r.get("transform_llm_calls") or 0)
                    tr_costs.append(float(r.get("transform_est_cost_usd") or 0.0))
                    if not q.is_unanswerable:
                        tok_f.append(float(r.get("token_f1") or 0.0))
                    if r.get("citation_doc_precision") is not None:
                        cite_p.append(float(r["citation_doc_precision"]))
                    ab = bool(r.get("abstained"))
                    if ab and q.is_unanswerable:
                        abst_tp += 1
                    elif ab and not q.is_unanswerable:
                        abst_fp += 1
                    elif (not ab) and q.is_unanswerable:
                        abst_fn += 1
                j = judge_map.get((cname, r["suite_id"], r["question_id"]))
                if j and j.get("eval_status") == "ok":
                    ctx_r.append(float(j["context_relevance"]))
                    faith.append(float(j["faithfulness"]))
                    ans_r.append(float(j["relevance"]))
                    corr.append(float(j["correctness"]))
                    comp.append(float(j["technical_completeness"]))
                    cite_s.append(float(j["citation_support"]))
            mean_in = statistics.mean(in_t) if in_t else 0.0
            mean_out = statistics.mean(out_t) if out_t else 0.0
            est_per_ans = (((mean_in * 0.15) + (mean_out * 0.60)) / 1_000_000.0) + (statistics.mean(tr_costs) if tr_costs else 0.0)
            pass_rate = (sum(1 for c in corr if c >= 0.70) / len(corr)) if corr else 0.0
            est_per_corr = round(est_per_ans / pass_rate, 6) if pass_rate > 0 else None
            return {
                "n": len(sub),
                "scorable": len(corr),
                "retrieval": aggregate_retrieval_metrics(ret_l) if ret_l else {},
                "gold_in_assembled_context_rate": round(statistics.mean(gold_c), 4) if gold_c else 0.0,
                "rag_triad": {
                    "context_relevance": round(statistics.mean(ctx_r), 4) if ctx_r else None,
                    "groundedness_faithfulness": round(statistics.mean(faith), 4) if faith else None,
                    "answer_relevance": round(statistics.mean(ans_r), 4) if ans_r else None,
                },
                "correctness": round(statistics.mean(corr), 4) if corr else None,
                "correctness_pass_rate": round(pass_rate, 4),
                "technical_completeness": round(statistics.mean(comp), 4) if comp else None,
                "citation_doc_precision": round(statistics.mean(cite_p), 4) if cite_p else 0.0,
                "citation_support": round(statistics.mean(cite_s), 4) if cite_s else None,
                "token_f1_answerable": round(statistics.mean(tok_f), 4) if tok_f else 0.0,
                "low_faithfulness_non_abstained_rate": compute_low_faithfulness_non_abstained_rate(sub, judge_map, cname),
                "abstention": compute_abstention_prf(abst_tp, abst_fp, abst_fn),
                "efficiency_and_cost": {
                    "transform_llm_calls": tr_calls,
                    "generation_llm_calls": len(in_t),
                    "mean_prompt_tokens": round(mean_in, 1),
                    "mean_provider_completion_tokens": round(mean_out, 1),
                    "mean_estimated_visible_tokens_bge_tok": round(statistics.mean(vis_t), 1) if vis_t else 0.0,
                    "e2e_latency": _p50_p95(lats),
                    "est_paid_prod_usd_per_answer_ref_tier": round(est_per_ans, 6),
                    "est_paid_prod_usd_per_correct_answer_ref_tier": est_per_corr,
                    "actual_experimental_cost_usd": 0.0,
                },
            }

        for cname, crows in [("v1_2_fixed", v12_rows), ("v2_doc2_P0", v2_p0_rows), *[(s, rows_by_strat[s]) for s in selected_strats]]:
            pipe_off[cname] = _sum_pipe(cname, crows, OFFICIAL_SUITES)
            pipe_rb[cname] = _sum_pipe(cname, crows, ("redbooks_eval_v1",))

        for strat in selected_strats:
            for base in ("v2_doc2_P0", "v1_2_fixed"):
                pr: dict[str, Any] = {}
                for dim in ("correctness", "context_relevance", "faithfulness", "relevance", "technical_completeness", "citation_support"):
                    bv, cv = {}, {}
                    for q in sample_qs:
                        if q.suite_id not in OFFICIAL_SUITES:
                            continue
                        jb, jc = judge_map.get((base, q.suite_id, q.question_id)), judge_map.get((strat, q.suite_id, q.question_id))
                        if jb and jc and jb.get("eval_status") == "ok" and jc.get("eval_status") == "ok":
                            qk = f"{q.suite_id}::{q.question_id}"
                            bv[qk], cv[qk] = float(jb[dim]), float(jc[dim])
                    if bv:
                        pr[dim] = compute_paired_comparison(bv, cv)
                paired[f"{strat}_vs_{base}_official"] = pr

        # Emit 4 verified Langfuse traces for the top selected strategy
        if selected_strats and stage in {"pipeline_judge", "all"}:
            mgr = RAGObservabilityManager.from_yaml(root / "configs/observability.v1.yaml", repo_root=root)
            env = ObservabilityEnvSettings()
            pub = env.langfuse_public_key.get_secret_value().strip() if env.langfuse_public_key else ""
            sec = env.langfuse_secret_key.get_secret_value().strip() if env.langfuse_secret_key else ""
            host = (env.langfuse_host or env.langfuse_base_url or "https://cloud.langfuse.com").strip().rstrip("/")
            top_s = selected_strats[0]
            for q in [x for x in sample_qs if x.suite_id in OFFICIAL_SUITES][:4]:
                tr = tr_by_strategy[top_s][(q.suite_id, q.question_id)]
                sess = mgr.start_trace(
                    trace_name=f"phase8c_{top_s}",
                    pipeline_id=top_s,
                    config_sha256=cfg_sha,
                    split="dev",
                    original_query=q.question,
                    prompt_version=PROMPT_VERSION,
                    prompt_sha256=p0_sha,
                )
                sess.add_stage_span(
                    stage="retrieval",
                    latency_ms=tr.latency_ms,
                    attributes={"original_query": tr.original_query, "transformed_queries": tr.transformed_queries, "additional_est_cost_usd": tr.est_cost_usd},
                )
                rec = sess.finish()
                obs_ok = False
                if mgr.langfuse.status == "active_hosted" and pub and sec:
                    time.sleep(1.0)
                    r_obs = httpx.get(f"{host}/api/public/v2/observations", params={"traceId": rec.trace_id, "limit": 10}, auth=(pub, sec), timeout=10.0)
                    obs_ok = r_obs.status_code == 200 and len(r_obs.json().get("data") or []) > 0
                langfuse_traces.append({"question_id": q.question_id, "trace_id": rec.trace_id, "remote_obs_verified": obs_ok})

    qt_cache.close()
    report = {
        "report_version": "phase8c_v1",
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "held_out_locked": True,
        "actual_experimental_cost_usd": 0.0,
        "stage1_analysis_522": analysis_data,
        "stage2_screen_72_official": screen_summary,
        "selected_for_pipeline": selected_strats,
        "pipeline_official_n48": pipe_off,
        "pipeline_provisional_redbooks_n24": pipe_rb,
        "paired_official_comparisons": paired,
        "langfuse_traces": langfuse_traces,
    }

    rep_dir = root / "reports/evaluation"
    rep_dir.mkdir(parents=True, exist_ok=True)
    jp = rep_dir / "phase8c_query_engineering_current.json"
    tmp = jp.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, jp)

    lines = [
        "# Phase 8C Targeted Query Engineering Report",
        "",
        f"- Generated: `{report['generated_at']}` | Selected: `{selected_strats}` | Paid Cost: `$0.00` | `held_out`: locked",
        "",
        "## 1. Component-Level Screening (`n=48` Official Dev)",
        "",
        "| Strategy | Hit@1 | Hit@8 | Prec@8 | Rec@8 | MRR@8 | nDCG@8 | Recall@48 | Gold Packed | Ident Pres | Fallbacks |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for strat, d in screen_summary.items():
        r = d["retrieval"]
        lines.append(
            f"| `{strat}` | {r.get('hit_rate@1')} | {r.get('hit_rate@8')} | {r.get('precision@8')} | {r.get('recall@8')} | "
            f"{r.get('mrr@8')} | {r.get('ndcg@8')} | {d['candidate_pool_recall@48']} | {d['gold_in_assembled_context_rate']} | "
            f"{d['mean_identifier_preservation_rate']} | {d['fallback_count']} |"
        )
    lines.extend([
        "",
        "## 2. Pipeline-Level Official Evaluation (`n=48`, `P0` Prompt)",
        "",
        r"| Condition | Scorable | Hit@8 | CtxRel | Groundedness | AnsRel | Correctness | Completeness | Cite Doc Prec | Cite Sup | Abst F1 | Low Faithfulness Rate | Est \$/Ans | Est \$/Correct |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for cname, d in pipe_off.items():
        rt = d["rag_triad"]
        ec = d["efficiency_and_cost"]
        lines.append(
            f"| `{cname}` | {d['scorable']}/{d['n']} | {d['retrieval'].get('hit_rate@8')} | "
            f"{rt['context_relevance']} | {rt['groundedness_faithfulness']} | {rt['answer_relevance']} | "
            f"{d['correctness']} | {d['technical_completeness']} | {d['citation_doc_precision']} | "
            f"{d['citation_support']} | {d['abstention']['abstention_f1']} | {d['low_faithfulness_non_abstained_rate']} | "
            f"{ec['est_paid_prod_usd_per_answer_ref_tier']} | {ec['est_paid_prod_usd_per_correct_answer_ref_tier']} |"
        )
    md_path = rep_dir / "phase8c_query_engineering_current.md"
    tmp_md = md_path.with_suffix(".md.tmp")
    tmp_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp_md, md_path)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Phase 8C targeted query engineering evaluation.")
    parser.add_argument("--stage", choices=("analysis", "screen", "pipeline_gen", "pipeline_judge", "all"), default="all")
    args = parser.parse_args()
    res = run_phase8c(stage=args.stage)
    print(json.dumps({
        "taxonomy_522": res["stage1_analysis_522"].get("failure_taxonomy_522"),
        "selected": res["selected_for_pipeline"],
        "pipeline_official_n48": {
            k: {"scorable": v["scorable"], "hit@8": v["retrieval"].get("hit_rate@8"), "correctness": v["correctness"], "cost_per_correct": v["efficiency_and_cost"]["est_paid_prod_usd_per_correct_answer_ref_tier"]}
            for k, v in res["pipeline_official_n48"].items()
        },
        "langfuse_traces": res["langfuse_traces"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
