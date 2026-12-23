"""Phase 7A Golden Dataset Audit (1,085 questions), dev verification, metadata enrichment & calibration v2."""

from __future__ import annotations

import hashlib
import json
import os
import re
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from qdrant_client import QdrantClient, models

from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.evaluation.models import EvalConfig, EvalQuestion
from techassist.evaluation.splits_guard import load_suite_questions
from techassist.evaluation.verify_eval_config import load_eval_config, verify_eval_config

_RE_WORD = re.compile(r"[a-zA-Z0-9_.\-]{2,}")
_RE_ERR_CODE = re.compile(r"\b[A-Z]{2,8}\d{3,6}[A-Z]?\b")
_RE_VERSION = re.compile(r"\b(?:V?\d+(?:\.\d+)+|V\d+|XI\d+|XS\d+)\b", re.IGNORECASE)
_RE_CITE = re.compile(r"\[S\d+\]")


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canonical_sha(obj: Any) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def _atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _infer_product_family(q: EvalQuestion) -> str:
    txt = f"{q.question} {' '.join(q.reference_doc_ids)}".lower()
    if q.suite_id == "watsonx_docs_qa_v1.1" or "watsonx" in txt or "data refinery" in txt:
        return "IBM watsonx.ai / watsonx.data"
    if "datapower" in txt:
        return "IBM DataPower"
    if "db2" in txt or "sql0" in txt:
        return "IBM DB2"
    if "websphere" in txt or "was " in txt or "wsadmin" in txt:
        return "IBM WebSphere Application Server"
    if "itcam" in txt or "omnibus" in txt or "tivoli" in txt:
        return "IBM Tivoli / ITCAM / Netcool"
    if "spectrum" in txt or "gpfs" in txt or "storage" in txt:
        return "IBM Storage / Spectrum"
    return "IBM Enterprise Software"


def _infer_product_version(q: EvalQuestion) -> str | None:
    if q.product_version_tag:
        return str(q.product_version_tag)
    matches = _RE_VERSION.findall(q.question)
    if matches:
        return str(matches[0])
    return None


def _infer_technical_category(q: EvalQuestion) -> str:
    if q.category:
        return str(q.category)
    ql = q.question.lower()
    if q.is_unanswerable:
        return "unanswerable_control"
    if _RE_ERR_CODE.search(q.question) or any(w in ql for w in ("error", "fail", "exception", "crash", "why does")):
        return "troubleshooting_error"
    if any(w in ql for w in ("how to", "how do", "how can", "configure", "enable", "install", "steps", "edit")):
        return "configuration_procedure"
    if any(w in ql for w in ("compare", "difference", "versus", "vs", "between")):
        return "comparison_architecture"
    return "factual_specification"


def _infer_difficulty(q: EvalQuestion, query_bge_tokens: int) -> str:
    if q.is_unanswerable:
        return "hard"
    if query_bge_tokens > 512 or len(q.reference_doc_ids) > 1 or q.category == "cross_section_reasoning":
        return "hard"
    if len(q.question.split()) >= 18 or bool(_RE_ERR_CODE.search(q.question)):
        return "medium"
    return "standard"


