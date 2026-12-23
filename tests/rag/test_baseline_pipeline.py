"""End-to-end LCEL pipeline, config freeze, and FastAPI app tests for TASK-BASE-01."""

from __future__ import annotations

import hashlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from fastapi.testclient import TestClient
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from qdrant_client import QdrantClient

from techassist.api.app import create_app
from techassist.llm.models import LLMCallRecord
from techassist.rag.pipeline import ConfigurableRAGPipeline
from techassist.rag.verify_baseline_config import verify_baseline_configs


class _FakePinnedChat:
    def __init__(self, reply_text: str) -> None:
        self.reply_text = reply_text
        self.calls: list[list[object]] = []

    def invoke(self, messages: list[object]) -> tuple[AIMessage, LLMCallRecord]:
        self.calls.append(messages)
        rec = LLMCallRecord(
            gateway_name="freellmapi",
            base_url="http://127.0.0.1:3001/v1",
            provider_name="freellmapi_gateway",
            requested_model="command-a-2",
            response_model="command-a-plus-05-2026",
            model_pin_verified=True,
            temperature=0.0,
            max_tokens=1024,
            prompt_tokens=100,
            completion_tokens=20,
            total_tokens=120,
            latency_ms=42.0,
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


@pytest.mark.parametrize("cfg_file", ["configs/v0_naive.yaml", "configs/v1_baseline.yaml"])
def test_unified_lcel_pipeline_runs_both_v0_and_v1_with_citations_and_abstention(
    tmp_path: Path,
    cfg_file: str,
) -> None:
    fake_chat = _FakePinnedChat("Set maxConnections to 50 in JDBC pool settings [S1].")
    client = QdrantClient(":memory:")
    pipe = ConfigurableRAGPipeline.from_yaml(
        cfg_file,
        corpus_id="ibm_redbooks_pdfs",
        qdrant_client=client,
        chat_model=fake_chat,
    )
    pipe.indexer.dense_embeddings._model = _DummyDense()
    pipe.indexer.dense_embeddings.cache = None
    if pipe.indexer.sparse_embeddings is not None:
        pipe.indexer.sparse_embeddings._model = _DummySparse()
        pipe.indexer.sparse_embeddings.cache = None
    # Isolate checkpoint writes in tmp_path during test execution.
    pipe.config.qdrant.checkpoint_root = str(tmp_path / "cp")

    docs = [
        Document(
            page_content="WebSphere JDBC connection pool maxConnections should be set to 50 for DB2 UDB.",
            metadata={
                "doc_id": "tuning.pdf",
                "corpus_id": "ibm_redbooks_pdfs",
                "dataset_version": "v1.1",
                "source_format": "pdf",
                "evidence_id": "tuning.pdf#page=42",
                "page": 42,
                "headings": ["JDBC Pool"],
                "ocr_applied": False,
                "source_sha256": "a" * 64,
            },
        )
    ]
    idx_res = pipe.chunk_and_index(docs)
    assert idx_res["chunk_count"] == 1

    ans = pipe.answer("What should maxConnections be set to?")
    assert not ans.abstained
    assert ans.response_model == "command-a-plus-05-2026"
    assert ans.context_tokens_used <= 3000
    assert len(ans.citations) == 1
    assert ans.citations[0].source_ref == "S1"
    assert ans.citations[0].page == 42
    assert ans.citations[0].evidence_id == "tuning.pdf#page=42"

    # Abstention path verification.
    fake_chat.reply_text = (
        "INSUFFICIENT_EVIDENCE: The provided sources do not specify kernel swap size."
    )
    abst = pipe.answer("What is the required Linux kernel swap size?")
    assert abst.abstained is True
    assert abst.citations == []


def test_frozen_configs_pass_verify_baseline_configs_read_only() -> None:
    res = verify_baseline_configs(
        [Path("configs/v0_naive.yaml"), Path("configs/v1_baseline.yaml")]
    )
    assert res["status"] == "verified"
    assert set(res["configs"].keys()) == {"v0_naive", "v1_baseline"}
    assert res["configs"]["v0_naive"]["tokenizer_validation"]["effective_total_tokens"] == 450
    assert res["configs"]["v1_baseline"]["tokenizer_validation"]["headroom_tokens"] == 62


def test_api_configs_endpoint_exposes_frozen_v0_and_v1() -> None:
    tc = TestClient(create_app(allow_legacy_pipelines=True))
    r = tc.get("/configs")
    assert r.status_code == 200
    data = r.json()["configs"]
    assert "v0_naive" in data and "v1_baseline" in data
    assert data["v0_naive"]["frozen"] is True
    assert data["v1_baseline"]["retrieval"]["mode"] == "hybrid_rrf"
