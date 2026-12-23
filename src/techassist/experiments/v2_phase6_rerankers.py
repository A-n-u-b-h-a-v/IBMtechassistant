"""Phase 6.1-6.5: Cached identical-pool reranker benchmark across depths 24, 50, 100, 200."""

from __future__ import annotations

import json
import os
import resource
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
from techassist.evaluation.metrics import (
    aggregate_retrieval_metrics,
    evaluate_retrieval_for_question,
)
from techassist.evaluation.models import EvalConfig, EvalQuestion
from techassist.evaluation.run_baseline_v0_v1 import (
    ALL_SUITES,
    OFFICIAL_SUITES,
    load_suite_questions,
    sample_representative_dev,
)
from techassist.experiments.exp01c_gemini_decisions import _REL_FOUR_LEVEL, _short_snippet
from techassist.experiments.gemini_decisions import (
    DecisionResponseCache,
    GeminiDecisionsClient,
    extract_expected_score,
    load_gemini_api_key,
    score_question,
)
from techassist.indexing.embeddings import (
    CachedBM25SparseEmbeddings,
    CachedFastEmbedEmbeddings,
    SQLiteEmbeddingCache,
)
from techassist.indexing.rerankers import (
    FastEmbedReranker,
    HFSequenceReranker,
    Qwen3CausalReranker,
    rank_candidates_by_score,
)
from techassist.rag.models import RetrievedChunk
from techassist.rag.pipeline import load_baseline_config
from techassist.rag.prompts import assemble_context, config_sha256


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _peak_rss_mib() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


def _mem_available_mib() -> float:
    for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        if line.startswith("MemAvailable:"):
            return round(int(line.split()[1]) / 1024.0, 1)
    return 0.0


def _build_or_load_cached_pools_200(
    repo_root: Path,
    eval_cfg: EvalConfig,
) -> tuple[list[EvalQuestion], dict[str, list[RetrievedChunk]]]:
    """Build or load identical cached top-200 v1_2_fixed candidate pools for the 72-Q dev sample."""
    sample_72: list[EvalQuestion] = []
    for sid in ALL_SUITES:
        sample_72.extend(
            sample_representative_dev(
                load_suite_questions(eval_cfg.suites[sid], "dev", repo_root=repo_root),
                eval_cfg.suites[sid].representative_dev_sample_size,
                seed=eval_cfg.execution.seed,
            )
        )

    cache_path = repo_root / ".cache" / "evaluation" / "phase6_candidate_pools_200.json"
    if cache_path.is_file():
        raw = json.loads(cache_path.read_text(encoding="utf-8"))
        pools = {
            qid: [RetrievedChunk.model_validate(item) for item in items]
            for qid, items in raw["pools"].items()
        }
        return sample_72, pools

    v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    cfg_sha = config_sha256(v12_cfg.model_dump())
    v12_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    bge_tok = EmbeddingTokenizer(v12_cfg.embedding.model_name, max_input_tokens=512)
    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)
    sparse_emb = CachedBM25SparseEmbeddings(cache=emb_cache)
    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)

    pools: dict[str, list[RetrievedChunk]] = {}
    for q in sample_72:
        s_cfg = eval_cfg.suites[q.suite_id]
        coll = v12_reg[s_cfg.knowledge_corpus_id]["collection_name"]
        try:
            d_vec = bge_emb.embed_query(q.question)
            d_pts = client.query_points(
                collection_name=coll, using="dense", query=d_vec, limit=200, with_payload=True, with_vectors=False
            ).points
        except EmbeddingTruncationError:
            d_pts = []
        s_vec = sparse_emb.embed_query(q.question)
        s_pts = client.query_points(
            collection_name=coll,
            using="sparse",
            query=models.SparseVector(indices=s_vec.indices, values=s_vec.values),
            limit=200,
            with_payload=True,
            with_vectors=False,
        ).points

        def _cid(pt: Any) -> str:
            return str(((pt.payload or {}).get("metadata") or {}).get("chunk_id") or pt.id)

        d_sorted = sorted(d_pts, key=lambda p: (-float(p.score), _cid(p)))
        s_sorted = sorted(s_pts, key=lambda p: (-float(p.score), _cid(p)))
        scores: dict[str, float] = {}
        pts_map: dict[str, Any] = {}
        for r, pt in enumerate(d_sorted, start=1):
            c = _cid(pt)
            pts_map[c] = pt
            scores[c] = scores.get(c, 0.0) + (1.0 / (60 + r))
        for r, pt in enumerate(s_sorted, start=1):
            c = _cid(pt)
            pts_map[c] = pt
            scores[c] = scores.get(c, 0.0) + (1.0 / (60 + r))
        ranked_200 = sorted(scores.keys(), key=lambda c: (-scores[c], c))[:200]
        items_200: list[RetrievedChunk] = []
        for idx, c in enumerate(ranked_200, start=1):
            pt = pts_map[c]
            payload = pt.payload or {}
            meta = payload.get("metadata") or {}
            items_200.append(
                RetrievedChunk(
                    rank=idx,
                    score=round(scores[c], 6),
                    chunk_id=c,
                    doc_id=str(meta.get("doc_id") or "unknown"),
                    evidence_id=str(meta.get("evidence_id") or "unknown"),
                    corpus_id=str(meta.get("corpus_id") or s_cfg.knowledge_corpus_id),
                    dataset_version=str(meta.get("dataset_version") or "v1.1"),
                    source_format=meta.get("source_format", "txt"),
                    page=meta.get("page"),
                    section=meta.get("section"),
                    passage_id=meta.get("passage_id"),
                    headings=[str(h) for h in (meta.get("headings") or [])],
                    retrieval_mode="hybrid_rrf",
                    pipeline_id="v1_2_fixed",
                    config_sha256=cfg_sha,
                    page_content=str(payload.get("page_content") or ""),
                )
            )
        pools[q.question_id] = items_200

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = cache_path.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps(
            {
                "generated_at": _utc_now(),
                "pools": {qid: [c.model_dump() for c in chs] for qid, chs in pools.items()},
            }
        ),
        encoding="utf-8",
    )
    os.replace(tmp, cache_path)
    return sample_72, pools


