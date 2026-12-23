"""Unit tests for V2 Phase 1 OllamaVoyageEmbeddings and Phase 2 TypedElementChunker."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Self

import pytest
from langchain_core.documents import Document

from techassist.chunking.chunker import EmbeddingTruncationError
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.chunking.typed_element_chunker import (
    TypedElementChunker,
    load_redbooks_policies,
)
from techassist.indexing.embeddings import SQLiteEmbeddingCache
from techassist.indexing.ollama_embeddings import (
    VOYAGE_DOC_PREFIX,
    VOYAGE_QUERY_PREFIX,
    OllamaVoyageEmbeddings,
    apply_voyage_prefix,
)


def test_voyage_prefix_idempotent_nfc_and_role_guard() -> None:
    raw = "Cafe\u0301 DB2 buffer pool"  # decomposed 'e' + combining acute
    doc_once = apply_voyage_prefix(raw, "doc")
    doc_twice = apply_voyage_prefix(doc_once, "doc")
    assert doc_once.startswith(VOYAGE_DOC_PREFIX)
    assert doc_once == doc_twice
    assert "Café" in doc_once

    q_once = apply_voyage_prefix(raw, "query")
    q_twice = apply_voyage_prefix(q_once, "query")
    assert q_once.startswith(VOYAGE_QUERY_PREFIX)
    assert q_once == q_twice

    with pytest.raises(ValueError, match="prefix"):
        apply_voyage_prefix(doc_once, "query")


def test_ollama_voyage_embeddings_isolated_cache_and_no_truncation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[dict[str, Any]] = []

    class _FakeResp:
        def __init__(self, body: dict[str, Any]) -> None:
            self._raw = json.dumps(body).encode("utf-8")

        def read(self) -> bytes:
            return self._raw

        def __enter__(self) -> Self:
            return self

        def __exit__(self, *_args: object) -> None:
            return None

    def _fake_urlopen(req: Any, timeout: float = 30.0) -> _FakeResp:
        payload = json.loads(req.data.decode("utf-8"))
        calls.append(payload)
        assert payload["truncate"] is False
        assert payload["options"]["num_ctx"] == 2048
        dim = int(payload["dimensions"])
        unit_vec = [1.0 / math.sqrt(dim)] * dim
        return _FakeResp(
            {
                "embeddings": [unit_vec for _ in payload["input"]],
                "prompt_eval_count": 12,
            }
        )

    monkeypatch.setattr("urllib.request.urlopen", _fake_urlopen)

    cache = SQLiteEmbeddingCache(tmp_path / "emb.sqlite")
    v1024 = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, cache=cache)
    v2048 = OllamaVoyageEmbeddings(dimensions=2048, num_ctx=2048, cache=cache)

    vec_doc = v1024.embed_documents(["hello world"])[0]
    vec_q = v1024.embed_query("hello world")
    assert len(vec_doc) == 1024
    assert len(vec_q) == 1024
    # Query and doc caches are strictly isolated even for identical text.
    assert len(calls) == 2
    assert calls[0]["input"][0].startswith(VOYAGE_DOC_PREFIX)
    assert calls[1]["input"][0].startswith(VOYAGE_QUERY_PREFIX)

    # 2048d cache is isolated from 1024d cache.
    vec_2048 = v2048.embed_query("hello world")
    assert len(vec_2048) == 2048
    assert len(calls) == 3

    # Cache hit on repeat query
    _ = v1024.embed_query("hello world")
    assert len(calls) == 3
    assert v1024.cache_hits == 1

    # Verify non-silent truncation raises EmbeddingTruncationError on HTTP 400 context error.
    import urllib.error

    def _err_urlopen(req: Any, timeout: float = 30.0) -> Any:
        raise urllib.error.HTTPError(
            req.full_url,
            400,
            "Bad Request",
            {},  # type: ignore[arg-type]
            fp=None,
        )

    class _ErrHTTP(urllib.error.HTTPError):
        def read(self) -> bytes:
            return b"input length exceeds context length"

    def _err2_urlopen(req: Any, timeout: float = 30.0) -> Any:
        raise _ErrHTTP(req.full_url, 400, "Bad Request", {}, None)  # type: ignore[arg-type]

    monkeypatch.setattr("urllib.request.urlopen", _err2_urlopen)
    with pytest.raises(EmbeddingTruncationError):
        v1024.embed_documents(["oversized text"])


def test_typed_element_chunker_cross_page_table_commands_and_concepts_version() -> None:
    policies = load_redbooks_policies(Path("configs/experiments/redbooks_chunking_policies.v2.yaml"))
    tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
    chunker = TypedElementChunker(policies, tok, include_contextual_prefix=True)

    # Verify Concepts guide metadata corrected to V8.5/V8.5.5 while preserving doc_id
    concepts_id = "IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf"
    assert policies.documents[concepts_id].version == "V8.5/V8.5.5"

    dp_id = "IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf"
    pages = [
        Document(
            page_content=(
                "## SSL Proxy Configuration\n\n"
                "| Parameter | Value | Description |\n"
                "|---|---|---|\n"
                "| crypto-profile | tls12 | TLS profile |\n"
            ),
            metadata={"doc_id": dp_id, "page": 10, "corpus_id": "ibm_redbooks_pdfs", "source_sha256": "a" * 64},
        ),
        Document(
            page_content=(
                "| Parameter | Value | Description |\n"
                "|---|---|---|\n"
                "| ssl-timeout | 300 | Session timeout |\n\n"
                "```bash\nconfigure terminal\nssl-proxy myproxy\nshow ssl-proxy\n```"
            ),
            metadata={"doc_id": dp_id, "page": 11, "corpus_id": "ibm_redbooks_pdfs", "source_sha256": "a" * 64},
        ),
    ]
    chunks, parents = chunker.chunk_pdf_pages(doc_id=dp_id, page_docs=pages)
    assert len(chunks) >= 1
    assert any(c.metadata["source_pages"] == [10, 11] for c in chunks)
    joined = "\n".join(c.page_content for c in chunks)
    assert "crypto-profile" in joined
    assert "ssl-timeout" in joined
    assert "configure terminal" in joined
    assert all(tok.count_content_tokens(c.page_content) <= 448 for c in chunks)
    assert all(tok.count_total_tokens(c.page_content) <= 512 for c in chunks)
    assert all(c.metadata["product"] == "DataPower" for c in chunks)
    assert len(parents) >= 1
