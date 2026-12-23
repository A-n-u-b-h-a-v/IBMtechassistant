"""Typed-element document-specific chunker for IBM Redbooks (V2 Phase 2)."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

import yaml
from langchain_core.documents import Document
from pydantic import BaseModel, Field

from techassist.chunking.tokenizer import EmbeddingTokenizer

ElementKind = Literal[
    "heading",
    "table",
    "command_block",
    "procedure_step",
    "troubleshooting_scenario",
    "prose",
]

_RE_HEADING = re.compile(r"^(#{1,6})\s+(.+)$")
_RE_FENCE = re.compile(r"^\s*(```|~~~)")
_RE_TABLE_ROW = re.compile(r"^\s*\|.*\|\s*$")
_RE_TABLE_SEP = re.compile(r"^\s*\|[\s:\-|]+\|\s*$")
_RE_PROC_STEP = re.compile(r"^\s*(?:\d{1,2}[.)]\s+|Step\s+\d+\b)", re.IGNORECASE)
_RE_TROUBLE = re.compile(
    r"^\s*(?:#+\s*)?(?:Problem|Symptom|Cause|Resolution|Solution|Workaround|Diagnosis)\s*[:\-]",
    re.IGNORECASE,
)
_RE_CMD_LINE = re.compile(
    r"^\s*(?:\$\s+|#\s+|wsadmin>|db2\s+|datapower\(|configure\s+terminal|show\s+)",
    re.IGNORECASE,
)


class DocumentChunkPolicy(BaseModel):
    """Per-document chunking strategy, target token band, and product/version metadata."""

    strategy: str
    min_target_tokens: int = Field(ge=64, le=448)
    max_target_tokens: int = Field(ge=128, le=448)
    product: str
    version: str
    platform: str
    profile: str


class RedbooksChunkingPolicyConfig(BaseModel):
    """Top-level V2 Redbooks document-specific chunking policy configuration."""

    policy_version: str = "v2.0"
    prose_overlap_tokens: int = Field(default=36, ge=24, le=48)
    logical_element_overlap_tokens: int = Field(default=0, ge=0, le=0)
    max_breadcrumb_tokens: int = Field(default=48, ge=1, le=48)
    hard_max_content_tokens: int = Field(default=448, ge=128, le=448)
    hard_max_bge_tokens: int = Field(default=512, ge=128, le=512)
    parent_window_min_tokens: int = Field(default=900, ge=600)
    parent_window_max_tokens: int = Field(default=1200, ge=900)
    documents: dict[str, DocumentChunkPolicy]


def load_redbooks_policies(path: Path) -> RedbooksChunkingPolicyConfig:
    """Load and validate Redbooks V2 chunking policies YAML."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return RedbooksChunkingPolicyConfig.model_validate(raw)


@dataclass
class TypedElement:
    """Single logical structural element extracted across one or more PDF pages."""

    kind: ElementKind
    text: str
    source_pages: list[int]
    headings: list[str] = field(default_factory=list)
    splittable: bool = False


def _merge_pages(a: list[int], b: list[int]) -> list[int]:
    return sorted(set(a) | set(b))


