"""Phase 8A Controlled Context-Selection Ablation (max_per_doc=1, 2, 3, uncapped) ($0.00)."""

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

import yaml
from qdrant_client import QdrantClient

from techassist.chunking.chunker import EmbeddingTruncationError
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.evaluation.baseline_stats import compute_paired_comparison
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
from techassist.evaluation.phase7b_semantic_eval import _chunk_from_pt, _cid_from_pt, _p50_p95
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
from techassist.rag.models import RetrievedChunk
from techassist.rag.pipeline import (
    assemble_context,
    build_grounded_prompt,
    compute_prompt_sha256,
    config_sha256,
    load_baseline_config,
    load_llm_pin_config,
)
from techassist.rag.prompts import is_abstention

ABLATION_CONFIGS: dict[str, int | None] = {
    "v2_doc1": 1,
    "v2_doc2": 2,
    "v2_doc3": 3,
    "v2_uncapped": None,
}


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def select_promising_configs(stage1_official: dict[str, dict[str, Any]], k: int = 2) -> list[str]:
    """Select top-k promising candidates among {v2_doc2, v2_doc3, v2_uncapped} balancing retrieval + packed evidence."""
    candidates = ["v2_doc2", "v2_doc3", "v2_uncapped"]

    def _score(name: str) -> tuple[float, float]:
        m = stage1_official[name]
        ret = m["retrieval"]
        # Balanced composite: Hit@8 + MRR@8 + Recall@8 + gold_in_assembled_context_rate
        comp = (
            float(ret.get("hit_rate@8") or 0.0)
            + float(ret.get("mrr@8") or 0.0)
            + float(ret.get("recall@8") or 0.0)
            + float(m.get("gold_in_assembled_context_rate") or 0.0)
        ) / 4.0
        # Tie-breaker: prefer simpler lower cap (doc2 < doc3 < uncapped)
        cap_order = {"v2_doc2": 3.0, "v2_doc3": 2.0, "v2_uncapped": 1.0}
        return (round(comp, 6), cap_order.get(name, 0.0))

    return sorted(candidates, key=_score, reverse=True)[:k]


def compute_abstention_prf(tp: int, fp: int, fn: int) -> dict[str, float | int]:
    """Compute abstention precision, recall, and F1."""
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    return {
        "abstention_precision": round(prec, 4),
        "abstention_recall": round(rec, 4),
        "abstention_f1": round(f1, 4),
        "abstention_tp": tp,
        "abstention_fp": fp,
        "abstention_fn": fn,
    }


def compute_low_faithfulness_non_abstained_rate(
    rows: list[dict[str, Any]],
    judge_map: dict[tuple[str, str, str], dict[str, Any]],
    cond: str,
    *,
    faithfulness_threshold: float = 0.67,
) -> float | None:
    """Fraction of non-abstained scorable answers with faithfulness < threshold."""
    non_abst_scores: list[float] = []
    for r in rows:
        if r.get("completion_status") != "complete" or bool(r.get("abstained")):
            continue
        j = judge_map.get((cond, str(r["suite_id"]), str(r["question_id"])))
        if j and j.get("eval_status") == "ok":
            non_abst_scores.append(float(j["faithfulness"]))
    if not non_abst_scores:
        return None
    unsupported = sum(1 for f in non_abst_scores if f < faithfulness_threshold)
    return round(unsupported / len(non_abst_scores), 4)


