"""Dataset validation and provenance inspection across all investigation-set datasets."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq

from techassist.datasets.models import (
    DatasetManifest,
    FileRecord,
    LicenseProvenance,
    ValidationSummary,
)


def sha256_file(path: Path) -> str:
    """Compute hex SHA-256 digest for a file."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    """Compute hex SHA-256 digest for raw bytes."""
    return hashlib.sha256(data).hexdigest()


def file_record(path: Path, repo_root: Path) -> FileRecord:
    """Build a FileRecord using POSIX path relative to `repo_root`."""
    return FileRecord(
        path=path.relative_to(repo_root).as_posix(),
        size_bytes=path.stat().st_size,
        sha256=sha256_file(path),
    )


def compute_corpus_tree_digest(corpus_dir: Path) -> tuple[str, list[tuple[str, int, str]]]:
    """Hash every regular file in `corpus_dir` deterministically and return tree digest."""
    entries: list[tuple[str, int, str]] = []
    tree_hash = hashlib.sha256()
    for p in sorted(corpus_dir.iterdir(), key=lambda x: x.name):
        if p.is_file():
            digest = sha256_file(p)
            size = p.stat().st_size
            entries.append((p.name, size, digest))
            tree_hash.update(f"{p.name}\t{size}\t{digest}\n".encode())
    return tree_hash.hexdigest(), entries


def _parse_doc_ids(raw: Any) -> list[str]:
    """Parse doc_id string or list field into normalized non-empty IDs."""
    if raw is None:
        return []
    if isinstance(raw, list):
        return [str(item).strip() for item in raw if str(item).strip()]
    text = str(raw).strip()
    if not text:
        return []
    if text.startswith("[") and text.endswith("]"):
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except json.JSONDecodeError:
            pass
    if "," in text:
        return [part.strip() for part in text.split(",") if part.strip()]
    return [text]


def validate_nvidia_techqa_rag_eval(
    repo_root: Path,
    cache_dir: Path,
    dataset_version: str = "v1",
) -> tuple[DatasetManifest, list[dict[str, Any]], set[str]]:
    """Validate `nvidia/TechQA-RAG-Eval` local corpus and cached QA annotations."""
    corpus_dir = repo_root / "corpus"
    corpus_zip = repo_root / "corpus.zip"
    cached_dir = cache_dir / "nvidia_techqa_rag_eval"
    train_json = cached_dir / "train.json"
    readme_path = cached_dir / "README.md"

    tree_digest, corpus_entries = compute_corpus_tree_digest(corpus_dir)
    corpus_names: set[str] = set()
    corpus_hashes: Counter[str] = Counter()
    empty_corpus = 0
    decode_issues = 0
    for fname, size, fhash in corpus_entries:
        corpus_names.add(fname)
        corpus_hashes[fhash] += 1
        if size == 0:
            empty_corpus += 1
        raw_bytes = (corpus_dir / fname).read_bytes()
        try:
            raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            decode_issues += 1

    duplicate_corpus_content = sum(count - 1 for count in corpus_hashes.values() if count > 1)

    raw_qa = json.loads(train_json.read_text(encoding="utf-8"))
    if not isinstance(raw_qa, list):
        raise TypeError("Expected list structure in nvidia/TechQA-RAG-Eval train.json")

    seen_qids: set[str] = set()
    dup_qids = 0
    question_texts: Counter[str] = Counter()
    malformed_qa = 0
    answerable_count = 0
    impossible_count = 0
    referenced_filenames: set[str] = set()
    mapped_questions = 0
    unmapped_filenames: set[str] = set()

    for rec in raw_qa:
        if not isinstance(rec, dict):
            malformed_qa += 1
            continue
        qid = str(rec.get("id") or "").strip()
        qtext = str(rec.get("question") or "").strip()
        is_imp = rec.get("is_impossible")
        contexts = rec.get("contexts")
        if not qid or not qtext or not isinstance(is_imp, bool) or not isinstance(contexts, list):
            malformed_qa += 1
            continue
        if qid in seen_qids:
            dup_qids += 1
        seen_qids.add(qid)
        question_texts[qtext] += 1
        if is_imp:
            impossible_count += 1
        else:
            answerable_count += 1

        rec_refs = [
            str(c.get("filename") or "").strip()
            for c in contexts
            if isinstance(c, dict) and str(c.get("filename") or "").strip()
        ]
        referenced_filenames.update(rec_refs)
        if rec_refs and all(fn in corpus_names for fn in rec_refs):
            mapped_questions += 1
        for fn in rec_refs:
            if fn not in corpus_names:
                unmapped_filenames.add(fn)

    dup_qtexts = sum(count - 1 for count in question_texts.values() if count > 1)
    anomalies: list[str] = []
    if empty_corpus:
        anomalies.append(f"{empty_corpus} empty files found in corpus/")
    if decode_issues:
        anomalies.append(f"{decode_issues} files in corpus/ had non-UTF-8 byte sequences")
    if duplicate_corpus_content:
        anomalies.append(
            f"{duplicate_corpus_content} duplicate-content files detected across corpus/"
        )
    if dup_qtexts:
        anomalies.append(f"{dup_qtexts} duplicate question_text entries detected in train.json")
    if unmapped_filenames:
        anomalies.append(
            f"{len(unmapped_filenames)} referenced filenames missing from corpus/: "
            f"{sorted(unmapped_filenames)[:5]}"
        )

    files = [
        file_record(corpus_zip, repo_root),
        file_record(readme_path, repo_root),
        file_record(train_json, repo_root),
    ]
    manifest = DatasetManifest(
        dataset_id="nvidia_techqa_rag_eval",
        dataset_version=dataset_version,
        role="knowledge_and_qa",
        status="acquired",
        source_url="https://huggingface.co/datasets/nvidia/TechQA-RAG-Eval",
        files=files,
        license_provenance=LicenseProvenance(
            dataset_license="Apache-2.0",
            source_redistribution_status="apache-2.0_verify_ibm_attribution",
            redistribution_notes=(
                "NVIDIA TechQA-RAG-Eval is licensed under Apache-2.0; underlying IBM TechQA "
                "technotes retain IBM copyright notices and attribution requirements."
            ),
        ),
        validation=ValidationSummary(
            record_count=len(corpus_entries) + len(raw_qa),
            malformed_count=empty_corpus + decode_issues + malformed_qa,
            duplicate_id_count=dup_qids,
            duplicate_content_count=duplicate_corpus_content + dup_qtexts,
            overlap_findings={
                "corpus_file_count": len(corpus_entries),
                "qa_record_count": len(raw_qa),
                "answerable_count": answerable_count,
                "is_impossible_count": impossible_count,
                "duplicate_question_texts": dup_qtexts,
                "duplicate_corpus_content_files": duplicate_corpus_content,
            },
            evidence_mapping={
                "corpus_tree_sha256": tree_digest,
                "unique_referenced_filenames": len(referenced_filenames),
                "mapped_answerable_questions": mapped_questions,
                "missing_referenced_filenames_count": len(unmapped_filenames),
                "missing_referenced_filenames": sorted(unmapped_filenames),
            },
            anomalies=anomalies,
        ),
        notes=[
            "Primary benchmark suite for IBM technote RAG and abstention (is_impossible=True).",
            "train.json is kept in .cache/datasets/ and excluded from all knowledge indexes.",
        ],
    )
    return manifest, raw_qa, corpus_names


def validate_ibm_redbooks_pdfs(
    repo_root: Path,
    dataset_version: str = "v1",
) -> DatasetManifest:
    """Validate the 5 local IBM Redbooks PDFs."""
    pdfs = sorted(repo_root.glob("*.pdf"), key=lambda p: p.name)
    files: list[FileRecord] = []
    malformed = 0
    seen_hashes: Counter[str] = Counter()
    anomalies: list[str] = []

    for pdf_path in pdfs:
        rec = file_record(pdf_path, repo_root)
        files.append(rec)
        seen_hashes[rec.sha256] += 1
        with pdf_path.open("rb") as fh:
            header = fh.read(5)
        if header != b"%PDF-":
            malformed += 1
            anomalies.append(f"{pdf_path.name} missing %PDF- header")

    if len(pdfs) != 5:
        anomalies.append(f"Expected 5 IBM Redbooks PDFs, found {len(pdfs)}")

    dup_content = sum(c - 1 for c in seen_hashes.values() if c > 1)
    return DatasetManifest(
        dataset_id="ibm_redbooks_pdfs",
        dataset_version=dataset_version,
        role="knowledge_corpus",
        status="acquired",
        source_url="local://IBM_Redbooks_PDFs",
        files=files,
        license_provenance=LicenseProvenance(
            dataset_license="IBM Redbooks Proprietary",
            source_redistribution_status="restricted_do_not_redistribute",
            redistribution_notes=(
                "IBM Redbooks PDFs are proprietary IBM publications retained locally for "
                "document-intelligence and retrieval evaluation only; do not redistribute."
            ),
        ),
        validation=ValidationSummary(
            record_count=len(pdfs),
            malformed_count=malformed,
            duplicate_id_count=0,
            duplicate_content_count=dup_content,
            overlap_findings={"pdf_filenames": [p.name for p in pdfs]},
            evidence_mapping={"page_level_audit_deferred_to": "TASK-DATA-02"},
            anomalies=anomalies,
        ),
        notes=[
            "Used for PDF layout intelligence, Docling vs PyMuPDF benchmarking, and selective OCR.",
        ],
    )


def validate_ibm_watsonx_docs_qa(
    repo_root: Path,
    cache_dir: Path,
    dataset_version: str = "v1",
) -> tuple[DatasetManifest, list[dict[str, Any]], list[dict[str, Any]]]:
    """Validate `ibm-research/watsonxDocsQA` corpus and QA splits from `.cache/datasets/`."""
    base = cache_dir / "ibm_watsonx_docs_qa"
    readme_path = base / "README.md"
    corpus_pq = base / "corpus/train-00000-of-00001.parquet"
    qa_train_pq = base / "question_answers/train-00000-of-00001.parquet"
    qa_test_pq = base / "question_answers/test-00000-of-00001.parquet"

    corpus_rows = pq.read_table(corpus_pq).to_pylist()
    qa_train_rows = pq.read_table(qa_train_pq).to_pylist()
    qa_test_rows = pq.read_table(qa_test_pq).to_pylist()

    corpus_doc_ids: set[str] = set()
    dup_doc_ids = 0
    corpus_hashes: Counter[str] = Counter()
    malformed_corpus = 0
    format_counts = {"document": 0, "md_document": 0, "html_document": 0}

    for row in corpus_rows:
        did = str(row.get("doc_id") or "").strip()
        txt = str(row.get("document") or "")
        md = str(row.get("md_document") or "")
        html = str(row.get("html_document") or "")
        if not did or not (txt.strip() or md.strip() or html.strip()):
            malformed_corpus += 1
            continue
        if did in corpus_doc_ids:
            dup_doc_ids += 1
        corpus_doc_ids.add(did)
        corpus_hashes[sha256_bytes(txt.encode("utf-8"))] += 1
        if txt.strip():
            format_counts["document"] += 1
        if md.strip():
            format_counts["md_document"] += 1
        if html.strip():
            format_counts["html_document"] += 1

    dup_corpus_content = sum(c - 1 for c in corpus_hashes.values() if c > 1)

    seen_qids: set[str] = set()
    dup_qids = 0
    malformed_qa = 0
    train_qtexts: set[str] = set()
    test_qtexts: set[str] = set()
    all_qtexts: Counter[str] = Counter()
    mapped_qa = 0
    unmapped_doc_ids: set[str] = set()

    for split_name, rows in (("train", qa_train_rows), ("test", qa_test_rows)):
        for row in rows:
            qid = str(row.get("question_id") or "").strip()
            qtext = str(row.get("question") or "").strip()
            ans = str(row.get("correct_answer") or "").strip()
            ref_ids = _parse_doc_ids(row.get("correct_answer_document_ids"))
            if not qid or not qtext or not ans or not ref_ids:
                malformed_qa += 1
                continue
            if qid in seen_qids:
                dup_qids += 1
            seen_qids.add(qid)
            all_qtexts[qtext] += 1
            if split_name == "train":
                train_qtexts.add(qtext)
            else:
                test_qtexts.add(qtext)
            if all(rid in corpus_doc_ids for rid in ref_ids):
                mapped_qa += 1
            for rid in ref_ids:
                if rid not in corpus_doc_ids:
                    unmapped_doc_ids.add(rid)

    train_test_qtext_overlap = sorted(train_qtexts & test_qtexts)
    dup_qtexts = sum(c - 1 for c in all_qtexts.values() if c > 1)
    anomalies: list[str] = []
    if malformed_corpus or malformed_qa:
        anomalies.append(f"malformed records: corpus={malformed_corpus}, qa={malformed_qa}")
    if dup_corpus_content:
        anomalies.append(f"{dup_corpus_content} duplicate document contents in watsonxDocsQA corpus")
    if train_test_qtext_overlap:
        anomalies.append(
            f"{len(train_test_qtext_overlap)} identical question strings across train and test"
        )
    if unmapped_doc_ids:
        anomalies.append(
            f"{len(unmapped_doc_ids)} referenced doc_ids missing from watsonxDocsQA corpus"
        )

    files = [
        file_record(readme_path, repo_root),
        file_record(corpus_pq, repo_root),
        file_record(qa_train_pq, repo_root),
        file_record(qa_test_pq, repo_root),
    ]
    manifest = DatasetManifest(
        dataset_id="ibm_watsonx_docs_qa",
        dataset_version=dataset_version,
        role="knowledge_and_qa",
        status="acquired",
        source_url="https://huggingface.co/datasets/ibm-research/watsonxDocsQA",
        files=files,
        license_provenance=LicenseProvenance(
            dataset_license="Apache-2.0",
            source_redistribution_status="apache-2.0_verify_ibm_docs_terms",
            redistribution_notes=(
                "Dataset released by IBM Research under Apache-2.0; verify IBM documentation "
                "attribution before any downstream bundle redistribution."
            ),
        ),
        validation=ValidationSummary(
            record_count=len(corpus_rows) + len(qa_train_rows) + len(qa_test_rows),
            malformed_count=malformed_corpus + malformed_qa,
            duplicate_id_count=dup_doc_ids + dup_qids,
            duplicate_content_count=dup_corpus_content + dup_qtexts,
            overlap_findings={
                "corpus_doc_count": len(corpus_rows),
                "qa_train_count": len(qa_train_rows),
                "qa_test_count": len(qa_test_rows),
                "format_availability": format_counts,
                "train_test_exact_question_overlap": len(train_test_qtext_overlap),
            },
            evidence_mapping={
                "mapped_qa_records": mapped_qa,
                "total_qa_records": len(qa_train_rows) + len(qa_test_rows),
                "missing_doc_ids": sorted(unmapped_doc_ids),
            },
            anomalies=anomalies,
        ),
        notes=[
            "Supports multi-format ingestion validation (HTML, Markdown, plain text).",
            "Official test split (30 QA pairs) is locked as held_out.",
        ],
    )
    return manifest, qa_train_rows, qa_test_rows


def validate_techmanualqa(
    repo_root: Path,
    dataset_version: str = "v1",
) -> DatasetManifest:
    """Validate TechManualQA-350 and TechManualQA-700 and record subset overlap/missing PDFs."""
    files: list[FileRecord] = []
    parsed_sets: dict[str, list[dict[str, Any]]] = {}
    malformed = 0

    for name in ("TechManualQA_350", "TechManualQA_700"):
        zip_path = repo_root / f"{name}.zip"
        jl_path = repo_root / name / f"{name}.jsonl"
        lic_path = repo_root / name / "LICENSE"
        files.extend(
            [
                file_record(zip_path, repo_root),
                file_record(jl_path, repo_root),
                file_record(lic_path, repo_root),
            ]
        )
        rows: list[dict[str, Any]] = []
        for raw_line in jl_path.read_text(encoding="utf-8").splitlines():
            if not raw_line.strip():
                continue
            try:
                obj = json.loads(raw_line)
            except json.JSONDecodeError:
                malformed += 1
                continue
            if not isinstance(obj, dict) or not obj.get("question_id") or not obj.get("doc_id"):
                malformed += 1
                continue
            rows.append(obj)
        parsed_sets[name] = rows

    rows_350 = parsed_sets["TechManualQA_350"]
    rows_700 = parsed_sets["TechManualQA_700"]
    docs_350 = {str(r["doc_id"]) for r in rows_350}
    docs_700 = {str(r["doc_id"]) for r in rows_700}
    qids_350 = {str(r["question_id"]) for r in rows_350}
    qids_700 = {str(r["question_id"]) for r in rows_700}
    qtexts_700 = Counter(str(r.get("question_text") or "").strip() for r in rows_700)
    dup_qtexts_700 = sum(c - 1 for c in qtexts_700.values() if c > 1)

    is_doc_subset = docs_350.issubset(docs_700)
    is_qid_subset = qids_350.issubset(qids_700)

    anomalies = [
        "Source consumer product manual PDFs (20 manuals) are NOT present in repository",
        (
            "TechManualQA-350 is NOT independent of TechManualQA-700 (strict subset: 10/20 docs, "
            f"{len(qids_350 & qids_700)}/{len(qids_350)} question_ids)"
        ),
    ]
    if dup_qtexts_700:
        anomalies.append(f"{dup_qtexts_700} duplicate question_text strings in TechManualQA-700")

    return DatasetManifest(
        dataset_id="techmanualqa_350_700",
        dataset_version=dataset_version,
        role="qa_benchmark",
        status="partial_missing_source_docs",
        source_url="local://TechManualQA_350_and_700",
        files=files,
        license_provenance=LicenseProvenance(
            dataset_license="CC BY 4.0",
            source_redistribution_status="third_party_oem_manuals_absent_restricted",
            redistribution_notes=(
                "QA annotations are CC BY 4.0, whereas the 20 underlying consumer product manuals "
                "are third-party OEM manuals not included in this repository and carry separate "
                "copyright/redistribution restrictions."
            ),
        ),
        validation=ValidationSummary(
            record_count=len(rows_350) + len(rows_700),
            malformed_count=malformed,
            duplicate_id_count=len(qids_350 & qids_700),
            duplicate_content_count=dup_qtexts_700,
            overlap_findings={
                "count_350": len(rows_350),
                "count_700": len(rows_700),
                "unique_docs_350": len(docs_350),
                "unique_docs_700": len(docs_700),
                "subset_350_in_700": is_doc_subset and is_qid_subset,
                "shared_doc_ids": sorted(docs_350 & docs_700),
                "shared_question_id_count": len(qids_350 & qids_700),
            },
            evidence_mapping={
                "source_pdfs_present_locally": 0,
                "source_pdfs_expected": len(docs_700),
                "missing_source_doc_ids": sorted(docs_700),
            },
            anomalies=anomalies,
        ),
        notes=[
            "Excluded from v1 RAG benchmark runs until/unless source PDFs are legally acquired.",
            "Useful reference for schema/human-annotation audit conventions.",
        ],
    )


def validate_ibm_techqa_full_optional(dataset_version: str = "v1") -> DatasetManifest:
    """Record explicit Phase 00 deferral for the optional full IBM TechQA corpus."""
    return DatasetManifest(
        dataset_id="ibm_techqa_full_optional",
        dataset_version=dataset_version,
        role="deferred_optional",
        status="deferred_optional",
        source_url="https://github.com/IBM/TechQA",
        files=[],
        license_provenance=LicenseProvenance(
            dataset_license="Apache-2.0 (IBM TechQA repository)",
            source_redistribution_status="deferred_verify_before_acquisition",
            redistribution_notes=(
                "Optional later scalability dataset per SPEC.md; not acquired for v1."
            ),
        ),
        validation=ValidationSummary(
            record_count=0,
            malformed_count=0,
            duplicate_id_count=0,
            duplicate_content_count=0,
            overlap_findings={"deferred_reason": "Optional scalability dataset beyond v1 scope"},
            evidence_mapping={},
            anomalies=[],
        ),
        notes=["Deferred to optional scalability benchmarking if needed in later phases."],
    )