def extract_typed_elements_from_pages(
    page_docs: list[Document],
    *,
    policy: DocumentChunkPolicy,
) -> list[TypedElement]:
    """Parse an ordered list of PDF page Documents into cross-page reconstructed TypedElements."""
    ordered = sorted(page_docs, key=lambda d: int(d.metadata.get("page") or 0))
    elements: list[TypedElement] = []
    heading_stack: list[str] = []

    in_fence = False
    fence_lines: list[str] = []
    fence_pages: list[int] = []

    table_lines: list[str] = []
    table_pages: list[int] = []

    prose_lines: list[str] = []
    prose_pages: list[int] = []

    def _flush_prose() -> None:
        nonlocal prose_lines, prose_pages
        txt = "\n".join(prose_lines).strip()
        if txt:
            kind: ElementKind = "prose"
            if policy.strategy == "troubleshooting_parent_child" and _RE_TROUBLE.search(txt):
                kind = "troubleshooting_scenario"
            elif _RE_PROC_STEP.match(txt) and len(txt.splitlines()) >= 2:
                kind = "procedure_step"
            elements.append(
                TypedElement(
                    kind=kind,
                    text=txt,
                    source_pages=sorted(set(prose_pages)),
                    headings=list(heading_stack),
                    splittable=(kind == "prose"),
                )
            )
        prose_lines = []
        prose_pages = []

    def _flush_table() -> None:
        nonlocal table_lines, table_pages
        if table_lines:
            txt = "\n".join(table_lines).strip()
            pages = sorted(set(table_pages))
            # Merge continuation table from previous page if header or column structure matches.
            if (
                elements
                and elements[-1].kind == "table"
                and pages
                and elements[-1].source_pages
                and pages[0] <= elements[-1].source_pages[-1] + 1
            ):
                prev = elements[-1]
                prev_rows = prev.text.splitlines()
                cur_rows = txt.splitlines()
                if (
                    len(prev_rows) >= 2
                    and len(cur_rows) >= 2
                    and prev_rows[0].strip() == cur_rows[0].strip()
                    and _RE_TABLE_SEP.match(cur_rows[1])
                ):
                    cur_rows = cur_rows[2:]
                prev.text = "\n".join(prev_rows + cur_rows).strip()
                prev.source_pages = _merge_pages(prev.source_pages, pages)
            else:
                elements.append(
                    TypedElement(
                        kind="table",
                        text=txt,
                        source_pages=pages,
                        headings=list(heading_stack),
                        splittable=False,
                    )
                )
        table_lines = []
        table_pages = []

    for doc in ordered:
        page_no = int(doc.metadata.get("page") or 1)
        content = doc.page_content.strip()
        if not content or doc.metadata.get("blank_page"):
            continue
        for raw_line in content.splitlines():
            stripped = raw_line.strip()
            if _RE_FENCE.match(raw_line):
                if not in_fence:
                    _flush_table()
                    _flush_prose()
                    in_fence = True
                    fence_lines = [raw_line]
                    fence_pages = [page_no]
                else:
                    fence_lines.append(raw_line)
                    fence_pages.append(page_no)
                    elements.append(
                        TypedElement(
                            kind="command_block",
                            text="\n".join(fence_lines).strip(),
                            source_pages=sorted(set(fence_pages)),
                            headings=list(heading_stack),
                            splittable=False,
                        )
                    )
                    in_fence = False
                    fence_lines = []
                    fence_pages = []
                continue

            if in_fence:
                fence_lines.append(raw_line)
                fence_pages.append(page_no)
                continue

            if _RE_TABLE_ROW.match(raw_line):
                _flush_prose()
                table_lines.append(raw_line)
                table_pages.append(page_no)
                continue
            elif table_lines and not stripped:
                # Blank line ends a table block; next page's flush still merges if adjacent.
                _flush_table()
                continue
            elif table_lines:
                _flush_table()

            hd_m = _RE_HEADING.match(stripped)
            if hd_m:
                _flush_prose()
                h_txt = hd_m.group(2).strip()
                if h_txt and (not heading_stack or heading_stack[-1].lower() != h_txt.lower()):
                    heading_stack = (heading_stack + [h_txt])[-4:]
                elements.append(
                    TypedElement(
                        kind="heading",
                        text=stripped,
                        source_pages=[page_no],
                        headings=list(heading_stack),
                        splittable=False,
                    )
                )
                continue

            if not stripped:
                _flush_prose()
                continue

            if _RE_CMD_LINE.match(raw_line) and not prose_lines:
                prose_lines.append(raw_line)
                prose_pages.append(page_no)
                continue

            # Start a new procedure step cleanly when a numbered step begins.
            if _RE_PROC_STEP.match(raw_line) and prose_lines:
                _flush_prose()

            prose_lines.append(raw_line)
            prose_pages.append(page_no)

    if in_fence and fence_lines:
        elements.append(
            TypedElement(
                kind="command_block",
                text="\n".join(fence_lines).strip(),
                source_pages=sorted(set(fence_pages)),
                headings=list(heading_stack),
                splittable=False,
            )
        )
    _flush_table()
    _flush_prose()
    return elements


