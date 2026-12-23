"""Embedding tokenizer loader and anti-truncation token math for BGE-small-en-v1.5."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from tokenizers import Tokenizer

DEFAULT_EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
DEFAULT_MAX_INPUT_TOKENS = 512

_MODEL_CACHE_PATTERNS: dict[str, str] = {
    "BAAI/bge-small-en-v1.5": "models--Qdrant--bge-small-en-v1.5-onnx-Q/**/tokenizer.json",
    "BAAI/bge-base-en-v1.5": "models--Qdrant--bge-base-en-v1.5-onnx-Q/**/tokenizer.json",
}


class EmbeddingTokenizer:
    """Exact HuggingFace/FastEmbed tokenizer wrapper with truncation disabled for honest counting."""

    def __init__(
        self,
        model_name: str = DEFAULT_EMBEDDING_MODEL,
        *,
        max_input_tokens: int = DEFAULT_MAX_INPUT_TOKENS,
        cache_dir: Path | str | None = None,
    ) -> None:
        self.model_name = model_name
        self.max_input_tokens = max_input_tokens
        self._tokenizer = self._load_tokenizer(model_name, cache_dir=cache_dir)
        # Critical: FastEmbed configures truncation=512; disable it so counts never cap silently.
        self._tokenizer.no_truncation()
        self._tokenizer.no_padding()

        empty_ids = self._tokenizer.encode("", add_special_tokens=True).ids
        self.special_tokens_overhead = len(empty_ids)
        self.max_content_tokens = max(1, self.max_input_tokens - self.special_tokens_overhead)

    @staticmethod
    def _load_tokenizer(model_name: str, *, cache_dir: Path | str | None) -> Tokenizer:
        roots: list[Path] = []
        if cache_dir is not None:
            roots.append(Path(cache_dir))
        env_cache = os.environ.get("FASTEMBED_CACHE_PATH")
        if env_cache:
            roots.append(Path(env_cache))
        roots.append(Path(".cache/fastembed"))

        pattern = _MODEL_CACHE_PATTERNS.get(model_name)
        if pattern:
            for root in roots:
                if root.is_dir():
                    matches = sorted(root.glob(pattern))
                    if matches:
                        return Tokenizer.from_file(str(matches[0]))

        from fastembed import TextEmbedding

        resolved_cache = str(roots[0]) if roots else ".cache/fastembed"
        emb = TextEmbedding(model_name=model_name, cache_dir=resolved_cache)
        return Tokenizer.from_str(emb.model.tokenizer.to_str())

    def count_content_tokens(self, text: str) -> int:
        """Count WordPiece/subword tokens excluding special tokens."""
        if not text:
            return 0
        return len(self._tokenizer.encode(text, add_special_tokens=False).ids)

    def count_total_tokens(self, text: str) -> int:
        """Count total tokens including model special tokens ([CLS]/[SEP])."""
        return len(self._tokenizer.encode(text, add_special_tokens=True).ids)

    def validate_chunk_params(
        self, chunk_size_tokens: int, chunk_overlap_tokens: int
    ) -> dict[str, Any]:
        """Validate candidate chunk size and overlap against tokenizer max input length."""
        if chunk_size_tokens < 1:
            raise ValueError(f"chunk_size_tokens must be >= 1, got {chunk_size_tokens}")
        if chunk_overlap_tokens < 0:
            raise ValueError(f"chunk_overlap_tokens must be >= 0, got {chunk_overlap_tokens}")
        if chunk_overlap_tokens >= chunk_size_tokens:
            raise ValueError(
                f"chunk_overlap_tokens ({chunk_overlap_tokens}) must be < "
                f"chunk_size_tokens ({chunk_size_tokens})"
            )
        effective_total = chunk_size_tokens + self.special_tokens_overhead
        if effective_total > self.max_input_tokens:
            raise ValueError(
                f"chunk_size_tokens ({chunk_size_tokens}) + special_tokens_overhead "
                f"({self.special_tokens_overhead}) = {effective_total} exceeds "
                f"max_input_tokens ({self.max_input_tokens}) for {self.model_name}"
            )
        return {
            "model_name": self.model_name,
            "max_input_tokens": self.max_input_tokens,
            "special_tokens_overhead": self.special_tokens_overhead,
            "max_content_tokens": self.max_content_tokens,
            "chunk_size_tokens": chunk_size_tokens,
            "chunk_overlap_tokens": chunk_overlap_tokens,
            "effective_total_tokens": effective_total,
            "headroom_tokens": self.max_input_tokens - effective_total,
        }

    def split_by_exact_tokens(
        self,
        text: str,
        *,
        max_content_tokens: int,
        overlap_tokens: int = 0,
    ) -> list[str]:
        """Split text into exact token windows guaranteeing zero embedding truncation."""
        stripped = text.strip()
        if not stripped:
            return []
        if max_content_tokens < 1:
            raise ValueError("max_content_tokens must be >= 1")
        if max_content_tokens + self.special_tokens_overhead > self.max_input_tokens:
            max_content_tokens = self.max_content_tokens
        if overlap_tokens < 0 or overlap_tokens >= max_content_tokens:
            raise ValueError(
                f"overlap_tokens ({overlap_tokens}) must be in [0, {max_content_tokens - 1}]"
            )

        if self.count_total_tokens(stripped) <= (max_content_tokens + self.special_tokens_overhead):
            return [stripped]

        enc = self._tokenizer.encode(stripped, add_special_tokens=False)
        ids = enc.ids
        offsets = enc.offsets
        n_tokens = len(ids)
        if n_tokens == 0:
            return [stripped]

        tokens = list(getattr(enc, "tokens", []) or [])
        pieces: list[str] = []
        start = 0
        while start < n_tokens:
            end = min(start + max_content_tokens, n_tokens)
            if end < n_tokens and tokens and len(tokens) == n_tokens:
                # Avoid splitting mid-word across WordPiece '##' continuation tokens.
                aligned_end = end
                while aligned_end > start and tokens[aligned_end].startswith("##"):
                    aligned_end -= 1
                if aligned_end > start:
                    end = aligned_end
            # Tighten end if slicing raw text changes WordPiece boundaries and adds tokens.
            candidate = ""
            while end > start:
                c0 = offsets[start][0]
                c1 = offsets[end - 1][1]
                if c1 > c0:
                    candidate = stripped[c0:c1].strip()
                else:
                    candidate = self._tokenizer.decode(ids[start:end], skip_special_tokens=True).strip()
                if not candidate:
                    break
                if (
                    self.count_total_tokens(candidate)
                    <= min(self.max_input_tokens, max_content_tokens + self.special_tokens_overhead)
                ):
                    break
                end -= 1

            if end == start:
                # Pathological single token expanding on re-encode; decode single token directly.
                candidate = self._tokenizer.decode(
                    ids[start : start + 1], skip_special_tokens=True
                ).strip()
                end = start + 1

            if candidate:
                pieces.append(candidate)

            if end >= n_tokens:
                break
            next_start = max(start + 1, end - overlap_tokens) if overlap_tokens > 0 else end
            if next_start < n_tokens and tokens and len(tokens) == n_tokens:
                while next_start > start + 1 and tokens[next_start].startswith("##"):
                    next_start -= 1
            start = next_start
        return pieces
