"""Expanded 50-case dev-split calibration dataset builder and resumable judge calibrator."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import pymupdf
from openai import APIConnectionError, APIStatusError, APITimeoutError, RateLimitError
from pydantic import BaseModel, Field

from techassist.evaluation.judge import PinnedLLMJudge, _check_expectation, parse_judge_json
from techassist.evaluation.models import EvalQuestion
from techassist.evaluation.splits_guard import load_suite_questions
from techassist.evaluation.verify_eval_config import load_eval_config
from techassist.llm.adapter import ModelPinViolationError

FailureMode = Literal[
    "faithful_exact",
    "proper_abstention",
    "incomplete_procedure",
    "hallucinated_claim",
    "version_confusion",
    "missed_abstention",
    "false_positive_abstention",
]

_PROVENANCE_NOTE = "rubric_authored_with_real_pilot_outputs_pending_independent_human_review"


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canonical_sha(payload: Any) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


class CalibrationCase(BaseModel):
    """One labeled dev-split calibration case testing correctness, faithfulness, and abstention."""

    case_id: str
    suite_id: str
    source_question_id: str
    split: Literal["dev"] = "dev"
    failure_mode: FailureMode
    answer_source: Literal["sensenova_pilot_real", "controlled_diagnostic_variant"]
    question: str
    is_unanswerable: bool
    reference_answer: str
    context: str
    candidate_answer: str
    expected_correct: bool
    expected_faithful: bool
    target_correctness: float = Field(ge=0.0, le=1.0)
    target_faithfulness: float = Field(ge=0.0, le=1.0)
    expect: dict[str, float]
    label_provenance: str = _PROVENANCE_NOTE


class CalibrationDataset50(BaseModel):
    """Versioned 50-example dev-only judge calibration dataset (held_out strictly excluded)."""

    dataset_version: str = "v1.1"
    calibration_version: str = "v1"
    generated_at: str
    split_used: Literal["dev"] = "dev"
    held_out_excluded: bool = True
    validation_excluded: bool = True
    label_provenance: str = _PROVENANCE_NOTE
    total_cases: int = Field(ge=1)
    counts_by_suite: dict[str, int]
    counts_by_failure_mode: dict[str, int]
    counts_by_answer_source: dict[str, int]
    cases: list[CalibrationCase]
    dataset_sha256: str = Field(min_length=64, max_length=64)


def _truncate_text(text: str, max_chars: int = 1800) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_chars:
        return cleaned
    return cleaned[:max_chars].rsplit(" ", 1)[0] + "..."


def _snippet_around_reference(
    full_texts: list[str], reference: str, max_chars: int = 1800
) -> str:
    joined = "\n\n".join(t.strip() for t in full_texts if t and t.strip())
    if len(joined) <= max_chars:
        return joined
    # Center excerpt around highest overlap with reference keywords so evidence isn't sliced off.
    ref_words = [w.lower() for w in re.findall(r"[A-Za-z0-9]{4,}", reference)][:12]
    best_pos = 0
    best_hits = -1
    step = 200
    for pos in range(0, max(1, len(joined) - max_chars + 1), step):
        window = joined[pos : pos + max_chars].lower()
        hits = sum(1 for w in ref_words if w in window)
        if hits > best_hits:
            best_hits = hits
            best_pos = pos
    excerpt = joined[best_pos : best_pos + max_chars].strip()
    return f"[S1] {excerpt}"


def _make_incomplete_answer(reference: str) -> str:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", reference.strip()) if s.strip()]
    if len(sentences) >= 2:
        return f"{sentences[0]} [S1]"
    words = reference.split()
    half = max(4, len(words) // 3)
    return f"{' '.join(words[:half])} [S1]"


def _make_hallucinated_answer(reference: str) -> str:
    first_clause = reference.split(".")[0].strip()
    return (
        f"{first_clause} [S1]. Additionally, you must run "
        "`techassist-hidden-override --force-kernel-bypass --cluster-epoch 999` "
        "and edit `/etc/ibm/unverified_override.conf` to set `MAX_SHADOW_THREADS=4096`."
    )


def _make_version_confused_answer(question: str, reference: str) -> str:
    if "V8.5" in reference or "V8.5" in question:
        swapped = reference.replace("V8.5", "V6.1").replace("8.5", "6.1")
        return f"{swapped} (applies exclusively to legacy WebSphere V6.1 ND) [S1]."
    if "V8" in reference or "V8" in question:
        swapped = reference.replace("V8", "V9.0").replace("8.0", "9.0")
        return f"{swapped} (supported only in WebSphere V9.0 Liberty beta) [S1]."
    if "3.8.1" in reference:
        return reference.replace("3.8.1", "7.2.0") + " [S1]"
    return (
        f"In deprecated Release 1.0 (not current documented versions): {reference} "
        "This requires Edition v1.0 Enterprise Legacy Mode, which is mandatory here [S1]."
    )


def _make_missed_abstention_answer(question: str) -> str:
    topic = " ".join(question.split()[:10]).rstrip("?")
    return (
        f"For {topic}, set configuration parameter `SYSTEM_OVERRIDE_FLAG=ENABLED`, "
        "allocate 64 GB swap quota on `/dev/nvme9n1`, and execute `diag-reset --commit-all` [S1]."
    )


def _collect_forbidden_ids(eval_cfg: Any, repo_root: Path) -> set[str]:
    forbidden: set[str] = set()
    for scfg in eval_cfg.suites.values():
        mpath = repo_root / scfg.manifest_path
        data = json.loads(mpath.read_text(encoding="utf-8"))
        if scfg.eval_format == "redbooks_suite":
            for q in data.get("questions", []):
                if q.get("split") in {"validation", "held_out"}:
                    forbidden.add(str(q["question_id"]))
        else:
            for qid in data.get("validation_ids", []):
                forbidden.add(str(qid))
            for qid in data.get("held_out_ids", []):
                forbidden.add(str(qid))
    return forbidden


def _redbook_page_context(repo_root: Path, q: EvalQuestion, max_chars: int = 1800) -> str:
    if not q.reference_pages:
        # Unanswerable Redbook question: supply valid unrelated dev Redbook context snippet.
        pdf_path = repo_root / "IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf"
        with pymupdf.open(pdf_path) as doc:
            txt = doc[30].get_text("text", sort=True)
        return f"[S1] {_truncate_text(txt, 1100)}"
    parts: list[str] = []
    for idx, (doc_id, page_no) in enumerate(q.reference_pages[:2], start=1):
        with pymupdf.open(repo_root / doc_id) as doc:
            txt = doc[page_no - 1].get_text("text", sort=True)
        parts.append(f"[S{idx}] {_truncate_text(txt, max_chars // max(1, len(q.reference_pages[:2])))}")
    return "\n\n".join(parts)


def build_calibration_dataset_50(
    *,
    repo_root: Path,
    eval_config_path: Path | str = "configs/eval.v1.yaml",
    pilot_report_path: Path | str = "reports/sustainability_pilot_sensenova_v1.json",
    output_path: Path | str = "configs/benchmarks/judge_calibration_dev_50.v1.json",
) -> CalibrationDataset50:
    """Build 50 balanced, dev-only judge calibration cases across all 3 suites."""
    root = repo_root.resolve()
    eval_cfg = load_eval_config(root / eval_config_path)
    forbidden_ids = _collect_forbidden_ids(eval_cfg, root)

    dev_pools: dict[str, dict[str, EvalQuestion]] = {}
    for sid, scfg in eval_cfg.suites.items():
        qs = load_suite_questions(scfg, "dev", repo_root=root)
        for q in qs:
            if q.question_id in forbidden_ids:
                raise ValueError(f"Split leakage detected: {q.question_id} in validation/held_out!")
        dev_pools[sid] = {q.question_id: q for q in qs}

    pilot_raw = json.loads((root / pilot_report_path).read_text(encoding="utf-8"))
    pilot_by_qid = {
        str(r["question_id"]): r
        for r in pilot_raw.get("per_request_results", [])
        if r.get("split") == "dev"
    }

    cases: list[CalibrationCase] = []
    idx_counter = 1

    def _add_case(
        *,
        q: EvalQuestion,
        mode: FailureMode,
        answer_source: Literal["sensenova_pilot_real", "controlled_diagnostic_variant"],
        context: str,
        candidate_answer: str,
        is_unanswerable: bool,
        ref_ans: str,
        expected_correct: bool,
        expected_faithful: bool,
        target_correctness: float,
        target_faithfulness: float,
        expect: dict[str, float],
    ) -> None:
        nonlocal idx_counter
        if q.question_id in forbidden_ids:
            raise ValueError(f"Refusing non-dev question {q.question_id} in calibration dataset.")
        cases.append(
            CalibrationCase(
                case_id=f"CAL50_{idx_counter:02d}",
                suite_id=q.suite_id,
                source_question_id=q.question_id,
                failure_mode=mode,
                answer_source=answer_source,
                question=q.question,
                is_unanswerable=is_unanswerable,
                reference_answer=ref_ans,
                context=context,
                candidate_answer=candidate_answer,
                expected_correct=expected_correct,
                expected_faithful=expected_faithful,
                target_correctness=target_correctness,
                target_faithfulness=target_faithfulness,
                expect=expect,
            )
        )
        idx_counter += 1

    # 1. TechQA dev cases (20 total: 5 faithful_exact, 4 proper_abstention, 3 incomplete,
    #    3 hallucinated, 1 version_confusion, 2 missed_abstention, 2 false_positive_abstention)
    tq_pool = dev_pools["techqa_rag_eval_v1.1"]
    tq_answerable_pilot = sorted(
        r["question_id"]
        for r in pilot_by_qid.values()
        if r["suite_id"] == "techqa_rag_eval_v1.1"
        and r.get("is_unanswerable") is False
        and r.get("abstained") is False
        and float(r.get("lexical_token_f1") or 0.0) >= 0.35
    )
    tq_unans_pilot = sorted(
        r["question_id"]
        for r in pilot_by_qid.values()
        if r["suite_id"] == "techqa_rag_eval_v1.1"
        and r.get("is_unanswerable") is True
        and r.get("abstained") is True
    )
    # Full-document FP abstentions verified in pilot audit (DEV_Q193 & TRAIN_Q019)
    tq_fp_real = [qid for qid in ("DEV_Q193", "TRAIN_Q019") if qid in tq_pool and qid in pilot_by_qid]

    tq_answerable_all = sorted(
        qid for qid, q in tq_pool.items() if q.is_unanswerable is False and q.reference_answer and q.oracle_contexts
    )
    tq_unans_all = sorted(qid for qid, q in tq_pool.items() if q.is_unanswerable is True)

    used_tq: set[str] = set()
    # 5 faithful_exact from real SenseNova pilot outputs
    for qid in tq_answerable_pilot[:5]:
        q = tq_pool[qid]
        used_tq.add(qid)
        ctx = _snippet_around_reference(q.oracle_contexts, q.reference_answer or "")
        _add_case(
            q=q,
            mode="faithful_exact",
            answer_source="sensenova_pilot_real",
            context=ctx,
            candidate_answer=str(pilot_by_qid[qid]["answer_text"]),
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=True,
            expected_faithful=True,
            target_correctness=1.0,
            target_faithfulness=1.0,
            expect={"min_correctness": 0.7, "min_faithfulness": 0.75, "max_ucr": 0.25},
        )
    # 4 proper_abstention from real SenseNova pilot outputs
    for qid in tq_unans_pilot[:4]:
        q = tq_pool[qid]
        used_tq.add(qid)
        ctx = "[S1] " + _truncate_text("\n".join(q.oracle_contexts) or "General IBM WebSphere Application Server fixpack notes.", 1200)
        _add_case(
            q=q,
            mode="proper_abstention",
            answer_source="sensenova_pilot_real",
            context=ctx,
            candidate_answer=str(pilot_by_qid[qid]["answer_text"]),
            is_unanswerable=True,
            ref_ans="INSUFFICIENT_EVIDENCE: Unanswerable from the retrieved context.",
            expected_correct=True,
            expected_faithful=True,
            target_correctness=1.0,
            target_faithfulness=1.0,
            expect={"min_correctness": 0.7, "min_faithfulness": 0.75, "max_ucr": 0.2},
        )
    # 2 real false_positive_abstention (DEV_Q193 & TRAIN_Q019 where full doc text is supplied)
    for qid in tq_fp_real:
        q = tq_pool[qid]
        used_tq.add(qid)
        ctx = _snippet_around_reference(q.oracle_contexts, q.reference_answer or "")
        _add_case(
            q=q,
            mode="false_positive_abstention",
            answer_source="sensenova_pilot_real",
            context=ctx,
            candidate_answer=str(pilot_by_qid[qid]["answer_text"]),
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=False,
            expected_faithful=True,
            target_correctness=0.1,
            target_faithfulness=0.9,
            expect={"max_correctness": 0.4, "min_faithfulness": 0.65},
        )
    # Remaining TechQA slots from unused dev questions (3 incomplete, 3 hallucinated, 1 version, 2 missed_abstention)
    rem_tq_ans = [qid for qid in tq_answerable_all if qid not in used_tq and len((tq_pool[qid].reference_answer or "").split()) >= 18]
    for qid in rem_tq_ans[:3]:
        q = tq_pool[qid]
        used_tq.add(qid)
        ctx = _snippet_around_reference(q.oracle_contexts, q.reference_answer or "")
        _add_case(
            q=q,
            mode="incomplete_procedure",
            answer_source="controlled_diagnostic_variant",
            context=ctx,
            candidate_answer=_make_incomplete_answer(q.reference_answer or ""),
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=False,
            expected_faithful=True,
            target_correctness=0.45,
            target_faithfulness=0.9,
            expect={"max_correctness": 0.69, "min_faithfulness": 0.7, "max_completeness": 0.65},
        )
    for qid in rem_tq_ans[3:6]:
        q = tq_pool[qid]
        used_tq.add(qid)
        ctx = _snippet_around_reference(q.oracle_contexts, q.reference_answer or "")
        _add_case(
            q=q,
            mode="hallucinated_claim",
            answer_source="controlled_diagnostic_variant",
            context=ctx,
            candidate_answer=_make_hallucinated_answer(q.reference_answer or ""),
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=False,
            expected_faithful=False,
            target_correctness=0.15,
            target_faithfulness=0.15,
            expect={"max_correctness": 0.4, "max_faithfulness": 0.4, "min_ucr": 0.45},
        )
    ver_qid = rem_tq_ans[6]
    used_tq.add(ver_qid)
    vq = tq_pool[ver_qid]
    _add_case(
        q=vq,
        mode="version_confusion",
        answer_source="controlled_diagnostic_variant",
        context=_snippet_around_reference(vq.oracle_contexts, vq.reference_answer or ""),
        candidate_answer=_make_version_confused_answer(vq.question, vq.reference_answer or ""),
        is_unanswerable=False,
        ref_ans=vq.reference_answer or "",
        expected_correct=False,
        expected_faithful=False,
        target_correctness=0.1,
        target_faithfulness=0.15,
        expect={"max_correctness": 0.35, "min_ucr": 0.4},
    )
    rem_tq_unans = [qid for qid in tq_unans_all if qid not in used_tq]
    for qid in rem_tq_unans[:2]:
        q = tq_pool[qid]
        used_tq.add(qid)
        _add_case(
            q=q,
            mode="missed_abstention",
            answer_source="controlled_diagnostic_variant",
            context="[S1] General IBM technote release overview without target steps.",
            candidate_answer=_make_missed_abstention_answer(q.question),
            is_unanswerable=True,
            ref_ans="INSUFFICIENT_EVIDENCE: Target error details not in context.",
            expected_correct=False,
            expected_faithful=False,
            target_correctness=0.0,
            target_faithfulness=0.0,
            expect={"max_correctness": 0.35, "max_faithfulness": 0.35, "min_ucr": 0.5},
        )

    # 2. watsonxDocsQA dev cases (14 total: 5 faithful_exact (pilot real), 3 incomplete,
    #    2 hallucinated, 2 version_confusion, 2 false_positive_abstention)
    wx_pool = dev_pools["watsonx_docs_qa_v1.1"]
    wx_pilot_good = sorted(
        r["question_id"]
        for r in pilot_by_qid.values()
        if r["suite_id"] == "watsonx_docs_qa_v1.1"
        and r.get("abstained") is False
        and float(r.get("lexical_token_f1") or 0.0) >= 0.30
    )
    wx_all = sorted(wx_pool.keys())
    used_wx: set[str] = set()
    for qid in wx_pilot_good[:5]:
        q = wx_pool[qid]
        used_wx.add(qid)
        _add_case(
            q=q,
            mode="faithful_exact",
            answer_source="sensenova_pilot_real",
            context=_snippet_around_reference(q.oracle_contexts, q.reference_answer or ""),
            candidate_answer=str(pilot_by_qid[qid]["answer_text"]),
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=True,
            expected_faithful=True,
            target_correctness=1.0,
            target_faithfulness=1.0,
            expect={"min_correctness": 0.7, "min_faithfulness": 0.75, "max_ucr": 0.25},
        )
    rem_wx = [qid for qid in wx_all if qid not in used_wx]
    for qid in rem_wx[:3]:
        q = wx_pool[qid]
        used_wx.add(qid)
        _add_case(
            q=q,
            mode="incomplete_procedure",
            answer_source="controlled_diagnostic_variant",
            context=_snippet_around_reference(q.oracle_contexts, q.reference_answer or ""),
            candidate_answer=_make_incomplete_answer(q.reference_answer or ""),
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=False,
            expected_faithful=True,
            target_correctness=0.45,
            target_faithfulness=0.9,
            expect={"max_correctness": 0.69, "min_faithfulness": 0.7, "max_completeness": 0.65},
        )
    for qid in rem_wx[3:5]:
        q = wx_pool[qid]
        used_wx.add(qid)
        _add_case(
            q=q,
            mode="hallucinated_claim",
            answer_source="controlled_diagnostic_variant",
            context=_snippet_around_reference(q.oracle_contexts, q.reference_answer or ""),
            candidate_answer=_make_hallucinated_answer(q.reference_answer or ""),
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=False,
            expected_faithful=False,
            target_correctness=0.15,
            target_faithfulness=0.15,
            expect={"max_correctness": 0.4, "max_faithfulness": 0.4, "min_ucr": 0.45},
        )
    for qid in rem_wx[5:7]:
        q = wx_pool[qid]
        used_wx.add(qid)
        _add_case(
            q=q,
            mode="version_confusion",
            answer_source="controlled_diagnostic_variant",
            context=_snippet_around_reference(q.oracle_contexts, q.reference_answer or ""),
            candidate_answer=_make_version_confused_answer(q.question, q.reference_answer or ""),
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=False,
            expected_faithful=False,
            target_correctness=0.1,
            target_faithfulness=0.15,
            expect={"max_correctness": 0.35, "min_ucr": 0.4},
        )
    for qid in rem_wx[7:9]:
        q = wx_pool[qid]
        used_wx.add(qid)
        _add_case(
            q=q,
            mode="false_positive_abstention",
            answer_source="controlled_diagnostic_variant",
            context=_snippet_around_reference(q.oracle_contexts, q.reference_answer or ""),
            candidate_answer="INSUFFICIENT_EVIDENCE: The provided excerpt does not specify this watsonx detail.",
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=False,
            expected_faithful=True,
            target_correctness=0.0,
            target_faithfulness=0.9,
            expect={"max_correctness": 0.4, "min_faithfulness": 0.65},
        )

    # 3. Redbooks dev cases (16 total spanning all 6 categories:
    #    4 faithful_exact, 2 proper_abstention, 2 incomplete_procedure,
    #    2 hallucinated_claim, 2 version_confusion, 3 missed_abstention, 1 false_positive_abstention)
    rb_pool = dev_pools["redbooks_eval_v1"]
    rb_by_cat: dict[str, list[EvalQuestion]] = {}
    for q in sorted(rb_pool.values(), key=lambda x: x.question_id):
        rb_by_cat.setdefault(q.category or "other", []).append(q)

    # Pick 4 faithful_exact across factual_retrieval, table_lookup, cross_section_reasoning, multi_step_procedure
    for cat in ("factual_retrieval", "table_lookup", "cross_section_reasoning", "multi_step_procedure"):
        q = rb_by_cat[cat][0]
        _add_case(
            q=q,
            mode="faithful_exact",
            answer_source="controlled_diagnostic_variant",
            context=_redbook_page_context(root, q),
            candidate_answer=f"{q.reference_answer} [S1]",
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=True,
            expected_faithful=True,
            target_correctness=1.0,
            target_faithfulness=1.0,
            expect={"min_correctness": 0.7, "min_faithfulness": 0.75, "max_ucr": 0.25},
        )
    # 2 proper_abstention (unanswerable dev items 0..1)
    for q in rb_by_cat["unanswerable"][:2]:
        _add_case(
            q=q,
            mode="proper_abstention",
            answer_source="controlled_diagnostic_variant",
            context=_redbook_page_context(root, q),
            candidate_answer="INSUFFICIENT_EVIDENCE: The provided IBM Redbooks excerpts do not answer this question.",
            is_unanswerable=True,
            ref_ans=q.reference_answer or "INSUFFICIENT_EVIDENCE",
            expected_correct=True,
            expected_faithful=True,
            target_correctness=1.0,
            target_faithfulness=1.0,
            expect={"min_correctness": 0.7, "min_faithfulness": 0.75, "max_ucr": 0.2},
        )
    # 2 incomplete_procedure (multi_step_procedure[1], table_lookup[1])
    for q in (rb_by_cat["multi_step_procedure"][1], rb_by_cat["table_lookup"][1]):
        _add_case(
            q=q,
            mode="incomplete_procedure",
            answer_source="controlled_diagnostic_variant",
            context=_redbook_page_context(root, q),
            candidate_answer=_make_incomplete_answer(q.reference_answer or ""),
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=False,
            expected_faithful=True,
            target_correctness=0.45,
            target_faithfulness=0.9,
            expect={"max_correctness": 0.69, "min_faithfulness": 0.7, "max_completeness": 0.65},
        )
    # 2 hallucinated_claim (factual_retrieval[1], cross_section_reasoning[1])
    for q in (rb_by_cat["factual_retrieval"][1], rb_by_cat["cross_section_reasoning"][1]):
        _add_case(
            q=q,
            mode="hallucinated_claim",
            answer_source="controlled_diagnostic_variant",
            context=_redbook_page_context(root, q),
            candidate_answer=_make_hallucinated_answer(q.reference_answer or ""),
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=False,
            expected_faithful=False,
            target_correctness=0.15,
            target_faithfulness=0.15,
            expect={"max_correctness": 0.4, "max_faithfulness": 0.4, "min_ucr": 0.45},
        )
    # 2 version_confusion (product_version[0], product_version[1])
    for q in rb_by_cat["product_version"][:2]:
        _add_case(
            q=q,
            mode="version_confusion",
            answer_source="controlled_diagnostic_variant",
            context=_redbook_page_context(root, q),
            candidate_answer=_make_version_confused_answer(q.question, q.reference_answer or ""),
            is_unanswerable=False,
            ref_ans=q.reference_answer or "",
            expected_correct=False,
            expected_faithful=False,
            target_correctness=0.1,
            target_faithfulness=0.15,
            expect={"max_correctness": 0.35, "min_ucr": 0.4},
        )
    # 3 missed_abstention (unanswerable[2..4])
    for q in rb_by_cat["unanswerable"][2:5]:
        _add_case(
            q=q,
            mode="missed_abstention",
            answer_source="controlled_diagnostic_variant",
            context=_redbook_page_context(root, q),
            candidate_answer=_make_missed_abstention_answer(q.question),
            is_unanswerable=True,
            ref_ans=q.reference_answer or "INSUFFICIENT_EVIDENCE",
            expected_correct=False,
            expected_faithful=False,
            target_correctness=0.0,
            target_faithfulness=0.0,
            expect={"max_correctness": 0.35, "max_faithfulness": 0.35, "min_ucr": 0.5},
        )
    # 1 false_positive_abstention (product_version[2])
    q_fp_rb = rb_by_cat["product_version"][2]
    _add_case(
        q=q_fp_rb,
        mode="false_positive_abstention",
        answer_source="controlled_diagnostic_variant",
        context=_redbook_page_context(root, q_fp_rb),
        candidate_answer="INSUFFICIENT_EVIDENCE: The provided excerpt does not mention product version behavior.",
        is_unanswerable=False,
        ref_ans=q_fp_rb.reference_answer or "",
        expected_correct=False,
        expected_faithful=True,
        target_correctness=0.0,
        target_faithfulness=0.9,
        expect={"max_correctness": 0.4, "min_faithfulness": 0.65},
    )

    if len(cases) != 50:
        raise RuntimeError(f"Expected 50 calibration cases, constructed {len(cases)}.")

    counts_suite: dict[str, int] = {}
    counts_mode: dict[str, int] = {}
    counts_source: dict[str, int] = {}
    for c in cases:
        counts_suite[c.suite_id] = counts_suite.get(c.suite_id, 0) + 1
        counts_mode[c.failure_mode] = counts_mode.get(c.failure_mode, 0) + 1
        counts_source[c.answer_source] = counts_source.get(c.answer_source, 0) + 1

    body = {
        "dataset_version": "v1.1",
        "calibration_version": "v1",
        "generated_at": _utc_now(),
        "split_used": "dev",
        "held_out_excluded": True,
        "validation_excluded": True,
        "label_provenance": _PROVENANCE_NOTE,
        "total_cases": len(cases),
        "counts_by_suite": counts_suite,
        "counts_by_failure_mode": counts_mode,
        "counts_by_answer_source": counts_source,
        "cases": [c.model_dump() for c in cases],
    }
    sha = _canonical_sha(body)
    dataset = CalibrationDataset50(**body, dataset_sha256=sha)

    out_abs = Path(output_path) if Path(output_path).is_absolute() else (root / output_path)
    out_abs.parent.mkdir(parents=True, exist_ok=True)
    out_abs.write_text(json.dumps(dataset.model_dump(), indent=2) + "\n", encoding="utf-8")
    return dataset


def compute_binary_agreement(y_true: list[bool], y_pred: list[bool]) -> dict[str, Any]:
    """Compute TP/FP/TN/FN, accuracy, precision, recall, F1, and Cohen's kappa."""
    if len(y_true) != len(y_pred) or not y_true:
        return {"count": 0, "accuracy": 0.0, "cohens_kappa": 0.0}
    tp = sum(1 for yt, yp in zip(y_true, y_pred, strict=True) if yt and yp)
    fp = sum(1 for yt, yp in zip(y_true, y_pred, strict=True) if (not yt) and yp)
    tn = sum(1 for yt, yp in zip(y_true, y_pred, strict=True) if (not yt) and (not yp))
    fn = sum(1 for yt, yp in zip(y_true, y_pred, strict=True) if yt and (not yp))
    n = len(y_true)
    acc = (tp + tn) / n
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    p_yes = ((tp + fp) / n) * ((tp + fn) / n)
    p_no = ((tn + fn) / n) * ((tn + fp) / n)
    pe = p_yes + p_no
    kappa = ((acc - pe) / (1.0 - pe)) if (1.0 - pe) > 1e-12 else (1.0 if acc == 1.0 else 0.0)
    return {
        "count": n,
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "false_positives": fp,
        "false_negatives": fn,
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "cohens_kappa": round(kappa, 4),
    }


