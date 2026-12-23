"""Strictly read-only verifier for pinned baseline LLM configuration."""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path

import yaml

from techassist.llm.feasibility import DISALLOWED_ROUTER_IDS
from techassist.llm.models import LLMFeasibilityReport, LLMPinConfig


def verify_llm_pin(config_path: Path, repo_root: Path | None = None) -> list[str]:
    """Validate pinned LLM config against its verified feasibility report.

    Strictly read-only; returns a list of error strings (empty means valid).
    """
    root = (repo_root or Path.cwd()).resolve()
    resolved_cfg = config_path if config_path.is_absolute() else root / config_path
    if not resolved_cfg.is_file():
        return [f"Missing LLM pin config: {resolved_cfg}"]

    errors: list[str] = []
    cfg_text = resolved_cfg.read_text(encoding="utf-8")
    raw_yaml = yaml.safe_load(cfg_text)
    pin = LLMPinConfig.model_validate(raw_yaml)

    if pin.model_id.lower() in DISALLOWED_ROUTER_IDS:
        errors.append(f"model_id '{pin.model_id}' is a disallowed router/alias slot")
    if pin.allow_fallback is not False:
        errors.append("allow_fallback must be False")
    if pin.cost_tier not in ("free", "local"):
        errors.append(f"cost_tier must be 'free' or 'local', got {pin.cost_tier!r}")

    rep_path = root / pin.feasibility_report_path
    if not rep_path.is_file():
        errors.append(f"Missing feasibility report: {pin.feasibility_report_path}")
        return errors

    rep_text = rep_path.read_text(encoding="utf-8")
    for text_label, text in (("llm_pin.yaml", cfg_text), ("llm_feasibility.json", rep_text)):
        if "Bearer " in text:
            errors.append(f"Secret header pattern found in {text_label}")
        for env_key in ("FREELLMAPI_API_KEY", "HF_TOKEN", "LANGFUSE_SECRET_KEY"):
            secret = os.environ.get(env_key, "").strip()
            if len(secret) >= 8 and secret in text:
                errors.append(f"Secret {env_key} leaked in {text_label}")

    actual_sha = hashlib.sha256(rep_path.read_bytes()).hexdigest()
    if actual_sha != pin.feasibility_report_sha256:
        errors.append(f"Feasibility report SHA-256 mismatch for {pin.feasibility_report_path}")

    report = LLMFeasibilityReport.model_validate_json(rep_path.read_text(encoding="utf-8"))
    matching = [
        p
        for p in report.probes
        if p.gateway_name == pin.gateway_name
        and p.base_url.rstrip("/") == pin.base_url.rstrip("/")
        and p.model_id == pin.model_id
    ]
    if not matching:
        errors.append(
            f"Pinned model '{pin.model_id}' on '{pin.gateway_name}' ({pin.base_url}) "
            "has no probe record in feasibility report"
        )
        return errors

    probe = matching[0]
    if not probe.live_call_ok:
        errors.append(f"Pinned model '{pin.model_id}' failed live probe: {probe.errors}")
    allowed_models = {
        pin.model_id.lower(),
        *(m.strip().lower() for m in pin.accepted_response_models if m.strip()),
    }
    if not probe.response_model or probe.response_model.lower() not in allowed_models:
        errors.append(
            f"Pinned model '{pin.model_id}' failed pin match "
            f"(got {probe.response_model!r}, allowed={sorted(allowed_models)})"
        )
    if not probe.usage_accounting_ok:
        errors.append(f"Pinned model '{pin.model_id}' lacked token usage accounting")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify pinned baseline LLM configuration.")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("configs/llm_pin.yaml"),
        help="Path to llm_pin.yaml.",
    )
    args = parser.parse_args(argv)

    errors = verify_llm_pin(args.config)
    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        return 1
    print(f"LLM pin configuration verified cleanly: {args.config}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
