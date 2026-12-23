"""Phase 6 Addendum: Controlled chunking comparison, latency breakdown, V1.2 reconciliation, dedup & Gemini@50."""

from __future__ import annotations

import argparse
import gc
import json
import os
import statistics
import time
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from qdrant_client import QdrantClient, models

from techassist.chunking.chunker import EmbeddingTruncationError
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.evaluation.baseline_stats import compute_paired_comparison
from techassist.evaluation.metrics import (
    aggregate_retrieval_metrics,
    evaluate_retrieval_for_question,
)
from techassist.evaluation.models import EvalConfig, EvalQuestion
from techassist.evaluation.run_baseline_v0_v1 import (
    ALL_SUITES,
    OFFICIAL_SUITES,
    load_suite_questions,
    sample_representative_dev,
)
from techassist.experiments.exp01c_gemini_decisions import _REL_FOUR_LEVEL, _short_snippet
from techassist.experiments.gemini_decisions import (
    DecisionResponseCache,
    GeminiDecisionsClient,
    GeminiDecisionsError,
    ProviderQuotaCircuitOpenError,
    extract_expected_score,
    load_gemini_api_key,
    score_question,
)
from techassist.experiments.v2_phase6_full_corpus_eval import (
    _sys_ram_and_ollama_mib,
    _utc_now,
    _verify_frozen_collections,
)
from techassist.indexing.embeddings import (
    CachedBM25SparseEmbeddings,
    CachedFastEmbedEmbeddings,
    SQLiteEmbeddingCache,
)
from techassist.indexing.ollama_embeddings import OllamaVoyageEmbeddings
from techassist.indexing.rerankers import dedup_ranked_chunks, rank_candidates_by_score
from techassist.indexing.technical_bm25 import TechnicalBM25Index
from techassist.rag.models import RetrievedChunk
from techassist.rag.pipeline import load_baseline_config
from techassist.rag.prompts import assemble_context, config_sha256

POOL_DEPTHS = (24, 50, 100, 200)


def _cid_from_point(pt: Any) -> str:
    return str(((pt.payload or {}).get("metadata") or {}).get("chunk_id") or pt.id)


def _rrf_rank_cids(a: list[str], b: list[str], depth: int, k_out: int) -> list[tuple[str, float]]:
    sc: dict[str, float] = {}
    for rank, cid in enumerate(a[:depth], start=1):
        sc[cid] = sc.get(cid, 0.0) + (1.0 / (60 + rank))
    for rank, cid in enumerate(b[:depth], start=1):
        sc[cid] = sc.get(cid, 0.0) + (1.0 / (60 + rank))
    ordered = sorted(sc.keys(), key=lambda x: (-round(sc[x], 12), x))[:k_out]
    return [(cid, sc[cid]) for cid in ordered]


def _chunk_from_payload(
    *,
    payload: dict[str, Any],
    fallback_id: str,
    corpus_id: str,
    cfg_sha: str,
) -> RetrievedChunk:
    meta = payload.get("metadata") or {}
    return RetrievedChunk(
        rank=1,
        score=0.0,
        chunk_id=str(meta.get("chunk_id") or fallback_id),
        doc_id=str(meta.get("doc_id") or ""),
        evidence_id=str(meta.get("evidence_id") or "unknown"),
        corpus_id=str(meta.get("corpus_id") or corpus_id),
        dataset_version=str(meta.get("dataset_version") or "v1.1"),
        source_format=meta.get("source_format", "txt"),
        page=meta.get("page"),
        section=meta.get("section"),
        passage_id=meta.get("passage_id"),
        headings=[str(h) for h in (meta.get("headings") or [])],
        retrieval_mode="hybrid_rrf",
        pipeline_id="v1_2_fixed",
        config_sha256=cfg_sha,
        page_content=str(payload.get("page_content") or ""),
    )


def _packed_hit(
    q: EvalQuestion,
    top8: list[RetrievedChunk],
    bge_tok: EmbeddingTokenizer,
    *,
    is_page: bool,
) -> bool:
    _, included, _ = assemble_context(
        top8, tokenizer=bge_tok, max_context_tokens=3000, compact_headers=True
    )
    if is_page:
        targets = set(q.reference_pages)
        return any((c.doc_id, c.page) in targets for c in included)
    doc_targets = set(q.reference_doc_ids)
    return any(c.doc_id in doc_targets for c in included)


def _gold_hit(q: EvalQuestion, cids: list[str], meta_map: dict[str, tuple[str, int | None]], *, is_page: bool) -> float:
    if is_page:
        targets = set(q.reference_pages)
        return 1.0 if any(meta_map.get(c, ("", None)) in targets for c in cids) else 0.0
    doc_targets = set(q.reference_doc_ids)
    return 1.0 if any(meta_map.get(c, ("", None))[0] in doc_targets for c in cids) else 0.0


def _p50_p95(vals: list[float]) -> dict[str, float]:
    if not vals:
        return {"p50_ms": 0.0, "p95_ms": 0.0}
    s = sorted(vals)
    idx95 = min(len(s) - 1, max(0, int(0.95 * (len(s) - 1))))
    return {"p50_ms": round(statistics.median(s), 2), "p95_ms": round(s[idx95], 2)}


def _load_collection_chunks_and_index(
    client: QdrantClient,
    collection_name: str,
    *,
    corpus_id: str,
    cfg_sha: str,
    with_dense_dim_trunc: int | None = None,
) -> tuple[dict[str, RetrievedChunk], TechnicalBM25Index, list[str], np.ndarray | None]:
    """Scroll an existing collection cleanly into RetrievedChunk map, TechnicalBM25Index, and optional Matryoshka matrix."""
    chunk_lookup: dict[str, RetrievedChunk] = {}
    doc_ids: list[str] = []
    chunk_ids: list[str] = []
    pages: list[int | None] = []
    texts: list[str] = []
    vecs: list[list[float]] = []

    offset = None
    while True:
        pts, offset = client.scroll(
            collection_name=collection_name,
            limit=500,
            offset=offset,
            with_payload=True,
            with_vectors=with_dense_dim_trunc is not None,
        )
        for pt in pts:
            payload = pt.payload or {}
            ch = _chunk_from_payload(
                payload=payload,
                fallback_id=str(pt.id),
                corpus_id=corpus_id,
                cfg_sha=cfg_sha,
            )
            chunk_lookup[ch.chunk_id] = ch
            doc_ids.append(ch.doc_id)
            chunk_ids.append(ch.chunk_id)
            pages.append(ch.page)
            texts.append(ch.page_content)
            if with_dense_dim_trunc is not None and isinstance(pt.vector, dict) and "dense" in pt.vector:
                vecs.append(list(pt.vector["dense"])[:with_dense_dim_trunc])
        if offset is None:
            break

    tech_idx = TechnicalBM25Index(doc_ids=doc_ids, chunk_ids=chunk_ids, pages=pages, texts=texts)
    mat: np.ndarray | None = None
    if with_dense_dim_trunc is not None and vecs:
        arr = np.asarray(vecs, dtype=np.float32)
        norms = np.linalg.norm(arr, axis=1, keepdims=True)
        norms[norms == 0.0] = 1.0
        mat = arr / norms
    return chunk_lookup, tech_idx, chunk_ids, mat


