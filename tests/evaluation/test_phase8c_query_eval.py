"""Offline unit and application-level tests for Phase 8C targeted query engineering."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from langchain_core.messages import AIMessage

from techassist.evaluation.circuit_breaker import ProviderCircuitBreaker
from techassist.evaluation.models import EvalQuestion
from techassist.evaluation.phase8c_query_eval import classify_retrieval_failure_8c
from techassist.llm.models import LLMCallRecord
from techassist.observability.models import (
    LangfuseSettingsConfig,
    LocalJSONLConfig,
    ObservabilityConfig,
)
from techassist.observability.tracer import RAGObservabilityManager
from techassist.retrieval.query_engineering import (
    extract_technical_identifiers,
    generate_multi_queries_llm,
    normalize_query_deterministic,
    rewrite_query_llm,
)


class _FakeChatModel:
    def __init__(self, reply: str = "", *, raise_exc: Exception | None = None) -> None:
        self.reply = reply
        self.raise_exc = raise_exc
        self.config = SimpleNamespace(model_id="sensenova-6.8-flash-lite")

    def invoke(self, _msgs: Any) -> tuple[AIMessage, LLMCallRecord]:
        if self.raise_exc is not None:
            raise self.raise_exc
        rec = LLMCallRecord(
            gateway_name="freellmapi",
            base_url="http://127.0.0.1:3001/v1",
            provider_name="freellmapi_gateway",
            requested_model="sensenova-6.8-flash-lite",
            response_model="sensenova/sensenova-6.8-flash-lite",
            model_pin_verified=True,
            temperature=0.0,
            max_tokens=1024,
            prompt_tokens=40,
            completion_tokens=15,
            finish_reason="stop",
            completion_status="complete",
            latency_ms=25.0,
            cost_usd=0.0,
            status="ok",
        )
        return AIMessage(content=self.reply), rec


def test_extract_identifiers_and_deterministic_normalization() -> None:
    """Verify exact technical identifiers survive normalization while boilerplate is stripped."""
    q = "Hi all, how do I fix CWPKI0022E in WebSphere Liberty V8.5.5 server.xml? Thanks in advance!"
    idents = extract_technical_identifiers(q)
    assert "CWPKI0022E" in idents
    assert "server.xml" in idents
    assert any("8.5.5" in i for i in idents)
    assert any(i.lower() == "websphere" for i in idents)

    res = normalize_query_deterministic(q)
    assert res.identifier_preservation_rate == 1.0
    assert not res.transformed_queries[0].lower().startswith("hi all")
    assert "thanks in advance" not in res.transformed_queries[0].lower()
    assert "CWPKI0022E" in res.transformed_queries[0]


def test_llm_rewrite_and_multi_query_preserve_identifiers_and_fallback(tmp_path: Path) -> None:
    """Verify re-attachment of dropped identifiers and safe fallback on malformed/error outputs."""
    q = "How to resolve SQL0902C in DB2 V11.5?"
    breaker = ProviderCircuitBreaker(provider="freellmapi", model_id="sensenova-6.8-flash-lite")

    # LLM drops SQL0902C; post-check must re-attach it
    rew = rewrite_query_llm(q, chat_model=_FakeChatModel("resolve DB2 V11.5 error"), breaker=breaker)  # type: ignore[arg-type]
    assert rew.fallback_used is False
    assert rew.identifier_preservation_rate == 1.0
    assert "SQL0902C" in rew.transformed_queries[0]

    # Malformed multi-query JSON falls back cleanly to [original_query]
    mq_bad = generate_multi_queries_llm(
        q,
        chat_model=_FakeChatModel("not valid json"),  # type: ignore[arg-type]
        breaker=breaker,
    )
    assert mq_bad.fallback_used is True
    assert mq_bad.transformed_queries == [q]

    # Valid multi-query JSON keeps original + <= 2 variants and logs to TraceSession
    trace_file = tmp_path / "traces.jsonl"
    mgr = RAGObservabilityManager(
        ObservabilityConfig(
            local_jsonl=LocalJSONLConfig(enabled=True, canonical=True, trace_path=str(trace_file)),
            langfuse=LangfuseSettingsConfig(enabled=False, mode="disabled"),
        ),
        repo_root=tmp_path,
    )
    sess = mgr.start_trace(trace_name="phase8c_test", original_query=q)
    mq_ok = generate_multi_queries_llm(
        q,
        chat_model=_FakeChatModel('["DB2 V11.5 SQL0902C troubleshooting", "SQL0902C error fix"]'),  # type: ignore[arg-type]
        breaker=breaker,
        trace_session=sess,
    )
    rec = sess.finish()
    assert mq_ok.fallback_used is False
    assert mq_ok.transformed_queries[0] == q
    assert len(mq_ok.transformed_queries) == 3
    assert rec.spans[0].attributes["transformed_queries"] == mq_ok.transformed_queries
    assert "additional_est_cost_usd" in rec.spans[0].attributes
    assert json.loads(trace_file.read_text().splitlines()[-1])["trace_id"] == rec.trace_id

    # Provider timeout falls back cleanly
    mq_err = generate_multi_queries_llm(
        q,
        chat_model=_FakeChatModel(raise_exc=TimeoutError("gateway timeout")),  # type: ignore[arg-type]
        breaker=breaker,
    )
    assert mq_err.fallback_used is True
    assert mq_err.transformed_queries == [q]


def test_classify_retrieval_failure_8c() -> None:
    """Verify 8-category retrieval failure taxonomy distinguishes candidate-pool vs ranking misses."""
    q = EvalQuestion(
        question_id="Q1",
        suite_id="techqa_rag_eval_v1.1",
        corpus="techqa",
        split="dev",
        question="How to fix CWPKI0022E in V8.5?",
        reference_answer="Fix cert.",
        reference_doc_ids=("GOLD_DOC",),
        is_unanswerable=False,
    )
    cats_pool_miss = classify_retrieval_failure_8c(
        q=q,
        top48_doc_ids=["D1", "D2"],
        top8_doc_ids=["D1"],
        top48_pages=[],
        top8_pages=[],
        is_page=False,
    )
    assert "candidate_pool_miss" in cats_pool_miss
    assert "exact_tech_id_or_error_code_miss" in cats_pool_miss
    assert "product_version_mismatch" in cats_pool_miss

    cats_rank_fail = classify_retrieval_failure_8c(
        q=q,
        top48_doc_ids=["D1", "GOLD_DOC"],
        top8_doc_ids=["D1"],
        top48_pages=[],
        top8_pages=[],
        is_page=False,
    )
    assert "ranking_failure" in cats_rank_fail
