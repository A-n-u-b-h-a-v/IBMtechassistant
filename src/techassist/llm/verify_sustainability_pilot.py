"""Strictly read-only verifier for Option B 50-request sustainability pilot and v1.1 refreeze."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
from typing import Any

import yaml

from techassist.evaluation.verify_eval_config import load_eval_config
from techassist.llm.models import LLMPinConfig
from techassist.llm.sustainability_pilot import SustainabilityPilotReport
from techassist.rag.models import BaselinePipelineConfig


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_sustainability_pilot(
    report_path: Path = Path("reports/sustainability_pilot_sensenova_v1.json"),
    manifest_path: Path = Path("reports/config_refreeze_manifest_v1.1.json"),
    *,
    repo_root: Path | None = None,
) -> list[str]:
    """Validate 50-request pilot report, separation of metrics, preserved history, and v1.1 hashes."""
    root = (repo_root or Path.cwd()).resolve()
    rep_abs = report_path if report_path.is_absolute() else (root / report_path)
    if not rep_abs.is_file():
        return [f"Missing sustainability pilot report: {rep_abs}"]

    rep_text = rep_abs.read_text(encoding="utf-8")
    errors: list[str] = []

    if "Bearer " in rep_text and "Bearer ***REDACTED***" not in rep_text:
        errors.append("Unredacted Bearer token pattern detected in pilot report")
    for env_key in ("FREELLMAPI_API_KEY", "HF_TOKEN", "LANGFUSE_SECRET_KEY"):
        secret = os.environ.get(env_key, "").strip()
        if len(secret) >= 8 and secret in rep_text:
            errors.append(f"Secret {env_key} leaked in pilot report")

    try:
        report = SustainabilityPilotReport.model_validate_json(rep_text)
    except Exception as exc:  # noqa: BLE001
        return [*errors, f"Invalid SustainabilityPilotReport schema: {exc}"]

    if report.split_used != "dev":
        errors.append(f"split_used must be 'dev', got {report.split_used!r}")
    if report.sample_size != 50 or len(report.sample_manifest) != 50 or len(report.per_request_results) != 50:
        errors.append(
            f"Expected exactly 50 dev requests, got sample_size={report.sample_size}, "
            f"manifest={len(report.sample_manifest)}, results={len(report.per_request_results)}"
        )

    non_dev = [r.question_id for r in report.per_request_results if r.split != "dev"]
    if non_dev:
        errors.append(f"Non-dev requests present (split isolation violation): {non_dev}")

    low_ctx = [r.question_id for r in report.per_request_results if r.context_chunk_count < 2]
    if low_ctx:
        errors.append(f"Requests lacked realistic multi-chunk RAG contexts (>=2 chunks): {low_ctx}")

    if report.operational_metrics.total_cost_usd > 0.0 or report.candidate_judge_evaluation.cost_usd > 0.0:
        errors.append("Zero-cost constraint violated in pilot or candidate judge evaluation")

    if not report.evaluation_scope_disclaimer.strip():
        errors.append("Missing evaluation_scope_disclaimer distinguishing constructed context vs E2E RAG")

    cv = report.citation_validity_metrics
    if cv.answerable_valid_citations + cv.unanswerable_explanatory_citations != cv.total_valid_citations:
        errors.append(
            "Citation reconciliation mismatch: "
            f"{cv.answerable_valid_citations} + {cv.unanswerable_explanatory_citations} != {cv.total_valid_citations}"
        )

    cc = report.citation_correctness_metrics
    if cc.citation_doc_precision_macro is None or cc.citation_doc_precision_micro is None:
        errors.append("Missing macro or micro citation_doc_precision metrics")

    if len(report.false_positive_abstention_audit) != report.abstention_metrics.fp:
        errors.append(
            f"false_positive_abstention_audit length ({len(report.false_positive_abstention_audit)}) "
            f"!= abstention_metrics.fp ({report.abstention_metrics.fp})"
        )

    op = report.operational_metrics
    if op.reasoning_tokens_mean is None:
        if op.provider_reported_reasoning_tokens_status != "unknown_not_reported_by_provider":
            errors.append(
                "reasoning_tokens_mean is None so provider_reported_reasoning_tokens_status must be "
                "'unknown_not_reported_by_provider'"
            )
        if op.provider_derived_visible_tokens_mean is not None or op.visible_answer_tokens_mean is not None:
            errors.append(
                "provider_derived_visible_tokens_mean/visible_answer_tokens_mean must be None when reasoning_tokens is unknown"
            )

    if (
        report.semantic_answer_correctness is not None
        and report.semantic_answer_correctness.status != "provisional_uncalibrated_judge_estimate"
    ):
        errors.append(
            f"Unexpected semantic_answer_correctness.status={report.semantic_answer_correctness.status!r}"
        )

    for hist_rel in (
        "reports/generation_reliability_v1.json",
        "reports/judge_calibration_v1.json",
    ):
        if not (root / hist_rel).is_file():
            errors.append(f"Preserved historical artifact missing: {hist_rel}")

    if not report.pilot_passed:
        return errors

    # Verify refreeze manifest, historical v1 backups, and active v1.1 configs cleanly.
    for backup_rel in (
        "configs/llm_pin.v1.yaml",
        "configs/judge_pin.v1.yaml",
        "configs/v0_naive.v1.yaml",
        "configs/v1_baseline.v1.yaml",
        "configs/eval.v1.historical.yaml",
    ):
        if not (root / backup_rel).is_file():
            errors.append(f"Historical v1 config backup missing: {backup_rel}")

    man_abs = manifest_path if manifest_path.is_absolute() else (root / manifest_path)
    if not man_abs.is_file():
        errors.append(f"Missing refreeze manifest: {man_abs}")
        return errors

    man = json.loads(man_abs.read_text(encoding="utf-8"))
    for group_key in (
        "historical_v1_configs_sha256",
        "active_v1_1_configs_sha256",
        "supporting_reports_sha256",
    ):
        group = man.get(group_key) or {}
        if not group:
            errors.append(f"Refreeze manifest missing {group_key}")
            continue
        for rel_p, expected_sha in group.items():
            target = root / rel_p
            if not target.is_file():
                errors.append(f"Manifest entry missing file: {rel_p}")
                continue
            actual_sha = _sha256_file(target)
            if actual_sha != expected_sha:
                errors.append(f"SHA-256 mismatch for {rel_p}: expected {expected_sha}, got {actual_sha}")

    # Verify consistent generator & judge pinning across configs.
    gen_pin = LLMPinConfig.model_validate(
        yaml.safe_load((root / "configs" / "llm_pin.yaml").read_text(encoding="utf-8"))
    )
    judge_pin = LLMPinConfig.model_validate(
        yaml.safe_load((root / "configs" / "judge_pin.yaml").read_text(encoding="utf-8"))
    )
    if gen_pin.config_version != "v1.1" or gen_pin.model_id != "sensenova-6.8-flash-lite":
        errors.append(
            f"Unexpected generator pin in configs/llm_pin.yaml: {gen_pin.config_version} / {gen_pin.model_id}"
        )
    if judge_pin.config_version != "v1.1" or judge_pin.model_id != "gemma-4-31b":
        errors.append(
            f"Unexpected judge pin in configs/judge_pin.yaml: {judge_pin.config_version} / {judge_pin.model_id}"
        )
    if gen_pin.model_id == judge_pin.model_id:
        errors.append("Generator and judge must remain distinct model families")

    for b_rel in ("configs/v0_naive.yaml", "configs/v1_baseline.yaml"):
        b_cfg = BaselinePipelineConfig.model_validate(
            yaml.safe_load((root / b_rel).read_text(encoding="utf-8"))
        )
        if not b_cfg.frozen or b_cfg.config_version != "v1.1":
            errors.append(f"{b_rel} must be frozen: true and config_version: v1.1")
        if b_cfg.llm_pin_config != "configs/llm_pin.yaml":
            errors.append(f"{b_rel} must reference configs/llm_pin.yaml")

    eval_cfg = load_eval_config(root / "configs" / "eval.v1.yaml")
    if not eval_cfg.frozen or eval_cfg.eval_version != "v1.1":
        errors.append("configs/eval.v1.yaml must be frozen: true and eval_version: v1.1")
    if eval_cfg.generator_pin_config != "configs/llm_pin.yaml":
        errors.append("configs/eval.v1.yaml must reference configs/llm_pin.yaml")
    if eval_cfg.judge_pin_config != "configs/judge_pin.yaml":
        errors.append("configs/eval.v1.yaml must reference configs/judge_pin.yaml")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify Option B 50-request sustainability pilot and v1.1 refreeze manifest."
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("reports/sustainability_pilot_sensenova_v1.json"),
        help="Path to sustainability pilot report JSON.",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("reports/config_refreeze_manifest_v1.1.json"),
        help="Path to v1.1 config refreeze manifest JSON.",
    )
    args = parser.parse_args(argv)
    errors = verify_sustainability_pilot(args.report, args.manifest)
    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        return 1
    out: dict[str, Any] = {
        "status": "verified",
        "report": str(args.report),
        "manifest": str(args.manifest),
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
