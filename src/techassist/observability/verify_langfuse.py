"""Hosted Langfuse authentication and remote trace-delivery verification CLI (TASK-READY-05)."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

from techassist.observability.tracer import (
    ObservabilityEnvSettings,
    RAGObservabilityManager,
)

SYNTHETIC_FAKE_BEARER = "Bearer sk-fake-readiness-test-token-1234567890"


def verify_langfuse_delivery(
    *,
    config_path: Path = Path("configs/observability.v1.yaml"),
    output_path: Path = Path("reports/langfuse_verification_v1.json"),
    repo_root: Path | None = None,
    poll_attempts: int = 8,
    poll_interval_s: float = 1.5,
) -> dict[str, Any]:
    """Verify hosted Langfuse credentials, export one sanitized trace, and confirm remote retrieval."""
    root = (repo_root or Path.cwd()).resolve()
    cfg_abs = config_path if config_path.is_absolute() else (root / config_path)
    out_abs = output_path if output_path.is_absolute() else (root / output_path)

    env = ObservabilityEnvSettings()
    pub = env.langfuse_public_key.get_secret_value().strip() if env.langfuse_public_key else ""
    sec = env.langfuse_secret_key.get_secret_value().strip() if env.langfuse_secret_key else ""
    resolved_host = (
        env.langfuse_host or env.langfuse_base_url or "https://cloud.langfuse.com"
    ).strip().rstrip("/")

    mgr = RAGObservabilityManager.from_yaml(cfg_abs, repo_root=root)

    projects_http_status: int | None = None
    projects_count: int | None = None
    auth_probe_error: str | None = None
    if pub and sec:
        try:
            proj_resp = httpx.get(
                f"{resolved_host}/api/public/projects",
                auth=(pub, sec),
                timeout=10.0,
            )
            projects_http_status = proj_resp.status_code
            if proj_resp.status_code == 200:
                projects_count = len(proj_resp.json().get("data", []))
        except httpx.HTTPError as exc:
            auth_probe_error = f"{type(exc).__name__}: {exc}"

    sess = mgr.start_trace(
        trace_name="task_ready_05_langfuse_delivery_check",
        pipeline_id="v1_baseline",
        dataset_version=mgr.config.dataset_version,
        eval_version=mgr.config.eval_version,
        split="dev",
        query_preview="TASK-READY-05 hosted Langfuse verification probe",
    )
    sess.add_stage_span(
        stage="evaluation",
        latency_ms=1.0,
        status="ok",
        attributes={
            "verification_purpose": "TASK-READY-05 hosted delivery & sanitization check",
            "synthetic_secret_probe": SYNTHETIC_FAKE_BEARER,
            "llm_calls": 0,
        },
        cost_usd=0.0,
    )
    record = sess.finish()

    # Ensure buffered spans are flushed cleanly if client initialized.
    if mgr.langfuse._client is not None:
        try:
            mgr.langfuse._client.flush()
        except Exception as exc:  # noqa: BLE001
            record.observability_errors.append(f"Langfuse flush failed: {type(exc).__name__}: {exc}")

    trace_path = mgr.local_sink.path
    local_jsonl_persisted = False
    secret_leak_detected = False
    synthetic_secret_redacted_locally = False
    if trace_path.is_file():
        lines = [ln for ln in trace_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        for ln in lines:
            parsed = json.loads(ln)
            if parsed.get("trace_id") == record.trace_id:
                local_jsonl_persisted = True
                serialized = json.dumps(parsed)
                synthetic_secret_redacted_locally = (
                    "sk-fake-readiness-test-token" not in serialized
                    and "REDACTED" in serialized
                )
        raw_blob = trace_path.read_text(encoding="utf-8")
        for env_key in (
            "FREELLMAPI_API_KEY",
            "FREEAIAPI_API_KEY",
            "GEMINI_API_KEY",
            "VOYAGE_API_KEY",
            "VOYAGE_API_KEY_1",
            "VOYAGE_API_KEY_2",
            "VOYAGE_API_KEY_3",
            "VOYAGE_API_KEY_4",
            "HF_TOKEN",
            "LANGFUSE_SECRET_KEY",
            "LANGFUSE_PUBLIC_KEY",
        ):
            val = os.environ.get(env_key, "").strip()
            if len(val) >= 6 and val in raw_blob:
                secret_leak_detected = True

    remote_trace_verified = False
    remote_http_status: int | None = None
    remote_span_count: int | None = None
    remote_secret_leak_detected = False
    remote_synthetic_secret_redacted = False
    remote_error: str | None = None

    if mgr.langfuse.status == "active_hosted" and pub and sec:
        for attempt in range(max(1, poll_attempts)):
            try:
                tr_resp = httpx.get(
                    f"{resolved_host}/api/public/v2/observations",
                    params={
                        "fields": "core,basic,metadata",
                        "traceId": record.trace_id,
                        "limit": 20,
                    },
                    auth=(pub, sec),
                    timeout=10.0,
                )
                remote_http_status = tr_resp.status_code
                if tr_resp.status_code == 200:
                    payload = tr_resp.json()
                    obs_list = payload.get("data") or []
                    if isinstance(obs_list, list) and len(obs_list) > 0:
                        remote_trace_verified = any(
                            o.get("traceId") == record.trace_id for o in obs_list
                        )
                        remote_span_count = len(obs_list)
                        blob = tr_resp.text
                        remote_synthetic_secret_redacted = (
                            "sk-fake-readiness-test-token" not in blob
                        )
                        for env_key in (
                            "FREELLMAPI_API_KEY",
                            "FREEAIAPI_API_KEY",
                            "GEMINI_API_KEY",
                            "VOYAGE_API_KEY",
                            "VOYAGE_API_KEY_1",
                            "VOYAGE_API_KEY_2",
                            "VOYAGE_API_KEY_3",
                            "VOYAGE_API_KEY_4",
                            "HF_TOKEN",
                            "LANGFUSE_SECRET_KEY",
                        ):
                            val = os.environ.get(env_key, "").strip()
                            if len(val) >= 6 and val in blob:
                                remote_secret_leak_detected = True
                        break
                    remote_error = "Pending ingestion (0 observations yet)"
                else:
                    remote_error = f"HTTP {tr_resp.status_code}"
            except httpx.HTTPError as exc:
                remote_error = f"{type(exc).__name__}: {exc}"
            if attempt < poll_attempts - 1:
                time.sleep(poll_interval_s)

    report = {
        "report_version": "v1",
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "observability_config": str(config_path),
        "canonical_jsonl_enabled": mgr.config.local_jsonl.enabled and mgr.config.local_jsonl.canonical,
        "canonical_jsonl_path": str(trace_path.relative_to(root))
        if trace_path.is_relative_to(root)
        else str(trace_path),
        "local_jsonl_persisted": local_jsonl_persisted,
        "synthetic_secret_redacted_locally": synthetic_secret_redacted_locally,
        "secret_leak_detected": secret_leak_detected,
        "resolved_host": resolved_host,
        "credentials_present": {
            "langfuse_public_key": bool(pub),
            "langfuse_secret_key": bool(sec),
            "langfuse_host_env": bool(env.langfuse_host),
            "langfuse_base_url_env": bool(env.langfuse_base_url),
        },
        "langfuse_status": mgr.langfuse.status,
        "langfuse_init_error": mgr.langfuse.init_error,
        "projects_endpoint_http_status": projects_http_status,
        "projects_count": projects_count,
        "auth_probe_error": auth_probe_error,
        "verification_trace_id": record.trace_id,
        "remote_trace_verified": remote_trace_verified,
        "remote_trace_http_status": remote_http_status,
        "remote_span_count": remote_span_count,
        "remote_synthetic_secret_redacted": remote_synthetic_secret_redacted,
        "remote_secret_leak_detected": remote_secret_leak_detected,
        "remote_error": remote_error if not remote_trace_verified else None,
        "observability_errors": record.observability_errors,
        "llm_calls": 0,
        "cost_usd": 0.0,
    }

    out_abs.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_abs.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out_abs)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify hosted Langfuse auth and remote delivery.")
    parser.add_argument("--config", type=Path, default=Path("configs/observability.v1.yaml"))
    parser.add_argument(
        "--output", type=Path, default=Path("reports/langfuse_verification_v1.json")
    )
    args = parser.parse_args(argv)
    rep = verify_langfuse_delivery(config_path=args.config, output_path=args.output)
    print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
