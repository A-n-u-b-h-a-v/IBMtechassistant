"""Focused offline tests for opt-in v4_large and unified corpus_id='all' retrieval."""

from __future__ import annotations

import json
import math
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import httpx
import pytest

from techassist.api.schemas import AskRequest
from techassist.api.service import (
    BenchmarkOverrideForbiddenError,
    CorpusIsolationViolationError,
    HeldOutProtectionError,
    RAGService,
)
from techassist.indexing.embeddings import SQLiteEmbeddingCache
from techassist.llm.adapter import (
    ProviderTimeoutError,
    ProviderUnavailableError,
    RateLimitExhaustedError,
)
from techassist.rag.v4_retrieval import (
    V4_LARGE_COLLECTIONS,
    V4LargeUnifiedRetriever,
    VoyageLargeQueryEmbedder,
)


def _unit_vec(seed: float = 1.0, dim: int = 1024) -> list[float]:
    raw = [seed if i == 0 else 0.0 for i in range(dim)]
    norm = math.sqrt(sum(x * x for x in raw))
    return [x / norm for x in raw]


def test_embedder_caches_and_fails_explicitly(tmp_path: Path) -> None:
    calls = 0

    def handler(req: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        body = json.loads(req.content)
        assert body["model"] == "voyage-4-large"
        assert body["input_type"] == "query"
        assert body["output_dimension"] == 1024
        return httpx.Response(200, json={"data": [{"index": 0, "embedding": _unit_vec()}]})

    cache = SQLiteEmbeddingCache(tmp_path / "emb.sqlite")
    emb = VoyageLargeQueryEmbedder(
        api_key="test-key", cache=cache, transport=httpx.MockTransport(handler)
    )
    v1 = emb.embed_query("WebSphere MQ error")
    v2 = emb.embed_query("WebSphere MQ error")
    assert len(v1) == 1024 and v1 == v2
    assert calls == 1  # second lookup hit SQLite cache

    emb_429 = VoyageLargeQueryEmbedder(
        api_key="test-key",
        transport=httpx.MockTransport(lambda _: httpx.Response(429, text="rate limited")),
    )
    with pytest.raises(RateLimitExhaustedError):
        emb_429.embed_query("q")

    def raise_timeout(_: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timeout")

    emb_to = VoyageLargeQueryEmbedder(
        api_key="test-key", transport=httpx.MockTransport(raise_timeout)
    )
    with pytest.raises(ProviderTimeoutError):
        emb_to.embed_query("q")

    emb_missing = VoyageLargeQueryEmbedder(api_key="", repo_root=tmp_path)
    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("VOYAGE_API_KEY", raising=False)
        with pytest.raises(ProviderUnavailableError):
            emb_missing.embed_query("q")


def _fake_point(
    cid: str,
    doc_id: str,
    corpus_id: str,
    text: str,
    fmt: str = "txt",
    page: int | None = None,
    score: float = 0.9,
):
    return SimpleNamespace(
        id=cid,
        score=score,
        payload={
            "page_content": text,
            "metadata": {
                "chunk_id": cid,
                "doc_id": doc_id,
                "evidence_id": f"{doc_id}#0",
                "corpus_id": corpus_id,
                "dataset_version": "v1.1",
                "source_format": fmt,
                "page": page,
                "source_pages": [page] if page is not None else [],
                "section": "Answer",
                "passage_id": cid,
                "headings": [],
            },
        },
    )


def test_unified_retriever_embeds_once_and_preserves_provenance() -> None:
    pts_by_col = {
        V4_LARGE_COLLECTIONS["nvidia_techqa_rag_eval_corpus"]: [
            _fake_point("tq1", "swg2123.txt", "nvidia_techqa_rag_eval_corpus", "AMQ9208 MQ connection reset")
        ],
        V4_LARGE_COLLECTIONS["ibm_watsonx_docs_qa_corpus"]: [
            _fake_point("wx1", "wx_doc.md", "ibm_watsonx_docs_qa_corpus", "watsonx classification SVM CNN")
        ],
        V4_LARGE_COLLECTIONS["ibm_redbooks_pdfs"]: [
            _fake_point("rb1", "redbook.pdf", "ibm_redbooks_pdfs", "DataPower MPGW timeout", fmt="pdf", page=31)
        ],
    }

    qc = MagicMock()
    qc.scroll.side_effect = lambda collection_name, **_: (pts_by_col[collection_name], None)
    qc.query_points.side_effect = lambda collection_name, **_: SimpleNamespace(points=pts_by_col[collection_name])

    embedder = MagicMock()
    embedder.embed_query.return_value = _unit_vec()

    ret = V4LargeUnifiedRetriever(qdrant_client=qc, embedder=embedder, config_sha256="a" * 64)
    _cands, selected = ret.retrieve("all", "AMQ9208 classification MPGW", top_k=8)

    assert embedder.embed_query.call_count == 1
    assert {c.corpus_id for c in selected} == set(V4_LARGE_COLLECTIONS.keys())
    rb = next(c for c in selected if c.corpus_id == "ibm_redbooks_pdfs")
    assert rb.source_pages == [31] and rb.source_format == "pdf"
    assert ret.max_context_tokens_for("all") == 6000
    assert ret.max_context_tokens_for("ibm_watsonx_docs_qa_corpus") == 3000
    assert ret.collection_label_for("all") == "unified_v4large_1024d"


def test_unified_global_dense_shared_bm25_single_rrf_avoids_bleed_and_collisions() -> None:
    # Same chunk_id "c1" exists in two different corpora; watsonx dominates both cosine & BM25.
    pts_by_col = {
        V4_LARGE_COLLECTIONS["nvidia_techqa_rag_eval_corpus"]: [
            _fake_point("c1", "swg1.txt", "nvidia_techqa_rag_eval_corpus", "unrelated MQ channel", score=0.21),
            _fake_point("c2", "swg2.txt", "nvidia_techqa_rag_eval_corpus", "unrelated DB2 lock", score=0.19),
        ],
        V4_LARGE_COLLECTIONS["ibm_watsonx_docs_qa_corpus"]: [
            _fake_point("c1", "wx_cls.md", "ibm_watsonx_docs_qa_corpus", "watsonx classification SVM CNN", score=0.94),
        ],
        V4_LARGE_COLLECTIONS["ibm_redbooks_pdfs"]: [
            _fake_point("c1", "rb.pdf", "ibm_redbooks_pdfs", "unrelated DataPower XML", fmt="pdf", page=9, score=0.25),
        ],
    }
    qc = MagicMock()
    qc.scroll.side_effect = lambda collection_name, **_: (pts_by_col[collection_name], None)
    qc.query_points.side_effect = lambda collection_name, **_: SimpleNamespace(points=pts_by_col[collection_name])
    embedder = MagicMock()
    embedder.embed_query.return_value = _unit_vec()

    # Global top-2 dense + single shared BM25 + single RRF must put watsonx c1 cleanly at rank 1
    # without colliding with TechQA/Redbooks c1 and without promoting irrelevant rank-1 chunks equally.
    ret = V4LargeUnifiedRetriever(qdrant_client=qc, embedder=embedder, config_sha256="a" * 64, prefetch_limit=2)
    cands, selected = ret.retrieve("all", "watsonx classification SVM", top_k=3)
    assert selected[0].corpus_id == "ibm_watsonx_docs_qa_corpus"
    assert selected[0].doc_id == "wx_cls.md"
    assert selected[0].chunk_id == "c1"
    # watsonx got dense rank 1 + bm25 rank 1 -> 2/61 = 0.032787; Redbooks only got dense rank 2 -> 1/62 = 0.016129
    assert selected[0].score > selected[1].score * 1.9
    # Verify collision-free chunk preservation across corpora
    assert len({(c.corpus_id, c.chunk_id) for c in cands}) == len(cands)


def test_service_isolation_and_locked_defaults() -> None:
    repo = Path(__file__).resolve().parents[1]
    svc = RAGService(repo_root=repo)

    # Public default is now v4_large + unified corpus_id="all" + P0_en
    default_req = AskRequest(question="What algorithms does watsonx support?")
    assert default_req.pipeline_id == "v4_large"
    assert default_req.corpus_id == "all"
    assert default_req.prompt_variant == "P0_en"

    # Opt-in v4_large unified retrieval allowed for interactive with no suite_id
    ok_req = AskRequest(question="What is AMQ9208?", pipeline_id="v4_large", corpus_id="all", split="interactive")
    assert svc.validate_request_isolation(ok_req) == "unified_v4large_1024d"

    # Forbidden combinations
    with pytest.raises(CorpusIsolationViolationError):
        svc.validate_request_isolation(
            AskRequest(question="What is AMQ9208?", pipeline_id="v1_2_fixed", corpus_id="all")
        )
    with pytest.raises(CorpusIsolationViolationError):
        svc.validate_request_isolation(
            AskRequest(
                question="What is AMQ9208?",
                pipeline_id="v4_large",
                corpus_id="all",
                suite_id="techqa_rag_eval_v1.1",
            )
        )
    with pytest.raises(BenchmarkOverrideForbiddenError):
        svc.validate_request_isolation(
            AskRequest(question="What is AMQ9208?", pipeline_id="v4_large", corpus_id="all", split="dev")
        )
    with pytest.raises(HeldOutProtectionError):
        req_ho = AskRequest.model_construct(
            question="What is AMQ9208?",
            pipeline_id="v4_large",
            prompt_variant="P0_en",
            corpus_id="all",
            suite_id=None,
            split="held_out",
            top_k=None,
            collection_name=None,
        )
        svc.validate_request_isolation(req_ho)


def test_public_app_retires_legacy_pipelines_and_serves_v4_large_only() -> None:
    from pathlib import Path

    from fastapi.testclient import TestClient

    from techassist.api.app import create_app
    from techassist.config import Settings

    mock_svc = MagicMock()
    mock_svc.repo_root = Path(".")
    tc = TestClient(create_app(settings=Settings(_env_file=None), rag_service=mock_svc))
    cfg_resp = tc.get("/configs")
    assert cfg_resp.status_code == 200
    assert cfg_resp.json()["active_pipeline"] == "v4_large"
    assert list(cfg_resp.json()["configs"]) == ["v4_large"]

    for old_pid in ("v0_naive", "v1_baseline", "v1_2_fixed", "v2_doc2", "v3_gated"):
        r = tc.post("/ask", json={"question": "What is AMQ9208?", "pipeline_id": old_pid, "corpus_id": "ibm_watsonx_docs_qa_corpus"})
        assert r.status_code == 400, f"Expected 400 for retired pipeline {old_pid}"
        assert r.json()["error_code"] == "legacy_pipeline_retired"
