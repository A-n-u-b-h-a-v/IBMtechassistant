"""Isolated single-component benchmark worker run in a fresh subprocess."""

from __future__ import annotations

import argparse
import contextlib
import os
import resource
import statistics
import subprocess
import time
import uuid
from pathlib import Path
from typing import Any

import yaml

from techassist.benchmarks.models import ComponentBenchmarkResult


def _peak_rss_mib() -> float:
    """Return peak resident set size in MiB on Linux."""
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


def _sample_corpus_chunks(repo_root: Path, count: int, max_chars: int = 1500) -> list[str]:
    """Deterministically sample real text chunks from `corpus/`."""
    corpus_dir = repo_root / "corpus"
    chunks: list[str] = []
    for p in sorted(corpus_dir.iterdir(), key=lambda x: x.name):
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace").strip()
        if not text:
            continue
        chunks.append(text[:max_chars])
        if len(chunks) >= count:
            break
    return chunks


def _bench_pymupdf(
    repo_root: Path, cfg: dict[str, Any], rss_ceiling: float
) -> ComponentBenchmarkResult:
    import fitz

    pdfs = [repo_root / name for name in cfg["pdfs"]]
    pages_per_pdf = int(cfg["pages_per_pdf"])
    all_pdfs = sorted(repo_root.glob("*.pdf"), key=lambda p: p.name)

    t0 = time.perf_counter()
    total_redbook_pages = 0
    for p in all_pdfs:
        with fitz.open(p) as doc:
            total_redbook_pages += doc.page_count
    load_time = time.perf_counter() - t0

    t1 = time.perf_counter()
    extracted_pages = 0
    total_chars = 0
    errors: list[str] = []
    for p in pdfs:
        try:
            with fitz.open(p) as doc:
                limit = min(pages_per_pdf, doc.page_count)
                for idx in range(limit):
                    txt = doc[idx].get_text("text", sort=True)
                    total_chars += len(txt)
                    extracted_pages += 1
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{p.name}: {exc}")
    wall_time = max(time.perf_counter() - t1, 1e-6)
    rss = _peak_rss_mib()
    tput = extracted_pages / wall_time
    proj_s = total_redbook_pages / tput if tput > 0 else 0.0
    status = "infeasible" if (errors or rss > rss_ceiling) else "feasible"
    return ComponentBenchmarkResult(
        component="pymupdf",
        status=status,
        load_time_s=round(load_time, 4),
        wall_time_s=round(wall_time, 4),
        sample_count=extracted_pages,
        sample_unit="pages",
        throughput_per_sec=round(tput, 3),
        peak_rss_mib=rss,
        failure_count=len(errors),
        errors=errors,
        metrics={
            "total_chars": total_chars,
            "avg_chars_per_page": round(total_chars / extracted_pages, 1) if extracted_pages else 0,
            "total_redbook_pages": total_redbook_pages,
        },
        projected_full_corpus={
            "total_pages": total_redbook_pages,
            "estimated_wall_time_s": round(proj_s, 2),
        },
    )


