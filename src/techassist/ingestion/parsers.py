"""Multi-format parsers outputting LangChain Documents with validated evidence metadata."""

from __future__ import annotations

import gc
import importlib.metadata
import re
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup, Comment, NavigableString, Tag
from langchain_core.documents import Document

from techassist.ingestion.models import EvidenceMetadata, PDFDocumentAudit

_RE_SLUG = re.compile(r"[^a-z0-9]+")
_RE_FENCE = re.compile(r"^\s*(```+|~~~+)")
_RE_MD_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
_RE_TABLE_SEP = re.compile(r"^\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$")
_RE_CAPTION_LINE = re.compile(r"^\s*(?:\*|\*\*|)(?:Table|Figure|Listing)\s+\d+[:.]", re.IGNORECASE)
_RE_TXT_HEADING = re.compile(
    r"^(SUMMARY|ABSTRACT|QUESTION|ANSWER|PROBLEM|SYMPTOM|SYMPTOMS|CAUSE|ROOT CAUSE|"
    r"ENVIRONMENT|DIAGNOSING THE PROBLEM|RESOLVING THE PROBLEM|RESOLUTION|WORKAROUND|"
    r"SOLUTION|STEPS|PROCEDURE|PREREQUISITES|RELATED INFORMATION|REFERENCES|ERROR MESSAGE)\s*:?\s*$"
)


def _slugify(value: str, max_len: int = 48) -> str:
    slug = _RE_SLUG.sub("-", value.lower()).strip("-")
    if not slug:
        return "section"
    return slug[:max_len].strip("-") or "section"


def _package_version(dist_name: str) -> str:
    try:
        return importlib.metadata.version(dist_name)
    except importlib.metadata.PackageNotFoundError:
        return "unknown"


def _make_evidence_doc(
    *,
    content: str,
    doc_id: str,
    corpus_id: str,
    dataset_version: str,
    source_format: str,
    evidence_id: str,
    source_sha256: str,
    parser_backend: str,
    parser_version: str,
    ocr_applied: bool,
    page: int | None = None,
    page_span: list[int] | None = None,
    section: str | None = None,
    passage_id: str | None = None,
    title: str | None = None,
    url: str | None = None,
    headings: list[str] | None = None,
    table_count: int = 0,
    code_block_count: int = 0,
    caption_count: int = 0,
    element_types: list[str] | None = None,
    blank_page: bool = False,
) -> Document:
    meta = EvidenceMetadata(
        doc_id=doc_id,
        corpus_id=corpus_id,
        dataset_version=dataset_version,
        source_format=source_format,  # type: ignore[arg-type]
        evidence_id=evidence_id,
        source_sha256=source_sha256,
        parser_backend=parser_backend,
        parser_version=parser_version,
        ocr_applied=ocr_applied,
        page=page,
        page_span=page_span,
        section=section,
        passage_id=passage_id,
        title=title,
        url=url,
        headings=headings or [],
        table_count=table_count,
        code_block_count=code_block_count,
        caption_count=caption_count,
        element_types=element_types or ["text"],
        blank_page=blank_page,
    )
    return Document(page_content=content, metadata=meta.model_dump())


