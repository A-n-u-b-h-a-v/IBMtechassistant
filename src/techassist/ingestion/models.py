"""Pydantic v2 models for configurable multi-format ingestion, PDF audit, and evidence tracking."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_serializer, model_validator

PageClassification = Literal["native_text", "selective_ocr", "blank_or_minimal"]
SourceFormat = Literal["pdf", "txt", "html", "markdown"]


class PDFAuditThresholds(BaseModel):
    """Deterministic page-level thresholds deciding where selective OCR is needed."""

    min_native_chars_for_text_page: int = Field(default=40, ge=0)
    min_alnum_ratio: float = Field(default=0.45, ge=0.0, le=1.0)
    min_image_coverage_for_ocr: float = Field(default=0.15, ge=0.0, le=1.0)
    image_dominant_coverage_threshold: float = Field(default=0.50, ge=0.0, le=1.0)
    image_dominant_max_chars: int = Field(default=150, ge=0)


class IngestionProfileConfig(BaseModel):
    """Per-profile ingestion configuration (e.g., v0_control vs v1_baseline)."""

    pdf_backend: Literal["pymupdf", "docling"]
    pdf_ocr_mode: Literal["off", "audit_gated", "always"]
    pdf_batch_size_pages: int = Field(ge=1, le=500)
    do_table_structure: bool = True
    watsonx_format: Literal["document", "html", "markdown"] = "html"
    doc_batch_size: int = Field(default=250, ge=1, le=5000)
    parser_revision: str | None = None

    @model_serializer(mode="wrap")
    def _serialize(self, handler: Any) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.parser_revision is None:
            data.pop("parser_revision", None)
        return data


class IngestionConfig(BaseModel):
    """Top-level ingestion configuration."""

    ingestion_schema_version: str = Field(min_length=1)
    dataset_version: str = Field(min_length=1)
    datasets_config: str = Field(min_length=1)
    pdf_audit_report: str = Field(min_length=1)
    cache_root: str = Field(min_length=1)
    audit_thresholds: PDFAuditThresholds
    profiles: dict[str, IngestionProfileConfig]


class PDFDocumentAudit(BaseModel):
    """Per-PDF native-text availability audit result."""

    doc_id: str = Field(min_length=1)
    path: str = Field(min_length=1)
    sha256: str = Field(min_length=64, max_length=64)
    page_count: int = Field(ge=1)
    native_text_count: int = Field(ge=0)
    selective_ocr_count: int = Field(ge=0)
    blank_page_count: int = Field(ge=0)
    native_text_pages: list[int] = Field(default_factory=list)
    selective_ocr_pages: list[int] = Field(default_factory=list)
    blank_pages: list[int] = Field(default_factory=list)
    ocr_reasons_by_page: dict[int, str] = Field(default_factory=dict)
    total_non_ws_chars: int = Field(ge=0)
    avg_non_ws_chars_per_page: float = Field(ge=0.0)
    pages_with_images_count: int = Field(ge=0)
    max_image_coverage_ratio: float = Field(ge=0.0)

    @model_validator(mode="after")
    def _validate_partition(self) -> PDFDocumentAudit:
        if (
            self.native_text_count != len(self.native_text_pages)
            or self.selective_ocr_count != len(self.selective_ocr_pages)
            or self.blank_page_count != len(self.blank_pages)
        ):
            raise ValueError("Page counts do not match page list lengths.")
        native_set = set(self.native_text_pages)
        ocr_set = set(self.selective_ocr_pages)
        blank_set = set(self.blank_pages)
        if (
            len(native_set) != len(self.native_text_pages)
            or len(ocr_set) != len(self.selective_ocr_pages)
            or len(blank_set) != len(self.blank_pages)
        ):
            raise ValueError("Duplicate page numbers in audit partition.")
        if (native_set & ocr_set) or (native_set & blank_set) or (ocr_set & blank_set):
            raise ValueError("Audit page classifications must be pairwise disjoint.")
        expected = set(range(1, self.page_count + 1))
        if (native_set | ocr_set | blank_set) != expected:
            raise ValueError(
                f"Audit page lists must partition 1..{self.page_count} cleanly."
            )
        if set(self.ocr_reasons_by_page.keys()) != ocr_set:
            raise ValueError("ocr_reasons_by_page keys must match selective_ocr_pages.")
        return self


class PDFTextAuditReport(BaseModel):
    """Aggregate native-text availability audit across the PDF corpus."""

    report_version: str = Field(min_length=1)
    generated_at: str = Field(min_length=1)
    config_path: str = Field(min_length=1)
    config_sha256: str = Field(min_length=64, max_length=64)
    dataset_version: str = Field(min_length=1)
    thresholds: PDFAuditThresholds
    total_pdfs: int = Field(ge=1)
    total_pages: int = Field(ge=1)
    total_native_text_pages: int = Field(ge=0)
    total_selective_ocr_pages: int = Field(ge=0)
    total_blank_pages: int = Field(ge=0)
    ocr_rate_pct: float = Field(ge=0.0, le=100.0)
    documents: list[PDFDocumentAudit]
    notes: list[str] = Field(default_factory=list)


class EvidenceMetadata(BaseModel):
    """Strict provenance and structural evidence metadata attached to every LangChain Document."""

    doc_id: str = Field(min_length=1)
    corpus_id: str = Field(min_length=1)
    dataset_version: str = Field(min_length=1)
    source_format: SourceFormat
    evidence_id: str = Field(min_length=1)
    source_sha256: str = Field(min_length=64, max_length=64)
    parser_backend: str = Field(min_length=1)
    parser_version: str = Field(min_length=1)
    ocr_applied: bool
    page: int | None = None
    page_span: list[int] | None = None
    section: str | None = None
    passage_id: str | None = None
    title: str | None = None
    url: str | None = None
    headings: list[str] = Field(default_factory=list)
    table_count: int = Field(default=0, ge=0)
    code_block_count: int = Field(default=0, ge=0)
    caption_count: int = Field(default=0, ge=0)
    element_types: list[str] = Field(default_factory=list)
    blank_page: bool = False
    artifact_key: str | None = None

    @model_serializer(mode="wrap")
    def _serialize(self, handler: Any) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.page_span is None:
            data.pop("page_span", None)
        return data

    @model_validator(mode="after")
    def _validate_format_evidence(self) -> EvidenceMetadata:
        if self.source_format == "pdf":
            if self.page is None or self.page < 1:
                raise ValueError("PDF Document metadata must include integer page >= 1.")
        else:
            if not self.section or not self.section.strip():
                raise ValueError(
                    f"{self.source_format} Document metadata must include non-empty section."
                )
            if not self.passage_id or not self.passage_id.strip():
                raise ValueError(
                    f"{self.source_format} Document metadata must include non-empty passage_id."
                )
        return self


class ArtifactIdentity(BaseModel):
    """Versioned cache/checkpoint key tying artifacts to parser, model, and config versions."""

    artifact_key: str = Field(min_length=64, max_length=64)
    ingestion_schema_version: str = Field(min_length=1)
    dataset_version: str = Field(min_length=1)
    corpus_id: str = Field(min_length=1)
    profile_name: str = Field(min_length=1)
    parser_backend: str = Field(min_length=1)
    package_versions: dict[str, str]
    profile_config_sha256: str = Field(min_length=64, max_length=64)
    pdf_audit_sha256: str | None = None


class BatchCheckpointEntry(BaseModel):
    """Completed resumable ingestion batch record."""

    batch_id: str = Field(min_length=1)
    doc_id: str | None = None
    source_sha256: str | None = None
    page_start: int | None = None
    page_end: int | None = None
    ocr_applied: bool = False
    document_count: int = Field(ge=0)
    elapsed_s: float = Field(ge=0.0)
    completed_at: str = Field(min_length=1)


class IngestionCheckpoint(BaseModel):
    """Persistent resumable checkpoint per corpus/profile artifact key."""

    artifact_identity: ArtifactIdentity
    created_at: str = Field(min_length=1)
    updated_at: str = Field(min_length=1)
    completed_batches: dict[str, BatchCheckpointEntry] = Field(default_factory=dict)
    total_documents_persisted: int = Field(default=0, ge=0)
    status: Literal["in_progress", "completed"] = "in_progress"


class IngestionRunSummary(BaseModel):
    """Summary of one bounded or full ingestion run."""

    corpus_id: str
    profile_name: str
    artifact_key: str
    artifact_dir: str
    batches_executed: int = Field(ge=0)
    batches_skipped_resumed: int = Field(ge=0)
    documents_emitted: int = Field(ge=0)
    documents_loaded_total: int = Field(ge=0)
    wall_time_s: float = Field(ge=0.0)
    peak_rss_mib: float = Field(ge=0.0)
    evidence_check: dict[str, object]
