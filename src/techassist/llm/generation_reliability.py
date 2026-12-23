"""Generation reliability evaluation across completion budgets and reasoning controls."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import httpx
import yaml
from langchain_core.messages import BaseMessage
from pydantic import BaseModel, Field

from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.evaluation.metrics import compute_token_f1_em
from techassist.evaluation.models import EvalQuestion
from techassist.evaluation.splits_guard import load_suite_questions, sample_representative_dev
from techassist.evaluation.verify_eval_config import load_eval_config
from techassist.llm.adapter import PinnedChatModel
from techassist.llm.feasibility import DISALLOWED_ROUTER_IDS
from techassist.llm.models import LLMPinConfig
from techassist.rag.models import RetrievedChunk
from techassist.rag.prompts import (
    PROMPT_VERSION,
    assemble_context,
    build_grounded_prompt,
    compute_prompt_sha256,
    extract_citations_detailed,
)

REQUIRED_BUDGETS = (1024, 2048, 4096)

_LEAKAGE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("think_tag", re.compile(r"</?(think|thought|reasoning)\b", re.IGNORECASE)),
    (
        "scratchpad_prefix",
        re.compile(
            r"^\s*(?:thinking process:|thought:|reasoning:|we need to answer:|"
            r"let's examine the provided|let's check the excerpts|"
            r"looking at the excerpts|first,\s*let's)",
            re.IGNORECASE,
        ),
    ),
    (
        "inline_cot_meta",
        re.compile(
            r"\b(?:we need to answer the user's question|let's carefully read the excerpts|"
            r"step-by-step analysis of the excerpts)\b",
            re.IGNORECASE,
        ),
    ),
)


def detect_reasoning_leakage(text: str) -> list[str]:
    """Detect explicit reasoning tags or leaked chain-of-thought prose in visible output."""
    if not text:
        return []
    flags: list[str] = []
    for label, pattern in _LEAKAGE_PATTERNS:
        if pattern.search(text):
            flags.append(label)
    return flags


def _sanitize_preview(text: str, limit: int = 280) -> str:
    """Redact potential bearer tokens or configured secrets before persisting text previews."""
    cleaned = re.sub(r"Bearer\s+[A-Za-z0-9._\-]+", "Bearer ***REDACTED***", text)
    for env_key in ("FREELLMAPI_API_KEY", "HF_TOKEN", "LANGFUSE_SECRET_KEY"):
        secret = os.environ.get(env_key, "").strip()
        if len(secret) >= 8 and secret in cleaned:
            cleaned = cleaned.replace(secret, "***REDACTED***")
    cleaned = " ".join(cleaned.split())
    if len(cleaned) > limit:
        return cleaned[: limit - 3] + "..."
    return cleaned


class SampleQuestionManifest(BaseModel):
    """Metadata for one fixed representative dev question used in reliability evaluation."""

    question_id: str
    suite_id: str
    split: Literal["dev"]
    is_unanswerable: bool | None = None
    oracle_context_count: int
    context_tokens_bge: int


class ReasoningControlProbeResult(BaseModel):
    """Single bounded probe testing whether provider accepts or applies reasoning controls."""

    probe_name: str
    model_id: str
    reasoning_effort: str | None = None
    extra_body: dict[str, Any] = Field(default_factory=dict)
    max_tokens: int
    accepted: bool
    http_status_or_error: str
    response_model: str | None = None
    finish_reason: str | None = None
    completion_status: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    reasoning_tokens: int | None = None
    visible_answer_tokens: int | None = None
    visible_content_tokens_bge: int = 0
    leakage_flags: list[str] = Field(default_factory=list)
    latency_ms: float = 0.0
    answer_preview: str = ""


class ReliabilityQuestionResult(BaseModel):
    """Per-question outcome for one generation configuration."""

    config_label: str
    model_id: str
    response_model: str | None = None
    question_id: str
    suite_id: str
    split: Literal["dev"] = "dev"
    is_unanswerable: bool | None = None
    max_tokens: int
    reasoning_effort: str | None = None
    extra_body: dict[str, Any] = Field(default_factory=dict)
    finish_reason: str | None = None
    completion_status: Literal["complete", "truncated", "empty", "infra_error"]
    leakage_flags: list[str] = Field(default_factory=list)
    has_reasoning_leakage: bool = False
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    reasoning_tokens: int | None = None
    visible_answer_tokens: int | None = None
    visible_content_tokens_bge: int = 0
    valid_citation_count: int = 0
    invalid_citation_refs: list[str] = Field(default_factory=list)
    citation_precision: float | None = None
    abstained: bool = False
    abstention_correct: bool | None = None
    token_f1: float | None = None
    latency_ms: float = 0.0
    cost_usd: float = 0.0
    infra_error_type: str | None = None
    infra_error_message: str | None = None
    answer_preview: str = ""


class ReliabilityConfigSummary(BaseModel):
    """Aggregate reliability and quality summary for one generation configuration."""

    config_label: str
    model_id: str
    response_models_observed: list[str] = Field(default_factory=list)
    max_tokens: int
    reasoning_effort: str | None = None
    extra_body: dict[str, Any] = Field(default_factory=dict)
    total_questions: int
    complete_count: int
    truncated_count: int
    empty_count: int
    infra_failure_count: int
    completion_rate: float
    truncation_rate: float
    empty_rate: float
    infra_failure_rate: float
    reasoning_leakage_count: int
    reasoning_leakage_rate: float
    answerable_count: int
    answerable_token_f1_mean: float | None = None
    complete_only_token_f1_mean: float | None = None
    answerable_valid_citation_rate: float | None = None
    invalid_citation_total: int
    abstention_evaluated_count: int
    abstention_accuracy: float | None = None
    reasoning_tokens_mean: float | None = None
    reasoning_tokens_median: float | None = None
    reasoning_tokens_max: int | None = None
    visible_answer_tokens_mean: float | None = None
    visible_answer_tokens_median: float | None = None
    visible_answer_tokens_max: int | None = None
    visible_content_tokens_bge_mean: float
    visible_content_tokens_bge_median: float
    visible_content_tokens_bge_max: int
    latency_p50_ms: float | None = None
    latency_p95_ms: float | None = None
    latency_mean_ms: float | None = None
    total_cost_usd: float = 0.0
    meets_reliability_criteria: bool
    disqualification_reasons: list[str] = Field(default_factory=list)


class AlternativeModelEvaluation(BaseModel):
    """Comparative feasibility run on an alternative free non-router model candidate."""

    model_id: str
    differs_from_judge_model: bool
    judge_model_id: str
    note: str
    summary: ReliabilityConfigSummary
    per_question: list[ReliabilityQuestionResult] = Field(default_factory=list)


class GenerationReliabilityReport(BaseModel):
    """Durable artifact for TASK-READY-01 generation reliability & config selection."""

    report_version: str = "v1"
    generated_at: str
    dataset_version: str
    eval_version: str
    prompt_version: str
    prompt_sha256: str
    baseline_model_id: str
    gateway_name: str
    base_url: str
    split_used: Literal["dev"] = "dev"
    sample_seed: int = 42
    sample_size: int
    sample_manifest: list[SampleQuestionManifest] = Field(default_factory=list)
    reasoning_control_supported: bool
    reasoning_control_findings: str
    reasoning_control_probes: list[ReasoningControlProbeResult] = Field(default_factory=list)
    command_a_2_budget_summaries: list[ReliabilityConfigSummary] = Field(default_factory=list)
    command_a_2_per_question: list[ReliabilityQuestionResult] = Field(default_factory=list)
    decision_status: Literal[
        "selected_command_a_2",
        "command_a_2_unsuitable_requires_human_decision",
    ]
    requires_human_model_decision: bool
    selected_config: dict[str, Any] | None = None
    selection_rationale: str
    alternative_model_evaluations: list[AlternativeModelEvaluation] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


def build_fixed_dev_sample(
    eval_config_path: Path = Path("configs/eval.v1.yaml"),
    *,
    repo_root: Path | None = None,
    per_suite: int = 6,
    seed: int = 42,
) -> list[EvalQuestion]:
    """Load deterministic stratified sample strictly from frozen dev splits."""
    root = (repo_root or Path.cwd()).resolve()
    cfg = load_eval_config(root / eval_config_path if not eval_config_path.is_absolute() else eval_config_path)
    sample: list[EvalQuestion] = []
    for suite_id in ("watsonx_docs_qa_v1.1", "techqa_rag_eval_v1.1"):
        suite_cfg = cfg.suites[suite_id]
        dev_qs = load_suite_questions(suite_cfg, "dev", repo_root=root)
        chosen = sample_representative_dev(dev_qs, per_suite, seed=seed)
        for q in chosen:
            if q.split != "dev":
                raise PermissionError(f"Non-dev split item encountered: {q.question_id} ({q.split})")
        sample.extend(chosen)
    return sample


def render_grounded_messages(
    question: EvalQuestion,
    *,
    tokenizer: EmbeddingTokenizer,
    dataset_version: str,
    max_context_tokens: int = 3000,
) -> tuple[list[BaseMessage], list[RetrievedChunk], int]:
    """Assemble oracle context chunks and format the exact frozen RAG prompt."""
    oracle_chunks: list[RetrievedChunk] = []
    for idx, snippet in enumerate(question.oracle_contexts, start=1):
        doc_id = (
            question.reference_doc_ids[idx - 1]
            if idx - 1 < len(question.reference_doc_ids)
            else (question.reference_doc_ids[0] if question.reference_doc_ids else f"{question.question_id}_doc")
        )
        ev_id = (
            question.reference_evidence_ids[idx - 1]
            if idx - 1 < len(question.reference_evidence_ids)
            else doc_id
        )
        oracle_chunks.append(
            RetrievedChunk(
                rank=idx,
                score=1.0,
                chunk_id=f"{ev_id}::oracle_{idx:02d}",
                doc_id=doc_id,
                evidence_id=ev_id,
                corpus_id=question.suite_id,
                dataset_version=dataset_version,
                source_format="txt",
                section="OracleContext",
                passage_id=f"p{idx:04d}",
                retrieval_mode="dense",
                pipeline_id="oracle_context",
                config_sha256="0" * 64,
                page_content=snippet,
            )
        )
    ctx_text, included, ctx_tokens = assemble_context(
        oracle_chunks,
        tokenizer=tokenizer,
        max_context_tokens=max_context_tokens,
    )
    prompt = build_grounded_prompt()
    messages = prompt.format_messages(question=question.question, context=ctx_text)
    return messages, included, ctx_tokens


def _make_probe_pin(
    base_pin: LLMPinConfig,
    *,
    model_id: str | None = None,
    accepted_response_models: list[str] | None = None,
    max_tokens: int = 1024,
    reasoning_effort: str | None = None,
    extra_body: dict[str, Any] | None = None,
    timeout_s: float = 90.0,
) -> LLMPinConfig:
    return base_pin.model_copy(
        update={
            "model_id": model_id or base_pin.model_id,
            "accepted_response_models": (
                accepted_response_models
                if accepted_response_models is not None
                else (base_pin.accepted_response_models if model_id is None else [])
            ),
            "max_tokens": max_tokens,
            "reasoning_effort": reasoning_effort,
            "extra_body": dict(extra_body or {}),
            "timeout_s": timeout_s,
            "max_retries": 2,
        }
    )


def _stats_int_or_float(vals: list[int]) -> tuple[float | None, float | None, int | None]:
    if not vals:
        return None, None, None
    return (
        round(sum(vals) / len(vals), 2),
        round(float(statistics.median(vals)), 2),
        max(vals),
    )


def _summarize_results(
    *,
    config_label: str,
    model_id: str,
    max_tokens: int,
    reasoning_effort: str | None,
    extra_body: dict[str, Any],
    rows: list[ReliabilityQuestionResult],
) -> ReliabilityConfigSummary:
    n = len(rows)
    complete = [r for r in rows if r.completion_status == "complete"]
    truncated = [r for r in rows if r.completion_status == "truncated"]
    empty = [r for r in rows if r.completion_status == "empty"]
    infra = [r for r in rows if r.completion_status == "infra_error"]
    non_infra = [r for r in rows if r.completion_status != "infra_error"]
    leakage = [r for r in non_infra if r.has_reasoning_leakage]

    answerable_non_infra = [r for r in non_infra if not r.is_unanswerable]
    answerable_complete = [r for r in complete if not r.is_unanswerable]
    f1_all = [r.token_f1 for r in answerable_non_infra if r.token_f1 is not None]
    f1_comp = [r.token_f1 for r in answerable_complete if r.token_f1 is not None]

    cite_ok_count = sum(1 for r in answerable_non_infra if r.valid_citation_count > 0)
    invalid_total = sum(len(r.invalid_citation_refs) for r in non_infra)

    abst_rows = [r for r in non_infra if r.abstention_correct is not None]
    abst_acc = (
        round(sum(1 for r in abst_rows if r.abstention_correct) / len(abst_rows), 4)
        if abst_rows
        else None
    )

    r_mean, r_med, r_max = _stats_int_or_float(
        [r.reasoning_tokens for r in non_infra if r.reasoning_tokens is not None]
    )
    v_mean, v_med, v_max = _stats_int_or_float(
        [r.visible_answer_tokens for r in non_infra if r.visible_answer_tokens is not None]
    )
    bge_vals = [r.visible_content_tokens_bge for r in non_infra]
    bge_mean, bge_med, bge_max = _stats_int_or_float(bge_vals)

    lat_vals = sorted(r.latency_ms for r in non_infra if r.latency_ms > 0)
    p50 = round(float(statistics.median(lat_vals)), 2) if lat_vals else None
    p95_idx = min(len(lat_vals) - 1, max(0, int(0.95 * (len(lat_vals) - 1)))) if lat_vals else 0
    p95 = round(lat_vals[p95_idx], 2) if lat_vals else None
    lat_mean = round(sum(lat_vals) / len(lat_vals), 2) if lat_vals else None

    comp_rate = round(len(complete) / max(n, 1), 4)
    trunc_rate = round(len(truncated) / max(n, 1), 4)
    empty_rate = round(len(empty) / max(n, 1), 4)
    infra_rate = round(len(infra) / max(n, 1), 4)
    leak_rate = round(len(leakage) / max(len(non_infra), 1), 4) if non_infra else 0.0
    valid_cite_rate = (
        round(cite_ok_count / len(answerable_non_infra), 4) if answerable_non_infra else None
    )

    reasons: list[str] = []
    if comp_rate < 0.95:
        reasons.append(f"completion_rate={comp_rate:.4f} < 0.95 ({len(complete)}/{n})")
    if trunc_rate > 0.0:
        reasons.append(f"truncation_rate={trunc_rate:.4f} > 0 ({len(truncated)} truncated)")
    if empty_rate > 0.0:
        reasons.append(f"empty_rate={empty_rate:.4f} > 0 ({len(empty)} empty)")
    if leak_rate > 0.0:
        reasons.append(f"reasoning_leakage_rate={leak_rate:.4f} > 0 ({len(leakage)} leaked)")
    if len(infra) > 0:
        reasons.append(f"infra_failure_count={len(infra)} > 0")
    if valid_cite_rate is not None and valid_cite_rate < 0.80:
        reasons.append(f"answerable_valid_citation_rate={valid_cite_rate:.4f} < 0.80")
    if invalid_total > 0:
        reasons.append(f"invalid_citation_total={invalid_total} > 0")

    return ReliabilityConfigSummary(
        config_label=config_label,
        model_id=model_id,
        response_models_observed=sorted({r.response_model for r in rows if r.response_model}),
        max_tokens=max_tokens,
        reasoning_effort=reasoning_effort,
        extra_body=extra_body,
        total_questions=n,
        complete_count=len(complete),
        truncated_count=len(truncated),
        empty_count=len(empty),
        infra_failure_count=len(infra),
        completion_rate=comp_rate,
        truncation_rate=trunc_rate,
        empty_rate=empty_rate,
        infra_failure_rate=infra_rate,
        reasoning_leakage_count=len(leakage),
        reasoning_leakage_rate=leak_rate,
        answerable_count=len(answerable_non_infra),
        answerable_token_f1_mean=round(sum(f1_all) / len(f1_all), 4) if f1_all else None,
        complete_only_token_f1_mean=round(sum(f1_comp) / len(f1_comp), 4) if f1_comp else None,
        answerable_valid_citation_rate=valid_cite_rate,
        invalid_citation_total=invalid_total,
        abstention_evaluated_count=len(abst_rows),
        abstention_accuracy=abst_acc,
        reasoning_tokens_mean=r_mean,
        reasoning_tokens_median=r_med,
        reasoning_tokens_max=r_max,
        visible_answer_tokens_mean=v_mean,
        visible_answer_tokens_median=v_med,
        visible_answer_tokens_max=v_max,
        visible_content_tokens_bge_mean=bge_mean or 0.0,
        visible_content_tokens_bge_median=bge_med or 0.0,
        visible_content_tokens_bge_max=bge_max or 0,
        latency_p50_ms=p50,
        latency_p95_ms=p95,
        latency_mean_ms=lat_mean,
        total_cost_usd=round(sum(r.cost_usd for r in rows), 6),
        meets_reliability_criteria=not reasons,
        disqualification_reasons=reasons,
    )


def probe_reasoning_controls(
    *,
    base_pin: LLMPinConfig,
    api_key: str,
    probe_question: EvalQuestion,
    tokenizer: EmbeddingTokenizer,
    dataset_version: str,
    min_interval_s: float = 1.0,
) -> list[ReasoningControlProbeResult]:
    """Empirically test reasoning-control parameters on command-a-2 without assuming support."""
    messages, _included, _ctx_toks = render_grounded_messages(
        probe_question, tokenizer=tokenizer, dataset_version=dataset_version
    )
    variants: list[tuple[str, str | None, dict[str, Any]]] = [
        ("baseline_default", None, {}),
        ("reasoning_effort_low", "low", {}),
        ("reasoning_effort_none", "none", {}),
        ("extra_body_reasoning_low", None, {"reasoning": {"effort": "low"}}),
        ("extra_body_thinking_disabled", None, {"thinking": {"type": "disabled"}}),
    ]
    results: list[ReasoningControlProbeResult] = []
    for idx, (name, r_effort, x_body) in enumerate(variants):
        if idx > 0:
            time.sleep(min_interval_s)
        pin = _make_probe_pin(
            base_pin,
            max_tokens=1024,
            reasoning_effort=r_effort,
            extra_body=x_body,
        )
        t0 = time.perf_counter()
        try:
            model = PinnedChatModel(config=pin, api_key=api_key)
            ai_msg, rec = model.invoke(messages)
            content = ai_msg.content if isinstance(ai_msg.content, str) else str(ai_msg.content)
            leak = detect_reasoning_leakage(content)
            results.append(
                ReasoningControlProbeResult(
                    probe_name=name,
                    model_id=base_pin.model_id,
                    reasoning_effort=r_effort,
                    extra_body=x_body,
                    max_tokens=1024,
                    accepted=True,
                    http_status_or_error="200 OK",
                    response_model=rec.response_model,
                    finish_reason=rec.finish_reason,
                    completion_status=rec.completion_status,
                    prompt_tokens=rec.prompt_tokens,
                    completion_tokens=rec.completion_tokens,
                    reasoning_tokens=rec.reasoning_tokens,
                    visible_answer_tokens=rec.visible_answer_tokens,
                    visible_content_tokens_bge=tokenizer.count_content_tokens(content),
                    leakage_flags=leak,
                    latency_ms=rec.latency_ms,
                    answer_preview=_sanitize_preview(content),
                )
            )
        except Exception as exc:  # noqa: BLE001
            results.append(
                ReasoningControlProbeResult(
                    probe_name=name,
                    model_id=base_pin.model_id,
                    reasoning_effort=r_effort,
                    extra_body=x_body,
                    max_tokens=1024,
                    accepted=False,
                    http_status_or_error=_sanitize_preview(f"{type(exc).__name__}: {exc}", 220),
                    completion_status="infra_error",
                    latency_ms=round((time.perf_counter() - t0) * 1000.0, 2),
                )
            )
    return results


def _evaluate_config_on_sample(
    *,
    config_label: str,
    pin: LLMPinConfig,
    api_key: str,
    sample: list[EvalQuestion],
    tokenizer: EmbeddingTokenizer,
    dataset_version: str,
    cache_dir: Path,
    min_interval_s: float = 1.0,
) -> tuple[ReliabilityConfigSummary, list[ReliabilityQuestionResult]]:
    """Run all N questions with resumable JSONL checkpointing per config_label."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    safe_label = re.sub(r"[^A-Za-z0-9._\-]+", "_", config_label)
    jsonl_path = cache_dir / f"{safe_label}.jsonl"
    existing: dict[str, ReliabilityQuestionResult] = {}
    if jsonl_path.is_file():
        for line in jsonl_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = ReliabilityQuestionResult.model_validate_json(line)
            # Reuse all persisted rows (including deterministic infra failures if already captured)
            existing[row.question_id] = row

    rows: list[ReliabilityQuestionResult] = []
    model = PinnedChatModel(config=pin, api_key=api_key)
    quota_exhausted_msg: str | None = None
    for idx, q in enumerate(sample):
        if q.question_id in existing:
            rows.append(existing[q.question_id])
            continue
        if quota_exhausted_msg is not None:
            row = ReliabilityQuestionResult(
                config_label=config_label,
                model_id=pin.model_id,
                question_id=q.question_id,
                suite_id=q.suite_id,
                split="dev",
                is_unanswerable=q.is_unanswerable,
                max_tokens=pin.max_tokens,
                reasoning_effort=pin.reasoning_effort,
                extra_body=pin.extra_body,
                completion_status="infra_error",
                latency_ms=0.0,
                infra_error_type="QuotaExhaustedShortCircuit",
                infra_error_message=quota_exhausted_msg,
            )
            rows.append(row)
            with jsonl_path.open("a", encoding="utf-8") as fh:
                fh.write(row.model_dump_json() + "\n")
            continue
        if idx > 0:
            time.sleep(min_interval_s)
        messages, included, _ctx_toks = render_grounded_messages(
            q, tokenizer=tokenizer, dataset_version=dataset_version
        )
        t0 = time.perf_counter()
        try:
            ai_msg, rec = model.invoke(messages)
            content = ai_msg.content if isinstance(ai_msg.content, str) else str(ai_msg.content)
            leak = detect_reasoning_leakage(content)
            citations, invalid_refs, abstained = extract_citations_detailed(content, included)
            gold_docs = set(q.reference_doc_ids)
            cite_prec: float | None = None
            if citations and gold_docs:
                cite_prec = round(sum(1 for c in citations if c.doc_id in gold_docs) / len(citations), 4)
            f1_val: float | None = None
            if not q.is_unanswerable and q.reference_answer.strip():
                f1_val, _ = compute_token_f1_em(content, q.reference_answer)
            abst_ok: bool | None = (
                (abstained == bool(q.is_unanswerable))
                if q.is_unanswerable is not None
                else None
            )
            row = ReliabilityQuestionResult(
                config_label=config_label,
                model_id=pin.model_id,
                response_model=rec.response_model,
                question_id=q.question_id,
                suite_id=q.suite_id,
                split="dev",
                is_unanswerable=q.is_unanswerable,
                max_tokens=pin.max_tokens,
                reasoning_effort=pin.reasoning_effort,
                extra_body=pin.extra_body,
                finish_reason=rec.finish_reason,
                completion_status=rec.completion_status,  # type: ignore[arg-type]
                leakage_flags=leak,
                has_reasoning_leakage=bool(leak),
                prompt_tokens=rec.prompt_tokens,
                completion_tokens=rec.completion_tokens,
                reasoning_tokens=rec.reasoning_tokens,
                visible_answer_tokens=rec.visible_answer_tokens,
                visible_content_tokens_bge=tokenizer.count_content_tokens(content),
                valid_citation_count=len(citations),
                invalid_citation_refs=invalid_refs,
                citation_precision=cite_prec,
                abstained=abstained,
                abstention_correct=abst_ok,
                token_f1=f1_val,
                latency_ms=rec.latency_ms,
                cost_usd=0.0,
                answer_preview=_sanitize_preview(content),
            )
        except Exception as exc:  # noqa: BLE001
            cause_txt = f" | cause={exc.__cause__}" if exc.__cause__ else ""
            err_msg = _sanitize_preview(f"{exc}{cause_txt}", 360)
            if "key_quota" in err_msg or "paused by provider free limits" in err_msg:
                quota_exhausted_msg = err_msg
            row = ReliabilityQuestionResult(
                config_label=config_label,
                model_id=pin.model_id,
                question_id=q.question_id,
                suite_id=q.suite_id,
                split="dev",
                is_unanswerable=q.is_unanswerable,
                max_tokens=pin.max_tokens,
                reasoning_effort=pin.reasoning_effort,
                extra_body=pin.extra_body,
                completion_status="infra_error",
                latency_ms=round((time.perf_counter() - t0) * 1000.0, 2),
                infra_error_type=type(exc).__name__,
                infra_error_message=err_msg,
            )
        rows.append(row)
        with jsonl_path.open("a", encoding="utf-8") as fh:
            fh.write(row.model_dump_json() + "\n")

    summary = _summarize_results(
        config_label=config_label,
        model_id=pin.model_id,
        max_tokens=pin.max_tokens,
        reasoning_effort=pin.reasoning_effort,
        extra_body=pin.extra_body,
        rows=rows,
    )
    return summary, rows


