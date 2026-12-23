"""Bounded DeepEval / G-Eval feasibility comparison without package bloat or Ragas duplication."""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from langchain_core.prompts import ChatPromptTemplate

from techassist.evaluation.calibrate_judge import (
    CalibrationDataset50,
    compute_binary_agreement,
)
from techassist.evaluation.judge import _RE_JSON_BLOCK, PinnedLLMJudge

_GEVAL_SYSTEM = """You are an enterprise IBM RAG evaluator applying a 3-criterion G-Eval rubric.
Follow the explicit evaluation steps before outputting integer scores from 1 (worst) to 5 (best):
Step 1 (Technical Correctness): Compare every technical claim, CLI command, API, and abstention decision against Reference Answer and Context. Score 5 only if accurate (or cleanly abstained with INSUFFICIENT_EVIDENCE when unanswerable); score 1-2 if wrong, fabricated, or missed/false abstention.
Step 2 (Product Version Accuracy): Check whether IBM product editions, versions (e.g., WAS V8 vs V8.5, DB2, DataPower firmware), and applicability constraints match Context strictly without conflating versions. Score 1-2 if a version mismatch or fabricated version exists; 5 if exact.
Step 3 (Procedural Completeness): Check whether required multi-step conditions, parameters, and constraints from Context/Reference are included without critical omissions. Score 1-2 if incomplete or wrongly abstained; 5 if complete.

Return ONLY valid JSON:
{{
  "cot_steps_summary": "<brief 1-2 sentence step summary>",
  "technical_correctness_1_to_5": <int 1..5>,
  "product_version_accuracy_1_to_5": <int 1..5>,
  "procedural_completeness_1_to_5": <int 1..5>
}}"""

_GEVAL_HUMAN = """Question: {question}
Is Unanswerable Ground Truth: {is_unanswerable}
Reference Answer: {reference_answer}
Context:
{context}
Candidate Answer:
{candidate_answer}

Return ONLY the JSON score object:"""

_RE_INT = re.compile(r"\d+")


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _norm_1_to_5(val: Any) -> tuple[int, float]:
    if isinstance(val, bool):
        raise TypeError("Boolean is not a valid 1..5 integer score.")
    if isinstance(val, (int, float)):
        raw = round(float(val))
    else:
        m = _RE_INT.search(str(val))
        if not m:
            raise ValueError(f"Unparseable 1..5 integer score: {val!r}")
        raw = int(m.group(0))
    clamped = max(1, min(5, raw))
    return clamped, round((clamped - 1.0) / 4.0, 4)


def parse_geval_json(raw_text: str) -> dict[str, Any]:
    """Extract and normalize 1..5 G-Eval CoT criteria into [0.0, 1.0] floats."""
    text = raw_text.strip()
    if text.startswith("```"):
        lines = [ln for ln in text.splitlines() if not ln.strip().startswith("```")]
        text = "\n".join(lines).strip()
    m = _RE_JSON_BLOCK.search(text)
    if not m:
        raise ValueError(f"G-Eval output contained no JSON object: {raw_text[:200]!r}")
    data = json.loads(m.group(0))
    tc_raw, tc = _norm_1_to_5(data["technical_correctness_1_to_5"])
    pv_raw, pv = _norm_1_to_5(data["product_version_accuracy_1_to_5"])
    pc_raw, pc = _norm_1_to_5(data["procedural_completeness_1_to_5"])
    composite = round((0.5 * tc) + (0.25 * pv) + (0.25 * pc), 4)
    return {
        "cot_steps_summary": str(data.get("cot_steps_summary") or "").strip(),
        "technical_correctness_raw": tc_raw,
        "product_version_accuracy_raw": pv_raw,
        "procedural_completeness_raw": pc_raw,
        "technical_correctness": tc,
        "product_version_accuracy": pv,
        "procedural_completeness": pc,
        "composite_score": composite,
    }


