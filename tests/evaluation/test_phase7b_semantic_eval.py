"""Offline unit tests for Phase 7B minimum reliable semantic evaluation."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pandas as pd

from techassist.evaluation.judge_v2 import GeminiDecisionsJudgeV2
from techassist.evaluation.models import EvalQuestion
from techassist.evaluation.phase7b_semantic_eval import (
    _aggregate_condition_suite_group,
    compute_production_economics,
)
from techassist.evaluation.ragas_adapter import run_ragas_evaluation


class _FakeDecisionClient:
    """Deterministic in-memory mock for GeminiDecisionsClient."""

    def __init__(self, *, raw_citation_score: float = 1.0) -> None:
        self.raw_citation_score = raw_citation_score
        self.model_id = "gemini-decision-1"
        self.cache = None
        self.calls: list[dict[str, Any]] = []

    def decide(
        self,
        *,
        input_text: str,
        questions: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        self.calls.append({"input_text": input_text, "questions": questions})
        answers: dict[str, dict[str, Any]] = {}
        for dim, q in questions.items():
            if q.get("type") == "choice" or dim == "abstention":
                answers[dim] = {"choice": "appropriate_answer"}
            else:
                sc = self.raw_citation_score if dim == "citation_support" else 1.0
                n_levels = 5 if dim == "correctness" else 4
                answers[dim] = {
                    "probabilities": [1.0 - sc] + [0.0] * (n_levels - 2) + [sc],
                }
        return {
            "answers": answers,
            "latency_ms": 12.5,
            "input_tokens": 350,
            "output_tokens": 0,
            "from_cache": False,
            "cost_usd": 0.0,
        }


def test_judge_v2_1_scores_rag_triad_and_separates_raw_vs_combined_citations() -> None:
    """Verify v2.1 rubric adds context_relevance and preserves raw vs deterministic+LLM citation scores."""
    client = _FakeDecisionClient(raw_citation_score=1.0)
    judge = GeminiDecisionsJudgeV2(
        client=client,
        rubrics_path=Path("configs/judge_rubrics.v2.1.yaml"),
    )

    # Answer cites [S9], which is NOT present in context ([S1] only).
    res = judge.evaluate(
        question="How do I restart the node?",
        is_unanswerable=False,
        reference_answer="Run restartNode.sh.",
        context="[S1] Use restartNode.sh to restart the node.",
        candidate_answer="Run restartNode.sh [S9].",
    )

    assert res.eval_status == "ok"
    assert res.rubric_version == "v2.1"
    assert res.context_relevance == 1.0
    assert res.faithfulness == 1.0
    assert res.relevance == 1.0
    assert res.correctness == 1.0
    assert res.technical_completeness == 1.0

    # Raw judge gave 1.0 / pass, while deterministic+LLM combined forces 0.0 / fail.
    assert res.raw_citation_support == 1.0
    assert res.raw_verdicts["citation_support"] is True
    assert res.citation_support == 0.0
    assert res.verdicts["citation_support"] is False
    assert res.deterministic_citation_valid is False
    assert res.invalid_cited_ids == ["S9"]


def test_ragas_adapter_maps_v044_columns_and_flags_all_nan_as_infra_error(monkeypatch: Any) -> None:
    """Verify Ragas 0.4.4 column alias mapping and explicit infra_error on all-NaN outputs."""
    import techassist.evaluation.ragas_adapter as ra

    monkeypatch.setattr(ra, "LangchainLLMWrapper", lambda x: x)
    monkeypatch.setattr(ra, "LangchainEmbeddingsWrapper", lambda x: x)
    monkeypatch.setattr(ra, "_build_ragas_metrics", lambda names: names)

    # Case 1: valid Ragas 0.4.4 column names
    valid_df = pd.DataFrame(
        [
            {
                "faithfulness": 0.8,
                "response_relevancy": 0.9,
                "llm_context_precision_with_reference": 0.75,
                "llm_context_recall": 1.0,
            },
            {
                "faithfulness": float("nan"),
                "response_relevancy": 0.7,
                "llm_context_precision_with_reference": 0.5,
                "llm_context_recall": 0.5,
            },
        ]
    )
    monkeypatch.setattr(ra, "evaluate", lambda **kwargs: SimpleNamespace(to_pandas=lambda: valid_df))
    out_ok = run_ragas_evaluation(
        [
            {"user_input": "q1", "retrieved_contexts": ["c1"], "response": "a1", "reference": "r1"},
            {"user_input": "q2", "retrieved_contexts": ["c2"], "response": "a2", "reference": "r2"},
        ],
        langchain_llm=object(),
        embeddings=object(),
    )
    assert out_ok["status"] == "ok"
    assert out_ok["scores"]["faithfulness"] == 0.8
    assert out_ok["scores"]["answer_relevancy"] == 0.8
    assert out_ok["scores"]["context_precision"] == 0.625
    assert out_ok["scores"]["context_recall"] == 0.75
    assert out_ok["valid_counts"]["faithfulness"] == 1
    assert out_ok["nan_failed_counts"]["faithfulness"] == 1
    assert out_ok["completion_rates"]["faithfulness"] == 0.5

    # Case 2: all-NaN dataframe must return infra_error, never ok
    nan_df = pd.DataFrame(
        [
            {
                "faithfulness": float("nan"),
                "response_relevancy": float("nan"),
                "llm_context_precision_with_reference": float("nan"),
                "llm_context_recall": float("nan"),
            }
        ]
    )
    monkeypatch.setattr(ra, "evaluate", lambda **kwargs: SimpleNamespace(to_pandas=lambda: nan_df))
    out_err = run_ragas_evaluation(
        [{"user_input": "q1", "retrieved_contexts": ["c1"], "response": "a1", "reference": "r1"}],
        langchain_llm=object(),
        embeddings=object(),
    )
    assert out_err["status"] == "infra_error"
    assert out_err["reason"] == "all_metrics_nan_or_blocked_provider_limit"
    assert all(v is None for v in out_err["scores"].values())


def test_aggregate_excludes_unscorable_and_provider_failures_from_means() -> None:
    """Verify unscorable, blocked_provider_limit, and infra_error rows are never coerced to 0.0."""
    q_map = {
        ("techqa_dev", "Q1"): EvalQuestion(
            question_id="Q1",
            suite_id="techqa_dev",
            corpus="techqa",
            split="dev",
            question="Q1?",
            reference_answer="A1",
            reference_doc_ids=("D1",),
            is_unanswerable=False,
        ),
        ("techqa_dev", "Q2"): EvalQuestion(
            question_id="Q2",
            suite_id="techqa_dev",
            corpus="techqa",
            split="dev",
            question="Q2?",
            reference_answer="A2",
            reference_doc_ids=("D2",),
            is_unanswerable=False,
        ),
        ("techqa_dev", "Q3"): EvalQuestion(
            question_id="Q3",
            suite_id="techqa_dev",
            corpus="techqa",
            split="dev",
            question="Q3?",
            reference_answer="A3",
            reference_doc_ids=("D3",),
            is_unanswerable=False,
        ),
        ("techqa_dev", "Q4"): EvalQuestion(
            question_id="Q4",
            suite_id="techqa_dev",
            corpus="techqa",
            split="dev",
            question="Q4?",
            reference_answer="A4",
            reference_doc_ids=("D4",),
            is_unanswerable=False,
        ),
    }
    rows = [
        {"suite_id": "techqa_dev", "question_id": "Q1", "completion_status": "complete", "retrieved_doc_ids": ["D1"], "token_f1": 0.9, "abstained": False},
        {"suite_id": "techqa_dev", "question_id": "Q2", "completion_status": "complete", "retrieved_doc_ids": ["D2"], "token_f1": 0.5, "abstained": False},
        {"suite_id": "techqa_dev", "question_id": "Q3", "completion_status": "blocked_provider_limit", "retrieved_doc_ids": ["D3"], "token_f1": 0.0, "abstained": False},
        {"suite_id": "techqa_dev", "question_id": "Q4", "completion_status": "infra_error", "retrieved_doc_ids": ["D4"], "token_f1": 0.0, "abstained": False},
    ]
    judge_map = {
        ("v2_candidate", "techqa_dev", "Q1"): {
            "eval_status": "ok",
            "context_relevance": 1.0,
            "faithfulness": 0.8,
            "relevance": 0.9,
            "correctness": 0.8,
            "technical_completeness": 0.7,
            "raw_citation_support": 1.0,
            "citation_support": 1.0,
        },
        ("v2_candidate", "techqa_dev", "Q2"): {"eval_status": "unscorable"},
        ("v2_candidate", "techqa_dev", "Q3"): {"eval_status": "blocked_provider_limit"},
        ("v2_candidate", "techqa_dev", "Q4"): {"eval_status": "infra_error"},
    }
    agg = _aggregate_condition_suite_group(
        rows=rows,
        judge_map=judge_map,
        q_map=q_map,
        cond="v2_candidate",
        suites=("techqa_dev",),
    )
    assert agg["judge_scorable_ok"] == 1
    assert agg["unscorable_count"] == 1
    assert agg["blocked_provider_limit_count"] == 1
    assert agg["infra_error_count"] == 1
    # Mean must be computed over the 1 ok row only, NOT diluted by 0.0 from the 3 failed/unscorable rows
    assert agg["rag_triad"]["context_relevance"] == 1.0
    assert agg["rag_triad"]["groundedness_faithfulness"] == 0.8
    assert agg["separate_semantic_metrics"]["correctness"] == 0.8


def test_compute_production_economics_separates_sync_online_from_async_offline() -> None:
    """Verify production economics separates synchronous user-facing generation from offline judge."""
    records_by_cond = {
        "v2_candidate": [
            {
                "completion_status": "complete",
                "prompt_tokens": 1000,
                "completion_tokens": 200,
                "retry_count": 1,
                "generation_latency_ms": 1200.0,
            },
            {
                "completion_status": "complete",
                "prompt_tokens": 2000,
                "completion_tokens": 400,
                "retry_count": 0,
                "generation_latency_ms": 1800.0,
            },
            {
                "completion_status": "infra_error",
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "retry_count": 3,
                "generation_latency_ms": 0.0,
            },
        ]
    }
    judge_rows = [
        {"eval_status": "ok", "input_tokens": 1500, "latency_ms": 400.0},
        {"eval_status": "ok", "input_tokens": 2500, "latency_ms": 600.0},
        {"eval_status": "unscorable", "input_tokens": 0, "latency_ms": 0.0},
    ]

    econ = compute_production_economics(records_by_cond=records_by_cond, judge_rows=judge_rows)
    assert econ["actual_experimental_cost_usd"] == 0.0
    sync_gen = econ["synchronous_online_generation_v2"]
    async_judge = econ["asynchronous_offline_judge_evaluation"]
    assert sync_gen["execution_path"] == "synchronous_user_facing"
    assert sync_gen["completed_calls"] == 2
    assert sync_gen["retry_count"] == 1
    assert sync_gen["mean_prompt_tokens"] == 1500.0
    assert sync_gen["mean_completion_tokens"] == 300.0
    assert sync_gen["est_paid_prod_usd_per_answer_ref_tier"] > 0.0

    assert async_judge["execution_path"] == "asynchronous_offline_batch_only"
    assert async_judge["completed_calls"] == 2
    assert async_judge["mean_input_tokens_live_calls"] == 2000.0
    assert async_judge["est_paid_prod_usd_per_answer_ref_tier"] > 0.0