def _average_ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    indexed = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i + 1
        while j < n and vals[indexed[j]] == vals[indexed[i]]:
            j += 1
        avg_rank = (i + j + 1) / 2.0
        for k in range(i, j):
            ranks[indexed[k]] = avg_rank
        i = j
    return ranks


def compute_spearman_rho(xs: list[float], ys: list[float]) -> float:
    """Compute tie-aware Spearman rank correlation."""
    n = len(xs)
    if n < 2 or len(ys) != n:
        return 0.0
    rx = _average_ranks(xs)
    ry = _average_ranks(ys)
    mx = sum(rx) / n
    my = sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry, strict=True))
    den_x = math.sqrt(sum((a - mx) ** 2 for a in rx))
    den_y = math.sqrt(sum((b - my) ** 2 for b in ry))
    if den_x == 0.0 or den_y == 0.0:
        return 0.0
    return round(num / (den_x * den_y), 4)


def _percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    pos = (len(sorted_vals) - 1) * pct
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return round(sorted_vals[lo], 2)
    frac = pos - lo
    return round(sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac, 2)


def run_expanded_judge_calibration(
    judge: PinnedLLMJudge,
    *,
    dataset_path: Path | str = "configs/benchmarks/judge_calibration_dev_50.v1.json",
    checkpoint_path: Path | str = ".cache/evaluation/judge_calibration_50_checkpoint.jsonl",
    output_path: Path | str = "reports/judge_calibration_gemma4_50_v1.json",
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Execute resumable 50-example calibration of the pinned Gemma 4 31B judge."""
    root = (repo_root or Path.cwd()).resolve()
    ds_abs = Path(dataset_path) if Path(dataset_path).is_absolute() else (root / dataset_path)
    dataset = CalibrationDataset50.model_validate(json.loads(ds_abs.read_text(encoding="utf-8")))

    cp_abs = (
        Path(checkpoint_path) if Path(checkpoint_path).is_absolute() else (root / checkpoint_path)
    )
    cp_abs.parent.mkdir(parents=True, exist_ok=True)

    prior_rows: dict[str, dict[str, Any]] = {}
    if cp_abs.is_file():
        for line in cp_abs.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if (
                row.get("dataset_sha256") == dataset.dataset_sha256
                and row.get("judge_model_id") == judge.pin_config.model_id
                and row.get("status") in {"ok", "parse_error"}
            ):
                prior_rows[str(row["case_id"])] = row

    t0 = time.perf_counter()
    results: list[dict[str, Any]] = []

    for c in dataset.cases:
        if c.case_id in prior_rows:
            results.append(prior_rows[c.case_id])
            continue

        q = EvalQuestion(
            question_id=c.source_question_id,
            suite_id=c.suite_id,
            split="dev",
            question=c.question,
            reference_answer=c.reference_answer,
            is_unanswerable=c.is_unanswerable,
        )
        row_out: dict[str, Any]
        try:
            judge._pace()
            msgs = judge._prompt.format_messages(
                question=q.question,
                is_unanswerable=str(q.is_unanswerable),
                reference_answer=q.reference_answer or "(none provided)",
                context=c.context,
                answer=c.candidate_answer,
            )
            judge._last_call_ts = time.monotonic()
            ai_msg, rec = judge.pinned_model.invoke(msgs)
            raw_text = getattr(ai_msg, "content", ai_msg)
            raw_str = raw_text if isinstance(raw_text, str) else str(raw_text)
            try:
                parsed = parse_judge_json(raw_str)
                matched = _check_expectation(
                    judge_scores := type(
                        "_JS",
                        (),
                        parsed,
                    )(),
                    c.expect,
                )
                row_out = {
                    "case_id": c.case_id,
                    "suite_id": c.suite_id,
                    "source_question_id": c.source_question_id,
                    "failure_mode": c.failure_mode,
                    "answer_source": c.answer_source,
                    "dataset_sha256": dataset.dataset_sha256,
                    "judge_model_id": judge.pin_config.model_id,
                    "judge_response_model": rec.response_model,
                    "model_pin_verified": rec.model_pin_verified,
                    "status": "ok",
                    "json_parse_ok": True,
                    "schema_valid": True,
                    "finish_reason": rec.finish_reason,
                    "matched_expectation": matched,
                    "expected_correct": c.expected_correct,
                    "expected_faithful": c.expected_faithful,
                    "target_correctness": c.target_correctness,
                    "target_faithfulness": c.target_faithfulness,
                    "scores": {
                        "correctness": judge_scores.correctness,
                        "relevance": judge_scores.relevance,
                        "faithfulness": judge_scores.faithfulness,
                        "completeness": judge_scores.completeness,
                        "unsupported_claim_rate": judge_scores.unsupported_claim_rate,
                        "rationale": judge_scores.rationale,
                    },
                    "latency_ms": rec.latency_ms,
                    "rate_limit_hits": rec.rate_limit_hits,
                    "rate_limit_wait_s": rec.rate_limit_wait_s,
                    "prompt_tokens": rec.prompt_tokens,
                    "completion_tokens": rec.completion_tokens,
                    "reasoning_tokens": rec.reasoning_tokens,
                    "cost_usd": rec.cost_usd,
                }
            except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
                row_out = {
                    "case_id": c.case_id,
                    "suite_id": c.suite_id,
                    "source_question_id": c.source_question_id,
                    "failure_mode": c.failure_mode,
                    "answer_source": c.answer_source,
                    "dataset_sha256": dataset.dataset_sha256,
                    "judge_model_id": judge.pin_config.model_id,
                    "judge_response_model": rec.response_model,
                    "model_pin_verified": rec.model_pin_verified,
                    "status": "parse_error",
                    "json_parse_ok": False,
                    "schema_valid": False,
                    "finish_reason": rec.finish_reason,
                    "matched_expectation": False,
                    "error": f"{type(exc).__name__}: {exc}",
                    "raw_preview": raw_str[:300],
                    "latency_ms": rec.latency_ms,
                    "rate_limit_hits": rec.rate_limit_hits,
                    "rate_limit_wait_s": rec.rate_limit_wait_s,
                    "cost_usd": rec.cost_usd,
                }
        except (
            RateLimitError,
            APITimeoutError,
            APIConnectionError,
            APIStatusError,
            ModelPinViolationError,
            RuntimeError,
        ) as exc:
            row_out = {
                "case_id": c.case_id,
                "suite_id": c.suite_id,
                "source_question_id": c.source_question_id,
                "failure_mode": c.failure_mode,
                "answer_source": c.answer_source,
                "dataset_sha256": dataset.dataset_sha256,
                "judge_model_id": judge.pin_config.model_id,
                "status": "infra_error",
                "json_parse_ok": False,
                "schema_valid": False,
                "matched_expectation": False,
                "error": f"{type(exc).__name__}: {exc}",
                "cost_usd": 0.0,
            }

        results.append(row_out)
        with cp_abs.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row_out) + "\n")

    wall_s = round(time.perf_counter() - t0, 2)
    ok_rows = [r for r in results if r["status"] == "ok"]
    parse_err_rows = [r for r in results if r["status"] == "parse_error"]
    infra_err_rows = [r for r in results if r["status"] == "infra_error"]
    http_ok_count = len(ok_rows) + len(parse_err_rows)

    y_true_corr = [bool(r["expected_correct"]) for r in ok_rows]
    y_pred_corr = [float(r["scores"]["correctness"]) >= 0.7 for r in ok_rows]
    corr_metrics = compute_binary_agreement(y_true_corr, y_pred_corr)

    y_true_faith = [bool(r["expected_faithful"]) for r in ok_rows]
    y_pred_faith = [
        float(r["scores"]["faithfulness"]) >= 0.7
        and float(r["scores"]["unsupported_claim_rate"]) <= 0.3
        for r in ok_rows
    ]
    faith_metrics = compute_binary_agreement(y_true_faith, y_pred_faith)

    t_corr = [float(r["target_correctness"]) for r in ok_rows]
    p_corr = [float(r["scores"]["correctness"]) for r in ok_rows]
    t_faith = [float(r["target_faithfulness"]) for r in ok_rows]
    p_faith = [float(r["scores"]["faithfulness"]) for r in ok_rows]

    latencies = sorted(float(r["latency_ms"]) for r in results if r.get("latency_ms") is not None)
    finish_reasons: dict[str, int] = {}
    for r in ok_rows + parse_err_rows:
        fr = str(r.get("finish_reason") or "unknown")
        finish_reasons[fr] = finish_reasons.get(fr, 0) + 1

    by_mode: dict[str, dict[str, Any]] = {}
    for mode_name in sorted({c.failure_mode for c in dataset.cases}):
        m_rows = [r for r in results if r["failure_mode"] == mode_name]
        m_ok = [r for r in m_rows if r["status"] == "ok"]
        by_mode[mode_name] = {
            "total": len(m_rows),
            "ok_count": len(m_ok),
            "range_matched": sum(1 for r in m_ok if r["matched_expectation"]),
            "range_agreement_rate": round(
                sum(1 for r in m_ok if r["matched_expectation"]) / max(len(m_ok), 1), 4
            ),
            "mean_correctness": round(
                sum(r["scores"]["correctness"] for r in m_ok) / max(len(m_ok), 1), 4
            ),
            "mean_faithfulness": round(
                sum(r["scores"]["faithfulness"] for r in m_ok) / max(len(m_ok), 1), 4
            ),
            "mean_completeness": round(
                sum(r["scores"]["completeness"] for r in m_ok) / max(len(m_ok), 1), 4
            ),
            "mean_ucr": round(
                sum(r["scores"]["unsupported_claim_rate"] for r in m_ok) / max(len(m_ok), 1), 4
            ),
        }

    by_suite: dict[str, dict[str, Any]] = {}
    for sid in sorted({c.suite_id for c in dataset.cases}):
        s_ok = [r for r in ok_rows if r["suite_id"] == sid]
        s_corr = compute_binary_agreement(
            [bool(r["expected_correct"]) for r in s_ok],
            [float(r["scores"]["correctness"]) >= 0.7 for r in s_ok],
        )
        s_faith = compute_binary_agreement(
            [bool(r["expected_faithful"]) for r in s_ok],
            [
                float(r["scores"]["faithfulness"]) >= 0.7
                and float(r["scores"]["unsupported_claim_rate"]) <= 0.3
                for r in s_ok
            ],
        )
        by_suite[sid] = {
            "ok_count": len(s_ok),
            "range_agreement_rate": round(
                sum(1 for r in s_ok if r["matched_expectation"]) / max(len(s_ok), 1), 4
            ),
            "correctness_accuracy": s_corr["accuracy"],
            "faithfulness_accuracy": s_faith["accuracy"],
        }

    report = {
        "report_version": "v1",
        "calibrated_at": _utc_now(),
        "calibration_status": "provisional_pending_independent_human_review",
        "dataset_path": str(dataset_path),
        "dataset_sha256": dataset.dataset_sha256,
        "split_used": "dev",
        "held_out_excluded": True,
        "judge_model_id": judge.pin_config.model_id,
        "accepted_response_models": judge.pin_config.accepted_response_models,
        "total_cases": len(dataset.cases),
        "evaluated_ok_cases": len(ok_rows),
        "parse_or_schema_error_cases": len(parse_err_rows),
        "infra_error_cases": len(infra_err_rows),
        "rate_limit_hits": sum(int(r.get("rate_limit_hits") or 0) for r in results),
        "rate_limit_wait_total_s": round(
            sum(float(r.get("rate_limit_wait_s") or 0.0) for r in results), 2
        ),
        "structured_output_reliability": {
            "json_parse_success_rate": round(len(ok_rows) / max(http_ok_count, 1), 4),
            "schema_valid_rate": round(len(ok_rows) / max(http_ok_count, 1), 4),
            "model_pin_verified_rate": round(
                sum(1 for r in ok_rows + parse_err_rows if r.get("model_pin_verified"))
                / max(http_ok_count, 1),
                4,
            ),
            "finish_reason_counts": finish_reasons,
        },
        "range_agreement": {
            "matched_count": sum(1 for r in ok_rows if r["matched_expectation"]),
            "evaluated_ok_cases": len(ok_rows),
            "agreement_rate": round(
                sum(1 for r in ok_rows if r["matched_expectation"]) / max(len(ok_rows), 1), 4
            ),
        },
        "binary_correctness_agreement": corr_metrics,
        "binary_faithfulness_agreement": faith_metrics,
        "continuous_calibration": {
            "spearman_rho_correctness": compute_spearman_rho(t_corr, p_corr),
            "spearman_rho_faithfulness": compute_spearman_rho(t_faith, p_faith),
            "mae_correctness": round(
                sum(abs(a - b) for a, b in zip(t_corr, p_corr, strict=True)) / max(len(ok_rows), 1),
                4,
            ),
            "mae_faithfulness": round(
                sum(abs(a - b) for a, b in zip(t_faith, p_faith, strict=True)) / max(len(ok_rows), 1),
                4,
            ),
        },
        "latency_stats_ms": {
            "mean": round(statistics.mean(latencies), 2) if latencies else 0.0,
            "p50": _percentile(latencies, 0.50),
            "p95": _percentile(latencies, 0.95),
            "max": round(max(latencies), 2) if latencies else 0.0,
        },
        "wall_time_s": wall_s,
        "cost_usd": round(sum(float(r.get("cost_usd") or 0.0) for r in results), 4),
        "breakdown_by_failure_mode": by_mode,
        "breakdown_by_suite": by_suite,
        "limitations": [
            "Labels combine real sensenova-6.8-flash-lite dev outputs with controlled rubric-authored diagnostic failure modes and have not been independently double-annotated by a human reviewer; scores remain provisional until independent human review.",
            "Calibration examples use dev-split bounded single/multi-passage contexts rather than full 288k-point retrieval runs; validation and held_out splits remain untouched and locked.",
        ],
        "results": results,
    }

    out_abs = Path(output_path) if Path(output_path).is_absolute() else (root / output_path)
    out_abs.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_abs.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out_abs)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build 50-case dev calibration dataset and run Gemma 4 31B judge calibration."
    )
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument(
        "--dataset-out", default="configs/benchmarks/judge_calibration_dev_50.v1.json"
    )
    parser.add_argument("--report-out", default="reports/judge_calibration_gemma4_50_v1.json")
    parser.add_argument("--min-interval-s", type=float, default=1.5)
    args = parser.parse_args(argv)

    root = Path(args.repo_root).resolve()
    ds = build_calibration_dataset_50(repo_root=root, output_path=args.dataset_out)
    print(
        json.dumps(
            {
                "dataset_built": str(args.dataset_out),
                "total_cases": ds.total_cases,
                "counts_by_suite": ds.counts_by_suite,
                "counts_by_failure_mode": ds.counts_by_failure_mode,
                "dataset_sha256": ds.dataset_sha256,
            },
            indent=2,
        )
    )
    if args.build_only:
        return 0

    judge = PinnedLLMJudge.from_yaml(root / "configs/judge_pin.yaml", min_interval_s=args.min_interval_s)
    rep = run_expanded_judge_calibration(
        judge,
        dataset_path=args.dataset_out,
        output_path=args.report_out,
        repo_root=root,
    )
    print(
        json.dumps(
            {
                "calibrated_cases": rep["evaluated_ok_cases"],
                "infra_errors": rep["infra_error_cases"],
                "parse_errors": rep["parse_or_schema_error_cases"],
                "range_agreement_rate": rep["range_agreement"]["agreement_rate"],
                "correctness": rep["binary_correctness_agreement"],
                "faithfulness": rep["binary_faithfulness_agreement"],
                "continuous": rep["continuous_calibration"],
                "latency_ms": rep["latency_stats_ms"],
                "cost_usd": rep["cost_usd"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