def _evaluate_ranked_top8(
    *,
    ans_qs: list[EvalQuestion],
    top8_by_qid: dict[str, list[RetrievedChunk]],
    bge_tok: EmbeddingTokenizer,
    ks: list[int],
) -> dict[str, Any]:
    off_pq: dict[str, dict[str, float]] = {}
    rb_pq: dict[str, dict[str, float]] = {}
    off_packed_hits = 0
    off_total = 0

    for q in ans_qs:
        top8 = top8_by_qid.get(q.question_id, [])[:8]
        m = evaluate_retrieval_for_question(
            q,
            [c.doc_id for c in top8],
            [(c.doc_id, c.page) for c in top8],
            ks,
        )
        _, included, _ = assemble_context(
            top8, tokenizer=bge_tok, max_context_tokens=3000, compact_headers=True
        )
        if q.reference_pages:
            targets = set(q.reference_pages)
            packed_ok = any((c.doc_id, c.page) in targets for c in included)
        else:
            targets_doc = set(q.reference_doc_ids)
            packed_ok = any(c.doc_id in targets_doc for c in included)

        if q.suite_id in OFFICIAL_SUITES:
            off_pq[q.question_id] = m
            off_total += 1
            if packed_ok:
                off_packed_hits += 1
        else:
            rb_pq[q.question_id] = m

    return {
        "official_n": len(off_pq),
        "official_metrics": aggregate_retrieval_metrics(list(off_pq.values())),
        "official_packed_evidence_rate": round(off_packed_hits / max(off_total, 1), 4),
        "redbooks_provisional_n": len(rb_pq),
        "redbooks_provisional_metrics": aggregate_retrieval_metrics(list(rb_pq.values())),
        "official_per_question": off_pq,
    }


