"""Unit tests for V0 fixed-token vs V1 boundary-aware chunking and provenance preservation."""

from __future__ import annotations

import pytest
from langchain_core.documents import Document

from techassist.chunking.chunker import ChunkerSettings, ConfigurableChunker
from techassist.chunking.tokenizer import EmbeddingTokenizer


@pytest.fixture(scope="module")
def tokenizer() -> EmbeddingTokenizer:
    return EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)


def test_chunkers_preserve_evidence_identifiers_and_heading_context(
    tokenizer: EmbeddingTokenizer,
) -> None:
    src_doc = Document(
        page_content="\n\n".join(
            [f"Paragraph {i}: WebSphere Liberty thread pool tuning step {i} with parameter value {i * 10}." for i in range(90)]
        ),
        metadata={
            "doc_id": "wx_doc_1",
            "corpus_id": "ibm_watsonx_docs_qa_corpus",
            "dataset_version": "v1.1",
            "source_format": "html",
            "evidence_id": "wx_doc_1#section=thread-pool&passage=p0002",
            "section": "Thread Pool",
            "passage_id": "p0002",
            "headings": ["Runtime", "Thread Pool"],
            "ocr_applied": False,
            "source_sha256": "a" * 64,
        },
    )

    v0_chunker = ConfigurableChunker(
        ChunkerSettings(
            strategy="fixed_token",
            chunk_size_tokens=448,
            chunk_overlap_tokens=64,
            hard_max_tokens=512,
            preserve_boundaries=False,
        ),
        tokenizer=tokenizer,
    )
    v1_chunker = ConfigurableChunker(
        ChunkerSettings(
            strategy="boundary_aware",
            chunk_size_tokens=448,
            chunk_overlap_tokens=64,
            hard_max_tokens=512,
            preserve_boundaries=True,
        ),
        tokenizer=tokenizer,
    )

    v0_chunks = v0_chunker.chunk_document(src_doc)
    v1_chunks = v1_chunker.chunk_document(src_doc)

    assert len(v0_chunks) >= 2
    assert len(v1_chunks) >= 2
    for chunk in v0_chunks + v1_chunks:
        assert chunk.metadata["doc_id"] == "wx_doc_1"
        assert chunk.metadata["evidence_id"] == "wx_doc_1#section=thread-pool&passage=p0002"
        assert chunk.metadata["section"] == "Thread Pool"
        assert chunk.metadata["passage_id"] == "p0002"
        assert chunk.metadata["chunk_id"].startswith("wx_doc_1#section=thread-pool&passage=p0002::c")

    assert v1_chunks[0].page_content.startswith("[Context: Runtime > Thread Pool]")
    assert not v0_chunks[0].page_content.startswith("[Context:")


def test_blank_document_produces_zero_chunks(tokenizer: EmbeddingTokenizer) -> None:
    blank = Document(page_content="   \n\t ", metadata={"doc_id": "b.pdf", "evidence_id": "b.pdf#page=2"})
    chunker = ConfigurableChunker(
        ChunkerSettings(
            strategy="fixed_token",
            chunk_size_tokens=448,
            chunk_overlap_tokens=64,
            hard_max_tokens=512,
            preserve_boundaries=False,
        ),
        tokenizer=tokenizer,
    )
    assert chunker.chunk_document(blank) == []
