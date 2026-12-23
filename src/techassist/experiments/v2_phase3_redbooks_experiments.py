"""Phase 3 & Phase 4: Controlled Redbooks embedding + chunking experiments & span-level evaluation."""

from __future__ import annotations

import hashlib
import json
import os
import resource
import statistics
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from langchain_core.documents import Document
from qdrant_client import QdrantClient, models

from techassist.chunking.chunker import ChunkerSettings, ConfigurableChunker
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.chunking.typed_element_chunker import (
    TypedElementChunker,
    load_redbooks_policies,
)
from techassist.config import get_settings
from techassist.evaluation.baseline_stats import compute_paired_comparison
from techassist.evaluation.metrics import (
    aggregate_retrieval_metrics,
    evaluate_retrieval_for_question,
)
from techassist.evaluation.models import EvalConfig, EvalQuestion
from techassist.evaluation.run_baseline_v0_v1 import load_suite_questions
from techassist.indexing.embeddings import (
    CachedBM25SparseEmbeddings,
    CachedFastEmbedEmbeddings,
    SQLiteEmbeddingCache,
)
from techassist.indexing.ollama_embeddings import OllamaVoyageEmbeddings
from techassist.rag.models import BaselinePipelineConfig, RetrievedChunk
from techassist.rag.pipeline import load_baseline_config
from techassist.rag.prompts import assemble_context, config_sha256


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _peak_rss_mib() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


def _mem_snapshot_mib() -> dict[str, float]:
    info: dict[str, int] = {}
    for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        parts = line.split(":")
        if len(parts) == 2:
            val = parts[1].strip().split()[0]
            if val.isdigit():
                info[parts[0]] = int(val)
    swap_total = info.get("SwapTotal", 0) / 1024.0
    swap_free = info.get("SwapFree", 0) / 1024.0
    return {
        "mem_available_mib": round(info.get("MemAvailable", 0) / 1024.0, 1),
        "swap_used_mib": round(swap_total - swap_free, 1),
    }


def _load_cached_redbooks_pages(repo_root: Path) -> dict[str, list[Document]]:
    """Load cached v1_2_fixed Docling Redbooks pages grouped by doc_id (zero re-parsing)."""
    art_root = repo_root / ".cache" / "ingestion" / "ibm_redbooks_pdfs" / "v1_2_fixed"
    art_dir = next(p for p in sorted(art_root.iterdir()) if p.is_dir() and (p / "documents.jsonl").is_file())
    by_doc: dict[str, list[Document]] = {}
    with (art_dir / "documents.jsonl").open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            doc = Document(page_content=row["page_content"], metadata=row["metadata"])
            doc_id = str(doc.metadata["doc_id"])
            by_doc.setdefault(doc_id, []).append(doc)
    for docs in by_doc.values():
        docs.sort(key=lambda d: int(d.metadata.get("page") or 0))
    return by_doc


def _point_matches_gold(pt_meta: dict[str, Any], targets: set[tuple[str, int | None]]) -> bool:
    doc_id = str(pt_meta.get("doc_id") or "")
    src_pages = pt_meta.get("source_pages")
    if isinstance(src_pages, list) and src_pages:
        return any((doc_id, int(p)) in targets for p in src_pages)
    page = pt_meta.get("page")
    return (doc_id, int(page) if page is not None else None) in targets


def _to_retrieved_chunk(
    pt: Any,
    *,
    rank: int,
    score: float,
    cfg_sha: str,
) -> RetrievedChunk:
    payload = pt.payload or {}
    meta = payload.get("metadata") or {}
    return RetrievedChunk(
        rank=rank,
        score=round(float(score), 6),
        chunk_id=str(meta.get("chunk_id") or pt.id),
        doc_id=str(meta.get("doc_id") or "unknown"),
        evidence_id=str(meta.get("evidence_id") or "unknown"),
        corpus_id=str(meta.get("corpus_id") or "ibm_redbooks_pdfs"),
        dataset_version=str(meta.get("dataset_version") or "v1.1"),
        source_format="pdf",
        page=meta.get("page"),
        section=meta.get("section"),
        passage_id=meta.get("passage_id"),
        headings=[str(h) for h in (meta.get("headings") or [])],
        retrieval_mode="hybrid_rrf",
        pipeline_id="v1_2_fixed",
        config_sha256=cfg_sha,
        page_content=str(payload.get("page_content") or ""),
    )


