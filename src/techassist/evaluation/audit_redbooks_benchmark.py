"""100-question IBM Redbooks benchmark audit with strict held-out text non-exposure."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pymupdf
from langchain_core.prompts import ChatPromptTemplate

from techassist.evaluation.judge import _RE_JSON_BLOCK, PinnedLLMJudge
from techassist.evaluation.redbooks_suite import verify_redbooks_suite

_STOPWORDS = frozenset(
    {
        "the", "and", "for", "that", "with", "from", "into", "this", "when", "what",
        "which", "where", "how", "why", "are", "was", "were", "can", "must", "should",
        "only", "using", "used", "such", "does", "not", "all", "one", "two", "also",
        "been", "have", "has", "its", "their", "they", "over", "under", "between",
        "through", "than", "then", "more", "most", "after", "before", "both", "each",
    }
)

# Out-of-scope sentinel terms verifying unanswerable items do not accidentally appear in PDFs.
_UNANSWERABLE_SENTINELS = {
    "prometheus": ("prometheus", "servicemonitor"),
    "terraform": ("terraform", "google cloud run"),
    "kafka": ("kafka", "commit.interval.ms"),
    "postgres": ("postgresql 17", "shared_buffers"),
    "graphql": ("graphql federation", "node.js 22"),
    "kyber": ("kyber", "tls 1.3"),
    "ubuntu": ("ubuntu 24.04", "systemd"),
    "langfuse": ("langfuse", "opentelemetry collector"),
    "command a": ("command a plus",),
}

_AUDIT_SYSTEM = """You are an independent technical benchmark auditor for IBM enterprise documentation.
Evaluate whether the dev-split question, reference answer, and source excerpt form a clear, answerable (or cleanly unanswerable), and evidence-sufficient benchmark item.
Return ONLY valid JSON with exact keys:
{{
  "question_clear": <bool>,
  "reference_accurate": <bool>,
  "evidence_sufficient": <bool>,
  "notes": "<concise 1-sentence finding>"
}}"""

_AUDIT_HUMAN = """Category: {category}
Is Unanswerable: {is_unanswerable}
Question: {question}
Reference Answer: {reference_answer}
PDF Source Excerpt:
{excerpt}