def _evaluate_existing_collection_arms(
    *,
    client: QdrantClient,
    collection_name: str,
    corpus_id: str,
    cfg_sha: str,
    questions: list[EvalQuestion],
    dense_embedder: Any,
    sparse_embedder: CachedBM25SparseEmbeddings,
    bge_tok: EmbeddingTokenizer,
    ks: list[int],
    matryoshka_dim: int | None = None,
) -> dict[str, Any]:
    """Evaluate existing Qdrant collection for dense+QdrantBM25 and dense+TechnicalBM25 (RRF@24)."""
    chunk_lookup, tech_idx, chunk_ids, mat = _load_collection_chunks_and_index(
        client,
        collection_name,
        corpus_id=corpus_id,
        cfg_sha=cfg_sha,
        with_dense_dim_trunc=matryoshka_dim,
    )
    ans_qs = [q for q in questions if not q.is_unanswerable]
    pq_modes: dict[str, dict[str, dict[str, float]]] = {"qdrant_bm25_rrf24": {}, "tech_bm25_rrf24": {}}
    packed_hits: dict[str, int] = {"qdrant_bm25_rrf24": 0, "tech_bm25_rrf24": 0}
    dense_top24_by_qid: dict[str, list[str]] = {}

    for q in ans_qs:
        q_vec = dense_embedder.embed_query(q.question)
        if mat is not None:
            qv = np.asarray(q_vec[:matryoshka_dim], dtype=np.float32)
            qn = float(np.linalg.norm(qv)) or 1.0
            scores = mat @ (qv / qn)
            # Top 24 deterministic (-score, chunk_id)
            top_idx = np.argpartition(-scores, kth=min(48, len(scores) - 1))[:48]
            d_cids = [
                chunk_ids[i]
                for i in sorted(top_idx.tolist(), key=lambda i: (-round(float(scores[i]), 7), chunk_ids[i]))[:24]
            ]
        else:
            d_pts = client.query_points(
                collection_name=collection_name, using="dense", query=q_vec, limit=24, with_payload=True, with_vectors=False
            ).points
            d_cids = [_cid_from_point(p) for p in sorted(d_pts, key=lambda p: (-float(p.score), _cid_from_point(p)))]
        dense_top24_by_qid[q.question_id] = d_cids

        s_vec = sparse_embedder.embed_query(q.question)
        s_pts = client.query_points(
            collection_name=collection_name,
            using="sparse",
            query=models.SparseVector(indices=s_vec.indices, values=s_vec.values),
            limit=24,
            with_payload=True,
            with_vectors=False,
        ).points
        s_cids = [_cid_from_point(p) for p in sorted(s_pts, key=lambda p: (-float(p.score), _cid_from_point(p)))]
        t_cids = [h.chunk_id for h in tech_idx.search(q.question, top_k=24)]

        for mode_name, lex_cids in (("qdrant_bm25_rrf24", s_cids), ("tech_bm25_rrf24", t_cids)):
            ranked = _rrf_rank_cids(d_cids, lex_cids, 24, 8)
            top8 = [chunk_lookup[c].model_copy(update={"rank": i, "score": round(sc, 6)}) for i, (c, sc) in enumerate(ranked, start=1)]
            pq_modes[mode_name][q.question_id] = evaluate_retrieval_for_question(
                q, [c.doc_id for c in top8], [], ks
            )
            if _packed_hit(q, top8, bge_tok, is_page=False):
                packed_hits[mode_name] += 1

    out: dict[str, Any] = {
        "collection_name": collection_name,
        "points_count": len(chunk_ids),
        "dense_dim": matryoshka_dim if matryoshka_dim is not None else (2048 if "2048" in collection_name else 1024),
        "dense_top24_by_qid": dense_top24_by_qid,
    }
    for mode_name in ("qdrant_bm25_rrf24", "tech_bm25_rrf24"):
        out[mode_name] = {
            "metrics": aggregate_retrieval_metrics(list(pq_modes[mode_name].values())),
            "packed_evidence_3000_rate": round(packed_hits[mode_name] / max(len(ans_qs), 1), 4),
            "per_question": pq_modes[mode_name],
        }
    del chunk_lookup, tech_idx, mat
    gc.collect()
    return out


def _paired_subset(pq_a: dict[str, dict[str, float]], pq_b: dict[str, dict[str, float]]) -> dict[str, Any]:
    return {
        m: compute_paired_comparison(
            {q: s[m] for q, s in pq_a.items()},
            {q: s[m] for q, s in pq_b.items()},
            binary_metric=(m in {"hit_rate@1", "hit_rate@8"}),
        )
        for m in ("hit_rate@1", "hit_rate@8", "mrr@8", "ndcg@8")
    }


def _strip_pq_arm(arm: dict[str, Any]) -> dict[str, Any]:
    clean: dict[str, Any] = {
        k: v for k, v in arm.items() if k != "dense_top24_by_qid"
    }
    for m in ("qdrant_bm25_rrf24", "tech_bm25_rrf24"):
        clean[m] = {k: v for k, v in arm[m].items() if k != "per_question"}
    return clean


def run_chunking_comparisons(
    *,
    repo_root: Path,
    client: QdrantClient,
    eval_cfg: EvalConfig,
    cfg_sha: str,
    bge_tok: EmbeddingTokenizer,
    v1024_emb: OllamaVoyageEmbeddings,
    v2048_emb: OllamaVoyageEmbeddings,
    sparse_emb: CachedBM25SparseEmbeddings,
) -> dict[str, Any]:
    """Item 6 & Item 7: Controlled watsonx full-corpus & TechQA bounded-pool chunking comparisons."""
    ks = list(eval_cfg.execution.retrieval_ks)

    # 1. watsonx full corpus (1,144 docs, n=27 answerables) across BOTH 2048d and 1024d
    wx_qs = load_suite_questions(eval_cfg.suites["watsonx_docs_qa_v1.1"], "dev", repo_root=repo_root)
    wx_arms = {
        "wx_v12_1024": _evaluate_existing_collection_arms(
            client=client,
            collection_name="techassist_v2_cand__ibm_watsonx_docs_qa_corpus__v2_0__voyage1024",
            corpus_id="ibm_watsonx_docs_qa_corpus",
            cfg_sha=cfg_sha,
            questions=wx_qs,
            dense_embedder=v1024_emb,
            sparse_embedder=sparse_emb,
            bge_tok=bge_tok,
            ks=ks,
        ),
        "wx_v12_2048": _evaluate_existing_collection_arms(
            client=client,
            collection_name="techassist_v2exp__watsonx__v12_voyage2048",
            corpus_id="ibm_watsonx_docs_qa_corpus",
            cfg_sha=cfg_sha,
            questions=wx_qs,
            dense_embedder=v2048_emb,
            sparse_embedder=sparse_emb,
            bge_tok=bge_tok,
            ks=ks,
        ),
        "wx_v12_1024_matryoshka_check": _evaluate_existing_collection_arms(
            client=client,
            collection_name="techassist_v2exp__watsonx__v12_voyage2048",
            corpus_id="ibm_watsonx_docs_qa_corpus",
            cfg_sha=cfg_sha,
            questions=wx_qs,
            dense_embedder=v1024_emb,
            sparse_embedder=sparse_emb,
            bge_tok=bge_tok,
            ks=ks,
            matryoshka_dim=1024,
        ),
        "wx_v2chunk_2048": _evaluate_existing_collection_arms(
            client=client,
            collection_name="techassist_v2exp__watsonx__v2chunk_v2048",
            corpus_id="ibm_watsonx_docs_qa_corpus",
            cfg_sha=cfg_sha,
            questions=wx_qs,
            dense_embedder=v2048_emb,
            sparse_embedder=sparse_emb,
            bge_tok=bge_tok,
            ks=ks,
        ),
        "wx_v2chunk_1024_matryoshka": _evaluate_existing_collection_arms(
            client=client,
            collection_name="techassist_v2exp__watsonx__v2chunk_v2048",
            corpus_id="ibm_watsonx_docs_qa_corpus",
            cfg_sha=cfg_sha,
            questions=wx_qs,
            dense_embedder=v1024_emb,
            sparse_embedder=sparse_emb,
            bge_tok=bge_tok,
            ks=ks,
            matryoshka_dim=1024,
        ),
    }
    wx_check_exact = (
        wx_arms["wx_v12_1024"]["qdrant_bm25_rrf24"]["metrics"]
        == wx_arms["wx_v12_1024_matryoshka_check"]["qdrant_bm25_rrf24"]["metrics"]
    )
    wx_paired = {
        "v2chunk_vs_v12_at_2048d_qdrant_bm25": _paired_subset(
            wx_arms["wx_v12_2048"]["qdrant_bm25_rrf24"]["per_question"],
            wx_arms["wx_v2chunk_2048"]["qdrant_bm25_rrf24"]["per_question"],
        ),
        "v2chunk_vs_v12_at_2048d_tech_bm25": _paired_subset(
            wx_arms["wx_v12_2048"]["tech_bm25_rrf24"]["per_question"],
            wx_arms["wx_v2chunk_2048"]["tech_bm25_rrf24"]["per_question"],
        ),
        "v2chunk_vs_v12_at_1024d_qdrant_bm25": _paired_subset(
            wx_arms["wx_v12_1024"]["qdrant_bm25_rrf24"]["per_question"],
            wx_arms["wx_v2chunk_1024_matryoshka"]["qdrant_bm25_rrf24"]["per_question"],
        ),
        "v2chunk_vs_v12_at_1024d_tech_bm25": _paired_subset(
            wx_arms["wx_v12_1024"]["tech_bm25_rrf24"]["per_question"],
            wx_arms["wx_v2chunk_1024_matryoshka"]["tech_bm25_rrf24"]["per_question"],
        ),
    }

    # 2. TechQA bounded dev pool (1,399 docs: 199 gold + 1,200 hard distractors, NOT full corpus)
    tq_qs = load_suite_questions(eval_cfg.suites["techqa_rag_eval_v1.1"], "dev", repo_root=repo_root)
    tq_arms = {
        "tq_pool_v12_1024": _evaluate_existing_collection_arms(
            client=client,
            collection_name="techassist_v2exp__techqa_pool__v12_voyage1024",
            corpus_id="nvidia_techqa_rag_eval_corpus",
            cfg_sha=cfg_sha,
            questions=tq_qs,
            dense_embedder=v1024_emb,
            sparse_embedder=sparse_emb,
            bge_tok=bge_tok,
            ks=ks,
        ),
        "tq_pool_v2chunk_1024": _evaluate_existing_collection_arms(
            client=client,
            collection_name="techassist_v2exp__techqa_pool__v2chunk_v1024",
            corpus_id="nvidia_techqa_rag_eval_corpus",
            cfg_sha=cfg_sha,
            questions=tq_qs,
            dense_embedder=v1024_emb,
            sparse_embedder=sparse_emb,
            bge_tok=bge_tok,
            ks=ks,
        ),
    }
    tq_paired = {
        "v2chunk_vs_v12_techqa_pool_1024d_qdrant_bm25": _paired_subset(
            tq_arms["tq_pool_v12_1024"]["qdrant_bm25_rrf24"]["per_question"],
            tq_arms["tq_pool_v2chunk_1024"]["qdrant_bm25_rrf24"]["per_question"],
        ),
        "v2chunk_vs_v12_techqa_pool_1024d_tech_bm25": _paired_subset(
            tq_arms["tq_pool_v12_1024"]["tech_bm25_rrf24"]["per_question"],
            tq_arms["tq_pool_v2chunk_1024"]["tech_bm25_rrf24"]["per_question"],
        ),
    }

    phase6_checks = json.loads(
        (repo_root / "reports" / "experiments" / "v2_phase6_full_bm25_and_checks.json").read_text(encoding="utf-8")
    )
    return {
        "watsonx_full_corpus": {
            "scope_note": "Full 1,144-doc watsonxDocsQA corpus (n=27 answerable dev questions).",
            "chunk_count_delta_pct": round(((7063 - 5968) / 5968) * 100.0, 2),
            "matryoshka_1024d_exact_match_on_v12": wx_check_exact,
            "arms": {k: _strip_pq_arm(v) for k, v in wx_arms.items() if k != "wx_v12_1024_matryoshka_check"},
            "paired_comparisons": wx_paired,
        },
        "techqa_bounded_dev_pool": {
            "scope_note": (
                "Controlled 1,399-doc bounded dev pool (199 gold docs + 1,200 hard distractors, n=306 answerable). "
                "NOT full 28,481-doc TechQA corpus performance."
            ),
            "chunk_count_delta_pct": round(((10082 - 7791) / 7791) * 100.0, 2),
            "arms": {k: _strip_pq_arm(v) for k, v in tq_arms.items()},
            "paired_comparisons": tq_paired,
        },
        "redbooks_smaller_typed_candidate_note": phase6_checks["redbooks_smaller_typed_candidate_note"],
    }


