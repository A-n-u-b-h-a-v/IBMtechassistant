"""Configurable, resumable multi-format ingestion pipeline producing LangChain Documents."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import resource
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq
import pymupdf
from langchain_core.documents import Document

from techassist.ingestion.audit_pdfs import load_ingestion_config, sha256_file
from techassist.ingestion.models import (
    ArtifactIdentity,
    BatchCheckpointEntry,
    EvidenceMetadata,
    IngestionCheckpoint,
    IngestionConfig,
    IngestionProfileConfig,
    IngestionRunSummary,
    PDFDocumentAudit,
    PDFTextAuditReport,
)
from techassist.ingestion.parsers import (
    DoclingPDFParser,
    HTMLDocumentParser,
    MarkdownDocumentParser,
    PyMuPDFParser,
    TextDocumentParser,
    plan_pdf_batches,
)

_DISALLOWED_CORPUS_MARKERS = (
    "question_answers",
    "train.json",
    "techqa_rag_eval",
    "watsonx_docs_qa_v1",
    "techmanualqa",
    "data/manifests",
    "/splits/",
)


class BenchmarkIsolationError(ValueError):
    """Raised if an ingestion source touches QA benchmark splits or excluded datasets."""


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _peak_rss_mib() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


def _pkg_version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "unknown"


def assert_corpus_source_allowed(source: str | Path, *, corpus_id: str | None = None) -> None:
    """Prevent accidental indexing of QA benchmark splits, question files, or excluded corpora."""
    norm = str(source).replace("\\", "/").lower()
    if corpus_id and corpus_id.lower() in {"techqa_rag_eval_v1", "techqa_rag_eval_v1.1", "watsonx_docs_qa_v1", "watsonx_docs_qa_v1.1", "techmanualqa_350_700"}:
        raise BenchmarkIsolationError(
            f"Refusing to ingest benchmark suite or excluded corpus id: {corpus_id}"
        )
    if norm.endswith("question_answers") or "/question_answers/" in norm:
        raise BenchmarkIsolationError(f"Benchmark QA directory cannot be ingested: {source}")
    for marker in _DISALLOWED_CORPUS_MARKERS:
        if marker in norm and "/corpus/" not in norm and not norm.endswith("/corpus"):
            raise BenchmarkIsolationError(
                f"Disallowed benchmark/manifest source '{source}' matched isolation rule '{marker}'."
            )
    if norm.endswith("/splits") or "/splits/" in norm:
        raise BenchmarkIsolationError(f"Benchmark split directory cannot be ingested: {source}")


def compute_artifact_identity(
    *,
    config: IngestionConfig,
    profile_name: str,
    profile: IngestionProfileConfig,
    corpus_id: str,
    parser_backend: str,
    pdf_audit_sha256: str | None = None,
    slice_tag: str | None = None,
) -> ArtifactIdentity:
    """Compute a deterministic cache key incorporating schema, dataset, parser, and config versions."""
    package_versions = {
        "langchain_core": _pkg_version("langchain-core"),
        "pymupdf": _pkg_version("PyMuPDF"),
        "docling": _pkg_version("docling"),
        "beautifulsoup4": _pkg_version("beautifulsoup4"),
        "lxml": _pkg_version("lxml"),
    }
    profile_canonical = json.dumps(profile.model_dump(), sort_keys=True, separators=(",", ":"))
    profile_sha = hashlib.sha256(profile_canonical.encode("utf-8")).hexdigest()
    payload: dict[str, Any] = {
        "ingestion_schema_version": config.ingestion_schema_version,
        "dataset_version": config.dataset_version,
        "corpus_id": corpus_id,
        "profile_name": profile_name,
        "parser_backend": parser_backend,
        "package_versions": package_versions,
        "profile_config_sha256": profile_sha,
        "pdf_audit_sha256": pdf_audit_sha256,
    }
    if slice_tag:
        payload["slice_tag"] = slice_tag
    artifact_key = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return ArtifactIdentity(
        artifact_key=artifact_key,
        ingestion_schema_version=config.ingestion_schema_version,
        dataset_version=config.dataset_version,
        corpus_id=corpus_id,
        profile_name=profile_name,
        parser_backend=parser_backend,
        package_versions=package_versions,
        profile_config_sha256=profile_sha,
        pdf_audit_sha256=pdf_audit_sha256,
    )


def verify_evidence_preservation(documents: list[Document]) -> dict[str, Any]:
    """Verify every LangChain Document carries valid, unique source evidence identifiers."""
    if not documents:
        raise ValueError("Cannot verify evidence preservation on an empty document list.")

    seen_evidence_ids: set[str] = set()
    by_format: dict[str, int] = {}
    total_headings = 0
    total_tables = 0
    total_code_blocks = 0
    total_captions = 0
    ocr_docs = 0
    blank_pages = 0

    for doc in documents:
        meta = EvidenceMetadata.model_validate(doc.metadata)
        if meta.evidence_id in seen_evidence_ids:
            raise ValueError(f"Duplicate evidence_id detected: {meta.evidence_id}")
        seen_evidence_ids.add(meta.evidence_id)
        by_format[meta.source_format] = by_format.get(meta.source_format, 0) + 1
        total_headings += len(meta.headings)
        total_tables += meta.table_count
        total_code_blocks += meta.code_block_count
        total_captions += meta.caption_count
        if meta.ocr_applied:
            ocr_docs += 1
        if meta.blank_page:
            blank_pages += 1

    return {
        "verified": True,
        "document_count": len(documents),
        "unique_evidence_ids": len(seen_evidence_ids),
        "counts_by_format": by_format,
        "total_headings_recorded": total_headings,
        "total_tables": total_tables,
        "total_code_blocks": total_code_blocks,
        "total_captions": total_captions,
        "ocr_applied_documents": ocr_docs,
        "blank_page_documents": blank_pages,
    }


def load_persisted_documents(artifact_dir: Path) -> list[Document]:
    """Load persisted LangChain Documents from a JSONL ingestion artifact."""
    jsonl_path = artifact_dir / "documents.jsonl"
    if not jsonl_path.is_file():
        return []
    docs: list[Document] = []
    with jsonl_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            docs.append(
                Document(page_content=row["page_content"], metadata=row["metadata"])
            )
    return docs


class IngestionPipeline:
    """Single configurable LangChain-Document ingestion pipeline with atomic batch resume."""

    def __init__(
        self,
        config_path: Path | str = Path("configs/ingestion.v1.yaml"),
        *,
        profile_name: str = "v1_baseline",
        repo_root: Path | None = None,
    ) -> None:
        self.repo_root = (repo_root or Path.cwd()).resolve()
        cfg_path = Path(config_path)
        self.config_path = cfg_path if cfg_path.is_absolute() else (self.repo_root / cfg_path)
        self.config = load_ingestion_config(self.config_path)
        if profile_name not in self.config.profiles:
            raise KeyError(
                f"Unknown profile '{profile_name}'. Available: {sorted(self.config.profiles)}"
            )
        self.profile_name = profile_name
        self.profile = self.config.profiles[profile_name]

    def _artifact_dir(self, corpus_id: str, artifact_key: str) -> Path:
        cache_root = Path(self.config.cache_root)
        base = cache_root if cache_root.is_absolute() else (self.repo_root / cache_root)
        return base / corpus_id / self.profile_name / artifact_key

    def _init_or_resume_checkpoint(
        self,
        artifact_dir: Path,
        identity: ArtifactIdentity,
    ) -> IngestionCheckpoint:
        artifact_dir.mkdir(parents=True, exist_ok=True)
        cp_path = artifact_dir / "checkpoint.json"
        jsonl_path = artifact_dir / "documents.jsonl"

        if cp_path.is_file():
            cp = IngestionCheckpoint.model_validate(
                json.loads(cp_path.read_text(encoding="utf-8"))
            )
            if cp.artifact_identity.artifact_key != identity.artifact_key:
                raise ValueError(
                    "Artifact key mismatch inside checkpoint directory — refusing stale reuse."
                )
            # Strip any partially appended uncommitted records from a prior interrupted batch.
            if jsonl_path.is_file():
                valid_batches = set(cp.completed_batches.keys())
                kept_lines: list[str] = []
                needs_rewrite = False
                with jsonl_path.open("r", encoding="utf-8") as fh:
                    for raw in fh:
                        stripped = raw.strip()
                        if not stripped:
                            continue
                        try:
                            rec = json.loads(stripped)
                        except json.JSONDecodeError:
                            needs_rewrite = True
                            continue
                        if rec.get("batch_id") in valid_batches:
                            kept_lines.append(stripped)
                        else:
                            needs_rewrite = True
                if needs_rewrite:
                    tmp_jsonl = jsonl_path.with_suffix(".jsonl.tmp")
                    tmp_jsonl.write_text(
                        ("\n".join(kept_lines) + "\n") if kept_lines else "",
                        encoding="utf-8",
                    )
                    os.replace(tmp_jsonl, jsonl_path)
                    cp.total_documents_persisted = len(kept_lines)
                    self._save_checkpoint(artifact_dir, cp)
            return cp

        now = _utc_now()
        cp = IngestionCheckpoint(
            artifact_identity=identity,
            created_at=now,
            updated_at=now,
            completed_batches={},
            total_documents_persisted=0,
            status="in_progress",
        )
        self._save_checkpoint(artifact_dir, cp)
        return cp

    @staticmethod
    def _save_checkpoint(artifact_dir: Path, cp: IngestionCheckpoint) -> None:
        cp_path = artifact_dir / "checkpoint.json"
        tmp = cp_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(cp.model_dump(), indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, cp_path)

    @staticmethod
    def _append_batch_documents(
        artifact_dir: Path,
        batch_id: str,
        docs: list[Document],
        artifact_key: str,
    ) -> None:
        jsonl_path = artifact_dir / "documents.jsonl"
        with jsonl_path.open("a", encoding="utf-8") as fh:
            for doc in docs:
                meta = dict(doc.metadata)
                meta["artifact_key"] = artifact_key
                row = {
                    "batch_id": batch_id,
                    "page_content": doc.page_content,
                    "metadata": meta,
                }
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())

    def _load_pdf_audit(self) -> tuple[dict[str, PDFDocumentAudit], str]:
        rep_cfg = Path(self.config.pdf_audit_report)
        rep_path = rep_cfg if rep_cfg.is_absolute() else (self.repo_root / rep_cfg)
        if not rep_path.is_file():
            raise FileNotFoundError(
                f"PDF audit report required for audit_gated OCR not found: {rep_path}"
            )
        report = PDFTextAuditReport.model_validate(
            json.loads(rep_path.read_text(encoding="utf-8"))
        )
        base_sha = sha256_file(rep_path)
        by_doc = {d.doc_id: d for d in report.documents}

        insp_path = self.repo_root / "reports" / "selective_ocr_inspection_v1.json"
        if not insp_path.is_file():
            return (by_doc, base_sha)

        insp_raw = json.loads(insp_path.read_text(encoding="utf-8"))
        if insp_raw.get("audit_report_sha256") != base_sha:
            raise ValueError(
                "selective_ocr_inspection_v1.json does not match current pdf_text_audit.json SHA-256."
            )
        verified_map = insp_raw.get("verified_ocr_pages_by_doc") or {}
        adjusted: dict[str, PDFDocumentAudit] = {}
        for doc_id, doc_audit in by_doc.items():
            if doc_id not in verified_map:
                adjusted[doc_id] = doc_audit
                continue
            keep_ocr = {int(p) for p in verified_map[doc_id]} & set(doc_audit.selective_ocr_pages)
            preserved = sorted(p for p in doc_audit.selective_ocr_pages if p not in keep_ocr)
            new_native = sorted(set(doc_audit.native_text_pages) | set(preserved))
            new_selective = sorted(keep_ocr)
            new_reasons = {
                int(p): r
                for p, r in doc_audit.ocr_reasons_by_page.items()
                if int(p) in keep_ocr
            }
            adjusted[doc_id] = PDFDocumentAudit.model_validate(
                {
                    **doc_audit.model_dump(),
                    "native_text_count": len(new_native),
                    "selective_ocr_count": len(new_selective),
                    "native_text_pages": new_native,
                    "selective_ocr_pages": new_selective,
                    "ocr_reasons_by_page": new_reasons,
                }
            )
        combined_sha = hashlib.sha256(
            f"{base_sha}:{sha256_file(insp_path)}".encode()
        ).hexdigest()
        return (adjusted, combined_sha)

    def ingest_techqa_corpus(
        self,
        *,
        limit: int | None = None,
        batch_size: int | None = None,
        corpus_dir: Path | None = None,
        corpus_id: str = "nvidia_techqa_rag_eval_corpus",
    ) -> IngestionRunSummary:
        """Ingest IBM TechQA plain-text technotes in resumable batches."""
        t0 = time.perf_counter()
        resolved_dir = (
            corpus_dir
            if corpus_dir is not None
            else (self.repo_root / "corpus")
        ).resolve()
        assert_corpus_source_allowed(resolved_dir, corpus_id=corpus_id)
        files = sorted((p for p in resolved_dir.iterdir() if p.is_file()), key=lambda p: p.name)
        if limit is not None:
            files = files[:limit]

        effective_batch = batch_size or self.profile.doc_batch_size
        slice_tag = f"limit={limit}_bs={effective_batch}" if limit is not None else f"full_bs={effective_batch}"
        parser = TextDocumentParser()
        identity = compute_artifact_identity(
            config=self.config,
            profile_name=self.profile_name,
            profile=self.profile,
            corpus_id=corpus_id,
            parser_backend=parser.backend_name,
            slice_tag=slice_tag,
        )
        artifact_dir = self._artifact_dir(corpus_id, identity.artifact_key)
        cp = self._init_or_resume_checkpoint(artifact_dir, identity)

        executed = 0
        skipped = 0
        emitted = 0

        for idx in range(0, len(files), effective_batch):
            chunk = files[idx : idx + effective_batch]
            batch_id = f"techqa_b{idx // effective_batch:04d}_{chunk[0].name}_{chunk[-1].name}"
            if batch_id in cp.completed_batches:
                skipped += 1
                continue

            tb0 = time.perf_counter()
            batch_docs: list[Document] = []
            for fp in chunk:
                txt = fp.read_text(encoding="utf-8", errors="replace")
                fsha = hashlib.sha256(fp.read_bytes()).hexdigest()
                batch_docs.extend(
                    parser.parse_text(
                        txt,
                        doc_id=fp.name,
                        corpus_id=corpus_id,
                        dataset_version=self.config.dataset_version,
                        source_sha256=fsha,
                    )
                )

            self._append_batch_documents(artifact_dir, batch_id, batch_docs, identity.artifact_key)
            now = _utc_now()
            cp.completed_batches[batch_id] = BatchCheckpointEntry(
                batch_id=batch_id,
                document_count=len(batch_docs),
                elapsed_s=round(time.perf_counter() - tb0, 4),
                completed_at=now,
            )
            cp.total_documents_persisted += len(batch_docs)
            cp.updated_at = now
            self._save_checkpoint(artifact_dir, cp)
            executed += 1
            emitted += len(batch_docs)

        cp.status = "completed"
        cp.updated_at = _utc_now()
        self._save_checkpoint(artifact_dir, cp)
        loaded = load_persisted_documents(artifact_dir)
        ev_check = verify_evidence_preservation(loaded)
        return IngestionRunSummary(
            corpus_id=corpus_id,
            profile_name=self.profile_name,
            artifact_key=identity.artifact_key,
            artifact_dir=str(artifact_dir),
            batches_executed=executed,
            batches_skipped_resumed=skipped,
            documents_emitted=emitted,
            documents_loaded_total=len(loaded),
            wall_time_s=round(time.perf_counter() - t0, 4),
            peak_rss_mib=_peak_rss_mib(),
            evidence_check=ev_check,
        )

    def ingest_watsonx_corpus(
        self,
        *,
        format_override: str | None = None,
        limit: int | None = None,
        batch_size: int | None = None,
        parquet_path: Path | None = None,
        corpus_id: str = "ibm_watsonx_docs_qa_corpus",
    ) -> IngestionRunSummary:
        """Ingest watsonxDocsQA corpus in HTML, Markdown, or plain document format."""
        t0 = time.perf_counter()
        src = (
            parquet_path
            if parquet_path is not None
            else (
                self.repo_root
                / ".cache/datasets/ibm_watsonx_docs_qa/corpus/train-00000-of-00001.parquet"
            )
        ).resolve()
        assert_corpus_source_allowed(src, corpus_id=corpus_id)

        fmt = format_override or self.profile.watsonx_format
        effective_profile = self.profile.model_copy(update={"watsonx_format": fmt})

        if fmt == "html":
            parser: Any = HTMLDocumentParser()
            col_name = "html_document"
        elif fmt == "markdown":
            parser = MarkdownDocumentParser()
            col_name = "md_document"
        elif fmt == "document":
            parser = TextDocumentParser()
            col_name = "document"
        else:
            raise ValueError(f"Unsupported watsonx_format: {fmt}")

        tbl = pq.read_table(src)
        rows = tbl.to_pylist()
        rows.sort(key=lambda r: str(r["doc_id"]))
        if limit is not None:
            rows = rows[:limit]

        effective_batch = batch_size or effective_profile.doc_batch_size
        slice_tag = f"limit={limit}_bs={effective_batch}" if limit is not None else f"full_bs={effective_batch}"
        identity = compute_artifact_identity(
            config=self.config,
            profile_name=self.profile_name,
            profile=effective_profile,
            corpus_id=corpus_id,
            parser_backend=parser.backend_name,
            slice_tag=slice_tag,
        )
        artifact_dir = self._artifact_dir(corpus_id, identity.artifact_key)
        cp = self._init_or_resume_checkpoint(artifact_dir, identity)

        executed = 0
        skipped = 0
        emitted = 0

        for idx in range(0, len(rows), effective_batch):
            chunk = rows[idx : idx + effective_batch]
            batch_id = f"wx_{fmt}_b{idx // effective_batch:04d}_{chunk[0]['doc_id']}_{chunk[-1]['doc_id']}"
            if batch_id in cp.completed_batches:
                skipped += 1
                continue

            tb0 = time.perf_counter()
            batch_docs: list[Document] = []
            for row in chunk:
                doc_id = str(row["doc_id"])
                title = str(row.get("title") or "").strip() or None
                url = str(row.get("url") or "").strip() or None
                raw_content = str(row.get(col_name) or "")
                content_sha = hashlib.sha256(raw_content.encode("utf-8")).hexdigest()
                if fmt == "html":
                    batch_docs.extend(
                        parser.parse_html(
                            raw_content,
                            doc_id=doc_id,
                            corpus_id=corpus_id,
                            dataset_version=self.config.dataset_version,
                            source_sha256=content_sha,
                            title=title,
                            url=url,
                            preserve_dl_and_text=(self.profile.parser_revision == "v1.2"),
                        )
                    )
                elif fmt == "markdown":
                    batch_docs.extend(
                        parser.parse_markdown(
                            raw_content,
                            doc_id=doc_id,
                            corpus_id=corpus_id,
                            dataset_version=self.config.dataset_version,
                            source_sha256=content_sha,
                            title=title,
                            url=url,
                        )
                    )
                else:
                    batch_docs.extend(
                        parser.parse_text(
                            raw_content,
                            doc_id=doc_id,
                            corpus_id=corpus_id,
                            dataset_version=self.config.dataset_version,
                            source_sha256=content_sha,
                            title=title,
                            url=url,
                        )
                    )

            self._append_batch_documents(artifact_dir, batch_id, batch_docs, identity.artifact_key)
            now = _utc_now()
            cp.completed_batches[batch_id] = BatchCheckpointEntry(
                batch_id=batch_id,
                document_count=len(batch_docs),
                elapsed_s=round(time.perf_counter() - tb0, 4),
                completed_at=now,
            )
            cp.total_documents_persisted += len(batch_docs)
            cp.updated_at = now
            self._save_checkpoint(artifact_dir, cp)
            executed += 1
            emitted += len(batch_docs)

        cp.status = "completed"
        cp.updated_at = _utc_now()
        self._save_checkpoint(artifact_dir, cp)
        loaded = load_persisted_documents(artifact_dir)
        ev_check = verify_evidence_preservation(loaded)
        return IngestionRunSummary(
            corpus_id=corpus_id,
            profile_name=self.profile_name,
            artifact_key=identity.artifact_key,
            artifact_dir=str(artifact_dir),
            batches_executed=executed,
            batches_skipped_resumed=skipped,
            documents_emitted=emitted,
            documents_loaded_total=len(loaded),
            wall_time_s=round(time.perf_counter() - t0, 4),
            peak_rss_mib=_peak_rss_mib(),
            evidence_check=ev_check,
        )

    def ingest_redbooks_pdfs(
        self,
        *,
        pdf_paths: list[Path] | None = None,
        start_page: int = 1,
        max_pages_per_pdf: int | None = None,
        corpus_id: str = "ibm_redbooks_pdfs",
        audit_by_doc_id: dict[str, PDFDocumentAudit] | None = None,
        audit_sha256: str | None = None,
        fail_after_batches: int | None = None,
    ) -> IngestionRunSummary:
        """Ingest PDFs in resumable batches using PyMuPDF (V0) or audit-gated Docling (V1)."""
        t0 = time.perf_counter()
        if pdf_paths is None:
            resolved_pdfs = sorted(self.repo_root.glob("*.pdf"), key=lambda p: p.name)
        else:
            resolved_pdfs = [p if p.is_absolute() else (self.repo_root / p) for p in pdf_paths]
        if not resolved_pdfs:
            raise FileNotFoundError("No PDF files provided or discovered for ingestion.")
        for p in resolved_pdfs:
            assert_corpus_source_allowed(p, corpus_id=corpus_id)

        audits = audit_by_doc_id
        rep_sha = audit_sha256
        if self.profile.pdf_ocr_mode == "audit_gated" and audits is None:
            audits, rep_sha = self._load_pdf_audit()

        slice_tag = (
            f"pdfs={len(resolved_pdfs)}_s={start_page}_m={max_pages_per_pdf}_{resolved_pdfs[0].name}"
            if (max_pages_per_pdf is not None or len(resolved_pdfs) < 5 or start_page != 1)
            else "full"
        )
        identity = compute_artifact_identity(
            config=self.config,
            profile_name=self.profile_name,
            profile=self.profile,
            corpus_id=corpus_id,
            parser_backend=self.profile.pdf_backend,
            pdf_audit_sha256=rep_sha,
            slice_tag=slice_tag,
        )
        artifact_dir = self._artifact_dir(corpus_id, identity.artifact_key)
        cp = self._init_or_resume_checkpoint(artifact_dir, identity)

        pymupdf_parser: PyMuPDFParser | None = None
        docling_parser: DoclingPDFParser | None = None
        if self.profile.pdf_backend == "pymupdf":
            pymupdf_parser = PyMuPDFParser()
        else:
            docling_parser = DoclingPDFParser(do_table_structure=self.profile.do_table_structure)

        executed = 0
        skipped = 0
        emitted = 0

        try:
            for pdf_path in resolved_pdfs:
                pdf_sha = sha256_file(pdf_path)
                with pymupdf.open(pdf_path) as doc:
                    page_count = doc.page_count
                end_page = (
                    min(start_page + max_pages_per_pdf - 1, page_count)
                    if max_pages_per_pdf is not None
                    else page_count
                )

                doc_audit: PDFDocumentAudit | None = None
                if self.profile.pdf_ocr_mode == "audit_gated":
                    assert audits is not None
                    if pdf_path.name not in audits:
                        raise KeyError(
                            f"PDF '{pdf_path.name}' missing from audit report for audit_gated OCR."
                        )
                    doc_audit = audits[pdf_path.name]
                    if doc_audit.sha256 != pdf_sha:
                        raise ValueError(
                            f"PDF SHA-256 changed since audit for {pdf_path.name}: refusing stale audit."
                        )

                batches = plan_pdf_batches(
                    page_count,
                    batch_size_pages=self.profile.pdf_batch_size_pages,
                    ocr_mode=self.profile.pdf_ocr_mode if self.profile.pdf_backend == "docling" else "off",
                    audit=doc_audit,
                    start_page=start_page,
                    end_page=end_page,
                )

                for b in batches:
                    p_start = int(b["page_start"])
                    p_end = int(b["page_end"])
                    do_ocr = bool(b["do_ocr"])
                    blank_only = bool(b["blank_only"])
                    batch_id = f"{pdf_path.name}::p{p_start:04d}-{p_end:04d}::ocr={int(do_ocr)}"

                    existing = cp.completed_batches.get(batch_id)
                    if existing is not None and existing.source_sha256 == pdf_sha:
                        skipped += 1
                        continue

                    tb0 = time.perf_counter()
                    if pymupdf_parser is not None:
                        batch_docs = pymupdf_parser.parse_page_range(
                            pdf_path,
                            corpus_id=corpus_id,
                            dataset_version=self.config.dataset_version,
                            source_sha256=pdf_sha,
                            start_page=p_start,
                            end_page=p_end,
                        )
                    else:
                        assert docling_parser is not None
                        batch_docs = docling_parser.parse_batch(
                            pdf_path,
                            corpus_id=corpus_id,
                            dataset_version=self.config.dataset_version,
                            source_sha256=pdf_sha,
                            start_page=p_start,
                            end_page=p_end,
                            do_ocr=do_ocr,
                            blank_only=blank_only,
                            preserve_multipage_prov=(self.profile.parser_revision == "v1.2"),
                        )

                    self._append_batch_documents(
                        artifact_dir, batch_id, batch_docs, identity.artifact_key
                    )
                    now = _utc_now()
                    cp.completed_batches[batch_id] = BatchCheckpointEntry(
                        batch_id=batch_id,
                        doc_id=pdf_path.name,
                        source_sha256=pdf_sha,
                        page_start=p_start,
                        page_end=p_end,
                        ocr_applied=do_ocr,
                        document_count=len(batch_docs),
                        elapsed_s=round(time.perf_counter() - tb0, 4),
                        completed_at=now,
                    )
                    cp.total_documents_persisted += len(batch_docs)
                    cp.updated_at = now
                    self._save_checkpoint(artifact_dir, cp)
                    executed += 1
                    emitted += len(batch_docs)

                    if fail_after_batches is not None and executed >= fail_after_batches:
                        raise RuntimeError(
                            f"Simulated interruption after {executed} batch(es) for resume testing."
                        )
        finally:
            if docling_parser is not None:
                docling_parser.close()

        cp.status = "completed"
        cp.updated_at = _utc_now()
        self._save_checkpoint(artifact_dir, cp)
        loaded = load_persisted_documents(artifact_dir)
        ev_check = verify_evidence_preservation(loaded)
        return IngestionRunSummary(
            corpus_id=corpus_id,
            profile_name=self.profile_name,
            artifact_key=identity.artifact_key,
            artifact_dir=str(artifact_dir),
            batches_executed=executed,
            batches_skipped_resumed=skipped,
            documents_emitted=emitted,
            documents_loaded_total=len(loaded),
            wall_time_s=round(time.perf_counter() - t0, 4),
            peak_rss_mib=_peak_rss_mib(),
            evidence_check=ev_check,
        )

    def ingest_files(
        self,
        paths: list[Path],
        *,
        corpus_id: str,
    ) -> list[Document]:
        """Directly parse heterogeneous local TXT, HTML, Markdown, and PDF files."""
        txt_parser = TextDocumentParser()
        html_parser = HTMLDocumentParser()
        md_parser = MarkdownDocumentParser()
        pdf_parser = PyMuPDFParser()

        all_docs: list[Document] = []
        for path in paths:
            resolved = path if path.is_absolute() else (self.repo_root / path)
            assert_corpus_source_allowed(resolved, corpus_id=corpus_id)
            fsha = sha256_file(resolved)
            suffix = resolved.suffix.lower()
            if suffix == ".pdf":
                all_docs.extend(
                    pdf_parser.parse_page_range(
                        resolved,
                        corpus_id=corpus_id,
                        dataset_version=self.config.dataset_version,
                        source_sha256=fsha,
                    )
                )
            elif suffix in {".html", ".htm"}:
                all_docs.extend(
                    html_parser.parse_html(
                        resolved.read_text(encoding="utf-8", errors="replace"),
                        doc_id=resolved.name,
                        corpus_id=corpus_id,
                        dataset_version=self.config.dataset_version,
                        source_sha256=fsha,
                    )
                )
            elif suffix in {".md", ".markdown"}:
                all_docs.extend(
                    md_parser.parse_markdown(
                        resolved.read_text(encoding="utf-8", errors="replace"),
                        doc_id=resolved.name,
                        corpus_id=corpus_id,
                        dataset_version=self.config.dataset_version,
                        source_sha256=fsha,
                    )
                )
            elif suffix == ".txt":
                all_docs.extend(
                    txt_parser.parse_text(
                        resolved.read_text(encoding="utf-8", errors="replace"),
                        doc_id=resolved.name,
                        corpus_id=corpus_id,
                        dataset_version=self.config.dataset_version,
                        source_sha256=fsha,
                    )
                )
            else:
                raise ValueError(f"Unsupported file format '{suffix}' for {resolved}")

        verify_evidence_preservation(all_docs)
        return all_docs
