"""Regression tests for enhanced TechnicalBM25 version tokenization and v4_large post-gen verifier."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from techassist.llm.adapter import (
    ProviderTimeoutError,
    ProviderUnavailableError,
    RateLimitExhaustedError,
)
from techassist.rag.v4_retrieval import (
    POST_GEN_VERIFIER_TAU,
    verify_generated_answer_gemini,
)
from techassist.retrieval.technical_bm25 import (
    TechnicalBM25Index,
    tokenize_enhanced,
    tokenize_technical,
)


def test_tokenize_enhanced_fixes_slash_versions_and_prefixes() -> None:
    # Default baseline tokenizer still reproduces legacy behavior (frozen parity)
    base_slash = tokenize_technical("DB2 V9.5/V9.7 and V6.1.0.5/V6.1.5.2")
    assert "9.5" not in base_slash and "6.1.0.5" not in base_slash

    # Enhanced tokenizer recovers slash-joined versions, strips leading 'v', emits parent prefixes
    enh = set(tokenize_enhanced("DB2 V9.5/V9.7 and V6.1.0.5/V6.1.5.2 with WAS 8.5.5.11"))
    assert {"9.5", "9.7", "6.1.0.5", "6.1.5.2", "6.1.0", "6.1", "8.5.5.11", "8.5.5", "8.5"} <= enh

    # Preserves error codes, APARs, CVEs, negative SQL codes, CLI flags
    enh2 = set(
        tokenize_enhanced("EJQAB0067E SQL error=-4220 ORA-01017 JR55293 CVE-2017-1694 nco_confpack -export")
    )
    assert {"ejqab0067e", "-4220", "ora-01017", "jr55293", "cve-2017-1694", "nco_confpack", "-export"} <= enh2


def test_bm25_enhanced_versions_flag_recovers_slash_version_match() -> None:
    docs = [
        "Upgrade notes covering DB2 V9.5/V9.7 tablespace reclaimable storage.",
        "General DB2 V9 overview without version migration details.",
    ]
    base_idx = TechnicalBM25Index(doc_ids=["d1", "d2"], chunk_ids=["c1", "c2"], pages=[None, None], texts=docs)
    enh_idx = TechnicalBM25Index(
        doc_ids=["d1", "d2"], chunk_ids=["c1", "c2"], pages=[None, None], texts=docs, enhanced_versions=True
    )
    assert not base_idx.enhanced_versions
    assert enh_idx.enhanced_versions
    hits_enh = enh_idx.search("DB2 9.5 reclaimable storage", top_k=2)
    assert hits_enh[0].chunk_id == "c1"


def _fake_client(probs: dict[str, float]) -> MagicMock:
    cl = MagicMock()
    cl.decide.return_value = {
        "from_cache": False,
        "answers": {k: {"probability": v} for k, v in probs.items()},
    }
    return cl


def test_verify_generated_answer_gemini_thresholds_and_errors() -> None:
    assert POST_GEN_VERIFIER_TAU == 0.50
    cl_clean = _fake_client(
        {
            "applicability_mismatch": 0.12,
            "unconfirmed_diagnosis_or_compat": 0.18,
            "missing_prerequisite": 0.08,
            "bad_abstention_summary": 0.05,
            "has_unsupported_claim": 0.15,
        }
    )
    max4, probs, cached = verify_generated_answer_gemini("q", "ctx", "ans", decision_client=cl_clean)
    assert max4 == 0.18 and not cached and probs["has_unsupported_claim"] == 0.15

    cl_flag = _fake_client(
        {
            "applicability_mismatch": 0.72,
            "unconfirmed_diagnosis_or_compat": 0.30,
            "missing_prerequisite": 0.10,
            "bad_abstention_summary": 0.05,
            "has_unsupported_claim": 0.35,
        }
    )
    max4_f, _, _ = verify_generated_answer_gemini("q", "ctx", "ans", decision_client=cl_flag)
    assert max4_f == 0.72 and max4_f >= POST_GEN_VERIFIER_TAU

    cl_429 = MagicMock()
    cl_429.decide.side_effect = RuntimeError("HTTP 429 rate limit")
    with pytest.raises(RateLimitExhaustedError):
        verify_generated_answer_gemini("q", "ctx", "ans", decision_client=cl_429)

    cl_to = MagicMock()
    cl_to.decide.side_effect = RuntimeError("request timed out")
    with pytest.raises(ProviderTimeoutError):
        verify_generated_answer_gemini("q", "ctx", "ans", decision_client=cl_to)

    cl_bad = MagicMock()
    cl_bad.decide.return_value = {"answers": {}}
    with pytest.raises(ProviderUnavailableError):
        verify_generated_answer_gemini("q", "ctx", "ans", decision_client=cl_bad)


def test_post_gen_verifier_stage_span_validates() -> None:
    from techassist.observability.models import StageSpanRecord

    span = StageSpanRecord(
        trace_id="t" * 32,
        span_id="s" * 16,
        stage="post_gen_verifier",
        started_at="2026-12-23T00:00:00Z",
        ended_at="2026-12-23T00:00:01Z",
        latency_ms=12.5,
        peak_rss_mib=100.0,
        status="ok",
    )
    assert span.stage == "post_gen_verifier"
