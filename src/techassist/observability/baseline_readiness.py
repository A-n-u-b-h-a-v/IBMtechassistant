"""Comprehensive baseline readiness verification & execution matrix (TASK-READY-05)."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic import ValidationError
from qdrant_client import QdrantClient

from techassist.api.schemas import AskRequest
from techassist.api.service import (
    BenchmarkOverrideForbiddenError,
    CorpusIsolationViolationError,
    HeldOutProtectionError,
    RAGService,
    TrustedCollectionEntry,
    load_collection_registry,
)
from techassist.config import get_settings
from techassist.evaluation.cache import EvalResponseCache
from techassist.evaluation.models import EvalCondition, EvalConfig
from techassist.evaluation.runner import ResumableEvalRunner
from techassist.evaluation.splits_guard import (
    HeldOutAccessError,
    load_suite_questions,
    sample_representative_dev,
)
from techassist.evaluation.verify_eval_config import load_eval_config, verify_eval_config
from techassist.observability.audit_redbooks_blank_pages import audit_redbooks_blank_pages
from techassist.observability.models import ObservabilityConfig
from techassist.observability.tracer import RAGObservabilityManager
from techassist.rag.pipeline import ConfigurableRAGPipeline, load_llm_pin_config

EXPECTED_PDF_TEXT_AUDIT_SHA256 = (
    "e3df8b41872c718fe5109e41c2ff79667fb4755a1fb4f6fab1dbb992c4541bf8"
)
TOTAL_EXPECTED_POINTS = 288137
MEASURED_GEN_LATENCY_S = 1.65  # Conservative cold estimate based on TASK-READY-01 + rate limit
MEASURED_JUDGE_LATENCY_S = 3.20  # Conservative cold estimate based on TASK-READY-04 50-case run


class _ForbiddenLLM:
    """Sentinel model verifying retrieval-only evaluation makes zero LLM or judge API calls."""

    def __init__(self) -> None:
        self.calls = 0

    def invoke(self, *_args: Any, **_kwargs: Any) -> Any:
        self.calls += 1
        raise AssertionError("LLM/judge call forbidden during deterministic retrieval-only check.")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_collections_and_indexes(
    root: Path,
    qdrant_client: Any,
    registry: dict[tuple[str, str], TrustedCollectionEntry],
) -> dict[str, Any]:
    """Verify all 6 live full-corpus Qdrant collections match configs/collections.v1.1.yaml."""
    readiness_path = root / "reports" / "full_corpus_index_readiness.json"
    readiness_report = json.loads(readiness_path.read_text(encoding="utf-8"))

    verified_collections: list[dict[str, Any]] = []
    total_points = 0
    all_match = len(registry) == 6 and bool(readiness_report.get("all_runs_complete"))

    for (pid, cid), entry in sorted(registry.items()):
        pipe = ConfigurableRAGPipeline.from_yaml(
            entry.config_path,
            corpus_id=cid,
            collection_name=entry.collection_name,
            qdrant_client=qdrant_client,
            chat_model=_ForbiddenLLM(),
            repo_root=root,
        )
        exists = bool(qdrant_client.collection_exists(entry.collection_name))
        points_count = 0
        status_str = "missing"
        if exists:
            info = qdrant_client.get_collection(entry.collection_name)
            points_count = int(info.points_count or 0)
            status_val = getattr(info.status, "value", info.status)
            status_str = str(status_val).lower()
        total_points += points_count
        row_ok = (
            exists
            and status_str == "green"
            and points_count == entry.expected_points
            and pipe.cfg_sha == entry.config_sha256
            and pipe.collection_name == entry.collection_name
        )
        if not row_ok:
            all_match = False
        verified_collections.append(
            {
                "pipeline_id": pid,
                "corpus_id": cid,
                "suite_id": entry.suite_id,
                "benchmark_status": entry.benchmark_status,
                "collection_name": entry.collection_name,
                "config_path": entry.config_path,
                "config_sha256": entry.config_sha256,
                "exists": exists,
                "status": status_str,
                "points_count": points_count,
                "expected_points": entry.expected_points,
                "verified": row_ok,
            }
        )

    if total_points != TOTAL_EXPECTED_POINTS:
        all_match = False

    return {
        "passed": all_match,
        "registry_path": "configs/collections.v1.1.yaml",
        "registered_count": len(registry),
        "total_points": total_points,
        "expected_total_points": TOTAL_EXPECTED_POINTS,
        "full_corpus_index_report_complete": bool(readiness_report.get("all_runs_complete")),
        "collections": verified_collections,
    }


def _verify_api_safeguards_and_eval_isolation(
    root: Path,
    eval_cfg: EvalConfig,
) -> dict[str, Any]:
    """Verify trusted collection resolution, API override blocks, and eval runner independence."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        obs = RAGObservabilityManager(
            ObservabilityConfig(langfuse={"enabled": False}),  # type: ignore[arg-type]
            repo_root=root,
            trace_path_override=tmp_path / "safeguard_probe.jsonl",
        )
        svc = RAGService(
            repo_root=root,
            qdrant_client=QdrantClient(":memory:"),
            chat_model=_ForbiddenLLM(),
            observability=obs,
        )

        # 1. Spoofed prefix-matching collection must be rejected.
        spoofed_rejected = False
        try:
            svc.validate_request_isolation(
                AskRequest(
                    question="How do I tune connection pools?",
                    pipeline_id="v1_baseline",
                    corpus_id="ibm_redbooks_pdfs",
                    collection_name="techassist_v1__ibm_redbooks_pdfs__spoofed",
                    split="interactive",
                )
            )
        except CorpusIsolationViolationError:
            spoofed_rejected = True

        # 2. Benchmark split top_k override must be rejected.
        topk_override_blocked = False
        try:
            svc.validate_request_isolation(
                AskRequest(
                    question="How do I tune connection pools?",
                    pipeline_id="v1_baseline",
                    corpus_id="ibm_redbooks_pdfs",
                    split="dev",
                    top_k=3,
                )
            )
        except BenchmarkOverrideForbiddenError:
            topk_override_blocked = True

        # 3. Benchmark split non-canonical collection override must be rejected.
        collection_override_blocked = False
        try:
            svc.validate_request_isolation(
                AskRequest(
                    question="How do I tune connection pools?",
                    pipeline_id="v1_baseline",
                    corpus_id="ibm_redbooks_pdfs",
                    split="validation",
                    collection_name="techassist_v1__ibm_redbooks_pdfs__override",
                )
            )
        except BenchmarkOverrideForbiddenError:
            collection_override_blocked = True

        # 4. Held-out split rejected by schema and held-out collection rejected by service.
        held_out_split_blocked = False
        try:
            AskRequest(
                question="What is this?",
                pipeline_id="v1_baseline",
                corpus_id="ibm_redbooks_pdfs",
                split="held_out",  # type: ignore[arg-type]
            )
        except ValidationError:
            held_out_split_blocked = True

        held_out_collection_blocked = False
        try:
            svc.validate_request_isolation(
                AskRequest(
                    question="What is this?",
                    pipeline_id="v1_baseline",
                    corpus_id="ibm_redbooks_pdfs",
                    collection_name="techassist_v1__ibm_redbooks_pdfs__held_out",
                )
            )
        except HeldOutProtectionError:
            held_out_collection_blocked = True

        # 5. Eval runner loads frozen configs directly without FastAPI AskRequest dependency.
        runner = ResumableEvalRunner(
            eval_cfg,
            cache=EvalResponseCache(tmp_path / "cache.sqlite"),
            repo_root=root,
        )
        runner_uses_frozen_eval = (
            runner.eval_config.eval_version == eval_cfg.eval_version
            and runner.eval_config.frozen is True
        )

    passed = all(
        (
            spoofed_rejected,
            topk_override_blocked,
            collection_override_blocked,
            held_out_split_blocked,
            held_out_collection_blocked,
            runner_uses_frozen_eval,
        )
    )
    return {
        "passed": passed,
        "spoofed_prefix_collection_rejected": spoofed_rejected,
        "benchmark_split_top_k_override_blocked": topk_override_blocked,
        "benchmark_split_collection_override_blocked": collection_override_blocked,
        "held_out_split_blocked": held_out_split_blocked,
        "held_out_collection_blocked": held_out_collection_blocked,
        "eval_runner_isolated_from_api_overrides": runner_uses_frozen_eval,
    }


