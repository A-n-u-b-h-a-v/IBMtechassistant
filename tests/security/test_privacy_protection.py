"""End-to-end privacy tests: synthetic secrets never reach providers, traces, caches, or responses."""

from __future__ import annotations

import json
import math
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import httpx
from fastapi.testclient import TestClient

from techassist.api.app import create_app
from techassist.api.schemas import AskRequest, AskResponse, ModelIdentityMetadata
from techassist.config import Settings
from techassist.rag.models import RetrievedChunk
from techassist.rag.pipeline import ConfigurableRAGPipeline, load_baseline_config
from techassist.rag.v4_retrieval import VoyageLargeQueryEmbedder
from techassist.security.privacy import PrivacyProtector, redact_sensitive_text
from techassist.security.sanitizer import TraceSanitizer

SYNTHETIC_SECRETS = (
    "sk_test_FAKE_59tx8b_98769g_pgb",
    "ghp_FAKE_tkeq9j_arwk9e_pgb",
    "xoxb-FAKE-xxsbkc-fxcjga-pgb",
    "quartz#77Harbor",
    "kwame.kh6t@example.org",
    "5418288983708534",
    "823-60-1433",
    "pa-syntheticVoyageKey1234567890",
    "AIzaSySyntheticGeminiKey1234567890abcd",
)


def _unit_vec(dim: int = 1024) -> list[float]:
    v = [1.0] + [0.0] * (dim - 1)
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v]


def test_preserves_legitimate_ibm_technical_identifiers() -> None:
    p = PrivacyProtector(use_presidio=True)
    queries = [
        "Why does WebSphere Application Server 8.5.5.11 fail with AMQ9208 and CWLND0004W?",
        "Upgrade DB2 V9.5/V9.7 after APAR JR55293 and CVE-2017-1694 on AIX 7.1.",
        "Check DataPower swg21974106.txt with nco_confpack -export and SQL error -4220.",
        "Does watsonx.ai support ClearQuest 7.1.2, Oracle 11g, and Redbooks PDFs?",
        "WSVR0605W Thread hung in GroupCore.getAllGroups at GroupCore.java:545 after IT18467.",
        "Compare grep -v vs grep -V output for EJQAB0067E and ORA-01017.",
        "IBM MQ Telemetry security bulletin CVE-2015-4000 fix pack 8.0.0.4 on Linux.",
        "BPMConfig profile path error in IBM BPM V8.5.6.0 Cumulative Fix 2.",
        "Build 950-14-7233 failed on the linux runner; never paste keys that start with sk_test_.",
        "My password is expired and must be reset per security policy on Tomcat 9.0.",
    ]
    for q in queries:
        assert p.redact_text(q) == q, f"Unexpected redaction on technical query: {q!r}"


def test_voyage_embedder_redacts_before_outbound_http() -> None:
    seen_inputs: list[str] = []

    def handler(req: httpx.Request) -> httpx.Response:
        body = json.loads(req.content)
        seen_inputs.extend(body["input"])
        return httpx.Response(200, json={"data": [{"index": 0, "embedding": _unit_vec()}]})

    emb = VoyageLargeQueryEmbedder(api_key="test-key", transport=httpx.MockTransport(handler))
    raw_q = (
        "Why did deploy fail with sk_test_FAKE_59tx8b_98769g_pgb, "
        "ghp_FAKE_tkeq9j_arwk9e_pgb, and password is quartz#77Harbor?"
    )
    emb.embed_query(raw_q)
    assert len(seen_inputs) == 1
    for sec in ("sk_test_FAKE_59tx8b_98769g_pgb", "ghp_FAKE_tkeq9j_arwk9e_pgb", "quartz#77Harbor"):
        assert sec not in seen_inputs[0]
    assert "***REDACTED***" in seen_inputs[0]


