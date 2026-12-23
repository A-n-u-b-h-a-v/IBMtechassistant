"""Build frozen dataset config, manifests, checksum index, splits, and validation report."""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
from pathlib import Path

import pyarrow.parquet as pq
import yaml

from techassist.config import get_settings
from techassist.datasets.acquire import acquire_hf_datasets
from techassist.datasets.models import DatasetRegistryManifest
from techassist.datasets.splits import (
    build_techqa_rag_eval_splits,
    build_watsonx_docs_qa_splits,
    verify_benchmark_isolation,
)
from techassist.datasets.validate import (
    compute_corpus_tree_digest,
    sha256_bytes,
    sha256_file,
    validate_ibm_redbooks_pdfs,
    validate_ibm_techqa_full_optional,
    validate_ibm_watsonx_docs_qa,
    validate_nvidia_techqa_rag_eval,
    validate_techmanualqa,
)


def build_all_manifests(
    repo_root: Path | None = None,
    acquire: bool = True,
    dataset_version: str = "v1.1",
) -> DatasetRegistryManifest:
    """Acquire external datasets (if missing), validate, and write versioned artifacts."""
    root = (repo_root or Path.cwd()).resolve()
    cfg = get_settings()
    cache_dir = root / cfg.datasets_cache_dir
    manifests_root = root / cfg.manifests_dir
    manifests_ver = manifests_root / dataset_version
    splits_dir = manifests_ver / "splits"
    configs_dir = root / "configs"
    reports_dir = root / "reports"

    manifests_ver.mkdir(parents=True, exist_ok=True)
    splits_dir.mkdir(parents=True, exist_ok=True)
    configs_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    if acquire:
        acquire_hf_datasets(cache_dir=cache_dir, settings=cfg)

    nvidia_manifest, nvidia_qa_rows, _ = validate_nvidia_techqa_rag_eval(
        root, cache_dir, dataset_version=dataset_version
    )
    redbooks_manifest = validate_ibm_redbooks_pdfs(root, dataset_version=dataset_version)
    watsonx_manifest, wx_train_rows, wx_test_rows = validate_ibm_watsonx_docs_qa(
        root, cache_dir, dataset_version=dataset_version
    )
    techmanual_manifest = validate_techmanualqa(root, dataset_version=dataset_version)
    techqa_full_manifest = validate_ibm_techqa_full_optional(dataset_version=dataset_version)

    # Write deterministic corpus checksum index for all files in corpus/.
    _, corpus_entries = compute_corpus_tree_digest(root / "corpus")
    corpus_tsv = manifests_ver / "corpus_checksums.tsv"
    corpus_tsv.write_text(
        "".join(f"{name}\t{size}\t{digest}\n" for name, size, digest in corpus_entries),
        encoding="utf-8",
    )
    corpus_file_hashes = {name: digest for name, _, digest in corpus_entries}

    wx_corpus_pq = cache_dir / "ibm_watsonx_docs_qa/corpus/train-00000-of-00001.parquet"
    wx_corpus_rows = pq.read_table(wx_corpus_pq).to_pylist()
    wx_doc_hashes = {
        str(r["doc_id"]).strip(): sha256_bytes(str(r.get("document") or "").encode("utf-8"))
        for r in wx_corpus_rows
        if str(r.get("doc_id") or "").strip()
    }

    supersedes = "v1" if dataset_version == "v1.1" else None
    techqa_split = build_techqa_rag_eval_splits(
        nvidia_qa_rows,
        corpus_file_hashes=corpus_file_hashes,
        dataset_version=dataset_version,
        seed=42,
        supersedes_version=supersedes,
    )
    watsonx_split = build_watsonx_docs_qa_splits(
        wx_train_rows,
        wx_test_rows,
        corpus_doc_hashes=wx_doc_hashes,
        dataset_version=dataset_version,
        seed=42,
        supersedes_version=supersedes,
    )

    for split_obj in (techqa_split, watsonx_split):
        if split_obj.leakage_audit["cross_split_exact_question_overlap"] != 0:
            raise ValueError(f"{split_obj.suite_id}: exact question overlap across splits")
        if split_obj.leakage_audit["cross_split_normalized_question_overlap"] != 0:
            raise ValueError(f"{split_obj.suite_id}: normalized question overlap across splits")
        if split_obj.leakage_audit["cross_split_near_duplicate_pairs"] != 0:
            raise ValueError(f"{split_obj.suite_id}: near-duplicate question overlap across splits")
        if split_obj.leakage_audit["dev_val_doc_content_hash_overlap"] != 0:
            raise ValueError(f"{split_obj.suite_id}: dev/val document content overlap")

    if techqa_split.leakage_audit["cross_split_doc_content_hash_overlap"] != 0:
        raise ValueError("techqa_rag_eval: doc content hash crossed splits")

    techqa_split_rel = f"data/manifests/{dataset_version}/splits/{techqa_split.suite_id}.json"
    watsonx_split_rel = f"data/manifests/{dataset_version}/splits/{watsonx_split.suite_id}.json"
    (root / techqa_split_rel).write_text(
        techqa_split.model_dump_json(indent=2) + "\n", encoding="utf-8"
    )
    (root / watsonx_split_rel).write_text(
        watsonx_split.model_dump_json(indent=2) + "\n", encoding="utf-8"
    )

    config_rel = f"configs/datasets.{dataset_version}.yaml"
    config_path = root / config_rel
    config_payload = {
        "dataset_version": dataset_version,
        "supersedes_version": supersedes,
        "split_seed": 42,
        "corpus_checksums_file": f"data/manifests/{dataset_version}/corpus_checksums.tsv",
        "knowledge_corpora": [
            {
                "id": "nvidia_techqa_rag_eval_corpus",
                "dataset_id": "nvidia_techqa_rag_eval",
                "source_dir": "corpus",
                "isolated_for_suite": techqa_split.suite_id,
            },
            {
                "id": "ibm_redbooks_pdfs",
                "dataset_id": "ibm_redbooks_pdfs",
                "source_glob": "*.pdf",
                "isolated_for_suite": "proposed_redbooks_eval_v1",
            },
            {
                "id": "ibm_watsonx_docs_qa_corpus",
                "dataset_id": "ibm_watsonx_docs_qa",
                "source_parquet": ".cache/datasets/ibm_watsonx_docs_qa/corpus/train-00000-of-00001.parquet",
                "isolated_for_suite": watsonx_split.suite_id,
            },
        ],
        "benchmark_suites": {
            techqa_split.suite_id: {
                "manifest": techqa_split_rel,
                "knowledge_corpus_id": "nvidia_techqa_rag_eval_corpus",
                "held_out_locked": True,
                "excluded_from_knowledge_index": True,
            },
            watsonx_split.suite_id: {
                "manifest": watsonx_split_rel,
                "knowledge_corpus_id": "ibm_watsonx_docs_qa_corpus",
                "held_out_locked": True,
                "excluded_from_knowledge_index": True,
            },
        },
        "excluded_or_deferred": [
            {
                "dataset_id": "techmanualqa_350_700",
                "reason": "Source consumer product manual PDFs absent; 350 is strict subset of 700.",
            },
            {
                "dataset_id": "ibm_techqa_full_optional",
                "reason": "Deferred optional scalability dataset per SPEC.md.",
            },
        ],
    }
    config_path.write_text(yaml.safe_dump(config_payload, sort_keys=False), encoding="utf-8")
    config_sha = sha256_file(config_path)

    techqa_corpus_files = [p for p in sorted((root / "corpus").iterdir()) if p.is_file()]
    redbook_files = sorted(root.glob("*.pdf"))
    watsonx_corpus_files = [wx_corpus_pq]
    suite_corpus_map = {
        "nvidia_techqa_rag_eval_corpus": techqa_corpus_files,
        "ibm_redbooks_pdfs": redbook_files,
        "ibm_watsonx_docs_qa_corpus": watsonx_corpus_files,
    }
    knowledge_files = [*techqa_corpus_files, *redbook_files, *watsonx_corpus_files]

    change_reason = (
        "Corrected v1 cross-split exact/near-duplicate question leakage in techqa_rag_eval "
        "and dev/validation document overlap in watsonx_docs_qa via Union-Find clustering over "
        "normalized/near-duplicate questions and document content SHA-256 hashes; preserved v1 immutable."
        if supersedes
        else None
    )

    registry = DatasetRegistryManifest(
        manifest_version=dataset_version,
        supersedes_version=supersedes,
        version_change_reason=change_reason,
        generated_at=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        config_path=config_rel,
        config_sha256=config_sha,
        datasets=[
            nvidia_manifest,
            redbooks_manifest,
            watsonx_manifest,
            techmanual_manifest,
            techqa_full_manifest,
        ],
        benchmark_suites=[techqa_split.suite_id, watsonx_split.suite_id],
        isolation_checks={
            "benchmark_qa_excluded_from_knowledge_index": True,
            "held_out_splits_locked": True,
            "knowledge_file_count_checked": len(knowledge_files),
            "corpus_checksums_path": f"data/manifests/{dataset_version}/corpus_checksums.tsv",
            "corpus_checksums_sha256": sha256_file(corpus_tsv),
        },
        corpus_isolation={
            "disjoint_corpora_enforced": True,
            "corpora_file_counts": {k: len(v) for k, v in suite_corpus_map.items()},
            "suite_to_corpus_binding": {
                techqa_split.suite_id: "nvidia_techqa_rag_eval_corpus",
                watsonx_split.suite_id: "ibm_watsonx_docs_qa_corpus",
                "proposed_redbooks_eval_v1": "ibm_redbooks_pdfs",
            },
        },
    )

    violations = verify_benchmark_isolation(
        registry,
        [techqa_split, watsonx_split],
        knowledge_files,
        suite_corpus_map=suite_corpus_map,
    )
    if violations:
        raise ValueError(f"Isolation verification failed: {violations}")

    registry_json = registry.model_dump_json(indent=2) + "\n"
    (manifests_ver / "registry.json").write_text(registry_json, encoding="utf-8")
    (manifests_root / "ACTIVE_VERSION").write_text(f"{dataset_version}\n", encoding="utf-8")
    (reports_dir / f"dataset_validation_{dataset_version}.json").write_text(
        registry_json, encoding="utf-8"
    )
    return registry


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build frozen versioned dataset manifests.")
    parser.add_argument("--no-acquire", action="store_true", help="Skip HF network download.")
    parser.add_argument("--version", default="v1.1", help="Target manifest version (default: v1.1).")
    args = parser.parse_args(argv)
    reg = build_all_manifests(acquire=not args.no_acquire, dataset_version=args.version)
    print(
        f"Built manifests {reg.manifest_version} for {len(reg.datasets)} datasets "
        f"and {len(reg.benchmark_suites)} suites."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
