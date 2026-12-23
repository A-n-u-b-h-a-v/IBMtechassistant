"""Unit and integration tests for TASK-HW-01 hardware & service feasibility benchmarks."""

import hashlib
import os
from pathlib import Path

from techassist.benchmarks.models import (
    ComponentBenchmarkResult,
    FallbackDecision,
    HardwareBenchmarkReport,
    HostProfile,
    IngestionStrategySpec,
)
from techassist.benchmarks.verify_hardware import REQUIRED_COMPONENTS, verify_hardware_report

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def _build_sample_report(tmp_path: Path) -> tuple[Path, Path]:
    cfg_path = tmp_path / "configs" / "hw.yaml"
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg_path.write_text("benchmark_version: v1\n", encoding="utf-8")
    cfg_sha = hashlib.sha256(cfg_path.read_bytes()).hexdigest()

    components = []
    for name in sorted(REQUIRED_COMPONENTS):
        status = "infeasible" if name == "langfuse_sdk" else "feasible"
        components.append(
            ComponentBenchmarkResult(
                component=name,
                status=status,
                load_time_s=0.1,
                wall_time_s=0.5,
                sample_count=10,
                sample_unit="items",
                throughput_per_sec=20.0,
                peak_rss_mib=120.0,
                failure_count=0,
            )
        )

    report = HardwareBenchmarkReport(
        benchmark_version="v1",
        generated_at="2026-12-05T00:00:00Z",
        config_path="configs/hw.yaml",
        config_sha256=cfg_sha,
        host_profile=HostProfile(
            platform="Linux-x86_64",
            python_version="3.12.16",
            cpu_count=12,
            mem_total_mib=7270.0,
            mem_available_mib=3000.0,
            swap_total_mib=8192.0,
            gpu_detected=False,
            gpu_info="No NVIDIA GPU",
        ),
        components=components,
        ingestion_strategy=IngestionStrategySpec(
            pdf_page_batch_size=10,
            corpus_doc_batch_size=250,
            embedding_batch_size=16,
            qdrant_upsert_batch_size=100,
            artifact_root=".cache/artifacts",
            checkpoint_ledger_path=".cache/artifacts/checkpoint.sqlite3",
            checkpoint_key_fields=["doc_id", "file_sha256", "stage"],
            resumable=True,
            persistent_intermediate_artifacts=True,
        ),
        fallback_decisions=[
            FallbackDecision(
                component="langfuse_sdk",
                trigger_condition="Self-hosted infeasible on 7.1 GiB host",
                decision="Use local JSONL trace logging",
                rationale="Avoids OOM",
            )
        ],
    )
    report_path = tmp_path / "reports" / "hw.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
    return report_path, cfg_path


def test_verify_hardware_report_rejects_missing_fallback_and_tampering(tmp_path: Path) -> None:
    report_path, cfg_path = _build_sample_report(tmp_path)
    assert verify_hardware_report(report_path, repo_root=tmp_path) == []

    report = HardwareBenchmarkReport.model_validate_json(report_path.read_text(encoding="utf-8"))
    no_fb = report.model_copy(update={"fallback_decisions": []})
    report_path.write_text(no_fb.model_dump_json(), encoding="utf-8")
    errs = verify_hardware_report(report_path, repo_root=tmp_path)
    assert any("requires an explicit fallback decision" in e for e in errs)

    missing_comp = report.model_copy(
        update={"components": [c for c in report.components if c.component != "pymupdf"]}
    )
    report_path.write_text(missing_comp.model_dump_json(), encoding="utf-8")
    errs2 = verify_hardware_report(report_path, repo_root=tmp_path)
    assert any("Missing required benchmark components" in e for e in errs2)

    report_path.write_text(report.model_dump_json(), encoding="utf-8")
    cfg_path.write_text("benchmark_version: tampered\n", encoding="utf-8")
    errs3 = verify_hardware_report(report_path, repo_root=tmp_path)
    assert any("SHA-256 mismatch" in e for e in errs3)


def test_real_hardware_benchmark_report_passes_verification() -> None:
    report_path = REPO_ROOT / "reports" / "hardware_benchmark.json"
    assert report_path.is_file(), "Run techassist.benchmarks.run_hardware first"
    errors = verify_hardware_report(report_path, repo_root=REPO_ROOT)
    assert errors == [], f"Hardware benchmark verification failed: {errors}"

    report = HardwareBenchmarkReport.model_validate_json(report_path.read_text(encoding="utf-8"))
    assert report.host_profile.cpu_count >= 1
    assert report.host_profile.mem_total_mib > 0
    assert {c.component for c in report.components} == REQUIRED_COMPONENTS
    assert report.ingestion_strategy.resumable is True
    assert report.ingestion_strategy.persistent_intermediate_artifacts is True

    raw = report_path.read_text(encoding="utf-8")
    for env_key in ("HF_TOKEN", "FREELLMAPI_API_KEY", "LANGFUSE_SECRET_KEY"):
        secret = os.environ.get(env_key, "").strip()
        if len(secret) >= 8:
            assert secret not in raw
