"""Tests for end-to-end RAG observability, canonical JSONL traces, and Langfuse fault isolation."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import numpy as np
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from qdrant_client import QdrantClient

from techassist.llm.models import LLMCallRecord
from techassist.observability.models import ObservabilityConfig
from techassist.observability.tracer import (
    LangfuseBridge,
    RAGObservabilityManager,
    load_observability_config,
)
from techassist.rag.pipeline import ConfigurableRAGPipeline


class _FailingCallback(BaseCallbackHandler):
    def on_chat_model_start(self, *args, **kwargs):  # type: ignore[no-untyped-def]
        raise RuntimeError("Langfuse callback unreachable")

    def on_llm_start(self, *args, **kwargs):  # type: ignore[no-untyped-def]
        raise RuntimeError("Langfuse callback unreachable")

    def on_llm_end(self, *args, **kwargs):  # type: ignore[no-untyped-def]
        raise RuntimeError("Langfuse callback unreachable")


class _FailingLangfuseClient:
    def start_as_current_span(self, *args, **kwargs):  # type: ignore[no-untyped-def]
        raise ConnectionError("Langfuse remote API 503")

    def flush(self) -> None:
        raise ConnectionError("Langfuse remote API 503")


class _FakePinnedModelWithCallbacks:
    def invoke(self, messages, *, callbacks=None):  # type: ignore[no-untyped-def]
        for cb in callbacks or []:
            cb.on_llm_start({}, ["prompt"])
            cb.on_llm_end(SimpleNamespace(generations=[]))
        rec = LLMCallRecord(
            gateway_name="freellmapi",
            base_url="http://127.0.0.1:3001/v1",
            provider_name="freellmapi_gateway",
            requested_model="command-a-2",
            response_model="command-a-plus-05-2026",
            model_pin_verified=True,
            temperature=0.0,
            max_tokens=1024,
            prompt_tokens=80,
            completion_tokens=45,
            total_tokens=125,
            reasoning_tokens=15,
            finish_reason="stop",
            completion_status="complete",
            latency_ms=110.0,
            cost_usd=0.0,
            status="ok",
        )
        return AIMessage(content="Configure Standby Control VIP [S1]. Missing [S99]."), rec


class _DummyDense:
    def embed(self, texts: list[str], batch_size: int = 32) -> list[np.ndarray]:
        out = []
        for t in texts:
            seed = int(hashlib.sha256(t.encode("utf-8")).hexdigest()[:8], 16)
            rng = np.random.default_rng(seed)
            v = rng.normal(size=384).astype(np.float32)
            v /= np.linalg.norm(v)
            out.append(v)
        return out


class _DummySparse:
    def embed(self, texts: list[str], batch_size: int = 64) -> list[SimpleNamespace]:
        out = []
        for t in texts:
            idxs = sorted({abs(hash(w)) % 10000 for w in t.lower().split() if w}) or [1]
            out.append(
                SimpleNamespace(
                    indices=np.array(idxs, dtype=np.int64),
                    values=np.ones(len(idxs), dtype=np.float32),
                )
            )
        return out


def test_traced_rag_emits_canonical_jsonl_and_isolates_langfuse_failures(tmp_path: Path) -> None:
    trace_file = tmp_path / "traces" / "rag.jsonl"
    cfg = ObservabilityConfig()
    mgr = RAGObservabilityManager(
        cfg,
        repo_root=tmp_path,
        langfuse_client_override=_FailingLangfuseClient(),
        langfuse_callback_override=_FailingCallback(),
        trace_path_override=trace_file,
    )

    client = QdrantClient(":memory:")
    pipe = ConfigurableRAGPipeline.from_yaml(
        "configs/v2_doc2.yaml",
        corpus_id="ibm_redbooks_pdfs",
        qdrant_client=client,
        chat_model=_FakePinnedModelWithCallbacks(),
        observability=mgr,
    )
    # Allow in-memory indexing with 384-d dummy embeddings (v2_doc2 anchor is 1024-d query-only).
    pipe.config = pipe.config.model_copy(
        update={
            "pipeline_id": "v4_large",
            "embedding": pipe.config.embedding.model_copy(update={"dimension": 384}),
        }
    )
    pipe.indexer.config = pipe.config
    pipe.indexer.dense_embeddings.expected_dimension = 384
    pipe.indexer.dense_embeddings._model = _DummyDense()
    pipe.indexer.dense_embeddings.cache = None
    assert pipe.indexer.sparse_embeddings is not None
    pipe.indexer.sparse_embeddings._model = _DummySparse()
    pipe.indexer.sparse_embeddings.cache = None
    pipe.config.qdrant.checkpoint_root = str(tmp_path / "cp")

    docs = [
        Document(
            page_content="Standby Control shares one VIP across Ethernet interfaces.",
            metadata={
                "doc_id": "dp.pdf",
                "corpus_id": "ibm_redbooks_pdfs",
                "dataset_version": "v1.1",
                "source_format": "pdf",
                "evidence_id": "dp.pdf#page=68",
                "page": 68,
                "headings": ["Standby Control"],
                "ocr_applied": False,
                "source_sha256": "a" * 64,
            },
        )
    ]
    pipe.chunk_and_index(docs)

    ans = pipe.answer("How does Standby Control work?", split="dev")
    assert "Standby Control" in ans.answer
    assert ans.trace_id is not None
    assert len(ans.citations) == 1
    assert ans.invalid_citation_refs == ["S99"]

    # Local JSONL must succeed cleanly even when Langfuse callback & remote span export raised!
    lines = [json.loads(ln) for ln in trace_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(lines) == 1
    rec = lines[0]
    assert rec["trace_id"] == ans.trace_id
    assert rec["pipeline_id"] == "v4_large"
    assert rec["dataset_version"] == "v1.1"
    assert rec["completion_status"] == "complete"
    assert rec["finish_reason"] == "stop"
    assert rec["token_usage"]["reasoning_tokens"] == 15
    stages = [sp["stage"] for sp in rec["spans"]]
    assert stages == ["retrieval", "context_assembly", "generation", "citation_validation"]
    # Callback errors isolated and logged cleanly.
    assert any("LangChain callback" in err for err in rec["observability_errors"])


def test_local_trace_is_durable_before_hosted_export(tmp_path: Path) -> None:
    trace_path = tmp_path / "trace.jsonl"
    manager = RAGObservabilityManager(
        ObservabilityConfig(),
        repo_root=tmp_path,
        langfuse_client_override=object(),
        trace_path_override=trace_path,
    )
    observed: list[bool] = []

    def export(_record, errors_out: list[str]) -> None:
        observed.append(trace_path.is_file())
        errors_out.append("hosted export failed")

    manager.langfuse.record_trace_safely = export
    record = manager.start_trace(trace_name="durable_first").finish()

    assert observed == [True]
    assert "hosted export failed" in record.observability_errors


def test_langfuse_bridge_blocks_self_hosted_url_and_no_credentials() -> None:
    from techassist.observability.tracer import ObservabilityEnvSettings
    from techassist.security.sanitizer import TraceSanitizer

    cfg = load_observability_config(Path("configs/observability.v1.yaml"))
    sanitizer = TraceSanitizer()

    empty_env = ObservabilityEnvSettings(
        _env_file=None, langfuse_host=None, langfuse_public_key=None, langfuse_secret_key=None
    )
    b1 = LangfuseBridge(cfg, sanitizer, env_settings=empty_env)
    assert b1.status == "disabled_no_credentials"

    local_env = ObservabilityEnvSettings(
        _env_file=None,
        langfuse_host="http://localhost:3000",
        langfuse_public_key="pk-lf-test123",
        langfuse_secret_key="sk-lf-secret123",
    )
    b2 = LangfuseBridge(cfg, sanitizer, env_settings=local_env)
    assert b2.status == "disabled_self_hosted_prohibited"


def test_langfuse_bridge_mirrors_to_mock_client_safely(tmp_path: Path) -> None:
    cfg = ObservabilityConfig()
    mock_lf = MagicMock()
    mock_lf.start_as_current_span.return_value.__enter__ = MagicMock(return_value=None)
    mock_lf.start_as_current_span.return_value.__exit__ = MagicMock(return_value=False)

    mgr = RAGObservabilityManager(
        cfg,
        repo_root=tmp_path,
        langfuse_client_override=mock_lf,
        trace_path_override=tmp_path / "t.jsonl",
    )
    sess = mgr.start_trace(trace_name="eval_test", pipeline_id="v0_naive", split="held_out")
    sess.add_stage_span(
        stage="evaluation",
        latency_ms=12.0,
        attributes={"reference_answer": "SECRET_HELD_OUT_GOLD"},
    )
    rec = sess.finish()
    assert rec.observability_errors == []
    assert mock_lf.flush.call_count == 1
    # Verify reference_answer was scrubbed before passing span metadata to Langfuse.
    span_calls = [str(c) for c in mock_lf.start_as_current_span.call_args_list]
    assert not any("SECRET_HELD_OUT_GOLD" in s for s in span_calls)


def test_langchain_callback_joins_canonical_trace(tmp_path: Path, monkeypatch) -> None:
    import langfuse.langchain

    seen: list[dict[str, str]] = []

    class Callback(BaseCallbackHandler):
        def __init__(self, *, public_key, update_trace, trace_context) -> None:
            seen.append(trace_context)

    monkeypatch.setattr(langfuse.langchain, "CallbackHandler", Callback)
    manager = RAGObservabilityManager(
        ObservabilityConfig(),
        repo_root=tmp_path,
        langfuse_client_override=object(),
        trace_path_override=tmp_path / "trace.jsonl",
    )
    session = manager.start_trace(trace_name="linked_trace")

    assert len(session.get_langchain_callbacks()) == 1
    assert seen == [{"trace_id": session.trace_id}]


def test_real_observability_config_and_durable_reports_exist() -> None:
    cfg = load_observability_config(Path("configs/observability.v1.yaml"))
    assert cfg.local_jsonl.canonical is True
    assert cfg.langfuse.self_hosted_enabled is False

    for rel in (
        "reports/baseline_bounded_validation_v1.json",
        "reports/judge_calibration_v1.json",
        "reports/observability_verification.json",
    ):
        p = Path(rel)
        assert p.is_file(), f"Missing durable report: {rel}"
        data = json.loads(p.read_text(encoding="utf-8"))
        assert data.get("report_version") == "v1"


def test_trace_sanitizer_redacts_gemini_env_key_and_aiza_pattern(monkeypatch) -> None:
    from techassist.security.sanitizer import TraceSanitizer

    env_val = "synthetic-gemini-env-secret-987654"
    aiza_val = "AIzaSyA1234567890abcdefghijklmnopqrstu"
    monkeypatch.setenv("GEMINI_API_KEY", env_val)

    san = TraceSanitizer()
    raw_payload = {
        "error": f"upstream failed with {env_val} and token {aiza_val}",
        "gemini_api_key": env_val,
    }
    clean = san.sanitize_value(raw_payload)
    assert env_val not in json.dumps(clean)
    assert aiza_val not in json.dumps(clean)
    assert clean["error"].count("***REDACTED***") == 2
    assert clean["gemini_api_key"] == "***REDACTED***"


def test_trace_sanitizer_redacts_voyage_and_freeaiapi_secrets(monkeypatch) -> None:
    from techassist.security.sanitizer import TraceSanitizer

    voyage_val = "pa-syntheticVoyageToken1234567890abcdef"
    freeai_val = "synthetic-freeaiapi-env-secret-123456"
    voyage_env = "synthetic-voyage-env-secret-abcdef123"
    monkeypatch.setenv("VOYAGE_API_KEY", voyage_env)
    monkeypatch.setenv("FREEAIAPI_API_KEY", freeai_val)

    san = TraceSanitizer()
    raw_payload = {
        "error": f"auth failed: {voyage_val} / {voyage_env} / {freeai_val}",
        "voyage_api_key": voyage_val,
        "freeaiapi_api_key": freeai_val,
    }
    clean = san.sanitize_value(raw_payload)
    blob = json.dumps(clean)
    for sec in (voyage_val, freeai_val, voyage_env):
        assert sec not in blob
    assert clean["error"].count("***REDACTED***") == 3
    assert clean["voyage_api_key"] == "***REDACTED***"
    assert clean["freeaiapi_api_key"] == "***REDACTED***"


def test_otlp_generation_span_sets_model_and_usage_attributes() -> None:
    from techassist.observability.tracer import _build_otlp_trace_payload

    payload = {
        "trace_id": "a" * 32,
        "trace_name": "rag_v2_doc2",
        "created_at": "2026-12-20T08:00:00Z",
        "total_latency_ms": 100.0,
        "spans": [
            {
                "stage": "generation",
                "started_at": "2026-12-20T08:00:00Z",
                "latency_ms": 90.0,
                "status": "ok",
                "model_identity": {"requested_model": "m1", "response_model": "m1-resp"},
                "token_usage": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120},
            }
        ],
    }
    otlp = _build_otlp_trace_payload(payload)
    gen_span = otlp["resourceSpans"][0]["scopeSpans"][0]["spans"][1]
    attrs = {a["key"]: a["value"].get("stringValue") for a in gen_span["attributes"]}
    assert attrs["langfuse.observation.type"] == "generation"
    assert attrs["langfuse.observation.model.name"] == "m1-resp"
    assert json.loads(attrs["langfuse.observation.usage_details"]) == {
        "input": 100,
        "output": 20,
        "total": 120,
    }