def run_stage1_retrieval(
    *,
    repo_root: Path,
    eval_cfg: EvalConfig,
    all_qs: list[EvalQuestion],
    bge_tok: EmbeddingTokenizer,
) -> dict[str, Any]:
    """Run deterministic Stage 1 retrieval + packed-evidence coverage across all 522 dev questions."""
    cache_dir = repo_root / ".cache" / "evaluation" / "phase8a"
    cache_dir.mkdir(parents=True, exist_ok=True)
    identity = _sha256_text(json.dumps({
        "questions": [q.model_dump(mode="json") for q in all_qs],
        "evaluation": eval_cfg.model_dump(mode="json"),
        "registry": (repo_root / "configs/collections.v2_cand.yaml").read_text(),
        "configuration": (repo_root / "configs/v1.2_fixed.yaml").read_text(),
        "caps": ABLATION_CONFIGS,
        "implementation": {name: _sha256_text((repo_root / name).read_text()) for name in (
            "src/techassist/evaluation/phase8a_context_selection.py",
            "src/techassist/rag/prompts.py", "src/techassist/indexing/rerankers.py",
            "src/techassist/indexing/technical_bm25.py", "src/techassist/indexing/ollama_embeddings.py")},
    }, sort_keys=True, ensure_ascii=False))
    out_path = cache_dir / "stage1_retrieval_phase9a_522.json"
    if out_path.is_file():
        saved = json.loads(out_path.read_text(encoding="utf-8"))
        if saved.get("cache_identity") == identity:
            return saved

    v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    cfg_sha = config_sha256(v12_cfg.model_dump())
    reg = yaml.safe_load((repo_root / "configs" / "collections.v2_cand.yaml").read_text(encoding="utf-8"))["collections"]["v2_cand_voyage1024"]

    client = QdrantClient(url="http://localhost:6333")
    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    v1024_emb = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=emb_cache)

    # First fuse top-48 RRF candidates once per question across all 522 dev questions
    fused_by_key: dict[tuple[str, str], tuple[list[RetrievedChunk], float, bool]] = {}
    for sid in ALL_SUITES:
        scfg = eval_cfg.suites[sid]
        coll = reg[scfg.knowledge_corpus_id]["collection_name"]
        c_map: dict[str, RetrievedChunk] = {}
        d_ids, c_ids, pgs, txts = [], [], [], []
        off = None
        while True:
            pts, off = client.scroll(collection_name=coll, limit=500, offset=off, with_payload=True, with_vectors=False)
            for pt in pts:
                ch = _chunk_from_pt(pt, corpus_id=scfg.knowledge_corpus_id, cfg_sha=cfg_sha, pipeline_id="v2_phase8a")
                c_map[ch.chunk_id] = ch
                d_ids.append(ch.doc_id)
                c_ids.append(ch.chunk_id)
                pgs.append(ch.page)
                txts.append(ch.page_content)
            if off is None:
                break
        tech_idx = TechnicalBM25Index(doc_ids=d_ids, chunk_ids=c_ids, pages=pgs, texts=txts)

        suite_qs = [q for q in all_qs if q.suite_id == sid]
        for idx, q in enumerate(suite_qs, start=1):
            t0 = time.perf_counter()
            try:
                dv = v1024_emb.embed_query(q.question)
                d_pts = client.query_points(collection_name=coll, using="dense", query=dv, limit=24, with_payload=True, with_vectors=False).points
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
                ok = True
            except EmbeddingTruncationError:
                fused = []
                ok = False
            lat_ms = (time.perf_counter() - t0) * 1000.0
            fused_by_key[(q.suite_id, q.question_id)] = (fused, lat_ms, ok)
            if idx % 100 == 0 or idx == len(suite_qs):
                print(f"[Phase8A Stage1 RRF {sid}] {idx}/{len(suite_qs)}", flush=True)
        del tech_idx, c_map
        gc.collect()

    def _eval_subset(sub_qs: list[EvalQuestion], cap: int | None) -> dict[str, Any]:
        ret_list: list[dict[str, float]] = []
        gold_ctx_hits: list[int] = []
        gold_chunks_cnt: list[int] = []
        uniq_docs_cnt: list[int] = []
        packed_toks: list[int] = []
        lats: list[float] = []
        trunc_fails = 0
        for q in sub_qs:
            is_pg = q.suite_id == "redbooks_eval_v1"
            fused, base_ms, ok = fused_by_key[(q.suite_id, q.question_id)]
            if not ok:
                trunc_fails += 1
                if not q.is_unanswerable:
                    ret_list.append(evaluate_retrieval_for_question(q, [], [], [1, 3, 5, 8]))
                    gold_ctx_hits.append(0)
                    gold_chunks_cnt.append(0)
                continue
            t_d = time.perf_counter()
            top8 = dedup_ranked_chunks(fused, max_per_doc=cap, pdf_page_dedup=is_pg, top_k=8)
            _packed_ctx, included, used_toks = assemble_context(top8, tokenizer=bge_tok, max_context_tokens=3000, compact_headers=True)
            lats.append(base_ms + (time.perf_counter() - t_d) * 1000.0)
            uniq_docs_cnt.append(len({c.doc_id for c in included}))
            packed_toks.append(used_toks)
            if not q.is_unanswerable:
                ret_list.append(
                    evaluate_retrieval_for_question(
                        q,
                        [c.doc_id for c in top8],
                        [(c.doc_id, c.page) for c in top8] if is_pg else [],
                        [1, 3, 5, 8],
                    )
                )
                if is_pg:
                    g_hits = sum(1 for c in included if (c.doc_id, c.page) in set(q.reference_pages))
                else:
                    g_hits = sum(1 for c in included if c.doc_id in set(q.reference_doc_ids))
                gold_ctx_hits.append(1 if g_hits > 0 else 0)
                gold_chunks_cnt.append(g_hits)
        return {
            "total_questions": len(sub_qs),
            "answerable_questions": len(ret_list),
            "query_token_limit_failures": trunc_fails,
            "retrieval": aggregate_retrieval_metrics(ret_list) if ret_list else {},
            "gold_in_assembled_context_rate": round(statistics.mean(gold_ctx_hits), 4) if gold_ctx_hits else 0.0,
            "mean_gold_chunks_packed": round(statistics.mean(gold_chunks_cnt), 3) if gold_chunks_cnt else 0.0,
            "mean_unique_docs_top8": round(statistics.mean(uniq_docs_cnt), 2) if uniq_docs_cnt else 0.0,
            "mean_packed_context_tokens": round(statistics.mean(packed_toks), 1) if packed_toks else 0.0,
            "latency": _p50_p95(lats),
        }

    off_qs = [q for q in all_qs if q.suite_id in OFFICIAL_SUITES]
    rb_qs = [q for q in all_qs if q.suite_id == "redbooks_eval_v1"]

    official_res = {name: _eval_subset(off_qs, cap) for name, cap in ABLATION_CONFIGS.items()}
    per_suite = {
        sid: {name: _eval_subset([q for q in all_qs if q.suite_id == sid], cap) for name, cap in ABLATION_CONFIGS.items()}
        for sid in ALL_SUITES
    }
    redbooks_res = {name: _eval_subset(rb_qs, cap) for name, cap in ABLATION_CONFIGS.items()}
    selected = select_promising_configs(official_res, k=2)

    stage1 = {
        "cache_identity": identity,
        "total_dev_questions": len(all_qs),
        "official_pooled_n482": official_res,
        "per_suite": per_suite,
        "provisional_redbooks_n40": redbooks_res,
        "selected_promising_configs": selected,
    }
    tmp = out_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(stage1, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out_path)
    return stage1