def _bench_docling(
    repo_root: Path,
    component: str,
    cfg: dict[str, Any],
    rss_ceiling: float,
) -> ComponentBenchmarkResult:
    import fitz
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption

    pdf_path = repo_root / cfg["pdf"]
    start_p, end_p = int(cfg["page_range"][0]), int(cfg["page_range"][1])
    sample_pages = end_p - start_p + 1
    do_ocr = bool(cfg["do_ocr"])
    do_table = bool(cfg.get("do_table_structure", True))

    total_redbook_pages = 0
    for p in sorted(repo_root.glob("*.pdf"), key=lambda x: x.name):
        with fitz.open(p) as doc:
            total_redbook_pages += doc.page_count

    t0 = time.perf_counter()
    opts = PdfPipelineOptions(do_ocr=do_ocr, do_table_structure=do_table)
    converter = DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)}
    )
    load_time = time.perf_counter() - t0

    errors: list[str] = []
    md_len = 0
    pages_converted = 0
    t1 = time.perf_counter()
    try:
        res = converter.convert(pdf_path, page_range=(start_p, end_p))
        md = res.document.export_to_markdown()
        md_len = len(md)
        pages_converted = len(res.document.pages) or sample_pages
    except Exception as exc:  # noqa: BLE001
        errors.append(str(exc))
    wall_time = max(time.perf_counter() - t1, 1e-6)
    rss = _peak_rss_mib()
    tput = pages_converted / wall_time if pages_converted else 0.0
    proj_min = (total_redbook_pages / tput / 60.0) if tput > 0 else 0.0

    if errors or rss > rss_ceiling:
        status = "infeasible"
    elif rss > 1200 or proj_min > 15.0:
        status = "feasible_with_batching"
    else:
        status = "feasible"

    return ComponentBenchmarkResult(
        component=component,
        status=status,
        load_time_s=round(load_time, 4),
        wall_time_s=round(wall_time, 4),
        sample_count=pages_converted,
        sample_unit="pages",
        throughput_per_sec=round(tput, 4),
        peak_rss_mib=rss,
        failure_count=len(errors),
        errors=errors,
        metrics={
            "do_ocr": do_ocr,
            "do_table_structure": do_table,
            "markdown_chars": md_len,
            "total_redbook_pages": total_redbook_pages,
        },
        projected_full_corpus={
            "total_redbook_pages": total_redbook_pages,
            "estimated_wall_time_min": round(proj_min, 2),
        },
        notes=[
            (
                "Docling without OCR uses layout + table models only; batched 10-page chunks "
                "recommended to bound RSS on 7.1 GiB host."
            )
            if not do_ocr
            else (
                "Docling with OCR enabled; reserve strictly for pages failing native-text audit."
            )
        ],
    )


def _bench_fastembed(
    repo_root: Path,
    component: str,
    cfg: dict[str, Any],
    rss_ceiling: float,
) -> ComponentBenchmarkResult:
    from fastembed import TextEmbedding

    model_name = str(cfg["model_name"])
    num_chunks = int(cfg["num_chunks"])
    batch_size = int(cfg["batch_size"])
    chunks = _sample_corpus_chunks(repo_root, num_chunks)

    t0 = time.perf_counter()
    model = TextEmbedding(model_name=model_name)
    load_time = time.perf_counter() - t0

    errors: list[str] = []
    vectors_count = 0
    dim = 0
    t1 = time.perf_counter()
    try:
        vecs = list(model.embed(chunks, batch_size=batch_size))
        vectors_count = len(vecs)
        if vecs:
            dim = len(vecs[0])
    except Exception as exc:  # noqa: BLE001
        errors.append(str(exc))
    wall_time = max(time.perf_counter() - t1, 1e-6)
    rss = _peak_rss_mib()
    tput = vectors_count / wall_time if vectors_count else 0.0
    # Conservative full-corpus estimate: ~60,000 chunks across 28,481 technotes + 1,144 watsonx + 5 PDFs.
    est_chunks = 60000
    proj_min = (est_chunks / tput / 60.0) if tput > 0 else 0.0

    if errors or rss > rss_ceiling:
        status = "infeasible"
    elif proj_min > 20.0 or rss > 1200:
        status = "feasible_with_batching"
    else:
        status = "feasible"

    return ComponentBenchmarkResult(
        component=component,
        status=status,
        load_time_s=round(load_time, 4),
        wall_time_s=round(wall_time, 4),
        sample_count=vectors_count,
        sample_unit="chunks",
        throughput_per_sec=round(tput, 3),
        peak_rss_mib=rss,
        failure_count=len(errors),
        errors=errors,
        metrics={
            "model_name": model_name,
            "vector_dim": dim,
            "batch_size": batch_size,
            "avg_chunk_chars": round(sum(len(c) for c in chunks) / len(chunks), 1)
            if chunks
            else 0,
        },
        projected_full_corpus={
            "assumed_total_chunks": est_chunks,
            "estimated_wall_time_min": round(proj_min, 2),
        },
    )


