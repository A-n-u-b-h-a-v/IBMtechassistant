"""Unit tests for cluster-aware dataset splits, leakage audits, and corpus isolation."""

from pathlib import Path

from techassist.datasets.models import (
    DatasetManifest,
    DatasetRegistryManifest,
    LicenseProvenance,
    ValidationSummary,
)
from techassist.datasets.splits import (
    build_techqa_rag_eval_splits,
    build_watsonx_docs_qa_splits,
    verify_benchmark_isolation,
    verify_benchmark_specific_corpus_isolation,
)


def _sample_techqa_records() -> list[dict]:
    records = [
        {
            "id": "Q_EXACT_ANS",
            "question": "Can Datacap support Arabic language?",
            "answer": "Yes.",
            "is_impossible": False,
            "contexts": [{"filename": "doc_dup_a.txt", "text": "same content"}],
        },
        {
            "id": "Q_EXACT_IMP",
            "question": "Can Datacap support Arabic language?!",
            "answer": "",
            "is_impossible": True,
            "contexts": [],
        },
        {
            "id": "Q_NEAR_1",
            "question": (
                "Help with action required for IBM Integration Bus v9 WMB v8 hypervisor edition "
                "security update bulletin"
            ),
            "answer": "Apply fixpack.",
            "is_impossible": False,
            "contexts": [{"filename": "doc_dup_b.txt", "text": "same content"}],
        },
        {
            "id": "Q_NEAR_2",
            "question": (
                "Help with action required for IBM Integration Bus v9 WMB v8 hypervisor editions "
                "security update bulletin"
            ),
            "answer": "Apply fixpack.",
            "is_impossible": False,
            "contexts": [{"filename": "doc_other.txt", "text": "other"}],
        },
    ]
    for i in range(20):
        records.append(
            {
                "id": f"Q_{i:03d}",
                "question": f"How do I configure WebSphere pool number {i}?",
                "answer": f"Set pool size {i}.",
                "is_impossible": i % 3 == 0,
                "contexts": (
                    []
                    if i % 3 == 0
                    else [{"filename": f"doc_{i}.txt", "text": f"body {i}"}]
                ),
            }
        )
    return records


def _dummy_registry() -> DatasetRegistryManifest:
    return DatasetRegistryManifest(
        manifest_version="v1.1",
        generated_at="2026-12-05T00:00:00Z",
        config_path="configs/datasets.v1.1.yaml",
        config_sha256="a" * 64,
        datasets=[
            DatasetManifest(
                dataset_id="nvidia_techqa_rag_eval",
                dataset_version="v1.1",
                role="knowledge_and_qa",
                status="acquired",
                source_url="https://example.com",
                license_provenance=LicenseProvenance(
                    dataset_license="Apache-2.0",
                    source_redistribution_status="apache-2.0_verify_ibm_attribution",
                    redistribution_notes="note",
                ),
                validation=ValidationSummary(
                    record_count=10,
                    malformed_count=0,
                    duplicate_id_count=0,
                    duplicate_content_count=0,
                ),
            )
        ],
        benchmark_suites=["techqa_rag_eval_v1.1"],
        isolation_checks={"benchmark_qa_excluded_from_knowledge_index": True},
    )


def test_techqa_cluster_splits_prevent_duplicate_and_doc_hash_leakage() -> None:
    records = _sample_techqa_records()
    # doc_dup_a.txt and doc_dup_b.txt share the exact same SHA-256 content hash.
    file_hashes = {
        "doc_dup_a.txt": "h" * 64,
        "doc_dup_b.txt": "h" * 64,
        "doc_other.txt": "o" * 64,
        **{f"doc_{i}.txt": f"{i:064x}" for i in range(20)},
    }
    s1 = build_techqa_rag_eval_splits(records, corpus_file_hashes=file_hashes, seed=42)
    s2 = build_techqa_rag_eval_splits(records, corpus_file_hashes=file_hashes, seed=42)

    assert s1.split_sha256 == s2.split_sha256
    assert s1.overlap_count == 0
    assert s1.counts["total"] == len(records)
    assert s1.leakage_audit["cross_split_exact_question_overlap"] == 0
    assert s1.leakage_audit["cross_split_normalized_question_overlap"] == 0
    assert s1.leakage_audit["cross_split_near_duplicate_pairs"] == 0
    assert s1.leakage_audit["cross_split_doc_content_hash_overlap"] == 0

    # Q_EXACT_ANS, Q_EXACT_IMP, Q_NEAR_1, Q_NEAR_2 form one connected cluster via text + doc hash.
    for bucket in (s1.dev_ids, s1.validation_ids, s1.held_out_ids):
        if "Q_EXACT_ANS" in bucket:
            assert {"Q_EXACT_ANS", "Q_EXACT_IMP", "Q_NEAR_1", "Q_NEAR_2"}.issubset(set(bucket))


def test_watsonx_splits_lock_official_test_and_group_dev_val_by_doc_hash() -> None:
    train_rows = [
        {"question_id": f"train_{i}", "question": f"Distinct question {i}?", "correct_answer_document_ids": f"doc_{i // 2}"}
        for i in range(12)
    ]
    test_rows = [
        {"question_id": f"test_{i}", "question": f"Test question {i}?", "correct_answer_document_ids": f"test_doc_{i}"}
        for i in range(6)
    ]
    doc_hashes = {
        **{f"doc_{i}": f"{i:064x}" for i in range(6)},
        **{f"test_doc_{i}": f"t{i:063x}" for i in range(6)},
    }

    split = build_watsonx_docs_qa_splits(train_rows, test_rows, corpus_doc_hashes=doc_hashes, seed=42)
    assert split.held_out_ids == sorted(f"test_{i}" for i in range(6))
    assert split.overlap_count == 0
    assert split.leakage_audit["dev_val_doc_content_hash_overlap"] == 0
    assert split.leakage_audit["cross_split_near_duplicate_pairs"] == 0


def test_isolation_catches_tampered_hash_qa_leakage_and_cross_corpus_mixing() -> None:
    registry = _dummy_registry()
    split = build_techqa_rag_eval_splits(_sample_techqa_records(), seed=42)

    assert (
        verify_benchmark_isolation(
            registry, [split], [Path("corpus/swg1.txt"), Path("guide.pdf")]
        )
        == []
    )

    leaked = verify_benchmark_isolation(
        registry,
        [split],
        [Path(".cache/datasets/nvidia_techqa_rag_eval/train.json")],
    )
    assert any("leaked into knowledge corpus" in msg for msg in leaked)

    tampered = split.model_copy(update={"split_sha256": "0" * 64})
    tamper_errs = verify_benchmark_isolation(registry, [tampered], [Path("corpus/swg1.txt")])
    assert any("split_sha256 mismatch" in msg for msg in tamper_errs)

    cross_errs = verify_benchmark_specific_corpus_isolation(
        {
            "corpus_a": [Path("corpus/shared.txt")],
            "corpus_b": [Path("corpus/shared.txt")],
        }
    )
    assert any("Cross-corpus contamination" in msg for msg in cross_errs)