class PyMuPDFParser:
    """Fast native-text PDF parser (V0 experimental control)."""

    backend_name = "pymupdf"

    def __init__(self) -> None:
        self.version = _package_version("PyMuPDF")

    def parse_page_range(
        self,
        pdf_path: Path,
        *,
        corpus_id: str,
        dataset_version: str,
        source_sha256: str,
        start_page: int = 1,
        end_page: int | None = None,
        doc_id: str | None = None,
    ) -> list[Document]:
        """Parse 1-indexed inclusive PDF page range into LangChain Documents."""
        import pymupdf

        resolved_doc_id = doc_id or pdf_path.name
        docs: list[Document] = []
        with pymupdf.open(pdf_path) as pdf:
            last_page = min(end_page or pdf.page_count, pdf.page_count)
            if start_page < 1 or start_page > last_page:
                raise ValueError(
                    f"Invalid page range ({start_page}, {last_page}) for {pdf_path.name}"
                )
            for page_no in range(start_page, last_page + 1):
                raw_text = pdf[page_no - 1].get_text("text", sort=True)
                clean_text = raw_text.strip()
                docs.append(
                    _make_evidence_doc(
                        content=clean_text,
                        doc_id=resolved_doc_id,
                        corpus_id=corpus_id,
                        dataset_version=dataset_version,
                        source_format="pdf",
                        evidence_id=f"{resolved_doc_id}#page={page_no}",
                        source_sha256=source_sha256,
                        parser_backend=self.backend_name,
                        parser_version=self.version,
                        ocr_applied=False,
                        page=page_no,
                        element_types=["blank"] if not clean_text else ["text"],
                        blank_page=(not bool(clean_text)),
                    )
                )
        return docs


def plan_pdf_batches(
    page_count: int,
    *,
    batch_size_pages: int = 10,
    ocr_mode: str = "audit_gated",
    audit: PDFDocumentAudit | None = None,
    start_page: int = 1,
    end_page: int | None = None,
) -> list[dict[str, Any]]:
    """Plan bounded contiguous page batches preserving OCR gating and blank-page skipping."""
    last_page = min(end_page or page_count, page_count)
    if start_page < 1 or start_page > last_page:
        raise ValueError(f"Invalid page range ({start_page}, {last_page}) for page_count={page_count}")

    if ocr_mode == "audit_gated":
        if audit is None:
            raise ValueError("audit_gated OCR mode requires a verified PDFDocumentAudit.")
        ocr_pages = set(audit.selective_ocr_pages)
        blank_pages = set(audit.blank_pages)
    elif ocr_mode == "always":
        ocr_pages = set(range(start_page, last_page + 1))
        blank_pages = set()
    elif ocr_mode == "off":
        ocr_pages = set()
        blank_pages = set()
    else:
        raise ValueError(f"Unsupported pdf_ocr_mode: {ocr_mode}")

    # Group contiguous runs that share (is_blank, do_ocr), split cleanly at batch_size_pages.
    batches: list[dict[str, Any]] = []
    cur_kind: tuple[bool, bool] | None = None
    run_start = start_page

    def _emit_runs(s: int, e: int, is_blank: bool, do_ocr: bool) -> None:
        if is_blank:
            batches.append(
                {
                    "page_start": s,
                    "page_end": e,
                    "do_ocr": False,
                    "blank_only": True,
                }
            )
            return
        pos = s
        while pos <= e:
            chunk_end = min(pos + batch_size_pages - 1, e)
            batches.append(
                {
                    "page_start": pos,
                    "page_end": chunk_end,
                    "do_ocr": do_ocr,
                    "blank_only": False,
                }
            )
            pos = chunk_end + 1

    for p in range(start_page, last_page + 1):
        kind = (p in blank_pages, p in ocr_pages)
        if cur_kind is None:
            cur_kind = kind
            run_start = p
        elif kind != cur_kind:
            _emit_runs(run_start, p - 1, cur_kind[0], cur_kind[1])
            cur_kind = kind
            run_start = p
    if cur_kind is not None:
        _emit_runs(run_start, last_page, cur_kind[0], cur_kind[1])
    return batches


