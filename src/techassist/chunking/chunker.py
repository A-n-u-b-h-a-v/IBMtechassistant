"""Configurable V0 fixed-token and V1 boundary-aware chunkers with zero-truncation guard."""

from __future__ import annotations

import hashlib
from typing import Literal

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel, Field

from techassist.chunking.tokenizer import EmbeddingTokenizer


class EmbeddingTruncationError(ValueError):
    """Raised when any chunk exceeds the pinned embedding model's token capacity."""


class ChunkerSettings(BaseModel):
    """Chunking parameters shared between V0 and V1 configs."""

    strategy: Literal["fixed_token", "boundary_aware"]
    chunk_size_tokens: int = Field(ge=1)
    chunk_overlap_tokens: int = Field(ge=0)
    hard_max_tokens: int = Field(ge=1)
    preserve_boundaries: bool = True
    include_title_and_breadcrumbs: bool = False


def assert_no_truncation(chunks: list[Document], tokenizer: EmbeddingTokenizer) -> None:
    """Verify every chunk (including model special tokens) fits within max_input_tokens."""
    for chunk in chunks:
        total_tokens = tokenizer.count_total_tokens(chunk.page_content)
        if total_tokens > tokenizer.max_input_tokens:
            meta = chunk.metadata
            raise EmbeddingTruncationError(
                f"Chunk '{meta.get('chunk_id')}' from '{meta.get('evidence_id')}' "
                f"exceeds embedding max_input_tokens: {total_tokens} > {tokenizer.max_input_tokens}"
            )


