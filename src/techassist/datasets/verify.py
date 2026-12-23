"""Read-only verification CLI for dataset manifests, checksums, splits, and leakage isolation."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pyarrow.parquet as pq

from techassist.datasets.models import BenchmarkSplitManifest, DatasetRegistryManifest
from techassist.datasets.splits import (
    _techqa_doc_keys,
    _watsonx_doc_keys,
    audit_split_leakage,
    verify_benchmark_isolation,
)
from techassist.datasets.validate import sha256_bytes, sha256_file

REQUIRED_DATASET_IDS = {
    "nvidia_techqa_rag_eval",
    "ibm_redbooks_pdfs",
    "ibm_watsonx_docs_qa",
    "techmanualqa_350_700",
    "ibm_techqa_full_optional",
}


def _resolve_active_version(manifests_dir: Path, explicit_version: str | None) -> str:
    if explicit_version:
        return explicit_version
    active_file = manifests_dir / "ACTIVE_VERSION"
    if active_file.is_file():
        return active_file.read_text(encoding="utf-8").strip()
    return "v1.1"


def verify_manifests(
    manifests_root: Path,
    repo_root: Path | None = None,
    version: str | None = None,
) -> list[str]:
    """Verify dataset manifests, checksums, live split leakage, and corpus isolation.

    Strictly read-only; returns a list of error strings (empty means valid).
    """
    root = (repo_root or Path.cwd()).resolve()
    resolved_manifests = manifests_root if manifests_root.is_absolute() else root / manifests_root
    active_ver = _resolve_active_version(resolved_manifests, version)
    ver_dir = resolved_manifests / active_ver
    registry_path = ver_dir / "registry.json"
    if not registry_path.is_file():
        return [f"Missing registry manifest: {registry_path}"]

    errors: list[str] = []
    registry = DatasetRegistryManifest.model_validate_json(
        registry_path.read_text(encoding="utf-8")
    )

    if registry.supersedes_version:
        sup_reg = resolved_manifests / registry.supersedes_version / "registry.json"
        if not sup_reg.is_file():
            errors.append(f"Superseded registry missing: {sup_reg}")

    config_path = root / registry.config_path
    if not config_path.is_file():
        errors.append(f"Missing dataset config: {config_path}")
    elif sha256_file(config_path) != registry.config_sha256:
        errors.append(f"Config SHA-256 mismatch for {registry.config_path}")

    found_ids = {ds.dataset_id for ds in registry.datasets}
    missing_ids = sorted(REQUIRED_DATASET_IDS - found_ids)
    if missing_ids:
        errors.append(f"Missing investigation-set dataset IDs: {missing_ids}")

    for ds in registry.datasets:
        if not ds.license_provenance.dataset_license.strip():
            errors.append(f"{ds.dataset_id}: empty dataset_license")
        if not ds.license_provenance.source_redistribution_status.strip():
            errors.append(f"{ds.dataset_id}: empty source_redistribution_status")
        for frec in ds.files:
            fpath = root / frec.path
            if not fpath.is_file():
                errors.append(f"{ds.dataset_id}: missing file {frec.path}")
                continue
            if fpath.stat().st_size != frec.size_bytes:
                errors.append(f"{ds.dataset_id}: size mismatch for {frec.path}")
            if sha256_file(fpath) != frec.sha256:
                errors.append(f"{ds.dataset_id}: sha256 mismatch for {frec.path}")

    corpus_file_hashes: dict[str, str] = {}
    corpus_tsv_rel = registry.isolation_checks.get("corpus_checksums_path")
    corpus_tsv_sha = registry.isolation_checks.get("corpus_checksums_sha256")
    if not corpus_tsv_rel or not corpus_tsv_sha:
        errors.append("Missing corpus_checksums_path or corpus_checksums_sha256 in isolation_checks")
    else:
        corpus_tsv = root / corpus_tsv_rel
        if not corpus_tsv.is_file():
            errors.append(f"Missing corpus checksum index: {corpus_tsv_rel}")
        elif sha256_file(corpus_tsv) != corpus_tsv_sha:
            errors.append(f"Corpus checksum index SHA-256 mismatch: {corpus_tsv_rel}")
        else:
            tree_hash = hashlib.sha256()
            corpus_dir = root / "corpus"
            lines = [ln for ln in corpus_tsv.read_text(encoding="utf-8").splitlines() if ln.strip()]
            disk_files = sorted(p.name for p in corpus_dir.iterdir() if p.is_file())
            recorded_names: list[str] = []
            for line in lines:
                name, size_str, digest = line.split("\t")
                recorded_names.append(name)
                corpus_file_hashes[name] = digest
                p = corpus_dir / name
                if not p.is_file():
                    errors.append(f"Missing corpus file: {name}")
                    continue
                if p.stat().st_size != int(size_str) or sha256_file(p) != digest:
                    errors.append(f"Corpus file checksum/size mismatch: {name}")
                tree_hash.update(f"{name}\t{size_str}\t{digest}\n".encode())
            if recorded_names != disk_files:
                errors.append(
                    f"Corpus file list drift: recorded={len(recorded_names)}, disk={len(disk_files)}"
                )
            nvidia_ds = next(
                (d for d in registry.datasets if d.dataset_id == "nvidia_techqa_rag_eval"), None
            )
            if nvidia_ds is not None:
                expected_tree = nvidia_ds.validation.evidence_mapping.get("corpus_tree_sha256")
                if tree_hash.hexdigest() != expected_tree:
                    errors.append("Corpus tree SHA-256 mismatch against registry")

    tm_ds = next((d for d in registry.datasets if d.dataset_id == "techmanualqa_350_700"), None)
    if tm_ds is not None:
        if tm_ds.validation.overlap_findings.get("subset_350_in_700") is not True:
            errors.append("techmanualqa_350_700 must verify subset_350_in_700 == True")
        if tm_ds.status != "partial_missing_source_docs":
            errors.append("techmanualqa_350_700 must record status partial_missing_source_docs")

    full_ds = next((d for d in registry.datasets if d.dataset_id == "ibm_techqa_full_optional"), None)
    if full_ds is not None and full_ds.status != "deferred_optional":
        errors.append("ibm_techqa_full_optional must remain deferred_optional")

    splits: list[BenchmarkSplitManifest] = []
    for suite_id in registry.benchmark_suites:
        split_path = ver_dir / "splits" / f"{suite_id}.json"
        if not split_path.is_file():
            errors.append(f"Missing split manifest: {split_path}")
            continue
        splits.append(
            BenchmarkSplitManifest.model_validate(
                json.loads(split_path.read_text(encoding="utf-8"))
            )
        )

    techqa_corpus_files = [p for p in sorted((root / "corpus").iterdir()) if p.is_file()]
    redbook_files = sorted(root.glob("*.pdf"))
    wx_corpus_pq = root / ".cache/datasets/ibm_watsonx_docs_qa/corpus/train-00000-of-00001.parquet"
    suite_corpus_map = {
        "nvidia_techqa_rag_eval_corpus": techqa_corpus_files,
        "ibm_redbooks_pdfs": redbook_files,
        "ibm_watsonx_docs_qa_corpus": [wx_corpus_pq],
    }
    knowledge_files = [*techqa_corpus_files, *redbook_files, wx_corpus_pq]
    errors.extend(
        verify_benchmark_isolation(
            registry, splits, knowledge_files, suite_corpus_map=suite_corpus_map
        )
    )

    # Live read-only cross-split leakage verification on disk datasets.
    split_by_dataset = {sp.dataset_id: sp for sp in splits}
    if "nvidia_techqa_rag_eval" in split_by_dataset and corpus_file_hashes:
        sp = split_by_dataset["nvidia_techqa_rag_eval"]
        train_json = root / ".cache/datasets/nvidia_techqa_rag_eval/train.json"
        if train_json.is_file():
            qa_rows = json.loads(train_json.read_text(encoding="utf-8"))
            smap = {qid: "dev" for qid in sp.dev_ids}
            smap.update({qid: "validation" for qid in sp.validation_ids})
            smap.update({qid: "held_out" for qid in sp.held_out_ids})
            live_tq = audit_split_leakage(
                qa_rows,
                smap,
                id_fn=lambda r: str(r["id"]).strip(),
                question_fn=lambda r: str(r.get("question") or ""),
                doc_keys_fn=lambda r: _techqa_doc_keys(r, corpus_file_hashes),
                near_dup_threshold=0.85,
            )
            for key in (
                "cross_split_exact_question_overlap",
                "cross_split_normalized_question_overlap",
                "cross_split_near_duplicate_pairs",
                "cross_split_doc_content_hash_overlap",
            ):
                if live_tq[key] != 0:
                    errors.append(f"{sp.suite_id}: live leakage check failed for {key}={live_tq[key]}")

    if "ibm_watsonx_docs_qa" in split_by_dataset and wx_corpus_pq.is_file():
        sp = split_by_dataset["ibm_watsonx_docs_qa"]
        wx_train_pq = root / ".cache/datasets/ibm_watsonx_docs_qa/question_answers/train-00000-of-00001.parquet"
        wx_test_pq = root / ".cache/datasets/ibm_watsonx_docs_qa/question_answers/test-00000-of-00001.parquet"
        if wx_train_pq.is_file() and wx_test_pq.is_file():
            wx_doc_hashes = {
                str(r["doc_id"]).strip(): sha256_bytes(str(r.get("document") or "").encode())
                for r in pq.read_table(wx_corpus_pq).to_pylist()
                if str(r.get("doc_id") or "").strip()
            }
            all_wx = pq.read_table(wx_train_pq).to_pylist() + pq.read_table(wx_test_pq).to_pylist()
            smap = {qid: "dev" for qid in sp.dev_ids}
            smap.update({qid: "validation" for qid in sp.validation_ids})
            smap.update({qid: "held_out" for qid in sp.held_out_ids})
            live_wx = audit_split_leakage(
                all_wx,
                smap,
                id_fn=lambda r: str(r["question_id"]).strip(),
                question_fn=lambda r: str(r.get("question") or ""),
                doc_keys_fn=lambda r: _watsonx_doc_keys(r, wx_doc_hashes),
                near_dup_threshold=0.85,
            )
            for key in (
                "cross_split_exact_question_overlap",
                "cross_split_normalized_question_overlap",
                "cross_split_near_duplicate_pairs",
                "dev_val_doc_content_hash_overlap",
            ):
                if live_wx[key] != 0:
                    errors.append(f"{sp.suite_id}: live leakage check failed for {key}={live_wx[key]}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify frozen dataset manifests and checksums.")
    parser.add_argument(
        "--manifests",
        type=Path,
        default=Path("data/manifests"),
        help="Path to dataset manifests directory.",
    )
    parser.add_argument(
        "--version",
        default=None,
        help="Manifest version to verify (defaults to ACTIVE_VERSION).",
    )
    args = parser.parse_args(argv)

    errors = verify_manifests(args.manifests, version=args.version)
    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        return 1
    print(f"Dataset manifests verified cleanly: {args.manifests}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