class DoclingPDFParser:
    """Layout- and table-aware PDF parser with audit-gated selective OCR (V1 baseline)."""

    backend_name = "docling"

    def __init__(self, *, do_table_structure: bool = True) -> None:
        self.version = _package_version("docling")
        self.do_table_structure = do_table_structure
        self._converters: dict[bool, Any] = {}

    def _get_converter(self, do_ocr: bool) -> Any:
        if do_ocr not in self._converters:
            from docling.datamodel.base_models import InputFormat
            from docling.datamodel.pipeline_options import PdfPipelineOptions
            from docling.document_converter import DocumentConverter, PdfFormatOption

            opts = PdfPipelineOptions(
                do_ocr=do_ocr,
                do_table_structure=self.do_table_structure,
            )
            self._converters[do_ocr] = DocumentConverter(
                format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)}
            )
        return self._converters[do_ocr]

    def close(self) -> None:
        """Release cached Docling converters and run garbage collection."""
        self._converters.clear()
        gc.collect()

    def parse_batch(
        self,
        pdf_path: Path,
        *,
        corpus_id: str,
        dataset_version: str,
        source_sha256: str,
        start_page: int,
        end_page: int,
        do_ocr: bool,
        blank_only: bool = False,
        doc_id: str | None = None,
        preserve_multipage_prov: bool = False,
    ) -> list[Document]:
        """Parse one bounded page batch into page-aligned LangChain Documents."""
        resolved_doc_id = doc_id or pdf_path.name
        if blank_only:
            return [
                _make_evidence_doc(
                    content="",
                    doc_id=resolved_doc_id,
                    corpus_id=corpus_id,
                    dataset_version=dataset_version,
                    source_format="pdf",
                    evidence_id=f"{resolved_doc_id}#page={page_no}",
                    source_sha256=source_sha256,
                    parser_backend=self.backend_name,
                    parser_version=self.version,
                    ocr_applied=False,
                    page=page_no,
                    element_types=["blank"],
                    blank_page=True,
                )
                for page_no in range(start_page, end_page + 1)
            ]

        converter = self._get_converter(do_ocr=do_ocr)
        res = converter.convert(pdf_path, page_range=(start_page, end_page))
        dl_doc = res.document
        returned_pages = sorted(dl_doc.pages.keys())
        for p in returned_pages:
            if p < start_page or p > end_page:
                raise RuntimeError(
                    f"Docling returned out-of-range page_no={p} for requested ({start_page}, {end_page})"
                )

        docs: list[Document] = []
        running_headings: list[str] = []
        for page_no in range(start_page, end_page + 1):
            md = dl_doc.export_to_markdown(page_no=page_no).strip()
            headings: list[str] = []
            table_count = 0
            code_count = 0
            caption_count = 0
            elem_types: list[str] = []
            seen_elems: set[str] = set()
            span_pages: set[int] = {page_no}

            for item, _level in dl_doc.iterate_items(page_no=page_no):
                if preserve_multipage_prov:
                    for pr in getattr(item, "prov", None) or []:
                        pno = getattr(pr, "page_no", None)
                        if isinstance(pno, int) and pno >= 1:
                            span_pages.add(pno)
                label_obj = getattr(item, "label", None)
                label_str = (
                    label_obj.value
                    if hasattr(label_obj, "value")
                    else str(label_obj or type(item).__name__).lower()
                )
                if label_str not in seen_elems:
                    seen_elems.add(label_str)
                    elem_types.append(label_str)
                if label_str in ("title", "section_header"):
                    txt = getattr(item, "text", "")
                    if txt and txt.strip():
                        clean_h = txt.strip()
                        headings.append(clean_h)
                        if preserve_multipage_prov and (
                            not running_headings or running_headings[-1].lower() != clean_h.lower()
                        ):
                            running_headings = (running_headings + [clean_h])[-3:]
                elif label_str == "table":
                    table_count += 1
                elif label_str == "code":
                    code_count += 1
                elif label_str == "caption":
                    caption_count += 1

            effective_headings = (
                headings if (headings or not preserve_multipage_prov) else list(running_headings)
            )
            effective_span = (
                sorted(span_pages) if (preserve_multipage_prov and len(span_pages) > 1) else None
            )
            docs.append(
                _make_evidence_doc(
                    content=md,
                    doc_id=resolved_doc_id,
                    corpus_id=corpus_id,
                    dataset_version=dataset_version,
                    source_format="pdf",
                    evidence_id=f"{resolved_doc_id}#page={page_no}",
                    source_sha256=source_sha256,
                    parser_backend=self.backend_name,
                    parser_version=self.version,
                    ocr_applied=do_ocr,
                    page=page_no,
                    page_span=effective_span,
                    headings=effective_headings,
                    table_count=table_count,
                    code_block_count=code_count,
                    caption_count=caption_count,
                    element_types=elem_types or (["blank"] if not md else ["text"]),
                    blank_page=(not bool(md)),
                )
            )
        gc.collect()
        return docs


