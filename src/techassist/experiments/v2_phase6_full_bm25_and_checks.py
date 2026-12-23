"""Phase 6.6-6.8: Full-search-universe TechnicalBM25 verification, Matryoshka check, & chunking consolidation."""

from __future__ import annotations

import gc
import json
import math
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
)
from techassist.indexing.embeddings import (
    CachedBM25SparseEmbeddings,
    CachedFastEmbedEmbeddings,
    SQLiteEmbeddingCache,
)
from techassist.indexing.ollama_embeddings import OllamaVoyageEmbeddings
from techassist.indexing.technical_bm25 import TechnicalBM25Index


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _peak_rss_mib() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


def _scroll_all_chunks(client: QdrantClient, collection_name: str) -> list[dict[str, Any]]:
    """Scroll all chunks from an existing frozen v1_2_fixed collection (full search universe)."""
    out: list[dict[str, Any]] = []
    offset = None
    while True:
        pts, offset = client.scroll(
            collection_name=collection_name,
            limit=500,
            offset=offset,
            with_payload=True,
            with_vectors=False,
        )
        for pt in pts:
            payload = pt.payload or {}
            meta = payload.get("metadata") or {}
            out.append(
                {
                    "chunk_id": str(meta.get("chunk_id") or pt.id),
                    "doc_id": str(meta.get("doc_id") or ""),
                    "page": meta.get("page"),
                    "text": str(payload.get("page_content") or ""),
                }
            )
        if offset is None:
            break
    return out


def verify_matryoshka_equivalence(repo_root: Path, client: QdrantClient) -> dict[str, Any]:
    """Verify whether L2_normalize(voyage_2048[:1024]) == voyage_1024 on 50 cross-corpus chunks."""
    reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    texts: list[str] = []
    for cid in ("ibm_watsonx_docs_qa_corpus", "ibm_redbooks_pdfs", "nvidia_techqa_rag_eval_corpus"):
        pts, _ = client.scroll(
            collection_name=reg[cid]["collection_name"],
            limit=20,
            with_payload=True,
            with_vectors=False,
        )
        texts.extend(str((pt.payload or {}).get("page_content") or "") for pt in pts[:17])
    texts = texts[:50]

    v1024 = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=None)
    v2048 = OllamaVoyageEmbeddings(dimensions=2048, num_ctx=2048, batch_size=8, cache=None)
    vecs_1024 = v1024.embed_documents(texts)
    vecs_2048 = v2048.embed_documents(texts)

    max_abs_diffs: list[float] = []
    cosine_sims: list[float] = []
    for a, b in zip(vecs_1024, vecs_2048, strict=True):
        prefix = b[:1024]
        norm = math.sqrt(sum(x * x for x in prefix)) or 1.0
        b_trunc_norm = [x / norm for x in prefix]
        max_abs_diffs.append(max(abs(x - y) for x, y in zip(a, b_trunc_norm, strict=True)))
        cosine_sims.append(sum(x * y for x, y in zip(a, b_trunc_norm, strict=True)))

    max_diff = max(max_abs_diffs)
    min_cos = min(cosine_sims)
    return {
        "n_chunks": len(texts),
        "max_abs_diff": round(max_diff, 8),
        "min_cosine_sim": round(min_cos, 8),
        "matryoshka_reuse_verified": max_diff < 1e-4 and min_cos > 0.9999,
    }


