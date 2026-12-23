"""Unified configurable LangChain LCEL RAG package for V0 and V1 baselines."""

from techassist.rag.models import (
    BaselinePipelineConfig,
    ChunkingConfig,
    Citation,
    EmbeddingConfig,
    GenerationConfig,
    QdrantConfig,
    RAGAnswer,
    RetrievalConfig,
    RetrievedChunk,
    V2FeaturesConfig,
)
from techassist.rag.prompts import (
    PROMPT_VERSION,
    assemble_context,
    build_grounded_prompt,
    compute_prompt_sha256,
    config_sha256,
    extract_citations,
)

__all__ = [
    "PROMPT_VERSION",
    "BaselinePipelineConfig",
    "ChunkingConfig",
    "Citation",
    "EmbeddingConfig",
    "GenerationConfig",
    "QdrantConfig",
    "RAGAnswer",
    "RetrievalConfig",
    "RetrievedChunk",
    "V2FeaturesConfig",
    "assemble_context",
    "build_grounded_prompt",
    "compute_prompt_sha256",
    "config_sha256",
    "extract_citations",
]
