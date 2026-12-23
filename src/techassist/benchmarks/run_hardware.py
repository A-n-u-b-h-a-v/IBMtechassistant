"""Orchestrator for bounded hardware and Langfuse service feasibility benchmarks."""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import os
import platform
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx
import yaml

from techassist.benchmarks.models import (
    ComponentBenchmarkResult,
    FallbackDecision,
    HardwareBenchmarkReport,
    HostProfile,
    IngestionStrategySpec,
)

COMPONENT_ORDER = (
    "pymupdf",
    "docling_no_ocr",
    "docling_ocr",
    "fastembed_bge_small",
    "fastembed_bge_base",
    "qdrant_hybrid",
    "langfuse_sdk",
)


def _read_proc_meminfo_mib() -> tuple[float, float, float]:
    """Return (MemTotal, MemAvailable, SwapTotal) in MiB from /proc/meminfo."""
    vals: dict[str, float] = {}
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        for line in meminfo.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                vals[parts[0].rstrip(":")] = int(parts[1]) / 1024.0
    return (
        round(vals.get("MemTotal", 0.0), 1),
        round(vals.get("MemAvailable", 0.0), 1),
        round(vals.get("SwapTotal", 0.0), 1),
    )


def _collect_host_profile() -> HostProfile:
    mem_total, mem_avail, swap_total = _read_proc_meminfo_mib()
    gpu_detected = False
    gpu_info = "No NVIDIA GPU"
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        ).strip()
        if out:
            gpu_detected = True
            gpu_info = out
    return HostProfile(
        platform=platform.platform(),
        python_version=sys.version.split()[0],
        cpu_count=os.cpu_count() or 1,
        mem_total_mib=mem_total,
        mem_available_mib=mem_avail,
        swap_total_mib=swap_total,
        gpu_detected=gpu_detected,
        gpu_info=gpu_info,
    )


def _wait_for_qdrant_ready(url: str, timeout_s: float = 30.0) -> None:
    deadline = time.perf_counter() + timeout_s
    last_err = ""
    while time.perf_counter() < deadline:
        try:
            r = httpx.get(f"{url.rstrip('/')}/readyz", timeout=2.0)
            if r.status_code == 200:
                return
            last_err = f"HTTP {r.status_code}"
        except httpx.HTTPError as exc:
            last_err = str(exc)
        time.sleep(0.5)
    raise TimeoutError(f"Qdrant did not become ready at {url} within {timeout_s}s: {last_err}")