class TextDocumentParser:
    """Section-preserving parser for IBM TechQA and general plain-text technical documents."""

    backend_name = "text_structured"
    version = "1.0"

    def parse_text(
        self,
        text: str,
        *,
        doc_id: str,
        corpus_id: str,
        dataset_version: str,
        source_sha256: str,
        title: str | None = None,
        url: str | None = None,
        preserve_dl_and_text: bool = False,
    ) -> list[Document]:
        """Parse plain-text document into section-scoped LangChain Documents."""
        lines = text.splitlines()
        parsed_title = title
        body_start = 0

        if lines and lines[0].startswith("Title:"):
            parsed_title = parsed_title or lines[0][len("Title:") :].strip()
            body_start = 1
            while body_start < len(lines) and not lines[body_start].strip():
                body_start += 1
            if body_start < len(lines) and lines[body_start].strip() == "Text:":
                body_start += 1

        sections: list[tuple[str, list[str]]] = []
        cur_section = "Overview"
        cur_lines: list[str] = []

        for raw in lines[body_start:]:
            stripped = raw.strip()
            md_m = _RE_MD_HEADING.match(stripped)
            if md_m:
                if cur_lines and any(line.strip() for line in cur_lines):
                    sections.append((cur_section, cur_lines))
                cur_section = md_m.group(2).strip()
                cur_lines = [stripped]
                continue
            txt_m = _RE_TXT_HEADING.match(stripped)
            if txt_m:
                if cur_lines and any(line.strip() for line in cur_lines):
                    sections.append((cur_section, cur_lines))
                cur_section = txt_m.group(1).title()
                cur_lines = [stripped]
                continue
            cur_lines.append(raw)

        if cur_lines and any(line.strip() for line in cur_lines):
            sections.append((cur_section, cur_lines))

        if not sections:
            clean = text.strip()
            sections = [("Overview", [clean] if clean else [""])]

        docs: list[Document] = []
        for idx, (sec_name, sec_lines) in enumerate(sections, start=1):
            passage_id = f"p{idx:04d}"
            slug = _slugify(sec_name)
            body = "\n".join(sec_lines).strip()
            content = f"# {parsed_title}\n\n{body}" if (idx == 1 and parsed_title and parsed_title not in body) else body
            headings = [h for h in (parsed_title, sec_name) if h]
            docs.append(
                _make_evidence_doc(
                    content=content,
                    doc_id=doc_id,
                    corpus_id=corpus_id,
                    dataset_version=dataset_version,
                    source_format="txt",
                    evidence_id=f"{doc_id}#section={slug}&passage={passage_id}",
                    source_sha256=source_sha256,
                    parser_backend=self.backend_name,
                    parser_version=self.version,
                    ocr_applied=False,
                    section=sec_name,
                    passage_id=passage_id,
                    title=parsed_title,
                    url=url,
                    headings=headings,
                    element_types=["section", "text"],
                )
            )
        return docs


def _table_tag_to_markdown(table_tag: Tag) -> tuple[str, bool]:
    """Convert an HTML <table> into clean Markdown pipe-table text."""
    caption_tag = table_tag.find("caption")
    caption_text = caption_tag.get_text(" ", strip=True) if caption_tag else ""
    rows: list[list[str]] = []
    for tr in table_tag.find_all("tr"):
        cells = [
            " ".join(cell.get_text(" ", strip=True).split()).replace("|", "\\|")
            for cell in tr.find_all(["th", "td"], recursive=False)
        ]
        if not cells:
            cells = [
                " ".join(cell.get_text(" ", strip=True).split()).replace("|", "\\|")
                for cell in tr.find_all(["th", "td"])
            ]
        if cells:
            rows.append(cells)

    if not rows:
        return (f"Table: {caption_text}" if caption_text else "", bool(caption_text))

    col_count = max(len(r) for r in rows)
    norm_rows = [r + [""] * (col_count - len(r)) for r in rows]
    lines: list[str] = []
    if caption_text:
        lines.append(f"Table: {caption_text}")
    lines.append("| " + " | ".join(norm_rows[0]) + " |")
    lines.append("| " + " | ".join(["---"] * col_count) + " |")
    for row in norm_rows[1:]:
        lines.append("| " + " | ".join(row) + " |")
    return ("\n".join(lines), bool(caption_text))


