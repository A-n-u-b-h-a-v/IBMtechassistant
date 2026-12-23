"""Active final retrieval components: enhanced BM25, deterministic dedup, and error mapping."""

from techassist.retrieval.decision_errors import raise_mapped_decision_error
from techassist.retrieval.dedup import dedup_ranked_chunks
from techassist.retrieval.technical_bm25 import (
    TechnicalBM25Hit,
    TechnicalBM25Index,
    tokenize_technical,
)

__all__ = [
    "TechnicalBM25Hit",
    "TechnicalBM25Index",
    "dedup_ranked_chunks",
    "raise_mapped_decision_error",
    "tokenize_technical",
]