def _verify_ingestion_eval_and_pins(root: Path, eval_cfg: EvalConfig) -> dict[str, Any]:
    """Verify selective OCR provenance, frozen eval manifests, model pins, and held-out lock."""
    ocr_path = root / "reports" / "selective_ocr_inspection_v1.json"
    ocr_rep = json.loads(ocr_path.read_text(encoding="utf-8"))
    pdf_audit_path = root / "reports" / "pdf_text_audit.json"
    pdf_audit_sha = _sha256_file(pdf_audit_path)

    eval_verify = verify_eval_config(root / "configs" / "eval.v1.yaml", repo_root=root)
    gen_pin = load_llm_pin_config(root / eval_cfg.generator_pin_config)
    judge_pin = load_llm_pin_config(root / eval_cfg.judge_pin_config)

    freeze_path = root / "reports" / "eval_methodology_freeze_v1.1.json"
    freeze_rep = json.loads(freeze_path.read_text(encoding="utf-8"))

    held_out_blocked_suites: list[str] = []
    for suite_id, s_cfg in eval_cfg.suites.items():
        try:
            load_suite_questions(s_cfg, "held_out", repo_root=root)
        except HeldOutAccessError:
            held_out_blocked_suites.append(suite_id)

    all_held_out_blocked = len(held_out_blocked_suites) == len(eval_cfg.suites)
    ocr_ok = (
        ocr_rep.get("total_candidates_inspected") == 17
        and ocr_rep.get("preserved_native_count") == 16
        and ocr_rep.get("selective_ocr_enabled_count") == 1
        and pdf_audit_sha == EXPECTED_PDF_TEXT_AUDIT_SHA256
    )
    pins_ok = (
        gen_pin.model_id == "sensenova-6.8-flash-lite"
        and gen_pin.max_tokens == 1024
        and gen_pin.temperature == 0.0
        and gen_pin.allow_fallback is False
        and judge_pin.model_id == "gemma-4-31b"
        and judge_pin.allow_fallback is False
        and eval_verify.get("status") == "verified"
        and eval_verify.get("ragas_version") == "0.4.4"
        and bool(freeze_rep.get("frozen"))
        and freeze_rep.get("geval_feasibility", {}).get("deepeval_installed") is False
    )

    return {
        "passed": ocr_ok and pins_ok and all_held_out_blocked,
        "selective_ocr_candidates_inspected": ocr_rep.get("total_candidates_inspected"),
        "preserved_native_count": ocr_rep.get("preserved_native_count"),
        "selective_ocr_enabled_count": ocr_rep.get("selective_ocr_enabled_count"),
        "pdf_text_audit_sha256": pdf_audit_sha,
        "pdf_text_audit_sha256_match": pdf_audit_sha == EXPECTED_PDF_TEXT_AUDIT_SHA256,
        "eval_config_status": eval_verify.get("status"),
        "eval_version": eval_verify.get("eval_version"),
        "dataset_version": eval_verify.get("dataset_version"),
        "generator_pin": {
            "model_id": gen_pin.model_id,
            "temperature": gen_pin.temperature,
            "max_tokens": gen_pin.max_tokens,
            "allow_fallback": gen_pin.allow_fallback,
            "status": "frozen_baseline_generator",
        },
        "judge_pin": {
            "model_id": judge_pin.model_id,
            "temperature": judge_pin.temperature,
            "max_tokens": judge_pin.max_tokens,
            "allow_fallback": judge_pin.allow_fallback,
            "status": "provisional_pending_independent_human_review",
        },
        "ragas_version_pin": eval_verify.get("ragas_version"),
        "deepeval_installed": freeze_rep.get("geval_feasibility", {}).get("deepeval_installed"),
        "eval_methodology_freeze_sha256": _sha256_file(freeze_path),
        "held_out_locked_until_task": eval_cfg.held_out_policy.locked_until_task,
        "held_out_access_blocked_suites": sorted(held_out_blocked_suites),
        "eval_suites": eval_verify.get("suites"),
    }


