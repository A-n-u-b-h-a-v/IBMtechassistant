"""Resumable, streaming full-corpus ingestion and V0/V1 Qdrant indexing runner.

Processes corpora in exact frozen order:
1. ``ibm_watsonx_docs_qa_corpus`` (1,144 documents)
2. ``nvidia_techqa_rag_eval_corpus`` (28,481 documents)
3. ``ibm_redbooks_pdfs`` (5 PDFs / 3,554 pages)
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import resource
import shutil
import subprocess
import time
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from langchain_core.documents import Document
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient

from techassist.chunking.chunker import ChunkerSettings, ConfigurableChunker
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.indexing.qdrant_index import (
    QdrantIndexer,
    build_collection_name,
    deterministic_point_id,
)
from techassist.ingestion.models import IngestionRunSummary
from techassist.ingestion.pipeline import IngestionPipeline, assert_corpus_source_allowed
from techassist.rag.models import BaselinePipelineConfig
from techassist.rag.pipeline import load_baseline_config

CorpusKey = Literal["watsonx", "techqa", "redbooks"]
PipelineChoice = Literal["v0", "v1", "both"]
RunMode = Literal["full", "ingest-and-count"]

CORPUS_ORDER: tuple[CorpusKey, ...] = ("watsonx", "techqa", "redbooks")
CORPUS_IDS: dict[CorpusKey, str] = {
    "watsonx": "ibm_watsonx_docs_qa_corpus",
    "techqa": "nvidia_techqa_rag_eval_corpus",
    "redbooks": "ibm_redbooks_pdfs",
}
PIPELINE_CONFIGS: dict[Literal["v0", "v1"], str] = {
    "v0": "configs/v0_naive.yaml",
    "v1": "configs/v1_baseline.yaml",
}


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _peak_rss_mib() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


def _sample_host_resources(repo_root: Path) -> dict[str, float]:
    mem_avail_mib = 0.0
    swap_used_mib = 0.0
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        vals_kb: dict[str, int] = {}
        for line in meminfo.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) >= 2:
                vals_kb[parts[0].rstrip(":")] = int(parts[1])
        mem_avail_mib = round(vals_kb.get("MemAvailable", 0) / 1024.0, 1)
        swap_total = vals_kb.get("SwapTotal", 0)
        swap_free = vals_kb.get("SwapFree", 0)
        swap_used_mib = round(max(0, swap_total - swap_free) / 1024.0, 1)
    du = shutil.disk_usage(repo_root)
    disk_free_gib = round(du.free / (1024**3), 2)
    return {
        "mem_avail_mib": mem_avail_mib,
        "swap_used_mib": swap_used_mib,
        "disk_free_gib": disk_free_gib,
    }


def _assert_safe_resources(
    repo_root: Path,
    *,
    qdrant_client: QdrantClient | None = None,
) -> dict[str, float]:
    res = _sample_host_resources(repo_root)
    if res["mem_avail_mib"] > 0 and res["mem_avail_mib"] < 350.0:
        raise RuntimeError(
            f"Aborting safely: low available RAM ({res['mem_avail_mib']} MiB < 350 MiB)"
        )
    if res["disk_free_gib"] < 5.0:
        raise RuntimeError(
            f"Aborting safely: low disk space ({res['disk_free_gib']} GiB < 5.0 GiB)"
        )
    if qdrant_client is not None:
        qdrant_client.get_collections()
    return res


def _save_json_atomic(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def stream_persisted_document_batches(
    artifact_dir: Path,
    *,
    batch_docs: int = 250,
) -> Iterator[list[Document]]:
    """Yield Document batches by streaming ``documents.jsonl`` with bounded RAM."""
    jsonl_path = artifact_dir / "documents.jsonl"
    if not jsonl_path.is_file():
        raise FileNotFoundError(f"Persisted documents.jsonl not found: {jsonl_path}")

    window: list[Document] = []
    with jsonl_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            window.append(
                Document(
                    page_content=str(row.get("page_content") or ""),
                    metadata=dict(row.get("metadata") or {}),
                )
            )
            if len(window) >= batch_docs:
                yield window
                window = []
    if window:
        yield window


def _load_expected_source_counts(repo_root: Path) -> dict[str, int]:
    """Read frozen expected document/page counts from registry and PDF audit."""
    reg_path = repo_root / "data/manifests/v1.1/registry.json"
    counts: dict[str, int] = {
        "ibm_watsonx_docs_qa_corpus": 1144,
        "nvidia_techqa_rag_eval_corpus": 28481,
        "ibm_redbooks_pdfs": 3554,
    }
    if reg_path.is_file():
        reg = json.loads(reg_path.read_text(encoding="utf-8"))
        for ds in reg.get("datasets", []):
            ds_id = ds.get("dataset_id")
            findings = (ds.get("validation") or {}).get("overlap_findings") or {}
            if ds_id == "ibm_watsonx_docs_qa" and "corpus_doc_count" in findings:
                counts["ibm_watsonx_docs_qa_corpus"] = int(findings["corpus_doc_count"])
            elif ds_id == "nvidia_techqa_rag_eval" and "corpus_file_count" in findings:
                counts["nvidia_techqa_rag_eval_corpus"] = int(findings["corpus_file_count"])

    audit_path = repo_root / "reports/pdf_text_audit.json"
    if audit_path.is_file():
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        if "total_pages" in audit:
            counts["ibm_redbooks_pdfs"] = int(audit["total_pages"])
    return counts


def _measure_docker_qdrant_storage_bytes(container_name: str = "techassist-qdrant-1") -> int | None:
    try:
        proc = subprocess.run(
            ["docker", "exec", container_name, "du", "-sb", "/qdrant/storage"],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    parts = proc.stdout.strip().split()
    if not parts:
        return None
    try:
        return int(parts[0])
    except ValueError:
        return None


class CorpusPipelineReadinessRecord(BaseModel):
    """Exact ingestion, chunking, and Qdrant indexing metrics for one (corpus, pipeline)."""

    corpus_key: CorpusKey
    corpus_id: str
    pipeline_id: str
    collection_name: str
    ingestion_profile: str
    chunking_strategy: str
    retrieval_mode: str
    mode: RunMode
    artifact_key: str
    artifact_dir: str
    expected_source_units: int = Field(ge=0)
    observed_unique_doc_ids: int = Field(ge=0)
    observed_unique_evidence_ids: int = Field(ge=0)
    persisted_documents_total: int = Field(ge=0)
    parsed_non_empty_docs: int = Field(ge=0)
    skipped_blank_docs: int = Field(ge=0)
    failed_docs: int = Field(ge=0)
    evidence_preserved: bool
    missing_evidence_field_docs: int = Field(ge=0)
    ingestion_batches_executed: int = Field(ge=0)
    ingestion_batches_skipped_resumed: int = Field(ge=0)
    ingestion_wall_time_s: float = Field(ge=0.0)
    total_chunks: int = Field(ge=0)
    expected_unique_point_ids: int = Field(ge=0)
    chunk_id_collision_count: int = Field(ge=0)
    max_chunk_total_tokens: int = Field(ge=0)
    token_limit_respected: bool
    indexing_batches_executed: int = Field(ge=0)
    indexing_batches_skipped_resumed: int = Field(ge=0)
    chunks_upserted: int = Field(ge=0)
    dense_cache_hits: int = Field(ge=0)
    dense_cache_misses: int = Field(ge=0)
    sparse_cache_hits: int = Field(ge=0)
    sparse_cache_misses: int = Field(ge=0)
    chunking_wall_time_s: float = Field(ge=0.0)
    indexing_wall_time_s: float = Field(ge=0.0)
    total_wall_time_s: float = Field(ge=0.0)
    throughput_chunks_per_sec: float = Field(ge=0.0)
    qdrant_points_count: int = Field(ge=0)
    qdrant_indexed_vectors_count: int = Field(ge=0)
    qdrant_collection_status: str
    completeness_ratio: float = Field(ge=0.0)
    is_complete: bool
    peak_rss_mib: float = Field(ge=0.0)


class RecoveryAndDuplicateProbeResult(BaseModel):
    """Proof of interrupted-indexing resume and duplicate-point idempotency."""

    probe_collection_name: str
    interrupted_as_expected: bool
    points_after_interruption: int
    resumed_batches_skipped: int
    resumed_batches_executed: int
    points_after_resume: int
    points_after_idempotent_rerun: int
    passed: bool


class FullCorpusReadinessReport(BaseModel):
    """Durable TASK-READY-03 readiness report covering V0 and V1 corpus state."""

    report_version: str = "v1"
    generated_at: str
    dataset_version: str
    mode: RunMode
    execution_order: list[str]
    held_out_excluded: bool
    qa_collections_absent: bool
    selective_ocr_inspection_verified: bool
    cost_usd: float = 0.0
    qdrant_storage_bytes: int | None = None
    peak_rss_mib: float
    all_runs_complete: bool
    recovery_probe: RecoveryAndDuplicateProbeResult | None = None
    collections_present: list[str] = Field(default_factory=list)
    runs: list[CorpusPipelineReadinessRecord] = Field(default_factory=list)


def run_recovery_and_duplicate_probe(
    *,
    config: BaselinePipelineConfig,
    qdrant_client: QdrantClient,
    repo_root: Path,
) -> RecoveryAndDuplicateProbeResult:
    """Verify fail-and-resume recovery plus zero duplicate points on re-indexing."""
    probe_cfg = config.model_copy(
        update={
            "qdrant": config.qdrant.model_copy(
                update={
                    "upsert_batch_size": 1,
                    "checkpoint_root": str(
                        Path(config.qdrant.checkpoint_root) / "_probes"
                    ),
                }
            )
        }
    )
    probe_coll = f"techassist_probe__recovery__{uuid.uuid4().hex[:8]}"
    indexer = QdrantIndexer(probe_cfg, client=qdrant_client, repo_root=repo_root)
    tokenizer = indexer.tokenizer
    chunker = ConfigurableChunker(
        ChunkerSettings.model_validate(probe_cfg.chunking.model_dump()), tokenizer
    )
    sample_docs = [
        Document(
            page_content="DB2 buffer pool hit ratio tuning improves WebSphere SQL latency.",
            metadata={
                "corpus_id": "probe_corpus",
                "doc_id": "probe_doc_1",
                "evidence_id": "probe_doc_1#section=1",
                "dataset_version": probe_cfg.dataset_version,
                "source_format": "txt",
                "source_sha256": hashlib.sha256(b"probe1").hexdigest(),
            },
        ),
        Document(
            page_content="Qdrant hybrid retrieval combines dense embeddings with BM25 sparse vectors.",
            metadata={
                "corpus_id": "probe_corpus",
                "doc_id": "probe_doc_2",
                "evidence_id": "probe_doc_2#section=1",
                "dataset_version": probe_cfg.dataset_version,
                "source_format": "txt",
                "source_sha256": hashlib.sha256(b"probe2").hexdigest(),
            },
        ),
    ]
    chunks = chunker.chunk_documents(sample_docs)

    interrupted = False
    try:
        try:
            indexer.index_chunks(
                chunks,
                corpus_id="probe_corpus",
                collection_name=probe_coll,
                fail_after_batches=1,
            )
        except RuntimeError:
            interrupted = True

        after_fail = indexer.collection_stats(probe_coll)["points_count"]
        resume_res = indexer.index_chunks(
            chunks,
            corpus_id="probe_corpus",
            collection_name=probe_coll,
        )
        after_resume = indexer.collection_stats(probe_coll)["points_count"]
        indexer.index_chunks(
            chunks,
            corpus_id="probe_corpus",
            collection_name=probe_coll,
        )
        after_rerun = indexer.collection_stats(probe_coll)["points_count"]
    finally:
        if qdrant_client.collection_exists(probe_coll):
            qdrant_client.delete_collection(probe_coll)

    passed = (
        interrupted
        and after_fail == 1
        and resume_res["batches_skipped_resumed"] == 1
        and resume_res["batches_executed"] == 1
        and after_resume == len(chunks)
        and after_rerun == len(chunks)
    )
    return RecoveryAndDuplicateProbeResult(
        probe_collection_name=probe_coll,
        interrupted_as_expected=interrupted,
        points_after_interruption=after_fail,
        resumed_batches_skipped=resume_res["batches_skipped_resumed"],
        resumed_batches_executed=resume_res["batches_executed"],
        points_after_resume=after_resume,
        points_after_idempotent_rerun=after_rerun,
        passed=passed,
    )


def _run_ingestion_for_corpus(
    pipeline: IngestionPipeline,
    corpus_key: CorpusKey,
) -> IngestionRunSummary:
    if corpus_key == "watsonx":
        return pipeline.ingest_watsonx_corpus(
            corpus_id=CORPUS_IDS["watsonx"],
        )
    if corpus_key == "techqa":
        return pipeline.ingest_techqa_corpus(
            corpus_id=CORPUS_IDS["techqa"],
        )
    if corpus_key == "redbooks":
        return pipeline.ingest_redbooks_pdfs(
            corpus_id=CORPUS_IDS["redbooks"],
        )
    raise ValueError(f"Unsupported corpus_key: {corpus_key}")


def _load_streaming_checkpoint(cp_path: Path, collection_name: str, cfg_sha: str) -> dict[str, Any]:
    if cp_path.is_file():
        data = json.loads(cp_path.read_text(encoding="utf-8"))
        if (
            data.get("collection_name") == collection_name
            and data.get("config_sha256") == cfg_sha
        ):
            return data
    return {
        "collection_name": collection_name,
        "config_sha256": cfg_sha,
        "created_at": _utc_now(),
        "updated_at": _utc_now(),
        "completed_batches": {},
    }


def _check_evidence_doc(doc: Document) -> bool:
    meta = doc.metadata
    required = (
        "corpus_id",
        "doc_id",
        "evidence_id",
        "dataset_version",
        "source_format",
        "source_sha256",
    )
    return all(bool(meta.get(k)) for k in required)


def run_single_corpus_pipeline(
    *,
    repo_root: Path,
    corpus_key: CorpusKey,
    pipeline_cfg: BaselinePipelineConfig,
    mode: RunMode,
    expected_source_units: int,
    qdrant_client: QdrantClient | None = None,
    streaming_doc_batch_size: int = 250,
) -> CorpusPipelineReadinessRecord:
    """Run ingestion and streaming chunking/indexing for one (corpus, pipeline)."""
    t_total_0 = time.perf_counter()
    corpus_id = CORPUS_IDS[corpus_key]
    ingestion_cfg_path = repo_root / pipeline_cfg.ingestion_config

    ing_pipeline = IngestionPipeline(
        ingestion_cfg_path,
        profile_name=pipeline_cfg.ingestion_profile,
        repo_root=repo_root,
    )
    ing_summary = _run_ingestion_for_corpus(ing_pipeline, corpus_key)
    artifact_dir = Path(ing_summary.artifact_dir)

    collection_name = build_collection_name(
        config=pipeline_cfg, corpus_id=corpus_id
    )

    indexer: QdrantIndexer | None = None
    store = None
    cp_path: Path | None = None
    streaming_cp: dict[str, Any] = {"completed_batches": {}}
    coll_points_initial = 0

    if mode == "full":
        indexer = QdrantIndexer(
            pipeline_cfg, client=qdrant_client, repo_root=repo_root
        )
        store = indexer.vector_store(collection_name)
        coll_points_initial = indexer.collection_stats(collection_name)["points_count"]
        cp_root = Path(pipeline_cfg.qdrant.checkpoint_root)
        cp_base = cp_root if cp_root.is_absolute() else (repo_root / cp_root)
        cp_path = cp_base / collection_name / "streaming_checkpoint.json"
        streaming_cp = _load_streaming_checkpoint(
            cp_path, collection_name, indexer.cfg_sha
        )
        if coll_points_initial == 0 and streaming_cp["completed_batches"]:
            streaming_cp["completed_batches"] = {}
        tokenizer = indexer.tokenizer
    else:
        tokenizer = EmbeddingTokenizer(
            model_name=pipeline_cfg.embedding.model_name,
            max_input_tokens=pipeline_cfg.embedding.max_input_tokens,
        )

    chunker = ConfigurableChunker(
        ChunkerSettings.model_validate(pipeline_cfg.chunking.model_dump()),
        tokenizer,
    )

    unique_doc_ids: set[str] = set()
    unique_evidence_ids: set[str] = set()
    expected_point_ids: set[str] = set()

    persisted_docs = 0
    parsed_non_empty = 0
    skipped_blank = 0
    failed_docs = 0
    missing_ev_docs = 0
    total_chunks = 0
    max_chunk_tokens = 0
    idx_executed = 0
    idx_skipped = 0
    chunks_upserted = 0
    chunking_s = 0.0
    indexing_s = 0.0
    measured_dense_hits = 0
    measured_dense_miss = 0
    measured_sparse_hits = 0
    measured_sparse_miss = 0

    upsert_bs = pipeline_cfg.qdrant.upsert_batch_size
    ids_out_path: Path | None = None
    ids_fh = None
    if cp_path is not None:
        cp_path.parent.mkdir(parents=True, exist_ok=True)
        ids_out_path = cp_path.parent / "expected_point_ids.txt"
        ids_fh = ids_out_path.open("w", encoding="utf-8")

    last_log_t = time.perf_counter()

    try:
        for win_idx, doc_window in enumerate(
            stream_persisted_document_batches(
                artifact_dir, batch_docs=streaming_doc_batch_size
            )
        ):
            for doc in doc_window:
                persisted_docs += 1
                if not _check_evidence_doc(doc):
                    missing_ev_docs += 1
                doc_id = str(doc.metadata.get("doc_id") or "")
                ev_id = str(doc.metadata.get("evidence_id") or "")
                if doc_id:
                    unique_doc_ids.add(doc_id)
                if ev_id:
                    unique_evidence_ids.add(ev_id)
                if doc.page_content.strip():
                    parsed_non_empty += 1
                else:
                    skipped_blank += 1

            tc0 = time.perf_counter()
            win_chunks = chunker.chunk_documents(doc_window)
            chunking_s += time.perf_counter() - tc0

            for c in win_chunks:
                total_chunks += 1
                t_cnt = int(c.metadata.get("chunk_total_tokens_with_special") or 0)
                max_chunk_tokens = max(max_chunk_tokens, t_cnt)
                pid = deterministic_point_id(collection_name, c)
                expected_point_ids.add(pid)
                if ids_fh is not None:
                    ids_fh.write(f"{pid}\n")

            if (
                mode == "full"
                and store is not None
                and indexer is not None
                and cp_path is not None
            ):
                ti0 = time.perf_counter()
                pending_batches: list[tuple[str, str, list[Document], list[str]]] = []
                pending_texts: list[str] = []
                for sub_idx, pos in enumerate(range(0, len(win_chunks), upsert_bs)):
                    sub_batch = win_chunks[pos : pos + upsert_bs]
                    sub_ids = [deterministic_point_id(collection_name, c) for c in sub_batch]
                    batch_key = f"w{win_idx:05d}_b{sub_idx:04d}"
                    batch_fp = hashlib.sha256(
                        json.dumps(sub_ids).encode("utf-8")
                    ).hexdigest()

                    prev = streaming_cp["completed_batches"].get(batch_key)
                    if (
                        prev is not None
                        and prev.get("batch_fp") == batch_fp
                        and coll_points_initial > 0
                    ):
                        idx_skipped += 1
                        continue
                    pending_batches.append((batch_key, batch_fp, sub_batch, sub_ids))
                    pending_texts.extend(c.page_content for c in sub_batch)

                if pending_texts:
                    dh0 = indexer.dense_embeddings.cache_hits
                    dm0 = indexer.dense_embeddings.cache_misses
                    indexer.dense_embeddings.embed_documents(pending_texts)
                    measured_dense_hits += indexer.dense_embeddings.cache_hits - dh0
                    measured_dense_miss += indexer.dense_embeddings.cache_misses - dm0

                for batch_key, batch_fp, sub_batch, sub_ids in pending_batches:
                    tb0 = time.perf_counter()
                    sh0 = indexer.sparse_embeddings.cache_hits if indexer.sparse_embeddings else 0
                    sm0 = indexer.sparse_embeddings.cache_misses if indexer.sparse_embeddings else 0
                    store.add_documents(documents=sub_batch, ids=sub_ids)
                    if indexer.sparse_embeddings is not None:
                        measured_sparse_hits += indexer.sparse_embeddings.cache_hits - sh0
                        measured_sparse_miss += indexer.sparse_embeddings.cache_misses - sm0
                    streaming_cp["completed_batches"][batch_key] = {
                        "batch_fp": batch_fp,
                        "count": len(sub_batch),
                        "elapsed_s": round(time.perf_counter() - tb0, 4),
                        "completed_at": _utc_now(),
                    }
                    streaming_cp["updated_at"] = _utc_now()
                    _save_json_atomic(cp_path, streaming_cp)
                    idx_executed += 1
                    chunks_upserted += len(sub_batch)
                indexing_s += time.perf_counter() - ti0

                now_t = time.perf_counter()
                if (win_idx > 0 and win_idx % 5 == 0) or (now_t - last_log_t >= 60.0):
                    res = _assert_safe_resources(
                        repo_root,
                        qdrant_client=indexer.client if (win_idx % 20 == 0) else None,
                    )
                    rate_now = round(chunks_upserted / max(indexing_s, 1e-6), 2)
                    print(
                        f"[progress] {_utc_now()} {corpus_key}/{pipeline_cfg.pipeline_id} "
                        f"win={win_idx} docs={persisted_docs} chunks={total_chunks} "
                        f"upserted={chunks_upserted} rate={rate_now} chunks/s "
                        f"rss={_peak_rss_mib()}MiB avail={res['mem_avail_mib']}MiB "
                        f"swap={res['swap_used_mib']}MiB disk={res['disk_free_gib']}GiB",
                        flush=True,
                    )
                    last_log_t = now_t

            del doc_window
            del win_chunks
            gc.collect()
    finally:
        if ids_fh is not None:
            ids_fh.close()

    total_wall_s = time.perf_counter() - t_total_0
    if indexer is not None:
        stats = indexer.collection_stats(collection_name)
        qdrant_points = int(stats["points_count"])
        qdrant_indexed = int(stats.get("indexed_vectors_count") or 0)
        qdrant_status = str(stats["status"])
    else:
        qdrant_points = 0
        qdrant_indexed = 0
        qdrant_status = "ingest_and_count_only"

    expected_pts_count = len(expected_point_ids)
    collisions = max(0, total_chunks - expected_pts_count)
    completeness = (
        round(qdrant_points / expected_pts_count, 6)
        if expected_pts_count > 0
        else 1.0
    )
    is_complete = (
        mode == "full"
        and qdrant_points == expected_pts_count
        and missing_ev_docs == 0
        and max_chunk_tokens <= pipeline_cfg.embedding.max_input_tokens
        and (
            len(unique_evidence_ids) == expected_source_units
            if corpus_key == "redbooks"
            else len(unique_doc_ids) == expected_source_units
        )
    )

    dense_hits = measured_dense_hits
    dense_miss = measured_dense_miss
    sparse_hits = measured_sparse_hits
    sparse_miss = measured_sparse_miss
    effective_indexing_s = indexing_s
    effective_ingestion_s = ing_summary.wall_time_s
    effective_chunking_s = chunking_s
    effective_rss = _peak_rss_mib()
    effective_upserted = chunks_upserted

    if mode == "full" and cp_path is not None:
        metrics_path = cp_path.parent / "build_metrics.json"
        if idx_executed > 0:
            prev_m: dict[str, Any] = (
                json.loads(metrics_path.read_text(encoding="utf-8"))
                if metrics_path.is_file()
                else {}
            )
            effective_indexing_s = round(
                float(prev_m.get("cumulative_indexing_wall_time_s") or 0.0) + indexing_s,
                4,
            )
            dense_hits += int(prev_m.get("cumulative_dense_cache_hits") or 0)
            dense_miss += int(prev_m.get("cumulative_dense_cache_misses") or 0)
            sparse_hits += int(prev_m.get("cumulative_sparse_cache_hits") or 0)
            sparse_miss += int(prev_m.get("cumulative_sparse_cache_misses") or 0)
            effective_upserted += int(prev_m.get("cumulative_chunks_upserted") or 0)
            effective_rss = max(effective_rss, float(prev_m.get("max_peak_rss_mib") or 0.0))
            if ing_summary.batches_executed == 0 and prev_m.get("cumulative_ingestion_wall_time_s"):
                effective_ingestion_s = float(prev_m["cumulative_ingestion_wall_time_s"])
            else:
                effective_ingestion_s = round(
                    float(prev_m.get("cumulative_ingestion_wall_time_s") or 0.0)
                    + ing_summary.wall_time_s,
                    4,
                )
            _save_json_atomic(
                metrics_path,
                {
                    "collection_name": collection_name,
                    "updated_at": _utc_now(),
                    "cumulative_ingestion_wall_time_s": effective_ingestion_s,
                    "cumulative_chunking_wall_time_s": round(chunking_s, 4),
                    "cumulative_indexing_wall_time_s": effective_indexing_s,
                    "cumulative_dense_cache_hits": dense_hits,
                    "cumulative_dense_cache_misses": dense_miss,
                    "cumulative_sparse_cache_hits": sparse_hits,
                    "cumulative_sparse_cache_misses": sparse_miss,
                    "cumulative_chunks_upserted": effective_upserted,
                    "max_peak_rss_mib": effective_rss,
                },
            )
        elif metrics_path.is_file():
            prev_m = json.loads(metrics_path.read_text(encoding="utf-8"))
            effective_indexing_s = float(
                prev_m.get("cumulative_indexing_wall_time_s") or indexing_s
            )
            effective_ingestion_s = float(
                prev_m.get("cumulative_ingestion_wall_time_s") or ing_summary.wall_time_s
            )
            dense_hits = int(prev_m.get("cumulative_dense_cache_hits") or 0)
            dense_miss = int(prev_m.get("cumulative_dense_cache_misses") or 0)
            sparse_hits = int(prev_m.get("cumulative_sparse_cache_hits") or 0)
            sparse_miss = int(prev_m.get("cumulative_sparse_cache_misses") or 0)
            effective_upserted = int(prev_m.get("cumulative_chunks_upserted") or 0)
            effective_rss = max(effective_rss, float(prev_m.get("max_peak_rss_mib") or 0.0))
        elif streaming_cp.get("completed_batches"):
            effective_indexing_s = round(
                sum(
                    float(b.get("elapsed_s") or 0.0)
                    for b in streaming_cp["completed_batches"].values()
                ),
                4,
            )

    idx_denom = max(effective_indexing_s, 1e-6)
    throughput = (
        round((effective_upserted or total_chunks) / idx_denom, 2)
        if (mode == "full" and total_chunks > 0)
        else 0.0
    )

    return CorpusPipelineReadinessRecord(
        corpus_key=corpus_key,
        corpus_id=corpus_id,
        pipeline_id=pipeline_cfg.pipeline_id,
        collection_name=collection_name,
        ingestion_profile=pipeline_cfg.ingestion_profile,
        chunking_strategy=pipeline_cfg.chunking.strategy,
        retrieval_mode=pipeline_cfg.retrieval.mode,
        mode=mode,
        artifact_key=ing_summary.artifact_key,
        artifact_dir=ing_summary.artifact_dir,
        expected_source_units=expected_source_units,
        observed_unique_doc_ids=len(unique_doc_ids),
        observed_unique_evidence_ids=len(unique_evidence_ids),
        persisted_documents_total=persisted_docs,
        parsed_non_empty_docs=parsed_non_empty,
        skipped_blank_docs=skipped_blank,
        failed_docs=failed_docs,
        evidence_preserved=(
            bool(ing_summary.evidence_check.get("verified")) and missing_ev_docs == 0
        ),
        missing_evidence_field_docs=missing_ev_docs,
        ingestion_batches_executed=ing_summary.batches_executed,
        ingestion_batches_skipped_resumed=ing_summary.batches_skipped_resumed,
        ingestion_wall_time_s=effective_ingestion_s,
        total_chunks=total_chunks,
        expected_unique_point_ids=expected_pts_count,
        chunk_id_collision_count=collisions,
        max_chunk_total_tokens=max_chunk_tokens,
        token_limit_respected=(max_chunk_tokens <= pipeline_cfg.embedding.max_input_tokens),
        indexing_batches_executed=idx_executed,
        indexing_batches_skipped_resumed=idx_skipped,
        chunks_upserted=effective_upserted,
        dense_cache_hits=dense_hits,
        dense_cache_misses=dense_miss,
        sparse_cache_hits=sparse_hits,
        sparse_cache_misses=sparse_miss,
        chunking_wall_time_s=round(effective_chunking_s, 4),
        indexing_wall_time_s=round(effective_indexing_s, 4),
        total_wall_time_s=round(total_wall_s, 4),
        throughput_chunks_per_sec=throughput,
        qdrant_points_count=qdrant_points,
        qdrant_indexed_vectors_count=qdrant_indexed,
        qdrant_collection_status=qdrant_status,
        completeness_ratio=completeness,
        is_complete=is_complete,
        peak_rss_mib=effective_rss,
    )


def _check_corpus_isolation(collections: list[str]) -> bool:
    disallowed = ("question_answers", "train.json", "held_out", "splits")
    return all(not any(tok in name.lower() for tok in disallowed) for name in collections)


def run_corpus_readiness(
    *,
    repo_root: Path,
    corpora: list[CorpusKey] | None = None,
    pipelines: list[Literal["v0", "v1"]] | None = None,
    mode: RunMode = "full",
    output_path: Path | str | None = None,
    qdrant_client: QdrantClient | None = None,
    skip_recovery_probe: bool = False,
) -> FullCorpusReadinessReport:
    """Execute full-corpus ingestion and V0/V1 indexing in strict corpus order."""
    resolved_root = repo_root.resolve()
    target_corpora = corpora or list(CORPUS_ORDER)
    # Enforce canonical execution order: watsonx -> techqa -> redbooks
    ordered_corpora = [c for c in CORPUS_ORDER if c in target_corpora]
    target_pipelines = pipelines or ["v0", "v1"]

    cfgs: dict[Literal["v0", "v1"], BaselinePipelineConfig] = {
        key: load_baseline_config(resolved_root / PIPELINE_CONFIGS[key])
        for key in target_pipelines
    }
    first_cfg = cfgs[target_pipelines[0]]
    client = qdrant_client or QdrantClient(
        url=first_cfg.qdrant.url, timeout=30.0, check_compatibility=False
    )

    # Verify dataset source isolation rules before starting.
    assert_corpus_source_allowed(
        resolved_root / ".cache/datasets/ibm_watsonx_docs_qa/corpus/train-00000-of-00001.parquet",
        corpus_id=CORPUS_IDS["watsonx"],
    )
    if (resolved_root / "corpus").is_dir():
        assert_corpus_source_allowed(resolved_root / "corpus", corpus_id=CORPUS_IDS["techqa"])

    expected_counts = _load_expected_source_counts(resolved_root)

    probe_result: RecoveryAndDuplicateProbeResult | None = None
    if mode == "full" and not skip_recovery_probe:
        probe_result = run_recovery_and_duplicate_probe(
            config=first_cfg, qdrant_client=client, repo_root=resolved_root
        )

    runs: list[CorpusPipelineReadinessRecord] = []
    for corpus_key in ordered_corpora:
        cid = CORPUS_IDS[corpus_key]
        exp_count = expected_counts[cid]
        for pipe_key in target_pipelines:
            rec = run_single_corpus_pipeline(
                repo_root=resolved_root,
                corpus_key=corpus_key,
                pipeline_cfg=cfgs[pipe_key],
                mode=mode,
                expected_source_units=exp_count,
                qdrant_client=client,
            )
            runs.append(rec)

    collections = sorted(c.name for c in client.get_collections().collections)
    insp_path = resolved_root / "reports/selective_ocr_inspection_v1.json"
    audit_path = resolved_root / "reports/pdf_text_audit.json"
    insp_ok = False
    if insp_path.is_file() and audit_path.is_file():
        insp_data = json.loads(insp_path.read_text(encoding="utf-8"))
        audit_hash = hashlib.sha256(audit_path.read_bytes()).hexdigest()
        insp_ok = insp_data.get("audit_report_sha256") == audit_hash

    report = FullCorpusReadinessReport(
        generated_at=_utc_now(),
        dataset_version=first_cfg.dataset_version,
        mode=mode,
        execution_order=[CORPUS_IDS[c] for c in ordered_corpora],
        held_out_excluded=_check_corpus_isolation(collections),
        qa_collections_absent=_check_corpus_isolation(collections),
        selective_ocr_inspection_verified=insp_ok,
        cost_usd=0.0,
        qdrant_storage_bytes=_measure_docker_qdrant_storage_bytes() if mode == "full" else None,
        peak_rss_mib=_peak_rss_mib(),
        all_runs_complete=bool(runs) and all(r.is_complete for r in runs),
        recovery_probe=probe_result,
        collections_present=collections,
        runs=runs,
    )

    if output_path is not None:
        out = (
            Path(output_path)
            if Path(output_path).is_absolute()
            else (resolved_root / output_path)
        )
        _save_json_atomic(out, report.model_dump())

    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run full-corpus ingestion and V0/V1 Qdrant indexing readiness pipeline."
    )
    parser.add_argument("--repo-root", default=".")
    parser.add_argument(
        "--corpus",
        choices=["watsonx", "techqa", "redbooks", "all"],
        default="all",
    )
    parser.add_argument(
        "--pipeline",
        choices=["v0", "v1", "both"],
        default="both",
    )
    parser.add_argument(
        "--mode",
        choices=["full", "ingest-and-count"],
        default="full",
    )
    parser.add_argument(
        "--output",
        default="reports/full_corpus_index_readiness.json",
    )
    parser.add_argument("--skip-recovery-probe", action="store_true")
    args = parser.parse_args(argv)

    corpora: list[CorpusKey] = (
        list(CORPUS_ORDER) if args.corpus == "all" else [args.corpus]
    )
    pipelines: list[Literal["v0", "v1"]] = (
        ["v0", "v1"] if args.pipeline == "both" else [args.pipeline]
    )
    report = run_corpus_readiness(
        repo_root=Path(args.repo_root),
        corpora=corpora,
        pipelines=pipelines,
        mode=args.mode,
        output_path=args.output,
        skip_recovery_probe=args.skip_recovery_probe,
    )
    print(
        json.dumps(
            {
                "mode": report.mode,
                "execution_order": report.execution_order,
                "all_runs_complete": report.all_runs_complete,
                "recovery_probe_passed": (
                    report.recovery_probe.passed if report.recovery_probe else None
                ),
                "runs": [
                    {
                        "corpus_id": r.corpus_id,
                        "pipeline_id": r.pipeline_id,
                        "total_chunks": r.total_chunks,
                        "qdrant_points_count": r.qdrant_points_count,
                        "is_complete": r.is_complete,
                        "total_wall_time_s": r.total_wall_time_s,
                    }
                    for r in report.runs
                ],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
