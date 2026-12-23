"""Strictly read-only verifier for TASK-READY-01 generation reliability report and config refreeze."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
from typing import Any

import yaml

from techassist.llm.generation_reliability import (
    REQUIRED_BUDGETS,
    GenerationReliabilityReport,
)
from techassist.llm.models import LLMPinConfig
from techassist.rag.models import BaselinePipelineConfig


def verify_generation_reliability_report(
    report_path: Path = Path("reports/generation_reliability_v1.json"),
    *,
    repo_root: Path | None = None,
) -> list[str]:
    """Validate report completeness, dev-only split safety, zero leaks, and branch consistency."""
    root = (repo_root or Path.cwd()).resolve()
    rep_abs = report_path if report_path.is_absolute() else (root / report_path)
    if not rep_abs.is_file():
        return [f"Missing generation reliability report: {rep_abs}"]

    rep_text = rep_abs.read_text(encoding="utf-8")
    errors: list[str] = []

    if "Bearer " in rep_text and "Bearer ***REDACTED***" not in rep_text:
        errors.append("Unredacted Bearer token pattern detected in report")
    for env_key in ("FREELLMAPI_API_KEY", "HF_TOKEN", "LANGFUSE_SECRET_KEY"):
        secret = os.environ.get(env_key, "").strip()
        if len(secret) >= 8 and secret in rep_text:
            errors.append(f"Secret {env_key} leaked in report")

    try:
        report = GenerationReliabilityReport.model_validate_json(rep_text)
    except Exception as exc:  # noqa: BLE001
        return [*errors, f"Invalid GenerationReliabilityReport schema: {exc}"]

    if report.split_used != "dev":
        errors.append(f"split_used must be 'dev', got {report.split_used!r}")
    if len(report.sample_manifest) < 10:
        errors.append(
            f"sample_manifest must contain >= 10 dev questions, got {len(report.sample_manifest)}"
        )
    non_dev = [m.question_id for m in report.sample_manifest if m.split != "dev"]
    if non_dev:
        errors.append(f"Non-dev questions in sample_manifest (held-out/val isolation violation): {non_dev}")

    if not report.reasoning_control_probes:
        errors.append("reasoning_control_probes must be non-empty")

    observed_budgets = {s.max_tokens for s in report.command_a_2_budget_summaries}
    missing_budgets = set(REQUIRED_BUDGETS) - observed_budgets
    if missing_budgets:
        errors.append(f"Missing required command-a-2 budgets {sorted(missing_budgets)}")

    paid_runs = [s.config_label for s in report.command_a_2_budget_summaries if s.total_cost_usd > 0.0]
    if paid_runs:
        errors.append(f"Non-zero inference cost recorded for: {paid_runs}")

    if report.decision_status == "selected_command_a_2":
        if report.requires_human_model_decision:
            errors.append("selected_command_a_2 must have requires_human_model_decision=False")
        if not report.selected_config:
            errors.append("selected_command_a_2 missing selected_config")
            return errors

        pin_abs = root / "configs" / "llm_pin.yaml"
        if not pin_abs.is_file():
            errors.append("Missing configs/llm_pin.yaml")
            return errors
        pin = LLMPinConfig.model_validate(yaml.safe_load(pin_abs.read_text(encoding="utf-8")))
        if pin.config_version != "v1.1":
            errors.append(f"configs/llm_pin.yaml config_version must be 'v1.1', got {pin.config_version!r}")
        if pin.max_tokens != report.selected_config.get("max_tokens"):
            errors.append(
                f"configs/llm_pin.yaml max_tokens={pin.max_tokens} != selected {report.selected_config.get('max_tokens')}"
            )
        if pin.reasoning_effort != report.selected_config.get("reasoning_effort"):
            errors.append(
                f"configs/llm_pin.yaml reasoning_effort={pin.reasoning_effort!r} != selected {report.selected_config.get('reasoning_effort')!r}"
            )
        if dict(pin.extra_body) != dict(report.selected_config.get("extra_body") or {}):
            errors.append("configs/llm_pin.yaml extra_body mismatch with selected_config")
        actual_sha = hashlib.sha256(rep_abs.read_bytes()).hexdigest()
        if pin.generation_reliability_report_sha256 != actual_sha:
            errors.append("configs/llm_pin.yaml generation_reliability_report_sha256 mismatch")

        llm_pin_refs: list[str] = []
        for rel in ("configs/v0_naive.yaml", "configs/v1_baseline.yaml"):
            cfg_file = root / rel
            if not cfg_file.is_file():
                errors.append(f"Missing baseline config: {rel}")
                continue
            b_cfg = BaselinePipelineConfig.model_validate(
                yaml.safe_load(cfg_file.read_text(encoding="utf-8"))
            )
            if not b_cfg.frozen:
                errors.append(f"{rel} must remain frozen: true")
            if b_cfg.config_version != "v1.1":
                errors.append(f"{rel} config_version must be 'v1.1', got {b_cfg.config_version!r}")
            llm_pin_refs.append(b_cfg.llm_pin_config)
        if len(set(llm_pin_refs)) != 1:
            errors.append(f"V0 and V1 must reference identical llm_pin_config, got {llm_pin_refs}")

    elif report.decision_status == "command_a_2_unsuitable_requires_human_decision":
        if not report.requires_human_model_decision:
            errors.append(
                "command_a_2_unsuitable_requires_human_decision must set requires_human_model_decision=True"
            )
        if not report.alternative_model_evaluations:
            errors.append(
                "command_a_2_unsuitable_requires_human_decision must include >= 1 alternative_model_evaluations"
            )
        paid_alt = [
            a.model_id for a in report.alternative_model_evaluations if a.summary.total_cost_usd > 0.0
        ]
        if paid_alt:
            errors.append(f"Non-zero inference cost recorded in alternative evaluations: {paid_alt}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify TASK-READY-01 generation reliability report cleanly."
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("reports/generation_reliability_v1.json"),
        help="Path to generation_reliability_v1.json.",
    )
    args = parser.parse_args(argv)
    errors = verify_generation_reliability_report(args.report)
    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        return 1
    data: dict[str, Any] = {
        "status": "verified",
        "report": str(args.report),
    }
    print(json.dumps(data, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