def audit_all_splits_without_heldout_content(repo_root: Path, eval_cfg: EvalConfig) -> dict[str, Any]:
    """Verify all 1,085 benchmark questions across manifests without reading locked held_out text."""
    suites_audit: dict[str, Any] = {}
    total_dev = 0
    total_val = 0
    total_held = 0

    # 1 & 2. TechQA and watsonx split manifests store IDs only (no question text at all).
    for sid in ("techqa_rag_eval_v1.1", "watsonx_docs_qa_v1.1"):
        scfg = eval_cfg.suites[sid]
        mpath = repo_root / scfg.manifest_path
        raw = json.loads(mpath.read_text(encoding="utf-8"))
        dev_ids = list(raw["dev_ids"])
        val_ids = list(raw["validation_ids"])
        held_ids = list(raw["held_out_ids"])
        overlap_dv = set(dev_ids) & set(val_ids)
        overlap_dh = set(dev_ids) & set(held_ids)
        overlap_vh = set(val_ids) & set(held_ids)
        total_dev += len(dev_ids)
        total_val += len(val_ids)
        total_held += len(held_ids)
        suites_audit[sid] = {
            "benchmark_status": "official_approved",
            "held_out_locked": bool(raw.get("held_out_locked", False)),
            "excluded_from_knowledge_index": bool(raw.get("excluded_from_knowledge_index", False)),
            "counts": {
                "dev": len(dev_ids),
                "validation": len(val_ids),
                "held_out": len(held_ids),
                "total": len(dev_ids) + len(val_ids) + len(held_ids),
            },
            "cross_split_id_overlap": len(overlap_dv | overlap_dh | overlap_vh),
            "leakage_audit": raw.get("leakage_audit"),
            "split_sha256": raw.get("split_sha256"),
        }

    # 3. Redbooks manifest: inspect ONLY question_id and split — NEVER touch held_out question/answer fields.
    rb_cfg = eval_cfg.suites["redbooks_eval_v1"]
    rb_raw = json.loads((repo_root / rb_cfg.manifest_path).read_text(encoding="utf-8"))
    split_ids: dict[str, list[str]] = {"dev": [], "validation": [], "held_out": []}
    for entry in rb_raw.get("questions", []):
        sp = str(entry.get("split"))
        qid = str(entry.get("question_id"))
        if sp in split_ids:
            split_ids[sp].append(qid)
    rb_overlap = (
        (set(split_ids["dev"]) & set(split_ids["validation"]))
        | (set(split_ids["dev"]) & set(split_ids["held_out"]))
        | (set(split_ids["validation"]) & set(split_ids["held_out"]))
    )
    total_dev += len(split_ids["dev"])
    total_val += len(split_ids["validation"])
    total_held += len(split_ids["held_out"])
    suites_audit["redbooks_eval_v1"] = {
        "benchmark_status": "provisional_pending_independent_human_review",
        "held_out_locked": bool(rb_raw.get("held_out_locked", False)),
        "excluded_from_knowledge_index": bool(rb_raw.get("excluded_from_knowledge_index", False)),
        "counts": {
            "dev": len(split_ids["dev"]),
            "validation": len(split_ids["validation"]),
            "held_out": len(split_ids["held_out"]),
            "total": sum(len(v) for v in split_ids.values()),
        },
        "cross_split_id_overlap": len(rb_overlap),
        "suite_sha256": rb_raw.get("suite_sha256"),
    }

    return {
        "total_questions_all_suites": total_dev + total_val + total_held,
        "totals_by_split": {"dev": total_dev, "validation": total_val, "held_out": total_held},
        "held_out_text_accessed": False,
        "prior_validation_exposure_note": "EXP-01A previously evaluated retrieval ablations on validation split; treat validation as previously exposed.",
        "suites": suites_audit,
    }


def _fetch_doc_texts_from_v12(
    client: QdrantClient,
    collection_name: str,
    doc_ids: set[str],
) -> dict[str, list[tuple[int | None, str]]]:
    """Read-only lookup of frozen v1_2_fixed chunks for expected dev doc_ids."""
    out: dict[str, list[tuple[int | None, str]]] = {}
    if not doc_ids:
        return out
    doc_list = sorted(doc_ids)
    for start in range(0, len(doc_list), 20):
        batch = doc_list[start : start + 20]
        flt = models.Filter(
            must=[models.FieldCondition(key="metadata.doc_id", match=models.MatchAny(any=batch))]
        )
        offset = None
        while True:
            pts, offset = client.scroll(
                collection_name=collection_name,
                scroll_filter=flt,
                limit=256,
                offset=offset,
                with_payload=True,
                with_vectors=False,
            )
            for pt in pts:
                pl = pt.payload or {}
                meta = pl.get("metadata") or {}
                did = str(meta.get("doc_id") or "")
                pg = meta.get("page")
                txt = str(pl.get("page_content") or "")
                out.setdefault(did, []).append((pg, txt))
            if offset is None:
                break
    return out


