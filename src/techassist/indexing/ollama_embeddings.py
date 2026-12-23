"""Local Ollama Voyage 4 Nano embeddings wrapper with official prefixes, NFC norm, and strict no-truncation."""

from __future__ import annotations

import json
import math
import unicodedata
import urllib.error
import urllib.request
from typing import Any, Literal

from langchain_core.embeddings import Embeddings

from techassist.chunking.chunker import EmbeddingTruncationError
from techassist.indexing.embeddings import SQLiteEmbeddingCache, text_sha256

VOYAGE_QUERY_PREFIX = "Represent the query for retrieving supporting documents: "
VOYAGE_DOC_PREFIX = "Represent the document for retrieval: "


def apply_voyage_prefix(text: str, role: Literal["query", "doc"]) -> str:
    """Apply Unicode NFC normalization and official Voyage 4 Nano prefix exactly once."""
    norm_text = unicodedata.normalize("NFC", text)
    target_prefix = VOYAGE_QUERY_PREFIX if role == "query" else VOYAGE_DOC_PREFIX
    other_prefix = VOYAGE_DOC_PREFIX if role == "query" else VOYAGE_QUERY_PREFIX
    if norm_text.startswith(other_prefix):
        raise ValueError(
            f"Input text already carries '{other_prefix.strip()}' prefix, expected role={role!r}."
        )
    if norm_text.startswith(target_prefix):
        return norm_text
    return f"{target_prefix}{norm_text}"


def verify_l2_normalized(vec: list[float], *, tol: float = 1e-3) -> float:
    """Return L2 norm of vec and raise ValueError if not unit-normalized within tolerance."""
    norm = math.sqrt(sum(float(x) * float(x) for x in vec))
    if abs(norm - 1.0) > tol:
        raise ValueError(f"Expected unit L2-normalized embedding (norm≈1.0), got {norm:.6f}.")
    return norm


class OllamaVoyageEmbeddings(Embeddings):
    """LangChain Embeddings wrapper for local Ollama voyage-4-nano (Q8_0, zero paid inference)."""

    def __init__(
        self,
        model_name: str = "voyage-4-nano",
        *,
        dimensions: int = 1024,
        num_ctx: int = 2048,
        base_url: str = "http://localhost:11434",
        cache: SQLiteEmbeddingCache | None = None,
        batch_size: int = 8,
        timeout_s: float = 120.0,
    ) -> None:
        if dimensions <= 0 or dimensions > 2048:
            raise ValueError(f"dimensions must be in [1, 2048], got {dimensions}")
        if num_ctx < 128:
            raise ValueError(f"num_ctx must be >= 128, got {num_ctx}")
        self.model_name = model_name
        self.dimensions = int(dimensions)
        self.num_ctx = int(num_ctx)
        self.base_url = base_url.rstrip("/")
        self.cache = cache
        self.batch_size = max(1, int(batch_size))
        self.timeout_s = float(timeout_s)
        self.cache_hits = 0
        self.cache_misses = 0
        self.last_prompt_eval_count: int | None = None
        self.total_prompt_eval_count = 0

    @property
    def doc_cache_key(self) -> str:
        """Isolated SQLite cache model key for document embeddings."""
        return f"{self.model_name}::dim={self.dimensions}::ctx={self.num_ctx}::doc"

    @property
    def query_cache_key(self) -> str:
        """Isolated SQLite cache model key for query embeddings."""
        return f"{self.model_name}::dim={self.dimensions}::ctx={self.num_ctx}::query"

    def _call_ollama_embed(self, inputs: list[str]) -> tuple[list[list[float]], int | None]:
        payload: dict[str, Any] = {
            "model": self.model_name,
            "input": inputs,
            "dimensions": self.dimensions,
            "truncate": False,
            "options": {"num_ctx": self.num_ctx},
        }
        req = urllib.request.Request(
            f"{self.base_url}/api/embed",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            if exc.code == 400 and ("context" in err_body.lower() or "truncat" in err_body.lower() or "length" in err_body.lower()):
                raise EmbeddingTruncationError(
                    f"Ollama '{self.model_name}' rejected oversized input with truncate=False "
                    f"(num_ctx={self.num_ctx}): {err_body}"
                ) from exc
            raise RuntimeError(f"Ollama /api/embed HTTP {exc.code}: {err_body}") from exc

        vectors = body.get("embeddings")
        if not isinstance(vectors, list) or len(vectors) != len(inputs):
            raise RuntimeError(
                f"Ollama /api/embed returned {len(vectors) if isinstance(vectors, list) else type(vectors)} "
                f"vectors for {len(inputs)} inputs."
            )

        out: list[list[float]] = []
        for vec in vectors:
            as_list = [float(x) for x in vec]
            if len(as_list) != self.dimensions:
                raise ValueError(
                    f"Expected {self.dimensions}-d embedding from {self.model_name}, got {len(as_list)}."
                )
            verify_l2_normalized(as_list)
            out.append(as_list)

        pec = body.get("prompt_eval_count")
        pec_int = int(pec) if pec is not None else None
        self.last_prompt_eval_count = pec_int
        if pec_int is not None:
            self.total_prompt_eval_count += pec_int
        return out, pec_int

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embed document texts with official prefix, NFC norm, and isolated doc cache."""
        if not texts:
            return []
        prefixed = [apply_voyage_prefix(t, "doc") for t in texts]
        hashes = [text_sha256(p) for p in prefixed]
        model_key = self.doc_cache_key
        cached = self.cache.get_dense_many(model_key, hashes) if self.cache is not None else {}

        missing_by_sha: dict[str, str] = {}
        for p, h in zip(prefixed, hashes, strict=True):
            if h in cached:
                self.cache_hits += 1
            else:
                self.cache_misses += 1
                if h not in missing_by_sha:
                    missing_by_sha[h] = p

        if missing_by_sha:
            miss_shas = list(missing_by_sha.keys())
            miss_texts = [missing_by_sha[s] for s in miss_shas]
            new_entries: dict[str, list[float]] = {}
            for i in range(0, len(miss_texts), self.batch_size):
                batch_texts = miss_texts[i : i + self.batch_size]
                batch_shas = miss_shas[i : i + self.batch_size]
                vecs, _ = self._call_ollama_embed(batch_texts)
                for sha, vec in zip(batch_shas, vecs, strict=True):
                    new_entries[sha] = vec
                    cached[sha] = vec
            if self.cache is not None:
                self.cache.put_dense_many(model_key, new_entries)

        return [cached[h] for h in hashes]

    def embed_query(self, text: str) -> list[float]:
        """Embed one query with official query prefix, NFC norm, and isolated query cache."""
        prefixed = apply_voyage_prefix(text, "query")
        sha = text_sha256(prefixed)
        model_key = self.query_cache_key
        if self.cache is not None:
            cached = self.cache.get_dense_many(model_key, [sha])
            if sha in cached:
                self.cache_hits += 1
                return cached[sha]
        self.cache_misses += 1
        vecs, _ = self._call_ollama_embed([prefixed])
        vec = vecs[0]
        if self.cache is not None:
            self.cache.put_dense_many(model_key, {sha: vec})
        return vec