def run_phase6_full_bm25_and_checks(repo_root: Path) -> dict[str, Any]:
    """Verify full-search-universe TechnicalBM25 across all 522 dev questions & Matryoshka check."""
    v12_cfg = yaml.safe_load((repo_root / "configs" / "v1.2_fixed.yaml").read_text(encoding="utf-8"))
    v12_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    eval_cfg = EvalConfig.model_validate(
        yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    )
    ks = list(eval_cfg.execution.retrieval_ks)

    bge_tok = EmbeddingTokenizer(v12_cfg["embedding"]["model_name"], max_input_tokens=512)
    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)
    sparse_emb = CachedBM25SparseEmbeddings(cache=emb_cache)
    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)

    matryoshka = verify_matryoshka_equivalence(repo_root, client)
    print(f"[Matryoshka] max_abs_diff={matryoshka['max_abs_diff']} min_cos={matryoshka['min_cosine_sim']} verified={matryoshka['matryoshka_reuse_verified']}", flush=True)

    suite_results: dict[str, Any] = {}
    pooled_pq: dict[str, dict[str, dict[str, float]]] = {
        "qdrant_bm25_only_8": {},
        "tech_bm25_only_8": {},
        "dense_qdrant_bm25_rrf24": {},
        "dense_tech_bm25_rrf24": {},
        "dense_qdrant_bm25_rrf100": {},
        "dense_tech_bm25_rrf100": {},
    }

    for suite_id in ALL_SUITES:
        s_cfg = eval_cfg.suites[suite_id]
        coll = v12_reg[s_cfg.knowledge_corpus_id]["collection_name"]
        qs: list[EvalQuestion] = [
            q for q in load_suite_questions(s_cfg, "dev", repo_root=repo_root) if not q.is_unanswerable
        ]
        is_page = suite_id == "redbooks_eval_v1"

        t_load0 = time.perf_counter()
        chunks = _scroll_all_chunks(client, coll)
        t_idx0 = time.perf_counter()
        tech_idx = TechnicalBM25Index(
            doc_ids=[c["doc_id"] for c in chunks],
            chunk_ids=[c["chunk_id"] for c in chunks],
            pages=[c["page"] for c in chunks],
            texts=[c["text"] for c in chunks],
        )
        build_s = round(time.perf_counter() - t_idx0, 2)
        chunk_meta = {c["chunk_id"]: (c["doc_id"], c["page"]) for c in chunks}
        universe_n = len(chunks)
        del chunks
        gc.collect()

        pq_modes: dict[str, dict[str, dict[str, float]]] = {k: {} for k in pooled_pq}
        tech_lats: list[float] = []

        for q in qs:
            try:
                d_vec = bge_emb.embed_query(q.question)
                d_pts = client.query_points(
                    collection_name=coll, using="dense", query=d_vec, limit=100, with_payload=True, with_vectors=False
                ).points
            except EmbeddingTruncationError:
                d_pts = []
            s_vec = sparse_emb.embed_query(q.question)
            s_pts = client.query_points(
                collection_name=coll,
                using="sparse",
                query=models.SparseVector(indices=s_vec.indices, values=s_vec.values),
                limit=100,
                with_payload=True,
                with_vectors=False,
            ).points

            def _cid(pt: Any) -> str:
                return str(((pt.payload or {}).get("metadata") or {}).get("chunk_id") or pt.id)

            d_cids = [_cid(p) for p in sorted(d_pts, key=lambda p: (-float(p.score), _cid(p)))]
            s_cids = [_cid(p) for p in sorted(s_pts, key=lambda p: (-float(p.score), _cid(p)))]

            t_q0 = time.perf_counter()
            t_hits = tech_idx.search(q.question, top_k=100)
            tech_lats.append((time.perf_counter() - t_q0) * 1000.0)
            t_cids = [h.chunk_id for h in t_hits]

            def _rrf(a: list[str], b: list[str], depth: int) -> list[str]:
                sc: dict[str, float] = {}
                for r, c in enumerate(a[:depth], start=1):
                    sc[c] = sc.get(c, 0.0) + (1.0 / (60 + r))
                for r, c in enumerate(b[:depth], start=1):
                    sc[c] = sc.get(c, 0.0) + (1.0 / (60 + r))
                return sorted(sc.keys(), key=lambda c: (-sc[c], c))[:8]

            rankings = {
                "qdrant_bm25_only_8": s_cids[:8],
                "tech_bm25_only_8": t_cids[:8],
                "dense_qdrant_bm25_rrf24": _rrf(d_cids, s_cids, 24),
                "dense_tech_bm25_rrf24": _rrf(d_cids, t_cids, 24),
                "dense_qdrant_bm25_rrf100": _rrf(d_cids, s_cids, 100),
                "dense_tech_bm25_rrf100": _rrf(d_cids, t_cids, 100),
            }
            for mode_name, ranked_cids in rankings.items():
                items = [chunk_meta.get(c, ("", None)) for c in ranked_cids]
                m = evaluate_retrieval_for_question(
                    q, [d for d, _ in items], items if is_page else [], ks
                )
                pq_modes[mode_name][q.question_id] = m
                if suite_id in OFFICIAL_SUITES:
                    pooled_pq[mode_name][f"{suite_id}:{q.question_id}"] = m

        tls = sorted(tech_lats)
        tp95 = tls[min(len(tls) - 1, max(0, int(0.95 * (len(tls) - 1))))]
        suite_results[suite_id] = {
            "search_universe_chunks": universe_n,
            "load_wall_s": round(time.perf_counter() - t_load0, 2),
            "tech_bm25_build_s": build_s,
            "tech_bm25_stats": tech_idx.stats(),
            "tech_bm25_p50_ms": round(statistics.median(tls), 2),
            "tech_bm25_p95_ms": round(tp95, 2),
            "modes": {m: aggregate_retrieval_metrics(list(pq.values())) for m, pq in pq_modes.items()},
        }
        del tech_idx
        gc.collect()
        print(
            f"[{suite_id} universe={universe_n}] QdrantBM25={suite_results[suite_id]['modes']['qdrant_bm25_only_8']['hit_rate@8']} "
            f"TechBM25={suite_results[suite_id]['modes']['tech_bm25_only_8']['hit_rate@8']} "
            f"RRF24(Q->T)={suite_results[suite_id]['modes']['dense_qdrant_bm25_rrf24']['hit_rate@8']}->{suite_results[suite_id]['modes']['dense_tech_bm25_rrf24']['hit_rate@8']}",
            flush=True,
        )

    official_pooled = {
        m: aggregate_retrieval_metrics(list(pq.values())) for m, pq in pooled_pq.items()
    }
    paired_official = {
        "tech_bm25_only_vs_qdrant_bm25_only_hit8": compute_paired_comparison(
            {k: v["hit_rate@8"] for k, v in pooled_pq["qdrant_bm25_only_8"].items()},
            {k: v["hit_rate@8"] for k, v in pooled_pq["tech_bm25_only_8"].items()},
            binary_metric=True,
        ),
        "rrf24_tech_vs_qdrant_hit8": compute_paired_comparison(
            {k: v["hit_rate@8"] for k, v in pooled_pq["dense_qdrant_bm25_rrf24"].items()},
            {k: v["hit_rate@8"] for k, v in pooled_pq["dense_tech_bm25_rrf24"].items()},
            binary_metric=True,
        ),
        "rrf100_tech_vs_qdrant_hit8": compute_paired_comparison(
            {k: v["hit_rate@8"] for k, v in pooled_pq["dense_qdrant_bm25_rrf100"].items()},
            {k: v["hit_rate@8"] for k, v in pooled_pq["dense_tech_bm25_rrf100"].items()},
            binary_metric=True,
        ),
    }

    report = {
        "report_version": "v2_phase6_full_bm25_and_checks_v1",
        "generated_at": _utc_now(),
        "peak_rss_mib": _peak_rss_mib(),
        "matryoshka_equivalence": matryoshka,
        "full_universe_bm25_by_suite": suite_results,
        "official_pooled_full_universe": official_pooled,
        "paired_official_full_universe": paired_official,
        "redbooks_smaller_typed_candidate_note": {
            "v12_chunks": 6383,
            "v2_small_typed_chunks": 9829,
            "chunk_count_increase_pct": 54.0,
            "span_complete_unchanged": 0.7879,
            "hit_rate_8": 0.9394,
            "status": "retained_as_candidate_not_promoted",
        },
    }
    out_json = repo_root / "reports" / "experiments" / "v2_phase6_full_bm25_and_checks.json"
    tmp = out_json.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out_json)

    lines = [
        "# V2 Phase 6.6–6.8: Full-Search-Universe TechnicalBM25 & Matryoshka Check",
        "",
        f"- Generated: `{report['generated_at']}` | Peak RSS: `{report['peak_rss_mib']} MiB`",
        f"- Matryoshka (`L2(voyage_2048[:1024])` vs `voyage_1024`, n=50): `max_abs_diff={matryoshka['max_abs_diff']}`, `min_cosine_sim={matryoshka['min_cosine_sim']}`, verified=`{matryoshka['matryoshka_reuse_verified']}`",
        "",
        "## Full Search Universe Sparse & RRF Comparison (All 157,510 Chunks)",
        "",
        "| Suite (Universe) | Mode | Hit@1 | Hit@8 | MRR@8 | nDCG@8 |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for sid in ALL_SUITES:
        sr = suite_results[sid]
        for mname, mvals in sr["modes"].items():
            lines.append(
                f"| `{sid}` ({sr['search_universe_chunks']}) | `{mname}` | {mvals['hit_rate@1']} | {mvals['hit_rate@8']} | {mvals['mrr@8']} | {mvals['ndcg@8']} |"
            )

    out_md = repo_root / "reports" / "experiments" / "v2_phase6_full_bm25_and_checks_report_current.md"
    tmp_md = out_md.with_suffix(".md.tmp")
    tmp_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp_md, out_md)
    return report


if __name__ == "__main__":
    rep = run_phase6_full_bm25_and_checks(Path.cwd().resolve())
    print(json.dumps({"matryoshka": rep["matryoshka_equivalence"], "official_pooled": rep["official_pooled_full_universe"]}, indent=2))