def _select_stratified_12_cases(dataset: CalibrationDataset50) -> list[Any]:
    quotas = {
        "faithful_exact": 2,
        "proper_abstention": 2,
        "incomplete_procedure": 2,
        "hallucinated_claim": 2,
        "version_confusion": 2,
        "missed_abstention": 1,
        "false_positive_abstention": 1,
    }
    by_mode: dict[str, list[Any]] = {}
    for c in dataset.cases:
        by_mode.setdefault(c.failure_mode, []).append(c)
    selected: list[Any] = []
    for mode, count in quotas.items():
        selected.extend(by_mode.get(mode, [])[:count])
    return selected


def run_geval_feasibility(
    *,
    repo_root: Path,
    judge: PinnedLLMJudge | None = None,
    dataset_path: Path | str = "configs/benchmarks/judge_calibration_dev_50.v1.json",
    calibration_report_path: Path | str = "reports/judge_calibration_gemma4_50_v1.json",
    output_path: Path | str | None = "reports/geval_feasibility_v1.json",
) -> dict[str, Any]:
    """Compare DeepEval/native G-Eval 3-criterion CoT rubric against PinnedLLMJudge on 12 dev cases."""
    root = repo_root.resolve()
    ds_abs = Path(dataset_path) if Path(dataset_path).is_absolute() else (root / dataset_path)
    dataset = CalibrationDataset50.model_validate(json.loads(ds_abs.read_text(encoding="utf-8")))
    sample = _select_stratified_12_cases(dataset)

    cal_abs = (
        Path(calibration_report_path)
        if Path(calibration_report_path).is_absolute()
        else (root / calibration_report_path)
    )
    baseline_by_case: dict[str, dict[str, Any]] = {}
    if cal_abs.is_file():
        cal_data = json.loads(cal_abs.read_text(encoding="utf-8"))
        baseline_by_case = {
            str(r["case_id"]): r for r in cal_data.get("results", []) if r.get("status") == "ok"
        }

    active_judge = judge or PinnedLLMJudge.from_yaml(
        root / "configs/judge_pin.yaml", min_interval_s=1.2
    )
    geval_prompt = ChatPromptTemplate.from_messages(
        [("system", _GEVAL_SYSTEM), ("human", _GEVAL_HUMAN)]
    )

    t0 = time.perf_counter()
    items: list[dict[str, Any]] = []
    for c in sample:
        base_row = baseline_by_case.get(c.case_id)
        base_scores = base_row["scores"] if base_row else None
        base_latency = base_row.get("latency_ms") if base_row else None

        try:
            active_judge._pace()
            msgs = geval_prompt.format_messages(
                question=c.question,
                is_unanswerable=str(c.is_unanswerable),
                reference_answer=c.reference_answer,
                context=c.context,
                candidate_answer=c.candidate_answer,
            )
            active_judge._last_call_ts = time.monotonic()
            ai_msg, rec = active_judge.pinned_model.invoke(msgs)
            raw_txt = getattr(ai_msg, "content", ai_msg)
            parsed = parse_geval_json(raw_txt if isinstance(raw_txt, str) else str(raw_txt))
            items.append(
                {
                    "case_id": c.case_id,
                    "suite_id": c.suite_id,
                    "failure_mode": c.failure_mode,
                    "expected_correct": c.expected_correct,
                    "status": "ok",
                    "geval": parsed,
                    "geval_latency_ms": rec.latency_ms,
                    "geval_completion_tokens": rec.completion_tokens,
                    "baseline_judge": base_scores,
                    "baseline_latency_ms": base_latency,
                    "cost_usd": rec.cost_usd,
                }
            )
        except Exception as exc:  # noqa: BLE001
            items.append(
                {
                    "case_id": c.case_id,
                    "suite_id": c.suite_id,
                    "failure_mode": c.failure_mode,
                    "expected_correct": c.expected_correct,
                    "status": "error",
                    "error": f"{type(exc).__name__}: {exc}",
                    "baseline_judge": base_scores,
                    "baseline_latency_ms": base_latency,
                    "cost_usd": 0.0,
                }
            )

    ok_items = [it for it in items if it["status"] == "ok"]
    y_true = [bool(it["expected_correct"]) for it in ok_items]
    y_geval = [float(it["geval"]["composite_score"]) >= 0.7 for it in ok_items]
    geval_agree = compute_binary_agreement(y_true, y_geval)

    base_paired = [it for it in ok_items if it.get("baseline_judge") is not None]
    base_agree = (
        compute_binary_agreement(
            [bool(it["expected_correct"]) for it in base_paired],
            [float(it["baseline_judge"]["correctness"]) >= 0.7 for it in base_paired],
        )
        if base_paired
        else None
    )

    ver_items = [it for it in ok_items if it["failure_mode"] == "version_confusion"]
    inc_items = [it for it in ok_items if it["failure_mode"] == "incomplete_procedure"]
    geval_lats = [float(it["geval_latency_ms"]) for it in ok_items if it.get("geval_latency_ms")]
    base_lats = [float(it["baseline_latency_ms"]) for it in base_paired if it.get("baseline_latency_ms")]

    deepeval_installed = importlib.util.find_spec("deepeval") is not None
    report = {
        "report_version": "v1",
        "generated_at": _utc_now(),
        "judge_model_id": active_judge.pin_config.model_id,
        "split_used": "dev",
        "held_out_excluded": True,
        "sample_size": len(sample),
        "ok_count": len(ok_items),
        "error_count": len(items) - len(ok_items),
        "wall_time_s": round(time.perf_counter() - t0, 2),
        "cost_usd": round(sum(float(it.get("cost_usd") or 0.0) for it in items), 4),
        "deepeval_package_assessment": {
            "deepeval_installed": deepeval_installed,
            "ragas_already_pinned": "ragas==0.4.4",
            "duplication_with_ragas": [
                "DeepEval FaithfulnessMetric / AnswerRelevancyMetric / ContextualPrecisionMetric / ContextualRecallMetric duplicate Ragas 0.4.4 metrics already integrated in src/techassist/evaluation/ragas_adapter.py.",
                "Adding deepeval dependency would introduce heavy transitive packages and require custom DeepEvalBaseLLM gateway wrappers for freellmapi with zero benefit to deterministic retrieval metrics.",
            ],
            "native_geval_cot_implemented": True,
            "recommended_architecture": (
                "Keep deterministic retrieval metrics (HitRate@K, Recall@K, MRR@K, nDCG@K) as primary retrieval measurements, "
                "preserve pinned Ragas 0.4.4 + PinnedLLMJudge as the core evaluation stack without installing deepeval, "
                "and retain lightweight native 3-criterion G-Eval CoT rubric solely as an optional diagnostic lens on product-version and procedural-completeness subsets."
            ),
        },
        "comparative_metrics": {
            "geval_structured_valid_rate": round(len(ok_items) / max(len(items), 1), 4),
            "geval_binary_agreement": geval_agree,
            "baseline_judge_binary_agreement": base_agree,
            "version_confusion_detected_by_geval_rate": round(
                sum(1 for it in ver_items if it["geval"]["product_version_accuracy"] <= 0.5)
                / max(len(ver_items), 1),
                4,
            ),
            "incomplete_procedure_detected_by_geval_rate": round(
                sum(1 for it in inc_items if it["geval"]["procedural_completeness"] <= 0.75)
                / max(len(inc_items), 1),
                4,
            ),
            "geval_mean_latency_ms": round(statistics.mean(geval_lats), 2) if geval_lats else 0.0,
            "baseline_mean_latency_ms": round(statistics.mean(base_lats), 2) if base_lats else None,
        },
        "items": items,
    }

    if output_path is not None:
        out_abs = Path(output_path) if Path(output_path).is_absolute() else (root / output_path)
        out_abs.parent.mkdir(parents=True, exist_ok=True)
        tmp = out_abs.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        tmp.replace(out_abs)

    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run bounded DeepEval / native G-Eval feasibility comparison on 12 dev cases."
    )
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--output", default="reports/geval_feasibility_v1.json")
    args = parser.parse_args(argv)

    rep = run_geval_feasibility(repo_root=Path(args.repo_root), output_path=args.output)
    print(
        json.dumps(
            {
                "sample_size": rep["sample_size"],
                "ok_count": rep["ok_count"],
                "deepeval_installed": rep["deepeval_package_assessment"]["deepeval_installed"],
                "comparative_metrics": rep["comparative_metrics"],
                "cost_usd": rep["cost_usd"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