def _discover_free_alternative_models(base_url: str, api_key: str) -> list[tuple[str, list[str]]]:
    """Query FreeLLMAPI /models for viable free non-router model candidates."""
    # Prefer known verified models from feasibility probe first, plus any fast non-router free models.
    preferred_order: list[tuple[str, list[str]]] = [
        ("gemma-4-31b", ["google/gemma-4-31b-it"]),
        ("sensenova-6.8-flash-lite", ["sensenova/sensenova-6.8-flash-lite"]),
        ("llama-3.3-70b", []),
        ("mistral-small-3.2-24b", []),
    ]
    try:
        resp = httpx.get(
            f"{base_url.rstrip('/')}/models",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=15.0,
        )
        if resp.status_code != 200:
            return preferred_order[:2]
        data = resp.json().get("data") or []
        available = {
            str(m.get("id")): m
            for m in data
            if isinstance(m, dict)
            and m.get("id")
            and str(m.get("id")).lower() not in DISALLOWED_ROUTER_IDS
        }
        chosen = [(mid, aliases) for mid, aliases in preferred_order if mid in available]
        return chosen or preferred_order[:2]
    except Exception:  # noqa: BLE001
        return preferred_order[:2]


def _apply_command_a_2_refreeze(
    *,
    repo_root: Path,
    base_pin: LLMPinConfig,
    selected_summary: ReliabilityConfigSummary,
    report_path: Path,
    report_sha256: str,
) -> dict[str, Any]:
    """Preserve configs/llm_pin.v1.yaml and consistently refreeze llm_pin + v0/v1 to v1.1."""
    llm_pin_path = repo_root / "configs" / "llm_pin.yaml"
    llm_pin_v1_backup = repo_root / "configs" / "llm_pin.v1.yaml"
    if not llm_pin_v1_backup.exists():
        llm_pin_v1_backup.write_text(llm_pin_path.read_text(encoding="utf-8"), encoding="utf-8")

    rel_report = (
        str(report_path.relative_to(repo_root))
        if report_path.is_absolute() and report_path.is_relative_to(repo_root)
        else str(report_path)
    )
    updated_pin = base_pin.model_copy(
        update={
            "config_version": "v1.1",
            "max_tokens": selected_summary.max_tokens,
            "reasoning_effort": selected_summary.reasoning_effort,
            "extra_body": dict(selected_summary.extra_body),
            "verified_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "generation_reliability_report_path": rel_report,
            "generation_reliability_report_sha256": report_sha256,
        }
    )
    llm_pin_path.write_text(
        yaml.safe_dump(updated_pin.model_dump(exclude_none=True), sort_keys=False),
        encoding="utf-8",
    )

    refrozen_files = [str(llm_pin_path.relative_to(repo_root))]
    for rel_cfg in ("configs/v0_naive.yaml", "configs/v1_baseline.yaml"):
        p = repo_root / rel_cfg
        raw = yaml.safe_load(p.read_text(encoding="utf-8"))
        raw["config_version"] = "v1.1"
        p.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
        refrozen_files.append(rel_cfg)

    return {
        "config_version": "v1.1",
        "model_id": updated_pin.model_id,
        "max_tokens": updated_pin.max_tokens,
        "reasoning_effort": updated_pin.reasoning_effort,
        "extra_body": updated_pin.extra_body,
        "backup_v1_path": "configs/llm_pin.v1.yaml",
        "updated_configs": refrozen_files,
        "generation_reliability_report_sha256": report_sha256,
    }


