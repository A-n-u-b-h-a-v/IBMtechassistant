"""Phase 5.5 & 5.6: Candidate pool depths (24, 50, 100, 200) & identical-pool reranker comparison."""

from __future__ import annotations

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
from techassist.rag.models import RetrievedChunk
from techassist.rag.pipeline import load_baseline_config
from techassist.rag.prompts import config_sha256


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _pt_matches_gold(q: EvalQuestion, meta: dict[str, Any]) -> bool:
    doc_id = str(meta.get("doc_id") or "")
    page = meta.get("page")
    if q.reference_pages:
        return (doc_id, int(page) if page is not None else None) in set(q.reference_pages)
    return doc_id in set(q.reference_doc_ids)


def run_pool_depth_benchmark(repo_root: Path) -> dict[str, Any]:
    """Benchmark candidate pool depths P in {24, 50, 100, 200} across all 3 full v1_2_fixed collections."""
    v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    v12_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    eval_cfg = EvalConfig.model_validate(
        yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    )
    ks = list(eval_cfg.execution.retrieval_ks)

    bge_tok = EmbeddingTokenizer(v12_cfg.embedding.model_name, max_input_tokens=512)
    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)
    sparse_emb = CachedBM25SparseEmbeddings(cache=emb_cache)
    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)

    depths = (24, 50, 100, 200)
    results_by_suite: dict[str, Any] = {}
    pooled_pq_by_depth: dict[int, dict[str, dict[str, float]]] = {p: {} for p in depths}

    for suite_id in ALL_SUITES:
        s_cfg = eval_cfg.suites[suite_id]
        coll = v12_reg[s_cfg.knowledge_corpus_id]["collection_name"]
        qs = [q for q in load_suite_questions(s_cfg, "dev", repo_root=repo_root) if not q.is_unanswerable]

        # Pre-fetch top-200 dense and top-200 sparse once per question
        prefetched: dict[str, tuple[list[Any], list[Any]]] = {}
        for q in qs:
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
            prefetched[q.question_id] = (d_pts, s_pts)

        # Measure real Qdrant query latency per depth on first 25 questions
        lat_by_depth: dict[int, dict[str, float]] = {}
        for p_depth in depths:
            lats: list[float] = []
            for q in qs[:25]:
                try:
                    d_vec = bge_emb.embed_query(q.question)
                except EmbeddingTruncationError:
                    continue
                s_vec = sparse_emb.embed_query(q.question)
                t0 = time.perf_counter()
                _ = client.query_points(
                    collection_name=coll, using="dense", query=d_vec, limit=p_depth, with_payload=True, with_vectors=False
                ).points
                _ = client.query_points(
                    collection_name=coll,
                    using="sparse",
                    query=models.SparseVector(indices=s_vec.indices, values=s_vec.values),
                    limit=p_depth,
                    with_payload=True,
                    with_vectors=False,
                ).points
                lats.append((time.perf_counter() - t0) * 1000.0)
            lats.sort()
            p95_i = min(len(lats) - 1, max(0, int(0.95 * (len(lats) - 1))))
            lat_by_depth[p_depth] = {
                "p50_ms": round(statistics.median(lats), 2),
                "p95_ms": round(lats[p95_i], 2),
            }

        suite_depths: dict[str, Any] = {}
        for p_depth in depths:
            d_hits = 0
            s_hits = 0
            u_hits = 0
            pq: dict[str, dict[str, float]] = {}
            for q in qs:
                d_pts_all, s_pts_all = prefetched[q.question_id]
                d_pts = d_pts_all[:p_depth]
                s_pts = s_pts_all[:p_depth]

                if any(_pt_matches_gold(q, (pt.payload or {}).get("metadata") or {}) for pt in d_pts):
                    d_hits += 1
                if any(_pt_matches_gold(q, (pt.payload or {}).get("metadata") or {}) for pt in s_pts):
                    s_hits += 1
                if any(_pt_matches_gold(q, (pt.payload or {}).get("metadata") or {}) for pt in (d_pts + s_pts)):
                    u_hits += 1

                def _cid(pt: Any) -> str:
                    return str(((pt.payload or {}).get("metadata") or {}).get("chunk_id") or pt.id)

                d_sorted = sorted(d_pts, key=lambda pt: (-float(pt.score), _cid(pt)))
                s_sorted = sorted(s_pts, key=lambda pt: (-float(pt.score), _cid(pt)))
                scores: dict[str, float] = {}
                meta_by_cid: dict[str, dict[str, Any]] = {}
                for r, pt in enumerate(d_sorted, start=1):
                    cid = _cid(pt)
                    meta_by_cid[cid] = (pt.payload or {}).get("metadata") or {}
                    scores[cid] = scores.get(cid, 0.0) + (1.0 / (60 + r))
                for r, pt in enumerate(s_sorted, start=1):
                    cid = _cid(pt)
                    meta_by_cid[cid] = (pt.payload or {}).get("metadata") or {}
                    scores[cid] = scores.get(cid, 0.0) + (1.0 / (60 + r))
                top8 = sorted(scores.keys(), key=lambda c: (-scores[c], c))[:8]
                doc_ids = [str(meta_by_cid[c].get("doc_id") or "") for c in top8]
                pages = [(str(meta_by_cid[c].get("doc_id") or ""), meta_by_cid[c].get("page")) for c in top8]
                m = evaluate_retrieval_for_question(q, doc_ids, pages, ks)
                pq[q.question_id] = m
                if suite_id in OFFICIAL_SUITES:
                    pooled_pq_by_depth[p_depth][f"{suite_id}:{q.question_id}"] = m

            n = len(qs)
            suite_depths[str(p_depth)] = {
                "pool_depth": p_depth,
                "answerable_count": n,
                "dense_pool_recall": round(d_hits / max(n, 1), 4),
                "sparse_pool_recall": round(s_hits / max(n, 1), 4),
                "union_pool_recall": round(u_hits / max(n, 1), 4),
                "rrf_metrics": aggregate_retrieval_metrics(list(pq.values())),
                "latency": lat_by_depth[p_depth],
            }
        results_by_suite[suite_id] = suite_depths

    official_pooled_summary = {
        str(p): {
            "answerable_count": len(pooled_pq_by_depth[p]),
            "rrf_metrics": aggregate_retrieval_metrics(list(pooled_pq_by_depth[p].values())),
        }
        for p in depths
    }
    return {
        "by_suite": results_by_suite,
        "official_pooled": official_pooled_summary,
    }