def _verify_observability_and_langfuse(root: Path) -> dict[str, Any]:
    """Validate hosted Langfuse verification report and canonical local JSONL telemetry."""
    lf_path = root / "reports" / "langfuse_verification_v1.json"
    if not lf_path.is_file():
        raise FileNotFoundError(
            "Missing reports/langfuse_verification_v1.json; run verify_langfuse first."
        )
    rep = json.loads(lf_path.read_text(encoding="utf-8"))
    local_ok = bool(
        rep.get("canonical_jsonl_enabled")
        and rep.get("local_jsonl_persisted")
        and not rep.get("secret_leak_detected")
    )
    remote_ok = (
        rep.get("langfuse_status") != "active_hosted"
        or bool(rep.get("remote_trace_verified") and not rep.get("remote_secret_leak_detected"))
    )
    return {
        "passed": local_ok and remote_ok,
        "verification_report_path": "reports/langfuse_verification_v1.json",
        "canonical_jsonl_enabled": rep.get("canonical_jsonl_enabled"),
        "canonical_jsonl_path": rep.get("canonical_jsonl_path"),
        "local_jsonl_persisted": rep.get("local_jsonl_persisted"),
        "secret_leak_detected": rep.get("secret_leak_detected"),
        "resolved_host": rep.get("resolved_host"),
        "langfuse_status": rep.get("langfuse_status"),
        "remote_trace_verified": rep.get("remote_trace_verified"),
        "remote_span_count": rep.get("remote_span_count"),
        "remote_synthetic_secret_redacted": rep.get("remote_synthetic_secret_redacted"),
        "remote_secret_leak_detected": rep.get("remote_secret_leak_detected"),
    }


