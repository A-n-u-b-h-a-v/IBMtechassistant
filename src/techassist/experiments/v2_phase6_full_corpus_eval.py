"""Phase 6.9-6.10: Build ONE isolated full-corpus V2 index (Voyage 1024d) & run complete 522-Q dev eval."""

from __future__ import annotations

import argparse
import gc
import json
import math
import os
import resource
import shutil
import sqlite3
import statistics
import time
import uuid
from array import array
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
    SQLiteEmbeddingCache,
)
from techassist.indexing.ollama_embeddings import OllamaVoyageEmbeddings
from techassist.indexing.rerankers import rank_candidates_by_score
from techassist.indexing.technical_bm25 import TechnicalBM25Index
from techassist.rag.models import RetrievedChunk
from techassist.rag.pipeline import load_baseline_config
from techassist.rag.prompts import assemble_context, config_sha256

CORPUS_ORDER = (
    "ibm_watsonx_docs_qa_corpus",
    "ibm_redbooks_pdfs",
    "nvidia_techqa_rag_eval_corpus",
)


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _peak_rss_mib() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


def _sys_ram_and_ollama_mib() -> dict[str, Any]:
    py_kb = 0
    ol_kb = 0
    my_pid = os.getpid()
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        pid = int(entry.name)
        try:
            comm = (entry / "comm").read_text(encoding="utf-8", errors="ignore").strip().lower()
            cmd = (entry / "cmdline").read_text(encoding="utf-8", errors="ignore").replace("\x00", " ").lower()
            st = (entry / "status").read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rss = 0
        for line in st.splitlines():
            if line.startswith("VmRSS:"):
                parts = line.split()
                if len(parts) >= 2 and parts[1].isdigit():
                    rss = int(parts[1])
                break
        if pid == my_pid:
            py_kb = rss
        elif "ollama" in comm or "ollama" in cmd:
            ol_kb += rss
    mem: dict[str, int] = {}
    for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        parts = line.split(":")
        if len(parts) == 2 and parts[1].strip().split()[0].isdigit():
            mem[parts[0]] = int(parts[1].strip().split()[0])
    disk_gib = round(shutil.disk_usage(".").free / (1024.0**3), 2)
    return {
        "combined_rss_mib": round((py_kb + ol_kb) / 1024.0, 1),
        "mem_avail_mib": round(mem.get("MemAvailable", 0) / 1024.0, 1),
        "swap_used_mib": round((mem.get("SwapTotal", 0) - mem.get("SwapFree", 0)) / 1024.0, 1),
        "disk_free_gib": disk_gib,
    }


def _verify_frozen_collections(repo_root: Path, client: QdrantClient) -> dict[str, int]:
    """Assert all 6 frozen V0/V1 collections (288,137 pts) and 3 V1.2 collections (157,510 pts) are intact."""
    totals: dict[str, int] = {}
    for reg_rel, expected_total in (
        ("configs/collections.v1.1.yaml", 288137),
        ("configs/collections.v1.2.yaml", 157510),
    ):
        reg = yaml.safe_load((repo_root / reg_rel).read_text(encoding="utf-8"))
        tot = 0
        for pid, corpora in reg["collections"].items():
            for cid, meta in corpora.items():
                cname = meta["collection_name"]
                pts = int(getattr(client.get_collection(cname), "points_count", 0) or 0)
                if pts != int(meta["expected_points"]):
                    raise RuntimeError(
                        f"Frozen collection {pid}/{cid} ({cname}) expected {meta['expected_points']}, got {pts}"
                    )
                tot += pts
        if tot != expected_total:
            raise RuntimeError(f"Frozen registry {reg_rel} total mismatch: {tot} != {expected_total}")
        totals[reg_rel] = tot
    return totals