class ConfigurableChunker:
    """Single configurable chunker supporting fixed-token (V0) and boundary-aware (V1)."""

    def __init__(self, settings: ChunkerSettings, tokenizer: EmbeddingTokenizer) -> None:
        self.settings = settings
        self.tokenizer = tokenizer
        if tokenizer.max_input_tokens > settings.hard_max_tokens:
            raise ValueError(
                f"Tokenizer max_input_tokens ({tokenizer.max_input_tokens}) exceeds "
                f"configured hard_max_tokens ({settings.hard_max_tokens})."
            )
        tokenizer.validate_chunk_params(
            settings.chunk_size_tokens, settings.chunk_overlap_tokens
        )
        self._splitter = RecursiveCharacterTextSplitter(
            separators=[
                "\n# ",
                "\n## ",
                "\n### ",
                "\n#### ",
                "\n```\n",
                "\n\n",
                "\n",
                ". ",
                " ",
                "",
            ],
            chunk_size=settings.chunk_size_tokens,
            chunk_overlap=settings.chunk_overlap_tokens,
            length_function=tokenizer.count_content_tokens,
            keep_separator=True,
            strip_whitespace=True,
        )

    def _split_fixed(self, text: str) -> list[str]:
        return self.tokenizer.split_by_exact_tokens(
            text,
            max_content_tokens=self.settings.chunk_size_tokens,
            overlap_tokens=self.settings.chunk_overlap_tokens,
        )

    def _section_prefix(self, doc: Document, raw_text: str = "") -> str:
        if not self.settings.include_title_and_breadcrumbs:
            headings = doc.metadata.get("headings") or []
            if not headings:
                return ""
            clean_headings = [str(h).strip() for h in headings if str(h).strip()]
            if not clean_headings:
                return ""
            breadcrumb = " > ".join(clean_headings[:3])
            return f"[Context: {breadcrumb}]\n"

        crumbs: list[str] = []
        raw_title = str(doc.metadata.get("title") or "").strip()
        if raw_title:
            crumbs.append(raw_title)
        for h in doc.metadata.get("headings") or []:
            hs = str(h).strip()
            if hs and (not crumbs or hs.lower() != crumbs[-1].lower()):
                crumbs.append(hs)
        if not crumbs:
            return ""
        # Drop only the redundant leaf heading if raw_text already begins with it; keep title & parents.
        if raw_text and raw_text.lstrip("# ").lower().startswith(crumbs[-1].lower()):
            crumbs = crumbs[:-1]
        if not crumbs:
            return ""
        # Cap breadcrumb length cleanly so body budget always remains ample.
        while len(crumbs) > 2 and self.tokenizer.count_content_tokens(f"[Context: {' > '.join(crumbs)}]\n") > 48:
            crumbs.pop(1)
        return f"[Context: {' > '.join(crumbs)}]\n"

    def _split_boundary_aware(self, doc: Document) -> list[str]:
        raw_text = doc.page_content.strip()
        if not raw_text:
            return []

        prefix = self._section_prefix(doc, raw_text)
        if not self.settings.include_title_and_breadcrumbs:
            # Skip redundant prefix when the text already starts with the exact leaf heading.
            leaf = (doc.metadata.get("headings") or [""])[-1]
            if leaf and raw_text.lstrip("# ").lower().startswith(str(leaf).strip().lower()):
                prefix = ""

        prefix_tokens = self.tokenizer.count_content_tokens(prefix) if prefix else 0
        min_body_budget = max(128, self.settings.chunk_size_tokens // 2)
        if prefix and (self.settings.chunk_size_tokens - prefix_tokens) < min_body_budget:
            prefix = ""
            prefix_tokens = 0

        body_budget = self.settings.chunk_size_tokens - prefix_tokens
        overlap_budget = min(self.settings.chunk_overlap_tokens, max(0, body_budget - 1))
        if body_budget != self.settings.chunk_size_tokens:
            splitter = RecursiveCharacterTextSplitter(
                separators=[
                    "\n# ",
                    "\n## ",
                    "\n### ",
                    "\n#### ",
                    "\n```\n",
                    "\n\n",
                    "\n",
                    ". ",
                    " ",
                    "",
                ],
                chunk_size=body_budget,
                chunk_overlap=overlap_budget,
                length_function=self.tokenizer.count_content_tokens,
                keep_separator=True,
                strip_whitespace=True,
            )
        else:
            splitter = self._splitter

        initial_pieces = splitter.split_text(raw_text)
        final_pieces: list[str] = []
        for piece in initial_pieces:
            piece = piece.strip()
            if not piece:
                continue
            sub_pieces = (
                [piece]
                if self.tokenizer.count_content_tokens(piece) <= body_budget
                else self.tokenizer.split_by_exact_tokens(
                    piece,
                    max_content_tokens=body_budget,
                    overlap_tokens=overlap_budget,
                )
            )
            for sub in sub_pieces:
                combined = f"{prefix}{sub}".strip() if prefix else sub.strip()
                if self.tokenizer.count_total_tokens(combined) > self.tokenizer.max_input_tokens:
                    # Drop prefix if combining bumped total tokens across boundary.
                    combined = sub.strip()
                if combined:
                    final_pieces.append(combined)
        return final_pieces

    def chunk_document(self, doc: Document) -> list[Document]:
        """Split one ingested LangChain Document into truncation-verified chunk Documents."""
        text = doc.page_content.strip()
        if not text:
            return []

        if self.settings.strategy == "fixed_token":
            pieces = self._split_fixed(text)
        elif self.settings.strategy == "boundary_aware":
            pieces = self._split_boundary_aware(doc)
        else:
            raise ValueError(f"Unsupported chunking strategy: {self.settings.strategy}")

        evidence_id = str(doc.metadata.get("evidence_id") or doc.metadata.get("doc_id") or "doc")
        total = len(pieces)
        out: list[Document] = []
        for idx, piece in enumerate(pieces, start=1):
            content_tokens = self.tokenizer.count_content_tokens(piece)
            total_tokens = self.tokenizer.count_total_tokens(piece)
            text_sha = hashlib.sha256(piece.encode("utf-8")).hexdigest()
            meta = dict(doc.metadata)
            meta.update(
                {
                    "chunk_id": f"{evidence_id}::c{idx:04d}",
                    "chunk_index": idx,
                    "chunk_total_in_source": total,
                    "chunk_content_tokens": content_tokens,
                    "chunk_total_tokens_with_special": total_tokens,
                    "chunk_text_sha256": text_sha,
                    "chunking_strategy": self.settings.strategy,
                    "chunk_size_tokens": self.settings.chunk_size_tokens,
                    "chunk_overlap_tokens": self.settings.chunk_overlap_tokens,
                }
            )
            out.append(Document(page_content=piece, metadata=meta))

        assert_no_truncation(out, self.tokenizer)
        return out

    def chunk_documents(self, docs: list[Document]) -> list[Document]:
        """Chunk a sequence of Documents with end-to-end zero-truncation enforcement."""
        chunks: list[Document] = []
        for doc in docs:
            chunks.extend(self.chunk_document(doc))
        assert_no_truncation(chunks, self.tokenizer)
        return chunks
