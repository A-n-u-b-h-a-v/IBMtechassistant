"""Bounded CPU embedding throughput benchmark and V0/V1 chunk-content overlap analyzer."""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import resource
import sqlite3
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
from langchain_core.documents import Document
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient, models

from techassist.chunking.chunker import ChunkerSettings, ConfigurableChunker
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.indexing.run_corpus_readiness import stream_persisted_document_batches
from techassist.rag.pipeline import load_baseline_config


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _peak_rss_mib() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


def _locate_latest_artifact(cache_root: Path, corpus_id: str, profile_name: str) -> Path:
    base = cache_root / corpus_id / profile_name
    candidates = sorted(
        (p for p in base.iterdir() if p.is_dir() and (p / "documents.jsonl").is_file()),
        key=lambda p: (p / "documents.jsonl").stat().st_size,
        reverse=True,
    )
    if not candidates:
        raise FileNotFoundError(f"No documents.jsonl artifact found under {base}")
    return candidates[0]


def _sample_real_chunks(
    repo_root: Path,
    *,
    sample_count: int = 128,
) -> list[str]:
    v0_cfg = load_baseline_config(repo_root / "configs/v0_naive.yaml")
    ing_root = repo_root / ".cache/ingestion"
    art_dir = _locate_latest_artifact(ing_root, "nvidia_techqa_rag_eval_corpus", "v0_control")
    tok = EmbeddingTokenizer(
        model_name=v0_cfg.embedding.model_name,
        max_input_tokens=v0_cfg.embedding.max_input_tokens,
    )
    chunker = ConfigurableChunker(
        ChunkerSettings.model_validate(v0_cfg.chunking.model_dump()), tok
    )

    chunks: list[str] = []
    # Stream evenly from early batches and collect diverse real TechQA chunks.
    for batch in stream_persisted_document_batches(art_dir, batch_docs=250):
        chunked = chunker.chunk_documents(batch)
        for idx, c in enumerate(chunked):
            if idx % 3 == 0:
                chunks.append(c.page_content)
            if len(chunks) >= sample_count:
                break
        if len(chunks) >= sample_count:
            break
    if len(chunks) < sample_count:
        raise RuntimeError(f"Expected {sample_count} sample chunks, found {len(chunks)}")
    return chunks[:sample_count]


def _bench_fastembed(
    texts: list[str],
    *,
    model_name: str,
    cache_dir: str,
    threads: int | None,
    batch_size: int,
    sort_by_length: bool,
) -> tuple[list[np.ndarray], float]:
    from fastembed import TextEmbedding

    model = TextEmbedding(
        model_name=model_name,
        cache_dir=cache_dir,
        threads=threads,
    )
    # Warm model inference on 1 short input outside timed window so model-init jitter is excluded.
    list(model.embed(["warmup query"], batch_size=1))

    t0 = time.perf_counter()
    if sort_by_length:
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        ordered_texts = [texts[i] for i in order]
        raw_vecs = list(model.embed(ordered_texts, batch_size=batch_size))
        vecs: list[np.ndarray] = [np.empty(0, dtype=np.float32)] * len(texts)
        for orig_idx, vec in zip(order, raw_vecs, strict=True):
            vecs[orig_idx] = np.asarray(vec, dtype=np.float32)
    else:
        raw_vecs = list(model.embed(texts, batch_size=batch_size))
        vecs = [np.asarray(v, dtype=np.float32) for v in raw_vecs]
    elapsed = max(time.perf_counter() - t0, 1e-6)
    del model
    gc.collect()
    return vecs, elapsed


def _equivalence_metrics(
    ref_vecs: list[np.ndarray],
    cand_vecs: list[np.ndarray],
) -> tuple[float, float]:
    min_cos = 1.0
    max_diff = 0.0
    for r, c in zip(ref_vecs, cand_vecs, strict=True):
        denom = float(np.linalg.norm(r) * np.linalg.norm(c))
        cos = float(np.dot(r, c) / denom) if denom > 0 else 0.0
        diff = float(np.max(np.abs(r - c)))
        min_cos = min(min_cos, cos)
        max_diff = max(max_diff, diff)
    return round(min_cos, 7), float(f"{max_diff:.3e}")


