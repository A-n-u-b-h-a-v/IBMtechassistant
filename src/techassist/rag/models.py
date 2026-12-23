"""Pydantic v2 models for frozen V0/V1 pipeline configs, retrieval results, and cited answers."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_serializer


class EmbeddingConfig(BaseModel):
    """Pinned local embedding model and anti-truncation budget."""

    model_name: str = Field(min_length=1)
    dimension: int = Field(ge=1)
    distance: Literal["cosine"] = "cosine"
    max_input_tokens: int = Field(ge=1)
    special_tokens_overhead: int = Field(ge=0)
    cache_dir: str = ".cache/embeddings"


class ChunkingConfig(BaseModel):
    """Chunking strategy configuration validated against embedding tokenizer limits."""

    strategy: Literal["fixed_token", "boundary_aware"]
    chunk_size_tokens: int = Field(ge=1)
    chunk_overlap_tokens: int = Field(ge=0)
    hard_max_tokens: int = Field(ge=1)
    preserve_boundaries: bool = True
    include_title_and_breadcrumbs: bool | None = None

    @model_serializer(mode="wrap")
    def _serialize(self, handler: Any) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.include_title_and_breadcrumbs is None:
            data.pop("include_title_and_breadcrumbs", None)
        return data


class RetrievalConfig(BaseModel):
    """Retrieval mode and depth configuration."""

    mode: Literal["dense", "hybrid_rrf"]
    top_k: int = Field(ge=1)
    prefetch_limit: int = Field(ge=1)
    dense_vector_name: str = "dense"
    sparse_enabled: bool = False
    sparse_model_name: str | None = None
    sparse_vector_name: str | None = None
    fusion: Literal["none", "rrf"] = "none"
    fusion_mode: Literal["server_rrf", "client_rrf"] | None = None
    rrf_k: int | None = Field(default=None, ge=1)
    dense_weight: float | None = Field(default=None, gt=0.0)
    sparse_weight: float | None = Field(default=None, gt=0.0)
    max_per_doc: int | None = Field(default=None, ge=1)
    pdf_page_dedup: bool | None = None

    @model_serializer(mode="wrap")
    def _serialize(self, handler: Any) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for k in ("fusion_mode", "rrf_k", "dense_weight", "sparse_weight", "max_per_doc", "pdf_page_dedup"):
            if getattr(self, k) is None:
                data.pop(k, None)
        return data


class GenerationConfig(BaseModel):
    """Context assembly and citation rules shared identically across V0 and V1."""

    max_context_tokens: int = Field(ge=1)
    cite_format: Literal["bracket_source_id"] = "bracket_source_id"
    compact_context_headers: bool | None = None

    @model_serializer(mode="wrap")
    def _serialize(self, handler: Any) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.compact_context_headers is None:
            data.pop("compact_context_headers", None)
        return data


class QdrantConfig(BaseModel):
    """Qdrant storage and batched indexing settings."""

    url: str = "http://localhost:6333"
    collection_prefix: str = Field(min_length=1)
    upsert_batch_size: int = Field(ge=1, le=1000)
    checkpoint_root: str = ".cache/indexing"


class V2FeaturesConfig(BaseModel):
    """Experimental V2 feature toggles (must all remain False for V0 and V1 baselines)."""

    reranking_enabled: bool = False
    query_rewriting_enabled: bool = False
    langgraph_enabled: bool = False


class BaselinePipelineConfig(BaseModel):
    """Reproducible pipeline configuration (configs/v0_naive.yaml or configs/v1_baseline.yaml)."""

    config_version: str = Field(min_length=1)
    pipeline_id: Literal["v0_naive", "v1_baseline", "v1_2_fixed", "v2_doc2"]
    frozen: bool = True
    dataset_version: str = Field(min_length=1)
    ingestion_config: str = Field(min_length=1)
    ingestion_profile: str = Field(min_length=1)
    llm_pin_config: str = Field(min_length=1)
    prompt_version: str = Field(min_length=1)
    embedding: EmbeddingConfig
    chunking: ChunkingConfig
    retrieval: RetrievalConfig
    generation: GenerationConfig
    qdrant: QdrantConfig
    v2_features: V2FeaturesConfig = Field(default_factory=V2FeaturesConfig)


class RetrievedChunk(BaseModel):
    """Single retrieved passage with explicit rank, score, and stable source provenance."""

    rank: int = Field(ge=1)
    score: float
    chunk_id: str = Field(min_length=1)
    doc_id: str = Field(min_length=1)
    evidence_id: str = Field(min_length=1)
    corpus_id: str = Field(min_length=1)
    dataset_version: str = Field(min_length=1)
    source_format: Literal["pdf", "txt", "html", "markdown"]
    page: int | None = None
    source_pages: list[int] = Field(default_factory=list)
    section: str | None = None
    passage_id: str | None = None
    headings: list[str] = Field(default_factory=list)
    retrieval_mode: Literal["dense", "hybrid_rrf"]
    pipeline_id: str = Field(min_length=1)
    config_sha256: str = Field(min_length=64, max_length=64)
    page_content: str


class Citation(BaseModel):
    """Verified citation mapping an answer bracket marker [S#] back to a retrieved chunk."""

    source_ref: str = Field(min_length=1)
    rank: int = Field(ge=1)
    score: float
    chunk_id: str = Field(min_length=1)
    doc_id: str = Field(min_length=1)
    evidence_id: str = Field(min_length=1)
    source_format: Literal["pdf", "txt", "html", "markdown"]
    page: int | None = None
    source_pages: list[int] = Field(default_factory=list)
    section: str | None = None
    passage_id: str | None = None


class RAGAnswer(BaseModel):
    """Full end-to-end RAG answer with retrieved evidence, citations, and LLM call telemetry."""

    query: str
    answer: str
    abstained: bool
    pipeline_id: str
    config_sha256: str = Field(min_length=64, max_length=64)
    dataset_version: str
    prompt_version: str
    prompt_sha256: str = Field(min_length=64, max_length=64)
    collection_name: str
    retrieval_mode: Literal["dense", "hybrid_rrf"]
    model_id: str
    response_model: str | None = None
    context_tokens_used: int = Field(ge=0)
    packed_context: str | None = None
    packed_context_sha256: str | None = None
    retrieved_chunks: list[RetrievedChunk]
    candidate_chunk_ids: list[str] = Field(default_factory=list)
    supplied_chunks: list[RetrievedChunk] = Field(default_factory=list)
    citations: list[Citation]
    retrieval_latency_ms: float = Field(ge=0.0)
    llm_call_record: dict[str, Any]
    total_latency_ms: float = Field(ge=0.0)
    trace_id: str | None = None
    invalid_citation_refs: list[str] = Field(default_factory=list)
    security_flags: list[dict[str, str]] = Field(default_factory=list)
