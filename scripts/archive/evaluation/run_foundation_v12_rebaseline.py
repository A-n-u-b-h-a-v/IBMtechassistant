"""Bounded verification, v1.2_fixed indexing, dev re-baselining, and historical metric recomputation."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq
import yaml
from qdrant_client import QdrantClient, models

from techassist.chunking.chunker import (
    ChunkerSettings,
    ConfigurableChunker,
    EmbeddingTruncationError,
)
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.evaluation.baseline_stats import (
    compute_paired_comparison,
    holm_bonferroni_adjust,
)
from techassist.evaluation.metrics import (
    aggregate_citation_metrics,
    aggregate_retrieval_metrics,
    compute_token_f1_em,
    evaluate_retrieval_for_question,
    get_relevance_granularity,
)
from techassist.evaluation.run_baseline_v0_v1 import (
    ALL_SUITES,
    OFFICIAL_SUITES,
    _doc_level_retrieval_for_question,
    _ForbiddenLLM,
    load_suite_questions,
)
from techassist.indexing.embeddings import SQLiteEmbeddingCache, text_sha256
from techassist.indexing.run_corpus_readiness import (
    CORPUS_IDS,
    _load_expected_source_counts,
    run_single_corpus_pipeline,
)
from techassist.ingestion.audit_pdfs import sha256_file
from techassist.ingestion.parsers import DoclingPDFParser, HTMLDocumentParser, TextDocumentParser
from techassist.rag.models import BaselinePipelineConfig, RetrievedChunk
from techassist.rag.pipeline import ConfigurableRAGPipeline, load_baseline_config
from techassist.rag.prompts import assemble_context, config_sha256

FROZEN_V11_TOTAL_POINTS = 288137
OFFICIAL_CORPUS_ORDER = ("watsonx", "redbooks", "techqa")
SUITE_CORPUS_MAP = {
    "watsonx_docs_qa_v1.1": "ibm_watsonx_docs_qa_corpus",
    "techqa_rag_eval_v1.1": "nvidia_techqa_rag_eval_corpus",
    "redbooks_eval_v1": "ibm_redbooks_pdfs",
}


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".md.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def run_bounded_verify(repo_root: Path) -> dict[str, Any]:
    """Verify C2/C3/C5c/C5d fixes on bounded corpus slices and estimate TechQA cache reuse."""
    v1_cfg = load_baseline_config(repo_root / "configs" / "v1_baseline.yaml")
    v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    tok = EmbeddingTokenizer(v12_cfg.embedding.model_name, max_input_tokens=v12_cfg.embedding.max_input_tokens)

    v1_chunker = ConfigurableChunker(ChunkerSettings.model_validate(v1_cfg.chunking.model_dump()), tok)
    v12_chunker = ConfigurableChunker(
        ChunkerSettings(
            strategy=v12_cfg.chunking.strategy,
            chunk_size_tokens=v12_cfg.chunking.chunk_size_tokens,
            chunk_overlap_tokens=v12_cfg.chunking.chunk_overlap_tokens,
            hard_max_tokens=v12_cfg.chunking.hard_max_tokens,
            preserve_boundaries=v12_cfg.chunking.preserve_boundaries,
            include_title_and_breadcrumbs=True,
        ),
        tok,
    )

    # 1. watsonxDocsQA HTML <dl> + text + title/breadcrumbs sample (50 docs)
    wx_path = repo_root / ".cache/datasets/ibm_watsonx_docs_qa/corpus/train-00000-of-00001.parquet"
    wx_rows = pq.read_table(wx_path).to_pylist()
    wx_rows.sort(key=lambda r: str(r["doc_id"]))
    html_parser = HTMLDocumentParser()
    wx_sample = wx_rows[:100]
    dl_docs_count = 0
    v1_chars = 0
    v12_chars = 0
    v12_wx_chunks: list[Any] = []
    breadcrumb_kept = 0
    for row in wx_sample:
        raw_html = str(row.get("html_document") or "")
        if "<dl" in raw_html.lower():
            dl_docs_count += 1
        sha = hashlib.sha256(raw_html.encode("utf-8")).hexdigest()
        title = str(row.get("title") or "").strip() or None
        url = str(row.get("url") or "").strip() or None
        d1 = html_parser.parse_html(
            raw_html,
            doc_id=str(row["doc_id"]),
            corpus_id="ibm_watsonx_docs_qa_corpus",
            dataset_version="v1.1",
            source_sha256=sha,
            title=title,
            url=url,
            preserve_dl_and_text=False,
        )
        d12 = html_parser.parse_html(
            raw_html,
            doc_id=str(row["doc_id"]),
            corpus_id="ibm_watsonx_docs_qa_corpus",
            dataset_version="v1.1",
            source_sha256=sha,
            title=title,
            url=url,
            preserve_dl_and_text=True,
        )
        v1_chars += sum(len(d.page_content) for d in d1)
        v12_chars += sum(len(d.page_content) for d in d12)
        for d in d12:
            chs = v12_chunker.chunk_document(d)
            v12_wx_chunks.extend(chs)
            if chs and chs[0].page_content.startswith("[Context:"):
                breadcrumb_kept += 1

    wx_max_tok = max((c.metadata["chunk_content_tokens"] for c in v12_wx_chunks), default=0)

    # 2. Redbooks PDF Docling page_span & running headings sample (pages 1-10 of first PDF)
    rb_pdfs = sorted(repo_root.glob("*.pdf"))
    docling = DoclingPDFParser(do_table_structure=True)
    rb_docs = docling.parse_batch(
        rb_pdfs[0],
        corpus_id="ibm_redbooks_pdfs",
        dataset_version="v1.1",
        source_sha256=sha256_file(rb_pdfs[0]),
        start_page=1,
        end_page=10,
        do_ocr=False,
        preserve_multipage_prov=True,
    )
    rb_chunks = [c for d in rb_docs for c in v12_chunker.chunk_document(d)]
    rb_max_tok = max((c.metadata["chunk_content_tokens"] for c in rb_chunks), default=0)

    # 3. TechQA sample (first 500 docs) + SQLite cache-hit estimate
    tq_files = sorted((repo_root / "corpus").glob("*.txt"))[:500]
    txt_parser = TextDocumentParser()
    cache = SQLiteEmbeddingCache(repo_root / ".cache/embeddings/embeddings_cache.sqlite")
    v1_tq_hashes: list[str] = []
    v12_tq_hashes: list[str] = []
    v12_tq_max_tok = 0
    for fpath in tq_files:
        raw = fpath.read_text(encoding="utf-8", errors="replace")
        doc_id = fpath.name
        sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        docs = txt_parser.parse_text(
            raw,
            doc_id=doc_id,
            corpus_id="nvidia_techqa_rag_eval_corpus",
            dataset_version="v1.1",
            source_sha256=sha,
        )
        for d in docs:
            for c in v1_chunker.chunk_document(d):
                v1_tq_hashes.append(text_sha256(c.page_content))
            for c in v12_chunker.chunk_document(d):
                v12_tq_hashes.append(text_sha256(c.page_content))
                v12_tq_max_tok = max(v12_tq_max_tok, int(c.metadata["chunk_content_tokens"]))

    unique_v12 = list(dict.fromkeys(v12_tq_hashes))
    dense_hits = len(cache.get_dense_many(v12_cfg.embedding.model_name, unique_v12))
    sparse_hits = len(cache.get_sparse_many(v12_cfg.retrieval.sparse_model_name or "Qdrant/bm25", unique_v12))

    report = {
        "generated_at": _utc_now(),
        "watsonx_sample_100": {
            "docs_with_dl_tag": dl_docs_count,
            "v1_total_chars": v1_chars,
            "v12_total_chars": v12_chars,
            "char_delta": v12_chars - v1_chars,
            "docs_with_context_breadcrumb": breadcrumb_kept,
            "chunks_count": len(v12_wx_chunks),
            "max_chunk_content_tokens": wx_max_tok,
        },
        "redbooks_sample_10p": {
            "pdf_name": rb_pdfs[0].name,
            "pages_parsed": len(rb_docs),
            "pages_with_running_headings": sum(1 for d in rb_docs if d.metadata.get("headings")),
            "pages_with_multipage_span": sum(1 for d in rb_docs if d.metadata.get("page_span")),
            "chunks_count": len(rb_chunks),
            "max_chunk_content_tokens": rb_max_tok,
        },
        "techqa_sample_500": {
            "v1_chunks": len(v1_tq_hashes),
            "v12_chunks": len(v12_tq_hashes),
            "unique_v12_chunks": len(unique_v12),
            "dense_cache_hits": dense_hits,
            "dense_cache_hit_rate": round(dense_hits / max(len(unique_v12), 1), 4),
            "sparse_cache_hits": sparse_hits,
            "sparse_cache_hit_rate": round(sparse_hits / max(len(unique_v12), 1), 4),
            "max_chunk_content_tokens": v12_tq_max_tok,
        },
    }
    _atomic_write_json(repo_root / "reports" / "foundation_v1.2_bounded_verify.json", report)
    return report


def run_reindex_v12(repo_root: Path) -> dict[str, Any]:
    """Verify frozen V0/V1 collections intact, build 3 isolated v1.2_fixed collections, write registry."""
    v12_cfg: BaselinePipelineConfig = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    client = QdrantClient(url=v12_cfg.qdrant.url, timeout=60.0, check_compatibility=False)

    # Verify frozen v1.1 collections remain completely intact.
    v11_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.1.yaml").read_text(encoding="utf-8"))
    frozen_total = 0
    for pid, corpora in v11_reg["collections"].items():
        for cid, meta in corpora.items():
            cname = meta["collection_name"]
            info = client.get_collection(cname)
            pts = int(getattr(info, "points_count", 0) or 0)
            if pts != int(meta["expected_points"]):
                raise RuntimeError(
                    f"Frozen collection {pid}/{cid} ({cname}) expected {meta['expected_points']} pts, got {pts}"
                )
            frozen_total += pts
    if frozen_total != FROZEN_V11_TOTAL_POINTS:
        raise RuntimeError(f"Frozen total points mismatch: {frozen_total} != {FROZEN_V11_TOTAL_POINTS}")

    expected_counts = _load_expected_source_counts(repo_root)
    cfg_sha = config_sha256(v12_cfg.model_dump())
    records: dict[str, Any] = {}
    registry_collections: dict[str, Any] = {}
    total_v12_points = 0

    for corpus_key in OFFICIAL_CORPUS_ORDER:
        rec = run_single_corpus_pipeline(
            repo_root=repo_root,
            corpus_key=corpus_key,
            pipeline_cfg=v12_cfg,
            mode="full",
            expected_source_units=expected_counts[CORPUS_IDS[corpus_key]],
            qdrant_client=client,
        )
        print(
            f"[reindex] {corpus_key}: pts={rec.qdrant_points_count} "
            f"wall={rec.total_wall_time_s:.1f}s thr={rec.throughput_chunks_per_sec:.2f}/s "
            f"rss={rec.peak_rss_mib:.1f}MiB",
            flush=True,
        )
        records[corpus_key] = rec.model_dump()
        total_v12_points += rec.qdrant_points_count
        suite_id = next(s for s, c in SUITE_CORPUS_MAP.items() if c == rec.corpus_id)
        registry_collections[rec.corpus_id] = {
            "collection_name": rec.collection_name,
            "config_path": "configs/v1.2_fixed.yaml",
            "config_sha256": cfg_sha,
            "dataset_version": v12_cfg.dataset_version,
            "ingestion_profile": v12_cfg.ingestion_profile,
            "retrieval_mode": v12_cfg.retrieval.mode,
            "top_k": v12_cfg.retrieval.top_k,
            "expected_points": rec.qdrant_points_count,
            "suite_id": suite_id,
            "benchmark_status": (
                "provisional_pending_human_review"
                if corpus_key == "redbooks"
                else "official_approved"
            ),
        }

    reg_payload = {
        "registry_version": "v1.2",
        "dataset_version": v12_cfg.dataset_version,
        "total_expected_points": total_v12_points,
        "frozen": True,
        "collections": {"v1_2_fixed": registry_collections},
    }
    reg_path = repo_root / "configs" / "collections.v1.2.yaml"
    tmp = reg_path.with_suffix(".yaml.tmp")
    tmp.write_text(yaml.safe_dump(reg_payload, sort_keys=False), encoding="utf-8")
    os.replace(tmp, reg_path)
    return {"frozen_v11_points_verified": frozen_total, "v12_total_points": total_v12_points, "records": records}


def _evaluate_suite_v12(
    *,
    pipe: ConfigurableRAGPipeline,
    questions: list[Any],
    ks: list[int],
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, list[RetrievedChunk]]]:
    k_max = max(ks)
    rows: list[dict[str, Any]] = []
    latencies: list[float] = []
    hits_by_qid: dict[str, list[RetrievedChunk]] = {}
    for q in questions:
        t0 = time.perf_counter()
        status = "ok"
        try:
            hits: list[RetrievedChunk] = pipe.retrieve_only(q.question, top_k=k_max)
        except EmbeddingTruncationError:
            hits = []
            status = "failed_query_token_limit"
        hits_by_qid[q.question_id] = hits
        lat_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        latencies.append(lat_ms)
        doc_ids = [h.doc_id for h in hits]
        pages: list[tuple[str, int | None]] = [(h.doc_id, h.page) for h in hits]
        is_unans = bool(q.is_unanswerable)
        gran = get_relevance_granularity(q)
        metrics = evaluate_retrieval_for_question(q, doc_ids, pages, ks) if not is_unans else {}
        doc_lvl = _doc_level_retrieval_for_question(q, doc_ids, ks) if (not is_unans and gran == "page") else {}
        rows.append(
            {
                "question_id": q.question_id,
                "suite_id": q.suite_id,
                "is_unanswerable": is_unans,
                "granularity": gran,
                "retrieval_status": status,
                "retrieved_doc_ids": doc_ids,
                "retrieved_chunk_ids": [h.chunk_id for h in hits],
                "retrieved_pages": pages,
                "retrieval_latency_ms": lat_ms,
                "metrics": metrics,
                "doc_level_metrics": doc_lvl,
            }
        )
    ans_metrics = [r["metrics"] for r in rows if not r["is_unanswerable"]]
    lat_sorted = sorted(latencies)
    p95_idx = min(len(lat_sorted) - 1, max(0, int(0.95 * (len(lat_sorted) - 1))))
    summary = {
        "question_count": len(rows),
        "answerable_count": len(ans_metrics),
        "failed_query_token_limit_count": sum(1 for r in rows if r["retrieval_status"] == "failed_query_token_limit"),
        "metrics": aggregate_retrieval_metrics(ans_metrics),
        "latency_p50_ms": round(statistics.median(lat_sorted), 2) if lat_sorted else None,
        "latency_p95_ms": round(lat_sorted[p95_idx], 2) if lat_sorted else None,
    }
    return rows, summary, hits_by_qid


def _hits_contain_gold(question: Any, items: list[tuple[str, int | None]]) -> bool:
    if question.reference_pages:
        targets = set(question.reference_pages)
        return any((d, p) in targets for d, p in items)
    targets_doc = set(question.reference_doc_ids)
    return any(d in targets_doc for d, _ in items)


def _analyze_suite_evidence_survival(
    *,
    pipe: ConfigurableRAGPipeline,
    questions: list[Any],
    top8_by_qid: dict[str, list[RetrievedChunk]],
) -> dict[str, Any]:
    """Track gold evidence survival: index -> top-24 pool -> top-8 RRF -> in-budget context."""
    client = pipe.indexer.client
    coll = pipe.collection_name
    dense_name = pipe.config.retrieval.dense_vector_name
    sparse_name = pipe.config.retrieval.sparse_vector_name or "sparse"
    prefetch_k = pipe.config.retrieval.prefetch_limit
    max_ctx_toks = pipe.config.generation.max_context_tokens

    answerable = [q for q in questions if not q.is_unanswerable]
    n = len(answerable)
    index_present = 0
    dense_24 = 0
    sparse_24 = 0
    union_24 = 0
    fused_8 = 0
    in_budget_compact = 0
    in_budget_legacy = 0
    supplied_counts_compact: list[int] = []
    supplied_counts_legacy: list[int] = []
    tokens_saved: list[int] = []

    loss_counts = {
        "index_miss": 0,
        "retrieval_pool_miss_top24": 0,
        "fusion_drop_24_to_8": 0,
        "context_budget_truncation_drop": 0,
    }

    for q in answerable:
        # 1. Index presence
        if q.reference_pages:
            doc_vals = sorted({d for d, _ in q.reference_pages})
            page_vals = sorted({int(p) for _, p in q.reference_pages if p is not None})
            flt = models.Filter(
                must=[
                    models.FieldCondition(key="metadata.doc_id", match=models.MatchAny(any=doc_vals)),
                    models.FieldCondition(key="metadata.page", match=models.MatchAny(any=page_vals)),
                ]
            )
        else:
            flt = models.Filter(
                must=[
                    models.FieldCondition(
                        key="metadata.doc_id",
                        match=models.MatchAny(any=list(q.reference_doc_ids)),
                    )
                ]
            )
        cnt = int(client.count(collection_name=coll, count_filter=flt, exact=False).count)
        in_idx = cnt > 0
        if in_idx:
            index_present += 1

        # 2. Candidate pool (Top-24 dense / sparse / union)
        d_items: list[tuple[str, int | None]] = []
        s_items: list[tuple[str, int | None]] = []
        try:
            d_vec = pipe.indexer.dense_embeddings.embed_query(q.question)
            d_pts = client.query_points(
                collection_name=coll, using=dense_name, query=d_vec, limit=prefetch_k, with_payload=True, with_vectors=False
            ).points
            d_items = [
                (str((pt.payload or {}).get("metadata", {}).get("doc_id") or ""), (pt.payload or {}).get("metadata", {}).get("page"))
                for pt in d_pts
            ]
            if pipe.indexer.sparse_embeddings is not None:
                s_vec = pipe.indexer.sparse_embeddings.embed_query(q.question)
                s_pts = client.query_points(
                    collection_name=coll,
                    using=sparse_name,
                    query=models.SparseVector(indices=s_vec.indices, values=s_vec.values),
                    limit=prefetch_k,
                    with_payload=True,
                    with_vectors=False,
                ).points
                s_items = [
                    (str((pt.payload or {}).get("metadata", {}).get("doc_id") or ""), (pt.payload or {}).get("metadata", {}).get("page"))
                    for pt in s_pts
                ]
        except EmbeddingTruncationError:
            pass

        d_hit = _hits_contain_gold(q, d_items)
        s_hit = _hits_contain_gold(q, s_items)
        u_hit = d_hit or s_hit
        if d_hit:
            dense_24 += 1
        if s_hit:
            sparse_24 += 1
        if u_hit:
            union_24 += 1

        # 3. Fused Top-8
        top8 = top8_by_qid.get(q.question_id, [])
        top8_items = [(c.doc_id, c.page) for c in top8]
        f_hit = _hits_contain_gold(q, top8_items)
        if f_hit:
            fused_8 += 1

        # 4. In-Budget Supplied Context (compact vs legacy headers)
        _, inc_c, tok_c = assemble_context(top8, tokenizer=pipe.tokenizer, max_context_tokens=max_ctx_toks, compact_headers=True)
        _, inc_l, tok_l = assemble_context(top8, tokenizer=pipe.tokenizer, max_context_tokens=max_ctx_toks, compact_headers=False)
        supplied_counts_compact.append(len(inc_c))
        supplied_counts_legacy.append(len(inc_l))
        tokens_saved.append(tok_l - tok_c)
        c_hit = _hits_contain_gold(q, [(c.doc_id, c.page) for c in inc_c])
        l_hit = _hits_contain_gold(q, [(c.doc_id, c.page) for c in inc_l])
        if c_hit:
            in_budget_compact += 1
        if l_hit:
            in_budget_legacy += 1

        # Funnel loss attribution
        if not in_idx:
            loss_counts["index_miss"] += 1
        elif not u_hit:
            loss_counts["retrieval_pool_miss_top24"] += 1
        elif not f_hit:
            loss_counts["fusion_drop_24_to_8"] += 1
        elif not c_hit:
            loss_counts["context_budget_truncation_drop"] += 1

    return {
        "answerable_count": n,
        "index_present_count": index_present,
        "index_present_rate": round(index_present / max(n, 1), 4),
        "dense_top24_count": dense_24,
        "dense_top24_rate": round(dense_24 / max(n, 1), 4),
        "sparse_top24_count": sparse_24,
        "sparse_top24_rate": round(sparse_24 / max(n, 1), 4),
        "union_top24_count": union_24,
        "union_top24_rate": round(union_24 / max(n, 1), 4),
        "fused_top8_count": fused_8,
        "fused_top8_rate": round(fused_8 / max(n, 1), 4),
        "in_budget_compact_count": in_budget_compact,
        "in_budget_compact_rate": round(in_budget_compact / max(n, 1), 4),
        "in_budget_legacy_count": in_budget_legacy,
        "in_budget_legacy_rate": round(in_budget_legacy / max(n, 1), 4),
        "avg_supplied_chunks_compact": round(statistics.mean(supplied_counts_compact), 2) if supplied_counts_compact else 0.0,
        "avg_supplied_chunks_legacy": round(statistics.mean(supplied_counts_legacy), 2) if supplied_counts_legacy else 0.0,
        "avg_tokens_saved_compact_headers": round(statistics.mean(tokens_saved), 2) if tokens_saved else 0.0,
        "loss_attribution": loss_counts,
    }


def run_rebaseline_dev(repo_root: Path) -> dict[str, Any]:
    """Evaluate v1_2_fixed across all 522 dev questions, check determinism, and compare vs V1."""
    eval_cfg = yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    from techassist.evaluation.models import EvalConfig

    ecfg = EvalConfig.model_validate(eval_cfg)
    v12_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    client = QdrantClient(url=get_settings().qdrant_url, timeout=30.0, check_compatibility=False)
    forbidden = _ForbiddenLLM()
    ks = list(ecfg.execution.retrieval_ks)

    v12_by_suite: dict[str, Any] = {}
    v12_rows_by_suite: dict[str, list[dict[str, Any]]] = {}
    determinism_checks: dict[str, Any] = {}
    evidence_survival: dict[str, Any] = {}

    for suite_id in ALL_SUITES:
        s_cfg = ecfg.suites[suite_id]
        dev_qs = load_suite_questions(s_cfg, "dev", repo_root=repo_root)
        entry = v12_reg[s_cfg.knowledge_corpus_id]
        pipe = ConfigurableRAGPipeline.from_yaml(
            entry["config_path"],
            corpus_id=s_cfg.knowledge_corpus_id,
            collection_name=entry["collection_name"],
            qdrant_client=client,
            chat_model=forbidden,
            repo_root=repo_root,
        )
        rows, summary, hits_by_qid = _evaluate_suite_v12(pipe=pipe, questions=dev_qs, ks=ks)
        v12_by_suite[suite_id] = {
            "benchmark_status": entry["benchmark_status"],
            "collection_name": entry["collection_name"],
            **summary,
        }
        v12_rows_by_suite[suite_id] = rows
        evidence_survival[suite_id] = _analyze_suite_evidence_survival(
            pipe=pipe, questions=dev_qs, top8_by_qid=hits_by_qid
        )

        # Determinism check on first 25 questions of each suite (2nd consecutive run).
        rows_r2, _, _ = _evaluate_suite_v12(pipe=pipe, questions=dev_qs[:25], ks=ks)
        exact_matches = sum(
            1
            for a, b in zip(rows[:25], rows_r2, strict=True)
            if a["retrieved_chunk_ids"] == b["retrieved_chunk_ids"]
        )
        determinism_checks[suite_id] = {"checked": len(rows_r2), "exact_rank_matches": exact_matches}

    # Official pooled v1_2_fixed
    pooled_ans = [
        r["metrics"]
        for sid in OFFICIAL_SUITES
        for r in v12_rows_by_suite[sid]
        if not r["is_unanswerable"]
    ]
    v12_official_pooled = {
        "answerable_count": len(pooled_ans),
        "metrics": aggregate_retrieval_metrics(pooled_ans),
    }

    # Paired comparison vs frozen V1 baseline Stage 1 per-question JSONL (recomputed with C6 precision@k)
    v1_stage1_dir = repo_root / ".cache" / "evaluation" / "baseline_v0_v1" / "stage1_retrieval"
    paired_vs_v1: dict[str, Any] = {}
    raw_pvals: dict[str, float] = {}
    v1_recomputed_by_suite: dict[str, Any] = {}

    for suite_id in ALL_SUITES:
        s_cfg = ecfg.suites[suite_id]
        dev_qs = {q.question_id: q for q in load_suite_questions(s_cfg, "dev", repo_root=repo_root)}
        v1_path = v1_stage1_dir / f"{suite_id}__v1_baseline.jsonl"
        v1_rows = [json.loads(line) for line in v1_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        v1_scores: dict[str, dict[str, float]] = {}
        for r in v1_rows:
            q = dev_qs[r["question_id"]]
            if q.is_unanswerable:
                continue
            pages = [(p[0], p[1]) for p in r.get("retrieved_pages", [])]
            v1_scores[q.question_id] = evaluate_retrieval_for_question(q, r["retrieved_doc_ids"], pages, ks)
        v1_recomputed_by_suite[suite_id] = aggregate_retrieval_metrics(list(v1_scores.values()))

        v12_scores = {
            r["question_id"]: r["metrics"] for r in v12_rows_by_suite[suite_id] if not r["is_unanswerable"]
        }
        suite_paired: dict[str, Any] = {}
        for mname, is_bin in (("hit_rate@1", True), ("hit_rate@8", True), ("mrr@8", False), ("ndcg@8", False)):
            cmp = compute_paired_comparison(
                {qid: sc[mname] for qid, sc in v1_scores.items()},
                {qid: sc[mname] for qid, sc in v12_scores.items()},
                binary_metric=is_bin,
            )
            suite_paired[mname] = cmp
            if cmp.get("permutation_p_value") is not None:
                raw_pvals[f"{suite_id}:{mname}"] = float(cmp["permutation_p_value"])
        paired_vs_v1[suite_id] = suite_paired

    # Official pooled paired V1 vs V1.2
    v1_pool_scores: dict[str, dict[str, float]] = {}
    v12_pool_scores: dict[str, dict[str, float]] = {}
    for sid in OFFICIAL_SUITES:
        s_cfg = ecfg.suites[sid]
        dev_qs = {q.question_id: q for q in load_suite_questions(s_cfg, "dev", repo_root=repo_root)}
        v1_rows = [json.loads(line) for line in (v1_stage1_dir / f"{sid}__v1_baseline.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        for r in v1_rows:
            q = dev_qs[r["question_id"]]
            if not q.is_unanswerable:
                pages = [(p[0], p[1]) for p in r.get("retrieved_pages", [])]
                v1_pool_scores[f"{sid}:{q.question_id}"] = evaluate_retrieval_for_question(q, r["retrieved_doc_ids"], pages, ks)
        for r in v12_rows_by_suite[sid]:
            if not r["is_unanswerable"]:
                v12_pool_scores[f"{sid}:{r['question_id']}"] = r["metrics"]

    official_paired: dict[str, Any] = {}
    for mname, is_bin in (("hit_rate@1", True), ("hit_rate@8", True), ("mrr@8", False), ("ndcg@8", False)):
        cmp = compute_paired_comparison(
            {qid: sc[mname] for qid, sc in v1_pool_scores.items()},
            {qid: sc[mname] for qid, sc in v12_pool_scores.items()},
            binary_metric=is_bin,
        )
        official_paired[mname] = cmp
        if cmp.get("permutation_p_value") is not None:
            raw_pvals[f"official_pooled:{mname}"] = float(cmp["permutation_p_value"])

    holm_adjusted = holm_bonferroni_adjust(raw_pvals)
    return {
        "generated_at": _utc_now(),
        "determinism_checks": determinism_checks,
        "v12_by_suite": v12_by_suite,
        "v12_official_pooled": v12_official_pooled,
        "v1_recomputed_by_suite_c6": v1_recomputed_by_suite,
        "paired_v12_vs_v1_by_suite": paired_vs_v1,
        "paired_v12_vs_v1_official_pooled": official_paired,
        "holm_bonferroni_adjusted_p_values": holm_adjusted,
        "evidence_survival_analysis": evidence_survival,
    }


def run_recompute_historical(repo_root: Path, rebaseline_data: dict[str, Any] | None = None) -> dict[str, Any]:
    """Apply C6 metric corrections to historical V0/V1 outputs separately from architectural changes."""
    eval_cfg = yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    from techassist.evaluation.models import EvalConfig

    ecfg = EvalConfig.model_validate(eval_cfg)
    ks = list(ecfg.execution.retrieval_ks)
    stage1_dir = repo_root / ".cache" / "evaluation" / "baseline_v0_v1" / "stage1_retrieval"
    stage2_dir = repo_root / ".cache" / "evaluation" / "baseline_v0_v1" / "stage2_generation"

    stage1_recomputed: dict[str, Any] = {}
    for suite_id in ALL_SUITES:
        s_cfg = ecfg.suites[suite_id]
        dev_qs = {q.question_id: q for q in load_suite_questions(s_cfg, "dev", repo_root=repo_root)}
        stage1_recomputed[suite_id] = {}
        for cond in ("v0_naive", "v1_baseline"):
            p = stage1_dir / f"{suite_id}__{cond}.jsonl"
            if not p.is_file():
                continue
            rows = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
            recomputed = [
                evaluate_retrieval_for_question(
                    dev_qs[r["question_id"]],
                    r["retrieved_doc_ids"],
                    [(pg[0], pg[1]) for pg in r.get("retrieved_pages", [])],
                    ks,
                )
                for r in rows
                if not dev_qs[r["question_id"]].is_unanswerable
            ]
            stage1_recomputed[suite_id][cond] = aggregate_retrieval_metrics(recomputed)

    stage2_recomputed: dict[str, Any] = {}
    for cond in ("closed_book", "oracle_context", "v0_naive", "v1_baseline"):
        rows: list[dict[str, Any]] = []
        for suite_id in ALL_SUITES:
            p = stage2_dir / f"{suite_id}__{cond}.jsonl"
            if p.is_file():
                rows.extend(
                    json.loads(line)
                    for line in p.read_text(encoding="utf-8").splitlines()
                    if line.strip()
                )
        if not rows:
            continue
        unicode_f1s: list[float] = []
        legacy_f1s: list[float] = []
        for r in rows:
            if r.get("completion_status") != "complete" or r.get("is_unanswerable"):
                continue
            ref = str(r.get("reference_answer") or "")
            ans = str(r.get("answer") or "")
            if ref:
                f1, _ = compute_token_f1_em(ans, ref)
                unicode_f1s.append(f1)
                if r.get("token_f1") is not None:
                    legacy_f1s.append(float(r["token_f1"]))
        cite_agg = aggregate_citation_metrics(rows)
        stage2_recomputed[cond] = {
            "completed_answerable_count": len(unicode_f1s),
            "legacy_mean_token_f1": round(sum(legacy_f1s) / len(legacy_f1s), 4) if legacy_f1s else None,
            "unicode_mean_token_f1": round(sum(unicode_f1s) / len(unicode_f1s), 4) if unicode_f1s else None,
            "citation_metrics": cite_agg,
        }

    historical_section = {
        "note": (
            "Measurement corrections only (Unicode Token F1, P@K denominator=K, "
            "unique_precision@K, micro+macro citation precision with invalid refs); "
            "NOT architectural improvements."
        ),
        "stage1_retrieval_recomputed": stage1_recomputed,
        "stage2_generation_recomputed": stage2_recomputed,
    }

    combined = {
        "report_version": "v1.2_foundation_rebaseline",
        "generated_at": _utc_now(),
        "bounded_verify": json.loads(
            (repo_root / "reports" / "foundation_v1.2_bounded_verify.json").read_text(encoding="utf-8")
        )
        if (repo_root / "reports" / "foundation_v1.2_bounded_verify.json").is_file()
        else None,
        "rebaseline_dev": rebaseline_data,
        "historical_metric_correction_recomputation": historical_section,
    }
    _atomic_write_json(repo_root / "reports" / "foundation_v1.2_rebaseline.json", combined)

    # Render concise Markdown report
    lines = [
        "# Foundation Repair (`v1.2_fixed`) Re-Baseline Report",
        "",
        f"- Generated: `{combined['generated_at']}`",
        "- Scope: C1–C6 foundation corrections (`configs/v1.2_fixed.yaml`), keeping frozen V0/V1 configs, collections (`288,137` pts), and `held_out` untouched.",
        "",
    ]
    if rebaseline_data:
        pool = rebaseline_data["v12_official_pooled"]["metrics"]
        p_cmp = rebaseline_data["paired_v12_vs_v1_official_pooled"]
        lines.extend(
            [
                "## Stage 1 Dev Retrieval (`v1_2_fixed` vs Frozen `v1_baseline`, n=522, 0 LLM calls)",
                "",
                f"- **Official Pooled (n=319 answerable):** Hit@1=`{pool.get('hit_rate@1')}`, Hit@8=`{pool.get('hit_rate@8')}`, MRR@8=`{pool.get('mrr@8')}`, nDCG@8=`{pool.get('ndcg@8')}`",
                f"- **Paired Delta vs V1 (Official Pooled):** Hit@8 `{p_cmp['hit_rate@8']['delta_v1_minus_v0']:+.4f}` (95% CI `[{p_cmp['hit_rate@8']['ci95_low']}, {p_cmp['hit_rate@8']['ci95_high']}]`, McNemar p=`{p_cmp['hit_rate@8']['mcnemar_p_value']}`), MRR@8 `{p_cmp['mrr@8']['delta_v1_minus_v0']:+.4f}` (perm p=`{p_cmp['mrr@8']['permutation_p_value']}`)",
                "",
                "| Suite | Status | N (Ans) | Hit@1 | Hit@8 | MRR@8 | nDCG@8 | P@8 | p50 ms | p95 ms |",
                "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for sid in ALL_SUITES:
            s = rebaseline_data["v12_by_suite"][sid]
            m = s["metrics"]
            lines.append(
                f"| `{sid}` | `{s['benchmark_status']}` | {s['question_count']} ({s['answerable_count']}) | "
                f"{m.get('hit_rate@1')} | {m.get('hit_rate@8')} | {m.get('mrr@8')} | {m.get('ndcg@8')} | "
                f"{m.get('precision@8')} | {s.get('latency_p50_ms')} | {s.get('latency_p95_ms')} |"
            )
        lines.extend(
            [
                "",
                "## Determinism Check (2 Consecutive Runs, n=25 per suite)",
                "",
            ]
        )
        for sid, dc in rebaseline_data["determinism_checks"].items():
            lines.append(f"- `{sid}`: `{dc['exact_rank_matches']}/{dc['checked']}` exact chunk-rank matches")
        ev_surv = rebaseline_data.get("evidence_survival_analysis") or {}
        if ev_surv:
            lines.extend(
                [
                    "",
                    "## Evidence-Survival Analysis (`v1_2_fixed`, Answerable Dev Questions)",
                    "",
                    "| Suite | Ans N | Index Present | Dense@24 | Sparse@24 | Union@24 | Fused@8 | In-Budget Compact | In-Budget Legacy | Tokens Saved | Loss (Idx / Pool / Fus / Ctx) |",
                    "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
                ]
            )
            for sid in ALL_SUITES:
                ev = ev_surv.get(sid)
                if not ev:
                    continue
                la = ev["loss_attribution"]
                lines.append(
                    f"| `{sid}` | {ev['answerable_count']} | {ev['index_present_rate']} | "
                    f"{ev['dense_top24_rate']} | {ev['sparse_top24_rate']} | {ev['union_top24_rate']} | "
                    f"{ev['fused_top8_rate']} | {ev['in_budget_compact_rate']} | {ev['in_budget_legacy_rate']} | "
                    f"{ev['avg_tokens_saved_compact_headers']} | "
                    f"{la['index_miss']} / {la['retrieval_pool_miss_top24']} / {la['fusion_drop_24_to_8']} / {la['context_budget_truncation_drop']} |"
                )
    lines.extend(
        [
            "",
            "## Historical Metric Correction Recomputation (Measurement Only — Not Architectural Gains)",
            "",
            "| Condition | Completed Ans | Legacy Token F1 | Unicode Token F1 | Macro Cite Prec | Micro Cite Prec (Denom) |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for cond, st in stage2_recomputed.items():
        cm = st["citation_metrics"]
        lines.append(
            f"| `{cond}` | {st['completed_answerable_count']} | {st['legacy_mean_token_f1']} | "
            f"{st['unicode_mean_token_f1']} | {cm.get('macro_citation_doc_precision')} | "
            f"{cm.get('micro_citation_doc_precision')} ({cm.get('total_citations_denominator')}) |"
        )
    _atomic_write_text(repo_root / "reports" / "foundation_v1.2_rebaseline_report_current.md", "\n".join(lines) + "\n")
    return combined


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run v1.2_fixed foundation verification & re-baselining.")
    parser.add_argument(
        "--stage",
        required=True,
        choices=["bounded_verify", "reindex", "rebaseline_dev", "recompute_historical", "all_after_verify"],
    )
    args = parser.parse_args(argv)
    root = Path.cwd().resolve()

    if args.stage == "bounded_verify":
        res = run_bounded_verify(root)
        print(json.dumps(res, indent=2))
        return 0
    if args.stage == "reindex":
        res = run_reindex_v12(root)
        print(json.dumps({"frozen_v11_points_verified": res["frozen_v11_points_verified"], "v12_total_points": res["v12_total_points"]}, indent=2))
        return 0
    if args.stage == "rebaseline_dev":
        res = run_rebaseline_dev(root)
        run_recompute_historical(root, rebaseline_data=res)
        print(json.dumps(res["v12_official_pooled"], indent=2))
        return 0
    if args.stage == "recompute_historical":
        res = run_recompute_historical(root)
        print(json.dumps(res["historical_metric_correction_recomputation"], indent=2))
        return 0
    if args.stage == "all_after_verify":
        run_reindex_v12(root)
        reb = run_rebaseline_dev(root)
        run_recompute_historical(root, rebaseline_data=reb)
        print(json.dumps(reb["v12_official_pooled"], indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
