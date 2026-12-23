"""Pydantic v2 request, response, error, and corpus-discovery schemas for FastAPI QA."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

PipelineId = Literal["v0_naive", "v1_baseline", "v1_2_fixed", "v2_doc2", "v3_gated", "v4_large"]
PromptVariantId = Literal["P0", "P0_en", "P1", "P2", "P3"]
AllowedCorpusId = Literal[
    "ibm_watsonx_docs_qa_corpus",
    "nvidia_techqa_rag_eval_corpus",
    "ibm_redbooks_pdfs",
    "all",
]
AllowedSuiteId = Literal[
    "watsonx_docs_qa_v1.1",
    "techqa_rag_eval_v1.1",
    "redbooks_eval_v1",
]
AllowedRequestSplit = Literal["interactive", "dev", "validation"]


class AskRequest(BaseModel):
    """Validated question-answering request supporting V0/V1 selection and corpus isolation."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "question": "Which classification algorithms are available for custom watsonx classification models?",
                    "pipeline_id": "v4_large",
                    "prompt_variant": "P0_en",
                    "corpus_id": "all",
                    "split": "interactive",
                }
            ]
        },
    )

    question: str = Field(
        min_length=3,
        max_length=2000,
        description="Enterprise technical support question to answer strictly from retrieved evidence.",
    )
    pipeline_id: PipelineId = Field(
        default="v4_large",
        description=(
            "RAG pipeline configuration to execute "
            "('v4_large' public default with Voyage 4 Large + enhanced BM25 + post-gen verifier, "
            "'v1_2_fixed' fast local baseline, 'v0_naive', 'v1_baseline', 'v2_doc2', "
            "or 'v3_gated' opt-in high-precision mode)."
        ),
    )
    prompt_variant: PromptVariantId = Field(
        default="P0_en",
        description=(
            "Prompt template variant executed on the shared runtime path "
            "('P0_en' locked default with English output rule; 'P0' preserved for historical replay)."
        ),
    )
    corpus_id: AllowedCorpusId = Field(
        default="all",
        description=(
            "Knowledge corpus identifier: 'all' (default unified global dense+BM25+RRF with v4_large) "
            "or an isolated corpus ('ibm_watsonx_docs_qa_corpus', 'nvidia_techqa_rag_eval_corpus', 'ibm_redbooks_pdfs')."
        ),
    )
    suite_id: AllowedSuiteId | None = Field(
        default=None,
        description="Optional benchmark suite identifier; must match the isolated corpus_id when supplied.",
    )
    split: AllowedRequestSplit = Field(
        default="interactive",
        description="Execution context split tag ('interactive', 'dev', or 'validation'; 'held_out' is strictly blocked).",
    )
    top_k: int | None = Field(
        default=None,
        ge=1,
        le=20,
        description="Optional override for retrieval depth (defaults to frozen baseline top_k=8).",
    )
    collection_name: str | None = Field(
        default=None,
        min_length=3,
        max_length=200,
        description="Optional explicit Qdrant collection name (must match corpus_id and pipeline prefix).",
    )

    @field_validator("question")
    @classmethod
    def _validate_non_blank_question(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError("question must contain at least 3 non-whitespace characters.")
        return cleaned


class EvidenceItem(BaseModel):
    """Retrieved passage metadata and bounded excerpt preview."""

    rank: int = Field(ge=1)
    score: float
    chunk_id: str
    doc_id: str
    evidence_id: str
    corpus_id: str
    dataset_version: str
    source_format: Literal["pdf", "txt", "html", "markdown"]
    page: int | None = None
    source_pages: list[int] = Field(default_factory=list)
    section: str | None = None
    passage_id: str | None = None
    headings: list[str] = Field(default_factory=list)
    retrieval_mode: Literal["dense", "hybrid_rrf"]
    excerpt_preview: str


class CitationItem(BaseModel):
    """Verified inline citation linking an answer [S#] marker back to retrieved source metadata."""

    source_ref: str
    rank: int = Field(ge=1)
    score: float
    chunk_id: str
    doc_id: str
    evidence_id: str
    source_format: Literal["pdf", "txt", "html", "markdown"]
    page: int | None = None
    source_pages: list[int] = Field(default_factory=list)
    section: str | None = None
    passage_id: str | None = None


class ModelIdentityMetadata(BaseModel):
    """Exact pinned LLM identity, usage, and rate-limit recovery metadata for one QA response."""

    gateway_name: str
    provider_name: str
    requested_model: str
    response_model: str | None = None
    model_pin_verified: bool
    temperature: float
    max_tokens: int
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    reasoning_tokens: int | None = None
    visible_answer_tokens: int | None = None
    finish_reason: str | None = None
    completion_status: str
    rate_limit_hits: int = 0
    rate_limit_wait_s: float = 0.0
    cost_usd: float = 0.0


class AskResponse(BaseModel):
    """Grounded RAG response containing answer, verified citations, evidence, model pin, and trace ID."""

    status: Literal["ok", "truncated"]
    answer_complete: bool
    completion_status: Literal["complete", "truncated"]
    finish_reason: str | None = None
    query: str
    answer: str
    abstained: bool
    pipeline_id: PipelineId
    config_version: str
    config_sha256: str
    dataset_version: str
    corpus_id: AllowedCorpusId
    collection_name: str
    retrieval_mode: Literal["dense", "hybrid_rrf"]
    prompt_version: str
    prompt_sha256: str
    context_tokens_used: int = Field(ge=0)
    packed_context_sha256: str | None = None
    citations: list[CitationItem] = Field(default_factory=list)
    invalid_citation_refs: list[str] = Field(default_factory=list)
    retrieved_evidence: list[EvidenceItem] = Field(default_factory=list)
    supplied_evidence: list[EvidenceItem] = Field(default_factory=list)
    candidate_chunk_ids: list[str] = Field(default_factory=list)
    retrieved_count: int = 0
    supplied_count: int = 0
    model_identity: ModelIdentityMetadata
    trace_id: str | None = None
    retrieval_latency_ms: float = Field(ge=0.0)
    total_latency_ms: float = Field(ge=0.0)
    security_flags: list[dict[str, str]] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class ErrorDetailResponse(BaseModel):
    """Structured API error response distinguishing isolation, rate limits, pins, and Qdrant outages."""

    error_code: str
    message: str
    pipeline_id: str | None = None
    corpus_id: str | None = None
    retryable: bool = False


class CorpusDescriptor(BaseModel):
    """Isolated knowledge corpus paired with its authorized benchmark suite."""

    corpus_id: AllowedCorpusId
    suite_id: AllowedSuiteId
    dataset_id: str
    held_out_locked: bool = True
    excluded_from_knowledge_index: bool = True


class CorporaResponse(BaseModel):
    """Corpus discovery response showing strict benchmark-to-corpus isolation."""

    dataset_version: str
    corpora: list[CorpusDescriptor]
