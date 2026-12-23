"""Pydantic v2 models for LLM pinning, call telemetry, and feasibility reporting."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class LLMPinConfig(BaseModel):
    """Pinned LLM gateway, model, and generation configuration with zero fallback."""

    config_version: str = "v1"
    gateway_name: str
    provider_name: str
    base_url: str
    model_id: str
    accepted_response_models: list[str] = Field(default_factory=list)
    temperature: float = Field(ge=0.0, le=2.0, default=0.0)
    max_tokens: int = Field(ge=1)
    seed: int | None = 42
    timeout_s: float = Field(gt=0.0, default=60.0)
    max_retries: int = Field(ge=0, default=2)
    allow_fallback: Literal[False] = False
    cost_tier: Literal["free", "local"]
    reasoning_effort: str | None = None
    extra_body: dict[str, Any] = Field(default_factory=dict)
    verified_at: str
    feasibility_report_path: str
    feasibility_report_sha256: str = Field(min_length=64, max_length=64)
    generation_reliability_report_path: str | None = None
    generation_reliability_report_sha256: str | None = None


class LLMCallRecord(BaseModel):
    """Per-call inference observability record (never stores API keys)."""

    gateway_name: str
    base_url: str
    provider_name: str
    requested_model: str
    response_model: str | None = None
    model_pin_verified: bool
    temperature: float
    max_tokens: int
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    reasoning_tokens: int | None = None
    visible_answer_tokens: int | None = None
    finish_reason: str | None = None
    completion_status: Literal["complete", "truncated", "empty", "error"] = "complete"
    latency_ms: float = Field(ge=0.0)
    rate_limit_headers: dict[str, str] = Field(default_factory=dict)
    rate_limit_hits: int = 0
    rate_limit_wait_s: float = 0.0
    cost_usd: float = Field(ge=0.0, default=0.0)
    status: Literal["ok", "error", "pin_violation"]
    error_type: str | None = None
    error_message: str | None = None


class ModelProbeResult(BaseModel):
    """Bounded live inference feasibility probe result for one model candidate."""

    gateway_name: str
    base_url: str
    provider_name: str
    model_id: str
    context_window: int | None = None
    live_call_ok: bool
    response_model: str | None = None
    model_pin_match: bool
    structured_json_ok: bool
    usage_accounting_ok: bool
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    latency_ms: float = Field(ge=0.0)
    tokens_per_sec: float | None = None
    rate_limit_headers: dict[str, str] = Field(default_factory=dict)
    cost_tier: Literal["free", "local"]
    errors: list[str] = Field(default_factory=list)


class LLMFeasibilityReport(BaseModel):
    """Recorded provider and model feasibility assessment for TASK-LLM-01."""

    report_version: str = "v1"
    generated_at: str
    freellmapi_assessment: dict[str, Any]
    ollama_assessment: dict[str, Any]
    probes: list[ModelProbeResult] = Field(default_factory=list)
    recommended_baseline: dict[str, Any] = Field(default_factory=dict)
    limitations: list[str] = Field(default_factory=list)