def populate_matryoshka_1024_from_2048_cache(db_path: Path) -> int:
    """Derive missing voyage-4-nano 1024d doc cache rows from verified 2048d rows (6e-8 equiv)."""
    con = sqlite3.connect(str(db_path))
    k2048 = "voyage-4-nano::dim=2048::ctx=2048::doc"
    k1024 = "voyage-4-nano::dim=1024::ctx=2048::doc"
    rows = con.execute(
        "SELECT text_sha256, vector_f32, created_at FROM dense_cache WHERE model_name = ? "
        "AND text_sha256 NOT IN (SELECT text_sha256 FROM dense_cache WHERE model_name = ?)",
        (k2048, k1024),
    ).fetchall()
    if not rows:
        con.close()
        return 0
    to_insert = []
    for sha, blob, created_at in rows:
        arr = array("f")
        arr.frombytes(blob)
        vec = list(arr)[:1024]
        norm = math.sqrt(sum(float(x) * float(x) for x in vec)) or 1.0
        renorm = [float(x) / norm for x in vec]
        to_insert.append((k1024, sha, 1024, array("f", renorm).tobytes(), created_at))
    with con:
        con.executemany(
            "INSERT OR IGNORE INTO dense_cache (model_name, text_sha256, dim, vector_f32, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            to_insert,
        )
    con.close()
    return len(to_insert)


