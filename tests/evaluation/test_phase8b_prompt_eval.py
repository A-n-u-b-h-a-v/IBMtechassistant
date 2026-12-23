"""Offline unit and application-level tests for Phase 8B prompt engineering & evidence sufficiency."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from techassist.api.app import create_app
from techassist.api.schemas import (
    AskRequest,
    AskResponse,
    CitationItem,
    EvidenceItem,
    ModelIdentityMetadata,
)
from techassist.config import Settings
from techassist.evaluation.models import EvalQuestion
from techassist.evaluation.phase8b_prompt_eval import (
    classify_failure_taxonomy,
    compute_generation_cache_key,
)
from techassist.llm.adapter import RateLimitExhaustedError
from techassist.observability.models import (
    LangfuseSettingsConfig,
    LocalJSONLConfig,
    ObservabilityConfig,
)
from techassist.observability.tracer import RAGObservabilityManager
from techassist.rag.prompts import (
    PROMPT_VARIANTS,
    build_prompt_variant,
    compute_prompt_sha256,
    compute_prompt_variant_sha256,
)


def test_prompt_variants_preserve_p0_and_security_delimiters() -> None:
    """Verify P0 is unchanged and P0_en/P1/P2 render cleanly with distinct SHA-256s and untrusted delimiters."""
    assert compute_prompt_variant_sha256("P0") == compute_prompt_sha256()
    shas = {vid: compute_prompt_variant_sha256(vid) for vid in ("P0", "P0_en", "P1", "P2", "P3")}
    assert len(set(shas.values())) == 5
    for vid in ("P0", "P0_en", "P1", "P2", "P3"):
        assert "<untrusted_source_excerpts>" in PROMPT_VARIANTS[vid]["system"]
        tpl = build_prompt_variant(vid)
        msgs = tpl.format_messages(question="How?", context="<untrusted_source_excerpts>[S1] x</untrusted_source_excerpts>")
        assert len(msgs) == 2

    p0_sys = PROMPT_VARIANTS["P0"]["system"]
    p0_en_sys = PROMPT_VARIANTS["P0_en"]["system"]
    assert PROMPT_VARIANTS["P0_en"]["prompt_version"] == "grounded_qa_v1_en"
    assert p0_en_sys.startswith(p0_sys + "\n")
    added = p0_en_sys[len(p0_sys) + 1 :]
    assert added == (
        "6. Always respond in English (matching the language of the user's question), "
        "even if retrieved excerpts contain foreign-language snippets."
    )
    assert "Calibrated abstention" not in p0_en_sys
    assert "different crash/stack trace" not in p0_en_sys


def test_strict_generation_cache_key_sensitivity() -> None:
    """Verify cache key changes whenever question, model config, prompt, or packed context changes."""
    base = compute_generation_cache_key(
        question="Q1",
        model_id="sensenova-6.8-flash-lite",
        temperature=0.0,
        max_tokens=1024,
        seed=42,
        prompt_version="grounded_qa_v1",
        prompt_sha256="p0",
        packed_context_sha256="ctx1",
    )
    assert base != compute_generation_cache_key(
        question="Q2",
        model_id="sensenova-6.8-flash-lite",
        temperature=0.0,
        max_tokens=1024,
        seed=42,
        prompt_version="grounded_qa_v1",
        prompt_sha256="p0",
        packed_context_sha256="ctx1",
    )
    assert base != compute_generation_cache_key(
        question="Q1",
        model_id="sensenova-6.8-flash-lite",
        temperature=0.0,
        max_tokens=1024,
        seed=42,
        prompt_version="grounded_qa_p2_sufficiency",
        prompt_sha256="p2",
        packed_context_sha256="ctx1",
    )
    assert base != compute_generation_cache_key(
        question="Q1",
        model_id="sensenova-6.8-flash-lite",
        temperature=0.0,
        max_tokens=1024,
        seed=42,
        prompt_version="grounded_qa_v1",
        prompt_sha256="p0",
        packed_context_sha256="ctx2",
    )


def test_failure_taxonomy_classification() -> None:
    """Verify 6-category failure taxonomy classification."""
    q_ans = EvalQuestion(
        question_id="Q1",
        suite_id="techqa_rag_eval_v1.1",
        corpus="techqa",
        split="dev",
        question="How?",
        reference_answer="Do X",
        reference_doc_ids=("D1",),
        is_unanswerable=False,
    )
    assert (
        classify_failure_taxonomy(
            q=q_ans,
            row={"abstained": False, "gold_in_assembled_context": False, "answer": "Y"},
            judge_row={"eval_status": "ok", "correctness": 0.2, "context_relevance": 0.3, "faithfulness": 0.9},
        )
        == "retrieval_miss"
    )
    assert (
        classify_failure_taxonomy(
            q=q_ans,
            row={"abstained": True, "gold_in_assembled_context": True, "answer": "INSUFFICIENT_EVIDENCE"},
            judge_row={"eval_status": "ok", "correctness": 0.0, "context_relevance": 0.8, "faithfulness": 1.0},
        )
        == "insufficient_evidence_unverified"
    )
    assert (
        classify_failure_taxonomy(
            q=q_ans,
            row={"abstained": False, "gold_in_assembled_context": True, "answer": "Use WAS V8.5 step."},
            judge_row={"eval_status": "ok", "correctness": 0.4, "context_relevance": 0.8, "faithfulness": 0.8},
        )
        == "version_confusion"
    )


def test_fastapi_application_contract_citations_errors_and_trace_capture(tmp_path: Path) -> None:
    """Application-level verification: /ask contract, citations, structured 429 error, and JSONL trace."""
    trace_file = tmp_path / "traces.jsonl"
    mgr = RAGObservabilityManager(
        ObservabilityConfig(
            local_jsonl=LocalJSONLConfig(enabled=True, canonical=True, trace_path=str(trace_file)),
            langfuse=LangfuseSettingsConfig(enabled=False, mode="disabled"),
        ),
        repo_root=tmp_path,
    )

    class _MockService:
        def __init__(self, *, raise_exc: Exception | None = None) -> None:
            self.raise_exc = raise_exc

        def answer(self, req: AskRequest) -> AskResponse:
            if self.raise_exc is not None:
                raise self.raise_exc
            sess = mgr.start_trace(
                trace_name="phase8b_app_test",
                pipeline_id=req.pipeline_id,
                original_query=req.question,
                prompt_version="grounded_qa_p2_sufficiency",
            )
            rec = sess.finish()
            return AskResponse(
                status="ok",
                answer_complete=True,
                completion_status="complete",
                finish_reason="stop",
                query=req.question,
                answer="Set maxConnections to 50 [S1].",
                abstained=False,
                pipeline_id=req.pipeline_id,
                config_version="v1.1",
                config_sha256="a" * 64,
                dataset_version="v1.1",
                corpus_id=req.corpus_id,
                collection_name="techassist_v2_cand__ibm_redbooks_pdfs__v2_0__voyage1024",
                retrieval_mode="hybrid_rrf",
                prompt_version="grounded_qa_p2_sufficiency",
                prompt_sha256="b" * 64,
                context_tokens_used=120,
                citations=[
                    CitationItem(
                        source_id="S1",
                        doc_id="rb1",
                        evidence_id="ev1",
                        chunk_id="c1",
                        source_ref="rb1#page=12",
                        rank=1,
                        score=0.9,
                        source_format="pdf",
                        page=12,
                        excerpt="maxConnections=50",
                    )
                ],
                supplied_evidence=[
                    EvidenceItem(
                        source_id="S1",
                        doc_id="rb1",
                        evidence_id="ev1",
                        chunk_id="c1",
                        corpus_id=req.corpus_id,
                        dataset_version="v1.1",
                        retrieval_mode="hybrid_rrf",
                        source_ref="rb1#page=12",
                        source_format="pdf",
                        page=12,
                        rank=1,
                        score=0.9,
                        excerpt_preview="Set maxConnections=50 in server.xml.",
                    )
                ],
                retrieved_count=1,
                supplied_count=1,
                model_identity=ModelIdentityMetadata(
                    gateway_name="freellmapi",
                    provider_name="freellmapi_gateway",
                    requested_model="sensenova-6.8-flash-lite",
                    response_model="sensenova/sensenova-6.8-flash-lite",
                    model_pin_verified=True,
                    temperature=0.0,
                    max_tokens=1024,
                    completion_status="complete",
                    cost_usd=0.0,
                ),
                trace_id=rec.trace_id,
                retrieval_latency_ms=12.0,
                total_latency_ms=150.0,
            )

    tc = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=_MockService()))  # type: ignore[arg-type]
    resp = tc.post(
        "/ask",
        json={"question": "How do I configure maxConnections?", "pipeline_id": "v1_baseline", "corpus_id": "ibm_redbooks_pdfs"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["completion_status"] == "complete"
    assert len(body["citations"]) == 1
    assert body["trace_id"]

    lines = [json.loads(ln) for ln in trace_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert any(r["trace_id"] == body["trace_id"] for r in lines)

    tc_err = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=_MockService(raise_exc=RateLimitExhaustedError("429 limit"))))  # type: ignore[arg-type]
    err_resp = tc_err.post(
        "/ask",
        json={"question": "How do I configure maxConnections?", "pipeline_id": "v1_baseline", "corpus_id": "ibm_redbooks_pdfs"},
    )
    assert err_resp.status_code == 429
    assert "error_code" in err_resp.json()
