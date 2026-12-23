"""Unit tests for content-addressed embedding caching and resumable Qdrant indexing."""

from __future__ import annotations

import hashlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from langchain_core.documents import Document
from qdrant_client import QdrantClient

from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.indexing.embeddings import (
    CachedBM25SparseEmbeddings,
    CachedFastEmbedEmbeddings,
    SQLiteEmbeddingCache,
)
from techassist.indexing.qdrant_index import QdrantIndexer
from techassist.rag.models import BaselinePipelineConfig


class _FakeDenseBackend:
    def __init__(self, dim: int = 384) -> None:
        self.dim = dim
        self.calls = 0

    def embed(self, texts: list[str], batch_size: int = 32) -> list[np.ndarray]:
        self.calls += 1
        out: list[np.ndarray] = []
        for t in texts:
            seed = int(hashlib.sha256(t.encode("utf-8")).hexdigest()[:8], 16)
            rng = np.random.default_rng(seed)
            vec = rng.normal(size=self.dim).astype(np.float32)
            vec /= np.linalg.norm(vec)
            out.append(vec)
        return out


class _FakeSparseBackend:
    def __init__(self) -> None:
        self.calls = 0

    def embed(self, texts: list[str], batch_size: int = 64) -> list[SimpleNamespace]:
        self.calls += 1
        out = []
        for t in texts:
            tokens = sorted({abs(hash(w)) % 10000 for w in t.lower().split() if w})
            if not tokens:
                tokens = [1]
            out.append(
                SimpleNamespace(
                    indices=np.array(tokens, dtype=np.int64),
                    values=np.ones(len(tokens), dtype=np.float32),
                )
            )
        return out


def _sample_chunks(count: int) -> list[Document]:
    chunks = []
    for i in range(count):
        text = f"IBM WebSphere node_{i} uses DataPower gateway policy rule_{i}."
        chunks.append(
            Document(
                page_content=text,
                metadata={
                    "chunk_id": f"doc_{i}.txt#section=s&passage=p0001::c0001",
                    "doc_id": f"doc_{i}.txt",
                    "evidence_id": f"doc_{i}.txt#section=s&passage=p0001",
                    "corpus_id": "nvidia_techqa_rag_eval_corpus",
                    "dataset_version": "v1.1",
                    "source_format": "txt",
                    "section": "Summary",
                    "passage_id": "p0001",
                    "headings": ["Summary"],
                    "chunk_text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                },
            )
        )
    return chunks


def test_sqlite_embedding_cache_deduplicates_dense_and_sparse_calls(tmp_path: Path) -> None:
    cache = SQLiteEmbeddingCache(tmp_path / "cache.sqlite")
    tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
    dense = CachedFastEmbedEmbeddings(cache=cache, tokenizer=tok)
    dense._model = _FakeDenseBackend()
    sparse = CachedBM25SparseEmbeddings(cache=cache)
    sparse._model = _FakeSparseBackend()

    texts = ["configure websphere pool", "datapower gateway tls", "configure websphere pool"]
    v1 = dense.embed_documents(texts)
    assert len(v1) == 3 and len(v1[0]) == 384
    assert dense.cache_hits == 0
    assert dense.cache_misses == 3
    assert dense._model.calls == 1

    # Second embedding run hits SQLite cache with zero backend calls.
    dense2 = CachedFastEmbedEmbeddings(cache=cache, tokenizer=tok)
    dense2._model = _FakeDenseBackend()
    v2 = dense2.embed_documents(texts)
    assert np.allclose(v1, v2, atol=1e-6)
    assert dense2.cache_hits == 3
    assert dense2.cache_misses == 0
    assert dense2._model.calls == 0

    s1 = sparse.embed_documents(texts)
    s2 = sparse.embed_documents(texts)
    assert len(s1) == 3
    assert s1[0].indices == s2[0].indices
    assert sparse._model.calls == 1


@pytest.mark.parametrize("mode", ["dense", "hybrid_rrf"])
def test_qdrant_indexer_supports_v0_dense_v1_hybrid_and_resumable_batches(
    tmp_path: Path,
    mode: str,
) -> None:
    cfg = BaselinePipelineConfig(
        config_version="v1",
        pipeline_id="v0_naive" if mode == "dense" else "v1_baseline",
        frozen=True,
        dataset_version="v1.1",
        ingestion_config="configs/ingestion.v1.yaml",
        ingestion_profile="v0_control" if mode == "dense" else "v1_baseline",
        llm_pin_config="configs/llm_pin.yaml",
        prompt_version="grounded_qa_v1",
        embedding={
            "model_name": "BAAI/bge-small-en-v1.5",
            "dimension": 384,
            "distance": "cosine",
            "max_input_tokens": 512,
            "special_tokens_overhead": 2,
            "cache_dir": str(tmp_path / "emb"),
        },
        chunking={
            "strategy": "fixed_token" if mode == "dense" else "boundary_aware",
            "chunk_size_tokens": 448,
            "chunk_overlap_tokens": 64,
            "hard_max_tokens": 512,
            "preserve_boundaries": (mode == "hybrid_rrf"),
        },
        retrieval={
            "mode": mode,  # type: ignore[arg-type]
            "top_k": 3,
            "prefetch_limit": 5 if mode == "hybrid_rrf" else 3,
            "dense_vector_name": "dense",
            "sparse_enabled": (mode == "hybrid_rrf"),
            "sparse_model_name": "Qdrant/bm25" if mode == "hybrid_rrf" else None,
            "sparse_vector_name": "sparse" if mode == "hybrid_rrf" else None,
            "fusion": "rrf" if mode == "hybrid_rrf" else "none",
        },
        generation={"max_context_tokens": 3000, "cite_format": "bracket_source_id"},
        qdrant={
            "url": "http://localhost:6333",
            "collection_prefix": "test_coll",
            "upsert_batch_size": 2,
            "checkpoint_root": str(tmp_path / "idx_cp"),
        },
    )

    client = QdrantClient(":memory:")
    indexer = QdrantIndexer(cfg, client=client, repo_root=tmp_path)
    indexer.dense_embeddings._model = _FakeDenseBackend()
    if indexer.sparse_embeddings is not None:
        indexer.sparse_embeddings._model = _FakeSparseBackend()

    chunks = _sample_chunks(5)
    with pytest.raises(RuntimeError, match="Simulated indexing interruption"):
        indexer.index_chunks(chunks, corpus_id="nvidia_techqa_rag_eval_corpus", fail_after_batches=1)

    resumed = indexer.index_chunks(chunks, corpus_id="nvidia_techqa_rag_eval_corpus")
    assert resumed["batches_skipped_resumed"] == 1
    assert resumed["batches_executed"] == 2
    assert resumed["collection_stats"]["points_count"] == 5

    hits = indexer.retrieve(
        resumed["collection_name"],
        "DataPower gateway policy rule_2",
        top_k=3,
    )
    assert len(hits) == 3
    assert [h.rank for h in hits] == [1, 2, 3]
    assert hits[0].retrieval_mode == mode
    assert hits[0].evidence_id.startswith("doc_")