def _run_local_reranker_sweep(
    *,
    name: str,
    loader_fn: Any,
    ans_qs: list[EvalQuestion],
    pools: dict[str, list[RetrievedChunk]],
    bge_tok: EmbeddingTokenizer,
    ks: list[int],
) -> dict[str, Any]:
    """Load local reranker, probe speed at depth 24, and evaluate feasible depths cleanly."""
    mem_before = _mem_available_mib()
    try:
        reranker = loader_fn()
    except (OSError, RuntimeError, ValueError) as exc:
        return {"model": name, "status": "unavailable", "error": f"{type(exc).__name__}: {exc}"}

    # Warmup + 3-query probe at depth 24
    probe_qs = [q for q in ans_qs if pools.get(q.question_id)][:3]
    _ = reranker.score_pairs(probe_qs[0].question, [c.page_content for c in pools[probe_qs[0].question_id][:8]])
    probe_lats: list[float] = []
    for q in probe_qs:
        cands = pools[q.question_id][:24]
        t0 = time.perf_counter()
        _ = reranker.score_pairs(q.question, [c.page_content for c in cands])
        probe_lats.append((time.perf_counter() - t0) * 1000.0)
    probe_p50 = statistics.median(probe_lats) if probe_lats else 0.0

    # Bound depth sweep cleanly if CPU latency is high at depth 24
    depths = (
        (24, 50, 100, 200)
        if probe_p50 <= 2000.0
        else ((24, 50) if probe_p50 <= 6000.0 else (24,))
    )

    by_depth: dict[str, Any] = {}
    for d in depths:
        top8_map: dict[str, list[RetrievedChunk]] = {}
        lats: list[float] = []
        total_pairs = 0
        for q in ans_qs:
            cands = pools[q.question_id][:d]
            total_pairs += len(cands)
            t0 = time.perf_counter()
            sc = reranker.score_pairs(q.question, [c.page_content for c in cands])
            lats.append((time.perf_counter() - t0) * 1000.0)
            top8_map[q.question_id] = rank_candidates_by_score(cands, sc, top_k=8)
        ev = _evaluate_ranked_top8(ans_qs=ans_qs, top8_by_qid=top8_map, bge_tok=bge_tok, ks=ks)
        ls = sorted(lats)
        p95_i = min(len(ls) - 1, max(0, int(0.95 * (len(ls) - 1))))
        total_s = max(sum(lats) / 1000.0, 1e-6)
        by_depth[str(d)] = {
            **{k: v for k, v in ev.items() if k != "official_per_question"},
            "uncached_p50_ms": round(statistics.median(ls), 2),
            "uncached_p95_ms": round(ls[p95_i], 2),
            "throughput_pairs_per_sec": round(total_pairs / total_s, 2),
            "passes_500ms_latency_gate": round(ls[p95_i], 2) <= 500.0,
            "official_per_question": ev["official_per_question"],
        }
        print(
            f"[{name} d={d}] Off Hit@1={ev['official_metrics']['hit_rate@1']} "
            f"Hit@8={ev['official_metrics']['hit_rate@8']} MRR@8={ev['official_metrics']['mrr@8']} "
            f"p50={by_depth[str(d)]['uncached_p50_ms']}ms",
            flush=True,
        )

    mem_after = _mem_available_mib()
    rss_peak = _peak_rss_mib()
    reranker.close()
    return {
        "model": name,
        "status": "ok",
        "depths_evaluated": list(depths),
        "probe_depth24_p50_ms": round(probe_p50, 2),
        "peak_rss_mib": rss_peak,
        "mem_available_before_mib": mem_before,
        "mem_available_after_mib": mem_after,
        "by_depth": by_depth,
    }