def _verify_redbooks_blank_page_audit(root: Path) -> dict[str, Any]:
    """Validate cached Redbooks V0 vs V1 blank-page extraction discrepancy audit."""
    audit_path = root / "reports" / "redbooks_v0_v1_blank_page_audit.json"
    if audit_path.is_file():
        rep = json.loads(audit_path.read_text(encoding="utf-8"))
    else:
        rep = audit_redbooks_blank_pages(repo_root=root, output_path=audit_path)

    passed = (
        rep.get("v0_blank_count") == 12
        and rep.get("v1_blank_count") == 79
        and rep.get("v1_only_blank_count") == 67
        and rep.get("classification_counts", {}).get("substantive_text_loss") == 0
        and rep.get("benchmark_page_overlap") == 0
        and rep.get("meaningful_evidence_lost") is False
        and rep.get("index_rebuild_required") is False
    )
    return {
        "passed": passed,
        "audit_report_path": "reports/redbooks_v0_v1_blank_page_audit.json",
        "total_pages": rep.get("total_pages"),
        "v0_blank_count": rep.get("v0_blank_count"),
        "v1_blank_count": rep.get("v1_blank_count"),
        "v1_only_blank_count": rep.get("v1_only_blank_count"),
        "classification_counts": rep.get("classification_counts"),
        "benchmark_page_overlap": rep.get("benchmark_page_overlap"),
        "meaningful_evidence_lost": rep.get("meaningful_evidence_lost"),
        "index_rebuild_required": rep.get("index_rebuild_required"),
    }