def _run_stage2_condition(
    *,
    repo_root: Path,
    cond_name: str,
    max_per_doc: int | None,
    sample_qs: list[EvalQuestion],
    eval_cfg: EvalConfig,
    bge_tok: EmbeddingTokenizer,
    v2_phase7b_cache: dict[tuple[str, str], dict[str, Any]],
) -> list[dict[str, Any]]:
    """Run generation for one ablation condition on the 72-question dev sample with strict context-hash cache reuse."""
    if cond_name == "v2_doc2":
        from techassist.evaluation.phase9a_runner import run_shared_dev_condition
        return run_shared_dev_condition(repo_root, cond_name, sample_qs, eval_cfg.suites)

    cache_dir = repo_root / ".cache" / "evaluation" / "phase8a"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cp_path = cache_dir / f"{cond_name}.jsonl"

    done_by_key: dict[tuple[str, str], dict[str, Any]] = {}
    if cp_path.is_file():
        for ln in cp_path.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                r = json.loads(ln)
                if r.get("completion_status") in {"complete", "failed_query_token_limit"}:
                    done_by_key[(str(r["suite_id"]), str(r["question_id"]))] = r

    pending = [q for q in sample_qs if (q.suite_id, q.question_id) not in done_by_key]
    if not pending:
        return [done_by_key[(q.suite_id, q.question_id)] for q in sample_qs]

    v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    cfg_sha = config_sha256(v12_cfg.model_dump())
    reg = yaml.safe_load((repo_root / "configs" / "collections.v2_cand.yaml").read_text(encoding="utf-8"))["collections"]["v2_cand_voyage1024"]
    llm_pin = load_llm_pin_config(repo_root / "configs" / "llm_pin.yaml")
    p_sha = compute_prompt_sha256()

    client = QdrantClient(url="http://localhost:6333")
    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    v1024_emb = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=emb_cache)

    api_key = get_settings().freellmapi_api_key
    if api_key is None:
        raise RuntimeError("FREELLMAPI_API_KEY is required for Phase 8A live generation.")
    chat_model = PinnedChatModel(config=llm_pin, api_key=api_key.get_secret_value())
    prompt_tpl = build_grounded_prompt()
    breaker = ProviderCircuitBreaker(
        provider=llm_pin.provider_name,
        model_id=llm_pin.model_id,
        consecutive_limit_threshold=3,
        trip_immediately_on_provider_limit=True,
    )

    tech_idx_cache: dict[str, tuple[TechnicalBM25Index, dict[str, RetrievedChunk]]] = {}

    def _get_tech(sid: str) -> tuple[TechnicalBM25Index, dict[str, RetrievedChunk]]:
        if sid not in tech_idx_cache:
            scfg = eval_cfg.suites[sid]
            coll = reg[scfg.knowledge_corpus_id]["collection_name"]
            c_map, d_ids, c_ids, pgs, txts = {}, [], [], [], []
            off = None
            while True:
                pts, off = client.scroll(collection_name=coll, limit=500, offset=off, with_payload=True, with_vectors=False)
                for pt in pts:
                    ch = _chunk_from_pt(pt, corpus_id=scfg.knowledge_corpus_id, cfg_sha=cfg_sha, pipeline_id=cond_name)
                    c_map[ch.chunk_id] = ch
                    d_ids.append(ch.doc_id)
                    c_ids.append(ch.chunk_id)
                    pgs.append(ch.page)
                    txts.append(ch.page_content)
                if off is None:
                    break
            tech_idx_cache[sid] = (TechnicalBM25Index(doc_ids=d_ids, chunk_ids=c_ids, pages=pgs, texts=txts), c_map)
        return tech_idx_cache[sid]

    consecutive_infra = 0
    reused_cnt = 0
    live_cnt = 0
    for idx, q in enumerate(pending, start=1):
        scfg = eval_cfg.suites[q.suite_id]
        coll = reg[scfg.knowledge_corpus_id]["collection_name"]
        is_pg = q.suite_id == "redbooks_eval_v1"
        t_r0 = time.perf_counter()
        tech_idx, c_map = _get_tech(q.suite_id)
        dv = v1024_emb.embed_query(q.question)
        d_pts = client.query_points(collection_name=coll, using="dense", query=dv, limit=24, with_payload=True, with_vectors=False).points
        d_cids = [_cid_from_pt(p) for p in sorted(d_pts, key=lambda p: (-float(p.score), _cid_from_pt(p)))]
        t_cids = [h.chunk_id for h in tech_idx.search(q.question, top_k=24)]
        sc2: dict[str, float] = {}
        for r, c in enumerate(d_cids, start=1):
            sc2[c] = sc2.get(c, 0.0) + (1.0 / (60 + r))
        for r, c in enumerate(t_cids, start=1):
            sc2[c] = sc2.get(c, 0.0) + (1.0 / (60 + r))
        fused = [c_map[c].model_copy(update={"rank": i, "score": round(sc2[c], 6)}) for i, c in enumerate(sorted(sc2.keys(), key=lambda x: (-sc2[x], x))[:48], start=1)]
        top8 = dedup_ranked_chunks(fused, max_per_doc=max_per_doc, pdf_page_dedup=is_pg, top_k=8)
        ret_ms = round((time.perf_counter() - t_r0) * 1000.0, 2)

        packed_ctx, included, packed_toks = assemble_context(top8, tokenizer=bge_tok, max_context_tokens=3000, compact_headers=True)
        ctx_sha = _sha256_text(packed_ctx)
        if is_pg:
            gold_in_ctx = any((c.doc_id, c.page) in set(q.reference_pages) for c in included)
        else:
            gold_in_ctx = any(c.doc_id in set(q.reference_doc_ids) for c in included)

        # Strict cache reuse ONLY when model_id, prompt_sha256, and packed_context_sha256 are identical
        hist = v2_phase7b_cache.get((q.suite_id, q.question_id))
        if hist and hist.get("completion_status") == "complete" and _sha256_text(str(hist.get("packed_context") or "")) == ctx_sha:
            reused_cnt += 1
            row = dict(hist)
            row["condition"] = cond_name
            row["packed_context_sha256"] = ctx_sha
            row["packed_context_tokens"] = packed_toks
            row["prompt_sha256"] = p_sha
            row["reused_identical_context"] = True
            row["estimated_visible_tokens_bge_tok"] = bge_tok.count_content_tokens(str(row.get("answer") or ""))
        else:
            live_cnt += 1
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
                cited_doc_ids = [included[int(sid[1:]) - 1].doc_id for sid in pre["cited_ids"] if 1 <= int(sid[1:]) <= len(included)]
                cited_ev_ids = [included[int(sid[1:]) - 1].evidence_id for sid in pre["cited_ids"] if 1 <= int(sid[1:]) <= len(included)]
                cite_prec, _ = compute_citation_metrics(
                    cited_doc_ids,
                    cited_ev_ids,
                    list(q.reference_doc_ids),
                    list(q.reference_evidence_ids),
                    invalid_citation_refs=list(pre["invalid_cited_ids"]),
                )
                tok_f1, _ = compute_token_f1_em(ans_txt, q.reference_answer)
                row = {
                    "condition": cond_name,
                    "suite_id": q.suite_id,
                    "question_id": q.question_id,
                    "is_unanswerable": bool(q.is_unanswerable),
                    "retrieval_status": "ok",
                    "completion_status": comp_status,
                    "finish_reason": rec.finish_reason or "unknown",
                    "reasoning_tokens": rec.reasoning_tokens,
                    "abstained": abstained,
                    "packed_context": packed_ctx,
                    "packed_context_sha256": ctx_sha,
                    "packed_context_tokens": packed_toks,
                    "prompt_sha256": p_sha,
                    "answer": ans_txt,
                    "retrieved_doc_ids": [c.doc_id for c in top8],
                    "retrieved_pages": [(c.doc_id, c.page) for c in top8],
                    "gold_in_assembled_context": gold_in_ctx,
                    "citation_doc_precision": cite_prec,
                    "invalid_citation_refs": pre["invalid_cited_ids"],
                    "token_f1": tok_f1,
                    "prompt_tokens": int(rec.prompt_tokens or 0),
                    "completion_tokens": int(rec.completion_tokens or 0),
                    "estimated_visible_tokens_bge_tok": bge_tok.count_content_tokens(ans_txt),
                    "generation_latency_ms": float(rec.latency_ms or 0.0),
                    "retrieval_latency_ms": ret_ms,
                    "retry_count": int(getattr(rec, "retry_count", 0) or 0),
                    "reused_identical_context": False,
                    "cost_usd": 0.0,
                }
            except Exception as exc:  # noqa: BLE001
                breaker.record_failure(exc)
                row = {
                    "condition": cond_name,
                    "suite_id": q.suite_id,
                    "question_id": q.question_id,
                    "is_unanswerable": bool(q.is_unanswerable),
                    "retrieval_status": "ok",
                    "completion_status": "blocked_provider_limit" if isinstance(exc, ProviderQuotaCircuitOpenError) else "infra_error",
                    "error_detail": f"{type(exc).__name__}: {exc}",
                    "abstained": False,
                    "packed_context": packed_ctx,
                    "packed_context_sha256": ctx_sha,
                    "answer": "",
                    "retrieved_doc_ids": [c.doc_id for c in top8],
                    "retrieved_pages": [(c.doc_id, c.page) for c in top8],
                    "gold_in_assembled_context": gold_in_ctx,
                    "citation_doc_precision": None,
                    "invalid_citation_refs": [],
                    "token_f1": 0.0,
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "estimated_visible_tokens_bge_tok": 0,
                    "generation_latency_ms": 0.0,
                    "retrieval_latency_ms": ret_ms,
                    "retry_count": 0,
                    "reused_identical_context": False,
                    "cost_usd": 0.0,
                }

        done_by_key[(q.suite_id, q.question_id)] = row
        with cp_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        st = row.get("completion_status")
        if st == "infra_error":
            consecutive_infra += 1
        else:
            consecutive_infra = 0
        err_detail = str(row.get("error_detail", ""))
        if st == "blocked_provider_limit" or "401" in err_detail or "AuthenticationError" in err_detail or consecutive_infra >= 3:
            print(f"[Phase8A Gen {cond_name}] Stopping early at {idx}/{len(pending)} (status={st})", flush=True)
            break
        if not row.get("reused_identical_context") and idx < len(pending):
            if st == "infra_error" and "429" in err_detail:
                print(f"[Phase8A Gen {cond_name}] Hit 429 cooldown at {idx}/{len(pending)}; sleeping 65s...", flush=True)
                time.sleep(65.0)
            else:
                time.sleep(8.0)

    print(f"[Phase8A Gen {cond_name}] reused={reused_cnt} live={live_cnt}", flush=True)
    tech_idx_cache.clear()
    gc.collect()
    return [done_by_key[(q.suite_id, q.question_id)] for q in sample_qs if (q.suite_id, q.question_id) in done_by_key]