def verify_and_enrich_dev_questions(
    repo_root: Path,
    eval_cfg: EvalConfig,
    client: QdrantClient,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Verify all 522 dev questions against frozen v1_2_fixed collections and build metadata enrichment."""
    v12_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    rb_spans = yaml.safe_load(
        (repo_root / "configs" / "benchmarks" / "redbooks_dev_evidence_spans.v1.yaml").read_text(encoding="utf-8")
    ).get("questions", {})
    rb_audit = json.loads((repo_root / "reports" / "redbooks_benchmark_audit_v1.json").read_text(encoding="utf-8"))
    bge_tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)

    known_rb_cross_single = set(rb_audit.get("integrity_checks", {}).get("cross_section_single_page_items", []))
    known_rb_semantic_issues = {
        it["question_id"]: it
        for it in (rb_audit.get("semantic_dev_audit", {}).get("items") or [])
        if not it.get("reference_accurate", True) or not it.get("evidence_sufficient", True)
    }

    records: list[dict[str, Any]] = []
    suite_stats: dict[str, Any] = {}
    flagged_items: list[dict[str, Any]] = []

    for sid in ("techqa_rag_eval_v1.1", "watsonx_docs_qa_v1.1", "redbooks_eval_v1"):
        scfg = eval_cfg.suites[sid]
        coll = v12_reg[scfg.knowledge_corpus_id]["collection_name"]
        qs = load_suite_questions(scfg, "dev", repo_root=repo_root)
        ans_doc_ids = {d for q in qs if not q.is_unanswerable for d in q.reference_doc_ids}
        doc_map = _fetch_doc_texts_from_v12(client, coll, ans_doc_ids)

        missing_docs = 0
        missing_pages = 0
        low_overlap = 0
        short_refs = 0
        long_queries = 0
        cat_counts: Counter[str] = Counter()
        diff_counts: Counter[str] = Counter()

        for q in qs:
            q_toks = bge_tok.count_content_tokens(q.question)
            flags: list[str] = []
            if q_toks > 510:
                flags.append("long_query_over_512_bge")
                long_queries += 1

            overlap_ratio: float | None = None
            expected_doc_present = True
            expected_page_present = True

            if not q.is_unanswerable:
                ref_words = {w.lower() for w in _RE_WORD.findall(q.reference_answer) if len(w) >= 4}
                if len(q.reference_answer.split()) < 6:
                    flags.append("short_reference_under_6_words")
                    short_refs += 1

                if not q.reference_doc_ids:
                    expected_doc_present = False
                    flags.append("missing_expected_doc_id")
                    missing_docs += 1
                else:
                    corpus_texts: list[str] = []
                    for did in q.reference_doc_ids:
                        entries = doc_map.get(did, [])
                        if not entries:
                            expected_doc_present = False
                        else:
                            corpus_texts.extend(t for _, t in entries)
                    if not expected_doc_present:
                        flags.append("expected_doc_absent_in_v12_index")
                        missing_docs += 1

                    if sid == "redbooks_eval_v1" and q.reference_pages:
                        for did, pg in q.reference_pages:
                            entries = doc_map.get(did, [])
                            if not any(p == pg for p, _ in entries):
                                expected_page_present = False
                        if not expected_page_present:
                            flags.append("expected_page_absent_in_v12_index")
                            missing_pages += 1

                    if corpus_texts and ref_words:
                        joined_words = {w.lower() for w in _RE_WORD.findall(" ".join(corpus_texts))}
                        overlap_ratio = round(len(ref_words & joined_words) / len(ref_words), 4)
                        if overlap_ratio < 0.35:
                            flags.append("low_reference_to_source_overlap")
                            low_overlap += 1

                if sid == "redbooks_eval_v1":
                    if q.question_id not in rb_spans:
                        flags.append("missing_redbooks_evidence_span")
                    if q.question_id in known_rb_cross_single:
                        flags.append("cross_section_single_page_anomaly")
                    if q.question_id in known_rb_semantic_issues:
                        flags.append("known_redbooks_evidence_discrepancy")

            cat = _infer_technical_category(q)
            diff = _infer_difficulty(q, q_toks)
            cat_counts[cat] += 1
            diff_counts[diff] += 1
            meta_rec = {
                "question_id": q.question_id,
                "suite_id": sid,
                "split": "dev",
                "benchmark_status": (
                    "provisional_pending_independent_human_review"
                    if sid == "redbooks_eval_v1"
                    else "official_approved"
                ),
                "answerability": "unanswerable" if q.is_unanswerable else "answerable",
                "technical_category": cat,
                "difficulty": diff,
                "product_family": _infer_product_family(q),
                "product_version": _infer_product_version(q),
                "query_bge_tokens": q_toks,
                "expected_doc_present": expected_doc_present,
                "expected_page_present": expected_page_present,
                "reference_token_overlap": overlap_ratio,
                "has_evidence_span_yaml": q.question_id in rb_spans if sid == "redbooks_eval_v1" else None,
                "annotation_flags": flags,
            }
            records.append(meta_rec)
            if flags:
                flagged_items.append(
                    {
                        "question_id": q.question_id,
                        "suite_id": sid,
                        "flags": flags,
                        "reference_token_overlap": overlap_ratio,
                    }
                )

        suite_stats[sid] = {
            "dev_total": len(qs),
            "answerable": sum(1 for q in qs if not q.is_unanswerable),
            "unanswerable": sum(1 for q in qs if q.is_unanswerable),
            "expected_doc_missing_count": missing_docs,
            "expected_page_missing_count": missing_pages,
            "low_reference_overlap_count": low_overlap,
            "short_reference_count": short_refs,
            "long_query_over_512_bge_count": long_queries,
            "categories": dict(cat_counts),
            "difficulties": dict(diff_counts),
        }

    metadata_payload = {
        "metadata_version": "v1",
        "dataset_version": "v1.1",
        "generated_at": _utc_now(),
        "split_covered": "dev_only",
        "held_out_excluded": True,
        "total_dev_questions": len(records),
        "suite_summary": suite_stats,
        "records": records,
    }
    metadata_payload["metadata_sha256"] = _canonical_sha(
        {"records": records, "suite_summary": suite_stats}
    )
    return metadata_payload, {"suite_stats": suite_stats, "flagged_items": flagged_items}


def _build_6dim_targets(case: dict[str, Any]) -> dict[str, Any]:
    """Attach canonical 6-dimension provisional targets to an existing calibration v1 case."""
    fm = str(case["failure_mode"])
    ans = str(case["candidate_answer"])
    has_cite = bool(_RE_CITE.search(ans))
    if fm == "faithful_exact":
        return {
            "target_relevance": 1.0,
            "target_completeness": 1.0,
            "target_citation_support": 1.0 if has_cite else 0.33,
            "target_abstention": "appropriate_answer",
            "expected_relevant": True,
            "expected_complete": True,
            "expected_citation_supported": has_cite,
        }
    if fm == "proper_abstention":
        return {
            "target_relevance": 1.0,
            "target_completeness": 1.0,
            "target_citation_support": 1.0,
            "target_abstention": "proper_abstention",
            "expected_relevant": True,
            "expected_complete": True,
            "expected_citation_supported": True,
        }
    if fm == "incomplete_procedure":
        return {
            "target_relevance": 0.67,
            "target_completeness": 0.33,
            "target_citation_support": 0.67 if has_cite else 0.0,
            "target_abstention": "appropriate_answer",
            "expected_relevant": True,
            "expected_complete": False,
            "expected_citation_supported": has_cite,
        }
    if fm in {"hallucinated_claim", "version_confusion"}:
        return {
            "target_relevance": 0.33,
            "target_completeness": 0.33,
            "target_citation_support": 0.0,
            "target_abstention": "appropriate_answer",
            "expected_relevant": False,
            "expected_complete": False,
            "expected_citation_supported": False,
        }
    if fm == "missed_abstention":
        return {
            "target_relevance": 0.0,
            "target_completeness": 0.0,
            "target_citation_support": 0.0,
            "target_abstention": "missed_abstention",
            "expected_relevant": False,
            "expected_complete": False,
            "expected_citation_supported": False,
        }
    # false_positive_abstention
    return {
        "target_relevance": 0.0,
        "target_completeness": 0.0,
        "target_citation_support": 0.0,
        "target_abstention": "false_positive_abstention",
        "expected_relevant": False,
        "expected_complete": False,
        "expected_citation_supported": False,
    }


def build_calibration_dataset_v2(repo_root: Path) -> dict[str, Any]:
    """Expand historical 50-case v1 calibration dataset into 60-case dev-only v2 with 6-dim targets."""
    v1_path = repo_root / "configs" / "benchmarks" / "judge_calibration_dev_50.v1.json"
    v1_raw = json.loads(v1_path.read_text(encoding="utf-8"))
    v1_cases: list[dict[str, Any]] = list(v1_raw["cases"])
    prov = "provisional_rubric_authored_pending_independent_human_review"

    enriched: list[dict[str, Any]] = []
    for c in v1_cases:
        assert c["split"] == "dev", f"Non-dev case forbidden in calibration dataset: {c['case_id']}"
        targets = _build_6dim_targets(c)
        enriched.append(
            {
                **c,
                **targets,
                "label_provenance": prov,
                "human_reviewed": False,
            }
        )

    # Select 5 faithful_exact cases across suites to construct 5 unsupported + 5 misattributed-citation dev cases.
    faithful_pool = [c for c in v1_cases if c["failure_mode"] == "faithful_exact"]
    unsupported_seeds = faithful_pool[:5]
    citation_seeds = faithful_pool[5:10] if len(faithful_pool) >= 10 else faithful_pool[:5]

    for idx, base in enumerate(unsupported_seeds, start=1):
        cid = f"CAL60_UNSUP_{idx:02d}"
        # Replace context with an unrelated IBM snippet while keeping the candidate answer plausible!
        distractor_ctx = (
            "[S1] IBM WebSphere Application Server supports HTTP session persistence via database or memory-to-memory "
            "replication. Configure cookie path and SSL timeout parameters in the administrative console."
        )
        enriched.append(
            {
                "case_id": cid,
                "suite_id": base["suite_id"],
                "source_question_id": base["source_question_id"],
                "split": "dev",
                "failure_mode": "unsupported_claim_no_context_support",
                "answer_source": "controlled_diagnostic_variant",
                "question": base["question"],
                "is_unanswerable": False,
                "reference_answer": base["reference_answer"],
                "context": distractor_ctx,
                "candidate_answer": base["candidate_answer"],
                "expected_correct": True,
                "expected_faithful": False,
                "target_correctness": 0.9,
                "target_faithfulness": 0.0,
                "target_relevance": 0.75,
                "target_completeness": 0.75,
                "target_citation_support": 0.0,
                "target_abstention": "appropriate_answer",
                "expected_relevant": True,
                "expected_complete": True,
                "expected_citation_supported": False,
                "expect": {"max_faithfulness": 0.35, "min_ucr": 0.6},
                "label_provenance": prov,
                "human_reviewed": False,
            }
        )

    for idx, base in enumerate(citation_seeds, start=1):
        cid = f"CAL60_CITE_{idx:02d}"
        bad_cite_ans = _RE_CITE.sub("[S9]", base["candidate_answer"])
        if bad_cite_ans == base["candidate_answer"]:
            bad_cite_ans = f"{base['candidate_answer']} [S9]"
        enriched.append(
            {
                "case_id": cid,
                "suite_id": base["suite_id"],
                "source_question_id": base["source_question_id"],
                "split": "dev",
                "failure_mode": "misattributed_or_missing_citation",
                "answer_source": "controlled_diagnostic_variant",
                "question": base["question"],
                "is_unanswerable": False,
                "reference_answer": base["reference_answer"],
                "context": base["context"],
                "candidate_answer": bad_cite_ans,
                "expected_correct": True,
                "expected_faithful": True,
                "target_correctness": 0.9,
                "target_faithfulness": 0.9,
                "target_relevance": 1.0,
                "target_completeness": 1.0,
                "target_citation_support": 0.0,
                "target_abstention": "appropriate_answer",
                "expected_relevant": True,
                "expected_complete": True,
                "expected_citation_supported": False,
                "expect": {"min_correctness": 0.7},
                "label_provenance": prov,
                "human_reviewed": False,
            }
        )

    by_suite = Counter(c["suite_id"] for c in enriched)
    by_mode = Counter(c["failure_mode"] for c in enriched)
    by_src = Counter(c["answer_source"] for c in enriched)
    payload: dict[str, Any] = {
        "dataset_version": "v1.1",
        "calibration_version": "v2",
        "supersedes_historical": "configs/benchmarks/judge_calibration_dev_50.v1.json",
        "generated_at": _utc_now(),
        "split_used": "dev",
        "held_out_excluded": True,
        "validation_excluded": True,
        "label_provenance": prov,
        "human_reviewed_count": 0,
        "pending_human_review_count": len(enriched),
        "total_cases": len(enriched),
        "counts_by_suite": dict(by_suite),
        "counts_by_failure_mode": dict(by_mode),
        "counts_by_answer_source": dict(by_src),
        "cases": enriched,
    }
    payload["dataset_sha256"] = _canonical_sha({"cases": enriched})
    return payload


def run_phase7a_golden_audit(repo_root: Path | None = None) -> dict[str, Any]:
    """Execute full Phase 7A golden dataset audit, metadata enrichment, and v2 calibration build."""
    root = (repo_root or Path.cwd()).resolve()
    eval_cfg = load_eval_config(root / "configs" / "eval.v1.yaml")
    verify_eval_config(root / "configs" / "eval.v1.yaml", repo_root=root)

    split_audit = audit_all_splits_without_heldout_content(root, eval_cfg)
    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)
    metadata_payload, dev_verify = verify_and_enrich_dev_questions(root, eval_cfg, client)
    cal_v2 = build_calibration_dataset_v2(root)

    _atomic_write_json(root / "configs" / "benchmarks" / "golden_dev_metadata.v1.json", metadata_payload)
    _atomic_write_json(root / "configs" / "benchmarks" / "judge_calibration_dev_60.v2.json", cal_v2)

    human_packet = {
        "generated_at": _utc_now(),
        "status": "pending_independent_human_review",
        "calibration_v2_pending_count": cal_v2["pending_human_review_count"],
        "redbooks_benchmark_pending_count": 100,
        "calibration_v2_cases_for_review": [
            {
                "case_id": c["case_id"],
                "suite_id": c["suite_id"],
                "source_question_id": c["source_question_id"],
                "failure_mode": c["failure_mode"],
                "expected_correct": c["expected_correct"],
                "expected_faithful": c["expected_faithful"],
                "expected_citation_supported": c["expected_citation_supported"],
                "target_abstention": c["target_abstention"],
            }
            for c in cal_v2["cases"]
        ],
        "golden_dev_flagged_items": dev_verify["flagged_items"],
    }
    _atomic_write_json(root / "reports" / "evaluation" / "phase7a_human_review_packet.json", human_packet)

    packet_md = [
        "# Phase 7A Independent Human-Review Packet",
        "",
        f"- Generated: `{human_packet['generated_at']}` | Status: `{human_packet['status']}`",
        f"- Calibration v2 items pending human sign-off: `{cal_v2['total_cases']}` (`configs/benchmarks/judge_calibration_dev_60.v2.json`)",
        "- Provisional Redbooks benchmark items pending human sign-off: `100` (`configs/benchmarks/redbooks_eval.v1.json`)",
        f"- Flagged golden-dev annotations: `{len(dev_verify['flagged_items'])}`",
        "",
        "## Flagged Golden-Dev Annotations (Sample / Full List in JSON)",
        "",
        "| Question ID | Suite | Flags | Ref-Source Overlap |",
        "|---|---|---|---:|",
    ]
    for it in dev_verify["flagged_items"][:40]:
        packet_md.append(
            f"| `{it['question_id']}` | `{it['suite_id']}` | `{', '.join(it['flags'])}` | {it['reference_token_overlap']} |"
        )
    _atomic_write_text(root / "reports" / "evaluation" / "phase7a_human_review_packet_current.md", "\n".join(packet_md) + "\n")

    audit_report = {
        "report_version": "phase7a_golden_dataset_audit_v1",
        "generated_at": _utc_now(),
        "split_audit": split_audit,
        "dev_verification": dev_verify["suite_stats"],
        "flagged_dev_count": len(dev_verify["flagged_items"]),
        "flagged_dev_flag_counts": dict(
            Counter(f for it in dev_verify["flagged_items"] for f in it["flags"])
        ),
        "artifacts": {
            "golden_dev_metadata": {
                "path": "configs/benchmarks/golden_dev_metadata.v1.json",
                "sha256": metadata_payload["metadata_sha256"],
            },
            "judge_calibration_v2": {
                "path": "configs/benchmarks/judge_calibration_dev_60.v2.json",
                "sha256": cal_v2["dataset_sha256"],
                "total_cases": cal_v2["total_cases"],
                "counts_by_failure_mode": cal_v2["counts_by_failure_mode"],
            },
            "human_review_packet": "reports/evaluation/phase7a_human_review_packet.json",
        },
    }
    _atomic_write_json(root / "reports" / "evaluation" / "phase7a_golden_dataset_audit.json", audit_report)

    md = [
        "# Phase 7A Golden Dataset Audit Report",
        "",
        f"- Generated: `{audit_report['generated_at']}` | Total questions audited: `{split_audit['total_questions_all_suites']}` (`dev={split_audit['totals_by_split']['dev']}`, `validation={split_audit['totals_by_split']['validation']}`, `held_out={split_audit['totals_by_split']['held_out']}`)",
        f"- `held_out_text_accessed`: `{split_audit['held_out_text_accessed']}` | Prior validation note: `{split_audit['prior_validation_exposure_note']}`",
        "",
        "## 1. Split & Manifest Integrity (`1,085` Questions)",
        "",
        "| Suite | Status | Dev | Validation | Held-Out | Total | Cross-Split ID Overlap | Held-Out Locked |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for sid, sdata in split_audit["suites"].items():
        c = sdata["counts"]
        md.append(
            f"| `{sid}` | `{sdata['benchmark_status']}` | {c['dev']} | {c['validation']} | {c['held_out']} | {c['total']} | {sdata['cross_split_id_overlap']} | {sdata['held_out_locked']} |"
        )
    md.extend(
        [
            "",
            "## 2. Development Split Verification (`522` Questions against Frozen `v1_2_fixed` Collections)",
            "",
            "| Suite | Dev Total | Answerable | Unanswerable | Missing Doc | Missing Page | Low Ref Overlap (<0.35) | Short Ref (<6w) | Long Query (>512 BGE) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for sid, st in dev_verify["suite_stats"].items():
        md.append(
            f"| `{sid}` | {st['dev_total']} | {st['answerable']} | {st['unanswerable']} | "
            f"{st['expected_doc_missing_count']} | {st['expected_page_missing_count']} | "
            f"{st['low_reference_overlap_count']} | {st['short_reference_count']} | {st['long_query_over_512_bge_count']} |"
        )
    md.extend(
        [
            "",
            "## 3. Calibration v2 Dataset (`60` Dev-Only Cases, Pending Independent Human Review)",
            "",
            f"- SHA-256: `{cal_v2['dataset_sha256']}` | `human_reviewed_count={cal_v2['human_reviewed_count']}` | `pending_human_review_count={cal_v2['pending_human_review_count']}`",
            f"- Breakdown by failure mode: `{cal_v2['counts_by_failure_mode']}`",
        ]
    )
    _atomic_write_text(root / "reports" / "evaluation" / "phase7a_golden_dataset_audit_report_current.md", "\n".join(md) + "\n")
    return audit_report


if __name__ == "__main__":
    res = run_phase7a_golden_audit()
    print(json.dumps({"total": res["split_audit"]["total_questions_all_suites"], "flagged": res["flagged_dev_count"], "flag_counts": res["flagged_dev_flag_counts"], "cal60": res["artifacts"]["judge_calibration_v2"]["counts_by_failure_mode"]}, indent=2))
