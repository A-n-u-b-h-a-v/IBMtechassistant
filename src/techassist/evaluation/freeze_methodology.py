"""Frozen evaluation methodology manifest verifying readiness prerequisites before TASK-BASE-02."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from techassist.evaluation.verify_eval_config import load_eval_config, verify_eval_config


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_eval_methodology_freeze(
    *,
    repo_root: Path,
    eval_config_path: Path | str = "configs/eval.v1.yaml",
    calibration_report_path: Path | str = "reports/judge_calibration_gemma4_50_v1.json",
    redbooks_audit_path: Path | str = "reports/redbooks_benchmark_audit_v1.json",
    geval_report_path: Path | str = "reports/geval_feasibility_v1.json",
    output_path: Path | str | None = "reports/eval_methodology_freeze_v1.1.json",
) -> dict[str, Any]:
    """Verify and freeze all v1.1 evaluation methodology configs, gates, and readiness artifacts."""
    root = repo_root.resolve()
    eval_abs = (
        Path(eval_config_path) if Path(eval_config_path).is_absolute() else (root / eval_config_path)
    )
    eval_cfg = load_eval_config(eval_abs)
    verified = verify_eval_config(eval_abs, repo_root=root)

    def _res(p: Path | str) -> Path:
        pp = Path(p)
        return pp if pp.is_absolute() else (root / pp)

    cal_abs = _res(calibration_report_path)
    rb_audit_abs = _res(redbooks_audit_path)
    geval_abs = _res(geval_report_path)
    for label, p in (
        ("calibration_report", cal_abs),
        ("redbooks_audit", rb_audit_abs),
        ("geval_feasibility", geval_abs),
    ):
        if not p.is_file():
            raise FileNotFoundError(f"Required readiness artifact missing ({label}): {p}")

    cal_rep = json.loads(cal_abs.read_text(encoding="utf-8"))
    rb_audit = json.loads(rb_audit_abs.read_text(encoding="utf-8"))
    geval_rep = json.loads(geval_abs.read_text(encoding="utf-8"))

    if not cal_rep.get("held_out_excluded") or rb_audit.get("held_out_text_exposed_in_report"):
        raise ValueError("Held-out isolation check failed in readiness reports.")
    if float(cal_rep.get("cost_usd") or 0.0) != 0.0 or float(geval_rep.get("cost_usd") or 0.0) != 0.0:
        raise ValueError("Zero-cost invariant violated in evaluation readiness reports.")

    tracked_files = [
        str(eval_config_path),
        eval_cfg.generator_pin_config,
        eval_cfg.judge_pin_config,
        eval_cfg.v0_config,
        eval_cfg.v1_config,
        "configs/benchmarks/judge_calibration_dev_50.v1.json",
        "configs/benchmarks/redbooks_eval.v1.json",
        str(calibration_report_path),
        str(redbooks_audit_path),
        str(geval_report_path),
    ]
    hashes = {rel: _sha256_file(_res(rel)) for rel in tracked_files if _res(rel).is_file()}

    manifest = {
        "freeze_version": "v1.1",
        "frozen_at": _utc_now(),
        "eval_version": verified["eval_version"],
        "dataset_version": verified["dataset_version"],
        "frozen": eval_cfg.frozen,
        "held_out_policy": eval_cfg.held_out_policy.model_dump(),
        "primary_retrieval_metrics": ["hit_rate@k", "recall@k", "mrr@k", "ndcg@k"],
        "retrieval_ks": eval_cfg.execution.retrieval_ks,
        "deterministic_generation_metrics": [
            "token_f1",
            "exact_match",
            "citation_precision",
            "citation_evidence_coverage",
            "abstention_precision",
            "abstention_recall",
            "abstention_f1",
            "product_version_accuracy",
            "completion_rate",
        ],
        "complementary_ragas": {
            "enabled": eval_cfg.ragas.enabled,
            "version": verified["ragas_version"],
            "metrics": eval_cfg.ragas.metrics,
        },
        "judge_pin": {
            "generator_model_id": verified["generator_model_id"],
            "judge_model_id": verified["judge_model_id"],
            "calibration_status": cal_rep.get("calibration_status"),
            "calibrated_cases": cal_rep.get("evaluated_ok_cases"),
            "total_cases": cal_rep.get("total_cases"),
            "range_agreement_rate": cal_rep.get("range_agreement", {}).get("agreement_rate"),
            "correctness_cohens_kappa": cal_rep.get("binary_correctness_agreement", {}).get(
                "cohens_kappa"
            ),
            "faithfulness_cohens_kappa": cal_rep.get("binary_faithfulness_agreement", {}).get(
                "cohens_kappa"
            ),
            "structured_output_valid_rate": cal_rep.get("structured_output_reliability", {}).get(
                "json_parse_success_rate"
            ),
        },
        "redbooks_benchmark": {
            "suite_id": rb_audit.get("suite_id"),
            "total_questions": rb_audit.get("total_questions"),
            "benchmark_review_status": rb_audit.get("benchmark_review_status"),
            "human_reviewed_count": rb_audit.get("human_reviewed_count"),
            "pending_human_review_count": rb_audit.get("pending_human_review_count"),
            "pdf_anchors_verified": rb_audit.get("integrity_checks", {}).get("pdf_anchors_verified"),
            "docling_v1_blank_benchmark_pages_count": rb_audit.get("integrity_checks", {}).get(
                "docling_v1_blank_benchmark_pages_count"
            ),
        },
        "geval_feasibility": {
            "deepeval_installed": geval_rep.get("deepeval_package_assessment", {}).get(
                "deepeval_installed"
            ),
            "native_geval_cot_evaluated": True,
            "recommended_architecture": geval_rep.get("deepeval_package_assessment", {}).get(
                "recommended_architecture"
            ),
        },
        "cost_usd": 0.0,
        "artifact_sha256s": hashes,
    }
    manifest["freeze_manifest_sha256"] = hashlib.sha256(
        json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    if output_path is not None:
        out_abs = _res(output_path)
        out_abs.parent.mkdir(parents=True, exist_ok=True)
        tmp = out_abs.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        tmp.replace(out_abs)

    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Produce frozen v1.1 evaluation methodology readiness manifest."
    )
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--output", default="reports/eval_methodology_freeze_v1.1.json")
    args = parser.parse_args(argv)
    m = build_eval_methodology_freeze(repo_root=Path(args.repo_root), output_path=args.output)
    print(json.dumps(m, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
