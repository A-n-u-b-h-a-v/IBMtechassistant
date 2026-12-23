"""Unit tests for manual selective-OCR inspection and audit-gated native text preservation."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pymupdf
import pytest

from techassist.ingestion.audit_pdfs import sha256_file
from techassist.ingestion.models import PDFDocumentAudit, PDFTextAuditReport
from techassist.ingestion.ocr_inspection import inspect_selective_ocr_candidates
from techassist.ingestion.pipeline import IngestionPipeline


def _build_test_pdf(pdf_path: Path) -> None:
    doc = pymupdf.open()
    # Page 1: TOC dot-leader page with 0 embedded images
    p1 = doc.new_page(width=595, height=842)
    p1.insert_text(
        (72, 72),
        "Contents\n"
        "1. Overview . . . . . . . . . . . . . . . . . . . . . 1\n"
        "2. Architecture . . . . . . . . . . . . . . . . . . . 5\n",
    )
    # Page 2: Clean native text page
    p2 = doc.new_page(width=595, height=842)
    p2.insert_text((72, 72), "Regular native text chapter describing DB2 buffer pools.")

    # Page 3: Embedded raster image with short caption
    p3 = doc.new_page(width=595, height=842)
    p3.insert_text((72, 72), "Figure 2-19 Screen capture")
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 200, 200), False)
    pix.clear_with(240)
    p3.insert_image(pymupdf.Rect(72, 120, 472, 520), pixmap=pix)
    doc.save(pdf_path)
    doc.close()


def _write_temp_audit_repo(repo_root: Path) -> tuple[Path, Path, str]:
    pdf_path = repo_root / "sample.pdf"
    _build_test_pdf(pdf_path)
    pdf_sha = sha256_file(pdf_path)

    (repo_root / "configs").mkdir(parents=True, exist_ok=True)
    (repo_root / "reports").mkdir(parents=True, exist_ok=True)
    cfg_path = repo_root / "configs" / "ingestion.v1.yaml"
    cfg_path.write_text(
        """ingestion_schema_version: v1
dataset_version: v1.1
datasets_config: configs/datasets.v1.1.yaml
pdf_audit_report: reports/pdf_text_audit.json
cache_root: .cache/ingestion
audit_thresholds:
  min_native_chars_for_text_page: 40
  min_alnum_ratio: 0.45
  min_image_coverage_for_ocr: 0.15
  image_dominant_coverage_threshold: 0.50
  image_dominant_max_chars: 150
profiles:
  v1_baseline:
    pdf_backend: docling
    pdf_ocr_mode: audit_gated
    pdf_batch_size_pages: 10
    do_table_structure: true
    watsonx_format: html
    doc_batch_size: 250
""",
        encoding="utf-8",
    )

    doc_audit = PDFDocumentAudit(
        doc_id="sample.pdf",
        path="sample.pdf",
        sha256=pdf_sha,
        page_count=3,
        native_text_count=1,
        selective_ocr_count=2,
        blank_page_count=0,
        native_text_pages=[2],
        selective_ocr_pages=[1, 3],
        blank_pages=[],
        ocr_reasons_by_page={
            1: "low_alnum_ratio",
            3: "image_dominant_sparse_text",
        },
        total_non_ws_chars=150,
        avg_non_ws_chars_per_page=50.0,
        pages_with_images_count=1,
        max_image_coverage_ratio=0.35,
    )
    audit_report = PDFTextAuditReport(
        report_version="v1",
        generated_at="2026-12-06T00:00:00Z",
        config_path="configs/ingestion.v1.yaml",
        config_sha256=sha256_file(cfg_path),
        dataset_version="v1.1",
        thresholds={
            "min_native_chars_for_text_page": 40,
            "min_alnum_ratio": 0.45,
            "min_image_coverage_for_ocr": 0.15,
            "image_dominant_coverage_threshold": 0.50,
            "image_dominant_max_chars": 150,
        },
        total_pdfs=1,
        total_pages=3,
        total_native_text_pages=1,
        total_selective_ocr_pages=2,
        total_blank_pages=0,
        ocr_rate_pct=66.67,
        documents=[doc_audit],
    )
    audit_path = repo_root / "reports" / "pdf_text_audit.json"
    audit_path.write_text(json.dumps(audit_report.model_dump(), indent=2), encoding="utf-8")
    return cfg_path, audit_path, sha256_file(audit_path)


def test_inspection_preserves_toc_native_text_without_mutating_audit(tmp_path: Path) -> None:
    cfg_path, audit_path, before_sha = _write_temp_audit_repo(tmp_path)

    def _fake_docling(_pdf: Path, page_no: int, do_ocr: bool) -> str:
        if page_no == 3 and do_ocr:
            return (
                "Figure 2-19 Screen capture\n"
                "DB2_PARALLEL_IO=ON NUM_IOCLEANERS=8 NUM_IOSERVERS=12 "
                "BUFFERPOOL IBMDEFAULTBP SIZE 50000 PAGESIZE 8192 AUTOMATIC"
            )
        return "Figure 2-19 Screen capture"

    insp_path = tmp_path / "reports" / "selective_ocr_inspection_v1.json"
    report = inspect_selective_ocr_candidates(
        repo_root=tmp_path,
        audit_report_path=audit_path,
        output_path=insp_path,
        docling_page_extractor=_fake_docling,
    )

    assert sha256_file(audit_path) == before_sha
    assert report.total_candidates_inspected == 2
    assert report.preserved_native_count == 1
    assert report.selective_ocr_enabled_count == 1
    assert report.preserved_native_pages_by_doc["sample.pdf"] == [1]
    assert report.verified_ocr_pages_by_doc["sample.pdf"] == [3]

    pipe = IngestionPipeline(cfg_path, profile_name="v1_baseline", repo_root=tmp_path)
    loaded_audits, combined_sha = pipe._load_pdf_audit()
    assert loaded_audits["sample.pdf"].native_text_pages == [1, 2]
    assert loaded_audits["sample.pdf"].selective_ocr_pages == [3]
    expected_combined = hashlib.sha256(
        f"{before_sha}:{sha256_file(insp_path)}".encode()
    ).hexdigest()
    assert combined_sha == expected_combined


def test_inspection_rejects_noisy_ocr_when_native_is_superior(tmp_path: Path) -> None:
    cfg_path, audit_path, _ = _write_temp_audit_repo(tmp_path)

    def _noisy_docling(_pdf: Path, _page_no: int, _do_ocr: bool) -> str:
        return "Figure 2-19"

    insp_path = tmp_path / "reports" / "selective_ocr_inspection_v1.json"
    report = inspect_selective_ocr_candidates(
        repo_root=tmp_path,
        audit_report_path=audit_path,
        output_path=insp_path,
        docling_page_extractor=_noisy_docling,
    )

    assert report.selective_ocr_enabled_count == 0
    assert report.verified_ocr_pages_by_doc["sample.pdf"] == []
    assert report.preserved_native_pages_by_doc["sample.pdf"] == [1, 3]

    # Mutating audit SHA should fail-closed instead of silently applying stale overrides.
    audit_path.write_text(
        audit_path.read_text(encoding="utf-8").replace('"total_pages": 3', '"total_pages": 3 '),
        encoding="utf-8",
    )
    pipe = IngestionPipeline(cfg_path, profile_name="v1_baseline", repo_root=tmp_path)
    with pytest.raises(ValueError, match="does not match current pdf_text_audit.json"):
        pipe._load_pdf_audit()
