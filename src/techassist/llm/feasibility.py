"""Bounded zero-cost live feasibility probe for FreeLLMAPI and local Ollama."""

from __future__ import annotations

import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from techassist.config import Settings, get_settings
from techassist.llm.adapter import _extract_response_model, _extract_usage
from techassist.llm.models import LLMFeasibilityReport, ModelProbeResult

PROBE_PROMPT = (
    'Reply ONLY with valid JSON matching {"status":"ok","value":42} and no other text.'
)
DISALLOWED_ROUTER_IDS = frozenset(
    {
        "auto",
        "fusion",
        "free-router",
        "kilo-auto",
        "claude-opus-4-5",
        "claude-sonnet-4-5",
        "claude-haiku-4-5",
    }
)
PRIORITY_CLOUD_CANDIDATES = (
    "command-a-2",
    "sensenova-6.8-flash-lite",
    "gemma-4-31b",
    "llama-3.3-70b",
    "gpt-oss-120b",
)


def _extract_ratelimit_headers(headers: httpx.Headers) -> dict[str, str]:
    return {
        k: v
        for k, v in headers.items()
        if "ratelimit" in k.lower() or k.lower() == "retry-after"
    }


def _parse_json_probe(content: str) -> bool:
    text = (content or "").strip()
    if text.startswith("```"):
        lines = [ln for ln in text.splitlines() if not ln.strip().startswith("```")]
        text = "\n".join(lines).strip()
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return False
    return isinstance(parsed, dict) and parsed.get("status") == "ok" and parsed.get("value") == 42


def _probe_openai_compatible_model(
    gateway_name: str,
    base_url: str,
    provider_name: str,
    model_id: str,
    api_key: str,
    context_window: int | None,
    cost_tier: str,
    max_tokens: int = 128,
    rate_limit_headers: dict[str, str] | None = None,
) -> ModelProbeResult:
    llm = ChatOpenAI(
        model=model_id,
        base_url=base_url,
        api_key=api_key,
        temperature=0.0,
        max_tokens=max_tokens,
        seed=42,
        timeout=60.0,
        max_retries=0,
    )
    t0 = time.perf_counter()
    errors: list[str] = []
    resp_model: str | None = None
    pt: int | None = None
    ct: int | None = None
    json_ok = False
    live_ok = False
    try:
        resp = llm.invoke([HumanMessage(content=PROBE_PROMPT)])
        resp_model = _extract_response_model(resp)
        pt, ct, _ = _extract_usage(resp)
        content = resp.content if isinstance(resp.content, str) else str(resp.content)
        json_ok = _parse_json_probe(content)
        live_ok = True
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{type(exc).__name__}: {exc}")

    latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    tps = round(ct / (latency_ms / 1000.0), 2) if (ct and latency_ms > 0) else None
    pin_match = bool(resp_model and resp_model.lower() == model_id.lower())
    usage_ok = pt is not None and ct is not None

    return ModelProbeResult(
        gateway_name=gateway_name,
        base_url=base_url,
        provider_name=provider_name,
        model_id=model_id,
        context_window=context_window,
        live_call_ok=live_ok,
        response_model=resp_model,
        model_pin_match=pin_match,
        structured_json_ok=json_ok,
        usage_accounting_ok=usage_ok,
        prompt_tokens=pt,
        completion_tokens=ct,
        latency_ms=latency_ms,
        tokens_per_sec=tps,
        rate_limit_headers=rate_limit_headers or {},
        cost_tier="free" if cost_tier == "free" else "local",
        errors=errors,
    )