def _bench_qdrant_hybrid(
    cfg: dict[str, Any], rss_ceiling: float
) -> ComponentBenchmarkResult:
    import numpy as np
    from qdrant_client import QdrantClient, models

    url = str(cfg["qdrant_url"])
    num_points = int(cfg["num_points"])
    batch_size = int(cfg["upsert_batch_size"])
    num_queries = int(cfg["num_queries"])
    dims = [int(d) for d in cfg["dims"]]

    t0 = time.perf_counter()
    client = QdrantClient(url=url, timeout=30.0)
    load_time = time.perf_counter() - t0

    errors: list[str] = []
    per_dim_metrics: dict[str, Any] = {}
    t1 = time.perf_counter()
    total_ops = 0

    rng = np.random.default_rng(42)
    for dim in dims:
        coll = f"hw_bench_{dim}_{uuid.uuid4().hex[:8]}"
        try:
            client.create_collection(
                collection_name=coll,
                vectors_config={
                    "dense": models.VectorParams(size=dim, distance=models.Distance.COSINE)
                },
                sparse_vectors_config={
                    "sparse": models.SparseVectorParams(modifier=models.Modifier.IDF)
                },
            )
            dense_vecs = rng.normal(size=(num_points, dim)).astype(np.float32)
            norms = np.linalg.norm(dense_vecs, axis=1, keepdims=True)
            dense_vecs = dense_vecs / np.maximum(norms, 1e-12)

            tu0 = time.perf_counter()
            for start in range(0, num_points, batch_size):
                end = min(start + batch_size, num_points)
                points = []
                for idx in range(start, end):
                    sp_idx = sorted(rng.choice(2000, size=12, replace=False).tolist())
                    sp_val = [round(float(x), 4) for x in rng.uniform(0.1, 2.0, size=12)]
                    points.append(
                        models.PointStruct(
                            id=idx + 1,
                            vector={
                                "dense": dense_vecs[idx].tolist(),
                                "sparse": models.SparseVector(indices=sp_idx, values=sp_val),
                            },
                            payload={"doc_id": f"doc_{idx // 10}"},
                        )
                    )
                client.upsert(collection_name=coll, points=points, wait=True)
            upsert_s = time.perf_counter() - tu0

            dense_lat_ms: list[float] = []
            hybrid_lat_ms: list[float] = []
            for q_idx in range(num_queries):
                q_dense = dense_vecs[q_idx].tolist()
                q_sp_idx = sorted(rng.choice(2000, size=6, replace=False).tolist())
                q_sp_val = [1.0] * 6
                td0 = time.perf_counter()
                client.query_points(
                    collection_name=coll,
                    query=q_dense,
                    using="dense",
                    limit=8,
                )
                dense_lat_ms.append((time.perf_counter() - td0) * 1000.0)

                th0 = time.perf_counter()
                client.query_points(
                    collection_name=coll,
                    prefetch=[
                        models.Prefetch(query=q_dense, using="dense", limit=20),
                        models.Prefetch(
                            query=models.SparseVector(indices=q_sp_idx, values=q_sp_val),
                            using="sparse",
                            limit=20,
                        ),
                    ],
                    query=models.FusionQuery(fusion=models.Fusion.RRF),
                    limit=8,
                )
                hybrid_lat_ms.append((time.perf_counter() - th0) * 1000.0)

            total_ops += num_points + (2 * num_queries)
            dense_sorted = sorted(dense_lat_ms)
            hybrid_sorted = sorted(hybrid_lat_ms)
            per_dim_metrics[f"dim_{dim}"] = {
                "upsert_wall_s": round(upsert_s, 4),
                "upsert_points_per_sec": round(num_points / max(upsert_s, 1e-6), 1),
                "dense_p50_ms": round(statistics.median(dense_sorted), 2),
                "dense_p95_ms": round(dense_sorted[int(0.95 * (len(dense_sorted) - 1))], 2),
                "hybrid_rrf_p50_ms": round(statistics.median(hybrid_sorted), 2),
                "hybrid_rrf_p95_ms": round(hybrid_sorted[int(0.95 * (len(hybrid_sorted) - 1))], 2),
            }
        except Exception as exc:  # noqa: BLE001
            errors.append(f"dim={dim}: {exc}")
        finally:
            with contextlib.suppress(Exception):
                client.delete_collection(collection_name=coll)

    wall_time = max(time.perf_counter() - t1, 1e-6)
    rss = _peak_rss_mib()
    container_mem = "unavailable"
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        out = subprocess.check_output(
            ["docker", "stats", "--no-stream", "--format", "{{.Name}} {{.MemUsage}}"],
            text=True,
            timeout=10,
        )
        for line in out.splitlines():
            if "qdrant" in line.lower():
                container_mem = line.strip()
                break

    status = "infeasible" if (errors or rss > rss_ceiling) else "feasible"
    return ComponentBenchmarkResult(
        component="qdrant_hybrid",
        status=status,
        load_time_s=round(load_time, 4),
        wall_time_s=round(wall_time, 4),
        sample_count=total_ops,
        sample_unit="points_and_queries",
        throughput_per_sec=round(total_ops / wall_time, 2),
        peak_rss_mib=rss,
        failure_count=len(errors),
        errors=errors,
        metrics={
            "dims": per_dim_metrics,
            "qdrant_container_mem": container_mem,
        },
        projected_full_corpus={
            "estimated_60k_vectors_ram_mib_768d": "~350-500 MiB (plus HNSW & sparse index)",
        },
    )


