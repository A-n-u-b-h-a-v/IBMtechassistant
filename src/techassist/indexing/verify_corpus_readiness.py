"""Read-only verification CLI for TASK-READY-03 full-corpus readiness artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from techassist.indexing.run_corpus_readiness import FullCorpusReadinessReport
from techassist.ingestion.ocr_inspection import SelectiveOCRInspectionReport

_SECRET_PATTERN = re.compile(
    r"(?i)(api[_-]?key|secret[_-]?key|password|bearer\s+[a-z0-9._-]{12,}|sk-[a-z0-9]{16,})"
)


def verify_readiness_artifacts(
    *,
    repo_root: Path,
    readiness_report_path: Path | str = "reports/full_corpus_index_readiness.json",
    ocr_inspection_path: Path | str = "reports/selective_ocr_inspection_v1.json",
    audit_report_path: Path | str = "reports/pdf_text_audit.json",
) -> tuple[bool, list[str]]:
    """Validate OCR inspection and corpus readiness reports strictly read-only."""
    resolved_root = repo_root.resolve()
    errors: list[str] = []

    def _res(p: Path | str) -> Path:
        pp = Path(p)
        return pp if pp.is_absolute() else (resolved_root / pp)

    insp_file = _res(ocr_inspection_path)
    audit_file = _res(audit_report_path)
    rep_file = _res(readiness_report_path)

    for label, path in (
        ("selective_ocr_inspection", insp_file),
        ("pdf_text_audit", audit_file),
        ("full_corpus_index_readiness", rep_file),
    ):
        if not path.is_file():
            errors.append(f"Missing required artifact ({label}): {path}")
    if errors:
        return (False, errors)

    insp_text = insp_file.read_text(encoding="utf-8")
    rep_text = rep_file.read_text(encoding="utf-8")

    for label, txt in (("selective_ocr_inspection", insp_text), ("readiness", rep_text)):
        if _SECRET_PATTERN.search(txt):
            errors.append(f"Potential secret material detected in {label} artifact.")

    insp = SelectiveOCRInspectionReport.model_validate(json.loads(insp_text))
    audit_sha = hashlib.sha256(audit_file.read_bytes()).hexdigest()
    if insp.audit_report_sha256 != audit_sha:
        errors.append(
            f"OCR inspection audit_report_sha256 mismatch: {insp.audit_report_sha256} != {audit_sha}"
        )
    if insp.total_candidates_inspected != 17:
        errors.append(
            f"Expected 17 selective OCR candidates inspected, got {insp.total_candidates_inspected}"
        )

    report = FullCorpusReadinessReport.model_validate(json.loads(rep_text))
    if report.cost_usd != 0.0:
        errors.append(f"Zero-cost constraint violated: cost_usd={report.cost_usd}")
    if not report.held_out_excluded or not report.qa_collections_absent:
        errors.append("Held-out / QA corpus isolation check failed.")
    if not report.selective_ocr_inspection_verified:
        errors.append("selective_ocr_inspection_verified flag is False.")
    if report.recovery_probe is None or not report.recovery_probe.passed:
        errors.append("Interrupted-indexing recovery and duplicate-point probe did not pass.")

    expected_pairs = {
        ("ibm_watsonx_docs_qa_corpus", "v0_naive"),
        ("ibm_watsonx_docs_qa_corpus", "v1_baseline"),
        ("nvidia_techqa_rag_eval_corpus", "v0_naive"),
        ("nvidia_techqa_rag_eval_corpus", "v1_baseline"),
        ("ibm_redbooks_pdfs", "v0_naive"),
        ("ibm_redbooks_pdfs", "v1_baseline"),
    }
    seen_pairs: set[tuple[str, str]] = set()
    for run in report.runs:
        seen_pairs.add((run.corpus_id, run.pipeline_id))
        if not run.evidence_preserved:
            errors.append(f"Evidence preservation failed for {run.corpus_id}/{run.pipeline_id}")
        if not run.token_limit_respected or run.max_chunk_total_tokens > 512:
            errors.append(
                f"Token budget exceeded ({run.max_chunk_total_tokens} > 512) in {run.corpus_id}/{run.pipeline_id}"
            )
        if run.qdrant_points_count != run.expected_unique_point_ids:
            errors.append(
                f"Incomplete Qdrant points for {run.corpus_id}/{run.pipeline_id}: "
                f"{run.qdrant_points_count} != {run.expected_unique_point_ids}"
            )
        if not run.is_complete:
            errors.append(f"Run not complete: {run.corpus_id}/{run.pipeline_id}")

    missing_pairs = sorted(expected_pairs - seen_pairs)
    if missing_pairs:
        errors.append(f"Missing expected (corpus_id, pipeline_id) runs: {missing_pairs}")

    return (len(errors) == 0, errors)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only verifier for TASK-READY-03 readiness artifacts."
    )
    parser.add_argument("--repo-root", default=".")
    parser.add_argument(
        "--report", default="reports/full_corpus_index_readiness.json"
    )
    parser.add_argument(
        "--ocr-inspection", default="reports/selective_ocr_inspection_v1.json"
    )
    parser.add_argument("--audit-report", default="reports/pdf_text_audit.json")
    args = parser.parse_args(argv)

    ok, errors = verify_readiness_artifacts(
        repo_root=Path(args.repo_root),
        readiness_report_path=args.report,
        ocr_inspection_path=args.ocr_inspection,
        audit_report_path=args.audit_report,
    )
    print(json.dumps({"passed": ok, "error_count": len(errors), "errors": errors}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