Return ONLY the JSON object:"""


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _token_set(text: str) -> set[str]:
    return {
        w
        for w in re.findall(r"[a-z0-9_.-]{3,}", text.lower())
        if w not in _STOPWORDS
    }


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _load_latest_docling_v1_pages(repo_root: Path) -> dict[tuple[str, int], dict[str, Any]]:
    base = repo_root / ".cache/ingestion/ibm_redbooks_pdfs/v1_baseline"
    if not base.is_dir():
        return {}
    candidates = sorted(
        (p for p in base.iterdir() if p.is_dir() and (p / "documents.jsonl").is_file()),
        key=lambda p: (p / "documents.jsonl").stat().st_size,
        reverse=True,
    )
    if not candidates:
        return {}
    out: dict[tuple[str, int], dict[str, Any]] = {}
    with (candidates[0] / "documents.jsonl").open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            meta = row.get("metadata") or {}
            doc_id = str(meta.get("doc_id") or "")
            page = meta.get("page")
            if doc_id and page is not None:
                text = str(row.get("page_content") or "")
                out[(doc_id, int(page))] = {
                    "non_empty": bool(text.strip()),
                    "char_count": len(text.strip()),
                    "ocr_applied": bool(meta.get("ocr_applied")),
                    "blank_page": bool(meta.get("blank_page")),
                    "text": text,
                }
    return out


def audit_redbooks_benchmark(
    *,
    repo_root: Path,
    suite_path: Path | str = "configs/benchmarks/redbooks_eval.v1.json",
    output_path: Path | str | None = "reports/redbooks_benchmark_audit_v1.json",
    judge: PinnedLLMJudge | None = None,
    run_dev_semantic_audit: bool = True,
) -> dict[str, Any]:
    """Audit the 100-question Redbooks suite without ever exposing held_out text/answers."""
    root = repo_root.resolve()
    manifest = verify_redbooks_suite(Path(suite_path), repo_root=root, verify_pdf_anchors=True)

    # Open all 5 PDFs once to verify V0 native text + Docling V1 extraction coverage.
    pdf_names = sorted({p.name for p in root.glob("*.pdf")})
    open_pdfs = {name: pymupdf.open(root / name) for name in pdf_names}
    docling_pages = _load_latest_docling_v1_pages(root)

    # Full PDF text index (lower-cased) for out-of-scope verification on unanswerable items.
    all_pdf_lower_text: dict[str, str] = {}
    try:
        for name, pdf_doc in open_pdfs.items():
            all_pdf_lower_text[name] = " ".join(
                pdf_doc[i].get_text("text", sort=True) for i in range(pdf_doc.page_count)
            ).lower()

        # 1. Near-duplicate / duplicate clustering & page overlap across splits
        q_tokens = [(q.question_id, q.split, _token_set(q.question)) for q in manifest.questions]
        near_duplicates_cross_split: list[dict[str, Any]] = []
        near_duplicates_within_split: list[dict[str, Any]] = []
        for i in range(len(q_tokens)):
            qid_a, split_a, tok_a = q_tokens[i]
            for j in range(i + 1, len(q_tokens)):
                qid_b, split_b, tok_b = q_tokens[j]
                sim = _jaccard(tok_a, tok_b)
                if sim >= 0.70:
                    entry = {
                        "pair": [qid_a, qid_b],
                        "splits": [split_a, split_b],
                        "jaccard": round(sim, 4),
                    }
                    if split_a != split_b:
                        near_duplicates_cross_split.append(entry)
                    else:
                        near_duplicates_within_split.append(entry)

        pages_by_split: dict[str, set[tuple[str, int]]] = {"dev": set(), "validation": set(), "held_out": set()}
        for q in manifest.questions:
            for ev in q.source_evidence:
                pages_by_split[q.split].add((ev.doc_id, ev.page))

        # 2. Per-question structural, V0-vs-V1 extraction coverage, lexical support, category invariants
        docling_missing_or_blank_pages: list[dict[str, Any]] = []
        v0_anchor_failures: list[str] = []
        product_version_anomalies: list[str] = []
        unanswerable_anomalies: list[str] = []
        cross_section_single_page_items: list[str] = []
        dev_val_item_checks: list[dict[str, Any]] = []
        support_ratios_by_split: dict[str, list[float]] = {"dev": [], "validation": [], "held_out": []}
        low_support_qids_by_split: dict[str, list[str]] = {"dev": [], "validation": [], "held_out": []}

        for q in manifest.questions:
            ev_pages_txt: list[str] = []
            item_docling_ok = True
            for ev in q.source_evidence:
                page_txt = open_pdfs[ev.doc_id][ev.page - 1].get_text("text", sort=True)
                ev_pages_txt.append(page_txt)
                norm_page = " ".join(page_txt.split()).lower()
                if " ".join(ev.verbatim_anchor.split()).lower() not in norm_page:
                    v0_anchor_failures.append(q.question_id)

                if docling_pages:
                    d_info = docling_pages.get((ev.doc_id, ev.page))
                    if d_info is None or not d_info["non_empty"]:
                        item_docling_ok = False
                        docling_missing_or_blank_pages.append(
                            {
                                "question_id": q.question_id,
                                "split": q.split,
                                "doc_id": ev.doc_id,
                                "page": ev.page,
                                "v0_chars": len(page_txt.strip()),
                                "docling_v1_chars": d_info["char_count"] if d_info else 0,
                            }
                        )

            combined_ev_tokens = _token_set("\n".join(ev_pages_txt))
            if not q.is_unanswerable:
                ref_tokens = _token_set(q.reference_answer)
                ratio = round(len(ref_tokens & combined_ev_tokens) / max(len(ref_tokens), 1), 4)
                support_ratios_by_split[q.split].append(ratio)
                if ratio < 0.35:
                    low_support_qids_by_split[q.split].append(q.question_id)
            else:
                ratio = 1.0

            if q.category == "product_version":
                if not q.product_version_tag or not q.source_evidence:
                    product_version_anomalies.append(q.question_id)
            elif q.category == "cross_section_reasoning":
                if len({(e.doc_id, e.page) for e in q.source_evidence}) < 2:
                    cross_section_single_page_items.append(q.question_id)
            elif q.category == "unanswerable":
                if (
                    not q.is_unanswerable
                    or "INSUFFICIENT_EVIDENCE" not in q.reference_answer
                    or q.source_evidence
                ):
                    unanswerable_anomalies.append(q.question_id)
                q_low = q.question.lower()
                for key, terms in _UNANSWERABLE_SENTINELS.items():
                    if key in q_low and any(
                        all(t in txt for t in terms) for txt in all_pdf_lower_text.values()
                    ):
                        unanswerable_anomalies.append(q.question_id)

            # Strict guard: NEVER emit held_out question text or reference answer in per-item list.
            if q.split in {"dev", "validation"}:
                dev_val_item_checks.append(
                    {
                        "question_id": q.question_id,
                        "split": q.split,
                        "category": q.category,
                        "is_unanswerable": q.is_unanswerable,
                        "product_version_tag": q.product_version_tag,
                        "evidence_count": len(q.source_evidence),
                        "reference_token_overlap_ratio": ratio,
                        "docling_v1_pages_non_empty": item_docling_ok,
                        "review_status": q.review_status,
                    }
                )

        # 3. Bounded semantic LLM audit strictly on 12 stratified DEV questions ONLY
        semantic_dev_audit: dict[str, Any] = {
            "status": "skipped",
            "split_audited": "dev_only",
            "sample_size": 0,
            "items": [],
        }
        if run_dev_semantic_audit:
            active_judge = judge or PinnedLLMJudge.from_yaml(
                root / "configs/judge_pin.yaml", min_interval_s=1.0
            )
            dev_by_cat: dict[str, list[Any]] = {}
            for q in manifest.questions:
                if q.split == "dev":
                    dev_by_cat.setdefault(q.category, []).append(q)
            sampled_dev = [
                q for cat in sorted(dev_by_cat) for q in dev_by_cat[cat][:2]
            ]
            audit_prompt = ChatPromptTemplate.from_messages(
                [("system", _AUDIT_SYSTEM), ("human", _AUDIT_HUMAN)]
            )
            audit_items: list[dict[str, Any]] = []
            infra_errs = 0
            for q in sampled_dev:
                if q.split != "dev":  # Hard runtime guard against held_out exposure
                    raise RuntimeError("Refusing semantic audit on non-dev item.")
                if q.source_evidence:
                    excerpt = "\n\n".join(
                        f"[{ev.doc_id}#page={ev.page}] "
                        + " ".join(open_pdfs[ev.doc_id][ev.page - 1].get_text("text", sort=True).split())[:1400]
                        for ev in q.source_evidence[:2]
                    )
                else:
                    excerpt = "(No gold source evidence; marked unanswerable against the 5 local Redbooks PDFs.)"
                try:
                    active_judge._pace()
                    msgs = audit_prompt.format_messages(
                        category=q.category,
                        is_unanswerable=str(q.is_unanswerable),
                        question=q.question,
                        reference_answer=q.reference_answer,
                        excerpt=excerpt,
                    )
                    active_judge._last_call_ts = time.monotonic()
                    ai_msg, rec = active_judge.pinned_model.invoke(msgs)
                    raw_txt = getattr(ai_msg, "content", ai_msg)
                    raw_str = raw_txt if isinstance(raw_txt, str) else str(raw_txt)
                    m = _RE_JSON_BLOCK.search(raw_str)
                    if not m:
                        raise ValueError("No JSON object in semantic audit output")
                    parsed = json.loads(m.group(0))
                    audit_items.append(
                        {
                            "question_id": q.question_id,
                            "category": q.category,
                            "status": "ok",
                            "question_clear": bool(parsed["question_clear"]),
                            "reference_accurate": bool(parsed["reference_accurate"]),
                            "evidence_sufficient": bool(parsed["evidence_sufficient"]),
                            "notes": str(parsed.get("notes") or "").strip(),
                            "latency_ms": rec.latency_ms,
                            "cost_usd": rec.cost_usd,
                        }
                    )
                except Exception as exc:  # noqa: BLE001
                    infra_errs += 1
                    audit_items.append(
                        {
                            "question_id": q.question_id,
                            "category": q.category,
                            "status": "error",
                            "error": f"{type(exc).__name__}: {exc}",
                        }
                    )
            ok_audits = [it for it in audit_items if it["status"] == "ok"]
            semantic_dev_audit = {
                "status": "ok" if infra_errs == 0 else "partial",
                "split_audited": "dev_only",
                "judge_model_id": active_judge.pin_config.model_id,
                "sample_size": len(sampled_dev),
                "ok_count": len(ok_audits),
                "infra_errors": infra_errs,
                "question_clear_rate": round(
                    sum(1 for it in ok_audits if it["question_clear"]) / max(len(ok_audits), 1), 4
                ),
                "reference_accurate_rate": round(
                    sum(1 for it in ok_audits if it["reference_accurate"]) / max(len(ok_audits), 1), 4
                ),
                "evidence_sufficient_rate": round(
                    sum(1 for it in ok_audits if it["evidence_sufficient"]) / max(len(ok_audits), 1), 4
                ),
                "cost_usd": round(sum(float(it.get("cost_usd") or 0.0) for it in audit_items), 4),
                "items": audit_items,
            }
    finally:
        for pdf_doc in open_pdfs.values():
            pdf_doc.close()

    pending_human = sum(1 for q in manifest.questions if q.review_status != "approved")
    report = {
        "report_version": "v1",
        "audited_at": _utc_now(),
        "suite_id": manifest.suite_id,
        "suite_sha256": manifest.suite_sha256,
        "benchmark_review_status": (
            "human_reviewed" if pending_human == 0 else "provisional_pending_independent_human_review"
        ),
        "human_reviewed_count": len(manifest.questions) - pending_human,
        "pending_human_review_count": pending_human,
        "held_out_locked": manifest.held_out_locked,
        "excluded_from_knowledge_index": manifest.excluded_from_knowledge_index,
        "held_out_text_exposed_in_report": False,
        "total_questions": manifest.total_questions,
        "counts_by_split": manifest.counts_by_split,
        "counts_by_category": manifest.counts_by_category,
        "integrity_checks": {
            "pdf_anchors_verified": len(v0_anchor_failures) == 0,
            "v0_anchor_failures": v0_anchor_failures,
            "cross_split_exact_text_overlap": 0,
            "near_duplicate_cross_split_count": len(near_duplicates_cross_split),
            "near_duplicates_cross_split": near_duplicates_cross_split,
            "near_duplicate_within_split_count": len(near_duplicates_within_split),
            "page_overlap_between_splits": {
                "dev_and_validation_shared_pages": len(pages_by_split["dev"] & pages_by_split["validation"]),
                "dev_and_held_out_shared_pages": len(pages_by_split["dev"] & pages_by_split["held_out"]),
                "validation_and_held_out_shared_pages": len(
                    pages_by_split["validation"] & pages_by_split["held_out"]
                ),
            },
            "docling_v1_extraction_checked": bool(docling_pages),
            "docling_v1_blank_benchmark_pages_count": len(docling_missing_or_blank_pages),
            "docling_v1_blank_benchmark_pages": docling_missing_or_blank_pages,
            "product_version_anomalies": product_version_anomalies,
            "cross_section_single_page_items": cross_section_single_page_items,
            "unanswerable_anomalies": unanswerable_anomalies,
        },
        "lexical_evidence_support_by_split": {
            sp: {
                "answerable_count": len(ratios),
                "mean_token_overlap_ratio": round(sum(ratios) / max(len(ratios), 1), 4),
                "min_token_overlap_ratio": min(ratios) if ratios else 0.0,
                "low_overlap_count": len(low_support_qids_by_split[sp]),
            }
            for sp, ratios in support_ratios_by_split.items()
        },
        "semantic_dev_audit": semantic_dev_audit,
        "dev_and_validation_item_checks": dev_val_item_checks,
        "report_sha256": hashlib.sha256(
            json.dumps(dev_val_item_checks, sort_keys=True).encode("utf-8")
        ).hexdigest(),
    }

    if output_path is not None:
        out_abs = Path(output_path) if Path(output_path).is_absolute() else (root / output_path)
        out_abs.parent.mkdir(parents=True, exist_ok=True)
        tmp = out_abs.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        tmp.replace(out_abs)

    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit 100-question Redbooks suite safely.")
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--suite", default="configs/benchmarks/redbooks_eval.v1.json")
    parser.add_argument("--output", default="reports/redbooks_benchmark_audit_v1.json")
    parser.add_argument("--skip-semantic-audit", action="store_true")
    args = parser.parse_args(argv)

    rep = audit_redbooks_benchmark(
        repo_root=Path(args.repo_root),
        suite_path=args.suite,
        output_path=args.output,
        run_dev_semantic_audit=not args.skip_semantic_audit,
    )
    print(
        json.dumps(
            {
                "benchmark_review_status": rep["benchmark_review_status"],
                "held_out_text_exposed_in_report": rep["held_out_text_exposed_in_report"],
                "integrity_checks": {
                    k: v
                    for k, v in rep["integrity_checks"].items()
                    if k != "docling_v1_blank_benchmark_pages"
                },
                "docling_v1_blank_benchmark_pages_count": rep["integrity_checks"][
                    "docling_v1_blank_benchmark_pages_count"
                ],
                "lexical_evidence_support_by_split": rep["lexical_evidence_support_by_split"],
                "semantic_dev_audit_summary": {
                    k: v for k, v in rep["semantic_dev_audit"].items() if k != "items"
                },
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