def _bench_langfuse_sdk(cfg: dict[str, Any]) -> ComponentBenchmarkResult:
    self_hosted_min_ram = float(cfg["self_hosted_min_ram_mib"])
    t0 = time.perf_counter()
    from langfuse import Langfuse

    load_time = time.perf_counter() - t0

    t1 = time.perf_counter()
    errors: list[str] = []
    client_ok = False
    try:
        client = Langfuse(tracing_enabled=False)
        client.shutdown()
        client_ok = True
    except Exception as exc:  # noqa: BLE001
        errors.append(str(exc))
    wall_time = max(time.perf_counter() - t1, 1e-6)
    rss = _peak_rss_mib()

    has_keys = bool(
        os.environ.get("LANGFUSE_PUBLIC_KEY", "").strip()
        and os.environ.get("LANGFUSE_SECRET_KEY", "").strip()
    )
    host_configured = bool(os.environ.get("LANGFUSE_HOST", "").strip())

    # On a 7.1 GiB RAM host, Langfuse v3 self-hosted (Postgres + ClickHouse + Redis + MinIO + Web + Worker)
    # cannot co-reside safely with Qdrant + Docling + FastEmbed.
    status = "feasible" if (client_ok and has_keys) else "infeasible"
    notes = [
        f"Langfuse Python SDK import+init peak RSS={rss} MiB (lightweight).",
        (
            f"Self-hosted Langfuse stack requires >= {int(self_hosted_min_ram)} MiB RAM "
            "(Postgres/ClickHouse/Redis/MinIO/Web/Worker) and is infeasible alongside Qdrant + "
            "Docling/FastEmbed on this 7.1 GiB host."
        ),
        (
            f"Hosted Langfuse credentials configured: {has_keys} (host={host_configured}). "
            "Fallback: deterministic structured local JSONL trace logging is canonical on this host; "
            "Langfuse SDK callback remains optional when hosted keys are provided."
        ),
    ]
    return ComponentBenchmarkResult(
        component="langfuse_sdk",
        status=status,
        load_time_s=round(load_time, 4),
        wall_time_s=round(wall_time, 4),
        sample_count=1,
        sample_unit="client_init",
        throughput_per_sec=round(1.0 / wall_time, 2),
        peak_rss_mib=rss,
        failure_count=len(errors),
        errors=errors,
        metrics={
            "sdk_import_and_disabled_init_ok": client_ok,
            "self_hosted_min_ram_mib": self_hosted_min_ram,
            "self_hosted_feasible_on_7_1_gib_host": False,
            "hosted_credentials_present": has_keys,
            "langfuse_host_present": host_configured,
        },
        projected_full_corpus={"local_trace_overhead": "negligible (<1 ms/call via JSONL)"},
        notes=notes,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run one isolated hardware benchmark component.")
    parser.add_argument("--component", required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)

    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    rss_ceiling = float(cfg["safe_worker_rss_ceiling_mib"])
    comp_cfg = cfg["components"][args.component]

    if args.component == "pymupdf":
        result = _bench_pymupdf(args.repo_root, comp_cfg, rss_ceiling)
    elif args.component in ("docling_no_ocr", "docling_ocr"):
        result = _bench_docling(args.repo_root, args.component, comp_cfg, rss_ceiling)
    elif args.component in ("fastembed_bge_small", "fastembed_bge_base"):
        result = _bench_fastembed(args.repo_root, args.component, comp_cfg, rss_ceiling)
    elif args.component == "qdrant_hybrid":
        result = _bench_qdrant_hybrid(comp_cfg, rss_ceiling)
    elif args.component == "langfuse_sdk":
        result = _bench_langfuse_sdk(comp_cfg)
    else:
        raise ValueError(f"Unknown component: {args.component}")

    print(result.model_dump_json())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