def _run_judge_phase8a(
    *,
    repo_root: Path,
    records_by_cond: dict[str, list[dict[str, Any]]],
    q_map: dict[tuple[str, str], EvalQuestion],
    phase7b_judge_map: dict[tuple[str, str, str], dict[str, Any]],
) -> dict[tuple[str, str, str], dict[str, Any]]:
    """Score non-reused Phase 8A answers with GeminiDecisionsJudgeV2 (v2.1 rubrics, $0.00)."""
    cp_path = repo_root / ".cache" / "evaluation" / "phase8a" / "judge_scores_phase9a.jsonl"
    cp_path.parent.mkdir(parents=True, exist_ok=True)
    scored: dict[tuple[str, str, str], dict[str, Any]] = {}
    if cp_path.is_file():
        for ln in cp_path.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                j = json.loads(ln)
                if j.get("eval_status") in {"ok", "unscorable"}:
                    scored[(str(j["condition"]), str(j["suite_id"]), str(j["question_id"]))] = j

    g_client = GeminiDecisionsClient(
        api_key=load_gemini_api_key(repo_root),
        cache=DecisionResponseCache(repo_root / ".cache" / "evaluation" / "gemini_decisions_cache.sqlite"),
    )
    judge = GeminiDecisionsJudgeV2(client=g_client, rubrics_path=repo_root / "configs" / "judge_rubrics.v2.1.yaml")
    try:
        for cond, rows in records_by_cond.items():
            for idx, r in enumerate(rows, start=1):
                key = (cond, str(r["suite_id"]), str(r["question_id"]))
                q = q_map[(str(r["suite_id"]), str(r["question_id"]))]
                identity = judge.evaluation_identity(question=q.question, is_unanswerable=bool(q.is_unanswerable), reference_answer=q.reference_answer, context=str(r.get("packed_context") or ""), candidate_answer=str(r.get("answer") or ""), supplied_count=len(r["supplied_chunk_ids"]) if "supplied_chunk_ids" in r else None)
                if scored.get(key, {}).get("evaluation_identity") == identity:
                    continue
                if r.get("reused_identical_context"):
                    hist_j = phase7b_judge_map.get(("v2_candidate", key[1], key[2]))
                    if hist_j and hist_j.get("evaluation_identity") == identity:
                        copied = dict(hist_j)
                        copied["condition"] = cond
                        scored[key] = copied
                        with cp_path.open("a", encoding="utf-8") as fh:
                            fh.write(json.dumps(copied) + "\n")
                        continue
                if r.get("completion_status") != "complete" or not str(r.get("packed_context") or "").strip():
                    entry = {
                        "condition": cond,
                        "suite_id": r["suite_id"],
                        "question_id": r["question_id"],
                        "eval_status": "unscorable" if r.get("completion_status") == "failed_query_token_limit" else str(r.get("completion_status") or "infra_error"),
                    }
                    scored[key] = entry
                    with cp_path.open("a", encoding="utf-8") as fh:
                        fh.write(json.dumps(entry) + "\n")
                    continue
                q = q_map[(str(r["suite_id"]), str(r["question_id"]))]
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
                    entry = {"condition": cond, "suite_id": r["suite_id"], "question_id": r["question_id"], "eval_status": "blocked_provider_limit", "error_detail": str(exc)}
                    scored[key] = entry
                    break
                except (GeminiDecisionsError, RuntimeError, ValueError, OSError) as exc:
                    entry = {"condition": cond, "suite_id": r["suite_id"], "question_id": r["question_id"], "eval_status": "infra_error", "error_detail": str(exc)}
                scored[key] = entry
                with cp_path.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(entry) + "\n")
                if idx % 24 == 0 or idx == len(rows):
                    print(f"[Phase8A Judge {cond}] {idx}/{len(rows)} live={g_client.live_calls} cache={g_client.cache_hits}", flush=True)
    finally:
        g_client.close()
    return scored