class HTMLDocumentParser:
    """Structure-aware HTML parser built on BeautifulSoup4 + lxml."""

    backend_name = "bs4_lxml"

    def __init__(self) -> None:
        self.version = f"bs4={_package_version('beautifulsoup4')};lxml={_package_version('lxml')}"

    def parse_html(
        self,
        html: str,
        *,
        doc_id: str,
        corpus_id: str,
        dataset_version: str,
        source_sha256: str,
        title: str | None = None,
        url: str | None = None,
        preserve_dl_and_text: bool = False,
    ) -> list[Document]:
        """Parse HTML into section-scoped LangChain Documents with tables/code/headings."""
        soup = BeautifulSoup(html, "lxml")
        for noisy in soup.find_all(["script", "style", "nav", "footer", "noscript"]):
            noisy.decompose()

        html_title = soup.title.get_text(" ", strip=True) if soup.title else None
        resolved_title = title or html_title
        root = soup.find("main") or soup.find("article") or soup.body or soup

        heading_stack: list[tuple[int, str]] = []
        blocks: list[tuple[str, list[str], str, int, int, int, set[str]]] = []
        cur_section = resolved_title or "Document Root"
        cur_headings: list[str] = [resolved_title] if resolved_title else []
        cur_parts: list[str] = []
        cur_tables = 0
        cur_codes = 0
        cur_captions = 0
        cur_elems: set[str] = set()

        def _flush() -> None:
            nonlocal cur_parts, cur_tables, cur_codes, cur_captions, cur_elems
            if any(p.strip() for p in cur_parts):
                blocks.append(
                    (
                        cur_section,
                        list(cur_headings),
                        "\n\n".join(cur_parts).strip(),
                        cur_tables,
                        cur_codes,
                        cur_captions,
                        set(cur_elems) or {"text"},
                    )
                )
            cur_parts = []
            cur_tables = 0
            cur_codes = 0
            cur_captions = 0
            cur_elems = set()

        target_tags = {
            "h1",
            "h2",
            "h3",
            "h4",
            "h5",
            "h6",
            "p",
            "pre",
            "table",
            "blockquote",
            "figcaption",
            "ul",
            "ol",
        }
        container_skip = {"table", "pre", "ul", "ol"}
        if preserve_dl_and_text:
            target_tags.update({"dl", "summary"})
            container_skip.add("dl")

        # Only inspect top-most matching structural nodes to avoid double-counting nested tags.
        for node in root.descendants:
            if (
                preserve_dl_and_text
                and isinstance(node, NavigableString)
                and not isinstance(node, Comment)
            ):
                if any(
                    isinstance(parent, Tag) and parent is not root and parent.name in target_tags
                    for parent in node.parents
                ):
                    continue
                bare_txt = " ".join(str(node).split())
                if bare_txt and (not cur_parts or cur_parts[-1] != bare_txt):
                    cur_parts.append(bare_txt)
                    cur_elems.add("text")
                continue
            if not isinstance(node, Tag) or node.name not in target_tags:
                continue
            if any(
                isinstance(parent, Tag) and parent is not root and parent.name in container_skip
                for parent in node.parents
            ):
                continue

            if node.name in {"h1", "h2", "h3", "h4", "h5", "h6"}:
                text = " ".join(node.get_text(" ", strip=True).split())
                if not text:
                    continue
                level = int(node.name[1])
                _flush()
                heading_stack = [(lvl, h) for lvl, h in heading_stack if lvl < level]
                heading_stack.append((level, text))
                cur_section = text
                cur_headings = [h for _, h in heading_stack]
                cur_parts.append(f"{'#' * level} {text}")
                cur_elems.add("heading")
                if resolved_title is None and level == 1:
                    resolved_title = text
            elif node.name == "table":
                md_table, has_cap = _table_tag_to_markdown(node)
                if md_table:
                    cur_parts.append(md_table)
                    cur_tables += 1
                    cur_elems.add("table")
                    if has_cap:
                        cur_captions += 1
                        cur_elems.add("caption")
            elif node.name == "pre":
                code_text = node.get_text("\n", strip=False).strip("\n")
                if code_text.strip():
                    cur_parts.append(f"```\n{code_text}\n```")
                    cur_codes += 1
                    cur_elems.add("code")
            elif node.name == "figcaption":
                cap = " ".join(node.get_text(" ", strip=True).split())
                if cap:
                    cur_parts.append(f"Caption: {cap}")
                    cur_captions += 1
                    cur_elems.add("caption")
            elif node.name in {"ul", "ol"}:
                items = [
                    " ".join(li.get_text(" ", strip=True).split())
                    for li in node.find_all("li", recursive=False)
                ]
                bullets = [f"- {it}" for it in items if it]
                if bullets:
                    cur_parts.append("\n".join(bullets))
                    cur_elems.add("list")
            elif node.name == "dl" and preserve_dl_and_text:
                dl_lines: list[str] = []
                cur_terms: list[str] = []
                for child in node.find_all(["dt", "dd"]):
                    txt = " ".join(child.get_text(" ", strip=True).split())
                    if not txt:
                        continue
                    if child.name == "dt":
                        cur_terms.append(txt)
                    else:
                        if cur_terms:
                            dl_lines.append(f"- **{' / '.join(cur_terms)}**: {txt}")
                            cur_terms = []
                        else:
                            dl_lines.append(f"- {txt}")
                for rem in cur_terms:
                    dl_lines.append(f"- **{rem}**")
                if dl_lines:
                    cur_parts.append("\n".join(dl_lines))
                    cur_elems.add("list")
            else:
                txt = " ".join(node.get_text(" ", strip=True).split())
                if txt:
                    cur_parts.append(txt)
                    cur_elems.add("text")

        _flush()
        if not blocks:
            fallback = " ".join(root.get_text(" ", strip=True).split())
            blocks = [
                (
                    cur_section,
                    cur_headings,
                    fallback,
                    0,
                    0,
                    0,
                    {"text"} if fallback else {"blank"},
                )
            ]

        docs: list[Document] = []
        for idx, (sec_name, sec_headings, text, n_tbl, n_code, n_cap, elems) in enumerate(
            blocks, start=1
        ):
            passage_id = f"p{idx:04d}"
            slug = _slugify(sec_name)
            docs.append(
                _make_evidence_doc(
                    content=text,
                    doc_id=doc_id,
                    corpus_id=corpus_id,
                    dataset_version=dataset_version,
                    source_format="html",
                    evidence_id=f"{doc_id}#section={slug}&passage={passage_id}",
                    source_sha256=source_sha256,
                    parser_backend=self.backend_name,
                    parser_version=self.version,
                    ocr_applied=False,
                    section=sec_name,
                    passage_id=passage_id,
                    title=resolved_title,
                    url=url,
                    headings=sec_headings,
                    table_count=n_tbl,
                    code_block_count=n_code,
                    caption_count=n_cap,
                    element_types=sorted(elems),
                )
            )
        return docs