def reconcile_v12_baselines(
    *,
    repo_root: Path,
    client: QdrantClient,
    eval_cfg: EvalConfig,
    emb_cache: SQLiteEmbeddingCache,
    bge_tok: EmbeddingTokenizer,
    sparse_emb: CachedBM25SparseEmbeddings,
) -> dict[str, Any]:
    """Reconcile true fail-closed V1.2 baseline (0.6757) vs sparse-fallback V1.2 (0.6817) on n=333 official answerables."""
    ks = list(eval_cfg.execution.retrieval_ks)
    v12_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    v12_rebaseline = json.loads(
        (repo_root / "reports" / "foundation_v1.2_rebaseline.json").read_text(encoding="utf-8")
    )["rebaseline_dev"]["v12_official_pooled"]["metrics"]
    bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)

    fail_closed_pq: dict[str, dict[str, float]] = {}
    sparse_fallback_pq: dict[str, dict[str, float]] = {}
    trunc_qids: list[str] = []

    for sid in OFFICIAL_SUITES:
        s_cfg = eval_cfg.suites[sid]
        coll12 = v12_reg[s_cfg.knowledge_corpus_id]["collection_name"]
        qs12 = [q for q in load_suite_questions(s_cfg, "dev", repo_root=repo_root) if not q.is_unanswerable]
        for q in qs12:
            truncated = False
            try:
                dv = bge_emb.embed_query(q.question)
                d_pts = client.query_points(
                    collection_name=coll12, using="dense", query=dv, limit=24, with_payload=True, with_vectors=False
                ).points
            except EmbeddingTruncationError:
                truncated = True
                trunc_qids.append(q.question_id)
                d_pts = []

            sv = sparse_emb.embed_query(q.question)
            s_pts = client.query_points(
                collection_name=coll12,
                using="sparse",
                query=models.SparseVector(indices=sv.indices, values=sv.values),
                limit=24,
                with_payload=True,
                with_vectors=False,
            ).points

            sc12: dict[str, float] = {}
            dmap12: dict[str, str] = {}
            for r, pt in enumerate(sorted(d_pts, key=lambda p: (-float(p.score), _cid_from_point(p))), start=1):
                c = _cid_from_point(pt)
                dmap12[c] = str(((pt.payload or {}).get("metadata") or {}).get("doc_id") or "")
                sc12[c] = sc12.get(c, 0.0) + (1.0 / (60 + r))
            for r, pt in enumerate(sorted(s_pts, key=lambda p: (-float(p.score), _cid_from_point(p))), start=1):
                c = _cid_from_point(pt)
                dmap12[c] = str(((pt.payload or {}).get("metadata") or {}).get("doc_id") or "")
                sc12[c] = sc12.get(c, 0.0) + (1.0 / (60 + r))

            top8_sparse_fb = sorted(sc12.keys(), key=lambda x: (-sc12[x], x))[:8]
            m_fb = evaluate_retrieval_for_question(q, [dmap12[c] for c in top8_sparse_fb], [], ks)
            m_fc = evaluate_retrieval_for_question(q, [], [], ks) if truncated else m_fb
            key = f"{sid}:{q.question_id}"
            sparse_fallback_pq[key] = m_fb
            fail_closed_pq[key] = m_fc

    fc_metrics = aggregate_retrieval_metrics(list(fail_closed_pq.values()))
    fb_metrics = aggregate_retrieval_metrics(list(sparse_fallback_pq.values()))
    return {
        "answerable_count": len(fail_closed_pq),
        "truncated_answerable_question_ids": trunc_qids,
        "v12_rebaseline_json_hit8": v12_rebaseline["hit_rate@8"],
        "v1_2_fixed_fail_closed": fc_metrics,
        "v1_2_fixed_sparse_fallback": fb_metrics,
        "matches_frozen_rebaseline_exact": fc_metrics["hit_rate@8"] == v12_rebaseline["hit_rate@8"],
        "fail_closed_per_question": fail_closed_pq,
        "sparse_fallback_per_question": sparse_fallback_pq,
    }