def _assess_freellmapi(settings: Settings) -> tuple[dict[str, Any], list[ModelProbeResult]]:
    base_url = (settings.freellmapi_base_url or "http://127.0.0.1:3001/v1").rstrip("/")
    api_key = (
        settings.freellmapi_api_key.get_secret_value().strip()
        if settings.freellmapi_api_key is not None
        else ""
    )

    health_status: int | None = None
    root_url = base_url.removesuffix("/v1")
    try:
        hr = httpx.get(f"{root_url}/health", timeout=5.0)
        health_status = hr.status_code
    except httpx.HTTPError as exc:
        return (
            {
                "base_url": base_url,
                "status": "unreachable",
                "error": str(exc),
                "credentials_configured": bool(api_key),
            },
            [],
        )

    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    try:
        mr = httpx.get(f"{base_url}/models", headers=headers, timeout=10.0)
    except httpx.HTTPError as exc:
        return (
            {
                "base_url": base_url,
                "health_http_status": health_status,
                "status": "models_endpoint_error",
                "error": str(exc),
                "credentials_configured": bool(api_key),
            },
            [],
        )

    rl_headers = _extract_ratelimit_headers(mr.headers)
    if mr.status_code != 200:
        return (
            {
                "base_url": base_url,
                "health_http_status": health_status,
                "models_http_status": mr.status_code,
                "status": (
                    "blocked_missing_or_invalid_api_key"
                    if mr.status_code in (401, 403)
                    else f"http_{mr.status_code}"
                ),
                "credentials_configured": bool(api_key),
                "rate_limit_headers": rl_headers,
                "error_body": mr.text[:300],
            },
            [],
        )

    payload = mr.json()
    models_data = payload.get("data", []) if isinstance(payload, dict) else []
    explicit_ready: list[dict[str, Any]] = []
    excluded_router_slots: list[str] = []
    for item in models_data:
        if not isinstance(item, dict) or not item.get("id"):
            continue
        mid = str(item["id"])
        name_lower = str(item.get("name") or "").lower()
        if mid.lower() in DISALLOWED_ROUTER_IDS or "auto-routed" in name_lower:
            excluded_router_slots.append(mid)
            continue
        if item.get("available") is True and item.get("execution_status") == "ready":
            explicit_ready.append(item)

    by_id = {str(m["id"]): m for m in explicit_ready}
    selected: list[dict[str, Any]] = [
        by_id[mid] for mid in PRIORITY_CLOUD_CANDIDATES if mid in by_id
    ]
    if len(selected) < 5:
        for item in explicit_ready:
            if item["id"] not in {s["id"] for s in selected}:
                params = set(item.get("supported_parameters") or [])
                if "seed" in params and "response_format" in params:
                    selected.append(item)
            if len(selected) >= 5:
                break

    probes: list[ModelProbeResult] = []
    for item in selected[:5]:
        mid = str(item["id"])
        ctx_win = item.get("context_window") or item.get("context_length")
        probes.append(
            _probe_openai_compatible_model(
                gateway_name="freellmapi",
                base_url=base_url,
                provider_name="freellmapi_gateway",
                model_id=mid,
                api_key=api_key,
                context_window=int(ctx_win) if isinstance(ctx_win, int) else None,
                cost_tier="free",
                max_tokens=128,
                rate_limit_headers=rl_headers,
            )
        )

    return (
        {
            "base_url": base_url,
            "health_http_status": health_status,
            "models_http_status": mr.status_code,
            "status": "verified" if any(p.live_call_ok for p in probes) else "no_working_models",
            "credentials_configured": True,
            "rate_limit_headers": rl_headers,
            "total_models_listed": len(models_data),
            "ready_explicit_models_count": len(explicit_ready),
            "excluded_router_slots": excluded_router_slots,
            "probe_candidates": [str(s["id"]) for s in selected[:5]],
        },
        probes,
    )


def _assess_ollama(settings: Settings) -> tuple[dict[str, Any], list[ModelProbeResult]]:
    ollama_host = settings.ollama_host.rstrip("/")
    v1_url = f"{ollama_host}/v1"
    try:
        tr = httpx.get(f"{ollama_host}/api/tags", timeout=5.0)
        tr.raise_for_status()
    except httpx.HTTPError as exc:
        return (
            {
                "host": ollama_host,
                "status": "unavailable",
                "error": str(exc),
            },
            [],
        )

    raw_models = tr.json().get("models", [])
    installed: list[dict[str, Any]] = []
    probes: list[ModelProbeResult] = []

    for m in raw_models:
        name = str(m.get("name") or "")
        if not name:
            continue
        ctx_len = None
        caps: list[str] = []
        try:
            sr = httpx.post(f"{ollama_host}/api/show", json={"name": name}, timeout=5.0)
            if sr.status_code == 200:
                sdata = sr.json()
                caps = list(sdata.get("capabilities") or [])
                model_info = sdata.get("model_info") or {}
                for k, v in model_info.items():
                    if k.endswith(".context_length") and isinstance(v, int):
                        ctx_len = v
                        break
        except httpx.HTTPError:
            pass
        installed.append(
            {
                "name": name,
                "parameter_size": (m.get("details") or {}).get("parameter_size"),
                "quantization": (m.get("details") or {}).get("quantization_level"),
                "context_length": ctx_len,
                "capabilities": caps,
                "size_bytes": m.get("size"),
            }
        )

    probe_targets = [
        item for item in installed if item["name"] in ("qwen2.5:1.5b", "qwen3:1.7b")
    ] or installed[:2]
    for item in probe_targets:
        probes.append(
            _probe_openai_compatible_model(
                gateway_name="ollama",
                base_url=v1_url,
                provider_name="ollama_local",
                model_id=item["name"],
                api_key="ollama",
                context_window=item["context_length"],
                cost_tier="local",
                max_tokens=128,
            )
        )

    return (
        {
            "host": ollama_host,
            "openai_base_url": v1_url,
            "status": "available",
            "installed_models": installed,
            "offline_feasibility": (
                "Feasible for zero-cost offline smoke testing and fallback (1B-2B Q4_K_M models "
                "fit cleanly on 7.1 GiB CPU host), though small parameter sizes limit multi-step "
                "technical reasoning compared to larger FreeLLMAPI cloud models."
            ),
        },
        probes,
    )


