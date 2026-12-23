"""Bounded multi-format ingestion verification runner across real TechAssist corpora."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from techassist.ingestion.audit_pdfs import verify_pdf_audit
from techassist.ingestion.pipeline import IngestionPipeline


def run_bounded_verification(
    config_path: Path = Path("configs/ingestion.v1.yaml"),
    output_path: Path = Path("reports/ingestion_verification.json"),
) -> dict[str, Any]:
    """Execute bounded real verification across PDF (V0 & V1), TXT, HTML, and Markdown."""
    audit_report = verify_pdf_audit(Path("reports/pdf_text_audit.json"))

    results: dict[str, Any] = {
        "report_version": "v1",
        "config_path": str(config_path),
        "pdf_audit_summary": {
            "total_pdfs": audit_report.total_pdfs,
            "total_pages": audit_report.total_pages,
            "total_native_text_pages": audit_report.total_native_text_pages,
            "total_selective_ocr_pages": audit_report.total_selective_ocr_pages,
            "total_blank_pages": audit_report.total_blank_pages,
            "ocr_rate_pct": audit_report.ocr_rate_pct,
        },
        "runs": {},
    }

    datapower_pdf = Path(
        "IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf"
    )

    # 1. PDF V0 (PyMuPDF): full 300-page DataPower PDF + resume proof
    v0_pdf = IngestionPipeline(config_path, profile_name="v0_control")
    r_v0_1 = v0_pdf.ingest_redbooks_pdfs(pdf_paths=[datapower_pdf])
    r_v0_2 = v0_pdf.ingest_redbooks_pdfs(pdf_paths=[datapower_pdf])
    results["runs"]["pdf_v0_pymupdf_300p"] = {
        "first_run": r_v0_1.model_dump(),
        "resume_run": r_v0_2.model_dump(),
    }

    # 2. PDF V1 (Docling): bounded 10-page slice (pages 1..10 covers native_text, blank, and selective_ocr page 7)
    v1_pdf = IngestionPipeline(config_path, profile_name="v1_baseline")
    r_v1_1 = v1_pdf.ingest_redbooks_pdfs(
        pdf_paths=[datapower_pdf], start_page=1, max_pages_per_pdf=10
    )
    r_v1_2 = v1_pdf.ingest_redbooks_pdfs(
        pdf_paths=[datapower_pdf], start_page=1, max_pages_per_pdf=10
    )
    results["runs"]["pdf_v1_docling_10p_slice"] = {
        "first_run": r_v1_1.model_dump(),
        "resume_run": r_v1_2.model_dump(),
    }

    # 3. TXT (nvidia_techqa_rag_eval_corpus): bounded 500 real technotes in 2x250 batches + resume
    v1_txt = IngestionPipeline(config_path, profile_name="v1_baseline")
    r_txt_1 = v1_txt.ingest_techqa_corpus(limit=500, batch_size=250)
    r_txt_2 = v1_txt.ingest_techqa_corpus(limit=500, batch_size=250)
    results["runs"]["txt_techqa_500docs"] = {
        "first_run": r_txt_1.model_dump(),
        "resume_run": r_txt_2.model_dump(),
    }

    # 4. HTML (full 1,144 watsonxDocsQA corpus) + resume
    r_html_1 = v1_txt.ingest_watsonx_corpus(format_override="html", batch_size=250)
    r_html_2 = v1_txt.ingest_watsonx_corpus(format_override="html", batch_size=250)
    results["runs"]["html_watsonx_full_1144docs"] = {
        "first_run": r_html_1.model_dump(),
        "resume_run": r_html_2.model_dump(),
    }

    # 5. Markdown (full 1,144 watsonxDocsQA corpus) + resume
    r_md_1 = v1_txt.ingest_watsonx_corpus(format_override="markdown", batch_size=250)
    r_md_2 = v1_txt.ingest_watsonx_corpus(format_override="markdown", batch_size=250)
    results["runs"]["markdown_watsonx_full_1144docs"] = {
        "first_run": r_md_1.model_dump(),
        "resume_run": r_md_2.model_dump(),
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = output_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    tmp.replace(output_path)
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run bounded multi-format ingestion verification.")
    parser.add_argument("--config", type=Path, default=Path("configs/ingestion.v1.yaml"))
    parser.add_argument(
        "--output", type=Path, default=Path("reports/ingestion_verification.json")
    )
    args = parser.parse_args(argv)
    res = run_bounded_verification(args.config, args.output)
    compact = {
        k: {
            "first_docs": v["first_run"]["documents_loaded_total"],
            "first_batches_exec": v["first_run"]["batches_executed"],
            "resume_batches_skipped": v["resume_run"]["batches_skipped_resumed"],
            "first_wall_s": v["first_run"]["wall_time_s"],
            "resume_wall_s": v["resume_run"]["wall_time_s"],
            "evidence_check": v["first_run"]["evidence_check"],
        }
        for k, v in res["runs"].items()
    }
    print(json.dumps(compact, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
