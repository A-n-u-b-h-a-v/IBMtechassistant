"""Read-only integration tests against frozen v1.1 dataset manifests, splits, and reports."""

import os
from pathlib import Path

from techassist.datasets.models import BenchmarkSplitManifest, DatasetRegistryManifest
from techassist.datasets.verify import REQUIRED_DATASET_IDS, verify_manifests

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def test_verify_manifests_passes_on_active_v1_1_and_preserves_v1() -> None:
    manifests_dir = REPO_ROOT / "data" / "manifests"
    assert (manifests_dir / "ACTIVE_VERSION").read_text(encoding="utf-8").strip() == "v1.1"
    assert (manifests_dir / "v1" / "registry.json").is_file()

    errors = verify_manifests(manifests_dir, repo_root=REPO_ROOT)
    assert errors == [], f"Unexpected manifest verification errors: {errors}"


def test_registry_covers_all_datasets_licenses_and_corpus_isolation() -> None:
    registry_path = REPO_ROOT / "data" / "manifests" / "v1.1" / "registry.json"
    registry = DatasetRegistryManifest.model_validate_json(
        registry_path.read_text(encoding="utf-8")
    )

    assert registry.manifest_version == "v1.1"
    assert registry.supersedes_version == "v1"
    assert registry.corpus_isolation.get("disjoint_corpora_enforced") is True

    by_id = {ds.dataset_id: ds for ds in registry.datasets}
    assert set(by_id.keys()) == REQUIRED_DATASET_IDS

    for ds in registry.datasets:
        assert ds.license_provenance.dataset_license
        assert ds.license_provenance.source_redistribution_status

    nvidia = by_id["nvidia_techqa_rag_eval"]
    assert nvidia.validation.overlap_findings["corpus_file_count"] == 28481
    assert nvidia.validation.overlap_findings["qa_record_count"] == 910
    assert nvidia.validation.evidence_mapping["missing_referenced_filenames_count"] == 0

    watsonx = by_id["ibm_watsonx_docs_qa"]
    assert watsonx.status == "acquired"
    assert watsonx.validation.overlap_findings["corpus_doc_count"] == 1144
    assert watsonx.validation.overlap_findings["qa_train_count"] == 45
    assert watsonx.validation.overlap_findings["qa_test_count"] == 30
    assert watsonx.validation.evidence_mapping["missing_doc_ids"] == []

    tm = by_id["techmanualqa_350_700"]
    assert tm.status == "partial_missing_source_docs"
    assert tm.validation.overlap_findings["subset_350_in_700"] is True
    assert tm.validation.evidence_mapping["source_pdfs_present_locally"] == 0

    full_tq = by_id["ibm_techqa_full_optional"]
    assert full_tq.status == "deferred_optional"


def test_frozen_v1_1_splits_have_zero_cross_split_leakage() -> None:
    splits_dir = REPO_ROOT / "data" / "manifests" / "v1.1" / "splits"

    tq = BenchmarkSplitManifest.model_validate_json(
        (splits_dir / "techqa_rag_eval_v1.1.json").read_text(encoding="utf-8")
    )
    assert tq.overlap_count == 0
    assert tq.held_out_locked is True
    assert tq.excluded_from_knowledge_index is True
    assert tq.leakage_audit["cross_split_exact_question_overlap"] == 0
    assert tq.leakage_audit["cross_split_normalized_question_overlap"] == 0
    assert tq.leakage_audit["cross_split_near_duplicate_pairs"] == 0
    assert tq.leakage_audit["cross_split_doc_content_hash_overlap"] == 0

    wx = BenchmarkSplitManifest.model_validate_json(
        (splits_dir / "watsonx_docs_qa_v1.1.json").read_text(encoding="utf-8")
    )
    assert wx.overlap_count == 0
    assert wx.held_out_locked is True
    assert wx.excluded_from_knowledge_index is True
    assert wx.leakage_audit["cross_split_exact_question_overlap"] == 0
    assert wx.leakage_audit["cross_split_normalized_question_overlap"] == 0
    assert wx.leakage_audit["cross_split_near_duplicate_pairs"] == 0
    assert wx.leakage_audit["dev_val_doc_content_hash_overlap"] == 0


def test_no_secret_values_appear_in_manifests_or_reports() -> None:
    env_secrets = [
        val.strip()
        for key in ("HF_TOKEN", "FREELLMAPI_API_KEY")
        if (val := os.environ.get(key)) and len(val.strip()) >= 8
    ]

    for artifact in [
        REPO_ROOT / "data" / "manifests" / "v1.1" / "registry.json",
        REPO_ROOT / "reports" / "dataset_validation_v1.1.json",
        REPO_ROOT / "configs" / "datasets.v1.1.yaml",
    ]:
        text = artifact.read_text(encoding="utf-8")
        assert "Bearer " not in text
        for secret in env_secrets:
            assert secret not in text
