"""Per-PDF native-text availability audit and read-only verification CLI."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pymupdf
import yaml
from pydantic import BaseModel

from techassist.ingestion.models import (
    IngestionConfig,
    PageClassification,
    PDFAuditThresholds,
    PDFDocumentAudit,
    PDFTextAuditReport,
)


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    """Compute hex SHA-256 digest of a file without loading large binaries all at once."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def load_ingestion_config(config_path: Path) -> IngestionConfig:
    """Load and validate an ingestion YAML configuration."""
    raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    return IngestionConfig.model_validate(raw)


def _page_image_coverage(page: pymupdf.Page, image_items: list[tuple[Any, ...]]) -> float:
    """Estimate fraction of page area covered by embedded images."""
    page_rect = page.rect
    page_area = abs(page_rect.width * page_rect.height)
    if page_area <= 0.0 or not image_items:
        return 0.0
    covered = 0.0
    seen_xrefs: set[int] = set()
    for item in image_items:
        xref = int(item[0])
        if xref in seen_xrefs:
            continue
        seen_xrefs.add(xref)
        try:
            rects = page.get_image_rects(xref)
        except Exception:  # noqa: BLE001
            rects = []
        for rect in rects:
            inter = rect & page_rect
            if not inter.is_empty:
                covered += abs(inter.width * inter.height)
    return round(min(covered / page_area, 1.0), 4)


def classify_pdf_page(
    page: pymupdf.Page, thresholds: PDFAuditThresholds
) -> tuple[PageClassification, str | None, dict[str, Any]]:
    """Classify one PDF page as native_text, selective_ocr, or blank_or_minimal."""
    raw_text = page.get_text("text")
    non_ws_chars = sum(1 for ch in raw_text if not ch.isspace())
    alnum_chars = sum(1 for ch in raw_text if ch.isalnum())
    alnum_ratio = (alnum_chars / non_ws_chars) if non_ws_chars > 0 else 0.0
    images = page.get_images(full=True)
    image_count = len(images)
    image_cov = _page_image_coverage(page, images)

    if non_ws_chars < thresholds.min_native_chars_for_text_page:
        if image_count >= 1 and (
            image_cov >= thresholds.min_image_coverage_for_ocr or non_ws_chars == 0
        ):
            classification: PageClassification = "selective_ocr"
            reason: str | None = "low_native_text_with_images"
        else:
            classification = "blank_or_minimal"
            reason = None
    elif alnum_ratio < thresholds.min_alnum_ratio:
        classification = "selective_ocr"
        reason = "garbled_native_text"
    elif (
        image_cov >= thresholds.image_dominant_coverage_threshold
        and non_ws_chars < thresholds.image_dominant_max_chars
    ):
        classification = "selective_ocr"
        reason = "image_dominant_low_text"
    else:
        classification = "native_text"
        reason = None

    stats = {
        "non_ws_chars": non_ws_chars,
        "alnum_ratio": round(alnum_ratio, 4),
        "image_count": image_count,
        "image_coverage_ratio": image_cov,
    }
    return classification, reason, stats


def audit_pdf_file(
    pdf_path: Path,
    thresholds: PDFAuditThresholds,
    *,
    repo_root: Path | None = None,
) -> PDFDocumentAudit:
    """Audit every page of a single PDF file for native text availability."""
    resolved = pdf_path.resolve()
    rel_path = (
        str(resolved.relative_to(repo_root.resolve()))
        if repo_root is not None and resolved.is_relative_to(repo_root.resolve())
        else pdf_path.name
    )
    digest = sha256_file(resolved)
    native_pages: list[int] = []
    ocr_pages: list[int] = []
    blank_pages: list[int] = []
    ocr_reasons: dict[int, str] = {}
    total_chars = 0
    pages_with_images = 0
    max_img_cov = 0.0

    with pymupdf.open(resolved) as doc:
        page_count = doc.page_count
        if page_count < 1:
            raise ValueError(f"PDF has no pages: {pdf_path}")
        for idx in range(page_count):
            page_no = idx + 1
            classification, reason, stats = classify_pdf_page(doc[idx], thresholds)
            total_chars += int(stats["non_ws_chars"])
            if int(stats["image_count"]) > 0:
                pages_with_images += 1
            max_img_cov = max(max_img_cov, float(stats["image_coverage_ratio"]))
            if classification == "native_text":
                native_pages.append(page_no)
            elif classification == "selective_ocr":
                ocr_pages.append(page_no)
                if reason is None:
                    raise ValueError(f"Missing selective_ocr reason on {pdf_path.name}:{page_no}")
                ocr_reasons[page_no] = reason
            else:
                blank_pages.append(page_no)

    return PDFDocumentAudit(
        doc_id=pdf_path.name,
        path=rel_path,
        sha256=digest,
        page_count=page_count,
        native_text_count=len(native_pages),
        selective_ocr_count=len(ocr_pages),
        blank_page_count=len(blank_pages),
        native_text_pages=native_pages,
        selective_ocr_pages=ocr_pages,
        blank_pages=blank_pages,
        ocr_reasons_by_page=ocr_reasons,
        total_non_ws_chars=total_chars,
        avg_non_ws_chars_per_page=round(total_chars / page_count, 2),
        pages_with_images_count=pages_with_images,
        max_image_coverage_ratio=round(max_img_cov, 4),
    )