def test_pipeline_redacts_context_prompt_verifier_and_response(tmp_path: Path) -> None:
    cfg = load_baseline_config(Path("configs/v2_doc2.yaml"))
    captured_llm_text: list[str] = []
    captured_verifier_text: list[str] = []

    class _FakeLLM:
        def invoke(self, messages, **_):
            blob = "\n".join(str(getattr(m, "content", m)) for m in messages)
            captured_llm_text.append(blob)
            # Simulate model echoing a synthetic secret from context/user
            ans = "See [S1]; echoed sk_test_FAKE_59tx8b_98769g_pgb and SSN 823-60-1433."
            rec = SimpleNamespace(
                gateway_name="freellmapi",
                base_url="http://127.0.0.1:3001/v1",
                provider_name="sensenova",
                requested_model="sensenova-6.8-flash-lite",
                response_model="sensenova-6.8-flash-lite",
                model_pin_verified=True,
                temperature=0.0,
                max_tokens=512,
                prompt_tokens=10,
                completion_tokens=10,
                total_tokens=20,
                reasoning_tokens=0,
                finish_reason="stop",
                completion_status="complete",
                cost_usd=0.0,
                model_dump=lambda: {
                    "gateway_name": "freellmapi",
                    "base_url": "http://127.0.0.1:3001/v1",
                    "provider_name": "sensenova",
                    "requested_model": "sensenova-6.8-flash-lite",
                    "response_model": "sensenova-6.8-flash-lite",
                    "model_pin_verified": True,
                    "temperature": 0.0,
                    "max_tokens": 512,
                    "completion_status": "complete",
                    "cost_usd": 0.0,
                },
            )
            return SimpleNamespace(content=ans), rec

    fake_verifier = MagicMock()

    def _fake_decide(*, input_text: str, questions: dict):
        captured_verifier_text.append(input_text)
        return {"from_cache": False, "answers": {k: {"probability": 0.1} for k in questions}}

    fake_verifier.decide.side_effect = _fake_decide

    poisoned_chunk = RetrievedChunk(
        chunk_id="c1",
        doc_id="swg1.txt",
        evidence_id="swg1.txt#0",
        corpus_id="nvidia_techqa_rag_eval_corpus",
        dataset_version="v1.1",
        source_format="txt",
        rank=1,
        score=0.95,
        retrieval_mode="hybrid_rrf",
        pipeline_id="v4_large",
        config_sha256="a" * 64,
        page_content=(
            "MQ fix AMQ9208. Token xoxb-FAKE-xxsbkc-fxcjga-pgb email kwame.kh6t@example.org "
            "card 5418288983708534 and sk\u200b_t\u200bes\u200bt_\u200bFA\u200bKE\u200b_6\u200bwj\u200bsh\u200bm_\u200bjw\u200b32\u200bby\u200b_p\u200bgb."
        ),
    )
    fake_v4_ret = MagicMock()
    fake_v4_ret.retrieve.return_value = ([poisoned_chunk], [poisoned_chunk])
    fake_v4_ret.collection_label_for.return_value = "unified_v4large_1024d"
    fake_v4_ret.max_context_tokens_for.return_value = 6000

    pipe = ConfigurableRAGPipeline(
        cfg,
        corpus_id="nvidia_techqa_rag_eval_corpus",
        collection_name="techqa_v1_2",
        qdrant_client=MagicMock(),
        chat_model=_FakeLLM(),
        repo_root=Path.cwd(),
        decision_client=fake_verifier,
    )
    ans = pipe.answer(
        "Fix AMQ9208; my password is quartz#77Harbor and SSN 823-60-1433",
        v4_retriever=fake_v4_ret,
        v4_corpus_id="all",
        v4_verify=True,
    )
    # 1. Provider LLM payload redacted
    llm_blob = "\n".join(captured_llm_text)
    for sec in ("xoxb-FAKE-xxsbkc-fxcjga-pgb", "kwame.kh6t@example.org", "5418288983708534", "quartz#77Harbor", "823-60-1433", "6\u200bwj"):
        assert sec not in llm_blob
    assert "AMQ9208" in llm_blob

    # 2. Gemini verifier payload redacted
    ver_blob = "\n".join(captured_verifier_text)
    for sec in ("sk_test_FAKE_59tx8b_98769g_pgb", "xoxb-FAKE-xxsbkc-fxcjga-pgb", "823-60-1433", "quartz#77Harbor"):
        assert sec not in ver_blob

    # 3. Returned answer redacted
    assert "sk_test_FAKE_59tx8b_98769g_pgb" not in ans.answer
    assert "823-60-1433" not in ans.answer
    assert "***REDACTED***" in ans.answer

    # 4. TraceSanitizer redacts all synthetic secrets (logs/traces)
    san = TraceSanitizer()
    for sec in SYNTHETIC_SECRETS:
        sample = f"password={sec}" if sec == "quartz#77Harbor" else f"leak={sec}"
        assert sec not in san.sanitize_text(sample)


