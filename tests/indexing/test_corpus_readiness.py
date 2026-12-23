"""Unit tests for streaming corpus readiness runner, recovery probe, and read-only verifier."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from langchain_core.documents import Document
from qdrant_client import QdrantClient

from techassist.indexing.embeddings import CachedBM25SparseEmbeddings, CachedFastEmbedEmbeddings
from techassist.indexing.run_corpus_readiness import (
    FullCorpusReadinessReport,
    run_recovery_and_duplicate_probe,
    run_single_corpus_pipeline,
    stream_persisted_document_batches,
)
from techassist.indexing.verify_corpus_readiness import verify_readiness_artifacts
from techassist.ingestion.ocr_inspection import SelectiveOCRInspectionReport
from techassist.rag.pipeline import load_baseline_config


class _FakeDenseBackend:
    def __init__(self, dim: int = 384) -> None:
        self.dim = dim

    def embed(self, texts: list[str], batch_size: int = 32) -> list[np.ndarray]:
        out: list[np.ndarray] = []
        for t in texts:
            seed = int(hashlib.sha256(t.encode("utf-8")).hexdigest()[:8], 16)
            vec = np.random.default_rng(seed).normal(size=self.dim).astype(np.float32)
            vec /= np.linalg.norm(vec)
            out.append(vec)
        return out


class _FakeSparseBackend:
    def embed(self, texts: list[str], batch_size: int = 64) -> list[SimpleNamespace]:
        out = []
        for t in texts:
            tokens = sorted({abs(hash(w)) % 10000 for w in t.lower().split() if w}) or [1]
            out.append(
                SimpleNamespace(
                    indices=np.array(tokens, dtype=np.int64),
                    values=np.ones(len(tokens), dtype=np.float32),
                )
            )
        return out


def _patch_fake_embeddings():
    return (
        patch.object(CachedFastEmbedEmbeddings, "_get_model", return_value=_FakeDenseBackend()),
        patch.object(CachedBM25SparseEmbeddings, "_get_model", return_value=_FakeSparseBackend()),
    )


def test_stream_persisted_document_batches_bounds_batch_size(tmp_path: Path) -> None:
    art_dir = tmp_path / "artifact"
    art_dir.mkdir(parents=True)
    rows = [
        {"batch_id": f"b{i}", "page_content": f"doc content {i}", "metadata": {"doc_id": f"d{i}"}}
        for i in range(5)
    ]
    (art_dir / "documents.jsonl").write_text(
        "\n".join(json.dumps(r) for r in rows) + "\n",
        encoding="utf-8",
    )

    batches = list(stream_persisted_document_batches(art_dir, batch_docs=2))
    assert [len(b) for b in batches] == [2, 2, 1]
    assert isinstance(batches[0][0], Document)
    assert batches[2][0].metadata["doc_id"] == "d4"


def test_recovery_and_duplicate_probe_with_memory_qdrant(tmp_path: Path) -> None:
    cfg = load_baseline_config("configs/v1_baseline.yaml").model_copy(
        update={
            "embedding": load_baseline_config("configs/v1_baseline.yaml").embedding.model_copy(
                update={"cache_dir": str(tmp_path / "emb_cache")}
            ),
            "qdrant": load_baseline_config("configs/v1_baseline.yaml").qdrant.model_copy(
                update={"checkpoint_root": str(tmp_path / "idx_cp")}
            ),
        }
    )
    client = QdrantClient(":memory:")
    p1, p2 = _patch_fake_embeddings()
    with p1, p2:
        res = run_recovery_and_duplicate_probe(
            config=cfg,
            qdrant_client=client,
            repo_root=tmp_path,
        )
    assert res.passed is True
    assert res.interrupted_as_expected is True
    assert res.points_after_interruption == 1
    assert res.points_after_resume == 2
    assert res.points_after_idempotent_rerun == 2
    assert not client.collection_exists(res.probe_collection_name)


def test_streaming_single_corpus_pipeline_is_complete_and_idempotent(tmp_path: Path) -> None:
    repo = tmp_path
    (repo / "configs").mkdir(parents=True)
    (repo / "corpus").mkdir(parents=True)
    for rel in ("configs/datasets.v1.1.yaml", "configs/ingestion.v1.yaml", "configs/v1_baseline.yaml"):
        src = Path(rel)
        (repo / rel).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")

    # Small synthetic TechQA corpus (3 text files)
    for i in range(3):
        (repo / "corpus" / f"swg2000{i}").write_text(
            f"PROBLEM SUMMARY\nIBM WebSphere node_{i} JVM tuning steps.",
            encoding="utf-8",
        )

    cfg = load_baseline_config(repo / "configs/v1_baseline.yaml")
    client = QdrantClient(":memory:")
    p1, p2 = _patch_fake_embeddings()
    with p1, p2:
        first = run_single_corpus_pipeline(
            repo_root=repo,
            corpus_key="techqa",
            pipeline_cfg=cfg,
            mode="full",
            expected_source_units=3,
            qdrant_client=client,
            streaming_doc_batch_size=2,
        )
        second = run_single_corpus_pipeline(
            repo_root=repo,
            corpus_key="techqa",
            pipeline_cfg=cfg,
            mode="full",
            expected_source_units=3,
            qdrant_client=client,
            streaming_doc_batch_size=2,
        )

    assert first.is_complete is True
    assert first.observed_unique_doc_ids == 3
    assert first.qdrant_points_count == first.expected_unique_point_ids
    assert first.max_chunk_total_tokens <= 512
    assert first.dense_cache_misses == first.total_chunks
    assert second.qdrant_points_count == first.qdrant_points_count
    assert second.indexing_batches_skipped_resumed >= 1
    assert second.indexing_batches_executed == 0
    assert second.indexing_wall_time_s == first.indexing_wall_time_s
    assert second.dense_cache_misses == first.dense_cache_misses


def test_sort_by_length_embeddings_preserves_order_and_equivalence(tmp_path: Path) -> None:
    from techassist.chunking.tokenizer import EmbeddingTokenizer
    from techassist.indexing.embeddings import SQLiteEmbeddingCache

    tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
    texts = [
        "Long WebSphere configuration troubleshooting paragraph with extra details about JVM heap size and GC tuning.",
        "Short text.",
        "Medium IBM DB2 bufferpool hit ratio monitoring command and SQL example.",
    ]
    with patch.object(CachedFastEmbedEmbeddings, "_get_model", return_value=_FakeDenseBackend()):
        unsorted = CachedFastEmbedEmbeddings(
            cache=SQLiteEmbeddingCache(tmp_path / "u.sqlite"),
            sort_by_length=False,
            tokenizer=tok,
        )
        sorted_emb = CachedFastEmbedEmbeddings(
            cache=SQLiteEmbeddingCache(tmp_path / "s.sqlite"),
            sort_by_length=True,
            tokenizer=tok,
        )
        v_unsorted = unsorted.embed_documents(texts)
        v_sorted = sorted_emb.embed_documents(texts)

    assert len(v_sorted) == len(texts)
    for a, b in zip(v_unsorted, v_sorted, strict=True):
        assert np.allclose(a, b, atol=1e-6)


def test_verify_readiness_artifacts_accepts_valid_and_rejects_defects(tmp_path: Path) -> None:
    (tmp_path / "reports").mkdir(parents=True)
    audit_file = tmp_path / "reports" / "pdf_text_audit.json"
    audit_file.write_text('{"dummy": true}', encoding="utf-8")
    audit_sha = hashlib.sha256(audit_file.read_bytes()).hexdigest()

    insp = SelectiveOCRInspectionReport(
        generated_at="2026-12-06T00:00:00Z",
        audit_report_path="reports/pdf_text_audit.json",
        audit_report_sha256=audit_sha,
        total_candidates_inspected=17,
        preserved_native_count=16,
        selective_ocr_enabled_count=1,
    )
    insp_file = tmp_path / "reports" / "selective_ocr_inspection_v1.json"
    insp_file.write_text(json.dumps(insp.model_dump()), encoding="utf-8")

    expected_corpora = [
        ("watsonx", "ibm_watsonx_docs_qa_corpus"),
        ("techqa", "nvidia_techqa_rag_eval_corpus"),
        ("redbooks", "ibm_redbooks_pdfs"),
    ]
    runs = []
    for ckey, cid in expected_corpora:
        for pid in ("v0_naive", "v1_baseline"):
            runs.append(
                {
                    "corpus_key": ckey,
                    "corpus_id": cid,
                    "pipeline_id": pid,
                    "collection_name": f"{pid}__{cid}__v1_1__deadbeef",
                    "ingestion_profile": "v0_control" if pid == "v0_naive" else "v1_baseline",
                    "chunking_strategy": "fixed_token" if pid == "v0_naive" else "boundary_aware",
                    "retrieval_mode": "dense" if pid == "v0_naive" else "hybrid_rrf",
                    "mode": "full",
                    "artifact_key": "abc",
                    "artifact_dir": ".cache/ingestion/x",
                    "expected_source_units": 10,
                    "observed_unique_doc_ids": 10,
                    "observed_unique_evidence_ids": 10,
                    "persisted_documents_total": 10,
                    "parsed_non_empty_docs": 10,
                    "skipped_blank_docs": 0,
                    "failed_docs": 0,
                    "evidence_preserved": True,
                    "missing_evidence_field_docs": 0,
                    "ingestion_batches_executed": 1,
                    "ingestion_batches_skipped_resumed": 0,
                    "ingestion_wall_time_s": 0.1,
                    "total_chunks": 20,
                    "expected_unique_point_ids": 20,
                    "chunk_id_collision_count": 0,
                    "max_chunk_total_tokens": 450,
                    "token_limit_respected": True,
                    "indexing_batches_executed": 1,
                    "indexing_batches_skipped_resumed": 0,
                    "chunks_upserted": 20,
                    "dense_cache_hits": 0,
                    "dense_cache_misses": 20,
                    "sparse_cache_hits": 0,
                    "sparse_cache_misses": 20 if pid == "v1_baseline" else 0,
                    "chunking_wall_time_s": 0.05,
                    "indexing_wall_time_s": 1.0,
                    "total_wall_time_s": 1.2,
                    "throughput_chunks_per_sec": 20.0,
                    "qdrant_points_count": 20,
                    "qdrant_indexed_vectors_count": 20,
                    "qdrant_collection_status": "green",
                    "completeness_ratio": 1.0,
                    "is_complete": True,
                    "peak_rss_mib": 120.0,
                }
            )

    rep = FullCorpusReadinessReport.model_validate(
        {
            "generated_at": "2026-12-06T00:00:00Z",
            "dataset_version": "v1.1",
            "mode": "full",
            "execution_order": [cid for _, cid in expected_corpora],
            "held_out_excluded": True,
            "qa_collections_absent": True,
            "selective_ocr_inspection_verified": True,
            "cost_usd": 0.0,
            "qdrant_storage_bytes": 4096,
            "peak_rss_mib": 120.0,
            "all_runs_complete": True,
            "recovery_probe": {
                "probe_collection_name": "techassist_probe__recovery__1234",
                "interrupted_as_expected": True,
                "points_after_interruption": 1,
                "resumed_batches_skipped": 1,
                "resumed_batches_executed": 1,
                "points_after_resume": 2,
                "points_after_idempotent_rerun": 2,
                "passed": True,
            },
            "collections_present": [r["collection_name"] for r in runs],
            "runs": runs,
        }
    )
    rep_file = tmp_path / "reports" / "full_corpus_index_readiness.json"
    rep_file.write_text(json.dumps(rep.model_dump()), encoding="utf-8")

    ok, errs = verify_readiness_artifacts(repo_root=tmp_path)
    assert ok is True
    assert errs == []

    # Incomplete point count should fail closed.
    bad_data = rep.model_dump()
    bad_data["runs"][0]["qdrant_points_count"] = 19
    rep_file.write_text(json.dumps(bad_data), encoding="utf-8")
    ok_bad, errs_bad = verify_readiness_artifacts(repo_root=tmp_path)
    assert ok_bad is False
    assert any("Incomplete Qdrant points" in e for e in errs_bad)