def run_identical_pool_rerankers(repo_root: Path) -> dict[str, Any]:
    """Compare R0 (RRF), R1 (local MiniLM), R2 (Gemini Decisions) on identical top-24 v1_2_fixed pools."""
    v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    cfg_sha = config_sha256(v12_cfg.model_dump())
    v12_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    eval_cfg = EvalConfig.model_validate(
        yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    )
    ks = list(eval_cfg.execution.retrieval_ks)

    bge_tok = EmbeddingTokenizer(v12_cfg.embedding.model_name, max_input_tokens=512)
    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)
    sparse_emb = CachedBM25SparseEmbeddings(cache=emb_cache)
    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)

    # Load stratified 72-question dev sample (same benchmark sample as exp01c)
    sample_72: list[EvalQuestion] = []
    for sid in ALL_SUITES:
        sample_72.extend(
            sample_representative_dev(
                load_suite_questions(eval_cfg.suites[sid], "dev", repo_root=repo_root),
                eval_cfg.suites[sid].representative_dev_sample_size,
                seed=eval_cfg.execution.seed,
            )
        )
    ans_72 = [q for q in sample_72 if not q.is_unanswerable]

    # Build identical top-24 RRF candidate pools per question from v1_2_fixed collections
    pools_by_qid: dict[str, list[RetrievedChunk]] = {}
    for q in ans_72:
        s_cfg = eval_cfg.suites[q.suite_id]
        coll = v12_reg[s_cfg.knowledge_corpus_id]["collection_name"]
        try:
            d_vec = bge_emb.embed_query(q.question)
            d_pts = client.query_points(
                collection_name=coll, using="dense", query=d_vec, limit=24, with_payload=True, with_vectors=False
            ).points
        except EmbeddingTruncationError:
            d_pts = []
        s_vec = sparse_emb.embed_query(q.question)
        s_pts = client.query_points(
            collection_name=coll,
            using="sparse",
            query=models.SparseVector(indices=s_vec.indices, values=s_vec.values),
            limit=24,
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
        ranked_24 = sorted(scores.keys(), key=lambda c: (-scores[c], c))[:24]
        chunks_24: list[RetrievedChunk] = []
        for idx, c in enumerate(ranked_24, start=1):
            pt = pts_map[c]
            payload = pt.payload or {}
            meta = payload.get("metadata") or {}
            chunks_24.append(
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
        pools_by_qid[q.question_id] = chunks_24

    def _score_top8(q: EvalQuestion, top8: list[RetrievedChunk]) -> dict[str, float]:
        return evaluate_retrieval_for_question(
            q,
            [c.doc_id for c in top8],
            [(c.doc_id, c.page) for c in top8],
            ks,
        )

    # R0: Baseline RRF top-8
    r0_pq = {q.question_id: _score_top8(q, pools_by_qid[q.question_id][:8]) for q in ans_72}

    # R1: Local Cross-Encoder (Xenova/ms-marco-MiniLM-L-6-v2 via FastEmbed)
    from fastembed.rerank.cross_encoder import TextCrossEncoder

    cross_enc = TextCrossEncoder(
        model_name="Xenova/ms-marco-MiniLM-L-6-v2",
        cache_dir=str(repo_root / ".cache" / "fastembed"),
        threads=6,
    )
    # Warmup
    _ = list(cross_enc.rerank("test", ["doc"]))
    r1_pq: dict[str, dict[str, float]] = {}
    r1_lats: list[float] = []
    for q in ans_72:
        pool = pools_by_qid[q.question_id]
        t0 = time.perf_counter()
        ce_scores = list(cross_enc.rerank(q.question, [c.page_content for c in pool]))
        order = sorted(range(len(pool)), key=lambda i: (-float(ce_scores[i]), pool[i].chunk_id))[:8]
        r1_lats.append((time.perf_counter() - t0) * 1000.0)
        r1_pq[q.question_id] = _score_top8(q, [pool[i] for i in order])

    # R2: Gemini Decisions Free Tier (using cached + live free tier with circuit breaker)
    g_cache = DecisionResponseCache(repo_root / ".cache" / "evaluation" / "gemini_decisions_cache.sqlite")
    g_client = GeminiDecisionsClient(api_key=load_gemini_api_key(repo_root), cache=g_cache)
    r2_pq: dict[str, dict[str, float]] = {}
    r2_lats: list[float] = []
    r2_errors = 0
    for q in ans_72:
        pool = pools_by_qid[q.question_id]
        if not pool:
            r2_pq[q.question_id] = r0_pq[q.question_id]
            continue
        t0 = time.perf_counter()
        try:
            cand_lines = [
                f"[C{i:02d}] {_short_snippet(ch, max_chars=520)}"
                for i, ch in enumerate(pool, start=1)
            ]
            input_txt = (
                f"Question:\n{q.question}\n\nCandidate Passages (1..{len(pool)}):\n"
                + "\n\n".join(cand_lines)
            )
            q_map = {
                f"rel_c{i:02d}": score_question(
                    f"Rate relevance of Candidate [C{i:02d}] for answering the Question.",
                    _REL_FOUR_LEVEL,
                )
                for i in range(1, len(pool) + 1)
            }
            res = g_client.decide(input_text=input_txt, questions=q_map)
            ans = res["answers"]
            order = sorted(
                range(len(pool)),
                key=lambda idx: (
                    -float(extract_expected_score(ans.get(f"rel_c{idx + 1:02d}"), num_levels=4) or 0.0),
                    pool[idx].rank,
                ),
            )[:8]
            r2_lats.append((time.perf_counter() - t0) * 1000.0)
            r2_pq[q.question_id] = _score_top8(q, [pool[i] for i in order])
        except (RuntimeError, ValueError, OSError):
            r2_errors += 1
            r2_pq[q.question_id] = r0_pq[q.question_id]

    def _summarize_reranker(
        pq: dict[str, dict[str, float]],
        lats: list[float],
    ) -> dict[str, Any]:
        off_qs = [q for q in ans_72 if q.suite_id in OFFICIAL_SUITES]
        off_pq = [pq[q.question_id] for q in off_qs]
        rb_pq = [pq[q.question_id] for q in ans_72 if q.suite_id == "redbooks_eval_v1"]
        ls = sorted(lats)
        p95_i = min(len(ls) - 1, max(0, int(0.95 * (len(ls) - 1)))) if ls else 0
        return {
            "official_answerable_n": len(off_pq),
            "official_metrics": aggregate_retrieval_metrics(off_pq),
            "redbooks_provisional_n": len(rb_pq),
            "redbooks_provisional_metrics": aggregate_retrieval_metrics(rb_pq),
            "latency_p50_ms": round(statistics.median(ls), 2) if ls else 0.0,
            "latency_p95_ms": round(ls[p95_i], 2) if ls else 0.0,
        }

    off_ids = [q.question_id for q in ans_72 if q.suite_id in OFFICIAL_SUITES]
    return {
        "sample_answerable_n": len(ans_72),
        "official_answerable_n": len(off_ids),
        "arms": {
            "R0_v12_rrf_baseline": _summarize_reranker(r0_pq, []),
            "R1_local_minilm_l6_v2": _summarize_reranker(r1_pq, r1_lats),
            "R2_gemini_decisions_free": {
                **_summarize_reranker(r2_pq, r2_lats),
                "errors": r2_errors,
                "cost_usd": 0.0,
            },
            "R3_voyage_hosted_reranker": {
                "status": "not_run_unconfigured",
                "reason": "VOYAGE_API_KEY not present in .env; strictly zero paid inference enforced.",
            },
        },
        "paired_official_vs_R0": {
            "R1_local_minilm": {
                m: compute_paired_comparison(
                    {qid: r0_pq[qid][m] for qid in off_ids},
                    {qid: r1_pq[qid][m] for qid in off_ids},
                    binary_metric=(m in {"hit_rate@1", "hit_rate@8"}),
                )
                for m in ("hit_rate@1", "hit_rate@8", "mrr@8")
            },
            "R2_gemini_decisions": {
                m: compute_paired_comparison(
                    {qid: r0_pq[qid][m] for qid in off_ids},
                    {qid: r2_pq[qid][m] for qid in off_ids},
                    binary_metric=(m in {"hit_rate@1", "hit_rate@8"}),
                )
                for m in ("hit_rate@1", "hit_rate@8", "mrr@8")
            },
        },
    }


def run_phase5_pools_and_rerankers(repo_root: Path) -> dict[str, Any]:
    """Run Phase 5.5 + 5.6 and consolidate all Phase 5 reports."""
    pools = run_pool_depth_benchmark(repo_root)
    rerankers = run_identical_pool_rerankers(repo_root)

    struct_path = repo_root / "reports" / "experiments" / "v2_phase5_structure_audit_current.json"
    if not struct_path.is_file():
        struct_path = repo_root / "reports" / "experiments" / "v2_phase5_structure_audit.json"
    official_path = repo_root / "reports" / "experiments" / "v2_phase5_official_and_bm25_v1.json"
    consolidated = {
        "report_version": "v2_phase5_research_v1",
        "generated_at": _utc_now(),
        "cost_usd": 0.0,
        "structure_audit": json.loads(struct_path.read_text(encoding="utf-8")) if struct_path.is_file() else None,
        "official_voyage_and_bm25": json.loads(official_path.read_text(encoding="utf-8")) if official_path.is_file() else None,
        "candidate_pool_depths": pools,
        "reranker_comparison": rerankers,
    }
    out_json = repo_root / "reports" / "experiments" / "v2_phase5_research_v1.json"
    tmp = out_json.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(consolidated, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out_json)

    # Render concise Markdown report
    lines = [
        "# V2 Phase 5 Research Report (Official Benchmarks, Technical BM25, Pool Depths & Rerankers)",
        "",
        f"- Generated: `{consolidated['generated_at']}` | Paid cost: `$0.00` | `held_out`: locked",
        "",
        "## Candidate Pool Depths (`24, 50, 100, 200`) on Full `v1_2_fixed` Collections",
        "",
        "| Suite | Depth | Dense Pool | Sparse Pool | Union Pool | RRF Hit@1 | RRF Hit@8 | RRF MRR@8 | p50 / p95 (ms) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for sid in ALL_SUITES:
        for d_str in ("24", "50", "100", "200"):
            row = pools["by_suite"][sid][d_str]
            rm = row["rrf_metrics"]
            lat = row["latency"]
            lines.append(
                f"| `{sid}` | {d_str} | {row['dense_pool_recall']} | {row['sparse_pool_recall']} | "
                f"{row['union_pool_recall']} | {rm['hit_rate@1']} | {rm['hit_rate@8']} | {rm['mrr@8']} | "
                f"{lat['p50_ms']} / {lat['p95_ms']} |"
            )

    lines.extend(
        [
            "",
            f"## Identical-Pool Reranker Comparison (Official Answerables n={rerankers['official_answerable_n']}, top-24 `v1_2_fixed` pools)",
            "",
            "| Arm | Official Hit@1 | Official Hit@8 | Official MRR@8 | Official nDCG@8 | Redbooks Hit@8 (Prov) | Rerank p50 / p95 (ms) |",
            "|---|---:|---:|---:|---:|---:|---|",
        ]
    )
    for arm_id in ("R0_v12_rrf_baseline", "R1_local_minilm_l6_v2", "R2_gemini_decisions_free"):
        ar = rerankers["arms"][arm_id]
        om = ar["official_metrics"]
        rm = ar["redbooks_provisional_metrics"]
        lines.append(
            f"| `{arm_id}` | {om['hit_rate@1']} | {om['hit_rate@8']} | {om['mrr@8']} | {om['ndcg@8']} | "
            f"{rm['hit_rate@8']} | {ar['latency_p50_ms']} / {ar['latency_p95_ms']} |"
        )
    lines.append("- `R3_voyage_hosted_reranker`: `not_run_unconfigured` (`VOYAGE_API_KEY` not present in `.env`; zero paid inference enforced).")

    out_md = repo_root / "reports" / "experiments" / "v2_phase5_research_report_current.md"
    tmp_md = out_md.with_suffix(".md.tmp")
    tmp_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp_md, out_md)
    return consolidated


if __name__ == "__main__":
    rep = run_phase5_pools_and_rerankers(Path.cwd().resolve())
    print(json.dumps({"pools_official": rep["candidate_pool_depths"]["official_pooled"], "rerankers": rep["reranker_comparison"]["arms"]}, indent=2))