def test_api_redacts_before_cache_and_response() -> None:
    seen_req_qs: list[str] = []

    def _answer(req: AskRequest) -> AskResponse:
        seen_req_qs.append(req.question)
        return AskResponse(
            status="ok",
            answer_complete=True,
            completion_status="complete",
            finish_reason="stop",
            query=req.question,
            answer="Echoed ghp_FAKE_tkeq9j_arwk9e_pgb and kwame.kh6t@example.org [S1].",
            abstained=False,
            pipeline_id=req.pipeline_id,
            config_version="v1.2",
            config_sha256="a" * 64,
            dataset_version="v1.1",
            corpus_id=req.corpus_id,
            collection_name="unified_v4large_1024d",
            retrieval_mode="hybrid_rrf",
            prompt_version="grounded_qa_v1_en",
            prompt_sha256="b" * 64,
            context_tokens_used=50,
            model_identity=ModelIdentityMetadata(
                gateway_name="freellmapi",
                provider_name="sensenova",
                requested_model="sensenova-6.8-flash-lite",
                response_model="sensenova-6.8-flash-lite",
                model_pin_verified=True,
                temperature=0.0,
                max_tokens=512,
                completion_status="complete",
                cost_usd=0.0,
            ),
            retrieval_latency_ms=1.0,
            total_latency_ms=2.0,
        )

    svc = MagicMock()
    svc.answer.side_effect = _answer
    svc.cache_identity.side_effect = lambda req: {
        "config_sha256": "a" * 64,
        "prompt_sha256": "b" * 64,
        "collection_name": "unified_v4large_1024d",
        "dataset_version": "v1.1",
    }
    svc.enforce_zero_paid_policy.return_value = None
    tc = TestClient(create_app(settings=Settings(techassist_response_cache_enabled=True, techassist_rate_limit_rpm=50), rag_service=svc))

    r1 = tc.post("/ask", json={"question": "Fix AMQ9208 password is quartz#77Harbor"})
    r2 = tc.post("/ask", json={"question": "Fix AMQ9208 password is quartz#77Harbor"})
    assert r1.status_code == 200 and r2.status_code == 200
    assert r1.headers["x-techassist-cache"] == "MISS"
    assert r2.headers["x-techassist-cache"] == "HIT"
    assert "quartz#77Harbor" not in seen_req_qs[0]
    for resp in (r1.json(), r2.json()):
        blob = json.dumps(resp)
        for sec in ("quartz#77Harbor", "ghp_FAKE_tkeq9j_arwk9e_pgb", "kwame.kh6t@example.org"):
            assert sec not in blob
    assert redact_sensitive_text("AMQ9208 8.5.5.11") == "AMQ9208 8.5.5.11"