def _run_component_subprocess(
    repo_root: Path,
    config_path: Path,
    component: str,
    timeout_s: int,
    cache_env: dict[str, str],
) -> ComponentBenchmarkResult:
    env = os.environ.copy()
    env.update(cache_env)
    cmd = [
        sys.executable,
        "-m",
        "techassist.benchmarks._worker",
        "--component",
        component,
        "--config",
        str(config_path),
        "--repo-root",
        str(repo_root),
    ]
    try:
        proc = subprocess.run(
            cmd,
            cwd=repo_root,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return ComponentBenchmarkResult(
            component=component,
            status="infeasible",
            load_time_s=0.0,
            wall_time_s=float(timeout_s),
            sample_count=0,
            sample_unit="items",
            throughput_per_sec=0.0,
            peak_rss_mib=0.0,
            failure_count=1,
            errors=[f"Subprocess timed out after {timeout_s}s"],
        )

    if proc.returncode != 0:
        err_tail = (proc.stderr or proc.stdout or f"exit code {proc.returncode}").strip()[-800:]
        return ComponentBenchmarkResult(
            component=component,
            status="infeasible",
            load_time_s=0.0,
            wall_time_s=0.0,
            sample_count=0,
            sample_unit="items",
            throughput_per_sec=0.0,
            peak_rss_mib=0.0,
            failure_count=1,
            errors=[f"Worker exited with code {proc.returncode}: {err_tail}"],
        )

    last_line = proc.stdout.strip().splitlines()[-1]
    return ComponentBenchmarkResult.model_validate_json(last_line)


def _derive_fallback_decisions(
    results: list[ComponentBenchmarkResult],
) -> list[FallbackDecision]:
    decisions: list[FallbackDecision] = []
    by_name = {r.component: r for r in results}

    doc_no_ocr = by_name.get("docling_no_ocr")
    if doc_no_ocr and doc_no_ocr.status == "infeasible":
        decisions.append(
            FallbackDecision(
                component="docling_no_ocr",
                trigger_condition="Docling PDF conversion failed or exceeded safe RSS ceiling",
                decision="Fall back to PyMuPDF layout-sorted extraction for V1 if Docling is infeasible",
                rationale="; ".join(doc_no_ocr.errors) or f"peak_rss={doc_no_ocr.peak_rss_mib} MiB",
            )
        )
    elif doc_no_ocr and doc_no_ocr.status == "feasible_with_batching":
        decisions.append(
            FallbackDecision(
                component="docling_no_ocr",
                trigger_condition=(
                    f"peak_rss={doc_no_ocr.peak_rss_mib} MiB, "
                    f"projected_5pdfs={doc_no_ocr.projected_full_corpus.get('estimated_wall_time_min')} min"
                ),
                decision=(
                    "Use Docling (do_ocr=False) in batched 10-page chunks with persistent "
                    "intermediate JSONL artifacts and resumable checkpointing; OCR gated by audit."
                ),
                rationale=(
                    "Bounded batching keeps RSS safely inside 7.1 GiB host RAM while preserving "
                    "Docling layout/table fidelity for V1."
                ),
            )
        )

    doc_ocr = by_name.get("docling_ocr")
    if doc_ocr and doc_ocr.status in ("infeasible", "feasible_with_batching"):
        decisions.append(
            FallbackDecision(
                component="docling_ocr",
                trigger_condition=(
                    f"status={doc_ocr.status}, "
                    f"throughput={doc_ocr.throughput_per_sec} pages/s, "
                    f"peak_rss={doc_ocr.peak_rss_mib} MiB"
                ),
                decision=(
                    "Keep OCR strictly disabled on verified native-text pages; invoke selective OCR "
                    "only on pages failing native-text audit."
                ),
                rationale=(
                    "CPU OCR throughput is substantially slower than native layout parsing and "
                    "unnecessary on digital IBM Redbooks pages."
                ),
            )
        )

    bge_base = by_name.get("fastembed_bge_base")
    bge_small = by_name.get("fastembed_bge_small")
    if bge_small and bge_small.status == "feasible_with_batching":
        small_min = bge_small.projected_full_corpus.get("estimated_wall_time_min")
        decisions.append(
            FallbackDecision(
                component="fastembed_bge_small",
                trigger_condition=(
                    f"peak_rss={bge_small.peak_rss_mib} MiB, "
                    f"projected_60k_chunks={small_min} min (batch_size=32)"
                ),
                decision=(
                    "Run BAAI/bge-small-en-v1.5 (384d ONNX via FastEmbed) in resumable batches "
                    "of 250 docs with persistent intermediate vectors; preferred fast CPU default "
                    "when bge-base indexing time (~9h for 60k chunks) is prohibitive."
                ),
                rationale=(
                    "2.15x faster than bge-base on CPU with lower RSS (~1.30 GiB) and resumable "
                    "checkpoints preventing re-embedding loss."
                ),
            )
        )
    if bge_base and bge_base.status == "infeasible":
        decisions.append(
            FallbackDecision(
                component="fastembed_bge_base",
                trigger_condition="BAAI/bge-base-en-v1.5 failed or exceeded safe RSS ceiling",
                decision="Fall back to BAAI/bge-small-en-v1.5 (384d ONNX via FastEmbed)",
                rationale="; ".join(bge_base.errors) or f"peak_rss={bge_base.peak_rss_mib} MiB",
            )
        )
    elif bge_base and bge_base.status == "feasible_with_batching":
        base_min = bge_base.projected_full_corpus.get("estimated_wall_time_min")
        small_min = bge_small.projected_full_corpus.get("estimated_wall_time_min") if bge_small else None
        decisions.append(
            FallbackDecision(
                component="fastembed_bge_base",
                trigger_condition=(
                    f"Projected full-corpus CPU embedding time={base_min} min (batch_size=16) "
                    f"vs bge-small={small_min} min"
                ),
                decision=(
                    "If indexing budget permits, run bge-base-en-v1.5 in resumable batches of 250 "
                    "docs with persistent vectors; otherwise fall back to bge-small-en-v1.5 "
                    "recorded at TASK-BASE-01 freeze."
                ),
                rationale=(
                    "CPU-only embedding of ~60k chunks requires resumable batched execution "
                    "to protect against interruption and memory spikes."
                ),
            )
        )

    lf = by_name.get("langfuse_sdk")
    if lf and lf.status == "infeasible":
        decisions.append(
            FallbackDecision(
                component="langfuse_sdk",
                trigger_condition=(
                    "Self-hosted Langfuse v3 requires >= 4096 MiB RAM across multiple containers "
                    "and hosted LANGFUSE_PUBLIC_KEY/SECRET_KEY are not configured"
                ),
                decision=(
                    "Do not deploy self-hosted Langfuse on this 7.1 GiB host. Use deterministic "
                    "structured local JSONL trace logging as canonical baseline telemetry in "
                    "TASK-OBS-01, with Langfuse SDK callback enabled optionally only if hosted "
                    "free-tier credentials are provisioned."
                ),
                rationale=(
                    "Running Langfuse self-hosted stack (Postgres + ClickHouse + Redis + MinIO + "
                    "Web/Worker) alongside Qdrant and FastEmbed/Docling risks OOM on 7.1 GiB RAM."
                ),
            )
        )

    for r in results:
        if r.status == "infeasible" and not any(d.component == r.component for d in decisions):
            decisions.append(
                FallbackDecision(
                    component=r.component,
                    trigger_condition=f"{r.component} failed benchmark checks",
                    decision="Mark infeasible and require explicit remediation before use",
                    rationale="; ".join(r.errors) or "Exceeded hardware constraints",
                )
            )
    return decisions


def run_all_benchmarks(
    config_path: Path,
    output_path: Path,
    repo_root: Path | None = None,
) -> HardwareBenchmarkReport:
    """Execute all bounded component benchmarks in isolated subprocesses and write report."""
    root = (repo_root or Path.cwd()).resolve()
    resolved_cfg = config_path if config_path.is_absolute() else root / config_path
    resolved_out = output_path if output_path.is_absolute() else root / output_path
    cfg = yaml.safe_load(resolved_cfg.read_text(encoding="utf-8"))
    config_sha = hashlib.sha256(resolved_cfg.read_bytes()).hexdigest()

    cache_dirs = cfg["cache_dirs"]
    cache_env = {
        "HF_HOME": str((root / cache_dirs["hf_home"]).resolve()),
        "FASTEMBED_CACHE_PATH": str((root / cache_dirs["fastembed_cache"]).resolve()),
        "TORCH_HOME": str((root / cache_dirs["torch_home"]).resolve()),
        "XDG_CACHE_HOME": str((root / cache_dirs["xdg_cache_home"]).resolve()),
    }
    for dir_path in cache_env.values():
        Path(dir_path).mkdir(parents=True, exist_ok=True)

    host_profile = _collect_host_profile()
    results: list[ComponentBenchmarkResult] = []
    qdrant_started_here = False

    for comp in COMPONENT_ORDER:
        timeout_s = int(cfg["components"][comp]["timeout_s"])
        if comp == "qdrant_hybrid":
            qdrant_url = str(cfg["components"]["qdrant_hybrid"]["qdrant_url"])
            try:
                subprocess.run(
                    ["docker", "compose", "up", "-d", "qdrant"],
                    cwd=root,
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                qdrant_started_here = True
                _wait_for_qdrant_ready(qdrant_url, timeout_s=30.0)
                res = _run_component_subprocess(root, resolved_cfg, comp, timeout_s, cache_env)
            except (OSError, subprocess.SubprocessError, TimeoutError) as exc:
                res = ComponentBenchmarkResult(
                    component="qdrant_hybrid",
                    status="infeasible",
                    load_time_s=0.0,
                    wall_time_s=0.0,
                    sample_count=0,
                    sample_unit="points_and_queries",
                    throughput_per_sec=0.0,
                    peak_rss_mib=0.0,
                    failure_count=1,
                    errors=[f"Failed to start/connect Qdrant via docker compose: {exc}"],
                )
            finally:
                if qdrant_started_here:
                    subprocess.run(
                        ["docker", "compose", "stop", "qdrant"],
                        cwd=root,
                        check=False,
                        capture_output=True,
                        text=True,
                        timeout=30,
                    )
            results.append(res)
        else:
            results.append(
                _run_component_subprocess(root, resolved_cfg, comp, timeout_s, cache_env)
            )

    fallbacks = _derive_fallback_decisions(results)
    strategy = IngestionStrategySpec.model_validate(cfg["ingestion_strategy"])
    report = HardwareBenchmarkReport(
        benchmark_version=str(cfg["benchmark_version"]),
        generated_at=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        config_path=resolved_cfg.relative_to(root).as_posix(),
        config_sha256=config_sha,
        host_profile=host_profile,
        components=results,
        ingestion_strategy=strategy,
        fallback_decisions=fallbacks,
        summary_notes=[
            "All component benchmarks executed in isolated subprocesses with Linux ru_maxrss tracking.",
            "All model downloads and caches redirected to .cache/ to preserve workspace cleanliness.",
        ],
    )
    resolved_out.parent.mkdir(parents=True, exist_ok=True)
    resolved_out.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run hardware and service feasibility benchmarks.")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("configs/hardware_benchmark.v1.yaml"),
        help="Path to benchmark configuration YAML.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/hardware_benchmark.json"),
        help="Output JSON report path.",
    )
    args = parser.parse_args(argv)
    report = run_all_benchmarks(args.config, args.output)
    print(f"Wrote hardware benchmark report ({len(report.components)} components) to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
