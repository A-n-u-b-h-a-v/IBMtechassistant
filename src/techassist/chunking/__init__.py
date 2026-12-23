"""Configurable chunking and BGE tokenizer anti-truncation package."""

from techassist.chunking.chunker import (
    ChunkerSettings,
    ConfigurableChunker,
    EmbeddingTruncationError,
    assert_no_truncation,
)
from techassist.chunking.tokenizer import (
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_MAX_INPUT_TOKENS,
    EmbeddingTokenizer,
)

__all__ = [
    "DEFAULT_EMBEDDING_MODEL",
    "DEFAULT_MAX_INPUT_TOKENS",
    "ChunkerSettings",
    "ConfigurableChunker",
    "EmbeddingTokenizer",
    "EmbeddingTruncationError",
    "assert_no_truncation",
]
