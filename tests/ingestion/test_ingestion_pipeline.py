"""Unit and integration tests for configurable multi-format ingestion and PDF audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pymupdf
import pytest
from langchain_core.documents import Document

from techassist.ingestion.audit_pdfs import (
    audit_pdf_file,
    load_ingestion_config,
    verify_pdf_audit,
)
from techassist.ingestion.models import (
    EvidenceMetadata,
    IngestionConfig,
    PDFAuditThresholds,
    PDFDocumentAudit,
)
from techassist.ingestion.parsers import (
    DoclingPDFParser,
    HTMLDocumentParser,
    MarkdownDocumentParser,
    PyMuPDFParser,
    TextDocumentParser,
    plan_pdf_batches,
)
from techassist.ingestion.pipeline import (
    BenchmarkIsolationError,
    IngestionPipeline,
    assert_corpus_source_allowed,
    compute_artifact_identity,
    verify_evidence_preservation,
)


def _create_test_pdf(path: Path) -> Path:
    """Create a 4-page PDF with native text, blank, garbled, and image-only pages."""
    doc = pymupdf.open()

    # Page 1: native text
    p1 = doc.new_page()
    p1.insert_text(
        (72, 72),
        "WebSphere Application Server V8.5 Administration Guide\n"
        "Use wsadmin to inspect JDBC connection pool metrics and heap thresholds.",
    )

    # Page 2: blank page
    doc.new_page()

    # Page 3: garbled/non-alnum native text
    p3 = doc.new_page()
    p3.insert_text((72, 72), "............................................................ ::: --- ||| === /// *** ###")

    # Page 4: large embedded raster image with zero text -> selective_ocr
    p4 = doc.new_page()
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 200, 200), 0)
    pix.clear_with(128)
    p4.insert_image(pymupdf.Rect(50, 50, 500, 700), pixmap=pix)

    doc.save(path)
    doc.close()
    return path


def test_pdf_audit_classifies_native_ocr_and_blank_pages(tmp_path: Path) -> None:
    pdf_path = _create_test_pdf(tmp_path / "sample.pdf")
    audit = audit_pdf_file(pdf_path, PDFAuditThresholds(), repo_root=tmp_path)

    assert audit.page_count == 4
    assert audit.native_text_pages == [1]
    assert audit.blank_pages == [2]
    assert audit.selective_ocr_pages == [3, 4]
    assert audit.ocr_reasons_by_page[3] == "garbled_native_text"
    assert audit.ocr_reasons_by_page[4] == "low_native_text_with_images"


def test_plan_pdf_batches_respects_10_page_cap_and_ocr_gating() -> None:
    audit = PDFDocumentAudit(
        doc_id="demo.pdf",
        path="demo.pdf",
        sha256="a" * 64,
        page_count=25,
        native_text_count=22,
        selective_ocr_count=2,
        blank_page_count=1,
        native_text_pages=[i for i in range(1, 26) if i not in (2, 14, 15)],
        selective_ocr_pages=[14, 15],
        blank_pages=[2],
        ocr_reasons_by_page={14: "low_native_text_with_images", 15: "garbled_native_text"},
        total_non_ws_chars=5000,
        avg_non_ws_chars_per_page=200.0,
        pages_with_images_count=2,
        max_image_coverage_ratio=0.8,
    )
    batches = plan_pdf_batches(25, batch_size_pages=10, ocr_mode="audit_gated", audit=audit)

    assert batches == [
        {"page_start": 1, "page_end": 1, "do_ocr": False, "blank_only": False},
        {"page_start": 2, "page_end": 2, "do_ocr": False, "blank_only": True},
        {"page_start": 3, "page_end": 12, "do_ocr": False, "blank_only": False},
        {"page_start": 13, "page_end": 13, "do_ocr": False, "blank_only": False},
        {"page_start": 14, "page_end": 15, "do_ocr": True, "blank_only": False},
        {"page_start": 16, "page_end": 25, "do_ocr": False, "blank_only": False},
    ]
    for b in batches:
        assert (b["page_end"] - b["page_start"] + 1) <= 10


def test_docling_parser_extracts_structure_and_guards_page_numbers(tmp_path: Path) -> None:
    fake_pdf = tmp_path / "redbook.pdf"
    fake_pdf.write_bytes(b"%PDF-1.4 mock")

    header_item = SimpleNamespace(label=SimpleNamespace(value="section_header"), text="1.2 Tuning")
    table_item = SimpleNamespace(label=SimpleNamespace(value="table"))
    code_item = SimpleNamespace(label=SimpleNamespace(value="code"))
    caption_item = SimpleNamespace(label=SimpleNamespace(value="caption"))

    fake_dl_doc = MagicMock()
    fake_dl_doc.pages = {5: object(), 6: object()}
    fake_dl_doc.export_to_markdown.side_effect = lambda page_no: f"## 1.2 Tuning (p{page_no})\n| k | v |\n| --- | --- |"
    fake_dl_doc.iterate_items.side_effect = lambda page_no: (
        [(header_item, 1), (table_item, 1), (code_item, 1), (caption_item, 1)]
        if page_no == 5
        else [(header_item, 1)]
    )

    parser = DoclingPDFParser(do_table_structure=True)
    parser._converters[True] = MagicMock(return_value=SimpleNamespace(document=fake_dl_doc))
    parser._converters[True].convert.return_value = SimpleNamespace(document=fake_dl_doc)

    docs = parser.parse_batch(
        fake_pdf,
        corpus_id="ibm_redbooks_pdfs",
        dataset_version="v1.1",
        source_sha256="b" * 64,
        start_page=5,
        end_page=6,
        do_ocr=True,
    )
    assert [d.metadata["page"] for d in docs] == [5, 6]
    assert docs[0].metadata["evidence_id"] == "redbook.pdf#page=5"
    assert docs[0].metadata["ocr_applied"] is True
    assert docs[0].metadata["headings"] == ["1.2 Tuning"]
    assert docs[0].metadata["table_count"] == 1
    assert docs[0].metadata["code_block_count"] == 1
    assert docs[0].metadata["caption_count"] == 1

    # Out-of-range page numbers from Docling must fail explicitly.
    fake_dl_doc.pages = {1: object()}
    with pytest.raises(RuntimeError, match="out-of-range"):
        parser.parse_batch(
            fake_pdf,
            corpus_id="ibm_redbooks_pdfs",
            dataset_version="v1.1",
            source_sha256="b" * 64,
            start_page=5,
            end_page=5,
            do_ocr=True,
        )


def test_text_html_markdown_parsers_preserve_structure_and_evidence() -> None:
    sha = "c" * 64

    # 1. TXT (TechQA format)
    txt_raw = (
        "Title: IBM WebSphere Pool Hang\n\n"
        "Text:\nSUMMARY\nConnection pool exhaustion on WAS 8.5.\n\n"
        "RESOLVING THE PROBLEM\nIncrease maxConnections to 50."
    )
    txt_docs = TextDocumentParser().parse_text(
        txt_raw,
        doc_id="ibm123.txt",
        corpus_id="nvidia_techqa_rag_eval_corpus",
        dataset_version="v1.1",
        source_sha256=sha,
    )
    assert len(txt_docs) == 2
    assert txt_docs[0].metadata["section"] == "Summary"
    assert txt_docs[1].metadata["section"] == "Resolving The Problem"
    assert txt_docs[1].metadata["evidence_id"] == "ibm123.txt#section=resolving-the-problem&passage=p0002"

    # 2. HTML (tables, code, captions, strips scripts/nav)
    html_raw = """
    <html><head><title>DocTitle</title><script>alert(1)</script></head>
    <body>
      <nav>Sidebar noise</nav>
      <main>
        <h1>Overview</h1>
        <p>Intro text.</p>
        <h2>Parameters</h2>
        <table><caption>Table 1: Limits</caption><tr><th>Key</th><th>Val</th></tr><tr><td>max</td><td>10</td></tr></table>
        <pre>wsadmin.sh -lang jython</pre>
        <figcaption>Figure 1: Pool flow</figcaption>
      </main>
    </body></html>
    """
    html_docs = HTMLDocumentParser().parse_html(
        html_raw,
        doc_id="wx001",
        corpus_id="ibm_watsonx_docs_qa_corpus",
        dataset_version="v1.1",
        source_sha256=sha,
    )
    assert len(html_docs) == 2
    assert "Sidebar noise" not in html_docs[0].page_content
    assert "alert(1)" not in html_docs[0].page_content
    assert html_docs[1].metadata["headings"] == ["Overview", "Parameters"]
    assert html_docs[1].metadata["table_count"] == 1
    assert html_docs[1].metadata["code_block_count"] == 1
    assert html_docs[1].metadata["caption_count"] == 2
    assert "| Key | Val |" in html_docs[1].page_content

    # 3. Markdown (must NOT split '#' inside fenced code block)
    md_raw = (
        "# Setup\n"
        "Run script:\n"
        "```bash\n"
        "# comment inside code block\n"
        "export FOO=bar\n"
        "```\n\n"
        "## Matrix\n"
        "| A | B |\n"
        "| --- | --- |\n"
        "| 1 | 2 |\n"
        "Table 1: Example matrix\n"
    )
    md_docs = MarkdownDocumentParser().parse_markdown(
        md_raw,
        doc_id="md001",
        corpus_id="ibm_watsonx_docs_qa_corpus",
        dataset_version="v1.1",
        source_sha256=sha,
    )
    assert len(md_docs) == 2
    assert "# comment inside code block" in md_docs[0].page_content
    assert md_docs[0].metadata["code_block_count"] == 1
    assert md_docs[1].metadata["headings"] == ["Setup", "Matrix"]
    assert md_docs[1].metadata["table_count"] == 1
    assert md_docs[1].metadata["caption_count"] == 1

    ev = verify_evidence_preservation(txt_docs + html_docs + md_docs)
    assert ev["verified"] is True
    assert ev["document_count"] == 6


def test_resumable_pipeline_recovers_from_interruption_and_invalidates_on_config_change(
    tmp_path: Path,
) -> None:
    cfg_path = tmp_path / "ingestion.yaml"
    cfg_data = {
        "ingestion_schema_version": "v1",
        "dataset_version": "v1.1",
        "datasets_config": "configs/datasets.v1.1.yaml",
        "pdf_audit_report": "reports/pdf_text_audit.json",
        "cache_root": str(tmp_path / "cache"),
        "audit_thresholds": PDFAuditThresholds().model_dump(),
        "profiles": {
            "v0_control": {
                "pdf_backend": "pymupdf",
                "pdf_ocr_mode": "off",
                "pdf_batch_size_pages": 2,
                "do_table_structure": False,
                "watsonx_format": "document",
                "doc_batch_size": 2,
            },
            "v1_baseline": {
                "pdf_backend": "pymupdf",
                "pdf_ocr_mode": "off",
                "pdf_batch_size_pages": 2,
                "do_table_structure": True,
                "watsonx_format": "html",
                "doc_batch_size": 2,
            },
        },
    }
    import yaml

    cfg_path.write_text(yaml.safe_dump(cfg_data), encoding="utf-8")
    pdf_path = _create_test_pdf(tmp_path / "mini.pdf")

    pipe = IngestionPipeline(cfg_path, profile_name="v0_control", repo_root=tmp_path)
    with pytest.raises(RuntimeError, match="Simulated interruption"):
        pipe.ingest_redbooks_pdfs(pdf_paths=[pdf_path], fail_after_batches=1)

    # Inject a corrupted/uncommitted orphan line to confirm atomic recovery strips it.
    cache_dirs = list((tmp_path / "cache" / "ibm_redbooks_pdfs" / "v0_control").iterdir())
    assert len(cache_dirs) == 1
    jsonl_file = cache_dirs[0] / "documents.jsonl"
    with jsonl_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"batch_id": "uncommitted_orphan", "page_content": "bad", "metadata": {}}) + "\n")

    # Resume completes remaining 1 batch without re-running batch 1.
    resumed = pipe.ingest_redbooks_pdfs(pdf_paths=[pdf_path])
    assert resumed.batches_skipped_resumed == 1
    assert resumed.batches_executed == 1
    assert resumed.documents_loaded_total == 4

    # Third call skips all batches.
    cached = pipe.ingest_redbooks_pdfs(pdf_paths=[pdf_path])
    assert cached.batches_skipped_resumed == 2
    assert cached.batches_executed == 0

    # Changing config produces a distinct cache/artifact identity key.
    cfg_obj = IngestionConfig.model_validate(cfg_data)
    id1 = compute_artifact_identity(
        config=cfg_obj,
        profile_name="v1_baseline",
        profile=cfg_obj.profiles["v1_baseline"],
        corpus_id="ibm_redbooks_pdfs",
        parser_backend="docling",
        pdf_audit_sha256="0" * 64,
    )
    id2 = compute_artifact_identity(
        config=cfg_obj,
        profile_name="v1_baseline",
        profile=cfg_obj.profiles["v1_baseline"].model_copy(update={"pdf_batch_size_pages": 5}),
        corpus_id="ibm_redbooks_pdfs",
        parser_backend="docling",
        pdf_audit_sha256="0" * 64,
    )
    assert id1.artifact_key != id2.artifact_key


def test_benchmark_isolation_and_evidence_validation() -> None:
    with pytest.raises(BenchmarkIsolationError):
        assert_corpus_source_allowed("data/manifests/v1.1/splits/techqa_rag_eval_v1.1.json")
    with pytest.raises(BenchmarkIsolationError):
        assert_corpus_source_allowed(".cache/datasets/ibm_watsonx_docs_qa/question_answers")
    with pytest.raises(BenchmarkIsolationError):
        assert_corpus_source_allowed(".cache/datasets/nvidia_techqa_rag_eval/train.json")
    with pytest.raises(BenchmarkIsolationError):
        assert_corpus_source_allowed("corpus/foo.txt", corpus_id="techmanualqa_350_700")

    # Invalid PDF metadata (missing page) must fail validation.
    with pytest.raises(ValueError, match="page >= 1"):
        EvidenceMetadata(
            doc_id="bad.pdf",
            corpus_id="ibm_redbooks_pdfs",
            dataset_version="v1.1",
            source_format="pdf",
            evidence_id="bad.pdf#page=0",
            source_sha256="d" * 64,
            parser_backend="pymupdf",
            parser_version="1.28.2",
            ocr_applied=False,
            page=None,
        )

    # Duplicate evidence_id check must fail.
    meta = EvidenceMetadata(
        doc_id="a.txt",
        corpus_id="nvidia_techqa_rag_eval_corpus",
        dataset_version="v1.1",
        source_format="txt",
        evidence_id="a.txt#section=overview&passage=p0001",
        source_sha256="e" * 64,
        parser_backend="text_structured",
        parser_version="1.0",
        ocr_applied=False,
        section="Overview",
        passage_id="p0001",
    ).model_dump()
    with pytest.raises(ValueError, match="Duplicate evidence_id"):
        verify_evidence_preservation(
            [Document(page_content="one", metadata=meta), Document(page_content="two", metadata=meta)]
        )


def test_real_configs_audit_and_verification_artifacts_exist_and_are_valid() -> None:
    cfg = load_ingestion_config(Path("configs/ingestion.v1.yaml"))
    assert cfg.profiles["v0_control"].pdf_backend == "pymupdf"
    assert cfg.profiles["v1_baseline"].pdf_backend == "docling"
    assert cfg.profiles["v1_baseline"].pdf_batch_size_pages == 10
    assert cfg.profiles["v1_baseline"].pdf_ocr_mode == "audit_gated"

    audit = verify_pdf_audit(Path("reports/pdf_text_audit.json"))
    assert audit.total_pdfs == 5
    assert audit.total_pages == 3554

    ver_path = Path("reports/ingestion_verification.json")
    assert ver_path.is_file()
    ver = json.loads(ver_path.read_text(encoding="utf-8"))
    for key in (
        "pdf_v0_pymupdf_300p",
        "pdf_v1_docling_10p_slice",
        "txt_techqa_500docs",
        "html_watsonx_full_1144docs",
        "markdown_watsonx_full_1144docs",
    ):
        assert key in ver["runs"]
        assert ver["runs"][key]["first_run"]["evidence_check"]["verified"] is True
        assert ver["runs"][key]["resume_run"]["batches_executed"] == 0
        assert ver["runs"][key]["resume_run"]["batches_skipped_resumed"] >= 1


def test_pymupdf_parser_single_file(tmp_path: Path) -> None:
    pdf_path = _create_test_pdf(tmp_path / "mini.pdf")
    sha = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    docs = PyMuPDFParser().parse_page_range(
        pdf_path,
        corpus_id="ibm_redbooks_pdfs",
        dataset_version="v1.1",
        source_sha256=sha,
    )
    assert len(docs) == 4
    assert docs[0].metadata["evidence_id"] == "mini.pdf#page=1"
    assert docs[1].metadata["blank_page"] is True