def _bench_qdrant_upsert(qdrant_url: str, *, num_points: int = 256) -> list[dict[str, Any]]:
    client = QdrantClient(url=qdrant_url, timeout=30.0, check_compatibility=False)
    rng = np.random.default_rng(42)
    vecs = rng.normal(size=(num_points, 384)).astype(np.float32)
    vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
    results: list[dict[str, Any]] = []
    for bs in (64, 128, 256):
        coll = f"techassist_probe__upsert_{bs}__{uuid.uuid4().hex[:6]}"
        try:
            client.create_collection(
                collection_name=coll,
                vectors_config={"dense": models.VectorParams(size=384, distance=models.Distance.COSINE)},
            )
            t0 = time.perf_counter()
            for start in range(0, num_points, bs):
                end = min(start + bs, num_points)
                points = [
                    models.PointStruct(
                        id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"{coll}::{i}")),
                        vector={"dense": vecs[i].tolist()},
                        payload={"page_content": f"sample {i}", "metadata": {"idx": i}},
                    )
                    for i in range(start, end)
                ]
                client.upsert(collection_name=coll, points=points, wait=True)
            elapsed = max(time.perf_counter() - t0, 1e-6)
            results.append(
                {
                    "upsert_batch_size": bs,
                    "num_points": num_points,
                    "wall_time_s": round(elapsed, 4),
                    "points_per_sec": round(num_points / elapsed, 2),
                }
            )
        finally:
            if client.collection_exists(coll):
                client.delete_collection(coll)
    return results


def _collect_chunk_hashes(
    *,
    repo_root: Path,
    corpus_id: str,
    cfg_path: str,
) -> tuple[int, set[str], float]:
    cfg = load_baseline_config(repo_root / cfg_path)
    art_dir = _locate_latest_artifact(
        repo_root / ".cache/ingestion", corpus_id, cfg.ingestion_profile
    )
    tok = EmbeddingTokenizer(
        model_name=cfg.embedding.model_name,
        max_input_tokens=cfg.embedding.max_input_tokens,
    )
    chunker = ConfigurableChunker(
        ChunkerSettings.model_validate(cfg.chunking.model_dump()), tok
    )
    total = 0
    hashes: set[str] = set()
    t0 = time.perf_counter()
    for batch in stream_persisted_document_batches(art_dir, batch_docs=250):
        chunked: list[Document] = chunker.chunk_documents(batch)
        total += len(chunked)
        for c in chunked:
            sha = str(
                c.metadata.get("chunk_text_sha256")
                or hashlib.sha256(c.page_content.encode("utf-8")).hexdigest()
            )
            hashes.add(sha)
        del batch
        del chunked
        gc.collect()
    return total, hashes, round(time.perf_counter() - t0, 2)


def _cached_dense_hashes(sqlite_path: Path, model_name: str) -> set[str]:
    if not sqlite_path.is_file():
        return set()
    with sqlite3.connect(sqlite_path) as con:
        rows = con.execute(
            "SELECT text_sha256 FROM dense_cache WHERE model_name = ?",
            (model_name,),
        ).fetchall()
    return {str(r[0]) for r in rows}


class EmbedBenchRow(BaseModel):
    """Single embedding throughput measurement."""

    stage: str
    threads: int | None
    batch_size: int
    sort_by_length: bool
    sample_chunks: int
    wall_time_s: float
    chunks_per_sec: float


class OverlapMetrics(BaseModel):
    """Exact V0 vs V1 chunk-content SHA-256 overlap analysis for one corpus."""

    corpus_id: str
    v0_total_chunks: int
    v0_unique_hashes: int
    v1_total_chunks: int | None = None
    v1_unique_hashes: int | None = None
    shared_v0_v1_hashes: int | None = None
    v1_reuse_from_v0_pct: float | None = None
    already_cached_v0: int = 0
    already_cached_v1: int = 0
    uncached_v0_needed: int = 0
    uncached_v1_needed_after_v0: int | None = None
    hash_scan_wall_time_s: float = 0.0


class EmbeddingThroughputReport(BaseModel):
    """Durable benchmark report driving TASK-READY-03 CPU execution settings."""

    report_version: str = "v1"
    generated_at: str
    model_name: str
    sample_chunks_count: int
    prior_64chunk_thread_probe: dict[str, float]
    benchmarks: list[EmbedBenchRow] = Field(default_factory=list)
    selected_threads: int | None
    selected_batch_size: int
    selected_sort_by_length: bool
    selected_chunks_per_sec: float
    speedup_vs_default_ratio: float
    equivalence_min_cosine_sim: float
    equivalence_max_abs_diff: float
    equivalence_passed: bool
    qdrant_upsert_benchmark: list[dict[str, Any]] = Field(default_factory=list)
    v0_v1_overlap: list[OverlapMetrics] = Field(default_factory=list)
    revised_projections_min: dict[str, float] = Field(default_factory=dict)
    peak_rss_mib: float = 0.0