class MarkdownDocumentParser:
    """Fence-aware Markdown parser preserving headings, tables, code blocks, and captions."""

    backend_name = "markdown_structured"
    version = "1.0"

    def parse_markdown(
        self,
        markdown_text: str,
        *,
        doc_id: str,
        corpus_id: str,
        dataset_version: str,
        source_sha256: str,
        title: str | None = None,
        url: str | None = None,
        preserve_dl_and_text: bool = False,
    ) -> list[Document]:
        """Parse Markdown into section-scoped LangChain Documents without splitting inside fences."""
        heading_stack: list[tuple[int, str]] = []
        blocks: list[tuple[str, list[str], str, int, int, int, set[str]]] = []

        resolved_title = title
        cur_section = resolved_title or "Document Root"
        cur_headings: list[str] = [resolved_title] if resolved_title else []
        cur_lines: list[str] = []
        in_fence = False
        fence_char = ""
        cur_tables = 0
        cur_codes = 0
        cur_captions = 0
        cur_elems: set[str] = set()

        def _flush() -> None:
            nonlocal cur_lines, cur_tables, cur_codes, cur_captions, cur_elems
            text = "\n".join(cur_lines).strip()
            if text:
                blocks.append(
                    (
                        cur_section,
                        list(cur_headings),
                        text,
                        cur_tables,
                        cur_codes,
                        cur_captions,
                        set(cur_elems) or {"text"},
                    )
                )
            cur_lines = []
            cur_tables = 0
            cur_codes = 0
            cur_captions = 0
            cur_elems = set()

        lines = markdown_text.splitlines()
        for i, raw in enumerate(lines):
            fence_m = _RE_FENCE.match(raw)
            if fence_m:
                marker = fence_m.group(1)[0]
                if not in_fence:
                    in_fence = True
                    fence_char = marker
                    cur_codes += 1
                    cur_elems.add("code")
                elif marker == fence_char:
                    in_fence = False
                    fence_char = ""
                cur_lines.append(raw)
                continue

            if not in_fence:
                hd_m = _RE_MD_HEADING.match(raw)
                if hd_m:
                    level = len(hd_m.group(1))
                    heading_txt = hd_m.group(2).strip()
                    if heading_txt:
                        _flush()
                        heading_stack = [(lvl, h) for lvl, h in heading_stack if lvl < level]
                        heading_stack.append((level, heading_txt))
                        cur_section = heading_txt
                        cur_headings = [h for _, h in heading_stack]
                        if resolved_title is None and level == 1:
                            resolved_title = heading_txt
                        cur_lines.append(raw)
                        cur_elems.add("heading")
                        continue

                if _RE_TABLE_SEP.match(raw) and i > 0 and "|" in lines[i - 1]:
                    cur_tables += 1
                    cur_elems.add("table")
                if _RE_CAPTION_LINE.match(raw):
                    cur_captions += 1
                    cur_elems.add("caption")
                elif raw.strip():
                    cur_elems.add("text")

            cur_lines.append(raw)

        _flush()
        if not blocks:
            clean = markdown_text.strip()
            blocks = [
                (
                    cur_section,
                    cur_headings,
                    clean,
                    0,
                    0,
                    0,
                    {"text"} if clean else {"blank"},
                )
            ]

        docs: list[Document] = []
        for idx, (sec_name, sec_headings, text, n_tbl, n_code, n_cap, elems) in enumerate(
            blocks, start=1
        ):
            passage_id = f"p{idx:04d}"
            slug = _slugify(sec_name)
            docs.append(
                _make_evidence_doc(
                    content=text,
                    doc_id=doc_id,
                    corpus_id=corpus_id,
                    dataset_version=dataset_version,
                    source_format="markdown",
                    evidence_id=f"{doc_id}#section={slug}&passage={passage_id}",
                    source_sha256=source_sha256,
                    parser_backend=self.backend_name,
                    parser_version=self.version,
                    ocr_applied=False,
                    section=sec_name,
                    passage_id=passage_id,
                    title=resolved_title,
                    url=url,
                    headings=sec_headings,
                    table_count=n_tbl,
                    code_block_count=n_code,
                    caption_count=n_cap,
                    element_types=sorted(elems),
                )
            )
        return docs
