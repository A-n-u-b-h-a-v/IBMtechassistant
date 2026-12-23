"""Content-addressed local FastEmbed dense and BM25 sparse embeddings with SQLite cache."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from array import array
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from langchain_core.embeddings import Embeddings
from langchain_qdrant import SparseEmbeddings, SparseVector

from techassist.chunking.chunker import EmbeddingTruncationError
from techassist.chunking.tokenizer import EmbeddingTokenizer


def text_sha256(text: str) -> str:
    """Compute canonical UTF-8 SHA-256 digest of text for content-addressed caching."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class SQLiteEmbeddingCache:
    """Thread-safe WAL SQLite cache storing dense float32 and sparse BM25 vectors by content hash."""

    def __init__(self, db_path: Path | str = Path(".cache/embeddings/embeddings_cache.sqlite")) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS dense_cache (
                    model_name TEXT NOT NULL,
                    text_sha256 TEXT NOT NULL,
                    dim INTEGER NOT NULL,
                    vector_f32 BLOB NOT NULL,
                    created_at TEXT NOT NULL,
                    PRIMARY KEY (model_name, text_sha256)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sparse_cache (
                    model_name TEXT NOT NULL,
                    text_sha256 TEXT NOT NULL,
                    indices_json TEXT NOT NULL,
                    values_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    PRIMARY KEY (model_name, text_sha256)
                )
                """
            )

    def get_dense_many(self, model_name: str, hashes: list[str]) -> dict[str, list[float]]:
        """Fetch cached dense vectors for a batch of content hashes."""
        if not hashes:
            return {}
        unique = list(dict.fromkeys(hashes))
        found: dict[str, list[float]] = {}
        with self._connect() as conn:
            # SQLite parameter limit safety (chunks of 400).
            for idx in range(0, len(unique), 400):
                batch = unique[idx : idx + 400]
                placeholders = ",".join("?" for _ in batch)
                rows = conn.execute(
                    f"SELECT text_sha256, dim, vector_f32 FROM dense_cache "
                    f"WHERE model_name = ? AND text_sha256 IN ({placeholders})",
                    [model_name, *batch],
                ).fetchall()
                for sha, _dim, blob in rows:
                    arr = array("f")
                    arr.frombytes(blob)
                    found[sha] = list(arr)
        return found

    def put_dense_many(self, model_name: str, items: dict[str, list[float]]) -> None:
        """Persist newly computed dense vectors keyed by (model_name, text_sha256)."""
        if not items:
            return
        now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        records = [
            (
                model_name,
                sha,
                len(vec),
                array("f", vec).tobytes(),
                now,
            )
            for sha, vec in items.items()
        ]
        with self._connect() as conn:
            conn.executemany(
                "INSERT OR IGNORE INTO dense_cache (model_name, text_sha256, dim, vector_f32, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                records,
            )

    def get_sparse_many(self, model_name: str, hashes: list[str]) -> dict[str, SparseVector]:
        """Fetch cached sparse BM25 vectors for a batch of content hashes."""
        if not hashes:
            return {}
        unique = list(dict.fromkeys(hashes))
        found: dict[str, SparseVector] = {}
        with self._connect() as conn:
            for idx in range(0, len(unique), 400):
                batch = unique[idx : idx + 400]
                placeholders = ",".join("?" for _ in batch)
                rows = conn.execute(
                    f"SELECT text_sha256, indices_json, values_json FROM sparse_cache "
                    f"WHERE model_name = ? AND text_sha256 IN ({placeholders})",
                    [model_name, *batch],
                ).fetchall()
                for sha, idx_json, val_json in rows:
                    found[sha] = SparseVector(
                        indices=json.loads(idx_json),
                        values=json.loads(val_json),
                    )
        return found

    def put_sparse_many(self, model_name: str, items: dict[str, SparseVector]) -> None:
        """Persist newly computed sparse vectors keyed by (model_name, text_sha256)."""
        if not items:
            return
        now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        records = [
            (
                model_name,
                sha,
                json.dumps(sv.indices),
                json.dumps([round(float(v), 6) for v in sv.values]),
                now,
            )
            for sha, sv in items.items()
        ]
        with self._connect() as conn:
            conn.executemany(
                "INSERT OR IGNORE INTO sparse_cache (model_name, text_sha256, indices_json, values_json, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                records,
            )


class CachedFastEmbedEmbeddings(Embeddings):
    """LangChain Embeddings wrapper for local FastEmbed with truncation check and SQLite cache."""

    def __init__(
        self,
        model_name: str = "BAAI/bge-small-en-v1.5",
        *,
        expected_dimension: int = 384,
        max_input_tokens: int = 512,
        cache: SQLiteEmbeddingCache | None = None,
        fastembed_cache_dir: Path | str | None = None,
        batch_size: int = 16,
        threads: int | None = 6,
        sort_by_length: bool = True,
        tokenizer: EmbeddingTokenizer | None = None,
    ) -> None:
        self.model_name = model_name
        self.expected_dimension = expected_dimension
        self.max_input_tokens = max_input_tokens
        self.cache = cache
        self.fastembed_cache_dir = str(
            fastembed_cache_dir
            or os.environ.get("FASTEMBED_CACHE_PATH")
            or ".cache/fastembed"
        )
        self.batch_size = batch_size
        self.threads = threads
        self.sort_by_length = sort_by_length
        self.tokenizer = tokenizer or EmbeddingTokenizer(
            model_name=model_name,
            max_input_tokens=max_input_tokens,
            cache_dir=self.fastembed_cache_dir,
        )
        self._model: Any = None
        self.cache_hits = 0
        self.cache_misses = 0

    def _get_model(self) -> Any:
        if self._model is None:
            from fastembed import TextEmbedding

            self._model = TextEmbedding(
                model_name=self.model_name,
                cache_dir=self.fastembed_cache_dir,
                threads=self.threads,
            )
        return self._model

    def _assert_token_limit(self, texts: list[str]) -> None:
        for idx, text in enumerate(texts):
            toks = self.tokenizer.count_total_tokens(text)
            if toks > self.max_input_tokens:
                raise EmbeddingTruncationError(
                    f"Input at index {idx} has {toks} total tokens > max_input_tokens "
                    f"({self.max_input_tokens}) for {self.model_name}"
                )

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embed document texts cleanly, reusing cache entries across V0/V1/experiments."""
        if not texts:
            return []
        self._assert_token_limit(texts)

        hashes = [text_sha256(t) for t in texts]
        cached = (
            self.cache.get_dense_many(self.model_name, hashes)
            if self.cache is not None
            else {}
        )

        missing_by_sha: dict[str, str] = {}
        for t, h in zip(texts, hashes, strict=True):
            if h in cached:
                self.cache_hits += 1
            else:
                self.cache_misses += 1
                if h not in missing_by_sha:
                    missing_by_sha[h] = t

        if missing_by_sha:
            model = self._get_model()
            items = list(missing_by_sha.items())
            if self.sort_by_length and len(items) > 1:
                items.sort(key=lambda kv: len(kv[1]))
            miss_shas = [k for k, _ in items]
            miss_texts = [v for _, v in items]
            computed = list(model.embed(miss_texts, batch_size=self.batch_size))
            new_entries: dict[str, list[float]] = {}
            for sha, vec in zip(miss_shas, computed, strict=True):
                as_list = [float(x) for x in vec]
                if len(as_list) != self.expected_dimension:
                    raise ValueError(
                        f"Expected {self.expected_dimension}-d embedding, got {len(as_list)}."
                    )
                new_entries[sha] = as_list
                cached[sha] = as_list
            if self.cache is not None:
                self.cache.put_dense_many(self.model_name, new_entries)

        return [cached[h] for h in hashes]

    def embed_query(self, text: str) -> list[float]:
        """Embed a single query string with isolated query cache identity."""
        self._assert_token_limit([text])
        sha = text_sha256(text)
        query_key = (
            f"{self.model_name}::query"
            if self.max_input_tokens == 512
            else f"{self.model_name}::query@{self.max_input_tokens}"
        )
        cached = (
            self.cache.get_dense_many(query_key, [sha])
            if self.cache is not None
            else {}
        )
        if sha in cached:
            self.cache_hits += 1
            return cached[sha]

        self.cache_misses += 1
        model = self._get_model()
        if hasattr(model, "query_embed"):
            vec = next(iter(model.query_embed([text])))
        else:
            vec = next(iter(model.embed([text], batch_size=1)))
        as_list = [float(x) for x in vec]
        if len(as_list) != self.expected_dimension:
            raise ValueError(
                f"Expected {self.expected_dimension}-d embedding, got {len(as_list)}."
            )
        if self.cache is not None:
            self.cache.put_dense_many(query_key, {sha: as_list})
        return as_list


class CachedBM25SparseEmbeddings(SparseEmbeddings):
    """LangChain SparseEmbeddings wrapper for Qdrant/bm25 with SQLite content cache."""

    def __init__(
        self,
        model_name: str = "Qdrant/bm25",
        *,
        cache: SQLiteEmbeddingCache | None = None,
        fastembed_cache_dir: Path | str | None = None,
        batch_size: int = 64,
    ) -> None:
        self.model_name = model_name
        self.cache = cache
        self.fastembed_cache_dir = str(
            fastembed_cache_dir
            or os.environ.get("FASTEMBED_CACHE_PATH")
            or ".cache/fastembed"
        )
        self.batch_size = batch_size
        self._model: Any = None
        self.cache_hits = 0
        self.cache_misses = 0

    def _get_model(self) -> Any:
        if self._model is None:
            from fastembed import SparseTextEmbedding

            self._model = SparseTextEmbedding(
                model_name=self.model_name,
                cache_dir=self.fastembed_cache_dir,
            )
        return self._model

    def embed_documents(self, texts: list[str]) -> list[SparseVector]:
        """Compute BM25 sparse vectors with content-addressed SQLite caching."""
        if not texts:
            return []
        hashes = [text_sha256(t) for t in texts]
        cached = (
            self.cache.get_sparse_many(self.model_name, hashes)
            if self.cache is not None
            else {}
        )

        missing_by_sha: dict[str, str] = {}
        for t, h in zip(texts, hashes, strict=True):
            if h in cached:
                self.cache_hits += 1
            else:
                self.cache_misses += 1
                if h not in missing_by_sha:
                    missing_by_sha[h] = t

        if missing_by_sha:
            model = self._get_model()
            miss_shas = list(missing_by_sha.keys())
            miss_texts = [missing_by_sha[s] for s in miss_shas]
            computed = list(model.embed(miss_texts, batch_size=self.batch_size))
            new_entries: dict[str, SparseVector] = {}
            for sha, sv in zip(miss_shas, computed, strict=True):
                sparse_vec = SparseVector(
                    indices=[int(i) for i in sv.indices.tolist()],
                    values=[float(v) for v in sv.values.tolist()],
                )
                new_entries[sha] = sparse_vec
                cached[sha] = sparse_vec
            if self.cache is not None:
                self.cache.put_sparse_many(self.model_name, new_entries)

        return [cached[h] for h in hashes]

    def embed_query(self, text: str) -> SparseVector:
        """Compute a single BM25 sparse query vector with isolated query cache identity."""
        sha = text_sha256(text)
        query_key = f"{self.model_name}::query"
        cached = (
            self.cache.get_sparse_many(query_key, [sha])
            if self.cache is not None
            else {}
        )
        if sha in cached:
            self.cache_hits += 1
            return cached[sha]

        self.cache_misses += 1
        model = self._get_model()
        if hasattr(model, "query_embed"):
            sv = next(iter(model.query_embed([text])))
        else:
            sv = next(iter(model.embed([text], batch_size=1)))
        sparse_vec = SparseVector(
            indices=[int(i) for i in sv.indices.tolist()],
            values=[float(v) for v in sv.values.tolist()],
        )
        if self.cache is not None:
            self.cache.put_sparse_many(query_key, {sha: sparse_vec})
        return sparse_vec
