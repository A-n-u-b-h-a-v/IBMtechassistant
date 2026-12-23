"""Manual/evidence inspection of selective-OCR PDF candidates preserving native provenance.

Evaluates every candidate page recorded in ``reports/pdf_text_audit.json`` without
mutating the immutable audit report. TOC dot-leader pages and any page where native
text is intact and superior to OCR are explicitly marked ``preserve_native_text``;
only image-heavy pages where Docling OCR recovers substantially more readable text
than both PyMuPDF native text and Docling ``do_ocr=False`` are marked for selective OCR.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from techassist.ingestion.models import PDFTextAuditReport
from techassist.ingestion.parsers import DoclingPDFParser, PyMuPDFParser

OCRDecision = Literal[
    "preserve_native_text",
    "apply_selective_ocr_preserving_native_provenance",
]

_DOT_LEADER_RE = re.compile(r"(?:\.\s*){4,}|_{4,}")


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _text_metrics(text: str) -> dict[str, Any]:
    stripped = text.strip()
    non_ws = sum(1 for ch in stripped if not ch.isspace())
    alnum = sum(1 for ch in stripped if ch.isalnum())
    alpha = sum(1 for ch in stripped if ch.isalpha())
    lines = [ln for ln in stripped.splitlines() if ln.strip()]
    dot_leader_lines = sum(1 for ln in lines if _DOT_LEADER_RE.search(ln))
    return {
        "total_chars": len(stripped),
        "non_ws_chars": non_ws,
        "alnum_chars": alnum,
        "alpha_chars": alpha,
        "alnum_ratio": round(alnum / non_ws, 4) if non_ws else 0.0,
        "line_count": len(lines),
        "dot_leader_lines": dot_leader_lines,
        "looks_like_toc_dot_leader": dot_leader_lines >= 2
        or ("contents" in stripped.lower() and dot_leader_lines >= 1),
    }


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


class CandidateExtractionSample(BaseModel):
    """Extracted text summary for one parser backend mode on a candidate page."""

    non_ws_chars: int
    alnum_chars: int
    alpha_chars: int
    alnum_ratio: float
    line_count: int
    dot_leader_lines: int
    looks_like_toc_dot_leader: bool
    sample_text: str


class SelectiveOCRCandidateInspection(BaseModel):
    """Inspection record for one selective-OCR candidate page."""

    doc_id: str
    page_no: int
    audit_reason: str
    embedded_image_count: int
    image_coverage_ratio: float
    pymupdf_native: CandidateExtractionSample
    docling_no_ocr: CandidateExtractionSample | None = None
    docling_ocr: CandidateExtractionSample | None = None
    decision: OCRDecision
    apply_ocr: bool
    decision_rationale: str


class SelectiveOCRInspectionReport(BaseModel):
    """Durable inspection report overriding noisy TOC/native selective-OCR flags."""

    report_version: str = "v1"
    generated_at: str
    audit_report_path: str
    audit_report_sha256: str
    total_candidates_inspected: int = Field(ge=0)
    preserved_native_count: int = Field(ge=0)
    selective_ocr_enabled_count: int = Field(ge=0)
    verified_ocr_pages_by_doc: dict[str, list[int]] = Field(default_factory=dict)
    preserved_native_pages_by_doc: dict[str, list[int]] = Field(default_factory=dict)
    candidates: list[SelectiveOCRCandidateInspection] = Field(default_factory=list)


def _page_image_stats(pdf_path: Path, page_no: int) -> tuple[int, float]:
    import pymupdf

    with pymupdf.open(pdf_path) as doc:
        page = doc[page_no - 1]
        imgs = page.get_images(full=True)
        rect = page.rect
        page_area = max(float(rect.width * rect.height), 1.0)
        covered = 0.0
        for img_info in imgs:
            xref = img_info[0]
            for bbox in page.get_image_rects(xref):
                inter = bbox & rect
                if not inter.is_empty:
                    covered += float(inter.width * inter.height)
        return len(imgs), round(min(covered / page_area, 1.0), 4)


def _to_sample(text: str, *, max_chars: int = 800) -> CandidateExtractionSample:
    m = _text_metrics(text)
    sample = text.strip()[:max_chars]
    return CandidateExtractionSample(**m, sample_text=sample)


def _decide_image_candidate(
    *,
    native_text: str,
    no_ocr_text: str,
    ocr_text: str,
    image_count: int,
    image_coverage: float,
) -> tuple[OCRDecision, str]:
    native_m = _text_metrics(native_text)
    no_ocr_m = _text_metrics(no_ocr_text)
    ocr_m = _text_metrics(ocr_text)

    best_native_alnum = max(native_m["alnum_chars"], no_ocr_m["alnum_chars"])
    # Check whether existing native text already preserves the main alphanumeric tokens
    # present in OCR without introducing heavy OCR symbol noise.
    native_words = {w.lower() for w in re.findall(r"[A-Za-z0-9]{3,}", native_text)}
    ocr_words = {w.lower() for w in re.findall(r"[A-Za-z0-9]{3,}", ocr_text)}
    new_ocr_words = ocr_words - native_words

    ocr_has_substantial_new_text = (
        ocr_m["alnum_chars"] >= best_native_alnum + 60
        and len(new_ocr_words) >= 8
        and ocr_m["alnum_ratio"] >= 0.50
    )
    if ocr_has_substantial_new_text:
        return (
            "apply_selective_ocr_preserving_native_provenance",
            (
                f"Embedded images ({image_count}, coverage={image_coverage:.2f}) carry "
                f"additional readable text recovered by Docling OCR (+{len(new_ocr_words)} new words, "
                f"alnum {ocr_m['alnum_chars']} vs native {native_m['alnum_chars']})."
            ),
        )
    return (
        "preserve_native_text",
        (
            f"Native text is intact and superior or equivalent to OCR despite {image_count} "
            f"embedded image(s) (native alnum={native_m['alnum_chars']}, "
            f"docling_no_ocr alnum={no_ocr_m['alnum_chars']}, "
            f"docling_ocr alnum={ocr_m['alnum_chars']}, new_ocr_words={len(new_ocr_words)})."
        ),
    )


def inspect_selective_ocr_candidates(
    *,
    repo_root: Path,
    audit_report_path: Path | str = "reports/pdf_text_audit.json",
    output_path: Path | str | None = None,
    docling_page_extractor: Callable[[Path, int, bool], str] | None = None,
) -> SelectiveOCRInspectionReport:
    """Inspect every selective-OCR candidate in the PDF audit report."""
    resolved_root = repo_root.resolve()
    rep_path = (
        Path(audit_report_path)
        if Path(audit_report_path).is_absolute()
        else (resolved_root / audit_report_path)
    )
    audit_report = PDFTextAuditReport.model_validate(
        json.loads(rep_path.read_text(encoding="utf-8"))
    )

    pymupdf_parser = PyMuPDFParser()
    managed_docling: DoclingPDFParser | None = None

    def _extract_docling(pdf_path: Path, page_no: int, do_ocr: bool) -> str:
        nonlocal managed_docling
        if docling_page_extractor is not None:
            return docling_page_extractor(pdf_path, page_no, do_ocr)
        if managed_docling is None:
            managed_docling = DoclingPDFParser(do_table_structure=True)
        docs = managed_docling.parse_batch(
            pdf_path,
            corpus_id="ibm_redbooks_pdfs",
            dataset_version=audit_report.dataset_version,
            source_sha256=_sha256_file(pdf_path),
            start_page=page_no,
            end_page=page_no,
            do_ocr=do_ocr,
            blank_only=False,
        )
        return "\n".join(d.page_content for d in docs)

    candidates: list[SelectiveOCRCandidateInspection] = []
    verified_by_doc: dict[str, list[int]] = {}
    preserved_by_doc: dict[str, list[int]] = {}

    try:
        for doc_audit in audit_report.documents:
            verified_pages: list[int] = []
            preserved_pages: list[int] = []
            pdf_path = resolved_root / doc_audit.path
            pdf_sha = _sha256_file(pdf_path)

            for page_no in sorted(doc_audit.selective_ocr_pages):
                native_docs = pymupdf_parser.parse_page_range(
                    pdf_path,
                    corpus_id="ibm_redbooks_pdfs",
                    dataset_version=audit_report.dataset_version,
                    source_sha256=pdf_sha,
                    start_page=page_no,
                    end_page=page_no,
                )
                native_text = "\n".join(d.page_content for d in native_docs)
                native_sample = _to_sample(native_text)
                img_count, img_cov = _page_image_stats(pdf_path, page_no)

                audit_reason = doc_audit.ocr_reasons_by_page.get(page_no, "unknown")

                if img_count == 0:
                    decision: OCRDecision = "preserve_native_text"
                    apply_ocr = False
                    if native_sample.looks_like_toc_dot_leader:
                        rationale = (
                            "0 embedded images and intact Table-of-Contents dot-leader formatting; "
                            "low alphanumeric ratio was caused by leader punctuation, not scan loss."
                        )
                    else:
                        rationale = (
                            "0 embedded images with selectable digital text present; preserving "
                            "clean native text rather than applying unnecessary OCR."
                        )
                    no_ocr_sample = None
                    ocr_sample = None
                else:
                    no_ocr_text = _extract_docling(pdf_path, page_no, False)
                    ocr_text = _extract_docling(pdf_path, page_no, True)
                    no_ocr_sample = _to_sample(no_ocr_text)
                    ocr_sample = _to_sample(ocr_text)
                    decision, rationale = _decide_image_candidate(
                        native_text=native_text,
                        no_ocr_text=no_ocr_text,
                        ocr_text=ocr_text,
                        image_count=img_count,
                        image_coverage=img_cov,
                    )
                    apply_ocr = (
                        decision == "apply_selective_ocr_preserving_native_provenance"
                    )

                if apply_ocr:
                    verified_pages.append(page_no)
                else:
                    preserved_pages.append(page_no)

                candidates.append(
                    SelectiveOCRCandidateInspection(
                        doc_id=doc_audit.doc_id,
                        page_no=page_no,
                        audit_reason=audit_reason,
                        embedded_image_count=img_count,
                        image_coverage_ratio=img_cov,
                        pymupdf_native=native_sample,
                        docling_no_ocr=no_ocr_sample,
                        docling_ocr=ocr_sample,
                        decision=decision,
                        apply_ocr=apply_ocr,
                        decision_rationale=rationale,
                    )
                )

            if verified_pages or doc_audit.selective_ocr_pages:
                verified_by_doc[doc_audit.doc_id] = verified_pages
                preserved_by_doc[doc_audit.doc_id] = preserved_pages
    finally:
        if managed_docling is not None:
            managed_docling.close()

    report = SelectiveOCRInspectionReport(
        generated_at=_utc_now(),
        audit_report_path=str(audit_report_path),
        audit_report_sha256=_sha256_file(rep_path),
        total_candidates_inspected=len(candidates),
        preserved_native_count=sum(1 for c in candidates if not c.apply_ocr),
        selective_ocr_enabled_count=sum(1 for c in candidates if c.apply_ocr),
        verified_ocr_pages_by_doc=verified_by_doc,
        preserved_native_pages_by_doc=preserved_by_doc,
        candidates=candidates,
    )

    if output_path is not None:
        out = (
            Path(output_path)
            if Path(output_path).is_absolute()
            else (resolved_root / output_path)
        )
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report.model_dump(), indent=2), encoding="utf-8")

    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Inspect selective-OCR candidate pages without mutating pdf_text_audit.json."
    )
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--audit-report", default="reports/pdf_text_audit.json")
    parser.add_argument(
        "--output",
        default="reports/selective_ocr_inspection_v1.json",
    )
    args = parser.parse_args(argv)
    report = inspect_selective_ocr_candidates(
        repo_root=Path(args.repo_root),
        audit_report_path=args.audit_report,
        output_path=args.output,
    )
    print(
        json.dumps(
            {
                "total_candidates_inspected": report.total_candidates_inspected,
                "preserved_native_count": report.preserved_native_count,
                "selective_ocr_enabled_count": report.selective_ocr_enabled_count,
                "verified_ocr_pages_by_doc": report.verified_ocr_pages_by_doc,
                "preserved_native_pages_by_doc": report.preserved_native_pages_by_doc,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