def run_phase6_rerankers(repo_root: Path) -> dict[str, Any]:
    """Run Phase 6.1-6.5 reranker benchmark across identical cached candidate pools."""
    eval_cfg = EvalConfig.model_validate(
        yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    )
    ks = list(eval_cfg.execution.retrieval_ks)
    bge_tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
    sample_72, pools = _build_or_load_cached_pools_200(repo_root, eval_cfg)
    ans_qs = [q for q in sample_72 if not q.is_unanswerable]

    results: dict[str, Any] = {}

    # 1. RRF Control across 24, 50, 100, 200 (slicing cached RRF pool)
    rrf_by_depth: dict[str, Any] = {}
    for d in (24, 50, 100, 200):
        top8_map = {q.question_id: pools[q.question_id][:8] for q in ans_qs}
        ev = _evaluate_ranked_top8(ans_qs=ans_qs, top8_by_qid=top8_map, bge_tok=bge_tok, ks=ks)
        rrf_by_depth[str(d)] = {
            **{k: v for k, v in ev.items() if k != "official_per_question"},
            "uncached_p50_ms": 0.0,
            "uncached_p95_ms": 0.0,
            "passes_500ms_latency_gate": True,
            "official_per_question": ev["official_per_question"],
        }
    results["RRF_control"] = {"model": "client_rrf_k60", "status": "ok", "by_depth": rrf_by_depth}

    # 2. Gemini Decisions control (depth 24, $0.00 free tier)
    g_cache = DecisionResponseCache(repo_root / ".cache" / "evaluation" / "gemini_decisions_cache.sqlite")
    g_client = GeminiDecisionsClient(api_key=load_gemini_api_key(repo_root), cache=g_cache)
    g_top8: dict[str, list[RetrievedChunk]] = {}
    g_lats: list[float] = []
    g_errors = 0
    for q in ans_qs:
        cands = pools[q.question_id][:24]
        t0 = time.perf_counter()
        try:
            cand_lines = [f"[C{i:02d}] {_short_snippet(ch, max_chars=520)}" for i, ch in enumerate(cands, start=1)]
            input_txt = f"Question:\n{q.question}\n\nCandidate Passages (1..{len(cands)}):\n" + "\n\n".join(cand_lines)
            q_map = {
                f"rel_c{i:02d}": score_question(f"Rate relevance of Candidate [C{i:02d}] for answering the Question.", _REL_FOUR_LEVEL)
                for i in range(1, len(cands) + 1)
            }
            res = g_client.decide(input_text=input_txt, questions=q_map)
            ans = res["answers"]
            sc = [float(extract_expected_score(ans.get(f"rel_c{i:02d}"), num_levels=4) or 0.0) for i in range(1, len(cands) + 1)]
            g_top8[q.question_id] = rank_candidates_by_score(cands, sc, top_k=8)
        except (RuntimeError, ValueError, OSError):
            g_errors += 1
            g_top8[q.question_id] = cands[:8]
        g_lats.append((time.perf_counter() - t0) * 1000.0)
    g_ev = _evaluate_ranked_top8(ans_qs=ans_qs, top8_by_qid=g_top8, bge_tok=bge_tok, ks=ks)
    gls = sorted(g_lats)
    gp95 = gls[min(len(gls) - 1, max(0, int(0.95 * (len(gls) - 1))))]
    results["Gemini_Decisions_free"] = {
        "model": "gemini-decision-1",
        "status": "ok",
        "errors": g_errors,
        "by_depth": {
            "24": {
                **{k: v for k, v in g_ev.items() if k != "official_per_question"},
                "p50_ms": round(statistics.median(gls), 2),
                "p95_ms": round(gp95, 2),
                "passes_500ms_latency_gate": round(gp95, 2) <= 500.0,
                "official_per_question": g_ev["official_per_question"],
            }
        },
    }

    # 3. Local rerankers: Ettin 32M, 68M, 150M, BGE Reranker V2 M3 int8, and Qwen3-Reranker-0.6B
    local_specs: list[tuple[str, Any]] = [
        ("Ettin_32M", lambda: HFSequenceReranker("tomaarsen/ms-marco-ettin-32m-reranker")),
        ("Ettin_68M", lambda: HFSequenceReranker("tomaarsen/ms-marco-ettin-68m-reranker")),
        ("Ettin_150M", lambda: HFSequenceReranker("tomaarsen/ms-marco-ettin-150m-reranker")),
        ("BGE_Reranker_V2_M3_int8", lambda: FastEmbedReranker("BAAI/bge-reranker-v2-m3-int8", cache_dir=str(repo_root / ".cache" / "fastembed"))),
    ]
    if _mem_available_mib() >= 1800.0:
        local_specs.append(("Qwen3_Reranker_0.6B", lambda: Qwen3CausalReranker("Qwen/Qwen3-Reranker-0.6B")))

    for name, loader in local_specs:
        results[name] = _run_local_reranker_sweep(
            name=name,
            loader_fn=loader,
            ans_qs=ans_qs,
            pools=pools,
            bge_tok=bge_tok,
            ks=ks,
        )

    # Paired comparisons vs RRF_control (d=24) on official answerables (n=38)
    base_pq = results["RRF_control"]["by_depth"]["24"]["official_per_question"]
    paired_vs_rrf: dict[str, Any] = {}
    for arm_name, arm_data in results.items():
        if arm_name == "RRF_control" or arm_data.get("status") != "ok":
            continue
        paired_vs_rrf[arm_name] = {}
        for d_str, d_res in arm_data["by_depth"].items():
            cand_pq = d_res["official_per_question"]
            paired_vs_rrf[arm_name][d_str] = {
                m: compute_paired_comparison(
                    {q: sc[m] for q, sc in base_pq.items()},
                    {q: sc[m] for q, sc in cand_pq.items()},
                    binary_metric=(m in {"hit_rate@1", "hit_rate@8"}),
                )
                for m in ("hit_rate@1", "hit_rate@8", "mrr@8")
            }

    # Strip per_question from serialized JSON
    clean_results = {}
    for arm_name, arm_data in results.items():
        if arm_data.get("status") != "ok":
            clean_results[arm_name] = arm_data
            continue
        clean_results[arm_name] = {
            **{k: v for k, v in arm_data.items() if k != "by_depth"},
            "by_depth": {
                d_str: {k: v for k, v in d_res.items() if k != "official_per_question"}
                for d_str, d_res in arm_data["by_depth"].items()
            },
        }

    report = {
        "report_version": "v2_phase6_reranker_benchmark_v1",
        "generated_at": _utc_now(),
        "cost_usd": 0.0,
        "original_latency_gate_ms": 500.0,
        "results": clean_results,
        "paired_official_vs_rrf": paired_vs_rrf,
    }
    out_json = repo_root / "reports" / "experiments" / "v2_phase6_reranker_benchmark.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_json.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out_json)

    lines = [
        "# V2 Phase 6.1–6.5: Identical-Pool Reranker Benchmark (`24, 50, 100, 200`)",
        "",
        f"- Generated: `{report['generated_at']}` | Paid cost: `$0.00` | Original latency gate: `500 ms`",
        "",
        "| Model | Depth | Off Hit@1 | Off Hit@8 | Off MRR@8 | Off Packed | RB Hit@8 (Prov) | p50 / p95 (ms) | Pairs/s | Gate<=500ms |",
        "|---|---:|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for arm_name, arm_data in clean_results.items():
        if arm_data.get("status") != "ok":
            lines.append(f"| `{arm_name}` | - | - | - | - | - | - | {arm_data.get('status')} | - | - |")
            continue
        for d_str, d_res in arm_data["by_depth"].items():
            om = d_res["official_metrics"]
            rm = d_res["redbooks_provisional_metrics"]
            p50 = d_res.get("uncached_p50_ms", d_res.get("p50_ms"))
            p95 = d_res.get("uncached_p95_ms", d_res.get("p95_ms"))
            pps = d_res.get("throughput_pairs_per_sec", "-")
            lines.append(
                f"| `{arm_name}` | {d_str} | {om['hit_rate@1']} | {om['hit_rate@8']} | {om['mrr@8']} | "
                f"{d_res['official_packed_evidence_rate']} | {rm['hit_rate@8']} | {p50} / {p95} | {pps} | {d_res['passes_500ms_latency_gate']} |"
            )

    out_md = repo_root / "reports" / "experiments" / "v2_phase6_reranker_benchmark_report_current.md"
    tmp_md = out_md.with_suffix(".md.tmp")
    tmp_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp_md, out_md)
    return report


if __name__ == "__main__":
    rep = run_phase6_rerankers(Path.cwd().resolve())
    print(json.dumps({"results": {k: {"status": v.get("status"), "depths": list(v.get("by_depth", {}).keys())} for k, v in rep["results"].items()}}, indent=2))
