"""Pydantic v2 schemas for frozen evaluation configuration, per-question results, and summaries."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

EvalCondition = Literal["closed_book", "oracle_context", "v0_naive", "v1_baseline"]
EvalSplit = Literal["dev", "validation", "held_out"]
CompletionStatus = Literal["complete", "truncated", "empty", "infra_error"]
FailureCategory = Literal[
    "none",
    "infra_rate_limit",
    "infra_timeout",
    "infra_gateway_error",
    "infra_model_pin_violation",
    "quality_truncated",
    "quality_retrieval_miss",
    "quality_ungrounded",
    "quality_wrong_abstention",
    "quality_incorrect",
]


class EvalSuiteConfig(BaseModel):
    """Benchmark suite binding with strict corpus isolation and held-out policy."""

    suite_id: str = Field(min_length=1)
    dataset_id: str = Field(min_length=1)
    knowledge_corpus_id: str = Field(min_length=1)
    manifest_path: str = Field(min_length=1)
    eval_format: Literal["json_split", "redbooks_suite"] = "json_split"
    representative_dev_sample_size: int = Field(default=25, ge=1)
    has_unanswerable_labels: bool = False
    has_product_version_tags: bool = False
    has_page_references: bool = False
    held_out_locked: bool = True
    excluded_from_knowledge_index: bool = True


class EvalExecutionConfig(BaseModel):
    """Rate-limit-aware resumable evaluation runner settings."""

    seed: int = 42
    retrieval_ks: list[int] = Field(default_factory=lambda: [1, 3, 5, 8])
    rate_limit_min_interval_s: float = Field(default=0.5, ge=0.0)
    max_retries: int = Field(default=3, ge=0)
    retry_backoff_base_s: float = Field(default=2.0, ge=0.1)
    respect_retry_after: bool = True
    cache_dir: str = ".cache/evaluation"
    runs_dir: str = ".cache/evaluation/runs"


class RagasConfig(BaseModel):
    """Complementary Ragas framework configuration."""

    enabled: bool = True
    ragas_version_pin: str = "0.4.4"
    metrics: list[str] = Field(
        default_factory=lambda: [
            "faithfulness",
            "answer_relevancy",
            "context_precision",
            "context_recall",
        ]
    )
    max_sample_size: int = Field(default=25, ge=1)


class HeldOutPolicyConfig(BaseModel):
    """Programmatic held-out benchmark lock policy."""

    locked_until_task: str = "TASK-FINAL-01"
    allow_held_out_access: bool = False


class EvalConfig(BaseModel):
    """Top-level frozen evaluation methodology configuration (configs/eval.v1.yaml)."""

    eval_version: str = Field(min_length=1)
    frozen: bool = True
    dataset_version: str = Field(min_length=1)
    generator_pin_config: str = Field(min_length=1)
    judge_pin_config: str = Field(min_length=1)
    v0_config: str = Field(min_length=1)
    v1_config: str = Field(min_length=1)
    conditions: list[EvalCondition]
    held_out_policy: HeldOutPolicyConfig = Field(default_factory=HeldOutPolicyConfig)
    execution: EvalExecutionConfig = Field(default_factory=EvalExecutionConfig)
    ragas: RagasConfig = Field(default_factory=RagasConfig)
    suites: dict[str, EvalSuiteConfig]


class RedbookEvidenceItem(BaseModel):
    """Stable page-level PDF source anchor verified against actual local Redbooks text."""

    doc_id: str = Field(min_length=1)
    page: int = Field(ge=1)
    evidence_id: str = Field(min_length=1)
    verbatim_anchor: str = Field(min_length=12)


class RedbookEvalItem(BaseModel):
    """One question in the bounded ~100-question IBM Redbooks evaluation suite."""

    question_id: str = Field(min_length=1)
    split: EvalSplit
    category: Literal[
        "factual_retrieval",
        "table_lookup",
        "multi_step_procedure",
        "cross_section_reasoning",
        "product_version",
        "unanswerable",
    ]
    question: str = Field(min_length=10)
    reference_answer: str = Field(min_length=1)
    is_unanswerable: bool
    product_version_tag: str | None = None
    review_status: Literal["pending_human_review", "approved"] = "pending_human_review"
    source_evidence: list[RedbookEvidenceItem] = Field(default_factory=list)


class RedbooksSuiteManifest(BaseModel):
    """Versioned IBM Redbooks ~100-question benchmark manifest (TASK-EVAL-01B)."""

    suite_id: str = "redbooks_eval_v1"
    dataset_id: str = "ibm_redbooks_pdfs"
    dataset_version: str = "v1.1"
    knowledge_corpus_id: str = "ibm_redbooks_pdfs"
    split_seed: int = 42
    held_out_locked: bool = True
    excluded_from_knowledge_index: bool = True
    total_questions: int = Field(ge=1)
    counts_by_split: dict[str, int]
    counts_by_category: dict[str, int]
    questions: list[RedbookEvalItem]
    suite_sha256: str = Field(min_length=64, max_length=64)


class EvalQuestion(BaseModel):
    """Normalized benchmark question consumed across retrieval, generation, and Ragas runners."""

    question_id: str
    suite_id: str
    split: EvalSplit
    question: str
    reference_answer: str | None = None
    is_unanswerable: bool | None = None
    category: str | None = None
    product_version_tag: str | None = None
    reference_doc_ids: list[str] = Field(default_factory=list)
    reference_evidence_ids: list[str] = Field(default_factory=list)
    reference_pages: list[tuple[str, int]] = Field(default_factory=list)
    oracle_contexts: list[str] = Field(default_factory=list)


class JudgeScores(BaseModel):
    """Structured rubric scores produced by the separately pinned evaluation LLM judge."""

    correctness: float = Field(ge=0.0, le=1.0)
    relevance: float = Field(ge=0.0, le=1.0)
    faithfulness: float = Field(ge=0.0, le=1.0)
    completeness: float = Field(ge=0.0, le=1.0)
    unsupported_claim_rate: float = Field(ge=0.0, le=1.0)
    rationale: str = ""
    judge_model_id: str
    judge_response_model: str | None = None


class PerQuestionResult(BaseModel):
    """Persistent atomic per-question evaluation record written to JSONL during runs."""

    run_id: str
    eval_version: str
    dataset_version: str
    suite_id: str
    split: EvalSplit
    condition: EvalCondition
    question_id: str
    pipeline_config_sha256: str
    prompt_hash: str
    context_hash: str
    model_id: str
    response_model: str | None = None
    from_cache: bool = False
    answer: str = ""
    abstained: bool = False
    finish_reason: str | None = None
    completion_status: CompletionStatus = "complete"
    reasoning_tokens: int | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    cost_usd: float = 0.0
    retrieval_latency_ms: float | None = None
    generation_latency_ms: float | None = None
    total_latency_ms: float | None = None
    retrieved_doc_ids: list[str] = Field(default_factory=list)
    retrieved_evidence_ids: list[str] = Field(default_factory=list)
    retrieved_pages: list[tuple[str, int | None]] = Field(default_factory=list)
    cited_evidence_ids: list[str] = Field(default_factory=list)
    valid_citation_count: int = 0
    total_citation_count: int = 0
    is_unanswerable: bool | None = None
    product_version_tag: str | None = None
    reference_answer: str | None = None
    token_f1: float | None = None
    exact_match: float | None = None
    citation_precision: float | None = None
    citation_evidence_coverage: float | None = None
    judge_scores: JudgeScores | None = None
    failure_category: FailureCategory = "none"
    error_detail: str | None = None
    recorded_at: str


class SuiteRunSummary(BaseModel):
    """Aggregated suite evaluation report explicitly separating infra vs quality failures."""

    run_id: str
    eval_version: str
    dataset_version: str
    suite_id: str
    split: EvalSplit
    condition: EvalCondition
    total_questions: int = Field(ge=0)
    completed_questions: int = Field(ge=0)
    uncached_calls: int = Field(ge=0)
    cache_hits: int = Field(ge=0)
    infra_failure_count: int = Field(ge=0)
    infra_failures_by_category: dict[str, int] = Field(default_factory=dict)
    quality_failure_count: int = Field(ge=0)
    quality_failures_by_category: dict[str, int] = Field(default_factory=dict)
    retrieval_metrics: dict[str, float] = Field(default_factory=dict)
    generation_metrics: dict[str, float] = Field(default_factory=dict)
    abstention_metrics: dict[str, Any] | None = None
    product_version_accuracy: float | None = None
    latency_stats_ms: dict[str, Any] = Field(default_factory=dict)
    total_cost_usd: float = 0.0
    ragas_scores: dict[str, Any] = Field(default_factory=dict)