def run_generation_reliability_study(
    *,
    repo_root: Path | None = None,
    eval_config_path: Path = Path("configs/eval.v1.yaml"),
    llm_pin_path: Path = Path("configs/llm_pin.yaml"),
    output_path: Path = Path("reports/generation_reliability_v1.json"),
    apply_refreeze: bool = True,
    min_interval_s: float = 1.0,
) -> GenerationReliabilityReport:
    """Execute end-to-end TASK-READY-01 generation reliability probes and budget sweep."""
    root = (repo_root or Path.cwd()).resolve()
    settings = get_settings()
    if settings.freellmapi_api_key is None:
        raise RuntimeError("FREELLMAPI_API_KEY must be configured in environment/.env.")
    api_key = settings.freellmapi_api_key.get_secret_value()

    eval_cfg = load_eval_config(root / eval_config_path)
    base_pin = LLMPinConfig.model_validate(
        yaml.safe_load((root / llm_pin_path).read_text(encoding="utf-8"))
    )
    judge_pin = LLMPinConfig.model_validate(
        yaml.safe_load((root / eval_cfg.judge_pin_config).read_text(encoding="utf-8"))
    )
    tokenizer = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
    sample = build_fixed_dev_sample(eval_config_path, repo_root=root, per_suite=6, seed=42)

    manifest: list[SampleQuestionManifest] = []
    for q in sample:
        _msgs, _inc, ctx_toks = render_grounded_messages(
            q, tokenizer=tokenizer, dataset_version=eval_cfg.dataset_version
        )
        manifest.append(
            SampleQuestionManifest(
                question_id=q.question_id,
                suite_id=q.suite_id,
                split="dev",
                is_unanswerable=q.is_unanswerable,
                oracle_context_count=len(q.oracle_contexts),
                context_tokens_bge=ctx_toks,
            )
        )

    cache_dir = root / ".cache" / "llm" / "generation_reliability_v1"

    # Phase A: Empirical reasoning-control probes on first answerable question.
    probes_cache = cache_dir / "command_a_2_probes.json"
    if probes_cache.is_file():
        probes = [
            ReasoningControlProbeResult.model_validate(item)
            for item in json.loads(probes_cache.read_text(encoding="utf-8"))
        ]
    else:
        probe_q = next(q for q in sample if not q.is_unanswerable)
        probes = probe_reasoning_controls(
            base_pin=base_pin,
            api_key=api_key,
            probe_question=probe_q,
            tokenizer=tokenizer,
            dataset_version=eval_cfg.dataset_version,
            min_interval_s=min_interval_s,
        )
        cache_dir.mkdir(parents=True, exist_ok=True)
        probes_cache.write_text(
            json.dumps([p.model_dump() for p in probes], indent=2) + "\n", encoding="utf-8"
        )
    base_probe = probes[0]
    working_controls = [
        p
        for p in probes[1:]
        if p.accepted
        and p.completion_status == "complete"
        and not p.leakage_flags
        and (
            base_probe.reasoning_tokens is None
            or p.reasoning_tokens is None
            or p.reasoning_tokens < base_probe.reasoning_tokens
        )
    ]
    reasoning_supported = bool(working_controls)
    if working_controls:
        best_ctrl = min(
            working_controls,
            key=lambda p: (p.reasoning_tokens if p.reasoning_tokens is not None else 999999, p.latency_ms),
        )
        ctrl_finding = (
            f"Provider control '{best_ctrl.probe_name}' yielded complete visible output cleanly "
            f"(reasoning_tokens={best_ctrl.reasoning_tokens} vs baseline={base_probe.reasoning_tokens})."
        )
    else:
        ctrl_finding = (
            "Provider-supported reasoning controls did NOT eliminate reasoning overhead or truncation on "
            f"{base_pin.model_id} at max_tokens=1024; inspected 4 parameter variants empirically."
        )

    # Phase B: Sweep required budgets 1024, 2048, 4096 on command-a-2 (plus best control variant if found).
    sweep_specs: list[tuple[str, int, str | None, dict[str, Any]]] = [
        (f"command_a_2_budget_{b}", b, None, {}) for b in REQUIRED_BUDGETS
    ]
    if working_controls:
        best_ctrl = working_controls[0]
        sweep_specs.append(
            (
                f"command_a_2_{best_ctrl.probe_name}_1024",
                1024,
                best_ctrl.reasoning_effort,
                best_ctrl.extra_body,
            )
        )

    budget_summaries: list[ReliabilityConfigSummary] = []
    all_rows: list[ReliabilityQuestionResult] = []
    for label, budget, r_eff, x_body in sweep_specs:
        pin = _make_probe_pin(
            base_pin,
            max_tokens=budget,
            reasoning_effort=r_eff,
            extra_body=x_body,
        )
        summary, rows = _evaluate_config_on_sample(
            config_label=label,
            pin=pin,
            api_key=api_key,
            sample=sample,
            tokenizer=tokenizer,
            dataset_version=eval_cfg.dataset_version,
            cache_dir=cache_dir,
            min_interval_s=min_interval_s,
        )
        budget_summaries.append(summary)
        all_rows.extend(rows)

    passing = [s for s in budget_summaries if s.meets_reliability_criteria]
    alternatives: list[AlternativeModelEvaluation] = []
    selected_cfg: dict[str, Any] | None = None
    out_abs = output_path if output_path.is_absolute() else (root / output_path)
    out_abs.parent.mkdir(parents=True, exist_ok=True)

    if passing:
        # Select smallest reliable completion budget (breaking ties by zero reasoning effort/overhead, then latency).
        best_summary = min(
            passing,
            key=lambda s: (
                s.max_tokens,
                s.reasoning_tokens_mean or 0.0,
                s.latency_p50_ms or 0.0,
            ),
        )
        decision_status: Literal[
            "selected_command_a_2",
            "command_a_2_unsuitable_requires_human_decision",
        ] = "selected_command_a_2"
        requires_human = False
        rationale = (
            f"Selected {best_summary.config_label} as smallest reliable generation config "
            f"(max_tokens={best_summary.max_tokens}, completion_rate={best_summary.completion_rate:.4f}, "
            f"truncation_rate={best_summary.truncation_rate:.4f}, leakage={best_summary.reasoning_leakage_rate:.4f}, "
            f"valid_citations={best_summary.answerable_valid_citation_rate})."
        )
        # Write provisional report first to compute exact SHA-256 for refreeze if enabled.
        prelim_selected = {
            "config_version": "v1.1",
            "model_id": best_summary.model_id,
            "max_tokens": best_summary.max_tokens,
            "reasoning_effort": best_summary.reasoning_effort,
            "extra_body": best_summary.extra_body,
        }
        selected_cfg = prelim_selected
    else:
        decision_status = "command_a_2_unsuitable_requires_human_decision"
        requires_human = True
        rationale = (
            f"{base_pin.model_id} failed generation reliability criteria across budgets 1024/2048/4096; "
            "evaluated alternative free non-router models for human review without mutating frozen configs."
        )
        # Phase C Branch 2: Test up to 2 responsive alternative free models at max_tokens=1024.
        candidates = _discover_free_alternative_models(base_pin.base_url, api_key)
        tested = 0
        for cand_id, cand_aliases in candidates:
            if cand_id == base_pin.model_id or tested >= 2:
                continue
            cand_pin = _make_probe_pin(
                base_pin,
                model_id=cand_id,
                accepted_response_models=cand_aliases,
                max_tokens=1024,
            )
            cand_summary, cand_rows = _evaluate_config_on_sample(
                config_label=f"alt_{cand_id}_budget_1024",
                pin=cand_pin,
                api_key=api_key,
                sample=sample,
                tokenizer=tokenizer,
                dataset_version=eval_cfg.dataset_version,
                cache_dir=cache_dir,
                min_interval_s=min_interval_s,
            )
            if cand_summary.infra_failure_count == len(sample):
                # Skip dead/rate-limited endpoint when searching for 2 live candidates.
                alternatives.append(
                    AlternativeModelEvaluation(
                        model_id=cand_id,
                        differs_from_judge_model=(cand_id != judge_pin.model_id),
                        judge_model_id=judge_pin.model_id,
                        note="Candidate failed all live calls on gateway.",
                        summary=cand_summary,
                        per_question=cand_rows,
                    )
                )
                continue
            tested += 1
            note = (
                "Distinct model family from pinned judge."
                if cand_id != judge_pin.model_id
                else "WARNING: Matches currently pinned judge model; choosing this generator would require re-pinning judge_pin.yaml to preserve family separation."
            )
            alternatives.append(
                AlternativeModelEvaluation(
                    model_id=cand_id,
                    differs_from_judge_model=(cand_id != judge_pin.model_id),
                    judge_model_id=judge_pin.model_id,
                    note=note,
                    summary=cand_summary,
                    per_question=cand_rows,
                )
            )
            if cand_summary.truncated_count > 0 and cand_summary.infra_failure_count == 0:
                cand_pin_2048 = _make_probe_pin(
                    base_pin,
                    model_id=cand_id,
                    accepted_response_models=cand_aliases,
                    max_tokens=2048,
                )
                sum_2048, rows_2048 = _evaluate_config_on_sample(
                    config_label=f"alt_{cand_id}_budget_2048",
                    pin=cand_pin_2048,
                    api_key=api_key,
                    sample=sample,
                    tokenizer=tokenizer,
                    dataset_version=eval_cfg.dataset_version,
                    cache_dir=cache_dir,
                    min_interval_s=min_interval_s,
                )
                alternatives.append(
                    AlternativeModelEvaluation(
                        model_id=cand_id,
                        differs_from_judge_model=(cand_id != judge_pin.model_id),
                        judge_model_id=judge_pin.model_id,
                        note=f"{note} (Tested at max_tokens=2048 due to truncation at 1024.)",
                        summary=sum_2048,
                        per_question=rows_2048,
                    )
                )

    limitations = [
        "Evaluation conducted on bounded N=12 oracle-context dev subset (6 watsonx + 6 TechQA) prior to full-corpus indexing; retrieval quality will be measured separately in TASK-BASE-02.",
        "command-a-2 exhausted its FreeLLMAPI free-tier upstream key quota after ~20 consecutive calls (5 probes + 12 @ 1024 + 3 @ 2048), returning HTTP 429 cause=key_quota (Retry-After ~70452s / ~20h cooldown).",
        "FreeLLMAPI gateway enforces hosted weights and rate limits; seed=42 and temperature=0.0 do not guarantee bit-identical hosted inference.",
    ]

    report = GenerationReliabilityReport(
        generated_at=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        dataset_version=eval_cfg.dataset_version,
        eval_version=eval_cfg.eval_version,
        prompt_version=PROMPT_VERSION,
        prompt_sha256=compute_prompt_sha256(),
        baseline_model_id=base_pin.model_id,
        gateway_name=base_pin.gateway_name,
        base_url=base_pin.base_url,
        sample_size=len(sample),
        sample_manifest=manifest,
        reasoning_control_supported=reasoning_supported,
        reasoning_control_findings=ctrl_finding,
        reasoning_control_probes=probes,
        command_a_2_budget_summaries=budget_summaries,
        command_a_2_per_question=all_rows,
        decision_status=decision_status,
        requires_human_model_decision=requires_human,
        selected_config=selected_cfg,
        selection_rationale=rationale,
        alternative_model_evaluations=alternatives,
        limitations=limitations,
    )

    out_abs.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    if passing and apply_refreeze:
        report_sha = hashlib.sha256(out_abs.read_bytes()).hexdigest()
        refreeze_meta = _apply_command_a_2_refreeze(
            repo_root=root,
            base_pin=base_pin,
            selected_summary=passing[0] if len(passing) == 1 else min(
                passing,
                key=lambda s: (s.max_tokens, s.reasoning_tokens_mean or 0.0, s.latency_p50_ms or 0.0),
            ),
            report_path=out_abs,
            report_sha256=report_sha,
        )
        report.selected_config = refreeze_meta
        out_abs.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
        # Re-stamp final SHA-256 onto configs/llm_pin.yaml after selected_config update.
        final_sha = hashlib.sha256(out_abs.read_bytes()).hexdigest()
        llm_pin_file = root / llm_pin_path
        pin_obj = LLMPinConfig.model_validate(
            yaml.safe_load(llm_pin_file.read_text(encoding="utf-8"))
        ).model_copy(update={"generation_reliability_report_sha256": final_sha})
        llm_pin_file.write_text(
            yaml.safe_dump(pin_obj.model_dump(exclude_none=True), sort_keys=False),
            encoding="utf-8",
        )

    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run TASK-READY-01 generation reliability study.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/generation_reliability_v1.json"),
        help="Output report JSON path.",
    )
    parser.add_argument(
        "--no-refreeze",
        action="store_true",
        help="Do not update configs/llm_pin.yaml or v0/v1 YAML even if command-a-2 passes.",
    )
    parser.add_argument(
        "--min-interval-s",
        type=float,
        default=1.0,
        help="Minimum spacing in seconds between consecutive API requests.",
    )
    args = parser.parse_args(argv)
    rep = run_generation_reliability_study(
        output_path=args.output,
        apply_refreeze=not args.no_refreeze,
        min_interval_s=args.min_interval_s,
    )
    print(
        json.dumps(
            {
                "decision_status": rep.decision_status,
                "requires_human_model_decision": rep.requires_human_model_decision,
                "selected_config": rep.selected_config,
                "reasoning_control_supported": rep.reasoning_control_supported,
                "summaries": [
                    {
                        "label": s.config_label,
                        "complete": f"{s.complete_count}/{s.total_questions}",
                        "truncated": s.truncated_count,
                        "leakage": s.reasoning_leakage_count,
                        "infra": s.infra_failure_count,
                        "f1": s.answerable_token_f1_mean,
                        "valid_cite_rate": s.answerable_valid_citation_rate,
                        "reasoning_mean": s.reasoning_tokens_mean,
                        "visible_mean": s.visible_answer_tokens_mean,
                        "p50_ms": s.latency_p50_ms,
                    }
                    for s in rep.command_a_2_budget_summaries
                ],
                "alternatives": [
                    {
                        "model_id": a.model_id,
                        "differs_from_judge": a.differs_from_judge_model,
                        "complete": f"{a.summary.complete_count}/{a.summary.total_questions}",
                        "leakage": a.summary.reasoning_leakage_count,
                        "f1": a.summary.answerable_token_f1_mean,
                        "valid_cite_rate": a.summary.answerable_valid_citation_rate,
                        "p50_ms": a.summary.latency_p50_ms,
                    }
                    for a in rep.alternative_model_evaluations
                ],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
