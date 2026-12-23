"""Mandatory anti-truncation guard tests for BGE-small-en-v1.5 (TASK-BASE-01 gate)."""

from __future__ import annotations

import pytest
from langchain_core.documents import Document

from techassist.chunking.chunker import (
    ChunkerSettings,
    ConfigurableChunker,
    EmbeddingTruncationError,
    assert_no_truncation,
)
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.indexing.embeddings import CachedFastEmbedEmbeddings


@pytest.fixture(scope="module")
def bge_tokenizer() -> EmbeddingTokenizer:
    return EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)


def test_bge_tokenizer_disables_silent_truncation_and_counts_special_tokens(
    bge_tokenizer: EmbeddingTokenizer,
) -> None:
    assert bge_tokenizer.max_input_tokens == 512
    assert bge_tokenizer.special_tokens_overhead == 2
    assert bge_tokenizer.max_content_tokens == 510

    long_text = " ".join(f"websphere{i}" for i in range(700))
    content_tokens = bge_tokenizer.count_content_tokens(long_text)
    total_tokens = bge_tokenizer.count_total_tokens(long_text)

    # Must NEVER silently truncate counts at 512.
    assert content_tokens > 700
    assert total_tokens == content_tokens + 2


def test_448_64_validation_accepts_safe_config_and_rejects_overflow(
    bge_tokenizer: EmbeddingTokenizer,
) -> None:
    summary = bge_tokenizer.validate_chunk_params(448, 64)
    assert summary["effective_total_tokens"] == 450
    assert summary["headroom_tokens"] == 62

    # 511 content tokens + 2 special tokens = 513 > 512 -> must fail.
    with pytest.raises(ValueError, match="exceeds max_input_tokens"):
        bge_tokenizer.validate_chunk_params(511, 64)

    with pytest.raises(ValueError, match="must be < chunk_size_tokens"):
        bge_tokenizer.validate_chunk_params(448, 448)


@pytest.mark.parametrize("strategy", ["fixed_token", "boundary_aware"])
def test_chunkers_enforce_zero_truncation_on_long_and_adversarial_inputs(
    bge_tokenizer: EmbeddingTokenizer,
    strategy: str,
) -> None:
    chunker = ConfigurableChunker(
        ChunkerSettings(
            strategy=strategy,  # type: ignore[arg-type]
            chunk_size_tokens=448,
            chunk_overlap_tokens=64,
            hard_max_tokens=512,
            preserve_boundaries=(strategy == "boundary_aware"),
        ),
        tokenizer=bge_tokenizer,
    )

    prose = "\n\n".join(
        f"## Section {i}\nConfigure IBM WebSphere JDBC connection pool parameter p_{i} cleanly."
        for i in range(120)
    )
    unbroken = "A1b2C3d4" * 700

    docs = [
        Document(
            page_content=prose,
            metadata={
                "doc_id": "guide.pdf",
                "corpus_id": "ibm_redbooks_pdfs",
                "dataset_version": "v1.1",
                "source_format": "pdf",
                "evidence_id": "guide.pdf#page=12",
                "page": 12,
                "headings": ["Chapter 3", "JDBC Pool Tuning"],
                "ocr_applied": False,
            },
        ),
        Document(
            page_content=unbroken,
            metadata={
                "doc_id": "blob.txt",
                "corpus_id": "nvidia_techqa_rag_eval_corpus",
                "dataset_version": "v1.1",
                "source_format": "txt",
                "evidence_id": "blob.txt#section=raw&passage=p0001",
                "section": "Raw",
                "passage_id": "p0001",
                "headings": ["Raw"],
                "ocr_applied": False,
            },
        ),
    ]

    chunks = chunker.chunk_documents(docs)
    assert len(chunks) >= 4
    assert_no_truncation(chunks, bge_tokenizer)
    for chunk in chunks:
        assert chunk.metadata["chunk_total_tokens_with_special"] <= 512
        assert chunk.metadata["chunk_content_tokens"] <= 448


def test_truncation_guards_raise_on_oversized_chunk_or_embed_input(
    bge_tokenizer: EmbeddingTokenizer,
) -> None:
    oversized = Document(
        page_content=" ".join(["database"] * 650),
        metadata={"doc_id": "overflow.txt", "evidence_id": "overflow.txt#section=s&passage=p0001", "chunk_id": "c1"},
    )
    with pytest.raises(EmbeddingTruncationError, match="exceeds embedding max_input_tokens"):
        assert_no_truncation([oversized], bge_tokenizer)

    embedder = CachedFastEmbedEmbeddings(
        model_name="BAAI/bge-small-en-v1.5",
        tokenizer=bge_tokenizer,
        cache=None,
    )
    with pytest.raises(EmbeddingTruncationError, match="max_input_tokens"):
        embedder.embed_documents([oversized.page_content])
