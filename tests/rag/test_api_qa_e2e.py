"""End-to-end integration tests for TechAssist FastAPI QA endpoints (TASK-READY-02)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import httpx
import numpy as np
import pytest
from fastapi.testclient import TestClient
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from qdrant_client import QdrantClient

from techassist.api.app import create_app
from techassist.api.service import RAGService
from techassist.api.verify_api_e2e import run_live_api_e2e_verification
from techassist.config import Settings, get_settings
from techassist.llm.adapter import ModelPinViolationError, RateLimitExhaustedError
from techassist.llm.models import LLMCallRecord
from techassist.observability.tracer import RAGObservabilityManager
from techassist.rag.pipeline import ConfigurableRAGPipeline


class _StubChatModel:
    """Injectable chat model simulating complete, truncated, empty, or error outcomes."""

    def __init__(
        self,
        reply_text: str = "Set maxConnections to 50 [S1].",
        *,
        finish_reason: str = "stop",
        completion_status: str = "complete",
        raise_exc: Exception | None = None,
    ) -> None:
        self.reply_text = reply_text
        self.finish_reason = finish_reason
        self.completion_status = completion_status
        self.raise_exc = raise_exc
        self.calls: list[Any] = []

    def invoke(self, messages: Any, **_kwargs: Any) -> tuple[AIMessage, LLMCallRecord]:
        self.calls.append(messages)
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
            prompt_tokens=220,
            completion_tokens=45,
            total_tokens=265,
            reasoning_tokens=None,
            visible_answer_tokens=None,
            finish_reason=self.finish_reason,
            completion_status=self.completion_status,  # type: ignore[arg-type]
            latency_ms=35.0,
            cost_usd=0.0,
            status="ok",
        )
        return AIMessage(content=self.reply_text), rec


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


def _build_in_memory_service(
    tmp_path: Path,
    *,
    chat_model: Any,
    seed_pipelines: bool = True,
) -> tuple[RAGService, Path]:
    repo_root = Path(__file__).resolve().parent.parent.parent
    trace_file = tmp_path / "api_traces.jsonl"
    obs_cfg = RAGObservabilityManager.from_yaml(
        repo_root / "configs" / "observability.v1.yaml",
        repo_root=repo_root,
    ).config.model_copy(deep=True)
    obs_cfg.langfuse.enabled = False
    obs = RAGObservabilityManager(
        config=obs_cfg,
        repo_root=repo_root,
        trace_path_override=trace_file,
    )
    qclient = QdrantClient(":memory:")
    service = RAGService(
        repo_root=repo_root,
        qdrant_client=qclient,
        chat_model=chat_model,
        observability=obs,
    )
    if seed_pipelines:
        docs = [
            Document(
                page_content="WebSphere JDBC connection pool maxConnections should be set to 50 for DB2 UDB workloads.",
                metadata={
                    "doc_id": "was_tuning.pdf",
                    "corpus_id": "ibm_redbooks_pdfs",
                    "dataset_version": "v1.1",
                    "source_format": "pdf",
                    "evidence_id": "was_tuning.pdf#page=42",
                    "page": 42,
                    "headings": ["JDBC Connection Pool"],
                    "ocr_applied": False,
                    "source_sha256": "a" * 64,
                },
            )
        ]
        for pid, cfg_rel in (
            ("v0_naive", "configs/v0_naive.yaml"),
            ("v1_baseline", "configs/v1_baseline.yaml"),
        ):
            pipe = ConfigurableRAGPipeline.from_yaml(
                cfg_rel,
                corpus_id="ibm_redbooks_pdfs",
                qdrant_client=qclient,
                chat_model=chat_model,
                observability=obs,
                repo_root=repo_root,
            )
            pipe.indexer.dense_embeddings._model = _DummyDense()
            pipe.indexer.dense_embeddings.cache = None
            if pipe.indexer.sparse_embeddings is not None:
                pipe.indexer.sparse_embeddings._model = _DummySparse()
                pipe.indexer.sparse_embeddings.cache = None
            pipe.config.qdrant.checkpoint_root = str(tmp_path / "cp" / pid)
            pipe.chunk_and_index(docs)
            service._pipelines[(pid, "ibm_redbooks_pdfs", pipe.collection_name)] = pipe
    return service, trace_file


def test_openapi_documents_qa_and_system_endpoints(tmp_path: Path) -> None:
    service, _ = _build_in_memory_service(tmp_path, chat_model=_StubChatModel(), seed_pipelines=False)
    tc = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service))
    resp = tc.get("/openapi.json")
    assert resp.status_code == 200
    spec = resp.json()
    assert {"/health", "/configs", "/corpora", "/ask"}.issubset(spec["paths"].keys())
    ask_op = spec["paths"]["/ask"]["post"]
    for code in ("200", "400", "422", "429", "502", "503"):
        assert code in ask_op["responses"], f"Missing HTTP {code} in OpenAPI /ask docs"
    schemas = spec["components"]["schemas"]
    assert {"AskRequest", "AskResponse", "ErrorDetailResponse", "CorporaResponse"}.issubset(schemas.keys())


def test_corpora_endpoint_lists_isolated_corpora_and_held_out_lock(tmp_path: Path) -> None:
    service, _ = _build_in_memory_service(tmp_path, chat_model=_StubChatModel(), seed_pipelines=False)
    tc = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service))
    resp = tc.get("/corpora")
    assert resp.status_code == 200
    data = resp.json()
    assert data["dataset_version"] == "v1.1"
    ids = {c["corpus_id"]: c for c in data["corpora"]}
    assert set(ids.keys()) == {
        "ibm_watsonx_docs_qa_corpus",
        "nvidia_techqa_rag_eval_corpus",
        "ibm_redbooks_pdfs",
    }
    assert all(c["held_out_locked"] and c["excluded_from_knowledge_index"] for c in ids.values())


@pytest.mark.parametrize("pipeline_id", ["v0_naive", "v1_baseline"])
def test_ask_v0_and_v1_end_to_end_grounded_citations_and_trace(
    tmp_path: Path,
    pipeline_id: str,
) -> None:
    service, trace_file = _build_in_memory_service(tmp_path, chat_model=_StubChatModel())
    tc = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service))

    resp = tc.post(
        "/ask",
        json={
            "question": "What should maxConnections be set to for DB2 UDB?",
            "pipeline_id": pipeline_id,
            "corpus_id": "ibm_redbooks_pdfs",
            "suite_id": "redbooks_eval_v1",
            "split": "dev",
        },
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["status"] == "ok"
    assert body["answer_complete"] is True
    assert body["completion_status"] == "complete"
    assert body["finish_reason"] == "stop"
    assert body["abstained"] is False
    assert body["pipeline_id"] == pipeline_id
    assert body["config_version"] == "v1.1"
    assert body["corpus_id"] == "ibm_redbooks_pdfs"
    assert body["retrieval_mode"] == ("dense" if pipeline_id == "v0_naive" else "hybrid_rrf")
    assert len(body["citations"]) == 1
    assert body["citations"][0]["evidence_id"] == "was_tuning.pdf#page=42"
    assert body["citations"][0]["page"] == 42
    assert len(body["retrieved_evidence"]) == 1
    assert body["retrieved_evidence"][0]["chunk_id"]
    assert body["model_identity"]["requested_model"] == "sensenova-6.8-flash-lite"
    assert body["model_identity"]["response_model"] == "sensenova/sensenova-6.8-flash-lite"
    assert body["model_identity"]["cost_usd"] == 0.0
    assert body["trace_id"]

    traces = [json.loads(ln) for ln in trace_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert any(t["trace_id"] == body["trace_id"] for t in traces)


def test_ask_abstention_path(tmp_path: Path) -> None:
    chat = _StubChatModel(
        reply_text="INSUFFICIENT_EVIDENCE: The provided sources do not specify kernel swap size."
    )
    service, _ = _build_in_memory_service(tmp_path, chat_model=chat)
    tc = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service))

    resp = tc.post(
        "/ask",
        json={
            "question": "What Linux kernel swap size is required?",
            "pipeline_id": "v1_baseline",
            "corpus_id": "ibm_redbooks_pdfs",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["answer_complete"] is True
    assert body["abstained"] is True
    assert body["citations"] == []


def test_ask_enforces_corpus_isolation_validation_and_held_out_protection(tmp_path: Path) -> None:
    service, _ = _build_in_memory_service(tmp_path, chat_model=_StubChatModel())
    tc = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service))

    # Mismatched suite_id vs corpus_id -> HTTP 400
    r_iso = tc.post(
        "/ask",
        json={
            "question": "How do I tune connection pools?",
            "pipeline_id": "v1_baseline",
            "corpus_id": "ibm_redbooks_pdfs",
            "suite_id": "techqa_rag_eval_v1.1",
        },
    )
    assert r_iso.status_code == 400
    assert r_iso.json()["error_code"] == "corpus_isolation_violation"

    # Cross-corpus collection_name -> HTTP 400
    r_col = tc.post(
        "/ask",
        json={
            "question": "How do I tune connection pools?",
            "pipeline_id": "v1_baseline",
            "corpus_id": "ibm_redbooks_pdfs",
            "collection_name": "techassist_v1__ibm_watsonx_docs_qa_corpus__v1_1__abc",
        },
    )
    assert r_col.status_code == 400
    assert r_col.json()["error_code"] == "corpus_isolation_violation"

    # Spoofed unregistered collection matching prefix+corpus heuristic -> HTTP 400
    r_spoof = tc.post(
        "/ask",
        json={
            "question": "How do I tune connection pools?",
            "pipeline_id": "v1_baseline",
            "corpus_id": "ibm_redbooks_pdfs",
            "collection_name": "techassist_v1__ibm_redbooks_pdfs__spoofed",
        },
    )
    assert r_spoof.status_code == 400
    assert r_spoof.json()["error_code"] == "corpus_isolation_violation"

    # Benchmark splits forbid top_k and non-canonical collection_name overrides -> HTTP 400
    for split_name in ("dev", "validation"):
        r_topk = tc.post(
            "/ask",
            json={
                "question": "What should maxConnections be set to?",
                "pipeline_id": "v1_baseline",
                "corpus_id": "ibm_redbooks_pdfs",
                "split": split_name,
                "top_k": 3,
            },
        )
        assert r_topk.status_code == 400
        assert r_topk.json()["error_code"] == "benchmark_override_forbidden"

        r_coll_ovr = tc.post(
            "/ask",
            json={
                "question": "What should maxConnections be set to?",
                "pipeline_id": "v1_baseline",
                "corpus_id": "ibm_redbooks_pdfs",
                "split": split_name,
                "collection_name": "techassist_v1__ibm_redbooks_pdfs__custom",
            },
        )
        assert r_coll_ovr.status_code == 400
        assert r_coll_ovr.json()["error_code"] == "benchmark_override_forbidden"

    # Interactive split permits bounded top_k without benchmark_override_forbidden
    r_inter_topk = tc.post(
        "/ask",
        json={
            "question": "What should maxConnections be set to?",
            "pipeline_id": "v1_baseline",
            "corpus_id": "ibm_redbooks_pdfs",
            "split": "interactive",
            "top_k": 3,
        },
    )
    assert r_inter_topk.status_code == 200

    # Trusted registry resolves all 6 canonical v1.1 collections cleanly
    registry = service._collection_registry
    assert len(registry) == 12
    assert (
        registry[("v0_naive", "nvidia_techqa_rag_eval_corpus")].collection_name
        == "techassist_v0__nvidia_techqa_rag_eval_corpus__v1_1__3b87ce3b"
    )
    assert (
        registry[("v1_baseline", "ibm_watsonx_docs_qa_corpus")].collection_name
        == "techassist_v1__ibm_watsonx_docs_qa_corpus__v1_1__cf01cb6d"
    )

    # Held-out collection name -> HTTP 400 held_out_locked
    r_held_col = tc.post(
        "/ask",
        json={
            "question": "How do I tune connection pools?",
            "pipeline_id": "v1_baseline",
            "corpus_id": "ibm_redbooks_pdfs",
            "collection_name": "techassist_v1__ibm_redbooks_pdfs__held_out",
        },
    )
    assert r_held_col.status_code == 400
    assert r_held_col.json()["error_code"] == "held_out_locked"

    # Held-out split -> HTTP 422 Pydantic validation error
    r_held_split = tc.post(
        "/ask",
        json={
            "question": "How do I tune connection pools?",
            "pipeline_id": "v1_baseline",
            "corpus_id": "ibm_redbooks_pdfs",
            "split": "held_out",
        },
    )
    assert r_held_split.status_code == 422

    # Whitespace question, invalid pipeline_id, invalid corpus_id, or out-of-range top_k -> HTTP 422
    for bad_payload in (
        {"question": "   ", "pipeline_id": "v1_baseline", "corpus_id": "ibm_redbooks_pdfs"},
        {"question": "Valid question?", "pipeline_id": "v2_advanced", "corpus_id": "ibm_redbooks_pdfs"},
        {"question": "Valid question?", "pipeline_id": "v1_baseline", "corpus_id": "unknown_corpus"},
        {"question": "Valid question?", "pipeline_id": "v1_baseline", "corpus_id": "ibm_redbooks_pdfs", "top_k": 99},
    ):
        assert tc.post("/ask", json=bad_payload).status_code == 422


def test_ask_handles_rate_limit_pin_violation_empty_truncated_and_qdrant_errors(tmp_path: Path) -> None:
    req_body = {
        "question": "What should maxConnections be set to?",
        "pipeline_id": "v1_baseline",
        "corpus_id": "ibm_redbooks_pdfs",
    }

    # 1. Rate-limit exhaustion -> HTTP 429 (zero fallback)
    s_rl, _ = _build_in_memory_service(
        tmp_path / "rl",
        chat_model=_StubChatModel(raise_exc=RateLimitExhaustedError("429 exhausted")),
    )
    r_rl = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=s_rl)).post("/ask", json=req_body)
    assert r_rl.status_code == 429
    assert r_rl.json()["error_code"] == "rate_limit_exhausted"
    assert r_rl.json()["retryable"] is True

    # 2. Silent model substitution -> HTTP 502
    s_pin, _ = _build_in_memory_service(
        tmp_path / "pin",
        chat_model=_StubChatModel(raise_exc=ModelPinViolationError("model substituted")),
    )
    r_pin = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=s_pin)).post("/ask", json=req_body)
    assert r_pin.status_code == 502
    assert r_pin.json()["error_code"] == "model_pin_violation"

    # 3. Empty generation -> HTTP 502
    s_emp, _ = _build_in_memory_service(
        tmp_path / "emp",
        chat_model=_StubChatModel(reply_text="   ", completion_status="empty"),
    )
    r_emp = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=s_emp)).post("/ask", json=req_body)
    assert r_emp.status_code == 502
    assert r_emp.json()["error_code"] == "empty_generation"

    # 4. Truncated response -> HTTP 200 with explicit truncated status & warning (never status=ok!)
    s_trunc, _ = _build_in_memory_service(
        tmp_path / "trunc",
        chat_model=_StubChatModel(
            reply_text="Partial answer cut mid-sentence [S1",
            finish_reason="length",
            completion_status="truncated",
        ),
    )
    r_trunc = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=s_trunc)).post("/ask", json=req_body)
    assert r_trunc.status_code == 200
    tb = r_trunc.json()
    assert tb["status"] == "truncated"
    assert tb["answer_complete"] is False
    assert tb["completion_status"] == "truncated"
    assert tb["finish_reason"] == "length"
    assert tb["warnings"]

    # 5. Missing Qdrant collection -> HTTP 503 collection_not_found
    s_miss, _ = _build_in_memory_service(tmp_path / "miss", chat_model=_StubChatModel(), seed_pipelines=False)
    pipe_miss = ConfigurableRAGPipeline.from_yaml(
        "configs/v1_baseline.yaml",
        corpus_id="ibm_redbooks_pdfs",
        qdrant_client=s_miss._qdrant_client,
        chat_model=s_miss._chat_model,
        repo_root=s_miss.repo_root,
    )
    s_miss._pipelines[("v1_baseline", "ibm_redbooks_pdfs", pipe_miss.collection_name)] = pipe_miss
    r_miss = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=s_miss)).post("/ask", json=req_body)
    assert r_miss.status_code == 503
    assert r_miss.json()["error_code"] == "collection_not_found"

    # 6. Qdrant unreachable -> HTTP 503 qdrant_unavailable
    class _DownQdrant:
        def collection_exists(self, _name: str) -> bool:
            raise ConnectionError("Qdrant connection refused")

    s_down, _ = _build_in_memory_service(tmp_path / "down", chat_model=_StubChatModel(), seed_pipelines=False)
    pipe_down = ConfigurableRAGPipeline.from_yaml(
        "configs/v1_baseline.yaml",
        corpus_id="ibm_redbooks_pdfs",
        qdrant_client=QdrantClient(":memory:"),
        chat_model=s_down._chat_model,
        repo_root=s_down.repo_root,
    )
    pipe_down.indexer.client = _DownQdrant()  # type: ignore[assignment]
    s_down._pipelines[("v1_baseline", "ibm_redbooks_pdfs", pipe_down.collection_name)] = pipe_down
    r_down = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=s_down)).post("/ask", json=req_body)
    assert r_down.status_code == 503
    assert r_down.json()["error_code"] == "qdrant_unavailable"


@pytest.mark.live_inference
def test_live_qdrant_and_pinned_llm_end_to_end(tmp_path: Path) -> None:
    """Execute actual HTTP QA integration against live Docker Qdrant + pinned FreeLLMAPI."""
    settings = get_settings()
    if settings.freellmapi_api_key is None:
        pytest.skip("FREELLMAPI_API_KEY not configured for live E2E test.")
    try:
        qr = httpx.get(f"{settings.qdrant_url.rstrip('/')}/healthz", timeout=2.0)
        if qr.status_code != 200:
            pytest.skip("Live Qdrant not healthy on configured URL.")
        mr = httpx.get(
            "http://127.0.0.1:3001/v1/models",
            headers={"Authorization": f"Bearer {settings.freellmapi_api_key.get_secret_value()}"},
            timeout=3.0,
        )
        if mr.status_code != 200:
            pytest.skip("FreeLLMAPI gateway not reachable.")
    except httpx.HTTPError:
        pytest.skip("Live Qdrant or FreeLLMAPI service unavailable in this environment.")

    repo_root = Path(__file__).resolve().parent.parent.parent
    report = run_live_api_e2e_verification(
        repo_root=repo_root,
        output_path=tmp_path / "api_qa_e2e_live.json",
    )
    assert report["generator_model_id"] == "sensenova-6.8-flash-lite"
    assert report["all_traces_persisted_in_jsonl"] is True
    assert report["total_cost_usd"] == 0.0
    assert len(report["live_qa_runs"]) == 3
    assert all(r["http_status"] == 200 for r in report["live_qa_runs"])


@pytest.mark.parametrize("pipeline_id", ["v0_naive", "v1_baseline", "v1_2_fixed", "v2_doc2"])
def test_phase9_api_eval_parity(tmp_path, pipeline_id):
    from qdrant_client import models

    from techassist.api.schemas import AskRequest
    from techassist.evaluation.phase9a_runner import evaluate_dev_question

    model = _StubChatModel()
    service, trace_path = _build_in_memory_service(tmp_path, chat_model=model, seed_pipelines=False)
    from techassist.evaluation.splits_guard import load_suite_questions
    from techassist.evaluation.verify_eval_config import load_eval_config
    cfg = load_eval_config(service.repo_root / "configs/eval.v1.yaml")
    q = next(q for q in load_suite_questions(cfg.suites["redbooks_eval_v1"], "dev", repo_root=service.repo_root)
             if q.question_id == "RB_Q013")
    req = AskRequest(question=q.question, pipeline_id=pipeline_id,
                     corpus_id="ibm_redbooks_pdfs", suite_id="redbooks_eval_v1", split="dev")
    pipe = service.get_pipeline(req)
    client = pipe.indexer.client
    is_v2 = pipeline_id == "v2_doc2"
    size = 1024 if is_v2 else 384
    vectors = {"dense": models.VectorParams(size=size, distance=models.Distance.COSINE)}
    sparse_vectors = {"sparse": models.SparseVectorParams()} if pipeline_id not in ("v0_naive", "v2_doc2") else None
    client.create_collection(pipe.collection_name, vectors_config=vectors, sparse_vectors_config=sparse_vectors)
    doc_id, page = q.reference_pages[0]
    meta = {"doc_id": doc_id, "corpus_id": req.corpus_id,
            "dataset_version": "v1.1", "source_format": "pdf", "evidence_id": f"{doc_id}#page={page}",
            "chunk_id": f"{doc_id}#page={page}::phase9fixture", "page": page, "headings": []}
    vector = {"dense": [1.0] + [0.0]*(size-1)}
    if sparse_vectors:
        vector["sparse"] = models.SparseVector(indices=[1], values=[1.0])
    client.upsert(pipe.collection_name, [models.PointStruct(id=1, vector=vector,
        payload={"metadata": meta, "page_content": q.oracle_contexts[0]})])
    if is_v2:
        client.upsert(pipe.collection_name, [
            models.PointStruct(id=2, vector=vector, payload={
                "metadata": {**meta, "chunk_id": meta["chunk_id"] + "-duplicate-page"},
                "page_content": "Different material on the same page."}),
            models.PointStruct(id=3, vector=vector, payload={
                "metadata": {**meta, "chunk_id": meta["chunk_id"] + "-next-page",
                             "page": page + 1, "evidence_id": f"{doc_id}#page={page + 1}"},
                "page_content": "Different material on the next page."}),
        ])
        pipe.indexer.__dict__["voyage"] = SimpleNamespace(embed_query=lambda _: vector["dense"])
    else:
        pipe.indexer.dense_embeddings.embed_query = lambda _: vector["dense"]
        if sparse_vectors:
            pipe.indexer.sparse_embeddings.embed_query = lambda _: SimpleNamespace(indices=[1], values=[1.0])
    offline = evaluate_dev_question(service, q, pipeline_id, req.corpus_id)
    assert offline["packed_coverage"]["passage_labels_available"] is False
    assert offline["packed_coverage"]["passage_label_hits"] is None
    assert offline["packed_coverage"]["passage_sufficiency"] == "unverified"
    resp = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service)).post("/ask", json=req.model_dump())
    assert resp.status_code == 200, resp.text
    api = resp.json()
    assert api["config_sha256"] == offline["configuration_sha256"]
    assert api["prompt_sha256"] == offline["prompt_sha256"]
    assert api["packed_context_sha256"] == offline["packed_context_sha256"]
    assert api["candidate_chunk_ids"] == offline["candidate_chunk_ids"]
    if is_v2:
        assert len(api["candidate_chunk_ids"]) == 3
        assert api["retrieved_count"] == 2
    assert [c["chunk_id"] for c in api["retrieved_evidence"]] == offline["retrieved_chunk_ids"]
    assert [c["chunk_id"] for c in api["supplied_evidence"]] == offline["supplied_chunk_ids"]
    assert [c["chunk_id"] for c in api["citations"]] == [c["chunk_id"] for c in offline["citations"]]
    assert api["answer"] == offline["answer"]
    assert model.calls[0] == model.calls[1]
    assert trace_path.is_file()


@pytest.mark.parametrize("error_type,http_code,error_code", [
    ("limit", 400, "query_token_limit"),
    ("timeout", 504, "provider_timeout"),
    ("upstream", 502, "provider_unavailable"),
])
def test_phase9_runtime_error_and_failed_trace(tmp_path, error_type, http_code, error_code):
    from techassist.chunking.chunker import EmbeddingTruncationError
    from techassist.llm.adapter import ProviderTimeoutError, ProviderUnavailableError
    errors = {"limit": EmbeddingTruncationError, "timeout": ProviderTimeoutError,
              "upstream": ProviderUnavailableError}
    model = _StubChatModel(raise_exc=errors[error_type]("internal secret"))
    service, trace_path = _build_in_memory_service(tmp_path, chat_model=model)
    if error_type == "limit":
        pipe = service._pipelines[("v1_baseline", "ibm_redbooks_pdfs", service._lookup_trusted_entry("v1_baseline", "ibm_redbooks_pdfs").collection_name)]
        def fail(*_args, **_kwargs):
            raise EmbeddingTruncationError("internal secret")
        pipe.indexer.retrieve = fail
    result = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service)).post("/ask", json={
        "question":"What should maxConnections be set to?", "pipeline_id":"v1_baseline",
        "corpus_id":"ibm_redbooks_pdfs",
    })
    assert result.status_code == http_code
    assert result.json()["error_code"] == error_code
    assert "internal secret" not in result.text
    trace = json.loads(trace_path.read_text().splitlines()[-1])
    assert any(span["status"] == "error" for span in trace["spans"])


def test_phase9_empty_supplied_evidence_is_not_retrieved_fallback(tmp_path):
    model = _StubChatModel(reply_text="Should never be called")
    service, trace_path = _build_in_memory_service(tmp_path, chat_model=model)
    pipe = service._pipelines[("v1_baseline", "ibm_redbooks_pdfs", service._lookup_trusted_entry("v1_baseline", "ibm_redbooks_pdfs").collection_name)]
    pipe.config.generation.max_context_tokens = 1
    resp = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service)).post("/ask", json={
        "question":"What should maxConnections be set to?", "pipeline_id":"v1_baseline",
        "corpus_id":"ibm_redbooks_pdfs",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["retrieved_count"] > 0
    assert data["supplied_count"] == 0 and data["supplied_evidence"] == []
    assert data["abstained"]
    assert data["citations"] == [] and data["invalid_citation_refs"] == []
    assert model.calls == []
    trace = json.loads(trace_path.read_text().splitlines()[-1])
    packed = next(span for span in trace["spans"] if span["stage"] == "context_assembly")
    gen = next(span for span in trace["spans"] if span["stage"] == "generation")
    assert packed["attributes"]["supplied_chunk_ids"] == []
    assert gen["attributes"]["skipped_llm_call"] is True


def test_phase9_substantive_answer_without_supplied_evidence_fails_and_traces(tmp_path):
    service, _trace_path = _build_in_memory_service(
        tmp_path, chat_model=_StubChatModel(reply_text="Set maxConnections to 4.")
    )
    pipe = service._pipelines[("v1_baseline", "ibm_redbooks_pdfs", service._lookup_trusted_entry("v1_baseline", "ibm_redbooks_pdfs").collection_name)]
    orig_answer = pipe.answer

    def _fake_ungrounded(question, **kwargs):
        res = orig_answer(question, **kwargs)
        return res.model_copy(
            update={"supplied_chunks": [], "abstained": False, "answer": "Set maxConnections to 4."}
        )

    pipe.answer = _fake_ungrounded
    resp = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service)).post("/ask", json={
        "question": "What should maxConnections be set to?", "pipeline_id": "v1_baseline",
        "corpus_id": "ibm_redbooks_pdfs",
    })
    assert resp.status_code == 502
    assert resp.json()["error_code"] == "ungrounded_generation"


def test_pre_pipeline_failures_emit_error_traces(tmp_path):
    service, trace_path = _build_in_memory_service(
        tmp_path, chat_model=_StubChatModel(reply_text="unused")
    )
    client = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service))

    # 1. Corpus isolation violation
    r1 = client.post("/ask", json={
        "question": "What should maxConnections be set to?",
        "pipeline_id": "v1_baseline",
        "corpus_id": "ibm_redbooks_pdfs",
        "suite_id": "watsonx_docs_qa_v1.1",
    })
    assert r1.status_code == 400
    assert r1.json()["error_code"] == "corpus_isolation_violation"
    t1 = json.loads(trace_path.read_text().splitlines()[-1])
    assert t1["spans"][-1]["stage"] == "validation"
    assert t1["spans"][-1]["status"] == "error"
    assert t1["spans"][-1]["error"] == "corpus_isolation_violation"

    # 2. Missing collection after lookup
    pipe = service._pipelines[("v1_baseline", "ibm_redbooks_pdfs", service._lookup_trusted_entry("v1_baseline", "ibm_redbooks_pdfs").collection_name)]
    pipe.indexer.client.delete_collection(pipe.collection_name)
    r2 = client.post("/ask", json={
        "question": "What should maxConnections be set to?",
        "pipeline_id": "v1_baseline",
        "corpus_id": "ibm_redbooks_pdfs",
    })
    assert r2.status_code == 503
    assert r2.json()["error_code"] == "collection_not_found"
    t2 = json.loads(trace_path.read_text().splitlines()[-1])
    assert t2["spans"][-1]["stage"] == "retrieval"
    assert t2["spans"][-1]["status"] == "error"
    assert t2["spans"][-1]["error"] == "collection_not_found"


def test_v2_chunk_and_index_fails_explicitly_as_query_only(tmp_path):
    from qdrant_client import QdrantClient

    from techassist.rag.pipeline import ConfigurableRAGPipeline

    pipe = ConfigurableRAGPipeline.from_yaml(
        "configs/v2_doc2.yaml",
        corpus_id="ibm_redbooks_pdfs",
        qdrant_client=QdrantClient(":memory:"),
    )
    with pytest.raises(ValueError, match="query-only"):
        pipe.chunk_and_index([])


def test_service_deduplicates_default_and_explicit_canonical_collection_key(tmp_path):
    from techassist.api.schemas import AskRequest

    service, _ = _build_in_memory_service(tmp_path, chat_model=_StubChatModel())
    trusted = service._lookup_trusted_entry("v1_baseline", "ibm_redbooks_pdfs")
    p_default = service.get_pipeline(
        AskRequest(question="What is X?", pipeline_id="v1_baseline", corpus_id="ibm_redbooks_pdfs")
    )
    p_explicit = service.get_pipeline(
        AskRequest(
            question="What is X?",
            pipeline_id="v1_baseline",
            corpus_id="ibm_redbooks_pdfs",
            collection_name=trusted.collection_name,
        )
    )
    assert p_default is p_explicit


def test_ask_defaults_to_v1_2_fixed_p0_en_and_supports_p0_replay(tmp_path):
    from qdrant_client import models

    from techassist.api.schemas import AskRequest
    from techassist.evaluation.models import EvalQuestion
    from techassist.evaluation.phase9a_runner import evaluate_dev_question
    from techassist.rag.prompts import (
        PROMPT_VERSION,
        compute_prompt_sha256,
        compute_prompt_variant_sha256,
    )

    req_default = AskRequest(question="What should maxConnections be set to?")
    assert req_default.pipeline_id == "v4_large"
    assert req_default.corpus_id == "all"
    assert req_default.prompt_variant == "P0_en"

    model = _StubChatModel()
    service, _ = _build_in_memory_service(tmp_path, chat_model=model, seed_pipelines=False)
    pipe = service.get_pipeline(
        AskRequest(
            question="What should maxConnections be set to?",
            pipeline_id="v1_2_fixed",
            corpus_id="ibm_redbooks_pdfs",
            suite_id="redbooks_eval_v1",
            split="dev",
        )
    )
    client = pipe.indexer.client
    size = 384
    client.create_collection(
        pipe.collection_name,
        vectors_config={"dense": models.VectorParams(size=size, distance=models.Distance.COSINE)},
        sparse_vectors_config={"sparse": models.SparseVectorParams()},
    )
    vec = {"dense": [1.0] + [0.0] * (size - 1), "sparse": models.SparseVector(indices=[1], values=[1.0])}
    client.upsert(
        pipe.collection_name,
        [
            models.PointStruct(
                id=1,
                vector=vec,
                payload={
                    "metadata": {
                        "doc_id": "was_tuning.pdf",
                        "corpus_id": "ibm_redbooks_pdfs",
                        "dataset_version": "v1.1",
                        "source_format": "pdf",
                        "evidence_id": "was_tuning.pdf#page=42",
                        "chunk_id": "was_tuning.pdf#page=42::default-test",
                        "page": 42,
                        "headings": [],
                    },
                    "page_content": "Set maxConnections to 50.",
                },
            )
        ],
    )
    pipe.indexer.dense_embeddings.embed_query = lambda _: vec["dense"]
    pipe.indexer.sparse_embeddings.embed_query = lambda _: SimpleNamespace(indices=[1], values=[1.0])

    tc = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service))
    # Explicit v1_2_fixed + omitted prompt_variant still uses P0_en and matches evaluator parity
    r_default = tc.post(
        "/ask",
        json={
            "question": "What should maxConnections be set to?",
            "pipeline_id": "v1_2_fixed",
            "corpus_id": "ibm_redbooks_pdfs",
            "suite_id": "redbooks_eval_v1",
            "split": "dev",
        },
    )
    assert r_default.status_code == 200, r_default.text
    b_default = r_default.json()
    assert b_default["pipeline_id"] == "v1_2_fixed"
    assert b_default["prompt_version"] == "grounded_qa_v1_en"
    assert b_default["prompt_sha256"] == compute_prompt_variant_sha256("P0_en")
    assert b_default["prompt_sha256"] != compute_prompt_sha256()

    q = EvalQuestion(
        question_id="DEF_Q1",
        suite_id="redbooks_eval_v1",
        split="dev",
        question="What should maxConnections be set to?",
        reference_doc_ids=["was_tuning.pdf"],
        reference_pages=[("was_tuning.pdf", 42)],
        reference_answer="Set maxConnections to 50.",
    )
    offline_default = evaluate_dev_question(service, q, "v1_2_fixed", "ibm_redbooks_pdfs")
    assert offline_default["prompt_variant"] == "P0_en"
    assert offline_default["prompt_version"] == b_default["prompt_version"]
    assert offline_default["prompt_sha256"] == b_default["prompt_sha256"]
    assert offline_default["packed_context_sha256"] == b_default["packed_context_sha256"]

    # Explicit P0 replay uses exact frozen P0 hash without duplicating cached pipeline
    cache_size_before = len(service._pipelines)
    r_p0 = tc.post(
        "/ask",
        json={
            "question": "What should maxConnections be set to?",
            "pipeline_id": "v1_2_fixed",
            "corpus_id": "ibm_redbooks_pdfs",
            "suite_id": "redbooks_eval_v1",
            "split": "dev",
            "prompt_variant": "P0",
        },
    )
    assert r_p0.status_code == 200, r_p0.text
    b_p0 = r_p0.json()
    assert b_p0["prompt_version"] == PROMPT_VERSION
    assert b_p0["prompt_sha256"] == compute_prompt_sha256()
    assert len(service._pipelines) == cache_size_before

    offline_p0 = evaluate_dev_question(service, q, "v1_2_fixed", "ibm_redbooks_pdfs", prompt_variant="P0")
    assert offline_p0["prompt_sha256"] == compute_prompt_sha256()


class _StubDecisionClient:
    """Offline stand-in for GeminiDecisionsClient supporting rerank, gate, and fault injection."""

    def __init__(self, *, prob: float = 0.80, rerank_exc: Exception | None = None, gate_exc: Exception | None = None) -> None:
        self.prob = prob
        self.rerank_exc = rerank_exc
        self.gate_exc = gate_exc
        self.calls: list[str] = []

    def decide(self, *, input_text: str, questions: dict[str, Any]) -> dict[str, Any]:
        if "sufficient" in questions:
            self.calls.append("gate")
            if self.gate_exc is not None:
                raise self.gate_exc
            return {"answers": {"sufficient": {"type": "noul", "noul": self.prob}}, "from_cache": True}
        self.calls.append("rerank")
        if self.rerank_exc is not None:
            raise self.rerank_exc
        answers = {
            k: {"type": "score", "score": float(len(questions) - i) / max(1, len(questions)) * 3.0}
            for i, k in enumerate(questions)
        }
        return {"answers": answers, "from_cache": True}


def _seed_v2_techqa_in_memory(tmp_path: Path, *, chat_model: Any, decision_client: Any) -> tuple[RAGService, Path]:
    from qdrant_client import models

    from techassist.api.schemas import AskRequest

    repo_root = Path(__file__).resolve().parent.parent.parent
    trace_file = tmp_path / "v3_traces.jsonl"
    obs_cfg = RAGObservabilityManager.from_yaml(
        repo_root / "configs" / "observability.v1.yaml", repo_root=repo_root
    ).config.model_copy(deep=True)
    obs_cfg.langfuse.enabled = False
    obs = RAGObservabilityManager(config=obs_cfg, repo_root=repo_root, trace_path_override=trace_file)
    qclient = QdrantClient(":memory:")
    service = RAGService(
        repo_root=repo_root,
        qdrant_client=qclient,
        chat_model=chat_model,
        observability=obs,
        decision_client=decision_client,
    )
    pipe = service.get_pipeline(
        AskRequest(question="Why fails?", pipeline_id="v3_gated", corpus_id="nvidia_techqa_rag_eval_corpus", split="dev")
    )
    size = 1024
    vec = {"dense": [1.0] + [0.0] * (size - 1)}
    qclient.create_collection(
        pipe.collection_name,
        vectors_config={"dense": models.VectorParams(size=size, distance=models.Distance.COSINE)},
    )
    base_meta = {
        "doc_id": "swg21984588.txt",
        "corpus_id": "nvidia_techqa_rag_eval_corpus",
        "dataset_version": "v1.1",
        "source_format": "txt",
        "headings": [],
    }
    qclient.upsert(
        pipe.collection_name,
        [
            models.PointStruct(
                id=1,
                vector=vec,
                payload={
                    "metadata": {**base_meta, "chunk_id": "swg21984588.txt::c1", "evidence_id": "e1", "section": "Overview"},
                    "page_content": "MQ pattern shows 8.0.0.2 instead of 8.0.0.4.",
                },
            ),
            models.PointStruct(
                id=2,
                vector=vec,
                payload={
                    "metadata": {**base_meta, "chunk_id": "swg21984588.txt::c2", "evidence_id": "e2", "section": "Resolving The Problem"},
                    "page_content": "Use the maintenance.py lifecycle script to install 8.0.0.4.",
                },
            ),
            models.PointStruct(
                id=3,
                vector=vec,
                payload={
                    "metadata": {
                        **base_meta,
                        "doc_id": "swg29999999.txt",
                        "chunk_id": "swg29999999.txt::c1",
                        "evidence_id": "e3",
                        "section": "Overview",
                    },
                    "page_content": "Unrelated overview text.",
                },
            ),
        ],
    )
    pipe.indexer.__dict__["voyage"] = SimpleNamespace(embed_query=lambda _: vec["dense"])
    return service, trace_file


def test_v3_sibling_budget_inserts_missing_answer_sections_and_dedups() -> None:
    from techassist.rag.models import RetrievedChunk
    from techassist.rag.v2_retrieval import expand_target_section_siblings_budget

    def _mk(cid: str, did: str, sec: str, text: str, rank: int, score: float) -> RetrievedChunk:
        return RetrievedChunk(
            chunk_id=cid, doc_id=did, evidence_id=cid, corpus_id="nvidia_techqa_rag_eval_corpus",
            dataset_version="v1.1", source_format="txt", section=sec, rank=rank, score=score,
            retrieval_mode="hybrid_rrf", pipeline_id="v2_doc2", config_sha256="0" * 64, page_content=text,
        )

    c_ov = _mk("d1::1", "d1.txt", "Overview", "Symptom text", 1, 0.9)
    c_other = _mk("d2::1", "d2.txt", "Overview", "Other doc", 2, 0.8)
    c_ans = _mk("d1::2", "d1.txt", "Answer", "Exact fix here", 3, 0.5)
    c_ans_dup = _mk("d1::3", "d1.txt", "Answer", "Exact fix here", 4, 0.4)
    c_cause = _mk("d1::4", "d1.txt", "Cause", "Root cause here", 5, 0.3)

    expanded, n_add = expand_target_section_siblings_budget(
        [c_ov, c_other],
        {"d1.txt": [c_ov, c_ans, c_ans_dup, c_cause], "d2.txt": [c_other]},
        rank_limit=1,
    )
    assert n_add == 2
    assert [c.chunk_id for c in expanded] == ["d1::1", "d1::2", "d1::4", "d2::1"]
    assert [c.rank for c in expanded] == [1, 2, 3, 4]


def test_v3_gated_short_circuits_below_tau_without_llm_call(tmp_path: Path) -> None:
    from techassist.rag.v2_retrieval import V3_GATE_TAU

    model = _StubChatModel(reply_text="Should never be called [S1].")
    decision = _StubDecisionClient(prob=0.20)
    service, trace_file = _seed_v2_techqa_in_memory(tmp_path, chat_model=model, decision_client=decision)
    tc = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service))

    resp = tc.post(
        "/ask",
        json={"question": "Why does MQ pattern show 8.0.0.2?", "pipeline_id": "v3_gated", "corpus_id": "nvidia_techqa_rag_eval_corpus", "split": "dev"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["pipeline_id"] == "v3_gated"
    assert body["abstained"] is True
    assert body["answer"].startswith("INSUFFICIENT_EVIDENCE:")
    assert body["model_identity"]["cost_usd"] == 0.0
    assert model.calls == []
    assert decision.calls == ["rerank", "gate"]

    trace = json.loads(trace_file.read_text(encoding="utf-8").splitlines()[-1])
    gate_span = next(s for s in trace["spans"] if s["stage"] == "sufficiency_gate")
    gen_span = next(s for s in trace["spans"] if s["stage"] == "generation")
    assert gate_span["attributes"]["gate_p_sufficient"] == 0.20
    assert gate_span["attributes"]["gate_tau"] == V3_GATE_TAU
    assert gate_span["attributes"]["gate_decision"] == "insufficient"
    assert gen_span["attributes"]["skipped_llm_call"] is True


@pytest.mark.parametrize(
    "where,exc_msg,expected_http,expected_code,expected_stage",
    [
        ("rerank", "HTTP 429 quota exceeded", 429, "rate_limit_exhausted", "retrieval"),
        ("gate", "HTTP 429 rate limit", 429, "rate_limit_exhausted", "sufficiency_gate"),
        ("gate", "Read timeout exceeded", 504, "provider_timeout", "sufficiency_gate"),
        ("gate", "GEMINI_API_KEY is not set", 502, "provider_unavailable", "sufficiency_gate"),
    ],
)
def test_v3_gated_provider_errors_never_treated_as_unanswerable(
    tmp_path: Path, where: str, exc_msg: str, expected_http: int, expected_code: str, expected_stage: str
) -> None:
    model = _StubChatModel()
    decision = _StubDecisionClient(
        rerank_exc=RuntimeError(exc_msg) if where == "rerank" else None,
        gate_exc=RuntimeError(exc_msg) if where == "gate" else None,
    )
    service, trace_file = _seed_v2_techqa_in_memory(tmp_path, chat_model=model, decision_client=decision)
    tc = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service))

    resp = tc.post(
        "/ask",
        json={"question": "Why does MQ pattern show 8.0.0.2?", "pipeline_id": "v3_gated", "corpus_id": "nvidia_techqa_rag_eval_corpus", "split": "dev"},
    )
    assert resp.status_code == expected_http, resp.text
    assert resp.json()["error_code"] == expected_code
    assert model.calls == []
    trace = json.loads(trace_file.read_text(encoding="utf-8").splitlines()[-1])
    err_span = trace["spans"][-1]
    assert err_span["stage"] == expected_stage
    assert err_span["status"] == "error"


def test_v3_gated_api_eval_parity_and_shared_v2_cache(tmp_path: Path) -> None:
    from techassist.api.schemas import AskRequest
    from techassist.evaluation.models import EvalQuestion
    from techassist.evaluation.phase9a_runner import evaluate_dev_question
    from techassist.rag.v2_retrieval import V3_GATE_TAU

    model = _StubChatModel(reply_text="Use maintenance.py [S2].")
    decision = _StubDecisionClient(prob=0.82)
    service, _ = _seed_v2_techqa_in_memory(tmp_path, chat_model=model, decision_client=decision)

    # Confirm v3_gated and v2_doc2 share the exact same cached pipeline object
    p_v3 = service.get_pipeline(AskRequest(question="What is the fix?", pipeline_id="v3_gated", corpus_id="nvidia_techqa_rag_eval_corpus"))
    p_v2 = service.get_pipeline(AskRequest(question="What is the fix?", pipeline_id="v2_doc2", corpus_id="nvidia_techqa_rag_eval_corpus"))
    assert p_v3 is p_v2

    q = EvalQuestion(
        question_id="V3_PAR_Q1",
        suite_id="techqa_rag_eval_v1.1",
        split="dev",
        question="Why does MQ pattern show 8.0.0.2?",
        reference_doc_ids=["swg21984588.txt"],
        reference_answer="Use maintenance.py.",
    )
    offline = evaluate_dev_question(service, q, "v3_gated", "nvidia_techqa_rag_eval_corpus")
    resp = TestClient(create_app(Settings(_env_file=None), allow_legacy_pipelines=True, rag_service=service)).post(
        "/ask",
        json={"question": q.question, "pipeline_id": "v3_gated", "corpus_id": "nvidia_techqa_rag_eval_corpus", "suite_id": "techqa_rag_eval_v1.1", "split": "dev"},
    )
    assert resp.status_code == 200, resp.text
    api = resp.json()
    assert api["pipeline_id"] == "v3_gated"
    assert api["prompt_sha256"] == offline["prompt_sha256"]
    assert api["packed_context_sha256"] == offline["packed_context_sha256"]
    assert [c["chunk_id"] for c in api["retrieved_evidence"]] == offline["retrieved_chunk_ids"]
    assert [c["chunk_id"] for c in api["supplied_evidence"]] == offline["supplied_chunk_ids"]
    assert api["abstained"] == offline["abstained"] is False
    assert offline["gate_p_sufficient"] == 0.82
    assert offline["gate_tau"] == V3_GATE_TAU
    assert offline["gate_decision"] == "sufficient"
    # Sibling expansion pulled Resolving The Problem chunk right after Overview chunk
    assert "swg21984588.txt::c2" in offline["supplied_chunk_ids"]