def _index_experimental_collection(
    *,
    client: QdrantClient,
    collection_name: str,
    chunks: list[Document],
    dense_embedder: Any,
    sparse_embedder: CachedBM25SparseEmbeddings,
    dense_dim: int,
    batch_size: int = 64,
) -> dict[str, Any]:
    """Create and populate an isolated experimental Redbooks Qdrant collection."""
    mem_before = _mem_snapshot_mib()
    t0 = time.perf_counter()

    if client.collection_exists(collection_name):
        info = client.get_collection(collection_name)
        if int(getattr(info, "points_count", 0) or 0) == len(chunks):
            return {
                "collection_name": collection_name,
                "reused_existing": True,
                "points_count": len(chunks),
                "wall_time_s": 0.0,
                "throughput_chunks_per_sec": 0.0,
                "peak_rss_mib": _peak_rss_mib(),
                "mem_available_after_mib": mem_before["mem_available_mib"],
                "swap_delta_mib": 0.0,
            }
        client.delete_collection(collection_name)

    client.create_collection(
        collection_name=collection_name,
        vectors_config={
            "dense": models.VectorParams(size=dense_dim, distance=models.Distance.COSINE)
        },
        sparse_vectors_config={
            "sparse": models.SparseVectorParams(modifier=models.Modifier.IDF)
        },
    )

    for idx in range(0, len(chunks), batch_size):
        batch = chunks[idx : idx + batch_size]
        texts = [c.page_content for c in batch]
        dense_vecs = dense_embedder.embed_documents(texts)
        sparse_vecs = sparse_embedder.embed_documents(texts)
        points: list[models.PointStruct] = []
        for c, dv, sv in zip(batch, dense_vecs, sparse_vecs, strict=True):
            cid = str(c.metadata.get("chunk_id") or hashlib.sha256(c.page_content.encode()).hexdigest())
            pid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{collection_name}::{cid}"))
            points.append(
                models.PointStruct(
                    id=pid,
                    vector={
                        "dense": dv,
                        "sparse": models.SparseVector(indices=sv.indices, values=sv.values),
                    },
                    payload={
                        "page_content": c.page_content,
                        "metadata": c.metadata,
                    },
                )
            )
        client.upsert(collection_name=collection_name, points=points, wait=True)

    wall_s = max(time.perf_counter() - t0, 1e-6)
    mem_after = _mem_snapshot_mib()
    info = client.get_collection(collection_name)
    return {
        "collection_name": collection_name,
        "reused_existing": False,
        "points_count": int(getattr(info, "points_count", 0) or 0),
        "wall_time_s": round(wall_s, 3),
        "throughput_chunks_per_sec": round(len(chunks) / wall_s, 2),
        "peak_rss_mib": _peak_rss_mib(),
        "mem_available_after_mib": mem_after["mem_available_mib"],
        "swap_delta_mib": round(mem_after["swap_used_mib"] - mem_before["swap_used_mib"], 1),
    }