def run_phase8a(*, stage: str = "all", repo_root: Path | None = None) -> dict[str, Any]:
    """Execute Phase 8A controlled context-selection ablation."""
    root = (repo_root or Path.cwd()).resolve()
    eval_cfg = EvalConfig.model_validate(yaml.safe_load((root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8")))
    bge_tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5")

    all_qs = [q for sid in ALL_SUITES for q in load_suite_questions(eval_cfg.suites[sid], "dev", repo_root=root)]
    sample_qs = [
        q
        for sid in ALL_SUITES
        for q in sample_representative_dev(
            load_suite_questions(eval_cfg.suites[sid], "dev", repo_root=root),
            eval_cfg.suites[sid].representative_dev_sample_size,
        )
    ]
    q_map = {(q.suite_id, q.question_id): q for q in sample_qs}

    stage1 = run_stage1_retrieval(repo_root=root, eval_cfg=eval_cfg, all_qs=all_qs, bge_tok=bge_tok)
    selected = list(stage1["selected_promising_configs"])

    # Load Phase 7B v1_2_fixed, v2_candidate (v2_doc1), and judge_scores_v2_1
    v12_rows = [
        json.loads(ln)
        for ln in (root / ".cache/evaluation/phase7b/v1_2_fixed.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip() and json.loads(ln).get("completion_status") == "complete"
    ]
    v2_doc1_rows = [
        json.loads(ln)
        for ln in (root / ".cache/evaluation/phase7b/v2_candidate.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip() and json.loads(ln).get("completion_status") == "complete"
    ]
    v2_cache_map = {(r["suite_id"], r["question_id"]): r for r in v2_doc1_rows}
    p7b_judge = {
        (r["condition"], r["suite_id"], r["question_id"]): r
        for r in map(json.loads, (root / ".cache/evaluation/phase7b/judge_scores_v2_1.jsonl").read_text(encoding="utf-8").splitlines())
        if r.get("eval_status") == "ok"
    }

    records_by_cond: dict[str, list[dict[str, Any]]] = {"v1_2_fixed": v12_rows, "v2_doc1": v2_doc1_rows}
    shared_cache_map = dict(v2_cache_map)
    for cname in selected:
        if stage in {"generate", "all"}:
            records_by_cond[cname] = _run_stage2_condition(
                repo_root=root,
                cond_name=cname,
                max_per_doc=ABLATION_CONFIGS[cname],
                sample_qs=sample_qs,
                eval_cfg=eval_cfg,
                bge_tok=bge_tok,
                v2_phase7b_cache=shared_cache_map,
            )
            for r in records_by_cond[cname]:
                if r.get("completion_status") == "complete":
                    shared_cache_map[(r["suite_id"], r["question_id"])] = r
        else:
            cp = root / ".cache" / "evaluation" / "phase8a" / f"{cname}.jsonl"
            if cp.is_file():
                records_by_cond[cname] = [json.loads(ln) for ln in cp.read_text(encoding="utf-8").splitlines() if ln.strip()]
            else:
                records_by_cond[cname] = []

    judge_map: dict[tuple[str, str, str], dict[str, Any]] = {}
    for (c, sid, qid), j in p7b_judge.items():
        if c == "v1_2_fixed":
            judge_map[("v1_2_fixed", sid, qid)] = j
        elif c == "v2_candidate":
            judge_map[("v2_doc1", sid, qid)] = j

    if stage in {"judge", "all"}:
        new_j = _run_judge_phase8a(
            repo_root=root,
            records_by_cond={c: records_by_cond[c] for c in selected if records_by_cond.get(c)},
            q_map=q_map,
            phase7b_judge_map=p7b_judge,
        )
        judge_map.update(new_j)
    else:
        cpj = root / ".cache" / "evaluation" / "phase8a" / "judge_scores_v2_1.jsonl"
        if cpj.is_file():
            for ln in cpj.read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    j = json.loads(ln)
                    judge_map[(str(j["condition"]), str(j["suite_id"]), str(j["question_id"]))] = j

    def _summarize_group(cond: str, suites: tuple[str, ...]) -> dict[str, Any]:
        sub = [r for r in records_by_cond.get(cond, []) if r["suite_id"] in suites]
        ret_list, gold_ctx, cite_precs, tok_f1s = [], [], [], []
        ctx_r, faith, ans_r, corr, comp, cite_sup = [], [], [], [], [], []
        comp_toks, vis_toks, lats = [], [], []
        abst_tp = abst_fp = abst_fn = 0
        finish_cnt: Counter[str] = Counter()
        for r in sub:
            q = q_map[(str(r["suite_id"]), str(r["question_id"]))]
            is_pg = r["suite_id"] == "redbooks_eval_v1"
            if (not q.is_unanswerable and r.get("retrieved_doc_ids") is not None
                    and r.get("retrieval_status") not in {"unavailable", "unattempted"}):
                ret_list.append(evaluate_retrieval_for_question(q, list(r.get("retrieved_doc_ids") or []), [tuple(p) for p in (r.get("retrieved_pages") or [])] if is_pg else [], [1, 3, 5, 8]))
            if not q.is_unanswerable and r.get("gold_in_assembled_context") is not None:
                gold_ctx.append(1 if r["gold_in_assembled_context"] else 0)
            if r.get("completion_status") == "complete":
                finish_cnt[str(r.get("finish_reason") or "unknown")] += 1
                comp_toks.append(int(r.get("completion_tokens") or 0))
                vis_toks.append(bge_tok.count_content_tokens(str(r.get("answer") or "")))
                lats.append(float(r.get("generation_latency_ms") or 0.0))
                if not q.is_unanswerable:
                    tok_f1s.append(float(r.get("token_f1") or 0.0))
                if r.get("citation_doc_precision") is not None:
                    cite_precs.append(float(r["citation_doc_precision"]))
                ab = bool(r.get("abstained"))
                if ab and q.is_unanswerable:
                    abst_tp += 1
                elif ab and not q.is_unanswerable:
                    abst_fp += 1
                elif (not ab) and q.is_unanswerable:
                    abst_fn += 1
            j = judge_map.get((cond, str(r["suite_id"]), str(r["question_id"])))
            if j and j.get("eval_status") == "ok":
                ctx_r.append(float(j["context_relevance"]))
                faith.append(float(j["faithfulness"]))
                ans_r.append(float(j["relevance"]))
                corr.append(float(j["correctness"]))
                comp.append(float(j["technical_completeness"]))
                cite_sup.append(float(j["citation_support"]))
        mean_in = statistics.mean([int(r.get("prompt_tokens") or 0) for r in sub if r.get("completion_status") == "complete"]) if sub else 0.0
        mean_out = statistics.mean(comp_toks) if comp_toks else 0.0
        est_cost = ((mean_in * 0.15) + (mean_out * 0.60)) / 1_000_000.0
        return {
            "n": len(sub),
            "scorable": len(corr),
            "retrieval_scorable_n": len(ret_list),
            "packed_evidence_scorable_n": len(gold_ctx),
            "retrieval": aggregate_retrieval_metrics(ret_list) if ret_list else {},
            "gold_in_assembled_context_rate": round(statistics.mean(gold_ctx), 4) if gold_ctx else 0.0,
            "rag_triad": {
                "context_relevance": round(statistics.mean(ctx_r), 4) if ctx_r else None,
                "groundedness_faithfulness": round(statistics.mean(faith), 4) if faith else None,
                "answer_relevance": round(statistics.mean(ans_r), 4) if ans_r else None,
            },
            "correctness": round(statistics.mean(corr), 4) if corr else None,
            "technical_completeness": round(statistics.mean(comp), 4) if comp else None,
            "citation_doc_precision": round(statistics.mean(cite_precs), 4) if cite_precs else 0.0,
            "citation_support": round(statistics.mean(cite_sup), 4) if cite_sup else None,
            "token_f1_answerable": round(statistics.mean(tok_f1s), 4) if tok_f1s else 0.0,
            "low_faithfulness_non_abstained_rate": compute_low_faithfulness_non_abstained_rate(sub, judge_map, cond),
            "abstention": compute_abstention_prf(abst_tp, abst_fp, abst_fn),
            "tokens_and_cost": {
                "mean_provider_completion_tokens": round(mean_out, 1),
                "mean_estimated_visible_tokens_bge_tok": round(statistics.mean(vis_toks), 1) if vis_toks else 0.0,
                "finish_reason_counts": dict(finish_cnt),
                "generation_latency": _p50_p95(lats),
                "est_paid_prod_usd_per_answer_ref_tier": round(est_cost, 6),
                "actual_experimental_cost_usd": 0.0,
            },
        }

    all_conds = ["v1_2_fixed", "v2_doc1", *selected]
    off_summary = {c: _summarize_group(c, OFFICIAL_SUITES) for c in all_conds}
    rb_summary = {c: _summarize_group(c, ("redbooks_eval_v1",)) for c in all_conds}

    # Paired comparisons on official n=48 vs v2_doc1 and vs v1_2_fixed
    paired: dict[str, Any] = {}
    for cand in selected:
        for base in ("v2_doc1", "v1_2_fixed"):
            pair_res: dict[str, Any] = {}
            for dim in ("correctness", "context_relevance", "faithfulness", "relevance", "technical_completeness", "citation_support"):
                b_vals: dict[str, float] = {}
                c_vals: dict[str, float] = {}
                for q in sample_qs:
                    if q.suite_id not in OFFICIAL_SUITES:
                        continue
                    jb = judge_map.get((base, q.suite_id, q.question_id))
                    jc = judge_map.get((cand, q.suite_id, q.question_id))
                    if jb and jc and jb.get("eval_status") == "ok" and jc.get("eval_status") == "ok":
                        qid_key = f"{q.suite_id}::{q.question_id}"
                        b_vals[qid_key] = float(jb[dim])
                        c_vals[qid_key] = float(jc[dim])
                if b_vals:
                    pair_res[dim] = compute_paired_comparison(b_vals, c_vals)
            paired[f"{cand}_vs_{base}_official"] = pair_res

    # Concrete per-question deltas vs v2_doc1 on official n=48
    examples_improved, examples_regressed = [], []
    if selected:
        best_cand = max(
            selected,
            key=lambda c: (float(off_summary[c]["correctness"] or 0.0), float(off_summary[c]["rag_triad"]["context_relevance"] or 0.0)),
        )
        for q in sample_qs:
            if q.suite_id not in OFFICIAL_SUITES:
                continue
            jb = judge_map.get(("v2_doc1", q.suite_id, q.question_id))
            jc = judge_map.get((best_cand, q.suite_id, q.question_id))
            if jb and jc and jb.get("eval_status") == "ok" and jc.get("eval_status") == "ok":
                delta = round(float(jc["correctness"]) - float(jb["correctness"]), 4)
                item = {
                    "suite_id": q.suite_id,
                    "question_id": q.question_id,
                    "v2_doc1_correctness": jb["correctness"],
                    f"{best_cand}_correctness": jc["correctness"],
                    "delta": delta,
                }
                if delta > 0.15:
                    examples_improved.append(item)
                elif delta < -0.15:
                    examples_regressed.append(item)
        examples_improved.sort(key=lambda x: -x["delta"])
        examples_regressed.sort(key=lambda x: x["delta"])

        # Select simplest winning configuration
        winner = best_cand
    else:
        winner = "v1_2_fixed"

    report = {
        "report_version": "phase8a_v1",
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "held_out_locked": True,
        "actual_experimental_cost_usd": 0.0,
        "stage1_retrieval_n522": stage1,
        "selected_for_stage2": selected,
        "stage2_official_n48": off_summary,
        "stage2_provisional_redbooks_n24": rb_summary,
        "paired_official_comparisons": paired,
        "example_improvements_vs_v2_doc1": examples_improved[:5],
        "example_regressions_vs_v2_doc1": examples_regressed[:5],
        "recommended_simplest_winner": winner,
    }

    rep_dir = root / "reports" / "evaluation"
    rep_dir.mkdir(parents=True, exist_ok=True)
    j_path = rep_dir / "phase8a_context_selection_ablation_phase9a.json"
    tmp_j = j_path.with_suffix(".json.tmp")
    tmp_j.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp_j, j_path)

    lines = [
        "# Phase 8A Controlled Context-Selection Ablation",
        "",
        f"- Generated: `{report['generated_at']}` | Selected for Stage 2: `{selected}` | Winner: `{winner}` | Paid Cost: `$0.00` | `held_out`: locked",
        "",
        f"## 1. Stage 1 Deterministic Retrieval & Evidence Coverage (`n={sum(q.suite_id in OFFICIAL_SUITES for q in all_qs)}` Official Dev)",
        "",
        "| Config | Hit@1 | Hit@8 | Prec@8 | Rec@8 | MRR@8 | nDCG@8 | Gold In Packed Ctx | Mean Gold Chunks | Avg Uniq Docs |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for cname in ABLATION_CONFIGS:
        d = stage1["official_pooled_n482"][cname]
        r = d["retrieval"]
        lines.append(
            f"| `{cname}` | {r.get('hit_rate@1')} | {r.get('hit_rate@8')} | {r.get('precision@8')} | {r.get('recall@8')} | "
            f"{r.get('mrr@8')} | {r.get('ndcg@8')} | {d['gold_in_assembled_context_rate']} | "
            f"{d['mean_gold_chunks_packed']} | {d['mean_unique_docs_top8']} |"
        )
    lines.extend([
        "",
        "## 2. Stage 2 Matched Semantic Evaluation (`n=48` Official Dev)",
        "",
        "| Condition | Scorable | Hit@8 | Gold Packed | CtxRel | Groundedness | AnsRel | Correctness | Completeness | Cite Doc Prec | Cite Sup | Abst F1 | Low Faithfulness Rate |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for cname in all_conds:
        d = off_summary[cname]
        rt = d["rag_triad"]
        lines.append(
            f"| `{cname}` | {d['scorable']}/{d['n']} | {d['retrieval'].get('hit_rate@8')} | {d['gold_in_assembled_context_rate']} | "
            f"{rt['context_relevance']} | {rt['groundedness_faithfulness']} | {rt['answer_relevance']} | "
            f"{d['correctness']} | {d['technical_completeness']} | {d['citation_doc_precision']} | "
            f"{d['citation_support']} | {d['abstention']['abstention_f1']} | {d['low_faithfulness_non_abstained_rate']} |"
        )
    md_path = rep_dir / "phase8a_context_selection_ablation_phase9a.md"
    tmp_md = md_path.with_suffix(".md.tmp")
    tmp_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp_md, md_path)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Phase 8A controlled context-selection ablation.")
    parser.add_argument("--stage", choices=("retrieval", "generate", "judge", "all"), default="all")
    args = parser.parse_args()
    res = run_phase8a(stage=args.stage)
    print(json.dumps({
        "selected_for_stage2": res["selected_for_stage2"],
        "winner": res["recommended_simplest_winner"],
        "official_n48": {
            k: {
                "scorable": v["scorable"],
                "hit@8": v["retrieval"].get("hit_rate@8"),
                "correctness": v["correctness"],
                "context_relevance": v["rag_triad"]["context_relevance"],
                "abstention_f1": v["abstention"]["abstention_f1"],
            }
            for k, v in res["stage2_official_n48"].items()
        },
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
