"""Pydantic v2 models for observability config, stage spans, and canonical trace records."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

TraceStage = Literal[
    "validation",
    "retrieval",
    "deduplication",
    "context_assembly",
    "sufficiency_gate",
    "generation",
    "post_gen_verifier",
    "citation_validation",
    "evaluation",
]


class LocalJSONLConfig(BaseModel):
    """Canonical structured local JSONL trace configuration."""

    enabled: bool = True
    canonical: bool = True
    trace_path: str = ".cache/traces/techassist_traces.jsonl"


class LangfuseSettingsConfig(BaseModel):
    """Optional hosted Langfuse tracing settings (self-hosted disabled per TASK-HW-01)."""

    enabled: bool = True
    mode: Literal["hosted_only_if_verified", "disabled"] = "hosted_only_if_verified"
    self_hosted_enabled: bool = False
    timeout_s: float = Field(default=5.0, gt=0.0)
    isolate_failures: bool = True
    redact_held_out_references: bool = True


class SecurityConfig(BaseModel):
    """Prompt-injection and trace-redaction controls."""

    redact_credentials: bool = True
    untrusted_context_delimiters: bool = True
    prompt_injection_scan_enabled: bool = True


class ObservabilityConfig(BaseModel):
    """Top-level frozen observability configuration (configs/observability.v1.yaml)."""

    observability_version: str = "v1"
    dataset_version: str = "v1.1"
    eval_version: str = "v1"
    local_jsonl: LocalJSONLConfig = Field(default_factory=LocalJSONLConfig)
    langfuse: LangfuseSettingsConfig = Field(default_factory=LangfuseSettingsConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    limitations: list[str] = Field(default_factory=list)


class StageSpanRecord(BaseModel):
    """Structured telemetry for one stage in an end-to-end RAG or evaluation trace."""

    trace_id: str = Field(min_length=1)
    span_id: str = Field(min_length=1)
    stage: TraceStage
    started_at: str
    ended_at: str
    latency_ms: float = Field(ge=0.0)
    peak_rss_mib: float = Field(ge=0.0)
    status: Literal["ok", "error", "warning"] = "ok"
    pipeline_id: str | None = None
    config_sha256: str | None = None
    dataset_version: str | None = None
    eval_version: str | None = None
    from_cache: bool = False
    model_identity: dict[str, Any] = Field(default_factory=dict)
    completion_status: str | None = None
    finish_reason: str | None = None
    token_usage: dict[str, Any] = Field(default_factory=dict)
    cost_usd: float = 0.0
    security_flags: list[dict[str, str]] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None


class TraceRecord(BaseModel):
    """Canonical end-to-end trace saved locally and mirrored safely to hosted Langfuse."""

    trace_id: str = Field(min_length=1)
    observability_version: str = "v1"
    trace_name: str
    pipeline_id: str | None = None
    config_sha256: str | None = None
    dataset_version: str | None = None
    eval_version: str | None = None
    split: str | None = None
    query_preview: str = ""
    original_query: str = ""
    prompt_version: str | None = None
    prompt_sha256: str | None = None
    from_cache: bool = False
    model_identity: dict[str, Any] = Field(default_factory=dict)
    completion_status: str | None = None
    finish_reason: str | None = None
    token_usage: dict[str, Any] = Field(default_factory=dict)
    cost_usd: float = 0.0
    estimated_production_cost_usd: float | None = None
    pricing_assumptions: dict[str, Any] = Field(default_factory=dict)
    evaluation_scores: dict[str, float | str] = Field(default_factory=dict)
    provider_events: list[dict[str, Any]] = Field(default_factory=list)
    total_latency_ms: float = Field(ge=0.0)
    peak_rss_mib: float = Field(ge=0.0)
    security_flags: list[dict[str, str]] = Field(default_factory=list)
    spans: list[StageSpanRecord] = Field(default_factory=list)
    observability_backend_status: str
    observability_errors: list[str] = Field(default_factory=list)
    hosted_reproducibility_note: str = (
        "Hosted model identifiers and seeds do not guarantee bitwise determinism if provider weights mutate."
    )
    created_at: str