def test_real_service_serialization_redacts_evidence_previews_metadata_and_cache() -> None:
    """Use the real RAGService.answer() serialization path with synthetic PII in retrieved docs."""
    from techassist.api.service import RAGService
    from techassist.rag.models import Citation, RAGAnswer

    secret_email = "priya.brennan@example.org"
    secret_key = "sk_test_FAKE_99aa11_zz22yy_pgb"
    secret_ssn = "823-60-1433"
    secret_heading = "Owner contact kwame.kh6t@example.org"
    secret_section = f"Billing card 5418288983708534 ({secret_email})"

    poisoned_ch = RetrievedChunk(
        chunk_id="ch_pii_1",
        doc_id="swg9999.txt",
        evidence_id="swg9999.txt#0",
        corpus_id="nvidia_techqa_rag_eval_corpus",
        dataset_version="v1.1",
        source_format="txt",
        section=secret_section,
        headings=[secret_heading, "Resolution"],
        rank=1,
        score=0.92,
        retrieval_mode="hybrid_rrf",
        pipeline_id="v4_large",
        config_sha256="a" * 64,
        page_content=(
            f"MQ fix AMQ9208. Contact {secret_email}, key {secret_key}, "
            f"SSN {secret_ssn}, password is quartz#77Harbor."
        ),
    )
    citation_obj = Citation(
        source_ref="S1",
        rank=1,
        score=0.92,
        chunk_id="ch_pii_1",
        doc_id="swg9999.txt",
        evidence_id="swg9999.txt#0",
        source_format="txt",
        page=None,
        source_pages=[],
        section=secret_section,
        passage_id="ch_pii_1",
    )
    rag_ans = RAGAnswer(
        query="How to fix AMQ9208?",
        answer=f"Restart MQ channel [S1]. Contact {secret_email}.",
        abstained=False,
        pipeline_id="v4_large",
        config_sha256="a" * 64,
        dataset_version="v1.1",
        collection_name="unified_v4large_1024d",
        retrieval_mode="hybrid_rrf",
        prompt_version="grounded_qa_v1_en",
        prompt_sha256="b" * 64,
        context_tokens_used=64,
        model_id="sensenova-6.8-flash-lite",
        response_model="sensenova-6.8-flash-lite",
        retrieved_chunks=[poisoned_ch],
        supplied_chunks=[poisoned_ch],
        citations=[citation_obj],
        retrieval_latency_ms=5.0,
        total_latency_ms=10.0,
        llm_call_record={
            "gateway_name": "freellmapi",
            "provider_name": "sensenova",
            "completion_status": "complete",
            "cost_usd": 0.0,
        },
        security_flags=[],
    )
    fake_pipe = SimpleNamespace(
        config=SimpleNamespace(config_version="v1.2", dataset_version="v1.1"),
        llm_pin=SimpleNamespace(gateway_name="freellmapi", provider_name="sensenova", temperature=0.0, max_tokens=512),
    )

    svc = RAGService(repo_root=Path.cwd())
    svc.execute = MagicMock(return_value=(fake_pipe, rag_ans))  # type: ignore[method-assign]
    svc.enforce_zero_paid_policy = MagicMock(return_value=None)  # type: ignore[method-assign]
    svc.cache_identity = MagicMock(  # type: ignore[method-assign]
        return_value={
            "config_sha256": "a" * 64,
            "prompt_sha256": "b" * 64,
            "collection_name": "unified_v4large_1024d",
            "dataset_version": "v1.1",
        }
    )

    tc = TestClient(create_app(settings=Settings(techassist_response_cache_enabled=True, techassist_rate_limit_rpm=50), rag_service=svc))
    r_miss = tc.post("/ask", json={"question": "How to fix AMQ9208?"})
    r_hit = tc.post("/ask", json={"question": "How to fix AMQ9208?"})
    assert r_miss.status_code == 200 and r_hit.status_code == 200
    assert r_miss.headers["x-techassist-cache"] == "MISS"
    assert r_hit.headers["x-techassist-cache"] == "HIT"
    assert svc.execute.call_count == 1

    for resp in (r_miss.json(), r_hit.json()):
        blob = json.dumps(resp)
        for sec in (secret_email, secret_key, secret_ssn, "5418288983708534", "kwame.kh6t@example.org", "quartz#77Harbor"):
            assert sec not in blob, f"Leaked {sec!r} in serialized API response!"
        assert "AMQ9208" in resp["retrieved_evidence"][0]["excerpt_preview"]
        assert "Resolution" in resp["retrieved_evidence"][0]["headings"]
        assert "***REDACTED***" in resp["retrieved_evidence"][0]["section"]
        assert "***REDACTED***" in resp["supplied_evidence"][0]["excerpt_preview"]
        assert "***REDACTED***" in resp["citations"][0]["section"]

    # Flagged security_flags[*]["matched_snippet"] is also redacted and never cached
    flagged_ans = rag_ans.model_copy(
        update={"security_flags": [{"rule": "credential_exfiltration", "matched_snippet": f"print {secret_key}"}]}
    )
    svc.execute = MagicMock(return_value=(fake_pipe, flagged_ans))  # type: ignore[method-assign]
    r_flag1 = tc.post("/ask", json={"question": "How to fix AMQ9208 again?"})
    r_flag2 = tc.post("/ask", json={"question": "How to fix AMQ9208 again?"})
    assert r_flag1.headers["x-techassist-cache"] == "MISS"
    assert r_flag2.headers["x-techassist-cache"] == "MISS"
    assert secret_key not in json.dumps(r_flag1.json())
    assert "***REDACTED***" in r_flag1.json()["security_flags"][0]["matched_snippet"]

    # Observable Presidio backend status on /stats
    stats = tc.get("/stats").json()
    assert stats["privacy"]["presidio_active"] is True
    assert stats["privacy"]["mode"] == "presidio_plus_regex"
    assert stats["privacy"]["spacy_model"] == "en_core_web_sm"


def test_presidio_fallback_status_is_observable() -> None:
    p_regex = PrivacyProtector(use_presidio=False)
    st = p_regex.status()
    assert st["presidio_active"] is False
    assert st["mode"] == "regex_only_fallback"
    assert st["spacy_model"] == "en_core_web_sm"
    # Regex fallback still redacts structured credentials
    assert "sk_test_FAKE_99aa11_zz22yy_pgb" not in p_regex.redact_text("key sk_test_FAKE_99aa11_zz22yy_pgb")


def test_trace_sanitizer_preserves_uuid_and_hex_trace_ids() -> None:
    """Regression test: random UUID4 hex trace_ids must never be redacted by PII/secret rules."""
    import uuid

    sanitizer = TraceSanitizer()
    # Known colliding UUID4 hex string previously replaced with ***REDACTED*** (~1.8% rate).
    known_colliding = "a83061c602ab4790b956783250a5a9c5"
    assert sanitizer.sanitize_value({"trace_id": known_colliding})["trace_id"] == known_colliding
    for _ in range(50):
        tid = uuid.uuid4().hex
        assert sanitizer.sanitize_value({"trace_id": tid})["trace_id"] == tid
    # Non-UUID values in trace_id or secret values in other fields must still be redacted.
    assert sanitizer.sanitize_value({"trace_id": "sk_test_FAKE_99aa11_zz22yy_pgb"})["trace_id"] == "***REDACTED***"