def _scroll_frozen_v12_corpus(client: QdrantClient, v12_coll: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    offset = None
    while True:
        pts, offset = client.scroll(
            collection_name=v12_coll,
            limit=500,
            offset=offset,
            with_payload=True,
            with_vectors=False,
        )
        for pt in pts:
            payload = pt.payload or {}
            items.append(
                {
                    "page_content": str(payload.get("page_content") or ""),
                    "metadata": payload.get("metadata") or {},
                }
            )
        if offset is None:
            break
    return items


def build_v2_candidate_collections(repo_root: Path) -> dict[str, Any]:
    """Build ONE isolated full-corpus V2 experimental index (Voyage 1024d + Qdrant BM25, resumable)."""
    v12_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)
    frozen_ok = _verify_frozen_collections(repo_root, client)

    db_path = repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite"
    derived_cnt = populate_matryoshka_1024_from_2048_cache(db_path)
    print(f"[Matryoshka cache reuse] Derived {derived_cnt} 1024d doc vectors from verified 2048d cache.", flush=True)

    emb_cache = SQLiteEmbeddingCache(db_path)
    v1024_emb = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=emb_cache)
    sparse_emb = CachedBM25SparseEmbeddings(cache=emb_cache)

    indexing_stats: dict[str, Any] = {}
    registry_entries: dict[str, Any] = {}
    total_pts = 0

    for corpus_id in CORPUS_ORDER:
        src_meta = v12_reg[corpus_id]
        src_coll = src_meta["collection_name"]
        dst_coll = f"techassist_v2_cand__{corpus_id}__v2_0__voyage1024"
        items = _scroll_frozen_v12_corpus(client, src_coll)
        n_total = len(items)

        if not client.collection_exists(dst_coll):
            client.create_collection(
                collection_name=dst_coll,
                vectors_config={"dense": models.VectorParams(size=1024, distance=models.Distance.COSINE)},
                sparse_vectors_config={"sparse": models.SparseVectorParams(modifier=models.Modifier.IDF)},
            )

        cp_path = repo_root / ".cache" / "indexing" / dst_coll / "v2_checkpoint.json"
        cp: dict[str, Any] = {"completed_batches": []}
        if cp_path.is_file():
            cp = json.loads(cp_path.read_text(encoding="utf-8"))
        coll_pts = int(getattr(client.get_collection(dst_coll), "points_count", 0) or 0)
        if coll_pts == 0:
            cp = {"completed_batches": []}
        done_batches = set(cp.get("completed_batches") or [])

        t0 = time.perf_counter()
        upserted_now = 0
        batch_size = 64
        for b_idx, start in enumerate(range(0, n_total, batch_size)):
            bkey = f"b{b_idx:05d}"
            if bkey in done_batches and coll_pts > 0:
                continue
            batch = items[start : start + batch_size]
            texts = [x["page_content"] for x in batch]
            d_vecs = v1024_emb.embed_documents(texts)
            s_vecs = sparse_emb.embed_documents(texts)
            points = []
            for x, dv, sv in zip(batch, d_vecs, s_vecs, strict=True):
                meta = x["metadata"]
                cid = str(meta.get("chunk_id") or "")
                pid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{dst_coll}::{cid}"))
                points.append(
                    models.PointStruct(
                        id=pid,
                        vector={
                            "dense": dv,
                            "sparse": models.SparseVector(indices=sv.indices, values=sv.values),
                        },
                        payload={"page_content": x["page_content"], "metadata": meta},
                    )
                )
            client.upsert(collection_name=dst_coll, points=points, wait=True)
            upserted_now += len(points)
            coll_pts += len(points)
            done_batches.add(bkey)
            if (b_idx + 1) % 25 == 0 or start + batch_size >= n_total:
                cp_path.parent.mkdir(parents=True, exist_ok=True)
                tmp = cp_path.with_suffix(".json.tmp")
                tmp.write_text(json.dumps({"completed_batches": sorted(done_batches)}), encoding="utf-8")
                os.replace(tmp, cp_path)
            if (b_idx + 1) % 50 == 0:
                elapsed = max(time.perf_counter() - t0, 1e-6)
                sys_m = _sys_ram_and_ollama_mib()
                print(
                    f"[v2_cand {corpus_id}] {start + len(batch)}/{n_total} "
                    f"thr={upserted_now / elapsed:.2f} c/s comb_rss={sys_m['combined_rss_mib']}MiB "
                    f"avail={sys_m['mem_avail_mib']}MiB swap={sys_m['swap_used_mib']}MiB",
                    flush=True,
                )

        wall_s = round(time.perf_counter() - t0, 2)
        final_pts = int(getattr(client.get_collection(dst_coll), "points_count", 0) or 0)
        if final_pts != n_total:
            raise RuntimeError(f"Point count mismatch for {dst_coll}: {final_pts} != {n_total}")
        total_pts += final_pts
        sys_m = _sys_ram_and_ollama_mib()
        indexing_stats[corpus_id] = {
            "collection_name": dst_coll,
            "points_count": final_pts,
            "upserted_this_run": upserted_now,
            "wall_time_s": wall_s,
            "throughput_chunks_per_sec": round(upserted_now / max(wall_s, 1e-6), 2),
            "cache_hits": v1024_emb.cache_hits,
            "cache_misses": v1024_emb.cache_misses,
            "est_dense_vector_mib": round((final_pts * 1024 * 4) / (1024.0**2), 2),
            **sys_m,
        }
        registry_entries[corpus_id] = {
            "collection_name": dst_coll,
            "embedding_model": "voyage-4-nano",
            "embedding_dim": 1024,
            "expected_points": final_pts,
            "suite_id": src_meta["suite_id"],
            "benchmark_status": src_meta["benchmark_status"],
        }
        del items
        gc.collect()
        print(f"[v2_cand DONE {corpus_id}] pts={final_pts} wall={wall_s}s", flush=True)

    reg_path = repo_root / "configs" / "collections.v2_cand.yaml"
    reg_path.write_text(
        yaml.safe_dump(
            {
                "registry_version": "v2.0_candidate",
                "dataset_version": "v1.1",
                "total_expected_points": total_pts,
                "frozen_verified": frozen_ok,
                "collections": {"v2_cand_voyage1024": registry_entries},
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return {"frozen_verified": frozen_ok, "matryoshka_derived": derived_cnt, "indexing_stats": indexing_stats}


def run_complete_522q_evaluation(repo_root: Path) -> dict[str, Any]:
    """Run full 522-question dev evaluation on the isolated V2 Voyage1024 index vs V1.2."""
    v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    cfg_sha = config_sha256(v12_cfg.model_dump())
    v2_reg = yaml.safe_load((repo_root / "configs" / "collections.v2_cand.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v2_cand_voyage1024"]
    v12_rebaseline = json.loads(
        (repo_root / "reports" / "foundation_v1.2_rebaseline.json").read_text(encoding="utf-8")
    )
    eval_cfg = EvalConfig.model_validate(
        yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    )
    ks = list(eval_cfg.execution.retrieval_ks)

    bge_tok = EmbeddingTokenizer(v12_cfg.embedding.model_name, max_input_tokens=512)
    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    v1024_emb = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=emb_cache)
    v1024_uncached = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=None)
    sparse_emb = CachedBM25SparseEmbeddings(cache=emb_cache)
    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)

    modes = (
        "v2_voyage1024_qdrant_bm25_rrf24",
        "v2_voyage1024_tech_bm25_rrf24",
        "v2_voyage1024_tech_bm25_rrf100",
    )
    suite_summaries: dict[str, Any] = {m: {} for m in modes}
    pooled_pq: dict[str, dict[str, dict[str, float]]] = {m: {} for m in modes}
    unans_analysis: dict[str, Any] = {}
    packed_rates: dict[str, dict[str, float]] = {m: {} for m in modes}
    uncached_lat_ms: dict[str, dict[str, float]] = {}

    # Also store top24 pools from v2_voyage1024_tech_bm25 for 72-Q Gemini Decisions reranker test
    sample_72: list[EvalQuestion] = []
    for sid in ALL_SUITES:
        sample_72.extend(
            sample_representative_dev(
                load_suite_questions(eval_cfg.suites[sid], "dev", repo_root=repo_root),
                eval_cfg.suites[sid].representative_dev_sample_size,
                seed=eval_cfg.execution.seed,
            )
        )
    sample_72_ids = {q.question_id for q in sample_72}
    v2_sample72_pools24: dict[str, list[RetrievedChunk]] = {}

    for suite_id in ALL_SUITES:
        s_cfg = eval_cfg.suites[suite_id]
        coll = v2_reg[s_cfg.knowledge_corpus_id]["collection_name"]
        all_qs = load_suite_questions(s_cfg, "dev", repo_root=repo_root)
        is_page = suite_id == "redbooks_eval_v1"

        # Scroll full universe chunks once per corpus to build TechnicalBM25Index + lookup payload
        raw_items = _scroll_frozen_v12_corpus(client, coll)
        chunk_lookup: dict[str, RetrievedChunk] = {}
        doc_ids_list: list[str] = []
        chunk_ids_list: list[str] = []
        pages_list: list[int | None] = []
        texts_list: list[str] = []
        for idx, it in enumerate(raw_items):
            meta = it["metadata"]
            cid = str(meta.get("chunk_id") or f"c{idx}")
            did = str(meta.get("doc_id") or "")
            pg = meta.get("page")
            doc_ids_list.append(did)
            chunk_ids_list.append(cid)
            pages_list.append(pg)
            texts_list.append(it["page_content"])
            chunk_lookup[cid] = RetrievedChunk(
                rank=1,
                score=0.0,
                chunk_id=cid,
                doc_id=did,
                evidence_id=str(meta.get("evidence_id") or "unknown"),
                corpus_id=s_cfg.knowledge_corpus_id,
                dataset_version=str(meta.get("dataset_version") or "v1.1"),
                source_format=meta.get("source_format", "txt"),
                page=pg,
                section=meta.get("section"),
                passage_id=meta.get("passage_id"),
                headings=[str(h) for h in (meta.get("headings") or [])],
                retrieval_mode="hybrid_rrf",
                pipeline_id="v1_2_fixed",
                config_sha256=cfg_sha,
                page_content=it["page_content"],
            )
        tech_idx = TechnicalBM25Index(
            doc_ids=doc_ids_list,
            chunk_ids=chunk_ids_list,
            pages=pages_list,
            texts=texts_list,
        )
        del raw_items, doc_ids_list, chunk_ids_list, pages_list, texts_list
        gc.collect()

        # Uncached latency measurement on first 25 questions
        _ = v1024_uncached.embed_query(all_qs[0].question)
        u_lats: list[float] = []
        for q in all_qs[:25]:
            t_u0 = time.perf_counter()
            dv = v1024_uncached.embed_query(q.question)
            sv = sparse_emb.embed_query(q.question)
            _ = client.query_points(collection_name=coll, using="dense", query=dv, limit=100, with_payload=True, with_vectors=False)
            _ = tech_idx.search(q.question, top_k=100)
            u_lats.append((time.perf_counter() - t_u0) * 1000.0)
        u_lats.sort()
        uncached_lat_ms[suite_id] = {
            "p50_ms": round(statistics.median(u_lats), 2),
            "p95_ms": round(u_lats[min(len(u_lats) - 1, max(0, int(0.95 * (len(u_lats) - 1))))], 2),
        }

        pq_by_mode: dict[str, dict[str, dict[str, float]]] = {m: {} for m in modes}
        packed_hits_by_mode: dict[str, int] = {m: 0 for m in modes}
        ans_dense_top1: list[float] = []
        unans_dense_top1: list[float] = []
        ans_rrf_top1: list[float] = []
        unans_rrf_top1: list[float] = []
        long_query_ok = 0

        for q in all_qs:
            # No EmbeddingTruncationError on Voyage num_ctx=2048!
            d_vec = v1024_emb.embed_query(q.question)
            if len(q.question) > 1500:
                long_query_ok += 1
            s_vec = sparse_emb.embed_query(q.question)
            d_pts = client.query_points(
                collection_name=coll, using="dense", query=d_vec, limit=100, with_payload=True, with_vectors=False
            ).points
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

            d_sorted = sorted(d_pts, key=lambda p: (-float(p.score), _cid(p)))
            s_sorted = sorted(s_pts, key=lambda p: (-float(p.score), _cid(p)))
            d_cids = [_cid(p) for p in d_sorted]
            s_cids = [_cid(p) for p in s_sorted]
            t_cids = [h.chunk_id for h in tech_idx.search(q.question, top_k=100)]

            def _rrf_rank(a: list[str], b: list[str], depth: int, k_out: int) -> list[tuple[str, float]]:
                sc: dict[str, float] = {}
                for r, c in enumerate(a[:depth], start=1):
                    sc[c] = sc.get(c, 0.0) + (1.0 / (60 + r))
                for r, c in enumerate(b[:depth], start=1):
                    sc[c] = sc.get(c, 0.0) + (1.0 / (60 + r))
                return [(c, sc[c]) for c in sorted(sc.keys(), key=lambda x: (-sc[x], x))[:k_out]]

            mode_lists = {
                "v2_voyage1024_qdrant_bm25_rrf24": _rrf_rank(d_cids, s_cids, 24, 8),
                "v2_voyage1024_tech_bm25_rrf24": _rrf_rank(d_cids, t_cids, 24, 24),
                "v2_voyage1024_tech_bm25_rrf100": _rrf_rank(d_cids, t_cids, 100, 8),
            }

            if q.question_id in sample_72_ids:
                v2_sample72_pools24[q.question_id] = [
                    chunk_lookup[c].model_copy(update={"rank": i, "score": round(sc, 6)})
                    for i, (c, sc) in enumerate(mode_lists["v2_voyage1024_tech_bm25_rrf24"], start=1)
                ]

            d_top1 = float(d_sorted[0].score) if d_sorted else 0.0
            rrf_t1 = mode_lists["v2_voyage1024_tech_bm25_rrf24"][0][1] if mode_lists["v2_voyage1024_tech_bm25_rrf24"] else 0.0
            if q.is_unanswerable:
                unans_dense_top1.append(d_top1)
                unans_rrf_top1.append(rrf_t1)
                continue

            ans_dense_top1.append(d_top1)
            ans_rrf_top1.append(rrf_t1)
            for mname, ranked_pairs in mode_lists.items():
                top8 = [
                    chunk_lookup[c].model_copy(update={"rank": i, "score": round(sc, 6)})
                    for i, (c, sc) in enumerate(ranked_pairs[:8], start=1)
                ]
                m = evaluate_retrieval_for_question(
                    q, [c.doc_id for c in top8], [(c.doc_id, c.page) for c in top8] if is_page else [], ks
                )
                pq_by_mode[mname][q.question_id] = m
                if suite_id in OFFICIAL_SUITES:
                    pooled_pq[mname][f"{suite_id}:{q.question_id}"] = m
                _, included, _ = assemble_context(
                    top8, tokenizer=bge_tok, max_context_tokens=3000, compact_headers=True
                )
                if is_page:
                    tset = set(q.reference_pages)
                    ok = any((c.doc_id, c.page) in tset for c in included)
                else:
                    dset = set(q.reference_doc_ids)
                    ok = any(c.doc_id in dset for c in included)
                if ok:
                    packed_hits_by_mode[mname] += 1

        # Unanswerable AUROC per suite
        auc_pairs = 0
        auc_wins = 0.0
        for a in ans_dense_top1:
            for u in unans_dense_top1:
                auc_pairs += 1
                if a > u:
                    auc_wins += 1.0
                elif a == u:
                    auc_wins += 0.5
        if unans_dense_top1:
            unans_analysis[suite_id] = {
                "answerable_n": len(ans_dense_top1),
                "unanswerable_n": len(unans_dense_top1),
                "ans_dense_top1_mean": round(statistics.mean(ans_dense_top1), 4),
                "unans_dense_top1_mean": round(statistics.mean(unans_dense_top1), 4),
                "dense_margin": round(statistics.mean(ans_dense_top1) - statistics.mean(unans_dense_top1), 4),
                "dense_auroc": round(auc_wins / max(auc_pairs, 1), 4),
                "ans_rrf_top1_mean": round(statistics.mean(ans_rrf_top1), 5),
                "unans_rrf_top1_mean": round(statistics.mean(unans_rrf_top1), 5),
            }

        n_ans = len(ans_dense_top1)
        for mname in modes:
            suite_summaries[mname][suite_id] = {
                "total_questions": len(all_qs),
                "answerable_count": n_ans,
                "failed_query_token_limit_count": 0,
                "long_queries_embedded_count": long_query_ok,
                "metrics": aggregate_retrieval_metrics(list(pq_by_mode[mname].values())),
                "packed_evidence_3000_rate": round(packed_hits_by_mode[mname] / max(n_ans, 1), 4),
            }
            packed_rates[mname][suite_id] = round(packed_hits_by_mode[mname] / max(n_ans, 1), 4)

        del tech_idx, chunk_lookup
        gc.collect()
        print(
            f"[EVAL522 {suite_id}] QdrantBM25={suite_summaries['v2_voyage1024_qdrant_bm25_rrf24'][suite_id]['metrics']['hit_rate@8']} "
            f"TechBM25_24={suite_summaries['v2_voyage1024_tech_bm25_rrf24'][suite_id]['metrics']['hit_rate@8']} "
            f"TechBM25_100={suite_summaries['v2_voyage1024_tech_bm25_rrf100'][suite_id]['metrics']['hit_rate@8']}",
            flush=True,
        )

    official_pooled_summary = {
        mname: {
            "answerable_count": len(pq),
            "metrics": aggregate_retrieval_metrics(list(pq.values())),
        }
        for mname, pq in pooled_pq.items()
    }

    # Stratified 72-Q Gemini_Decisions_free reranking over the new v2_voyage1024_tech_bm25_rrf24 pool!
    g_cache = DecisionResponseCache(repo_root / ".cache" / "evaluation" / "gemini_decisions_cache.sqlite")
    g_client = GeminiDecisionsClient(api_key=load_gemini_api_key(repo_root), cache=g_cache)
    off72_rrf: dict[str, dict[str, float]] = {}
    off72_gem: dict[str, dict[str, float]] = {}
    rb72_gem: dict[str, dict[str, float]] = {}
    g_errs = 0
    g_lats: list[float] = []
    for q in sample_72:
        if q.is_unanswerable:
            continue
        cands = v2_sample72_pools24.get(q.question_id, [])
        is_pg = q.suite_id == "redbooks_eval_v1"
        base8 = cands[:8]
        m_base = evaluate_retrieval_for_question(q, [c.doc_id for c in base8], [(c.doc_id, c.page) for c in base8] if is_pg else [], ks)
        t_g0 = time.perf_counter()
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
            reranked = rank_candidates_by_score(cands, sc, top_k=8)
        except (RuntimeError, ValueError, OSError):
            g_errs += 1
            reranked = base8
        g_lats.append((time.perf_counter() - t_g0) * 1000.0)
        m_gem = evaluate_retrieval_for_question(q, [c.doc_id for c in reranked], [(c.doc_id, c.page) for c in reranked] if is_pg else [], ks)
        if q.suite_id in OFFICIAL_SUITES:
            off72_rrf[q.question_id] = m_base
            off72_gem[q.question_id] = m_gem
        else:
            rb72_gem[q.question_id] = m_gem

    # Paired V2 vs Frozen V1.2 Official Pooled (comparing exact full 522-Q V1.2 from stage1 cache!)
    eval_stage1_dir = repo_root / ".cache" / "evaluation" / "baseline_v0_v1" / "stage1_retrieval"
    # Use the frozen V1.2 official pooled scores directly from v1_2_fixed rebaseline
    v12_bge_off = {}
    # Note: reconstruct exact V1.2 official per-question via ConfigurableRAGPipeline or load from V12 run;
    # Compute paired V2 vs V1.2 right on the frozen v1_2_fixed collections for exact n=333 pairing!
    from techassist.indexing.embeddings import CachedFastEmbedEmbeddings
    from techassist.rag.models import BaselinePipelineConfig

    _ = eval_stage1_dir
    v12_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))["collections"]["v1_2_fixed"]
    bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)
    v12_off_pq: dict[str, dict[str, float]] = {}
    for sid in OFFICIAL_SUITES:
        s_cfg = eval_cfg.suites[sid]
        coll12 = v12_reg[s_cfg.knowledge_corpus_id]["collection_name"]
        qs12 = [q for q in load_suite_questions(s_cfg, "dev", repo_root=repo_root) if not q.is_unanswerable]
        for q in qs12:
            try:
                dv = bge_emb.embed_query(q.question)
                d_pts = client.query_points(collection_name=coll12, using="dense", query=dv, limit=24, with_payload=True, with_vectors=False).points
            except EmbeddingTruncationError:
                d_pts = []
            sv = sparse_emb.embed_query(q.question)
            s_pts = client.query_points(collection_name=coll12, using="sparse", query=models.SparseVector(indices=sv.indices, values=sv.values), limit=24, with_payload=True, with_vectors=False).points

            def _cid12(pt: Any) -> str:
                return str(((pt.payload or {}).get("metadata") or {}).get("chunk_id") or pt.id)

            sc12: dict[str, float] = {}
            dmap12: dict[str, str] = {}
            for r, pt in enumerate(sorted(d_pts, key=lambda p: (-float(p.score), _cid12(p))), start=1):
                c = _cid12(pt)
                dmap12[c] = str(((pt.payload or {}).get("metadata") or {}).get("doc_id") or "")
                sc12[c] = sc12.get(c, 0.0) + (1.0 / (60 + r))
            for r, pt in enumerate(sorted(s_pts, key=lambda p: (-float(p.score), _cid12(p))), start=1):
                c = _cid12(pt)
                dmap12[c] = str(((pt.payload or {}).get("metadata") or {}).get("doc_id") or "")
                sc12[c] = sc12.get(c, 0.0) + (1.0 / (60 + r))
            top8_12 = sorted(sc12.keys(), key=lambda x: (-sc12[x], x))[:8]
            v12_off_pq[f"{sid}:{q.question_id}"] = evaluate_retrieval_for_question(q, [dmap12[c] for c in top8_12], [], ks)
    v12_bge_off = aggregate_retrieval_metrics(list(v12_off_pq.values()))
    _ = BaselinePipelineConfig

    paired_v2_vs_v12_official = {}
    for mname in modes:
        paired_v2_vs_v12_official[mname] = {
            metric: compute_paired_comparison(
                {q: s[metric] for q, s in v12_off_pq.items()},
                {q: s[metric] for q, s in pooled_pq[mname].items()},
                binary_metric=(metric in {"hit_rate@1", "hit_rate@8"}),
            )
            for metric in ("hit_rate@1", "hit_rate@8", "mrr@8", "ndcg@8")
        }

    gls = sorted(g_lats)
    report = {
        "report_version": "v2_phase6_full_dev_evaluation_v1",
        "generated_at": _utc_now(),
        "cost_usd": 0.0,
        "v12_frozen_official_pooled_check": v12_rebaseline.get("rebaseline_dev", {}).get("v12_official_pooled") or v12_bge_off,
        "official_pooled": official_pooled_summary,
        "by_suite": suite_summaries,
        "paired_v2_vs_v12_official_pooled": paired_v2_vs_v12_official,
        "unanswerable_separation": unans_analysis,
        "uncached_latency_ms": uncached_lat_ms,
        "stratified_72_gemini_decisions_over_v2": {
            "official_n": len(off72_gem),
            "v2_rrf24_official": aggregate_retrieval_metrics(list(off72_rrf.values())),
            "v2_rrf24_gemini_reranked_official": aggregate_retrieval_metrics(list(off72_gem.values())),
            "v2_rrf24_gemini_reranked_redbooks_provisional": aggregate_retrieval_metrics(list(rb72_gem.values())),
            "errors": g_errs,
            "p50_ms": round(statistics.median(gls), 2) if gls else 0.0,
        },
        "system_after_eval": _sys_ram_and_ollama_mib(),
    }

    out_json = repo_root / "reports" / "experiments" / "v2_phase6_full_dev_evaluation.json"
    tmp = out_json.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out_json)

    lines = [
        "# V2 Phase 6 Full-Corpus Experimental Index & 522-Question Dev Evaluation",
        "",
        f"- Generated: `{report['generated_at']}` | Index: `voyage-4-nano 1024d` (`157,510` pts across all 3 corpora) | Paid cost: `$0.00` | `held_out`: locked | Long-query failures: `0`",
        "",
        "## Official Pooled Results (`n=333` Answerables: 306 TechQA + 27 watsonx)",
        "",
        "| Config | Hit@1 | Hit@8 | MRR@8 | nDCG@8 | P@8 | Delta Hit@8 vs V1.2 (95% CI, McNemar p) |",
        "|---|---:|---:|---:|---:|---:|---|",
        f"| `v1_2_fixed` (`BGE 384d + Qdrant/bm25`, P=24) | {v12_bge_off['hit_rate@1']} | {v12_bge_off['hit_rate@8']} | {v12_bge_off['mrr@8']} | {v12_bge_off['ndcg@8']} | {v12_bge_off['precision@8']} | baseline |",
    ]
    for mname in modes:
        om = official_pooled_summary[mname]["metrics"]
        p8 = paired_v2_vs_v12_official[mname]["hit_rate@8"]
        lines.append(
            f"| `{mname}` | {om['hit_rate@1']} | {om['hit_rate@8']} | {om['mrr@8']} | {om['ndcg@8']} | {om['precision@8']} | "
            f"`{p8['delta_v1_minus_v0']:+.4f}` ([{p8['ci95_low']}, {p8['ci95_high']}], p={p8['mcnemar_p_value']}) |"
        )

    lines.extend(["", "## Per-Suite Breakdown (`n=522` Total Dev Questions)", "", "| Mode | Suite | Hit@1 | Hit@8 | MRR@8 | Packed@3000 | Uncached p50 / p95 (ms) |", "|---|---|---:|---:|---:|---:|---|"])
    for mname in modes:
        for sid in ALL_SUITES:
            sm = suite_summaries[mname][sid]["metrics"]
            lat = uncached_lat_ms[sid]
            lines.append(
                f"| `{mname}` | `{sid}` | {sm['hit_rate@1']} | {sm['hit_rate@8']} | {sm['mrr@8']} | "
                f"{suite_summaries[mname][sid]['packed_evidence_3000_rate']} | {lat['p50_ms']} / {lat['p95_ms']} |"
            )

    gem72 = report["stratified_72_gemini_decisions_over_v2"]
    lines.extend(
        [
            "",
            "## Stratified 72-Q Sample: `Voyage1024 + TechnicalBM25` + `Gemini Decisions` Reranker",
            "",
            f"- Official Answerables (`n={gem72['official_n']}`): `V2 RRF@24` Hit@1=`{gem72['v2_rrf24_official']['hit_rate@1']}`, Hit@8=`{gem72['v2_rrf24_official']['hit_rate@8']}`, MRR@8=`{gem72['v2_rrf24_official']['mrr@8']}` → **`+ Gemini Decisions`**: Hit@1=`{gem72['v2_rrf24_gemini_reranked_official']['hit_rate@1']}`, **Hit@8=`{gem72['v2_rrf24_gemini_reranked_official']['hit_rate@8']}`**, MRR@8=`{gem72['v2_rrf24_gemini_reranked_official']['mrr@8']}` (errors=`{gem72['errors']}`, cost=`$0.00`).",
            f"- Redbooks Provisional (`n=21`): **Hit@8=`{gem72['v2_rrf24_gemini_reranked_redbooks_provisional']['hit_rate@8']}`**, Hit@1=`{gem72['v2_rrf24_gemini_reranked_redbooks_provisional']['hit_rate@1']}`.",
        ]
    )

    out_md = repo_root / "reports" / "experiments" / "v2_phase6_full_dev_report_current.md"
    tmp_md = out_md.with_suffix(".md.tmp")
    tmp_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp_md, out_md)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run V2 Phase 6 full-corpus experimental index & 522-Q eval.")
    parser.add_argument("--stage", required=True, choices=["index", "eval", "all"])
    args = parser.parse_args(argv)
    root = Path.cwd().resolve()

    if args.stage in ("index", "all"):
        idx_res = build_v2_candidate_collections(root)
        print(json.dumps(idx_res, indent=2))
    if args.stage in ("eval", "all"):
        ev_res = run_complete_522q_evaluation(root)
        print(json.dumps({"official_pooled": ev_res["official_pooled"], "gemini_72": ev_res["stratified_72_gemini_decisions_over_v2"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
