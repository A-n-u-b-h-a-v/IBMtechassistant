"""Strictly read-only verifier for TASK-HW-01 hardware benchmark report."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

from techassist.benchmarks.models import HardwareBenchmarkReport

REQUIRED_COMPONENTS = {
    "pymupdf",
    "docling_no_ocr",
    "docling_ocr",
    "fastembed_bge_small",
    "fastembed_bge_base",
    "qdrant_hybrid",
    "langfuse_sdk",
}


def verify_hardware_report(
    report_path: Path, repo_root: Path | None = None
) -> list[str]:
    """Validate hardware benchmark report schema, config hash, components, and fallbacks.

    Strictly read-only; returns a list of error strings (empty means valid).
    """
    root = (repo_root or Path.cwd()).resolve()
    resolved_report = report_path if report_path.is_absolute() else root / report_path
    if not resolved_report.is_file():
        return [f"Missing hardware benchmark report: {resolved_report}"]

    errors: list[str] = []
    report = HardwareBenchmarkReport.model_validate_json(
        resolved_report.read_text(encoding="utf-8")
    )

    cfg_path = root / report.config_path
    if not cfg_path.is_file():
        errors.append(f"Missing benchmark config: {report.config_path}")
    else:
        actual_sha = hashlib.sha256(cfg_path.read_bytes()).hexdigest()
        if actual_sha != report.config_sha256:
            errors.append(f"Benchmark config SHA-256 mismatch for {report.config_path}")

    found_components = {c.component for c in report.components}
    missing = sorted(REQUIRED_COMPONENTS - found_components)
    if missing:
        errors.append(f"Missing required benchmark components: {missing}")

    if len(found_components) != len(report.components):
        errors.append("Duplicate component entries found in hardware benchmark report")

    fallback_components = {fb.component for fb in report.fallback_decisions}
    for comp in report.components:
        if comp.status in ("feasible", "feasible_with_batching"):
            if comp.failure_count != 0:
                errors.append(f"{comp.component}: feasible status cannot have failure_count > 0")
            if comp.peak_rss_mib <= 0:
                errors.append(f"{comp.component}: peak_rss_mib must be > 0")
        if comp.status in ("infeasible", "feasible_with_batching") and (
            comp.component not in fallback_components
        ):
            errors.append(
                f"{comp.component}: status '{comp.status}' requires an explicit fallback decision"
            )

    strat = report.ingestion_strategy
    if not strat.resumable:
        errors.append("ingestion_strategy.resumable must be True")
    if not strat.persistent_intermediate_artifacts:
        errors.append("ingestion_strategy.persistent_intermediate_artifacts must be True")
    if not strat.checkpoint_key_fields:
        errors.append("ingestion_strategy.checkpoint_key_fields must not be empty")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify hardware benchmark JSON report.")
    parser.add_argument(
        "report",
        type=Path,
        nargs="?",
        default=Path("reports/hardware_benchmark.json"),
        help="Path to hardware_benchmark.json report.",
    )
    args = parser.parse_args(argv)

    errors = verify_hardware_report(args.report)
    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        return 1
    print(f"Hardware benchmark report verified cleanly: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