class _RegistryFile(BaseModel):
    path: str
    sha256: str


class _RegistryDataset(BaseModel):
    dataset_id: str
    files: list[_RegistryFile]


class _DatasetRegistryManifest(BaseModel):
    datasets: list[_RegistryDataset]


def _active_redbook_pdfs(repo_root: Path, dataset_version: str) -> list[tuple[Path, str]]:
    """Resolve the active Redbooks PDF paths and expected SHA-256 digests from manifest."""
    registry_path = repo_root / "data" / "manifests" / dataset_version / "registry.json"
    registry = _DatasetRegistryManifest.model_validate(
        json.loads(registry_path.read_text(encoding="utf-8"))
    )
    for ds in registry.datasets:
        if ds.dataset_id == "ibm_redbooks_pdfs":
            return sorted(
                ((repo_root / f.path, f.sha256) for f in ds.files),
                key=lambda item: item[0].name,
            )
    raise ValueError(f"ibm_redbooks_pdfs dataset missing from {registry_path}")


def run_pdf_audit(
    config_path: Path,
    output_path: Path,
    *,
    repo_root: Path | None = None,
) -> PDFTextAuditReport:
    """Run deterministic native-text audit across all registered Redbooks PDFs and save JSON."""
    root = (repo_root or Path.cwd()).resolve()
    cfg_abs = config_path if config_path.is_absolute() else (root / config_path)
    cfg = load_ingestion_config(cfg_abs)
    pdf_entries = _active_redbook_pdfs(root, cfg.dataset_version)

    doc_audits: list[PDFDocumentAudit] = []
    for pdf_path, expected_sha in pdf_entries:
        if not pdf_path.is_file():
            raise FileNotFoundError(f"Registered PDF not found: {pdf_path}")
        audit = audit_pdf_file(pdf_path, cfg.audit_thresholds, repo_root=root)
        if audit.sha256 != expected_sha:
            raise ValueError(
                f"SHA-256 mismatch for {pdf_path.name}: got {audit.sha256}, manifest={expected_sha}"
            )
        doc_audits.append(audit)

    total_pages = sum(d.page_count for d in doc_audits)
    total_native = sum(d.native_text_count for d in doc_audits)
    total_ocr = sum(d.selective_ocr_count for d in doc_audits)
    total_blank = sum(d.blank_page_count for d in doc_audits)
    ocr_rate = round((total_ocr / total_pages) * 100.0, 2) if total_pages else 0.0

    rel_cfg = (
        str(cfg_abs.relative_to(root)) if cfg_abs.is_relative_to(root) else str(cfg_abs)
    )
    report = PDFTextAuditReport(
        report_version="v1",
        generated_at=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        config_path=rel_cfg,
        config_sha256=sha256_file(cfg_abs),
        dataset_version=cfg.dataset_version,
        thresholds=cfg.audit_thresholds,
        total_pdfs=len(doc_audits),
        total_pages=total_pages,
        total_native_text_pages=total_native,
        total_selective_ocr_pages=total_ocr,
        total_blank_pages=total_blank,
        ocr_rate_pct=ocr_rate,
        documents=doc_audits,
        notes=[
            "Pages classified 'selective_ocr' trigger Docling OCR (do_ocr=True) only in those isolated page batches; 'native_text' pages run Docling layout+table extraction with do_ocr=False.",
            "Pages classified 'blank_or_minimal' contain neither sufficient native text nor significant embedded imagery and emit explicit blank-page markers without wasting OCR cycles.",
        ],
    )

    out_abs = output_path if output_path.is_absolute() else (root / output_path)
    out_abs.parent.mkdir(parents=True, exist_ok=True)
    tmp_out = out_abs.with_suffix(".json.tmp")
    tmp_out.write_text(json.dumps(report.model_dump(), indent=2) + "\n", encoding="utf-8")
    tmp_out.replace(out_abs)
    return report