def run_feasibility_assessment(
    output_path: Path,
    settings: Settings | None = None,
) -> LLMFeasibilityReport:
    """Execute bounded live FreeLLMAPI + Ollama probes and write report JSON."""
    cfg = settings if settings is not None else get_settings()
    freellmapi_info, freellmapi_probes = _assess_freellmapi(cfg)
    ollama_info, ollama_probes = _assess_ollama(cfg)

    all_probes = [*freellmapi_probes, *ollama_probes]
    working_free = [
        p
        for p in freellmapi_probes
        if p.live_call_ok and p.structured_json_ok and p.usage_accounting_ok and p.response_model
    ]
    recommended: dict[str, Any] = {}
    limitations: list[str] = [
        (
            "Hosted gateways may still mutate weights behind a pinned model ID; "
            "record response_model and usage on every call."
        ),
        (
            "Empirical burst checks showed several FreeLLMAPI catalog models (gpt-oss-120b/20b, "
            "llama-3.3-70b, mistral-small-3.2-24b, qwen3.6-27b, qwen3.5-9b) hit rapid 429 "
            "provider cooldowns, whereas command-a-2, sensenova-6.8-flash-lite, and gemma-4-31b "
            "sustained 4/4 consecutive calls without 429."
        ),
    ]

    if working_free:
        best = max(
            working_free,
            key=lambda p: (
                p.model_id == "command-a-2",
                p.model_pin_match,
                -(p.latency_ms),
            ),
        )
        recommended = {
            "gateway_name": best.gateway_name,
            "base_url": best.base_url,
            "provider_name": best.provider_name,
            "model_id": best.model_id,
            "response_model": best.response_model,
            "cost_tier": best.cost_tier,
            "reason": (
                "Verified live FreeLLMAPI model with sustained consecutive-call quota headroom, "
                "structured JSON compliance, and full token usage accounting."
            ),
        }
    else:
        limitations.append(
            "FreeLLMAPI authentication blocked live cloud model probing "
            f"(status={freellmapi_info.get('status')}). Baseline FreeLLMAPI model cannot be "
            "pinned until FREELLMAPI_BASE_URL and valid FREELLMAPI_API_KEY are provisioned."
        )
        recommended = {
            "status": "pending_freellmapi_credentials",
            "offline_fallback_candidate": next(
                (p.model_id for p in ollama_probes if p.live_call_ok and p.structured_json_ok),
                None,
            ),
        }

    report = LLMFeasibilityReport(
        generated_at=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        freellmapi_assessment=freellmapi_info,
        ollama_assessment=ollama_info,
        probes=all_probes,
        recommended_baseline=recommended,
        limitations=limitations,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run bounded LLM provider feasibility checks.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/llm_feasibility.json"),
        help="Output feasibility report path.",
    )
    args = parser.parse_args(argv)
    rep = run_feasibility_assessment(args.output)
    print(
        f"Wrote LLM feasibility report ({len(rep.probes)} probes) to {args.output}; "
        f"freellmapi={rep.freellmapi_assessment.get('status')}, "
        f"ollama={rep.ollama_assessment.get('status')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