def _evaluate_redbooks_arm(
    *,
    arm_id: str,
    client: QdrantClient,
    collection_name: str,
    questions: list[EvalQuestion],
    span_judgments: dict[str, Any],
    dense_embedder: Any,
    sparse_embedder: CachedBM25SparseEmbeddings,
    bge_tokenizer: EmbeddingTokenizer,
    v12_cfg: BaselinePipelineConfig,
    cfg_sha: str,
    parent_store: dict[str, dict[str, Any]] | None = None,
    chunk_meta_by_id: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run frozen client-side RRF (k=60, prefetch=24, K=8, ctx=3000) and Phase 4 evaluation."""
    prefetch_k = v12_cfg.retrieval.prefetch_limit
    top_k = v12_cfg.retrieval.top_k
    rrf_k = v12_cfg.retrieval.rrf_k or 60
    w_d = v12_cfg.retrieval.dense_weight or 1.0
    w_s = v12_cfg.retrieval.sparse_weight or 1.0
    max_ctx_tokens = v12_cfg.generation.max_context_tokens
    ks = [1, 3, 5, 8]

    answerable = [q for q in questions if not q.is_unanswerable]
    per_q_metrics: dict[str, dict[str, float]] = {}
    latencies_ms: list[float] = []

    dense_24_hits = 0
    sparse_24_hits = 0
    union_24_hits = 0
    fused_8_hits = 0
    packed_page_hits = 0
    span_complete_hits = 0
    wrong_version_checked = 0
    wrong_version_errors = 0

    for q in answerable:
        t0 = time.perf_counter()
        d_vec = dense_embedder.embed_query(q.question)
        s_vec = sparse_embedder.embed_query(q.question)

        d_pts = client.query_points(
            collection_name=collection_name,
            using="dense",
            query=d_vec,
            limit=prefetch_k,
            with_payload=True,
            with_vectors=False,
        ).points
        s_pts = client.query_points(
            collection_name=collection_name,
            using="sparse",
            query=models.SparseVector(indices=s_vec.indices, values=s_vec.values),
            limit=prefetch_k,
            with_payload=True,
            with_vectors=False,
        ).points

        def _cid(pt: Any) -> str:
            return str(((pt.payload or {}).get("metadata") or {}).get("chunk_id") or pt.id)

        d_sorted = sorted(d_pts, key=lambda p: (-float(p.score), _cid(p)))
        s_sorted = sorted(s_pts, key=lambda p: (-float(p.score), _cid(p)))

        scores: dict[str, float] = {}
        pts_by_cid: dict[str, Any] = {}
        for r, pt in enumerate(d_sorted, start=1):
            cid = _cid(pt)
            pts_by_cid[cid] = pt
            scores[cid] = scores.get(cid, 0.0) + (w_d / (rrf_k + r))
        for r, pt in enumerate(s_sorted, start=1):
            cid = _cid(pt)
            pts_by_cid[cid] = pt
            scores[cid] = scores.get(cid, 0.0) + (w_s / (rrf_k + r))

        ranked_cids = sorted(scores.keys(), key=lambda c: (-scores[c], c))[:top_k]
        top_chunks: list[RetrievedChunk] = [
            _to_retrieved_chunk(pts_by_cid[c], rank=i, score=scores[c], cfg_sha=cfg_sha)
            for i, c in enumerate(ranked_cids, start=1)
        ]
        lat_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        latencies_ms.append(lat_ms)

        # Optional parent-expansion arm (within identical 3,000-token budget)
        pack_candidates = top_chunks
        if parent_store is not None and chunk_meta_by_id is not None:
            seen_parents: set[str] = set()
            expanded: list[RetrievedChunk] = []
            for ch in top_chunks:
                pid = str(chunk_meta_by_id.get(ch.chunk_id, {}).get("parent_id") or "")
                if pid and pid in parent_store:
                    if pid in seen_parents:
                        continue
                    seen_parents.add(pid)
                    p_entry = parent_store[pid]
                    expanded.append(
                        ch.model_copy(
                            update={
                                "page_content": p_entry["text"],
                                "page": p_entry["source_pages"][0],
                            }
                        )
                    )
                else:
                    expanded.append(ch)
            pack_candidates = expanded

        # Legacy page-anchor metrics (also checking multi-page span match for V2 chunks!)
        pages_for_eval: list[tuple[str, int | None]] = []
        gold_targets = set(q.reference_pages)
        for ch in top_chunks:
            c_meta = (chunk_meta_by_id or {}).get(ch.chunk_id, {})
            src_pages = c_meta.get("source_pages")
            if isinstance(src_pages, list) and src_pages:
                matched_p = next((int(p) for p in src_pages if (ch.doc_id, int(p)) in gold_targets), int(src_pages[0]))
                pages_for_eval.append((ch.doc_id, matched_p))
            else:
                pages_for_eval.append((ch.doc_id, ch.page))

        doc_ids = [ch.doc_id for ch in top_chunks]
        m = evaluate_retrieval_for_question(q, doc_ids, pages_for_eval, ks)
        per_q_metrics[q.question_id] = m

        # Evidence survival stages
        if any(_point_matches_gold((pt.payload or {}).get("metadata") or {}, gold_targets) for pt in d_sorted):
            dense_24_hits += 1
        if any(_point_matches_gold((pt.payload or {}).get("metadata") or {}, gold_targets) for pt in s_sorted):
            sparse_24_hits += 1
        if any(
            _point_matches_gold((pt.payload or {}).get("metadata") or {}, gold_targets)
            for pt in (d_sorted + s_sorted)
        ):
            union_24_hits += 1
        if m.get("hit_rate@8", 0.0) > 0.5:
            fused_8_hits += 1

        ctx_text, included, _ = assemble_context(
            pack_candidates,
            tokenizer=bge_tokenizer,
            max_context_tokens=max_ctx_tokens,
            compact_headers=True,
        )
        # Check packed gold page survival
        inc_hit = False
        for ch in included:
            c_meta = (chunk_meta_by_id or {}).get(ch.chunk_id, {})
            src_pages = c_meta.get("source_pages")
            if isinstance(src_pages, list) and src_pages:
                if any((ch.doc_id, int(p)) in gold_targets for p in src_pages):
                    inc_hit = True
            elif (ch.doc_id, ch.page) in gold_targets:
                inc_hit = True
            # Also check parent pages if parent expanded
            if parent_store is not None:
                pid = str(c_meta.get("parent_id") or "")
                if pid in parent_store and any((ch.doc_id, int(p)) in gold_targets for p in parent_store[pid]["source_pages"]):
                    inc_hit = True
        if inc_hit:
            packed_page_hits += 1

        # Source-span complete evidence in packed context
        sj = span_judgments.get(q.question_id) or {}
        req_anchors = [str(a).lower() for a in sj.get("required_anchors", [])]
        ctx_low = ctx_text.lower()
        if inc_hit and req_anchors and all(a in ctx_low for a in req_anchors):
            span_complete_hits += 1

        # Wrong-version check for WAS V8.0 vs V8.5 queries
        exp_ver = sj.get("expected_version")
        if exp_ver in {"V8.0", "V8.5"}:
            wrong_version_checked += 1
            other_doc_marker = "V8.5" if exp_ver == "V8.0" else "V8 Administration"
            if any(other_doc_marker in ch.doc_id for ch in top_chunks[:3]):
                wrong_version_errors += 1

    lat_sorted = sorted(latencies_ms)
    p95_idx = min(len(lat_sorted) - 1, max(0, int(0.95 * (len(lat_sorted) - 1))))
    n = len(answerable)
    return {
        "arm_id": arm_id,
        "answerable_count": n,
        "metrics": aggregate_retrieval_metrics(list(per_q_metrics.values())),
        "per_question_metrics": per_q_metrics,
        "span_complete_in_packed_context_rate": round(span_complete_hits / max(n, 1), 4),
        "wrong_version_top3_rate": round(wrong_version_errors / max(wrong_version_checked, 1), 4),
        "wrong_version_checked": wrong_version_checked,
        "survival_funnel": {
            "index_present_rate": 1.0,
            "dense_top24_rate": round(dense_24_hits / max(n, 1), 4),
            "sparse_top24_rate": round(sparse_24_hits / max(n, 1), 4),
            "union_top24_rate": round(union_24_hits / max(n, 1), 4),
            "fused_top8_rate": round(fused_8_hits / max(n, 1), 4),
            "packed_context_rate": round(packed_page_hits / max(n, 1), 4),
        },
        "latency_p50_ms": round(statistics.median(lat_sorted), 2) if lat_sorted else None,
        "latency_p95_ms": round(lat_sorted[p95_idx], 2) if lat_sorted else None,
    }


def _chunk_manifest_stats(chunks: list[Document], tokenizer: EmbeddingTokenizer) -> dict[str, Any]:
    toks = [tokenizer.count_content_tokens(c.page_content) for c in chunks]
    return {
        "chunk_count": len(chunks),
        "avg_bge_content_tokens": round(statistics.mean(toks), 1) if toks else 0.0,
        "max_bge_content_tokens": max(toks) if toks else 0,
        "total_bge_tokens": sum(toks),
    }


def run_phase3_4_redbooks(repo_root: Path) -> dict[str, Any]:
    """Execute Phase 3 & 4 controlled Redbooks experiments and write durable reports."""
    v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    cfg_sha = config_sha256(v12_cfg.model_dump())
    # Verify frozen V1.2 RRF parameters
    assert v12_cfg.retrieval.fusion_mode == "client_rrf"
    assert (v12_cfg.retrieval.rrf_k or 60) == 60
    assert v12_cfg.retrieval.prefetch_limit == 24
    assert v12_cfg.retrieval.top_k == 8
    assert v12_cfg.generation.max_context_tokens == 3000

    eval_cfg = EvalConfig.model_validate(
        yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    )
    questions = load_suite_questions(eval_cfg.suites["redbooks_eval_v1"], "dev", repo_root=repo_root)
    span_judgments = yaml.safe_load(
        (repo_root / "configs" / "benchmarks" / "redbooks_dev_evidence_spans.v1.yaml").read_text(
            encoding="utf-8"
        )
    )["questions"]

    pages_by_doc = _load_cached_redbooks_pages(repo_root)
    bge_tok = EmbeddingTokenizer(v12_cfg.embedding.model_name, max_input_tokens=512)

    # 1. Build Manifest A (frozen V1.2 chunking)
    v12_chunker = ConfigurableChunker(
        ChunkerSettings.model_validate(v12_cfg.chunking.model_dump()),
        bge_tok,
    )
    v12_chunks: list[Document] = []
    for doc_id in sorted(pages_by_doc):
        v12_chunks.extend(v12_chunker.chunk_documents(pages_by_doc[doc_id]))

    # 2. Build Manifest B (V2 typed-element chunking + parent store) and Manifest C (no prefix)
    policies = load_redbooks_policies(repo_root / "configs" / "experiments" / "redbooks_chunking_policies.v2.yaml")
    v2_chunker = TypedElementChunker(policies, bge_tok, include_contextual_prefix=True)
    v2_noprefix_chunker = TypedElementChunker(policies, bge_tok, include_contextual_prefix=False)

    v2_chunks: list[Document] = []
    parent_store: dict[str, dict[str, Any]] = {}
    v2_noprefix_chunks: list[Document] = []
    for doc_id in sorted(pages_by_doc):
        c_docs, p_store = v2_chunker.chunk_pdf_pages(doc_id=doc_id, page_docs=pages_by_doc[doc_id])
        v2_chunks.extend(c_docs)
        parent_store.update(p_store)
        np_docs, _ = v2_noprefix_chunker.chunk_pdf_pages(doc_id=doc_id, page_docs=pages_by_doc[doc_id])
        v2_noprefix_chunks.extend(np_docs)

    v12_meta_map = {str(c.metadata["chunk_id"]): c.metadata for c in v12_chunks}
    v2_meta_map = {str(c.metadata["chunk_id"]): c.metadata for c in v2_chunks}
    v2_np_meta_map = {str(c.metadata["chunk_id"]): c.metadata for c in v2_noprefix_chunks}

    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)
    sparse_emb = CachedBM25SparseEmbeddings(cache=emb_cache)
    v1024_emb = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=emb_cache)
    v2048_emb = OllamaVoyageEmbeddings(dimensions=2048, num_ctx=2048, batch_size=8, cache=emb_cache)

    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)

    # Run Arms 1, 2, 3, 4 first to select Voyage dimension for Arm 5
    arm_specs = [
        ("arm1_v12_bge384", "techassist_v2exp__redbooks__arm1_v12_bge384", v12_chunks, bge_emb, 384, None, v12_meta_map),
        ("arm2_v2chunk_bge384", "techassist_v2exp__redbooks__arm2_v2chunk_bge384", v2_chunks, bge_emb, 384, None, v2_meta_map),
        ("arm3_v12_voyage1024", "techassist_v2exp__redbooks__arm3_v12_voyage1024", v12_chunks, v1024_emb, 1024, None, v12_meta_map),
        ("arm4_v12_voyage2048", "techassist_v2exp__redbooks__arm4_v12_voyage2048", v12_chunks, v2048_emb, 2048, None, v12_meta_map),
    ]

    arm_results: dict[str, Any] = {}
    for arm_id, cname, chunks, emb, dim, pstore, mmap in arm_specs:
        idx_stats = _index_experimental_collection(
            client=client,
            collection_name=cname,
            chunks=chunks,
            dense_embedder=emb,
            sparse_embedder=sparse_emb,
            dense_dim=dim,
        )
        ev = _evaluate_redbooks_arm(
            arm_id=arm_id,
            client=client,
            collection_name=cname,
            questions=questions,
            span_judgments=span_judgments,
            dense_embedder=emb,
            sparse_embedder=sparse_emb,
            bge_tokenizer=bge_tok,
            v12_cfg=v12_cfg,
            cfg_sha=cfg_sha,
            parent_store=pstore,
            chunk_meta_by_id=mmap,
        )
        ev["indexing"] = idx_stats
        ev["est_vector_bytes_mib"] = round((idx_stats["points_count"] * dim * 4) / (1024.0 * 1024.0), 2)
        arm_results[arm_id] = ev
        print(
            f"[{arm_id}] Hit@1={ev['metrics']['hit_rate@1']} Hit@8={ev['metrics']['hit_rate@8']} "
            f"MRR@8={ev['metrics']['mrr@8']} SpanComplete={ev['span_complete_in_packed_context_rate']}",
            flush=True,
        )

    # Select best Voyage dimension (1024 vs 2048) from Arms 3 vs 4
    a3, a4 = arm_results["arm3_v12_voyage1024"], arm_results["arm4_v12_voyage2048"]
    key_a3 = (a3["metrics"]["hit_rate@8"], a3["metrics"]["mrr@8"], 1)
    key_a4 = (a4["metrics"]["hit_rate@8"], a4["metrics"]["mrr@8"], 0)
    selected_dim = 1024 if key_a3 >= key_a4 else 2048
    selected_emb = v1024_emb if selected_dim == 1024 else v2048_emb

    # Arm 5 + Prefix ablation + Parent-expansion ablation
    followup_specs = [
        (
            f"arm5_v2chunk_voyage{selected_dim}",
            f"techassist_v2exp__redbooks__arm5_v2chunk_voyage{selected_dim}",
            v2_chunks,
            selected_emb,
            selected_dim,
            None,
            v2_meta_map,
        ),
        (
            f"ablation_no_prefix_voyage{selected_dim}",
            f"techassist_v2exp__redbooks__ablation_noprefix_v{selected_dim}",
            v2_noprefix_chunks,
            selected_emb,
            selected_dim,
            None,
            v2_np_meta_map,
        ),
    ]
    for arm_id, cname, chunks, emb, dim, pstore, mmap in followup_specs:
        idx_stats = _index_experimental_collection(
            client=client,
            collection_name=cname,
            chunks=chunks,
            dense_embedder=emb,
            sparse_embedder=sparse_emb,
            dense_dim=dim,
        )
        ev = _evaluate_redbooks_arm(
            arm_id=arm_id,
            client=client,
            collection_name=cname,
            questions=questions,
            span_judgments=span_judgments,
            dense_embedder=emb,
            sparse_embedder=sparse_emb,
            bge_tokenizer=bge_tok,
            v12_cfg=v12_cfg,
            cfg_sha=cfg_sha,
            parent_store=pstore,
            chunk_meta_by_id=mmap,
        )
        ev["indexing"] = idx_stats
        ev["est_vector_bytes_mib"] = round((idx_stats["points_count"] * dim * 4) / (1024.0 * 1024.0), 2)
        arm_results[arm_id] = ev
        print(
            f"[{arm_id}] Hit@1={ev['metrics']['hit_rate@1']} Hit@8={ev['metrics']['hit_rate@8']} "
            f"MRR@8={ev['metrics']['mrr@8']} SpanComplete={ev['span_complete_in_packed_context_rate']}",
            flush=True,
        )

    # Parent-expansion ablation reuses Arm 5 collection with parent_store
    arm5_cname = f"techassist_v2exp__redbooks__arm5_v2chunk_voyage{selected_dim}"
    parent_ev = _evaluate_redbooks_arm(
        arm_id=f"ablation_parent_expand_voyage{selected_dim}",
        client=client,
        collection_name=arm5_cname,
        questions=questions,
        span_judgments=span_judgments,
        dense_embedder=selected_emb,
        sparse_embedder=sparse_emb,
        bge_tokenizer=bge_tok,
        v12_cfg=v12_cfg,
        cfg_sha=cfg_sha,
        parent_store=parent_store,
        chunk_meta_by_id=v2_meta_map,
    )
    parent_ev["indexing"] = arm_results[f"arm5_v2chunk_voyage{selected_dim}"]["indexing"]
    parent_ev["est_vector_bytes_mib"] = arm_results[f"arm5_v2chunk_voyage{selected_dim}"]["est_vector_bytes_mib"]
    arm_results[f"ablation_parent_expand_voyage{selected_dim}"] = parent_ev

    # Paired comparisons vs Arm 1 (frozen V1.2 + BGE)
    base_pq = arm_results["arm1_v12_bge384"]["per_question_metrics"]
    paired_vs_arm1: dict[str, Any] = {}
    for arm_id, res in arm_results.items():
        if arm_id == "arm1_v12_bge384":
            continue
        cand_pq = res["per_question_metrics"]
        paired_vs_arm1[arm_id] = {
            mname: compute_paired_comparison(
                {q: sc[mname] for q, sc in base_pq.items()},
                {q: sc[mname] for q, sc in cand_pq.items()},
                binary_metric=(mname in {"hit_rate@1", "hit_rate@8"}),
            )
            for mname in ("hit_rate@1", "hit_rate@8", "mrr@8", "ndcg@8")
        }

    # Strip per_question_metrics from compact summary copy in JSON if needed, or keep full JSON clean
    report = {
        "report_version": "v2_redbooks_embedding_chunking_v1",
        "generated_at": _utc_now(),
        "benchmark_status": "provisional_pending_human_review",
        "cost_usd": 0.0,
        "frozen_rrf_config": {
            "fusion_mode": v12_cfg.retrieval.fusion_mode,
            "rrf_k": v12_cfg.retrieval.rrf_k or 60,
            "prefetch_limit": v12_cfg.retrieval.prefetch_limit,
            "top_k": v12_cfg.retrieval.top_k,
            "max_context_tokens": v12_cfg.generation.max_context_tokens,
            "compact_context_headers": v12_cfg.generation.compact_context_headers,
        },
        "selected_voyage_dim": selected_dim,
        "manifest_stats": {
            "v12_chunks": _chunk_manifest_stats(v12_chunks, bge_tok),
            "v2_typed_chunks": _chunk_manifest_stats(v2_chunks, bge_tok),
            "v2_typed_noprefix": _chunk_manifest_stats(v2_noprefix_chunks, bge_tok),
            "parent_windows_count": len(parent_store),
        },
        "arms": {k: {kk: vv for kk, vv in v.items() if kk != "per_question_metrics"} for k, v in arm_results.items()},
        "paired_vs_arm1_v12_bge384": paired_vs_arm1,
    }

    out_json = repo_root / "reports" / "experiments" / "v2_redbooks_embedding_chunking_v1.json"
    tmp = out_json.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out_json)

    lines = [
        "# V2 Phase 3 & 4: Controlled Redbooks Embedding & Chunking Report",
        "",
        f"- Generated: `{report['generated_at']}` | Status: `provisional_pending_human_review` | Cost: `$0.00`",
        "- Frozen RRF: `client_rrf`, `k=60`, `prefetch=24`, `top_k=8`, `max_context_tokens=3000`, `compact_headers=True`",
        f"- Selected Voyage 4 Nano dimension (Arms 3 vs 4): **`{selected_dim}d`**",
        "",
        "## Primary & Ablation Arms (`redbooks_eval_v1` dev, n=33 answerable)",
        "",
        "| Arm | Chunks | Vec MiB | Hit@1 | Hit@8 | MRR@8 | nDCG@8 | P@8 | Span Complete | Wrong Ver Top3 | p50 / p95 (ms) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for arm_id, res in report["arms"].items():
        m = res["metrics"]
        lines.append(
            f"| `{arm_id}` | {res['indexing']['points_count']} | {res['est_vector_bytes_mib']} | "
            f"{m['hit_rate@1']} | {m['hit_rate@8']} | {m['mrr@8']} | {m['ndcg@8']} | {m['precision@8']} | "
            f"{res['span_complete_in_packed_context_rate']} | {res['wrong_version_top3_rate']} | "
            f"{res['latency_p50_ms']} / {res['latency_p95_ms']} |"
        )
    lines.extend(["", "## Evidence Survival Funnel", "", "| Arm | Dense@24 | Sparse@24 | Union@24 | Fused@8 | Packed@3000 |", "|---|---:|---:|---:|---:|---:|"])
    for arm_id, res in report["arms"].items():
        sf = res["survival_funnel"]
        lines.append(
            f"| `{arm_id}` | {sf['dense_top24_rate']} | {sf['sparse_top24_rate']} | "
            f"{sf['union_top24_rate']} | {sf['fused_top8_rate']} | {sf['packed_context_rate']} |"
        )

    out_md = repo_root / "reports" / "experiments" / "v2_redbooks_embedding_chunking_report_current.md"
    tmp_md = out_md.with_suffix(".md.tmp")
    tmp_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp_md, out_md)
    return report


if __name__ == "__main__":
    rep = run_phase3_4_redbooks(Path.cwd().resolve())
    print(json.dumps({"selected_voyage_dim": rep["selected_voyage_dim"], "arms": {k: v["metrics"] for k, v in rep["arms"].items()}}, indent=2))