def _measure_suite_uncached_latency(
    *,
    client: QdrantClient,
    coll: str,
    tech_idx: TechnicalBM25Index,
    sample_qs: list[EvalQuestion],
    v1024_uncached: OllamaVoyageEmbeddings,
) -> dict[str, Any]:
    """Measure isolated component latencies and true per-mode uncached retrieval p50/p95 ms."""
    sparse_uncached = CachedBM25SparseEmbeddings(cache=None)
    _ = v1024_uncached.embed_query(sample_qs[0].question)
    _ = sparse_uncached.embed_query(sample_qs[0].question)

    ol_l, sp_l, qd24_l, qs24_l, qd100_l, tb24_l, tb100_l = [], [], [], [], [], [], []
    mode_qbm24, mode_tbm24, mode_tbm100 = [], [], []

    for q in sample_qs[:25]:
        t0 = time.perf_counter()
        dv = v1024_uncached.embed_query(q.question)
        t_ol = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        sv = sparse_uncached.embed_query(q.question)
        t_sp = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        d24 = client.query_points(collection_name=coll, using="dense", query=dv, limit=24, with_payload=True, with_vectors=False).points
        t_qd24 = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        s24 = client.query_points(
            collection_name=coll,
            using="sparse",
            query=models.SparseVector(indices=sv.indices, values=sv.values),
            limit=24,
            with_payload=True,
            with_vectors=False,
        ).points
        t_qs24 = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        t24 = tech_idx.search(q.question, top_k=24)
        t_tb24 = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        d100 = client.query_points(collection_name=coll, using="dense", query=dv, limit=100, with_payload=True, with_vectors=False).points
        t_qd100 = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        t100 = tech_idx.search(q.question, top_k=100)
        t_tb100 = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        _ = _rrf_rank_cids([_cid_from_point(p) for p in d24], [_cid_from_point(p) for p in s24], 24, 8)
        t_fuse24 = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        _ = _rrf_rank_cids([_cid_from_point(p) for p in d24], [h.chunk_id for h in t24], 24, 8)
        t_fuse_t24 = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        _ = _rrf_rank_cids([_cid_from_point(p) for p in d100], [h.chunk_id for h in t100], 100, 8)
        t_fuse_t100 = (time.perf_counter() - t0) * 1000.0

        ol_l.append(t_ol)
        sp_l.append(t_sp)
        qd24_l.append(t_qd24)
        qs24_l.append(t_qs24)
        qd100_l.append(t_qd100)
        tb24_l.append(t_tb24)
        tb100_l.append(t_tb100)

        mode_qbm24.append(t_ol + t_sp + t_qd24 + t_qs24 + t_fuse24)
        mode_tbm24.append(t_ol + t_qd24 + t_tb24 + t_fuse_t24)
        mode_tbm100.append(t_ol + t_qd100 + t_tb100 + t_fuse_t100)

    qbm24_s = _p50_p95(mode_qbm24)
    tbm24_s = _p50_p95(mode_tbm24)
    tbm100_s = _p50_p95(mode_tbm100)
    return {
        "n_queries": len(mode_qbm24),
        "components": {
            "ollama_embed": _p50_p95(ol_l),
            "fastembed_sparse_embed": _p50_p95(sp_l),
            "qdrant_dense24": _p50_p95(qd24_l),
            "qdrant_sparse24": _p50_p95(qs24_l),
            "qdrant_dense100": _p50_p95(qd100_l),
            "python_tech_bm25_24": _p50_p95(tb24_l),
            "python_tech_bm25_100": _p50_p95(tb100_l),
        },
        "modes": {
            "v2_voyage1024_qdrant_bm25_rrf24": {
                **qbm24_s,
                "passes_500ms_p50_gate": qbm24_s["p50_ms"] <= 500.0,
                "passes_500ms_p95_gate": qbm24_s["p95_ms"] <= 500.0,
            },
            "v2_voyage1024_tech_bm25_rrf24": {
                **tbm24_s,
                "passes_500ms_p50_gate": tbm24_s["p50_ms"] <= 500.0,
                "passes_500ms_p95_gate": tbm24_s["p95_ms"] <= 500.0,
            },
            "v2_voyage1024_tech_bm25_rrf100": {
                **tbm100_s,
                "passes_500ms_p50_gate": tbm100_s["p50_ms"] <= 500.0,
                "passes_500ms_p95_gate": tbm100_s["p95_ms"] <= 500.0,
            },
        },
    }