def run_benchmark(
    *,
    repo_root: Path,
    sample_count: int = 128,
    output_path: Path | str | None = None,
) -> EmbeddingThroughputReport:
    """Run bounded ONNX threads/batch/sort benchmark, Qdrant upsert test, and V0/V1 overlap."""
    resolved_root = repo_root.resolve()
    v0_cfg = load_baseline_config(resolved_root / "configs/v0_naive.yaml")
    model_name = v0_cfg.embedding.model_name
    cache_dir = str(resolved_root / ".cache/fastembed")

    texts = _sample_real_chunks(resolved_root, sample_count=sample_count)
    bench_rows: list[EmbedBenchRow] = []

    # 1. Baseline default reference (threads=None, batch_size=32, unsorted)
    ref_vecs, ref_s = _bench_fastembed(
        texts,
        model_name=model_name,
        cache_dir=cache_dir,
        threads=None,
        batch_size=32,
        sort_by_length=False,
    )
    default_rate = round(sample_count / ref_s, 3)
    bench_rows.append(
        EmbedBenchRow(
            stage="baseline_default",
            threads=None,
            batch_size=32,
            sort_by_length=False,
            sample_chunks=sample_count,
            wall_time_s=round(ref_s, 3),
            chunks_per_sec=default_rate,
        )
    )

    # 2. Thread-count sweep (2, 4, 6, 8, 12) at batch_size=32
    thread_rates: dict[int, float] = {}
    for th in (2, 4, 6, 8, 12):
        _, elapsed = _bench_fastembed(
            texts,
            model_name=model_name,
            cache_dir=cache_dir,
            threads=th,
            batch_size=32,
            sort_by_length=False,
        )
        rate = round(sample_count / elapsed, 3)
        thread_rates[th] = rate
        bench_rows.append(
            EmbedBenchRow(
                stage="thread_sweep",
                threads=th,
                batch_size=32,
                sort_by_length=False,
                sample_chunks=sample_count,
                wall_time_s=round(elapsed, 3),
                chunks_per_sec=rate,
            )
        )

    top_threads = sorted(thread_rates, key=lambda t: thread_rates[t], reverse=True)[:2]

    # 3. Embedding batch-size sweep (16, 64, 128) at top-1 and (64, 128) at top-2 thread counts
    best_cfg: tuple[int | None, int, bool, float, list[np.ndarray]] = (
        top_threads[0],
        32,
        False,
        thread_rates[top_threads[0]],
        ref_vecs,
    )
    for rank_idx, th in enumerate(top_threads):
        batch_candidates = (16, 64, 128) if rank_idx == 0 else (64, 128)
        for bs in batch_candidates:
            vecs, elapsed = _bench_fastembed(
                texts,
                model_name=model_name,
                cache_dir=cache_dir,
                threads=th,
                batch_size=bs,
                sort_by_length=False,
            )
            rate = round(sample_count / elapsed, 3)
            bench_rows.append(
                EmbedBenchRow(
                    stage="batch_size_sweep",
                    threads=th,
                    batch_size=bs,
                    sort_by_length=False,
                    sample_chunks=sample_count,
                    wall_time_s=round(elapsed, 3),
                    chunks_per_sec=rate,
                )
            )
            if rate > best_cfg[3]:
                best_cfg = (th, bs, False, rate, vecs)

    best_th, best_bs = int(best_cfg[0] or 4), int(best_cfg[1])

    # 4. Length-sorted batching check at winning (threads, batch_size) + also batch_size=32
    cand_vecs, sort_elapsed = _bench_fastembed(
        texts,
        model_name=model_name,
        cache_dir=cache_dir,
        threads=best_th,
        batch_size=best_bs,
        sort_by_length=True,
    )
    sort_rate = round(sample_count / sort_elapsed, 3)
    bench_rows.append(
        EmbedBenchRow(
            stage="length_sorted_batch",
            threads=best_th,
            batch_size=best_bs,
            sort_by_length=True,
            sample_chunks=sample_count,
            wall_time_s=round(sort_elapsed, 3),
            chunks_per_sec=sort_rate,
        )
    )
    if sort_rate > best_cfg[3]:
        min_cos, max_diff = _equivalence_metrics(ref_vecs, cand_vecs)
        if min_cos >= 0.99999 and max_diff <= 1e-4:
            best_cfg = (best_th, best_bs, True, sort_rate, cand_vecs)
    else:
        min_cos, max_diff = _equivalence_metrics(ref_vecs, best_cfg[4])

    sel_th, sel_bs, sel_sort, sel_rate, sel_vecs = best_cfg
    min_cos, max_diff = _equivalence_metrics(ref_vecs, sel_vecs)
    eq_ok = min_cos >= 0.99999 and max_diff <= 1e-4

    # 5. Bounded Qdrant upsert batch-size check
    upsert_rows = _bench_qdrant_upsert(v0_cfg.qdrant.url, num_points=256)

    # 6. Exact V0/V1 chunk-content overlap across persisted corpora
    cached_hashes = _cached_dense_hashes(
        resolved_root / ".cache/embeddings/embeddings_cache.sqlite", model_name
    )

    overlap_rows: list[OverlapMetrics] = []
    # watsonxDocsQA
    wx_v0_n, wx_v0_h, t_wx0 = _collect_chunk_hashes(
        repo_root=resolved_root,
        corpus_id="ibm_watsonx_docs_qa_corpus",
        cfg_path="configs/v0_naive.yaml",
    )
    wx_v1_n, wx_v1_h, t_wx1 = _collect_chunk_hashes(
        repo_root=resolved_root,
        corpus_id="ibm_watsonx_docs_qa_corpus",
        cfg_path="configs/v1_baseline.yaml",
    )
    wx_shared = len(wx_v0_h & wx_v1_h)
    wx_union_after_v0 = len(wx_v1_h - (wx_v0_h | cached_hashes))
    overlap_rows.append(
        OverlapMetrics(
            corpus_id="ibm_watsonx_docs_qa_corpus",
            v0_total_chunks=wx_v0_n,
            v0_unique_hashes=len(wx_v0_h),
            v1_total_chunks=wx_v1_n,
            v1_unique_hashes=len(wx_v1_h),
            shared_v0_v1_hashes=wx_shared,
            v1_reuse_from_v0_pct=round(100.0 * wx_shared / max(len(wx_v1_h), 1), 2),
            already_cached_v0=len(wx_v0_h & cached_hashes),
            already_cached_v1=len(wx_v1_h & cached_hashes),
            uncached_v0_needed=len(wx_v0_h - cached_hashes),
            uncached_v1_needed_after_v0=wx_union_after_v0,
            hash_scan_wall_time_s=round(t_wx0 + t_wx1, 2),
        )
    )

    # TechQA
    tq_v0_n, tq_v0_h, t_tq0 = _collect_chunk_hashes(
        repo_root=resolved_root,
        corpus_id="nvidia_techqa_rag_eval_corpus",
        cfg_path="configs/v0_naive.yaml",
    )
    tq_v1_n, tq_v1_h, t_tq1 = _collect_chunk_hashes(
        repo_root=resolved_root,
        corpus_id="nvidia_techqa_rag_eval_corpus",
        cfg_path="configs/v1_baseline.yaml",
    )
    tq_shared = len(tq_v0_h & tq_v1_h)
    tq_uncached_v0 = len(tq_v0_h - cached_hashes)
    tq_uncached_v1_after = len(tq_v1_h - (tq_v0_h | cached_hashes))
    overlap_rows.append(
        OverlapMetrics(
            corpus_id="nvidia_techqa_rag_eval_corpus",
            v0_total_chunks=tq_v0_n,
            v0_unique_hashes=len(tq_v0_h),
            v1_total_chunks=tq_v1_n,
            v1_unique_hashes=len(tq_v1_h),
            shared_v0_v1_hashes=tq_shared,
            v1_reuse_from_v0_pct=round(100.0 * tq_shared / max(len(tq_v1_h), 1), 2),
            already_cached_v0=len(tq_v0_h & cached_hashes),
            already_cached_v1=len(tq_v1_h & cached_hashes),
            uncached_v0_needed=tq_uncached_v0,
            uncached_v1_needed_after_v0=tq_uncached_v1_after,
            hash_scan_wall_time_s=round(t_tq0 + t_tq1, 2),
        )
    )

    # Redbooks V0 (V1 PDFs not yet ingested with Docling)
    rb_v0_n, rb_v0_h, t_rb0 = _collect_chunk_hashes(
        repo_root=resolved_root,
        corpus_id="ibm_redbooks_pdfs",
        cfg_path="configs/v0_naive.yaml",
    )
    rb_uncached_v0 = len(rb_v0_h - cached_hashes)
    overlap_rows.append(
        OverlapMetrics(
            corpus_id="ibm_redbooks_pdfs",
            v0_total_chunks=rb_v0_n,
            v0_unique_hashes=len(rb_v0_h),
            v1_total_chunks=None,
            v1_unique_hashes=None,
            shared_v0_v1_hashes=None,
            v1_reuse_from_v0_pct=None,
            already_cached_v0=len(rb_v0_h & cached_hashes),
            already_cached_v1=0,
            uncached_v0_needed=rb_uncached_v0,
            uncached_v1_needed_after_v0=None,
            hash_scan_wall_time_s=round(t_rb0, 2),
        )
    )

    # Revised wall-clock projections (minutes) using winning embedding rate + Docling 0.246 p/s
    wx_v1_min = round((wx_union_after_v0 / sel_rate) / 60.0, 1)
    tq_v0_min = round((tq_uncached_v0 / sel_rate) / 60.0, 1)
    tq_v1_min = round((tq_uncached_v1_after / sel_rate) / 60.0, 1)
    rb_v0_min = round((rb_uncached_v0 / sel_rate) / 60.0, 1)
    rb_v1_docling_min = round((3542 / 0.246) / 60.0, 1)
    rb_v1_embed_est_min = round((6500 / sel_rate) / 60.0, 1)
    total_min = round(
        wx_v1_min + tq_v0_min + tq_v1_min + rb_v0_min + rb_v1_docling_min + rb_v1_embed_est_min,
        1,
    )

    report = EmbeddingThroughputReport(
        generated_at=_utc_now(),
        model_name=model_name,
        sample_chunks_count=sample_count,
        prior_64chunk_thread_probe={
            "threads_default": 3.76,
            "threads_6": 4.04,
            "threads_4": 4.41,
        },
        benchmarks=bench_rows,
        selected_threads=sel_th,
        selected_batch_size=sel_bs,
        selected_sort_by_length=sel_sort,
        selected_chunks_per_sec=sel_rate,
        speedup_vs_default_ratio=round(sel_rate / default_rate, 3),
        equivalence_min_cosine_sim=min_cos,
        equivalence_max_abs_diff=max_diff,
        equivalence_passed=eq_ok,
        qdrant_upsert_benchmark=upsert_rows,
        v0_v1_overlap=overlap_rows,
        revised_projections_min={
            "watsonx_v1_embed_min": wx_v1_min,
            "techqa_v0_embed_min": tq_v0_min,
            "techqa_v1_embed_min": tq_v1_min,
            "redbooks_v0_embed_min": rb_v0_min,
            "redbooks_v1_docling_ingest_min": rb_v1_docling_min,
            "redbooks_v1_embed_est_min": rb_v1_embed_est_min,
            "total_remaining_est_min": total_min,
            "total_remaining_est_hours": round(total_min / 60.0, 2),
        },
        peak_rss_mib=_peak_rss_mib(),
    )

    if output_path is not None:
        out = (
            Path(output_path)
            if Path(output_path).is_absolute()
            else (resolved_root / output_path)
        )
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report.model_dump(), indent=2) + "\n", encoding="utf-8")

    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Benchmark FastEmbed ONNX throughput, Qdrant upserts, and V0/V1 chunk overlap."
    )
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--sample-count", type=int, default=128)
    parser.add_argument(
        "--output", default="reports/embedding_throughput_benchmark.json"
    )
    args = parser.parse_args(argv)

    rep = run_benchmark(
        repo_root=Path(args.repo_root),
        sample_count=args.sample_count,
        output_path=args.output,
    )
    print(
        json.dumps(
            {
                "selected_threads": rep.selected_threads,
                "selected_batch_size": rep.selected_batch_size,
                "selected_sort_by_length": rep.selected_sort_by_length,
                "selected_chunks_per_sec": rep.selected_chunks_per_sec,
                "speedup_vs_default_ratio": rep.speedup_vs_default_ratio,
                "equivalence_passed": rep.equivalence_passed,
                "revised_projections_min": rep.revised_projections_min,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
