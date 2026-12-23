"""Strictly read-only verifier for durable TASK-BASE-02 baseline reports."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

_SECRET_PATTERN = re.compile(
    r"(?i)(api[_-]?key|secret[_-]?key|bearer\s+[a-z0-9._-]{12,}|sk-[a-z0-9]{16,})"
)


def verify_baseline_report(
    report_path: Path | str = Path("reports/baseline_v0_v1.json"),
    *,
    repo_root: Path | None = None,
) -> tuple[bool, list[str], dict[str, Any]]:
    """Validate baseline_v0_v1.json integrity, pin isolation, and SHA-256 checksums read-only."""
    root = (repo_root or Path.cwd()).resolve()
    rep_file = Path(report_path)
    if not rep_file.is_absolute():
        rep_file = root / rep_file

    errors: list[str] = []
    if not rep_file.is_file():
        return False, [f"Baseline report not found: {rep_file}"], {}

    raw_text = rep_file.read_text(encoding="utf-8")
    if _SECRET_PATTERN.search(raw_text):
        errors.append("Potential secret material detected in baseline report.")

    data = json.loads(raw_text)

    checks = (
        (data.get("task_id") == "TASK-BASE-02", "task_id must equal 'TASK-BASE-02'"),
        (data.get("report_version") == "v1", "report_version must equal 'v1'"),
        (data.get("split_evaluated") == "dev", "split_evaluated must equal 'dev'"),
        (data.get("held_out_locked") is True, "held_out_locked must be True"),
        (data.get("held_out_accessed") is False, "held_out_accessed must be False"),
        (
            data.get("v2_optimizations_implemented") is False,
            "v2_optimizations_implemented must be False",
        ),
        (data.get("deepeval_installed") is False, "deepeval_installed must be False"),
        (float(data.get("cost_usd", -1)) == 0.0, "cost_usd must equal 0.0"),
        (bool(data.get("attribution_disclaimer")), "Missing non-attribution disclaimer"),
        (
            data.get("semantic_evaluation_status")
            in {"complete", "incomplete_provider_quota_blocked"},
            "semantic_evaluation_status must be 'complete' or 'incomplete_provider_quota_blocked'",
        ),
        (
            "no-context grounded control" in str(data.get("closed_book_label", "")).lower(),
            "closed_book_label must explicitly identify closed_book as no-context grounded control",
        ),
    )
    for ok, msg in checks:
        if not ok:
            errors.append(msg)

    cls = data.get("benchmark_classification", {})
    if cls.get("official_approved") != ["techqa_rag_eval_v1.1", "watsonx_docs_qa_v1.1"]:
        errors.append("benchmark_classification.official_approved mismatch.")
    if cls.get("provisional_pending_human_review") != ["redbooks_eval_v1"]:
        errors.append("benchmark_classification.provisional_pending_human_review mismatch.")

    s1 = data.get("stage1_retrieval_summary", {})
    if s1.get("llm_calls") != 0:
        errors.append(f"Stage 1 must have 0 LLM calls, got {s1.get('llm_calls')}")
    if s1.get("total_dev_questions") != 522:
        errors.append(f"Stage 1 must evaluate 522 dev questions, got {s1.get('total_dev_questions')}")

    # Verify TechQA >512-token long-query failures preserved in original denominator (n=306 / n=304)
    tq_v1 = (
        s1.get("official_benchmarks", {})
        .get("techqa_rag_eval_v1.1", {})
        .get("conditions", {})
        .get("v1_baseline", {})
    )
    if tq_v1.get("query_token_limit_failures_total") != 3:
        errors.append("TechQA Stage 1 must preserve 3 query_token_limit_failures_total.")
    if tq_v1.get("answerable_evaluated") != 306:
        errors.append("TechQA Stage 1 must preserve original denominator answerable_evaluated == 306.")
    if tq_v1.get("answerable_retrievable_within_512_tokens") != 304:
        errors.append(
            "TechQA Stage 1 must preserve conditional answerable_retrievable_within_512_tokens == 304."
        )

    # Verify official pooled Hit@8 (0.6547 -> 0.6697) and CI including zero
    p8 = data.get("official_pooled_hit8_summary", {})
    if abs(float(p8.get("v0_hit_rate_8", -1.0)) - 0.6547) > 1e-4:
        errors.append(f"Unexpected official pooled V0 Hit@8: {p8.get('v0_hit_rate_8')}")
    if abs(float(p8.get("v1_hit_rate_8", -1.0)) - 0.6697) > 1e-4:
        errors.append(f"Unexpected official pooled V1 Hit@8: {p8.get('v1_hit_rate_8')}")
    if p8.get("ci_includes_zero") is not True:
        errors.append("official_pooled_hit8_summary.ci_includes_zero must be True.")
    ci_lo = p8.get("ci95_low")
    ci_hi = p8.get("ci95_high")
    if ci_lo is None or ci_hi is None or not (float(ci_lo) <= 0.0 <= float(ci_hi)):
        errors.append("official_pooled_hit8_summary 95% CI must span zero.")

    s2 = data.get("stage2_generation_summary", {})
    if s2.get("sample_questions_total") != 72:
        errors.append(f"Stage 2 must evaluate 72 sample questions, got {s2.get('sample_questions_total')}")
    gen_pin = s2.get("generator_pin", {})
    if gen_pin.get("model_id") != "sensenova-6.8-flash-lite":
        errors.append(f"Unexpected generator model_id: {gen_pin.get('model_id')}")
    if gen_pin.get("model_pin_violations", 1) != 0:
        errors.append(f"Model pin violations present: {gen_pin.get('model_pin_violations')}")

    orc_lim = data.get("oracle_context_limitations", {})
    if orc_lim.get("reliable_generation_upper_bound") is not False:
        errors.append("oracle_context_limitations.reliable_generation_upper_bound must be False.")

    s3 = data.get("stage3_semantic_summary", {})
    j_pin = s3.get("judge_pin", {})
    if j_pin.get("model_id") != "gemma-4-31b":
        errors.append(f"Unexpected judge model_id: {j_pin.get('model_id')}")
    j_rel = s3.get("overall_judge_reliability", {})
    if "judge_completion_rate" not in j_rel or "conditional_scores" not in j_rel:
        errors.append("Stage 3 must report judge_completion_rate alongside conditional_scores.")

    # Verify exact 288-item judge reconciliation
    if j_rel.get("total_expected") != 288:
        errors.append(f"Stage 3 overall total_expected must equal 288, got {j_rel.get('total_expected')}")
    else:
        rel_sum = (
            int(j_rel.get("scored_ok", 0))
            + int(j_rel.get("parse_error_count", 0))
            + int(j_rel.get("truncated_count", 0))
            + int(j_rel.get("infra_error_count", 0))
            + int(j_rel.get("skipped_incomplete_stage2", 0))
            + int(j_rel.get("unattempted_count", 0))
        )
        if rel_sum != 288:
            errors.append(f"Stage 3 overall judge reconciliation sum != 288 (got {rel_sum})")

    rec_tbl = s3.get("reconciliation_by_suite_and_condition", {})
    rec_blocks = rec_tbl.get("blocks", [])
    rec_sum = rec_tbl.get("sum_across_12_blocks", {})
    if len(rec_blocks) != 12:
        errors.append(f"Expected 12 Stage 3 reconciliation blocks, got {len(rec_blocks)}")
    for k in (
        "total_expected",
        "attempted",
        "scored_ok",
        "parse_error_count",
        "truncated_count",
        "infra_error_count",
        "skipped_incomplete_stage2",
        "unattempted_count",
    ):
        if rec_sum.get(k) != j_rel.get(k):
            errors.append(f"Reconciliation mismatch on {k}: 12-block sum {rec_sum.get(k)} != {j_rel.get(k)}")

    # Ensure no 0.0 score imputation when scored_ok == 0 or Ragas is blocked
    for blk in rec_blocks:
        sec = "provisional_benchmarks" if blk["suite_id"] == "redbooks_eval_v1" else "official_benchmarks"
        cond_blk = (
            s3.get(sec, {})
            .get(blk["suite_id"], {})
            .get("conditions", {})
            .get(blk["condition"], {})
        )
        if blk.get("scored_ok", 0) == 0 and cond_blk.get("conditional_scores"):
            errors.append(
                f"Block {blk['suite_id']}/{blk['condition']} has scored_ok=0 but non-empty conditional_scores."
            )

    ragas_eval = s3.get("ragas_evaluation", {})
    if data.get("semantic_evaluation_status") == "incomplete_provider_quota_blocked":
        for sec in ("official_benchmarks", "provisional_benchmarks"):
            for sid, conds in ragas_eval.get(sec, {}).items():
                for cond, sub in conds.items():
                    if sub.get("status") == "infra_rate_limit_blocked" and sub.get("scores"):
                        errors.append(
                            f"Blocked Ragas sub-run {sid}/{cond} must have empty scores {{}}, not imputed scores."
                        )

    if not data.get("matched_v0_v1_analysis", {}).get("by_suite"):
        errors.append("Missing matched_v0_v1_analysis.by_suite.")
    if not data.get("provider_circuit_breaker", {}).get("class"):
        errors.append("Missing provider_circuit_breaker.")
    if not data.get("task_exp_01_proposal", {}).get("experiments"):
        errors.append("Missing task_exp_01_proposal.experiments.")
    if not data.get("failure_analysis", {}).get("counts_by_condition"):
        errors.append("Missing failure_analysis.counts_by_condition.")
    if "infrastructure_and_incomplete_evaluations" not in data:
        errors.append("Missing infrastructure_and_incomplete_evaluations block.")
    if not data.get("prioritized_v2_hypotheses"):
        errors.append("Missing prioritized_v2_hypotheses.")

    sha_map = data.get("artifact_sha256s", {})
    if not sha_map:
        errors.append("Missing artifact_sha256s.")
    for rel, expected_sha in sha_map.items():
        target = root / rel
        if not target.is_file():
            errors.append(f"Referenced artifact missing: {rel}")
            continue
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != expected_sha:
            errors.append(f"SHA-256 mismatch for {rel}: {actual} != {expected_sha}")

    summary = {
        "verified": len(errors) == 0,
        "report_path": str(report_path),
        "stage1_total_dev": s1.get("total_dev_questions"),
        "stage2_sample_questions": s2.get("sample_questions_total"),
        "judge_completion_rate": j_rel.get("judge_completion_rate"),
        "infra_incidents": data.get("infrastructure_and_incomplete_evaluations", {}).get(
            "total_stage2_or_stage3_incidents"
        ),
        "cost_usd": data.get("cost_usd"),
        "errors": errors,
    }
    return len(errors) == 0, errors, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify baseline_v0_v1.json strictly read-only.")
    parser.add_argument(
        "report",
        nargs="?",
        type=Path,
        default=Path("reports/baseline_v0_v1.json"),
        help="Path to baseline_v0_v1.json report.",
    )
    args = parser.parse_args(argv)
    ok, _errs, summary = verify_baseline_report(args.report)
    print(json.dumps(summary, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