def _verify_retrieval_only_independence(
    root: Path,
    qdrant_client: Any,
    registry: dict[tuple[str, str], TrustedCollectionEntry],
    eval_cfg: EvalConfig,
    *,
    sample_per_suite: int = 3,
) -> dict[str, Any]:
    """Verify deterministic retrieval-only eval across all 6 full-corpus indexes with zero LLM calls."""
    forbidden_llm = _ForbiddenLLM()
    runs_summary: list[dict[str, Any]] = []
    all_passed = True

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        tmp_cfg = eval_cfg.model_copy(deep=True)
        tmp_cfg.execution.cache_dir = str(tmp_path / "cache")
        tmp_cfg.execution.runs_dir = str(tmp_path / "runs")
        runner = ResumableEvalRunner(
            tmp_cfg,
            cache=EvalResponseCache(tmp_path / "response_cache.sqlite"),
            repo_root=root,
        )

        for suite_id, s_cfg in eval_cfg.suites.items():
            dev_qs = load_suite_questions(s_cfg, "dev", repo_root=root)
            smoke_qs = sample_representative_dev(dev_qs, sample_per_suite, seed=eval_cfg.execution.seed)
            for condition in ("v0_naive", "v1_baseline"):
                entry = registry[(condition, s_cfg.knowledge_corpus_id)]
                pipe = ConfigurableRAGPipeline.from_yaml(
                    entry.config_path,
                    corpus_id=entry.corpus_id,
                    collection_name=entry.collection_name,
                    qdrant_client=qdrant_client,
                    chat_model=forbidden_llm,
                    repo_root=root,
                )
                cond_typed: EvalCondition = condition  # type: ignore[assignment]
                summary = runner.run_retrieval_eval(
                    run_id=f"readiness_probe__{suite_id}__{condition}",
                    suite_id=suite_id,
                    split="dev",
                    questions=smoke_qs,
                    rag_pipeline=pipe,
                    condition=cond_typed,
                    max_k=max(eval_cfg.execution.retrieval_ks),
                )
                metrics = summary.get("retrieval_metrics", {})
                has_metrics = bool(metrics) or summary.get("answerable_evaluated", 0) == 0
                ok = summary.get("question_count") == len(smoke_qs) and has_metrics
                if not ok:
                    all_passed = False
                runs_summary.append(
                    {
                        "suite_id": suite_id,
                        "condition": condition,
                        "collection_name": entry.collection_name,
                        "benchmark_status": entry.benchmark_status,
                        "question_count": summary.get("question_count"),
                        "answerable_evaluated": summary.get("answerable_evaluated"),
                        "retrieval_p50_ms": summary.get("retrieval_p50_ms"),
                        "retrieval_p95_ms": summary.get("retrieval_p95_ms"),
                        "retrieval_metrics": metrics,
                        "passed": ok,
                    }
                )

    zero_llm = forbidden_llm.calls == 0
    return {
        "passed": all_passed and zero_llm and len(runs_summary) == 6,
        "sample_per_suite": sample_per_suite,
        "llm_calls": forbidden_llm.calls,
        "judge_calls": 0,
        "cost_usd": 0.0,
        "runs": runs_summary,
    }


