"""Redbooks V0 vs V1 Docling blank-page discrepancy audit CLI (TASK-READY-05, read-only)."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

RUNNING_HEADER_PATTERN = re.compile(r"^([ivxlcdm]+|\d+)\s+\S.+$", re.IGNORECASE)


def _load_pages_by_doc_and_page(jsonl_path: Path) -> dict[tuple[str, int], dict[str, Any]]:
    pages: dict[tuple[str, int], dict[str, Any]] = {}
    with jsonl_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if not s:
                continue
            row = json.loads(s)
            meta = row.get("metadata", {})
            doc_id = str(meta.get("doc_id") or "")
            page_no = int(meta.get("page") or 0)
            pages[(doc_id, page_no)] = row
    return pages


def _is_blank_row(row: dict[str, Any]) -> bool:
    meta = row.get("metadata", {})
    text = str(row.get("page_content") or "").strip()
    return bool(meta.get("blank_page")) or not text


def _classify_discrepancy_page(v0_text: str) -> str:
    cleaned = v0_text.strip()
    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    if len(lines) == 1 and len(lines[0]) <= 140 and RUNNING_HEADER_PATTERN.match(lines[0]):
        return "running_header_only_blank_verso"
    if len(cleaned) <= 200:
        return "short_non_header_fragment"
    return "substantive_text_loss"


def _resolve_redbooks_cache_paths(root: Path) -> tuple[Path, Path]:
    readiness_path = root / "reports" / "full_corpus_index_readiness.json"
    if readiness_path.is_file():
        rep = json.loads(readiness_path.read_text(encoding="utf-8"))
        v0_dir: Path | None = None
        v1_dir: Path | None = None
        for run in rep.get("runs", []):
            if run.get("corpus_id") != "ibm_redbooks_pdfs":
                continue
            art_key = str(run.get("artifact_key") or "")
            prof = str(run.get("ingestion_profile") or "")
            if prof == "v0_control" and art_key:
                v0_dir = root / ".cache" / "ingestion" / "ibm_redbooks_pdfs" / prof / art_key / "documents.jsonl"
            elif prof == "v1_baseline" and art_key:
                v1_dir = root / ".cache" / "ingestion" / "ibm_redbooks_pdfs" / prof / art_key / "documents.jsonl"
        if v0_dir and v1_dir and v0_dir.is_file() and v1_dir.is_file():
            return v0_dir, v1_dir

    v0_matches = sorted((root / ".cache" / "ingestion" / "ibm_redbooks_pdfs" / "v0_control").glob("*/documents.jsonl"))
    v1_matches = sorted((root / ".cache" / "ingestion" / "ibm_redbooks_pdfs" / "v1_baseline").glob("*/documents.jsonl"))
    if not v0_matches or not v1_matches:
        raise FileNotFoundError("Cached Redbooks V0/V1 documents.jsonl artifacts not found.")
    return v0_matches[-1], v1_matches[-1]


def audit_redbooks_blank_pages(
    *,
    repo_root: Path | None = None,
    v0_documents_path: Path | None = None,
    v1_documents_path: Path | None = None,
    redbooks_eval_path: Path = Path("configs/benchmarks/redbooks_eval.v1.json"),
    ocr_report_path: Path = Path("reports/selective_ocr_inspection_v1.json"),
    output_path: Path | None = Path("reports/redbooks_v0_v1_blank_page_audit.json"),
) -> dict[str, Any]:
    """Compare cached V0 PyMuPDF vs V1 Docling Redbooks page extractions without rebuilding indexes."""
    root = (repo_root or Path.cwd()).resolve()
    if v0_documents_path is not None and v1_documents_path is not None:
        v0_path, v1_path = v0_documents_path, v1_documents_path
    else:
        v0_path, v1_path = _resolve_redbooks_cache_paths(root)

    v0_pages = _load_pages_by_doc_and_page(v0_path)
    v1_pages = _load_pages_by_doc_and_page(v1_path)

    all_keys = sorted(set(v0_pages.keys()) | set(v1_pages.keys()))
    v0_blank = {k for k, row in v0_pages.items() if _is_blank_row(row)}
    v1_blank = {k for k, row in v1_pages.items() if _is_blank_row(row)}
    missing_in_v1 = sorted(set(v0_pages.keys()) - set(v1_pages.keys()))
    missing_in_v0 = sorted(set(v1_pages.keys()) - set(v0_pages.keys()))

    only_v1_blank = sorted((v1_blank - v0_blank) | set(missing_in_v1))
    only_v0_blank = sorted((v0_blank - v1_blank) | set(missing_in_v0))

    classifications: dict[str, int] = {
        "running_header_only_blank_verso": 0,
        "short_non_header_fragment": 0,
        "substantive_text_loss": 0,
    }
    by_doc: dict[str, int] = {}
    char_lengths: list[int] = []
    sample_by_doc: dict[str, dict[str, Any]] = {}
    discrepancy_records: list[dict[str, Any]] = []

    for doc_id, page_no in only_v1_blank:
        v0_row = v0_pages.get((doc_id, page_no), {})
        v1_row = v1_pages.get((doc_id, page_no), {})
        v0_text = str(v0_row.get("page_content") or "").strip()
        v1_meta = v1_row.get("metadata", {})
        cls_label = _classify_discrepancy_page(v0_text)
        classifications[cls_label] = classifications.get(cls_label, 0) + 1
        by_doc[doc_id] = by_doc.get(doc_id, 0) + 1
        char_len = len(v0_text)
        char_lengths.append(char_len)

        entry = {
            "doc_id": doc_id,
            "page": page_no,
            "v0_char_len": char_len,
            "v1_element_types": list(v1_meta.get("element_types") or []),
            "v1_ocr_applied": bool(v1_meta.get("ocr_applied", False)),
            "classification": cls_label,
            "v0_text_preview": v0_text.replace("\n", " ")[:180],
        }
        discrepancy_records.append(entry)
        if doc_id not in sample_by_doc:
            sample_by_doc[doc_id] = entry

    lengths_sorted = sorted(char_lengths)
    len_stats: dict[str, int | float | None] = (
        {
            "min": lengths_sorted[0],
            "p25": lengths_sorted[len(lengths_sorted) // 4],
            "median": lengths_sorted[len(lengths_sorted) // 2],
            "p75": lengths_sorted[(3 * len(lengths_sorted)) // 4],
            "max": lengths_sorted[-1],
            "mean": round(sum(lengths_sorted) / len(lengths_sorted), 2),
        }
        if lengths_sorted
        else {"min": None, "p25": None, "median": None, "p75": None, "max": None, "mean": None}
    )

    eval_abs = redbooks_eval_path if redbooks_eval_path.is_absolute() else (root / redbooks_eval_path)
    eval_ref_pages: set[tuple[str, int]] = set()
    if eval_abs.is_file():
        rb = json.loads(eval_abs.read_text(encoding="utf-8"))
        for q in rb.get("questions", []):
            for ev in q.get("source_evidence", []):
                if isinstance(ev, dict) and ev.get("doc_id") and ev.get("page") is not None:
                    eval_ref_pages.add((str(ev["doc_id"]), int(ev["page"])))

    ocr_abs = ocr_report_path if ocr_report_path.is_absolute() else (root / ocr_report_path)
    ocr_candidate_pages: set[tuple[str, int]] = set()
    if ocr_abs.is_file():
        ocr_rep = json.loads(ocr_abs.read_text(encoding="utf-8"))
        for item in ocr_rep.get("inspected_candidates", []):
            if item.get("doc_id") and item.get("page") is not None:
                ocr_candidate_pages.add((str(item["doc_id"]), int(item["page"])))

    benchmark_overlap_v1_blank = sorted(v1_blank & eval_ref_pages)
    benchmark_overlap_v0_blank = sorted(v0_blank & eval_ref_pages)
    ocr_candidate_overlap_only_v1_blank = sorted(set(only_v1_blank) & ocr_candidate_pages)

    meaningful_evidence_lost = (
        classifications["substantive_text_loss"] > 0
        or classifications["short_non_header_fragment"] > 0
        or len(benchmark_overlap_v1_blank) > 0
    )

    report = {
        "report_version": "v1",
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "corpus_id": "ibm_redbooks_pdfs",
        "dataset_version": "v1.1",
        "v0_documents_path": str(v0_path.relative_to(root))
        if v0_path.is_relative_to(root)
        else str(v0_path),
        "v1_documents_path": str(v1_path.relative_to(root))
        if v1_path.is_relative_to(root)
        else str(v1_path),
        "total_pages": len(all_keys),
        "v0_blank_count": len(v0_blank),
        "v1_blank_count": len(v1_blank),
        "both_blank_count": len(v0_blank & v1_blank),
        "v1_only_blank_count": len(only_v1_blank),
        "v0_only_blank_count": len(only_v0_blank),
        "missing_in_v1_count": len(missing_in_v1),
        "classification_counts": classifications,
        "v0_char_length_stats_on_v1_only_blank": len_stats,
        "counts_by_document": by_doc,
        "benchmark_reference_pages_checked": len(eval_ref_pages),
        "benchmark_page_overlap": len(benchmark_overlap_v1_blank),
        "benchmark_overlap_v0_blank": len(benchmark_overlap_v0_blank),
        "selective_ocr_candidates_overlap": len(ocr_candidate_overlap_only_v1_blank),
        "meaningful_evidence_lost": meaningful_evidence_lost,
        "index_rebuild_required": meaningful_evidence_lost,
        "root_cause": (
            "Docling V1 layout analysis strips single-line running page headers on intentionally "
            "blank verso/chapter-divider pages, whereas V0 PyMuPDF extracts those running headers "
            "('<page_num> <Book Title>', 48-100 chars) as standalone page text."
        ),
        "representative_samples_by_document": list(sample_by_doc.values()),
        "discrepancy_pages": discrepancy_records,
        "llm_calls": 0,
        "cost_usd": 0.0,
    }

    if output_path is not None:
        out_abs = output_path if output_path.is_absolute() else (root / output_path)
        out_abs.parent.mkdir(parents=True, exist_ok=True)
        tmp = out_abs.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, out_abs)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit Redbooks V0 vs V1 blank-page extractions.")
    parser.add_argument(
        "--output", type=Path, default=Path("reports/redbooks_v0_v1_blank_page_audit.json")
    )
    args = parser.parse_args(argv)
    rep = audit_redbooks_blank_pages(output_path=args.output)
    compact = {k: v for k, v in rep.items() if k != "discrepancy_pages"}
    compact["discrepancy_pages_count"] = len(rep["discrepancy_pages"])
    print(json.dumps(compact, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
