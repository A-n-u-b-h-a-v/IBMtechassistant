"""Offline unit tests for Phase 7C lightweight observability extensions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx

from techassist.observability.models import (
    LangfuseSettingsConfig,
    LocalJSONLConfig,
    ObservabilityConfig,
)
from techassist.observability.security import TraceSanitizer
from techassist.observability.tracer import (
    LangfuseBridge,
    RAGObservabilityManager,
    _build_otlp_trace_payload,
)


def test_trace_session_captures_all_phase7c_fields_and_otlp_payload(tmp_path: Path) -> None:
    """Verify TraceSession captures all 10 Phase 7C fields, writes JSONL, and builds OTLP payload."""
    cfg = ObservabilityConfig(
        local_jsonl=LocalJSONLConfig(enabled=True, canonical=True, trace_path="traces.jsonl"),
        langfuse=LangfuseSettingsConfig(enabled=False, mode="disabled"),
    )
    mgr = RAGObservabilityManager(cfg, repo_root=tmp_path)

    sess = mgr.start_trace(
        trace_name="phase7c_unit_test",
        pipeline_id="v2_candidate",
        config_sha256="cfg123",
        split="held_out",
        query_preview="Short preview",
        original_query="How do I configure Liberty SSL with Bearer sk-secret-token-1234567890?",
        prompt_version="grounded_qa_v1",
        prompt_sha256="psha456",
        pricing_assumptions={"generator_input_usd_per_1m_tokens": 0.15, "actual_experimental_cost_usd": 0.0},
    )
    sess.add_stage_span(
        stage="retrieval",
        latency_ms=14.2,
        attributes={"candidates": [{"chunk_id": "c1", "doc_id": "d1", "score": 0.032}]},
    )
    sess.add_stage_span(
        stage="deduplication",
        latency_ms=0.6,
        attributes={"removed_chunks": [{"chunk_id": "c2", "doc_id": "d1", "reason": "max_per_doc=1"}]},
    )
    sess.add_stage_span(
        stage="context_assembly",
        latency_ms=1.1,
        attributes={"source_ids": ["S1"], "packed_context_preview": "[S1] Configure server.xml"},
    )
    sess.add_stage_span(
        stage="generation",
        latency_ms=250.0,
        model_identity={"model_id": "sensenova-6.8-flash-lite", "max_tokens": 1024},
        completion_status="complete",
        finish_reason="stop",
        token_usage={"prompt_tokens": 500, "completion_tokens": 120, "total_tokens": 620},
        cost_usd=0.0,
    )
    sess.set_estimated_production_cost(0.000147, {"generator_input_usd_per_1m_tokens": 0.15})
    sess.set_evaluation_scores({"correctness": 0.85, "context_relevance": 0.9})
    sess.record_provider_event("cooldown", detail="429 cooldown 65s", attempt=1, sleep_s=65.0)
    sess.add_stage_span(stage="evaluation", latency_ms=42.0, attributes={"judge": "gemini-decision-1"})

    rec = sess.finish()

    assert rec.prompt_version == "grounded_qa_v1"
    assert rec.prompt_sha256 == "psha456"
    assert rec.estimated_production_cost_usd == 0.000147
    assert rec.evaluation_scores == {"correctness": 0.85, "context_relevance": 0.9}
    assert len(rec.provider_events) == 1
    assert [sp.stage for sp in rec.spans] == [
        "retrieval",
        "deduplication",
        "context_assembly",
        "generation",
        "evaluation",
    ]

    # Secret must be redacted in local JSONL
    raw_line = (tmp_path / "traces.jsonl").read_text(encoding="utf-8").strip()
    assert "sk-secret-token" not in raw_line
    parsed = json.loads(raw_line)
    assert parsed["evaluation_scores"]["correctness"] == 0.85
    assert parsed["provider_events"][0]["event_type"] == "cooldown"

    # OTLP payload must include all 5 child spans and Phase 7C root metadata
    otlp = _build_otlp_trace_payload(parsed)
    spans = otlp["resourceSpans"][0]["scopeSpans"][0]["spans"]
    assert len(spans) == 6
    assert [s["name"] for s in spans[1:]] == [
        "stage:retrieval",
        "stage:deduplication",
        "stage:context_assembly",
        "stage:generation",
        "stage:evaluation",
    ]
    root_keys = {a["key"] for a in spans[0]["attributes"]}
    assert "langfuse.observation.metadata.prompt_version" in root_keys
    assert "langfuse.observation.metadata.evaluation_scores" in root_keys
    assert "langfuse.observation.metadata.estimated_production_cost_usd" in root_keys


def test_langfuse_bridge_record_scores_safely_posts_and_isolates_errors(monkeypatch: Any) -> None:
    """Verify record_scores_safely posts numeric/categorical scores and isolates HTTP/network errors."""
    cfg = ObservabilityConfig(langfuse=LangfuseSettingsConfig(enabled=False, mode="disabled"))
    bridge = LangfuseBridge(cfg, TraceSanitizer())
    bridge.status = "active_hosted"
    bridge.resolved_host = "https://cloud.langfuse.com"
    bridge._public_key = "pk-test"
    bridge._secret_key = "sk-test"
    bridge._client = object()

    posted: list[dict[str, Any]] = []

    class _RespOK:
        status_code = 200
        text = "ok"

    def _fake_post_ok(url: str, json: dict[str, Any], auth: tuple[str, str], timeout: float) -> _RespOK:
        posted.append({"url": url, "json": json, "auth": auth, "timeout": timeout})
        return _RespOK()

    monkeypatch.setattr(httpx, "post", _fake_post_ok)
    errs: list[str] = []
    ingested = bridge.record_scores_safely(
        trace_id="trace123",
        scores={"correctness": 0.9, "abstention": "appropriate_answer"},
        errors_out=errs,
    )
    assert errs == []
    assert ingested == ["correctness", "abstention"]
    assert posted[0]["url"] == "https://cloud.langfuse.com/api/public/scores"
    assert posted[0]["json"]["dataType"] == "NUMERIC"
    assert posted[1]["json"]["dataType"] == "CATEGORICAL"

    # Error isolation: HTTP 500 must not raise
    class _RespErr:
        status_code = 500
        text = "internal error"

    monkeypatch.setattr(httpx, "post", lambda *a, **kw: _RespErr())
    errs2: list[str] = []
    ingested2 = bridge.record_scores_safely(
        trace_id="trace123",
        scores={"correctness": 0.9},
        errors_out=errs2,
    )
    assert ingested2 == []
    assert len(errs2) == 1
    assert "HTTP 500" in errs2[0]