def build_baseline_execution_matrix(
    root: Path,
    eval_cfg: EvalConfig,
    retrieval_probe: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Construct the bounded TASK-BASE-02 execution matrix with call budgets, latencies, and policies."""
    suites_matrix: list[dict[str, Any]] = []
    total_rep_dev = 0
    total_full_dev = 0
    conditions_count = len(eval_cfg.conditions)

    for suite_id, s_cfg in eval_cfg.suites.items():
        dev_qs = load_suite_questions(s_cfg, "dev", repo_root=root)
        val_qs = load_suite_questions(s_cfg, "validation", repo_root=root)
        rep_qs = sample_representative_dev(
            dev_qs, s_cfg.representative_dev_sample_size, seed=eval_cfg.execution.seed
        )
        benchmark_status = (
            "provisional_pending_human_review"
            if suite_id == "redbooks_eval_v1"
            else "official_approved"
        )
        total_rep_dev += len(rep_qs)
        total_full_dev += len(dev_qs)
        suites_matrix.append(
            {
                "suite_id": suite_id,
                "knowledge_corpus_id": s_cfg.knowledge_corpus_id,
                "benchmark_status": benchmark_status,
                "dev_total_questions": len(dev_qs),
                "validation_total_questions": len(val_qs),
                "held_out_locked": True,
                "representative_dev_sample_size": len(rep_qs),
                "representative_dev_answerable": sum(1 for q in rep_qs if not q.is_unanswerable),
                "representative_dev_unanswerable": sum(1 for q in rep_qs if q.is_unanswerable),
                "e2e_generator_calls_4_conditions": len(rep_qs) * conditions_count,
                "judge_calls_4_conditions_max": len(rep_qs) * conditions_count,
                "ragas_calls_max_per_condition": min(len(rep_qs), eval_cfg.ragas.max_sample_size),
            }
        )

    p95_values = [
        float(r["retrieval_p95_ms"])
        for r in (retrieval_probe or {}).get("runs", [])
        if r.get("retrieval_p95_ms") is not None
    ]
    est_retrieval_ms_per_q = max(p95_values) if p95_values else 150.0
    rep_gen_calls = total_rep_dev * conditions_count
    gen_pacing_s = max(float(eval_cfg.execution.rate_limit_min_interval_s), MEASURED_GEN_LATENCY_S)
    cold_gen_min = round((rep_gen_calls * gen_pacing_s) / 60.0, 2)
    cold_judge_min = round((rep_gen_calls * MEASURED_JUDGE_LATENCY_S) / 60.0, 2)

    return {
        "target_task": "TASK-BASE-02",
        "conditions": list(eval_cfg.conditions),
        "total_full_dev_questions": total_full_dev,
        "total_representative_dev_questions": total_rep_dev,
        "suites": suites_matrix,
        "phases": {
            "phase_a_retrieval_only": {
                "conditions": ["v0_naive", "v1_baseline"],
                "full_dev_queries_both_pipelines": total_full_dev * 2,
                "representative_dev_queries_both_pipelines": total_rep_dev * 2,
                "llm_calls": 0,
                "judge_calls": 0,
                "estimated_runtime_min": round(((total_full_dev * 2) * est_retrieval_ms_per_q) / 60000.0, 2),
                "cost_usd": 0.0,
            },
            "phase_b_e2e_generation": {
                "model_id": "sensenova-6.8-flash-lite",
                "benchmark_split_selection": "representative_dev_sample",
                "expected_api_calls": rep_gen_calls,
                "max_tokens": 1024,
                "temperature": 0.0,
                "cold_estimated_runtime_min": cold_gen_min,
                "warm_cache_estimated_runtime_min": 0.5,
                "cost_usd": 0.0,
            },
            "phase_c_provisional_judge_and_ragas": {
                "judge_model_id": "gemma-4-31b",
                "metric_status": "provisional_judge_derived",
                "pinned_judge_max_calls": rep_gen_calls,
                "ragas_version": eval_cfg.ragas.ragas_version_pin,
                "ragas_max_sample_size_per_condition": eval_cfg.ragas.max_sample_size,
                "cold_estimated_runtime_min": cold_judge_min,
                "cost_usd": 0.0,
            },
        },
        "cache_reuse_policy": {
            "cache_backend": "sqlite",
            "cache_path": f"{eval_cfg.execution.cache_dir}/response_cache.sqlite",
            "key_tuple": [
                "model_id",
                "prompt_sha256",
                "input_sha256",
                "temperature",
                "max_tokens",
                "extra_params_sha256",
            ],
            "resumable_per_question_jsonl_fsync": True,
            "zero_redundant_calls_on_resume": True,
        },
        "failure_handling_policy": {
            "rate_limit_min_interval_s": eval_cfg.execution.rate_limit_min_interval_s,
            "max_retries": eval_cfg.execution.max_retries,
            "retry_backoff_base_s": eval_cfg.execution.retry_backoff_base_s,
            "respect_retry_after": eval_cfg.execution.respect_retry_after,
            "silent_model_fallback_allowed": False,
            "infra_failure_separation": (
                "Rate-limit, timeout, and gateway errors are tagged distinctly "
                "(infra_rate_limit, infra_timeout, infra_gateway_error) and excluded "
                "from semantic quality averages rather than imputed as 0.0."
            ),
        },
    }


def build_benchmark_and_metric_classification() -> dict[str, Any]:
    """Explicitly separate official approved benchmarks/metrics from provisional ones."""
    return {
        "official_approved_benchmarks": [
            {
                "suite_id": "techqa_rag_eval_v1.1",
                "corpus_id": "nvidia_techqa_rag_eval_corpus",
                "splits_available_for_baseline": ["dev", "validation"],
                "status": "official_approved",
            },
            {
                "suite_id": "watsonx_docs_qa_v1.1",
                "corpus_id": "ibm_watsonx_docs_qa_corpus",
                "splits_available_for_baseline": ["dev", "validation"],
                "status": "official_approved",
            },
        ],
        "provisional_benchmarks": [
            {
                "suite_id": "redbooks_eval_v1",
                "corpus_id": "ibm_redbooks_pdfs",
                "status": "provisional_pending_independent_human_review",
                "human_reviewed_count": 0,
                "open_review_items": [
                    "RB_Q033 / RB_Q034 cross-split near-duplicate requires independent adjudication without exposing held_out content",
                    "RB_Q053 dev evidence discrepancy recorded for reviewer check",
                    "RB_Q064, RB_Q065, RB_Q066 cross_section_reasoning single-page category audit",
                ],
                "policy": "Report separately from official approved benchmarks; do not claim as human-reviewed benchmark quality.",
            }
        ],
        "official_deterministic_metrics": [
            "hit_rate@k (k=1,3,5,8)",
            "recall@k (k=1,3,5,8)",
            "mrr@k (k=1,3,5,8)",
            "ndcg@k (k=1,3,5,8)",
            "citation_precision",
            "citation_evidence_coverage",
            "invalid_citation_rate",
            "abstention_precision",
            "abstention_recall",
            "abstention_f1",
            "token_f1",
            "exact_match",
            "completion_rate",
            "product_version_accuracy",
            "retrieval_p50_ms / retrieval_p95_ms / total_latency_ms",
            "token_usage / cost_usd / peak_rss_mib",
        ],
        "provisional_judge_derived_metrics": [
            {
                "component": "PinnedLLMJudge (gemma-4-31b)",
                "status": "provisional_calibrated_against_rubric_authored_labels",
                "calibration_report": "reports/judge_calibration_gemma4_50_v1.json",
                "reporting_rule": (
                    "Report conditional agreement on n=48 scored cases alongside 48/50 "
                    "structured-output completion rate; keep correctness, faithfulness, "
                    "and abstention quality conceptually separate."
                ),
            },
            {
                "component": "Ragas 0.4.4 (faithfulness, answer_relevancy, context_precision, context_recall)",
                "status": "provisional_judge_backed_complementary_signal",
            },
            {
                "component": "Native G-Eval-style 3-criterion CoT diagnostic rubric",
                "status": "optional_diagnostic_only_not_deepeval",
                "deepeval_installed": False,
            },
        ],
        "strictly_locked_splits": {
            "split": "held_out",
            "locked_until_task": "TASK-FINAL-01",
            "allow_held_out_access": False,
        },
    }


def _validate_existing_report(existing_path: Path, live_report: dict[str, Any]) -> None:
    """Strictly read-only consistency check between durable gate report and live checks."""
    raw = existing_path.read_text(encoding="utf-8")
    existing = json.loads(raw)
    if existing.get("all_checks_passed") is not True:
        raise ValueError(f"Durable readiness report {existing_path} has all_checks_passed != True.")
    if (
        existing.get("collections_and_indexes", {}).get("total_points")
        != live_report["collections_and_indexes"]["total_points"]
    ):
        raise ValueError(
            f"Durable readiness report {existing_path} total_points disagrees with live Qdrant."
        )
    if (
        existing.get("observability_and_langfuse", {}).get("langfuse_status")
        != live_report["observability_and_langfuse"]["langfuse_status"]
    ):
        raise ValueError(
            f"Durable readiness report {existing_path} langfuse_status disagrees with live report."
        )
    if (
        existing.get("redbooks_blank_page_audit", {}).get("meaningful_evidence_lost")
        != live_report["redbooks_blank_page_audit"]["meaningful_evidence_lost"]
    ):
        raise ValueError(
            f"Durable readiness report {existing_path} Redbooks audit verdict disagrees."
        )
    if existing.get("retrieval_only_independence", {}).get("llm_calls") != 0:
        raise ValueError(
            f"Durable readiness report {existing_path} must record llm_calls == 0."
        )


def run_baseline_readiness_verification(
    *,
    repo_root: Path | None = None,
    qdrant_client: Any | None = None,
    output_path: Path | None = Path("reports/baseline_readiness_gate.json"),
    write_report: bool = False,
) -> dict[str, Any]:
    """Run all read-only readiness checks before TASK-BASE-02 (zero LLM calls, $0.00 cost)."""
    root = (repo_root or Path.cwd()).resolve()
    registry = load_collection_registry(root)
    eval_cfg = load_eval_config(root / "configs" / "eval.v1.yaml")

    client = qdrant_client
    if client is None:
        settings = get_settings()
        client = QdrantClient(url=settings.qdrant_url, timeout=30.0, check_compatibility=False)

    collections_sec = _verify_collections_and_indexes(root, client, registry)
    api_sec = _verify_api_safeguards_and_eval_isolation(root, eval_cfg)
    pins_sec = _verify_ingestion_eval_and_pins(root, eval_cfg)
    obs_sec = _verify_observability_and_langfuse(root)
    redbooks_sec = _verify_redbooks_blank_page_audit(root)
    retrieval_sec = _verify_retrieval_only_independence(root, client, registry, eval_cfg)
    exec_matrix = build_baseline_execution_matrix(root, eval_cfg, retrieval_sec)
    classification = build_benchmark_and_metric_classification()

    all_passed = all(
        (
            collections_sec["passed"],
            api_sec["passed"],
            pins_sec["passed"],
            obs_sec["passed"],
            redbooks_sec["passed"],
            retrieval_sec["passed"],
        )
    )

    report = {
        "report_version": "v1",
        "gate_name": "TASK-READY-05_baseline_readiness_gate",
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "all_checks_passed": all_passed,
        "gate_status": "ready_for_human_review" if all_passed else "failed",
        "official_baseline_execution_authorized": False,
        "cost_usd": 0.0,
        "llm_calls": retrieval_sec["llm_calls"],
        "collections_and_indexes": collections_sec,
        "api_safeguards_and_eval_isolation": api_sec,
        "ingestion_eval_and_pins": pins_sec,
        "observability_and_langfuse": obs_sec,
        "redbooks_blank_page_audit": redbooks_sec,
        "retrieval_only_independence": retrieval_sec,
        "baseline_execution_matrix": exec_matrix,
        "benchmark_and_metric_classification": classification,
    }

    if output_path is not None:
        out_abs = output_path if output_path.is_absolute() else (root / output_path)
        if write_report or not out_abs.is_file():
            out_abs.parent.mkdir(parents=True, exist_ok=True)
            tmp = out_abs.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            os.replace(tmp, out_abs)
        else:
            _validate_existing_report(out_abs, report)
    return report
