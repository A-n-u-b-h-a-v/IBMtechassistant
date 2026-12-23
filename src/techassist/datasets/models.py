"""Pydantic v2 models for dataset manifests, provenance, validation, and frozen splits."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class FileRecord(BaseModel):
    """Checksum and size provenance for a tracked file artifact."""

    path: str
    size_bytes: int = Field(ge=0)
    sha256: str = Field(min_length=64, max_length=64)


class LicenseProvenance(BaseModel):
    """Separates dataset benchmark license from source-document redistribution rights."""

    dataset_license: str
    source_redistribution_status: str
    redistribution_notes: str


class ValidationSummary(BaseModel):
    """Measured dataset validation metrics, overlaps, and anomalies."""

    record_count: int = Field(ge=0)
    malformed_count: int = Field(ge=0)
    duplicate_id_count: int = Field(ge=0)
    duplicate_content_count: int = Field(ge=0)
    overlap_findings: dict[str, Any] = Field(default_factory=dict)
    evidence_mapping: dict[str, Any] = Field(default_factory=dict)
    anomalies: list[str] = Field(default_factory=list)


class DatasetManifest(BaseModel):
    """Provenance and validation record for one investigation-set dataset."""

    dataset_id: str
    dataset_version: str
    role: Literal["knowledge_corpus", "qa_benchmark", "knowledge_and_qa", "deferred_optional"]
    status: Literal["acquired", "partial_missing_source_docs", "deferred_optional"]
    source_url: str
    files: list[FileRecord] = Field(default_factory=list)
    license_provenance: LicenseProvenance
    validation: ValidationSummary
    notes: list[str] = Field(default_factory=list)


class BenchmarkSplitManifest(BaseModel):
    """Frozen benchmark split manifest with tamper-evident SHA-256 digest."""

    suite_id: str
    dataset_id: str
    dataset_version: str
    supersedes_version: str | None = None
    knowledge_corpus_id: str
    split_policy: str
    seed: int
    dev_ids: list[str]
    validation_ids: list[str]
    held_out_ids: list[str]
    counts: dict[str, int]
    split_distributions: dict[str, dict[str, Any]] = Field(default_factory=dict)
    leakage_audit: dict[str, Any] = Field(default_factory=dict)
    overlap_count: int = Field(ge=0)
    held_out_locked: bool
    excluded_from_knowledge_index: bool
    split_sha256: str = Field(min_length=64, max_length=64)


class DatasetRegistryManifest(BaseModel):
    """Top-level dataset registry manifest linking datasets, splits, and isolation checks."""

    manifest_version: str
    supersedes_version: str | None = None
    version_change_reason: str | None = None
    generated_at: str
    config_path: str
    config_sha256: str = Field(min_length=64, max_length=64)
    datasets: list[DatasetManifest]
    benchmark_suites: list[str]
    isolation_checks: dict[str, Any]
    corpus_isolation: dict[str, Any] = Field(default_factory=dict)