class TypedElementChunker:
    """Document-policy-driven typed-element chunker preserving logical boundaries and provenance."""

    def __init__(
        self,
        policies: RedbooksChunkingPolicyConfig,
        tokenizer: EmbeddingTokenizer,
        *,
        include_contextual_prefix: bool = True,
    ) -> None:
        self.policies = policies
        self.tokenizer = tokenizer
        self.include_contextual_prefix = include_contextual_prefix

    def _build_breadcrumb(
        self,
        *,
        doc_id: str,
        policy: DocumentChunkPolicy,
        headings: list[str],
    ) -> str:
        if not self.include_contextual_prefix:
            return ""
        parts = [f"{policy.product} {policy.version}"]
        for h in headings:
            clean = h.strip()
            if clean and clean.lower() != parts[-1].lower():
                parts.append(clean)
        prefix = f"[Context: {' > '.join(parts)}]\n"
        while (
            len(parts) > 2
            and self.tokenizer.count_content_tokens(prefix) > self.policies.max_breadcrumb_tokens
        ):
            parts.pop(1)
            prefix = f"[Context: {' > '.join(parts)}]\n"
        if self.tokenizer.count_content_tokens(prefix) > self.policies.max_breadcrumb_tokens:
            prefix = f"[Context: {policy.product} {policy.version}]\n"
        return prefix

    def _split_oversized_table(
        self,
        table_text: str,
        max_body_tokens: int,
    ) -> list[str]:
        """Split an oversized Markdown table by rows while repeating header + separator."""
        lines = table_text.splitlines()
        if len(lines) < 3 or not _RE_TABLE_SEP.match(lines[1]):
            return self.tokenizer.split_by_exact_tokens(
                table_text, max_content_tokens=max_body_tokens, overlap_tokens=0
            )
        header = lines[:2]
        rows = lines[2:]
        out: list[str] = []
        cur = list(header)
        for row in rows:
            candidate = "\n".join(cur + [row])
            if self.tokenizer.count_content_tokens(candidate) <= max_body_tokens:
                cur.append(row)
            else:
                if len(cur) > 2:
                    out.append("\n".join(cur))
                    cur = list(header)
                if self.tokenizer.count_content_tokens("\n".join(cur + [row])) <= max_body_tokens:
                    cur.append(row)
                else:
                    # Single ultra-wide row: fall back to exact token split with header.
                    pieces = self.tokenizer.split_by_exact_tokens(
                        row, max_content_tokens=max(64, max_body_tokens - 32), overlap_tokens=0
                    )
                    for pc in pieces:
                        out.append("\n".join(header + [pc]))
                    cur = list(header)
        if len(cur) > 2:
            out.append("\n".join(cur))
        return out or [table_text]

    def _split_element_if_needed(
        self,
        el: TypedElement,
        max_body_tokens: int,
    ) -> list[TypedElement]:
        if self.tokenizer.count_content_tokens(el.text) <= max_body_tokens:
            return [el]
        if el.kind == "table":
            pieces = self._split_oversized_table(el.text, max_body_tokens)
            return [
                TypedElement(
                    kind="table",
                    text=p,
                    source_pages=list(el.source_pages),
                    headings=list(el.headings),
                    splittable=False,
                )
                for p in pieces
            ]
        overlap = self.policies.prose_overlap_tokens if el.kind == "prose" else 0
        overlap = min(overlap, max(0, max_body_tokens - 1))
        pieces = self.tokenizer.split_by_exact_tokens(
            el.text,
            max_content_tokens=max_body_tokens,
            overlap_tokens=overlap,
        )
        return [
            TypedElement(
                kind=el.kind,
                text=p,
                source_pages=list(el.source_pages),
                headings=list(el.headings),
                splittable=el.splittable,
            )
            for p in pieces
        ]

    def chunk_pdf_pages(
        self,
        *,
        doc_id: str,
        page_docs: list[Document],
        target_range_override: tuple[int, int] | None = None,
    ) -> tuple[list[Document], dict[str, dict[str, Any]]]:
        """Chunk one PDF's ordered pages per its document policy and build parent windows."""
        if doc_id not in self.policies.documents:
            raise KeyError(f"No Redbooks V2 chunking policy configured for doc_id={doc_id!r}")
        policy = self.policies.documents[doc_id]
        eff_max_target = (
            min(target_range_override[1], self.policies.hard_max_content_tokens)
            if target_range_override is not None
            else min(policy.max_target_tokens, self.policies.hard_max_content_tokens)
        )
        raw_elements = extract_typed_elements_from_pages(page_docs, policy=policy)

        # Normalize elements within hard max body budget (leaving room for breadcrumb <= 48 tokens).
        max_body_budget = min(
            eff_max_target,
            self.policies.hard_max_content_tokens - self.policies.max_breadcrumb_tokens,
        )
        atomic_elements: list[TypedElement] = []
        for el in raw_elements:
            atomic_elements.extend(self._split_element_if_needed(el, max_body_budget))

        # Pack consecutive logical elements up to policy.max_target_tokens (with 0 inter-element overlap).
        packed: list[tuple[list[TypedElement], str]] = []
        cur_els: list[TypedElement] = []
        cur_headings: list[str] = []

        def _flush_packed() -> None:
            nonlocal cur_els
            if not cur_els:
                return
            packed.append((list(cur_els), self._build_breadcrumb(doc_id=doc_id, policy=policy, headings=cur_headings)))
            cur_els = []

        for el in atomic_elements:
            if not cur_els:
                cur_els = [el]
                cur_headings = list(el.headings)
                continue

            prefix = self._build_breadcrumb(doc_id=doc_id, policy=policy, headings=cur_headings)
            candidate_body = "\n\n".join(e.text for e in cur_els + [el])
            cand_tokens = self.tokenizer.count_content_tokens(prefix + candidate_body)

            # Never break across a heading -> body transition if it fits; flush when exceeding target max.
            if cand_tokens <= eff_max_target:
                cur_els.append(el)
                if el.headings:
                    cur_headings = list(el.headings)
            else:
                _flush_packed()
                cur_els = [el]
                cur_headings = list(el.headings)

        _flush_packed()

        # Build parent windows (900-1,200 tokens) grouping sequential chunks.
        parent_store: dict[str, dict[str, Any]] = {}
        chunk_docs: list[Document] = []
        first_meta = page_docs[0].metadata if page_docs else {}
        corpus_id = str(first_meta.get("corpus_id") or "ibm_redbooks_pdfs")
        dataset_version = str(first_meta.get("dataset_version") or "v1.1")
        source_sha = str(first_meta.get("source_sha256") or "")

        cur_parent_texts: list[str] = []
        cur_parent_pages: list[int] = []
        cur_parent_idx = 0

        def _register_parent(pid: str, texts: list[str], pages: list[int]) -> None:
            parent_store[pid] = {
                "parent_id": pid,
                "doc_id": doc_id,
                "product": policy.product,
                "version": policy.version,
                "source_pages": sorted(set(pages)),
                "text": "\n\n".join(texts).strip(),
                "token_count": self.tokenizer.count_content_tokens("\n\n".join(texts).strip()),
            }

        pending_chunk_records: list[tuple[int, str, list[int], list[str], list[str]]] = []
        for idx, (els, prefix) in enumerate(packed):
            body = "\n\n".join(e.text for e in els).strip()
            full_text = f"{prefix}{body}".strip() if prefix else body
            # Final safety guarantee: never exceed hard_max_content_tokens (448) or 512 total BGE tokens.
            if self.tokenizer.count_content_tokens(full_text) > self.policies.hard_max_content_tokens:
                prefix_tok = self.tokenizer.count_content_tokens(prefix) if prefix else 0
                safe_body_pieces = self.tokenizer.split_by_exact_tokens(
                    body,
                    max_content_tokens=max(64, self.policies.hard_max_content_tokens - prefix_tok),
                    overlap_tokens=0,
                )
                full_text = f"{prefix}{safe_body_pieces[0]}".strip() if prefix else safe_body_pieces[0]

            pages = sorted({p for e in els for p in e.source_pages}) or [1]
            el_kinds = sorted({e.kind for e in els})
            headings = els[-1].headings if els else []
            pending_chunk_records.append((idx, full_text, pages, el_kinds, headings))

        # Assign parent IDs cleanly targeting 900-1,200 tokens per parent window.
        parent_id = f"{doc_id}::parent_{cur_parent_idx:04d}"
        for idx, full_text, pages, el_kinds, headings in pending_chunk_records:
            cand_parent = "\n\n".join(cur_parent_texts + [full_text])
            if (
                cur_parent_texts
                and self.tokenizer.count_content_tokens(cand_parent) > self.policies.parent_window_max_tokens
            ):
                _register_parent(parent_id, cur_parent_texts, cur_parent_pages)
                cur_parent_idx += 1
                parent_id = f"{doc_id}::parent_{cur_parent_idx:04d}"
                cur_parent_texts = []
                cur_parent_pages = []
            cur_parent_texts.append(full_text)
            cur_parent_pages.extend(pages)

            text_sha = hashlib.sha256(full_text.encode("utf-8")).hexdigest()
            chunk_id = f"{doc_id}#v2p={pages[0]}..{pages[-1]}#c{idx:04d}"
            ev_id = f"{doc_id}#page={pages[0]}"
            tok_cnt = self.tokenizer.count_content_tokens(full_text)
            chunk_docs.append(
                Document(
                    page_content=full_text,
                    metadata={
                        "chunk_id": chunk_id,
                        "chunk_index": idx,
                        "doc_id": doc_id,
                        "corpus_id": corpus_id,
                        "dataset_version": dataset_version,
                        "source_format": "pdf",
                        "source_sha256": source_sha,
                        "evidence_id": ev_id,
                        "page": pages[0],
                        "source_pages": pages,
                        "page_span": pages if len(pages) > 1 else None,
                        "headings": headings,
                        "element_types": el_kinds,
                        "strategy": policy.strategy,
                        "product": policy.product,
                        "version": policy.version,
                        "platform": policy.platform,
                        "profile": policy.profile,
                        "parent_id": parent_id,
                        "citation_provenance": f"{doc_id} pp.{pages[0]}-{pages[-1]}",
                        "chunk_content_tokens": tok_cnt,
                        "chunk_text_sha256": text_sha,
                    },
                )
            )

        if cur_parent_texts:
            _register_parent(parent_id, cur_parent_texts, cur_parent_pages)

        return chunk_docs, parent_store