def run_full_corpus_addendum(
    *,
    repo_root: Path,
    client: QdrantClient,
    eval_cfg: EvalConfig,
    cfg_sha: str,
    bge_tok: EmbeddingTokenizer,
    v1024_emb: OllamaVoyageEmbeddings,
    v1024_uncached: OllamaVoyageEmbeddings,
    sparse_emb: CachedBM25SparseEmbeddings,
    v12_reconcile: dict[str, Any],
) -> dict[str, Any]:
    """Run per-mode latency, pool recall (24..200), dedup ablation, and extract V2 72-Q depth-50/200 pools."""
    ks = list(eval_cfg.execution.retrieval_ks)
    v2_reg = yaml.safe_load((repo_root / "configs" / "collections.v2_cand.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v2_cand_voyage1024"]

    sample_72: list[EvalQuestion] = []
    for sid in ALL_SUITES:
        sample_72.extend(
            sample_representative_dev(
                load_suite_questions(eval_cfg.suites[sid], "dev", repo_root=repo_root),
                eval_cfg.suites[sid].representative_dev_sample_size,
                seed=eval_cfg.execution.seed,
            )
        )
    sample_72_ids = {q.question_id for q in sample_72}
    sample72_rrf24_top8: dict[str, list[RetrievedChunk]] = {}
    sample72_rrf50: dict[str, list[RetrievedChunk]] = {}
    sample72_rrf200: dict[str, list[RetrievedChunk]] = {}
    sample72_union: dict[str, dict[int, float]] = {}

    latency_by_suite: dict[str, Any] = {}
    pool_recall_by_suite: dict[str, dict[int, dict[str, float]]] = {}
    pooled_pool_recall: dict[int, dict[str, list[float]]] = {
        d: {k: [] for k in ("dense", "tech_bm25", "qdrant_bm25", "union_dense_tech", "rrf_top_d")}
        for d in POOL_DEPTHS
    }

    variant_names = (
        "v2_tech_bm25_rrf24_raw",
        "v2_tech_bm25_rrf24_dedup_doc2_pdfpage",
        "v2_tech_bm25_rrf24_dedup_doc1_pdfpage",
        "v2_tech_bm25_rrf100_raw",
        "v2_tech_bm25_rrf100_dedup_doc2_pdfpage",
        "v2_tech_bm25_rrf100_dedup_doc1_pdfpage",
    )
    variant_by_suite: dict[str, dict[str, Any]] = {v: {} for v in variant_names}
    variant_official_pq: dict[str, dict[str, dict[str, float]]] = {v: {} for v in variant_names}
    variant_official_packed: dict[str, int] = {v: 0 for v in variant_names}

    for suite_id in ALL_SUITES:
        s_cfg = eval_cfg.suites[suite_id]
        coll = v2_reg[s_cfg.knowledge_corpus_id]["collection_name"]
        all_qs = load_suite_questions(s_cfg, "dev", repo_root=repo_root)
        ans_qs = [q for q in all_qs if not q.is_unanswerable]
        is_page = suite_id == "redbooks_eval_v1"

        chunk_lookup, tech_idx, _, _ = _load_collection_chunks_and_index(
            client, coll, corpus_id=s_cfg.knowledge_corpus_id, cfg_sha=cfg_sha
        )
        meta_map = {cid: (ch.doc_id, ch.page) for cid, ch in chunk_lookup.items()}

        latency_by_suite[suite_id] = _measure_suite_uncached_latency(
            client=client, coll=coll, tech_idx=tech_idx, sample_qs=all_qs, v1024_uncached=v1024_uncached
        )

        suite_pool_hits: dict[int, dict[str, list[float]]] = {
            d: {k: [] for k in ("dense", "tech_bm25", "qdrant_bm25", "union_dense_tech", "rrf_top_d")}
            for d in POOL_DEPTHS
        }
        suite_pq: dict[str, dict[str, dict[str, float]]] = {v: {} for v in variant_names}
        suite_packed: dict[str, int] = {v: 0 for v in variant_names}

        for q in ans_qs:
            d_vec = v1024_emb.embed_query(q.question)
            s_vec = sparse_emb.embed_query(q.question)
            d_pts = client.query_points(
                collection_name=coll, using="dense", query=d_vec, limit=200, with_payload=True, with_vectors=False
            ).points
            s_pts = client.query_points(
                collection_name=coll,
                using="sparse",
                query=models.SparseVector(indices=s_vec.indices, values=s_vec.values),
                limit=200,
                with_payload=True,
                with_vectors=False,
            ).points
            d_cids = [_cid_from_point(p) for p in sorted(d_pts, key=lambda p: (-float(p.score), _cid_from_point(p)))]
            s_cids = [_cid_from_point(p) for p in sorted(s_pts, key=lambda p: (-float(p.score), _cid_from_point(p)))]
            t_cids = [h.chunk_id for h in tech_idx.search(q.question, top_k=200)]

            # Pool recall at 24, 50, 100, 200
            for d in POOL_DEPTHS:
                d_sub, t_sub, s_sub = d_cids[:d], t_cids[:d], s_cids[:d]
                union_cids = list(dict.fromkeys([*d_sub, *t_sub]))
                rrf_d = [c for c, _ in _rrf_rank_cids(d_cids, t_cids, d, d)]
                rec_vals = {
                    "dense": _gold_hit(q, d_sub, meta_map, is_page=is_page),
                    "tech_bm25": _gold_hit(q, t_sub, meta_map, is_page=is_page),
                    "qdrant_bm25": _gold_hit(q, s_sub, meta_map, is_page=is_page),
                    "union_dense_tech": _gold_hit(q, union_cids, meta_map, is_page=is_page),
                    "rrf_top_d": _gold_hit(q, rrf_d, meta_map, is_page=is_page),
                }
                for rk, rv in rec_vals.items():
                    suite_pool_hits[d][rk].append(rv)
                    if suite_id in OFFICIAL_SUITES:
                        pooled_pool_recall[d][rk].append(rv)
                if q.question_id in sample_72_ids:
                    sample72_union.setdefault(q.question_id, {})[d] = rec_vals["union_dense_tech"]

            rrf24_all = [
                chunk_lookup[c].model_copy(update={"rank": i, "score": round(sc, 6)})
                for i, (c, sc) in enumerate(_rrf_rank_cids(d_cids, t_cids, 24, 48), start=1)
            ]
            rrf50_all = [
                chunk_lookup[c].model_copy(update={"rank": i, "score": round(sc, 6)})
                for i, (c, sc) in enumerate(_rrf_rank_cids(d_cids, t_cids, 50, 50), start=1)
            ]
            rrf100_all = [
                chunk_lookup[c].model_copy(update={"rank": i, "score": round(sc, 6)})
                for i, (c, sc) in enumerate(_rrf_rank_cids(d_cids, t_cids, 100, 200), start=1)
            ]
            if q.question_id in sample_72_ids:
                sample72_rrf24_top8[q.question_id] = rrf24_all[:8]
                sample72_rrf50[q.question_id] = rrf50_all
                sample72_rrf200[q.question_id] = rrf100_all

            top8_map = {
                "v2_tech_bm25_rrf24_raw": rrf24_all[:8],
                "v2_tech_bm25_rrf24_dedup_doc2_pdfpage": dedup_ranked_chunks(
                    rrf24_all, max_per_doc=2, pdf_page_dedup=is_page, top_k=8
                ),
                "v2_tech_bm25_rrf24_dedup_doc1_pdfpage": dedup_ranked_chunks(
                    rrf24_all, max_per_doc=1, pdf_page_dedup=is_page, top_k=8
                ),
                "v2_tech_bm25_rrf100_raw": rrf100_all[:8],
                "v2_tech_bm25_rrf100_dedup_doc2_pdfpage": dedup_ranked_chunks(
                    rrf100_all, max_per_doc=2, pdf_page_dedup=is_page, top_k=8
                ),
                "v2_tech_bm25_rrf100_dedup_doc1_pdfpage": dedup_ranked_chunks(
                    rrf100_all, max_per_doc=1, pdf_page_dedup=is_page, top_k=8
                ),
            }
            for vname, top8 in top8_map.items():
                m = evaluate_retrieval_for_question(
                    q, [c.doc_id for c in top8], [(c.doc_id, c.page) for c in top8] if is_page else [], ks
                )
                suite_pq[vname][q.question_id] = m
                pk = _packed_hit(q, top8, bge_tok, is_page=is_page)
                if pk:
                    suite_packed[vname] += 1
                if suite_id in OFFICIAL_SUITES:
                    variant_official_pq[vname][f"{suite_id}:{q.question_id}"] = m
                    if pk:
                        variant_official_packed[vname] += 1

        pool_recall_by_suite[suite_id] = {
            d: {rk: round(sum(vals) / max(len(vals), 1), 4) for rk, vals in rmap.items()}
            for d, rmap in suite_pool_hits.items()
        }
        for vname in variant_names:
            variant_by_suite[vname][suite_id] = {
                "answerable_count": len(ans_qs),
                "metrics": aggregate_retrieval_metrics(list(suite_pq[vname].values())),
                "packed_evidence_3000_rate": round(suite_packed[vname] / max(len(ans_qs), 1), 4),
            }

        del chunk_lookup, tech_idx
        gc.collect()
        print(
            f"[ADDENDUM {suite_id}] union@24={pool_recall_by_suite[suite_id][24]['union_dense_tech']} "
            f"@50={pool_recall_by_suite[suite_id][50]['union_dense_tech']} "
            f"@100={pool_recall_by_suite[suite_id][100]['union_dense_tech']} "
            f"@200={pool_recall_by_suite[suite_id][200]['union_dense_tech']}",
            flush=True,
        )

    # Save sample_72 V2 pools cleanly for Stage 2 (Gemini @ depth 50)
    pools_cache = repo_root / ".cache" / "evaluation" / "phase6_v2_sample72_pools.json"
    pools_cache.parent.mkdir(parents=True, exist_ok=True)
    tmp_p = pools_cache.with_suffix(".json.tmp")
    tmp_p.write_text(
        json.dumps(
            {
                "generated_at": _utc_now(),
                "sample72_union": sample72_union,
                "rrf24_top8": {qid: [c.model_dump() for c in chs] for qid, chs in sample72_rrf24_top8.items()},
                "rrf50": {qid: [c.model_dump() for c in chs] for qid, chs in sample72_rrf50.items()},
                "rrf200": {qid: [c.model_dump() for c in chs] for qid, chs in sample72_rrf200.items()},
            }
        ),
        encoding="utf-8",
    )
    os.replace(tmp_p, pools_cache)

    dedup_summary = {
        vname: {
            "official_n": len(variant_official_pq[vname]),
            "official_metrics": aggregate_retrieval_metrics(list(variant_official_pq[vname].values())),
            "official_packed_evidence_3000_rate": round(
                variant_official_packed[vname] / max(len(variant_official_pq[vname]), 1), 4
            ),
            "by_suite": variant_by_suite[vname],
            "paired_vs_v2_raw_rrf24": _paired_subset(
                variant_official_pq["v2_tech_bm25_rrf24_raw"], variant_official_pq[vname]
            ),
            "paired_vs_v12_fail_closed": _paired_subset(
                v12_reconcile["fail_closed_per_question"], variant_official_pq[vname]
            ),
            "paired_vs_v12_sparse_fallback": _paired_subset(
                v12_reconcile["sparse_fallback_per_question"], variant_official_pq[vname]
            ),
        }
        for vname in variant_names
    }
    return {
        "latency_by_suite": latency_by_suite,
        "official_pooled_pool_recall": {
            str(d): {rk: round(sum(vals) / max(len(vals), 1), 4) for rk, vals in rmap.items()}
            for d, rmap in pooled_pool_recall.items()
        },
        "pool_recall_by_suite": {
            sid: {str(d): vals for d, vals in dmap.items()} for sid, dmap in pool_recall_by_suite.items()
        },
        "dedup_ablation": dedup_summary,
    }


def _score_50_candidates_gemini(
    g_client: GeminiDecisionsClient,
    q_text: str,
    cands: list[RetrievedChunk],
    *,
    allow_single_shot: bool,
) -> tuple[list[float], bool]:
    """Score up to 50 candidates via Gemini Decisions, using single call if supported or 2x25 fallback."""

    def _call_batch(slice_cands: list[RetrievedChunk], offset: int) -> list[float]:
        cand_lines = [
            f"[C{offset + i:02d}] {_short_snippet(ch, max_chars=360)}"
            for i, ch in enumerate(slice_cands, start=1)
        ]
        input_txt = (
            f"Question:\n{q_text}\n\n"
            f"Candidate Passages ({offset + 1}..{offset + len(slice_cands)}):\n"
            + "\n\n".join(cand_lines)
        )
        q_map = {
            f"rel_c{offset + i:02d}": score_question(
                f"Rate relevance of Candidate [C{offset + i:02d}] for answering the Question.",
                _REL_FOUR_LEVEL,
            )
            for i in range(1, len(slice_cands) + 1)
        }
        res = g_client.decide(input_text=input_txt, questions=q_map)
        ans = res["answers"]
        return [
            float(extract_expected_score(ans.get(f"rel_c{offset + i:02d}"), num_levels=4) or 0.0)
            for i in range(1, len(slice_cands) + 1)
        ]

    if allow_single_shot:
        try:
            return _call_batch(cands, 0), True
        except GeminiDecisionsError as exc:
            if "HTTP 400" not in str(exc):
                raise
    mid = (len(cands) + 1) // 2
    left = _call_batch(cands[:mid], 0)
    right = _call_batch(cands[mid:], mid)
    return left + right, False


def run_gemini_depth50_over_v2(
    *,
    repo_root: Path,
    eval_cfg: EvalConfig,
    bge_tok: EmbeddingTokenizer,
) -> dict[str, Any]:
    """Run Gemini_Decisions_free ($0.00) over cached V2 RRF@50 pools for the 72-Q stratified dev sample."""
    ks = list(eval_cfg.execution.retrieval_ks)
    sample_72: list[EvalQuestion] = []
    for sid in ALL_SUITES:
        sample_72.extend(
            sample_representative_dev(
                load_suite_questions(eval_cfg.suites[sid], "dev", repo_root=repo_root),
                eval_cfg.suites[sid].representative_dev_sample_size,
                seed=eval_cfg.execution.seed,
            )
        )
    ans_72 = [q for q in sample_72 if not q.is_unanswerable]

    pools_raw = json.loads(
        (repo_root / ".cache" / "evaluation" / "phase6_v2_sample72_pools.json").read_text(encoding="utf-8")
    )
    rrf24_top8_map = {
        qid: [RetrievedChunk.model_validate(item) for item in items]
        for qid, items in (pools_raw.get("rrf24_top8") or {}).items()
    }
    rrf50_map = {
        qid: [RetrievedChunk.model_validate(item) for item in items]
        for qid, items in pools_raw["rrf50"].items()
    }
    sample72_union = pools_raw["sample72_union"]

    sample72_pool_recall = {}
    for d in POOL_DEPTHS:
        off_vals = [float(sample72_union[q.question_id][str(d)]) for q in ans_72 if q.suite_id in OFFICIAL_SUITES]
        rb_vals = [float(sample72_union[q.question_id][str(d)]) for q in ans_72 if q.suite_id not in OFFICIAL_SUITES]
        sample72_pool_recall[str(d)] = {
            "official_union_recall": round(sum(off_vals) / max(len(off_vals), 1), 4),
            "redbooks_provisional_union_recall": round(sum(rb_vals) / max(len(rb_vals), 1), 4),
        }

    g_cache = DecisionResponseCache(repo_root / ".cache" / "evaluation" / "gemini_decisions_cache.sqlite")
    g_client = GeminiDecisionsClient(api_key=load_gemini_api_key(repo_root), cache=g_cache)

    off_rrf24_pq: dict[str, dict[str, float]] = {}
    off_rrf50_gem_pq: dict[str, dict[str, float]] = {}
    off_rrf50_gem_dedup_pq: dict[str, dict[str, float]] = {}
    rb_rrf24_pq: dict[str, dict[str, float]] = {}
    rb_rrf50_gem_pq: dict[str, dict[str, float]] = {}
    rb_rrf50_gem_dedup_pq: dict[str, dict[str, float]] = {}
    off_packed_rrf24 = 0
    off_packed_gem50 = 0
    off_packed_gem50_dedup = 0
    errors = 0
    circuit_tripped = False
    single_shot_50_supported: bool | None = None
    uncached_lats: list[float] = []
    effective_lats: list[float] = []

    try:
        for idx, q in enumerate(ans_72, start=1):
            cands50 = rrf50_map[q.question_id][:50]
            base24 = rrf24_top8_map.get(q.question_id) or cands50[:8]
            is_pg = q.suite_id == "redbooks_eval_v1"
            m_base = evaluate_retrieval_for_question(
                q, [c.doc_id for c in base24], [(c.doc_id, c.page) for c in base24] if is_pg else [], ks
            )
            t0 = time.perf_counter()
            live_before = g_client.live_calls
            try:
                use_single = True if single_shot_50_supported is None else single_shot_50_supported
                sc, used_single = _score_50_candidates_gemini(
                    g_client, q.question, cands50, allow_single_shot=use_single
                )
                if single_shot_50_supported is None:
                    single_shot_50_supported = used_single
                ranked50 = rank_candidates_by_score(cands50, sc, top_k=len(cands50))
                reranked = ranked50[:8]
                reranked_dedup = dedup_ranked_chunks(
                    ranked50, max_per_doc=1, pdf_page_dedup=is_pg, top_k=8
                )
            except ProviderQuotaCircuitOpenError:
                circuit_tripped = True
                errors += 1
                reranked = base24
                reranked_dedup = base24
                break
            except (GeminiDecisionsError, RuntimeError, ValueError, OSError):
                errors += 1
                reranked = base24
                reranked_dedup = base24
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            effective_lats.append(elapsed_ms)
            if g_client.live_calls > live_before:
                uncached_lats.append(elapsed_ms)

            m_gem = evaluate_retrieval_for_question(
                q, [c.doc_id for c in reranked], [(c.doc_id, c.page) for c in reranked] if is_pg else [], ks
            )
            m_gem_dedup = evaluate_retrieval_for_question(
                q,
                [c.doc_id for c in reranked_dedup],
                [(c.doc_id, c.page) for c in reranked_dedup] if is_pg else [],
                ks,
            )
            if q.suite_id in OFFICIAL_SUITES:
                off_rrf24_pq[q.question_id] = m_base
                off_rrf50_gem_pq[q.question_id] = m_gem
                off_rrf50_gem_dedup_pq[q.question_id] = m_gem_dedup
                if _packed_hit(q, base24, bge_tok, is_page=False):
                    off_packed_rrf24 += 1
                if _packed_hit(q, reranked, bge_tok, is_page=False):
                    off_packed_gem50 += 1
                if _packed_hit(q, reranked_dedup, bge_tok, is_page=False):
                    off_packed_gem50_dedup += 1
            else:
                rb_rrf24_pq[q.question_id] = m_base
                rb_rrf50_gem_pq[q.question_id] = m_gem
                rb_rrf50_gem_dedup_pq[q.question_id] = m_gem_dedup

            if idx % 10 == 0 or idx == len(ans_72):
                print(
                    f"[Gemini@50] {idx}/{len(ans_72)} off_done={len(off_rrf50_gem_pq)} "
                    f"single_shot={single_shot_50_supported} errors={errors} live={g_client.live_calls} cache={g_client.cache_hits}",
                    flush=True,
                )
    finally:
        g_client.close()

    u_lat = _p50_p95(uncached_lats)
    return {
        "official_n": len(off_rrf50_gem_pq),
        "redbooks_provisional_n": len(rb_rrf50_gem_pq),
        "single_shot_50_supported": single_shot_50_supported,
        "circuit_tripped": circuit_tripped,
        "errors": errors,
        "cost_usd": 0.0,
        "live_api_calls": g_client.live_calls,
        "cache_hits": g_client.cache_hits,
        "uncached_latency": {
            **u_lat,
            "n_uncached": len(uncached_lats),
            "passes_500ms_gate": bool(uncached_lats) and u_lat["p95_ms"] <= 500.0 and u_lat["p50_ms"] <= 500.0,
        },
        "effective_latency": _p50_p95(effective_lats),
        "sample72_v2_union_pool_recall": sample72_pool_recall,
        "v2_rrf24_baseline_official": aggregate_retrieval_metrics(list(off_rrf24_pq.values())),
        "v2_rrf24_baseline_packed_3000": round(off_packed_rrf24 / max(len(off_rrf24_pq), 1), 4),
        "v2_rrf50_gemini_reranked_official": aggregate_retrieval_metrics(list(off_rrf50_gem_pq.values())),
        "v2_rrf50_gemini_reranked_packed_3000": round(off_packed_gem50 / max(len(off_rrf50_gem_pq), 1), 4),
        "v2_rrf50_gemini_reranked_dedup_doc1_pdfpage_official": aggregate_retrieval_metrics(
            list(off_rrf50_gem_dedup_pq.values())
        ),
        "v2_rrf50_gemini_reranked_dedup_doc1_pdfpage_packed_3000": round(
            off_packed_gem50_dedup / max(len(off_rrf50_gem_dedup_pq), 1), 4
        ),
        "v2_rrf50_gemini_reranked_redbooks_provisional": aggregate_retrieval_metrics(list(rb_rrf50_gem_pq.values())),
        "v2_rrf50_gemini_reranked_dedup_redbooks_provisional": aggregate_retrieval_metrics(
            list(rb_rrf50_gem_dedup_pq.values())
        ),
        "paired_gem50_vs_v2_rrf24_official": _paired_subset(off_rrf24_pq, off_rrf50_gem_pq),
        "paired_gem50_dedup_vs_v2_rrf24_official": _paired_subset(off_rrf24_pq, off_rrf50_gem_dedup_pq),
    }


def _render_addendum_markdown(report: dict[str, Any]) -> str:
    cc = report["chunking_comparisons"]
    wx = cc["watsonx_full_corpus"]
    tq = cc["techqa_bounded_dev_pool"]
    rb = cc["redbooks_smaller_typed_candidate_note"]
    rec = report["v12_reconciliation"]
    full = report["full_corpus_addendum"]
    gem50 = report.get("gemini_decisions_depth50_over_v2") or {}

    lines = [
        "# V2 Phase 6 Addendum — Chunking, Latency, V1.2 Reconciliation, Dedup & Gemini@50",
        "",
        f"- Generated: `{report['generated_at']}` | Paid cost: `$0.00` | `held_out`: locked | Validation exposure note: `EXP-01A` previously accessed validation.",
        f"- Frozen collections verified intact: `v1.1` = `{report['frozen_verified_after']['configs/collections.v1.1.yaml']}` pts, `v1.2` = `{report['frozen_verified_after']['configs/collections.v1.2.yaml']}` pts.",
        "",
        "## 1. Controlled Chunking Comparisons (Item 6 & Item 7)",
        "",
        "### watsonxDocsQA Full Corpus (`1,144` docs, `n=27` answerables, chunk delta `+18.35%`: `5,968 -> 7,063`)",
        "",
        "| Arm | Dim | Lexicon | Hit@1 | Hit@8 | MRR@8 | nDCG@8 | Packed@3000 |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for arm_id, dim in (
        ("wx_v12_1024", 1024),
        ("wx_v2chunk_1024_matryoshka", 1024),
        ("wx_v12_2048", 2048),
        ("wx_v2chunk_2048", 2048),
    ):
        arm = wx["arms"][arm_id]
        for lex_key, lex_lbl in (("qdrant_bm25_rrf24", "Qdrant/bm25"), ("tech_bm25_rrf24", "TechnicalBM25")):
            m = arm[lex_key]["metrics"]
            lines.append(
                f"| `{arm_id}` | {dim} | {lex_lbl} | {m['hit_rate@1']} | {m['hit_rate@8']} | "
                f"{m['mrr@8']} | {m['ndcg@8']} | {arm[lex_key]['packed_evidence_3000_rate']} |"
            )

    lines.extend(
        [
            "",
            "### TechQA Controlled Bounded Dev Pool (`1,399` docs: 199 gold + 1,200 hard distractors; NOT full corpus; `+29.41%`: `7,791 -> 10,082`)",
            "",
            "| Arm | Dim | Lexicon | Hit@1 | Hit@8 | MRR@8 | nDCG@8 | Packed@3000 |",
            "|---|---:|---|---:|---:|---:|---:|---:|",
        ]
    )
    for arm_id in ("tq_pool_v12_1024", "tq_pool_v2chunk_1024"):
        arm = tq["arms"][arm_id]
        for lex_key, lex_lbl in (("qdrant_bm25_rrf24", "Qdrant/bm25"), ("tech_bm25_rrf24", "TechnicalBM25")):
            m = arm[lex_key]["metrics"]
            lines.append(
                f"| `{arm_id}` | 1024 | {lex_lbl} | {m['hit_rate@1']} | {m['hit_rate@8']} | "
                f"{m['mrr@8']} | {m['ndcg@8']} | {arm[lex_key]['packed_evidence_3000_rate']} |"
            )

    lines.extend(
        [
            "",
            f"- **Redbooks Smaller-Typed Candidate (Item 7):** `{rb['v12_chunks']} -> {rb['v2_small_typed_chunks']}` chunks (`+{rb['chunk_count_increase_pct']}%`), Hit@8=`{rb['hit_rate_8']}`, complete source-span evidence unchanged at `{rb['span_complete_unchanged']}` (`{rb['status']}`).",
            "",
            "## 2. Per-Mode Uncached Latency Breakdown (`p50 / p95 ms` vs `500 ms` Gate)",
            "",
            "| Suite | `qdrant_bm25_rrf24` (Gate<=500ms) | `tech_bm25_rrf24` (Py) | `tech_bm25_rrf100` (Py) | Ollama Embed p50 | Qdrant Dense+Sparse p50 | Py TechBM25 p50 |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for sid in ALL_SUITES:
        lb = full["latency_by_suite"][sid]
        qm = lb["modes"]["v2_voyage1024_qdrant_bm25_rrf24"]
        tm24 = lb["modes"]["v2_voyage1024_tech_bm25_rrf24"]
        tm100 = lb["modes"]["v2_voyage1024_tech_bm25_rrf100"]
        comp = lb["components"]
        qd_sp = round(comp["qdrant_dense24"]["p50_ms"] + comp["qdrant_sparse24"]["p50_ms"], 2)
        lines.append(
            f"| `{sid}` | {qm['p50_ms']} / {qm['p95_ms']} (p95<=500: {qm['passes_500ms_p95_gate']}) | "
            f"{tm24['p50_ms']} / {tm24['p95_ms']} | {tm100['p50_ms']} / {tm100['p95_ms']} | "
            f"{comp['ollama_embed']['p50_ms']} | {qd_sp} | {comp['python_tech_bm25_24']['p50_ms']} |"
        )

    fc = rec["v1_2_fixed_fail_closed"]
    fb = rec["v1_2_fixed_sparse_fallback"]
    lines.extend(
        [
            "",
            "## 3. True Frozen V1.2 Reconciliation, V2 Pool Recall & Dedup Ablation (`n=333` Official)",
            "",
            f"- `v1_2_fixed` fail-closed (matches `reports/foundation_v1.2_rebaseline.json`={rec['matches_frozen_rebaseline_exact']}): Hit@1=`{fc['hit_rate@1']}`, Hit@8=`{fc['hit_rate@8']}`, MRR@8=`{fc['mrr@8']}`.",
            f"- `v1_2_fixed` sparse-fallback on long queries: Hit@1=`{fb['hit_rate@1']}`, Hit@8=`{fb['hit_rate@8']}`, MRR@8=`{fb['mrr@8']}`.",
            "",
            "| Pool Depth | Dense Pool Recall | TechnicalBM25 Recall | Qdrant BM25 Recall | Union(Dense+Tech) Recall | RRF@D Recall |",
            "|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for d in POOL_DEPTHS:
        pr = full["official_pooled_pool_recall"][str(d)]
        lines.append(
            f"| {d} | {pr['dense']} | {pr['tech_bm25']} | {pr['qdrant_bm25']} | {pr['union_dense_tech']} | {pr['rrf_top_d']} |"
        )

    lines.extend(
        [
            "",
            "- **V1.2 Reconciliation Note:** Live `ConfigurableRAGPipeline.from_yaml('configs/v1.2_fixed.yaml')` against the frozen `v1_2_fixed` Qdrant collections yields `203/306` TechQA + `24/27` watsonx = `227/333` (**`0.6817`** Hit@8) vs `201/306 + 24/27` (**`0.6757`**) in historical `reports/foundation_v1.2_rebaseline.json` (2 borderline HNSW queries). Answerable truncated queries (`DEV_Q067`, `TRAIN_Q083`) score `0/2` under both fail-closed and sparse-fallback.",
            "",
            "| Variant (`V2 Voyage1024 + TechBM25`) | Hit@1 | Hit@8 | MRR@8 | Packed@3000 | Delta Hit@8 vs Live V1.2 Fail-Closed (0.6817) | Delta Hit@8 vs V1.2 SparseFB (0.6817) |",
            "|---|---:|---:|---:|---:|---|---|",
        ]
    )
    for vname, vdata in full["dedup_ablation"].items():
        om = vdata["official_metrics"]
        p_fc = vdata["paired_vs_v12_fail_closed"]["hit_rate@8"]
        p_fb = vdata["paired_vs_v12_sparse_fallback"]["hit_rate@8"]
        lines.append(
            f"| `{vname}` | {om['hit_rate@1']} | {om['hit_rate@8']} | {om['mrr@8']} | "
            f"{vdata['official_packed_evidence_3000_rate']} | "
            f"`{p_fc['delta_v1_minus_v0']:+.4f}` ([{p_fc['ci95_low']}, {p_fc['ci95_high']}], p={p_fc['mcnemar_p_value']}) | "
            f"`{p_fb['delta_v1_minus_v0']:+.4f}` ([{p_fb['ci95_low']}, {p_fb['ci95_high']}], p={p_fb['mcnemar_p_value']}) |"
        )

    if gem50:
        gm_off = gem50["v2_rrf50_gemini_reranked_official"]
        gm_ded_off = gem50["v2_rrf50_gemini_reranked_dedup_doc1_pdfpage_official"]
        gm_rb = gem50["v2_rrf50_gemini_reranked_redbooks_provisional"]
        gm_ded_rb = gem50["v2_rrf50_gemini_reranked_dedup_redbooks_provisional"]
        b24 = gem50["v2_rrf24_baseline_official"]
        p_gem = gem50["paired_gem50_vs_v2_rrf24_official"]["hit_rate@8"]
        p_gem_d = gem50["paired_gem50_dedup_vs_v2_rrf24_official"]["hit_rate@8"]
        lines.extend(
            [
                "",
                "## 4. Stratified 72-Q Sample: `Gemini_Decisions_free` Over V2 `RRF@50` (`$0.00`)",
                "",
                f"- Official (`n={gem50['official_n']}`): `V2 RRF@24` Hit@1=`{b24['hit_rate@1']}`, Hit@8=`{b24['hit_rate@8']}`, MRR@8=`{b24['mrr@8']}`",
                f"- **`V2 RRF@50 + Gemini Decisions (raw top-8)`**: **Hit@1=`{gm_off['hit_rate@1']}`**, **Hit@8=`{gm_off['hit_rate@8']}`**, **MRR@8=`{gm_off['mrr@8']}`**, Packed@3000=`{gem50['v2_rrf50_gemini_reranked_packed_3000']}` (delta vs RRF@24 Hit@8=`{p_gem['delta_v1_minus_v0']:+.4f}`, p={p_gem['mcnemar_p_value']}).",
                f"- **`V2 RRF@50 + Gemini Decisions + Dedup(doc1/pdfpage)`**: **Hit@1=`{gm_ded_off['hit_rate@1']}`**, **Hit@8=`{gm_ded_off['hit_rate@8']}`**, **MRR@8=`{gm_ded_off['mrr@8']}`**, Packed@3000=`{gem50['v2_rrf50_gemini_reranked_dedup_doc1_pdfpage_packed_3000']}` (delta vs RRF@24 Hit@8=`{p_gem_d['delta_v1_minus_v0']:+.4f}`, p={p_gem_d['mcnemar_p_value']}).",
                f"- Redbooks Provisional (`n={gem50['redbooks_provisional_n']}`): raw Hit@1=`{gm_rb['hit_rate@1']}`, Hit@8=`{gm_rb['hit_rate@8']}`, MRR@8=`{gm_rb['mrr@8']}` | dedup(doc_id,page) Hit@1=`{gm_ded_rb['hit_rate@1']}`, Hit@8=`{gm_ded_rb['hit_rate@8']}`, MRR@8=`{gm_ded_rb['mrr@8']}`.",
                f"- Uncached latency (`n={gem50['uncached_latency']['n_uncached']}`): p50=`{gem50['uncached_latency']['p50_ms']} ms`, p95=`{gem50['uncached_latency']['p95_ms']} ms` (500ms gate pass=`{gem50['uncached_latency']['passes_500ms_gate']}`, single-shot-50=`{gem50['single_shot_50_supported']}`, errors=`{gem50['errors']}`, circuit_tripped=`{gem50['circuit_tripped']}`).",
            ]
        )

    return "\n".join(lines) + "\n"


def _write_outputs(repo_root: Path, report: dict[str, Any]) -> None:
    out_json = repo_root / "reports" / "experiments" / "v2_phase6_addendum.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    tmp_j = out_json.with_suffix(".json.tmp")
    tmp_j.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp_j, out_json)

    out_md = repo_root / "reports" / "experiments" / "v2_phase6_addendum_report_current.md"
    tmp_m = out_md.with_suffix(".md.tmp")
    tmp_m.write_text(_render_addendum_markdown(report), encoding="utf-8")
    os.replace(tmp_m, out_md)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run V2 Phase 6 addendum analyses.")
    parser.add_argument("--stage", required=True, choices=["chunking_and_full", "gemini50", "all"])
    args = parser.parse_args(argv)
    repo_root = Path.cwd().resolve()

    v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    cfg_sha = config_sha256(v12_cfg.model_dump())
    eval_cfg = EvalConfig.model_validate(
        yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    )
    bge_tok = EmbeddingTokenizer(v12_cfg.embedding.model_name, max_input_tokens=512)
    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    v1024_emb = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=emb_cache)
    v2048_emb = OllamaVoyageEmbeddings(dimensions=2048, num_ctx=2048, batch_size=8, cache=emb_cache)
    v1024_uncached = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=None)
    sparse_emb = CachedBM25SparseEmbeddings(cache=emb_cache)
    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)

    out_json = repo_root / "reports" / "experiments" / "v2_phase6_addendum.json"
    frozen_before = _verify_frozen_collections(repo_root, client)
    report: dict[str, Any] = {}
    if out_json.is_file() and args.stage == "gemini50":
        report = json.loads(out_json.read_text(encoding="utf-8"))

    if args.stage in ("chunking_and_full", "all"):
        cc = run_chunking_comparisons(
            repo_root=repo_root,
            client=client,
            eval_cfg=eval_cfg,
            cfg_sha=cfg_sha,
            bge_tok=bge_tok,
            v1024_emb=v1024_emb,
            v2048_emb=v2048_emb,
            sparse_emb=sparse_emb,
        )
        v12_rec = reconcile_v12_baselines(
            repo_root=repo_root,
            client=client,
            eval_cfg=eval_cfg,
            emb_cache=emb_cache,
            bge_tok=bge_tok,
            sparse_emb=sparse_emb,
        )
        full_add = run_full_corpus_addendum(
            repo_root=repo_root,
            client=client,
            eval_cfg=eval_cfg,
            cfg_sha=cfg_sha,
            bge_tok=bge_tok,
            v1024_emb=v1024_emb,
            v1024_uncached=v1024_uncached,
            sparse_emb=sparse_emb,
            v12_reconcile=v12_rec,
        )
        frozen_after = _verify_frozen_collections(repo_root, client)
        report = {
            "report_version": "v2_phase6_addendum_v1",
            "generated_at": _utc_now(),
            "cost_usd": 0.0,
            "frozen_verified_before": frozen_before,
            "frozen_verified_after": frozen_after,
            "chunking_comparisons": cc,
            "v12_reconciliation": {
                k: v for k, v in v12_rec.items() if not k.endswith("_per_question")
            },
            "full_corpus_addendum": full_add,
            "gemini_decisions_depth50_over_v2": report.get("gemini_decisions_depth50_over_v2"),
            "system_after": _sys_ram_and_ollama_mib(),
        }
        _write_outputs(repo_root, report)

    if args.stage in ("gemini50", "all"):
        gem50 = run_gemini_depth50_over_v2(
            repo_root=repo_root,
            eval_cfg=eval_cfg,
            bge_tok=bge_tok,
        )
        report["generated_at"] = _utc_now()
        report["frozen_verified_after"] = _verify_frozen_collections(repo_root, client)
        report["gemini_decisions_depth50_over_v2"] = gem50
        report["system_after"] = _sys_ram_and_ollama_mib()
        _write_outputs(repo_root, report)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
