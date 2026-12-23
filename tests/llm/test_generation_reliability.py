"""Unit tests for generation reliability detection, adapter controls, and verifier."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from unittest.mock import MagicMock

import httpx
import pytest
import yaml
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI
from openai import RateLimitError

from techassist.llm.adapter import PinnedChatModel, RateLimitExhaustedError
from techassist.llm.generation_reliability import (
    AlternativeModelEvaluation,
    GenerationReliabilityReport,
    ReasoningControlProbeResult,
    ReliabilityConfigSummary,
    SampleQuestionManifest,
    detect_reasoning_leakage,
)
from techassist.llm.models import LLMPinConfig
from techassist.llm.sustainability_pilot import (
    AbstentionMetrics,
    CandidateJudgeEvaluation,
    CitationCorrectnessMetrics,
    CitationValidityMetrics,
    LexicalMetrics,
    OperationalMetrics,
    PilotQuestionResult,
    RealisticSampleItem,
    SustainabilityPilotReport,
)
from techassist.llm.verify_generation_reliability import verify_generation_reliability_report
from techassist.llm.verify_sustainability_pilot import verify_sustainability_pilot


def _make_pin(sha: str = "a" * 64, **overrides: object) -> LLMPinConfig:
    data: dict[str, object] = {
        "config_version": "v1",
        "gateway_name": "freellmapi",
        "provider_name": "freellmapi_gateway",
        "base_url": "http://127.0.0.1:3001/v1",
        "model_id": "command-a-2",
        "accepted_response_models": ["command-a-plus-05-2026"],
        "temperature": 0.0,
        "max_tokens": 1024,
        "seed": 42,
        "timeout_s": 60.0,
        "max_retries": 2,
        "allow_fallback": False,
        "cost_tier": "free",
        "verified_at": "2026-12-06T00:00:00Z",
        "feasibility_report_path": "reports/llm_feasibility.json",
        "feasibility_report_sha256": sha,
    }
    data.update(overrides)
    return LLMPinConfig.model_validate(data)


def _synthetic_summary(
    *,
    label: str,
    max_tokens: int,
    complete: int = 12,
    truncated: int = 0,
    leakage: int = 0,
    meets: bool = True,
) -> ReliabilityConfigSummary:
    return ReliabilityConfigSummary(
        config_label=label,
        model_id="command-a-2",
        response_models_observed=["command-a-plus-05-2026"],
        max_tokens=max_tokens,
        reasoning_effort=None,
        extra_body={},
        total_questions=12,
        complete_count=complete,
        truncated_count=truncated,
        empty_count=0,
        infra_failure_count=0,
        completion_rate=round(complete / 12.0, 4),
        truncation_rate=round(truncated / 12.0, 4),
        empty_rate=0.0,
        infra_failure_rate=0.0,
        reasoning_leakage_count=leakage,
        reasoning_leakage_rate=round(leakage / 12.0, 4),
        answerable_count=10,
        answerable_token_f1_mean=0.45,
        complete_only_token_f1_mean=0.45,
        answerable_valid_citation_rate=1.0,
        invalid_citation_total=0,
        abstention_evaluated_count=2,
        abstention_accuracy=1.0,
        reasoning_tokens_mean=120.0,
        reasoning_tokens_median=100.0,
        reasoning_tokens_max=300,
        visible_answer_tokens_mean=140.0,
        visible_answer_tokens_median=130.0,
        visible_answer_tokens_max=250,
        visible_content_tokens_bge_mean=110.0,
        visible_content_tokens_bge_median=105.0,
        visible_content_tokens_bge_max=200,
        latency_p50_ms=1500.0,
        latency_p95_ms=2500.0,
        latency_mean_ms=1600.0,
        total_cost_usd=0.0,
        meets_reliability_criteria=meets,
        disqualification_reasons=[] if meets else ["failed"],
    )


def _synthetic_report(
    *,
    decision_status: str = "selected_command_a_2",
    selected_max_tokens: int = 2048,
) -> GenerationReliabilityReport:
    manifest = [
        SampleQuestionManifest(
            question_id=f"q_{i}",
            suite_id="techqa_rag_eval_v1.1",
            split="dev",
            is_unanswerable=(i >= 10),
            oracle_context_count=1 if i < 10 else 0,
            context_tokens_bge=200 if i < 10 else 0,
        )
        for i in range(12)
    ]
    probes = [
        ReasoningControlProbeResult(
            probe_name="baseline_default",
            model_id="command-a-2",
            max_tokens=1024,
            accepted=True,
            http_status_or_error="200 OK",
            response_model="command-a-plus-05-2026",
            finish_reason="length",
            completion_status="truncated",
            reasoning_tokens=950,
            visible_answer_tokens=74,
            visible_content_tokens_bge=50,
            latency_ms=1200.0,
        )
    ]
    summaries = [
        _synthetic_summary(label="b1024", max_tokens=1024, complete=4, truncated=8, meets=False),
        _synthetic_summary(label="b2048", max_tokens=2048, complete=12, truncated=0, meets=True),
        _synthetic_summary(label="b4096", max_tokens=4096, complete=12, truncated=0, meets=True),
    ]
    return GenerationReliabilityReport(
        generated_at="2026-12-06T00:00:00Z",
        dataset_version="v1.1",
        eval_version="v1",
        prompt_version="grounded_qa_v1",
        prompt_sha256="b" * 64,
        baseline_model_id="command-a-2",
        gateway_name="freellmapi",
        base_url="http://127.0.0.1:3001/v1",
        sample_size=12,
        sample_manifest=manifest,
        reasoning_control_supported=False,
        reasoning_control_findings="Not supported.",
        reasoning_control_probes=probes,
        command_a_2_budget_summaries=summaries,
        decision_status=decision_status,  # type: ignore[arg-type]
        requires_human_model_decision=(decision_status != "selected_command_a_2"),
        selected_config=(
            {
                "config_version": "v1.1",
                "model_id": "command-a-2",
                "max_tokens": selected_max_tokens,
                "reasoning_effort": None,
                "extra_body": {},
            }
            if decision_status == "selected_command_a_2"
            else None
        ),
        selection_rationale="Test rationale.",
    )


def test_detect_reasoning_leakage_distinguishes_clean_and_leaked() -> None:
    assert detect_reasoning_leakage("Configure TLS 1.3 via server.xml [S1].") == []
    assert "think_tag" in detect_reasoning_leakage("<think>check S1</think>Answer [S1].")
    assert "scratchpad_prefix" in detect_reasoning_leakage(
        "We need to answer: what port is used? The excerpt [S1] states 9443."
    )
    assert "inline_cot_meta" in detect_reasoning_leakage(
        "Okay, let's carefully read the excerpts to find the setting."
    )


def test_pinned_chat_model_visible_tokens_and_reasoning_params() -> None:
    # Default config omits reasoning_effort and extra_body cleanly.
    default_pin = _make_pin()
    default_wrapper = PinnedChatModel(config=default_pin, api_key="dummy-key")
    lc_default = default_wrapper.as_langchain_model()
    assert lc_default.reasoning_effort is None
    assert not lc_default.extra_body

    # Explicit reasoning controls are forwarded to ChatOpenAI when set.
    ctrl_pin = _make_pin(reasoning_effort="low", extra_body={"thinking": {"type": "disabled"}})
    ctrl_wrapper = PinnedChatModel(config=ctrl_pin, api_key="dummy-key")
    lc_ctrl = ctrl_wrapper.as_langchain_model()
    assert lc_ctrl.reasoning_effort == "low"
    assert lc_ctrl.extra_body == {"thinking": {"type": "disabled"}}

    # visible_answer_tokens = max(0, completion_tokens - reasoning_tokens)
    mock_client = MagicMock(spec=ChatOpenAI)
    mock_client.invoke.return_value = AIMessage(
        content="Port 9443 is enabled [S1].",
        response_metadata={
            "model_name": "command-a-plus-05-2026",
            "finish_reason": "stop",
            "token_usage": {
                "prompt_tokens": 100,
                "completion_tokens": 150,
                "total_tokens": 250,
                "completion_tokens_details": {"reasoning_tokens": 110},
            },
        },
    )
    wrapper = PinnedChatModel(config=default_pin, api_key="dummy-key", client=mock_client)
    _, rec = wrapper.invoke([HumanMessage(content="test")])
    assert rec.reasoning_tokens == 110
    assert rec.visible_answer_tokens == 40
    assert rec.completion_status == "complete"

    # When reasoning_tokens is omitted (unknown), visible_answer_tokens MUST remain None.
    mock_client.invoke.return_value = AIMessage(
        content="Port 9443 is enabled [S1].",
        response_metadata={
            "model_name": "command-a-plus-05-2026",
            "finish_reason": "stop",
            "token_usage": {
                "prompt_tokens": 100,
                "completion_tokens": 350,
                "total_tokens": 450,
            },
        },
    )
    _, rec_unknown_r = wrapper.invoke([HumanMessage(content="test")])
    assert rec_unknown_r.reasoning_tokens is None
    assert rec_unknown_r.visible_answer_tokens is None


def test_verify_generation_reliability_branch_1_and_failures(tmp_path: Path) -> None:
    rep_path = tmp_path / "reports" / "generation_reliability_v1.json"
    rep_path.parent.mkdir(parents=True, exist_ok=True)
    report = _synthetic_report(decision_status="selected_command_a_2", selected_max_tokens=2048)
    rep_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
    rep_sha = hashlib.sha256(rep_path.read_bytes()).hexdigest()

    (tmp_path / "configs").mkdir(parents=True, exist_ok=True)
    pin = _make_pin(
        config_version="v1.1",
        max_tokens=2048,
        generation_reliability_report_path="reports/generation_reliability_v1.json",
        generation_reliability_report_sha256=rep_sha,
    )
    (tmp_path / "configs" / "llm_pin.yaml").write_text(
        yaml.safe_dump(pin.model_dump(exclude_none=True), sort_keys=False), encoding="utf-8"
    )
    for pid, fname, mode, strat in (
        ("v0_naive", "v0_naive.yaml", "dense", "fixed_token"),
        ("v1_baseline", "v1_baseline.yaml", "hybrid_rrf", "boundary_aware"),
    ):
        cfg = {
            "config_version": "v1.1",
            "pipeline_id": pid,
            "frozen": True,
            "dataset_version": "v1.1",
            "ingestion_config": "configs/ingestion.v1.yaml",
            "ingestion_profile": pid,
            "llm_pin_config": "configs/llm_pin.yaml",
            "prompt_version": "grounded_qa_v1",
            "embedding": {
                "model_name": "BAAI/bge-small-en-v1.5",
                "dimension": 384,
                "distance": "cosine",
                "max_input_tokens": 512,
                "special_tokens_overhead": 2,
                "cache_dir": ".cache/embeddings",
            },
            "chunking": {
                "strategy": strat,
                "chunk_size_tokens": 448,
                "chunk_overlap_tokens": 64,
                "hard_max_tokens": 512,
                "preserve_boundaries": (pid == "v1_baseline"),
            },
            "retrieval": {
                "mode": mode,
                "top_k": 8,
                "prefetch_limit": 8,
                "dense_vector_name": "dense",
                "sparse_enabled": (pid == "v1_baseline"),
                "sparse_model_name": "Qdrant/bm25" if pid == "v1_baseline" else None,
                "sparse_vector_name": "sparse" if pid == "v1_baseline" else None,
                "fusion": "rrf" if pid == "v1_baseline" else "none",
            },
            "generation": {"max_context_tokens": 3000, "cite_format": "bracket_source_id"},
            "qdrant": {
                "url": "http://localhost:6333",
                "collection_prefix": "techassist",
                "upsert_batch_size": 64,
                "checkpoint_root": ".cache/indexing",
            },
        }
        (tmp_path / "configs" / fname).write_text(
            yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8"
        )

    assert verify_generation_reliability_report(rep_path, repo_root=tmp_path) == []

    # Missing required budget -> caught
    bad_rep = report.model_copy(
        update={"command_a_2_budget_summaries": report.command_a_2_budget_summaries[:2]}
    )
    rep_path.write_text(bad_rep.model_dump_json(indent=2), encoding="utf-8")
    errs = verify_generation_reliability_report(rep_path, repo_root=tmp_path)
    assert any("4096" in e for e in errs)

    # Secret leak -> caught
    leaked_text = report.model_dump_json(indent=2) + "\n# Bearer secret-token-value\n"
    rep_path.write_text(leaked_text, encoding="utf-8")
    errs2 = verify_generation_reliability_report(rep_path, repo_root=tmp_path)
    assert any("Bearer" in e for e in errs2)


def test_verify_generation_reliability_branch_2_requires_alternatives(tmp_path: Path) -> None:
    rep_path = tmp_path / "reports" / "generation_reliability_v1.json"
    rep_path.parent.mkdir(parents=True, exist_ok=True)
    report = _synthetic_report(
        decision_status="command_a_2_unsuitable_requires_human_decision"
    ).model_copy(
        update={
            "alternative_model_evaluations": [
                AlternativeModelEvaluation(
                    model_id="gemma-4-31b",
                    differs_from_judge_model=True,
                    judge_model_id="sensenova-6.8-flash-lite",
                    note="Clean free candidate.",
                    summary=_synthetic_summary(label="alt_gemma_1024", max_tokens=1024),
                )
            ]
        }
    )
    rep_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
    assert verify_generation_reliability_report(rep_path, repo_root=tmp_path) == []

    # Without alternative evaluations -> rejected
    empty_alt = report.model_copy(update={"alternative_model_evaluations": []})
    rep_path.write_text(empty_alt.model_dump_json(indent=2), encoding="utf-8")
    errs = verify_generation_reliability_report(rep_path, repo_root=tmp_path)
    assert any("alternative_model_evaluations" in e for e in errs)


def test_real_generation_reliability_report_passes_verifier() -> None:
    repo_root = Path(__file__).resolve().parent.parent.parent
    rep_path = repo_root / "reports" / "generation_reliability_v1.json"
    assert rep_path.is_file(), "reports/generation_reliability_v1.json must exist"
    errors = verify_generation_reliability_report(rep_path, repo_root=repo_root)
    assert errors == [], f"Real generation reliability report failed verification: {errors}"


def test_pinned_chat_model_retry_after_recovery_and_fail_fast() -> None:
    pin = _make_pin(max_retries=2)
    req = httpx.Request("POST", "http://127.0.0.1:3001/v1/chat/completions")

    # Case 1: Short Retry-After (3s <= max_retry_after_s=75s) -> waits 3.0s and records telemetry.
    resp_short = httpx.Response(429, headers={"retry-after": "3", "x-ratelimit-remaining": "0"}, request=req)
    exc_short = RateLimitError("rpm limit", response=resp_short, body=None)
    mock_client = MagicMock(spec=ChatOpenAI)
    mock_client.invoke.side_effect = [
        exc_short,
        AIMessage(
            content="Recovered cleanly [S1].",
            response_metadata={"model_name": "command-a-plus-05-2026", "finish_reason": "stop"},
            usage_metadata={"input_tokens": 10, "output_tokens": 5, "total_tokens": 15},
        ),
    ]
    sleeps: list[float] = []
    wrapper = PinnedChatModel(
        config=pin, api_key="dummy-key", sleep_fn=sleeps.append, client=mock_client, max_retry_after_s=75.0
    )
    _, rec = wrapper.invoke([HumanMessage(content="test")])
    assert sleeps == [3.0]
    assert rec.rate_limit_hits == 1
    assert rec.rate_limit_wait_s == 3.0
    assert rec.rate_limit_headers.get("retry-after") == "3"

    # Case 2: Long Retry-After (70452s > max_retry_after_s=75s) -> aborts immediately with 0 sleeps.
    resp_long = httpx.Response(429, headers={"retry-after": "70452"}, request=req)
    exc_long = RateLimitError("key_quota", response=resp_long, body=None)
    mock_client2 = MagicMock(spec=ChatOpenAI)
    mock_client2.invoke.side_effect = [exc_long]
    sleeps2: list[float] = []
    wrapper2 = PinnedChatModel(
        config=pin, api_key="dummy-key", sleep_fn=sleeps2.append, client=mock_client2, max_retry_after_s=75.0
    )
    with pytest.raises(RateLimitExhaustedError, match="RateLimitError"):
        wrapper2.invoke([HumanMessage(content="test")])
    assert sleeps2 == []
    assert mock_client2.invoke.call_count == 1


def test_verify_sustainability_pilot_synthetic_checks(tmp_path: Path) -> None:
    (tmp_path / "reports").mkdir(parents=True, exist_ok=True)
    (tmp_path / "configs").mkdir(parents=True, exist_ok=True)
    for hist in ("reports/generation_reliability_v1.json", "reports/judge_calibration_v1.json"):
        (tmp_path / hist).write_text("{}", encoding="utf-8")

    manifest_items = [
        RealisticSampleItem(
            question_id=f"q_{i}",
            suite_id="techqa_rag_eval_v1.1",
            split="dev",
            is_unanswerable=(i >= 40),
            reference_doc_ids=[] if i >= 40 else [f"doc_{i}"],
            context_chunk_count=5,
            context_tokens_bge=800,
            gold_chunk_ranks=[] if i >= 40 else [2],
        )
        for i in range(50)
    ]
    req_rows = [
        PilotQuestionResult(
            question_id=f"q_{i}",
            suite_id="techqa_rag_eval_v1.1",
            split="dev",
            is_unanswerable=(i >= 40),
            model_id="sensenova-6.8-flash-lite",
            response_model="sensenova/sensenova-6.8-flash-lite",
            context_chunk_count=5,
            context_tokens_bge=800,
            gold_chunk_ranks=[] if i >= 40 else [2],
            finish_reason="stop",
            completion_status="complete",
            valid_citation_count=0 if i >= 40 else 1,
            cost_usd=0.0,
            latency_ms=2000.0,
        )
        for i in range(50)
    ]
    pilot_rep = SustainabilityPilotReport(
        generated_at="2026-12-06T00:00:00Z",
        dataset_version="v1.1",
        eval_version="v1.1",
        prompt_version="grounded_qa_v1",
        prompt_sha256="c" * 64,
        sample_size=50,
        sample_breakdown={"watsonx_docs_qa_v1.1": 18, "techqa_rag_eval_v1.1": 32},
        sample_manifest=manifest_items,
        operational_metrics=OperationalMetrics(
            model_id="sensenova-6.8-flash-lite",
            max_tokens=1024,
            total_requests=50,
            complete_count=50,
            truncated_count=0,
            empty_count=0,
            infra_failure_count=0,
            completion_rate=1.0,
            truncation_rate=0.0,
            empty_rate=0.0,
            infra_failure_rate=0.0,
            rate_limit_429_hits_total=0,
            requests_hitting_429_count=0,
            total_recovery_wait_s=0.0,
            max_recovery_wait_s=0.0,
            reasoning_leakage_count=0,
            reasoning_leakage_rate=0.0,
            visible_content_tokens_bge_mean=80.0,
            visible_content_tokens_bge_max=150,
            total_wall_time_s=100.0,
            total_cost_usd=0.0,
        ),
        lexical_metrics=LexicalMetrics(answerable_evaluated_count=40, lexical_token_f1_mean=0.5),
        citation_validity_metrics=CitationValidityMetrics(
            answerable_evaluated_count=40,
            answerable_with_valid_citation_rate=1.0,
            answerable_valid_citations=40,
            unanswerable_explanatory_citations=0,
            total_valid_citations=40,
            total_invalid_citation_refs=0,
            citation_syntax_validity_rate=1.0,
        ),
        citation_correctness_metrics=CitationCorrectnessMetrics(
            answerable_with_gold_docs_count=40,
            answerable_with_citations_count=40,
            answerable_total_citations=40,
            answerable_gold_citations=40,
            citation_doc_precision_mean=1.0,
            citation_doc_precision_macro=1.0,
            citation_doc_precision_micro=1.0,
            citation_doc_precision_micro_all_valid=1.0,
            gold_doc_cited_rate=1.0,
            distractor_citation_count=0,
        ),
        abstention_metrics=AbstentionMetrics(
            evaluated_count=50, tp=10, fp=0, fn=0, tn=40, precision=1.0, recall=1.0, f1=1.0, accuracy=1.0
        ),
        candidate_judge_evaluation=CandidateJudgeEvaluation(
            candidate_model_id="gemma-4-31b",
            differs_from_generator_model=True,
            max_tokens=2048,
            calibration_report_path="reports/judge_calibration_gemma4_smoke_v1.json",
            total_cases=6,
            json_parse_success_count=6,
            json_parse_success_rate=1.0,
            calibration_matched_count=6,
            calibration_agreement_rate=1.0,
            infra_errors=0,
            truncation_count=0,
            rate_limit_hits=0,
            recovery_wait_s=0.0,
            cost_usd=0.0,
            provisional_judge_suitable=True,
        ),
        pilot_passed=False,
        per_request_results=req_rows,
    )
    rep_path = tmp_path / "reports" / "sustainability_pilot_sensenova_v1.json"
    rep_path.write_text(pilot_rep.model_dump_json(indent=2), encoding="utf-8")
    assert verify_sustainability_pilot(rep_path, repo_root=tmp_path) == []

    # Non-dev split in per_request_results -> rejected at Pydantic schema or split guard
    bad_rows = [req_rows[0].model_copy(update={"split": "held_out"}), *req_rows[1:]]
    bad_rep = pilot_rep.model_copy(update={"per_request_results": bad_rows})
    rep_path.write_text(bad_rep.model_dump_json(indent=2), encoding="utf-8")
    errs = verify_sustainability_pilot(rep_path, repo_root=tmp_path)
    assert any(
        "split isolation violation" in e or "Invalid SustainabilityPilotReport schema" in e
        for e in errs
    )

    # Single-chunk context -> rejected by realistic multi-chunk check
    single_ctx = [req_rows[0].model_copy(update={"context_chunk_count": 1}), *req_rows[1:]]
    bad_rep2 = pilot_rep.model_copy(update={"per_request_results": single_ctx})
    rep_path.write_text(bad_rep2.model_dump_json(indent=2), encoding="utf-8")
    errs2 = verify_sustainability_pilot(rep_path, repo_root=tmp_path)
    assert any("multi-chunk RAG contexts" in e for e in errs2)


def test_real_sustainability_pilot_and_refreeze_pass_verifier() -> None:
    repo_root = Path(__file__).resolve().parent.parent.parent
    rep_path = repo_root / "reports" / "sustainability_pilot_sensenova_v1.json"
    man_path = repo_root / "reports" / "config_refreeze_manifest_v1.1.json"
    assert rep_path.is_file(), "reports/sustainability_pilot_sensenova_v1.json must exist"
    assert man_path.is_file(), "reports/config_refreeze_manifest_v1.1.json must exist"
    errors = verify_sustainability_pilot(rep_path, man_path, repo_root=repo_root)
    assert errors == [], f"Sustainability pilot verification failed: {errors}"
    assert json.loads(man_path.read_text(encoding="utf-8"))["manifest_version"] == "v1.1"
