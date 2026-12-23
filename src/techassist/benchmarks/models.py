"""Pydantic v2 models for bounded hardware and service feasibility reports."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class HostProfile(BaseModel):
    """Measured local hardware and runtime characteristics."""

    platform: str
    python_version: str
    cpu_count: int = Field(ge=1)
    mem_total_mib: float = Field(gt=0)
    mem_available_mib: float = Field(ge=0)
    swap_total_mib: float = Field(ge=0)
    gpu_detected: bool
    gpu_info: str


class ComponentBenchmarkResult(BaseModel):
    """Measured resource and throughput result for a single benchmarked component."""

    component: str
    status: Literal["feasible", "feasible_with_batching", "infeasible"]
    load_time_s: float = Field(ge=0)
    wall_time_s: float = Field(ge=0)
    sample_count: int = Field(ge=0)
    sample_unit: str
    throughput_per_sec: float = Field(ge=0)
    peak_rss_mib: float = Field(ge=0)
    failure_count: int = Field(ge=0)
    errors: list[str] = Field(default_factory=list)
    metrics: dict[str, Any] = Field(default_factory=dict)
    projected_full_corpus: dict[str, Any] = Field(default_factory=dict)
    notes: list[str] = Field(default_factory=list)


class IngestionStrategySpec(BaseModel):
    """Batched, persistent, resumable ingestion plan tailored to host limits."""

    pdf_page_batch_size: int = Field(ge=1)
    corpus_doc_batch_size: int = Field(ge=1)
    embedding_batch_size: int = Field(ge=1)
    qdrant_upsert_batch_size: int = Field(ge=1)
    artifact_root: str
    checkpoint_ledger_path: str
    checkpoint_key_fields: list[str]
    resumable: bool
    persistent_intermediate_artifacts: bool


class FallbackDecision(BaseModel):
    """Explicit fallback or constraint decision derived from benchmark evidence."""

    component: str
    trigger_condition: str
    decision: str
    rationale: str


class HardwareBenchmarkReport(BaseModel):
    """Complete hardware and service feasibility report for TASK-HW-01."""

    benchmark_version: str
    generated_at: str
    config_path: str
    config_sha256: str = Field(min_length=64, max_length=64)
    host_profile: HostProfile
    components: list[ComponentBenchmarkResult]
    ingestion_strategy: IngestionStrategySpec
    fallback_decisions: list[FallbackDecision] = Field(default_factory=list)
    summary_notes: list[str] = Field(default_factory=list)