def verify_pdf_audit(
    report_path: Path,
    *,
    repo_root: Path | None = None,
) -> PDFTextAuditReport:
    """Strictly read-only verification of an existing PDF native-text audit report."""
    root = (repo_root or Path.cwd()).resolve()
    rep_abs = report_path if report_path.is_absolute() else (root / report_path)
    if not rep_abs.is_file():
        raise FileNotFoundError(f"PDF audit report not found: {rep_abs}")

    report = PDFTextAuditReport.model_validate(json.loads(rep_abs.read_text(encoding="utf-8")))

    cfg_abs = root / report.config_path
    if cfg_abs.is_file() and sha256_file(cfg_abs) != report.config_sha256:
        raise ValueError(
            f"Config SHA-256 mismatch for {report.config_path}: report is stale vs config."
        )

    registered = {p.name: (p, sha) for p, sha in _active_redbook_pdfs(root, report.dataset_version)}
    reported_ids = [d.doc_id for d in report.documents]
    if sorted(reported_ids) != sorted(registered.keys()):
        raise ValueError(
            f"Report PDF set {sorted(reported_ids)} does not match registry {sorted(registered.keys())}."
        )

    for doc_audit in report.documents:
        pdf_path, manifest_sha = registered[doc_audit.doc_id]
        if not pdf_path.is_file():
            raise FileNotFoundError(f"Missing PDF on disk: {pdf_path}")
        actual_sha = sha256_file(pdf_path)
        if actual_sha != manifest_sha or actual_sha != doc_audit.sha256:
            raise ValueError(f"SHA-256 mismatch for {doc_audit.doc_id}.")
        with pymupdf.open(pdf_path) as pdf:
            if pdf.page_count != doc_audit.page_count:
                raise ValueError(
                    f"Page count mismatch for {doc_audit.doc_id}: "
                    f"report={doc_audit.page_count}, actual={pdf.page_count}"
                )

    if report.total_pdfs != len(report.documents):
        raise ValueError("total_pdfs mismatch.")
    if report.total_pages != sum(d.page_count for d in report.documents):
        raise ValueError("total_pages mismatch.")
    if report.total_native_text_pages != sum(d.native_text_count for d in report.documents):
        raise ValueError("total_native_text_pages mismatch.")
    if report.total_selective_ocr_pages != sum(d.selective_ocr_count for d in report.documents):
        raise ValueError("total_selective_ocr_pages mismatch.")
    if report.total_blank_pages != sum(d.blank_page_count for d in report.documents):
        raise ValueError("total_blank_pages mismatch.")

    return report


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for PDF native-text audit generation and read-only verification."""
    parser = argparse.ArgumentParser(
        description="Audit IBM Redbooks PDFs for native-text availability and verify audit reports."
    )
    parser.add_argument("--verify", action="store_true", help="Verify an existing audit report read-only.")
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("reports/pdf_text_audit.json"),
        help="Path to audit report when verifying.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("configs/ingestion.v1.yaml"),
        help="Ingestion config path when running the audit.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/pdf_text_audit.json"),
        help="Output audit report JSON path.",
    )
    args = parser.parse_args(argv)

    if args.verify:
        report = verify_pdf_audit(args.report)
        summary = {
            "status": "verified",
            "report": str(args.report),
            "dataset_version": report.dataset_version,
            "total_pdfs": report.total_pdfs,
            "total_pages": report.total_pages,
            "total_native_text_pages": report.total_native_text_pages,
            "total_selective_ocr_pages": report.total_selective_ocr_pages,
            "total_blank_pages": report.total_blank_pages,
            "ocr_rate_pct": report.ocr_rate_pct,
        }
        print(json.dumps(summary, indent=2))
        return 0

    report = run_pdf_audit(args.config, args.output)
    print(
        json.dumps(
            {
                "status": "generated",
                "output": str(args.output),
                "total_pdfs": report.total_pdfs,
                "total_pages": report.total_pages,
                "total_native_text_pages": report.total_native_text_pages,
                "total_selective_ocr_pages": report.total_selective_ocr_pages,
                "total_blank_pages": report.total_blank_pages,
                "ocr_rate_pct": report.ocr_rate_pct,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
