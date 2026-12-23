"""Tests for resumable evaluation runner, 6-tuple caching, judge, Ragas, and frozen config."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from langchain_core.messages import AIMessage
from openai import RateLimitError

from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.evaluation.cache import EvalResponseCache
from techassist.evaluation.judge import PinnedLLMJudge
from techassist.evaluation.models import EvalQuestion
from techassist.evaluation.ragas_adapter import run_ragas_evaluation
from techassist.evaluation.redbooks_suite import verify_redbooks_suite
from techassist.evaluation.runner import ResumableEvalRunner
from techassist.evaluation.verify_eval_config import load_eval_config, verify_eval_config
from techassist.llm.models import LLMCallRecord, LLMPinConfig
from techassist.rag.pipeline import load_llm_pin_config


def _dummy_pin(model_id: str = "command-a-2") -> LLMPinConfig:
    return LLMPinConfig(
        config_version="v1",
        gateway_name="freellmapi",
        provider_name="freellmapi_gateway",
        base_url="http://127.0.0.1:3001/v1",
        model_id=model_id,
        accepted_response_models=[model_id, "command-a-plus-05-2026"],
        temperature=0.0,
        max_tokens=1024,
        seed=42,
        timeout_s=60.0,
        max_retries=2,
        allow_fallback=False,
        cost_tier="free",
        verified_at="2026-12-05T16:31:18Z",
        feasibility_report_path="reports/llm_feasibility.json",
        feasibility_report_sha256="0" * 64,
    )


class _ScriptedChat:
    def __init__(self, script: list[object], model_id: str = "command-a-2") -> None:
        self.config = _dummy_pin(model_id)
        self._script = list(script)
        self.calls = 0

    def as_langchain_model(self) -> object:
        return self

    def invoke(self, messages: list[object]) -> tuple[AIMessage, LLMCallRecord]:
        self.calls += 1
        nxt = self._script.pop(0)
        if isinstance(nxt, Exception):
            raise nxt
        content, finish_reason, reasoning_tokens = nxt  # type: ignore[misc]
        msg = AIMessage(
            content=content,
            response_metadata={
                "model_name": "command-a-plus-05-2026",
                "finish_reason": finish_reason,
                "token_usage": {
                    "prompt_tokens": 25,
                    "completion_tokens": 30,
                    "total_tokens": 55,
                    "completion_tokens_details": {"reasoning_tokens": reasoning_tokens},
                },
            },
        )
        rec = LLMCallRecord(
            gateway_name="freellmapi",
            base_url="http://127.0.0.1:3001/v1",
            provider_name="freellmapi_gateway",
            requested_model=self.config.model_id,
            response_model="command-a-plus-05-2026",
            model_pin_verified=True,
            temperature=0.0,
            max_tokens=1024,
            prompt_tokens=25,
            completion_tokens=30,
            total_tokens=55,
            latency_ms=42.0,
            cost_usd=0.0,
            status="ok",
        )
        return msg, rec


def _make_rate_limit_error(retry_after: str = "1.5") -> RateLimitError:
    req = httpx.Request("POST", "http://127.0.0.1:3001/v1/chat/completions")
    resp = httpx.Response(429, headers={"Retry-After": retry_after}, request=req)
    return RateLimitError("rate limited", response=resp, body=None)


def test_resumable_runner_retry_after_truncation_cache_and_failure_separation(
    tmp_path: Path,
) -> None:
    cfg = load_eval_config(Path("configs/eval.v1.yaml"))
    cfg.execution.cache_dir = str(tmp_path / "eval_cache")
    cfg.execution.runs_dir = str(tmp_path / "eval_runs")
    cfg.execution.rate_limit_min_interval_s = 0.0
    cfg.ragas.enabled = False

    sleeps: list[float] = []
    cache = EvalResponseCache(tmp_path / "eval_cache" / "response_cache.sqlite")
    runner = ResumableEvalRunner(
        cfg,
        cache=cache,
        tokenizer=EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512),
        sleep_fn=lambda s: sleeps.append(s),
        repo_root=tmp_path,
    )

    questions = [
        EvalQuestion(
            question_id="Q1",
            suite_id="redbooks_eval_v1",
            split="dev",
            question="Which DB2 isolation level maps to EJB Serializable?",
            reference_answer="Repeatable Read",
            is_unanswerable=False,
            reference_doc_ids=["db2.pdf"],
            reference_evidence_ids=["db2.pdf#page=108"],
            reference_pages=[("db2.pdf", 108)],
            oracle_contexts=["Table 2-1: EJB Serializable corresponds to DB2 Repeatable Read."],
        ),
        EvalQuestion(
            question_id="Q2",
            suite_id="redbooks_eval_v1",
            split="dev",
            question="How are expired certificates handled?",
            reference_answer="Disabled crypto objects also disable referencing objects.",
            is_unanswerable=False,
            reference_doc_ids=["dp.pdf"],
            reference_evidence_ids=["dp.pdf#page=150"],
            reference_pages=[("dp.pdf", 150)],
            oracle_contexts=["Any other crypto objects referencing it are disabled."],
        ),
        EvalQuestion(
            question_id="Q3",
            suite_id="redbooks_eval_v1",
            split="dev",
            question="What Kubernetes GPU driver does DataPower require?",
            reference_answer="INSUFFICIENT_EVIDENCE",
            is_unanswerable=True,
            oracle_contexts=["Standby Control uses VIP failover."],
        ),
    ]

    # Q1: hits 429 with Retry-After=1.5 once, then completes cleanly.
    # Then fail_after_questions=1 simulates crash before Q2.
    chat1 = _ScriptedChat([
        _make_rate_limit_error("1.5"),
        ("Repeatable Read [S1].", "stop", 5),
    ])
    with pytest.raises(RuntimeError, match="Simulated interruption"):
        runner.run_generation_eval(
            run_id="oracle_run",
            suite_id="redbooks_eval_v1",
            split="dev",
            questions=questions,
            condition="oracle_context",
            chat_model=chat1,
            fail_after_questions=1,
        )
    assert 1.5 in sleeps
    assert chat1.calls == 2

    # Resume same run_id: Q1 is skipped from JSONL;
    # Q2 returns finish_reason="length" (MUST be marked truncated, NEVER silent pass);
    # Q3 raises persistent RateLimitError -> separated as infra_rate_limit!
    chat2 = _ScriptedChat([
        ("Partial sentence...", "length", 900),
        _make_rate_limit_error("2.0"),
        _make_rate_limit_error("2.0"),
        _make_rate_limit_error("2.0"),
        _make_rate_limit_error("2.0"),
    ])
    summary = runner.run_generation_eval(
        run_id="oracle_run",
        suite_id="redbooks_eval_v1",
        split="dev",
        questions=questions,
        condition="oracle_context",
        chat_model=chat2,
    )
    assert summary.total_questions == 3
    assert summary.completed_questions == 1
    assert summary.infra_failure_count == 1
    assert summary.infra_failures_by_category == {"infra_rate_limit": 1}
    assert summary.quality_failure_count == 1
    assert summary.quality_failures_by_category == {"quality_truncated": 1}

    # Verify a fresh run_id hits 6-tuple cache on Q1 without re-calling LLM,
    # while cache hit is excluded from latency measurements.
    chat_closed_cache = _ScriptedChat([])
    cached_summary = runner.run_generation_eval(
        run_id="oracle_run_cached",
        suite_id="redbooks_eval_v1",
        split="dev",
        questions=[questions[0]],
        condition="oracle_context",
        chat_model=chat_closed_cache,
    )
    assert chat_closed_cache.calls == 0
    assert cached_summary.cache_hits == 1
    assert cached_summary.latency_stats_ms["measured_uncached_count"] == 0


def test_retrieval_first_and_closed_book_conditions(tmp_path: Path) -> None:
    cfg = load_eval_config(Path("configs/eval.v1.yaml"))
    cfg.execution.cache_dir = str(tmp_path / "cache")
    cfg.execution.runs_dir = str(tmp_path / "runs")
    cfg.execution.rate_limit_min_interval_s = 0.0
    cfg.ragas.enabled = False

    fake_pipe = SimpleNamespace(
        cfg_sha="e" * 64,
        retrieve_only=lambda q, top_k=8: [
            SimpleNamespace(
                rank=1,
                score=0.9,
                chunk_id="dp.pdf#page=68::c0001",
                doc_id="dp.pdf",
                evidence_id="dp.pdf#page=68",
                corpus_id="ibm_redbooks_pdfs",
                dataset_version="v1.1",
                source_format="pdf",
                page=68,
                section=None,
                passage_id=None,
                headings=[],
                retrieval_mode="dense",
                pipeline_id="v0_naive",
                config_sha256="e" * 64,
                page_content="Standby Control shares a VIP.",
            )
        ],
    )
    q = EvalQuestion(
        question_id="RB_1",
        suite_id="redbooks_eval_v1",
        split="dev",
        question="What does Standby Control do?",
        reference_answer="Shares one VIP across Ethernet interfaces.",
        is_unanswerable=False,
        reference_doc_ids=["dp.pdf"],
        reference_pages=[("dp.pdf", 68)],
    )
    runner = ResumableEvalRunner(cfg, repo_root=tmp_path)
    ret_summary = runner.run_retrieval_eval(
        run_id="ret_only_1",
        suite_id="redbooks_eval_v1",
        split="dev",
        questions=[q],
        rag_pipeline=fake_pipe,
        condition="v0_naive",
    )
    assert ret_summary["retrieval_metrics"]["hit_rate@1"] == 1.0

    # Closed-book omits external context cleanly.
    cb_chat = _ScriptedChat([("It manages active/standby VIP failover.", "stop", 0)])
    cb_sum = runner.run_generation_eval(
        run_id="cb_1",
        suite_id="redbooks_eval_v1",
        split="dev",
        questions=[q],
        condition="closed_book",
        chat_model=cb_chat,
    )
    assert cb_sum.completed_questions == 1


def test_pinned_judge_and_ragas_error_isolation(tmp_path: Path) -> None:
    judge_chat = _ScriptedChat(
        [
            (
                json.dumps(
                    {
                        "correctness": 0.95,
                        "relevance": 1.0,
                        "faithfulness": 1.0,
                        "completeness": 0.9,
                        "unsupported_claim_rate": 0.0,
                        "rationale": "Fully supported and cited.",
                    }
                ),
                "stop",
                0,
            )
        ],
        model_id="sensenova-6.8-flash-lite",
    )
    judge = PinnedLLMJudge(_dummy_pin("sensenova-6.8-flash-lite"), pinned_model=judge_chat, min_interval_s=0.0)
    q = EvalQuestion(
        question_id="Q1",
        suite_id="redbooks_eval_v1",
        split="dev",
        question="Which protocol is deprecated?",
        reference_answer="RMI is deprecated.",
        is_unanswerable=False,
    )
    scores, _rec = judge.score_answer(question=q, answer="RMI is deprecated [S1].", context="[S1] RMI deprecated.")
    assert scores.correctness == 0.95

    # Verify ragas adapter fails closed into structured error dict on invalid mock backend.
    res = run_ragas_evaluation(
        [{"user_input": "Q?", "retrieved_contexts": ["C"], "response": "A", "reference": "A"}],
        langchain_llm=object(),
        embeddings=object(),
        metric_names=["faithfulness"],
    )
    assert res["status"] in {"ok", "infra_error"}


def test_real_eval_config_and_100q_redbooks_suite_verify() -> None:
    res = verify_eval_config(Path("configs/eval.v1.yaml"))
    gen_pin = load_llm_pin_config(Path("configs/llm_pin.yaml"))
    judge_pin = load_llm_pin_config(Path("configs/judge_pin.yaml"))
    assert res["status"] == "verified"
    assert res["eval_version"] == "v1.1"
    assert gen_pin.config_version == "v1.1"
    assert judge_pin.config_version == "v1.1"
    assert res["generator_model_id"] == "sensenova-6.8-flash-lite"
    assert res["generator_model_id"] == gen_pin.model_id
    assert res["judge_model_id"] == "gemma-4-31b"
    assert res["judge_model_id"] == judge_pin.model_id
    assert res["generator_model_id"] != res["judge_model_id"]
    assert res["ragas_version"] == "0.4.4"
    rb = verify_redbooks_suite(Path("configs/benchmarks/redbooks_eval.v1.json"), verify_pdf_anchors=True)
    assert rb.total_questions == 100
    assert rb.counts_by_split == {"dev": 40, "validation": 30, "held_out": 30}
