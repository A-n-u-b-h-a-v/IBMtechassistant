"""Phase 5.2, 5.3, 5.4: Official Voyage 1024d vs 2048d, corpus-specific chunking, and TechnicalBM25."""

from __future__ import annotations

import json
import os
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from langchain_core.documents import Document
from qdrant_client import QdrantClient, models

from techassist.chunking.chunker import (
    ChunkerSettings,
    ConfigurableChunker,
    EmbeddingTruncationError,
)
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.evaluation.baseline_stats import compute_paired_comparison
from techassist.evaluation.metrics import (
    aggregate_retrieval_metrics,
    evaluate_retrieval_for_question,
)
from techassist.evaluation.models import EvalConfig, EvalQuestion
from techassist.evaluation.run_baseline_v0_v1 import load_suite_questions
from techassist.experiments.v2_phase3_redbooks_experiments import (
    _index_experimental_collection,
    _load_cached_redbooks_pages,
)
from techassist.experiments.v2_phase5_structure_and_chunking import _load_cached_v12_docs
from techassist.indexing.embeddings import (
    CachedBM25SparseEmbeddings,
    CachedFastEmbedEmbeddings,
    SQLiteEmbeddingCache,
)
from techassist.indexing.ollama_embeddings import OllamaVoyageEmbeddings
from techassist.indexing.technical_bm25 import TechnicalBM25Index
from techassist.rag.pipeline import load_baseline_config


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _build_chunks(
    docs: list[Document],
    *,
    tokenizer: EmbeddingTokenizer,
    chunk_size: int,
    overlap: int,
) -> list[Document]:
    chunker = ConfigurableChunker(
        ChunkerSettings(
            strategy="boundary_aware",
            chunk_size_tokens=chunk_size,
            chunk_overlap_tokens=overlap,
            hard_max_tokens=512,
            preserve_boundaries=True,
            include_title_and_breadcrumbs=True,
        ),
        tokenizer,
    )
    chunks = chunker.chunk_documents(docs)
    # Enforce strict <= 448 BGE content-token ceiling
    for c in chunks:
        if tokenizer.count_content_tokens(c.page_content) > 448:
            pieces = tokenizer.split_by_exact_tokens(c.page_content, max_content_tokens=448, overlap_tokens=0)
            c.page_content = pieces[0]
    return chunks


def _eval_dense_and_sparse_arms(
    *,
    client: QdrantClient,
    collection_name: str,
    chunks: list[Document],
    questions: list[EvalQuestion],
    dense_embedder: Any,
    sparse_embedder: CachedBM25SparseEmbeddings,
    ks: list[int],
    is_page_level: bool = False,
) -> dict[str, Any]:
    """Evaluate dense+Qdrant/bm25 RRF, dense+TechnicalBM25 RRF, Qdrant/bm25 alone, and TechnicalBM25 alone."""
    tech_bm25 = TechnicalBM25Index(
        doc_ids=[str(c.metadata.get("doc_id") or "") for c in chunks],
        chunk_ids=[str(c.metadata.get("chunk_id") or i) for i, c in enumerate(chunks)],
        pages=[c.metadata.get("page") for c in chunks],
        texts=[c.page_content for c in chunks],
    )
    chunk_by_cid = {
        str(c.metadata.get("chunk_id") or i): (str(c.metadata.get("doc_id") or ""), c.metadata.get("page"))
        for i, c in enumerate(chunks)
    }

    answerable = [q for q in questions if not q.is_unanswerable]
    arms: dict[str, dict[str, dict[str, float]]] = {
        "dense_qdrant_bm25_rrf": {},
        "dense_tech_bm25_rrf": {},
        "qdrant_bm25_only": {},
        "tech_bm25_only": {},
    }

    for q in answerable:
        try:
            d_vec = dense_embedder.embed_query(q.question)
            d_pts = client.query_points(
                collection_name=collection_name, using="dense", query=d_vec, limit=24, with_payload=True, with_vectors=False
            ).points
        except EmbeddingTruncationError:
            d_pts = []
        s_vec = sparse_embedder.embed_query(q.question)
        s_pts = client.query_points(
            collection_name=collection_name,
            using="sparse",
            query=models.SparseVector(indices=s_vec.indices, values=s_vec.values),
            limit=24,
            with_payload=True,
            with_vectors=False,
        ).points

        def _cid(pt: Any) -> str:
            return str(((pt.payload or {}).get("metadata") or {}).get("chunk_id") or pt.id)

        d_sorted = sorted(d_pts, key=lambda p: (-float(p.score), _cid(p)))
        s_sorted = sorted(s_pts, key=lambda p: (-float(p.score), _cid(p)))
        t_hits = tech_bm25.search(q.question, top_k=24)

        def _rrf(list_a: list[str], list_b: list[str]) -> list[str]:
            sc: dict[str, float] = {}
            for r, c in enumerate(list_a, start=1):
                sc[c] = sc.get(c, 0.0) + (1.0 / (60 + r))
            for r, c in enumerate(list_b, start=1):
                sc[c] = sc.get(c, 0.0) + (1.0 / (60 + r))
            return sorted(sc.keys(), key=lambda c: (-sc[c], c))[:8]

        d_cids = [_cid(p) for p in d_sorted]
        s_cids = [_cid(p) for p in s_sorted]
        t_cids = [h.chunk_id for h in t_hits]

        rankings = {
            "dense_qdrant_bm25_rrf": _rrf(d_cids, s_cids),
            "dense_tech_bm25_rrf": _rrf(d_cids, t_cids),
            "qdrant_bm25_only": s_cids[:8],
            "tech_bm25_only": t_cids[:8],
        }
        for mode_key, ranked in rankings.items():
            items = [chunk_by_cid.get(c, ("unknown", None)) for c in ranked]
            doc_ids = [d for d, _ in items]
            pages = items if is_page_level else []
            arms[mode_key][q.question_id] = evaluate_retrieval_for_question(q, doc_ids, pages, ks)

    return {
        "tech_bm25_stats": tech_bm25.stats(),
        "modes": {
            m: {
                "summary": aggregate_retrieval_metrics(list(pq.values())),
                "per_question": pq,
            }
            for m, pq in arms.items()
        },
    }


def _select_techqa_bounded_pool_docs(
    repo_root: Path,
    client: QdrantClient,
    v12_techqa_coll: str,
    ans_qs: list[EvalQuestion],
    max_distractors: int = 1200,
) -> tuple[list[Document], dict[str, int]]:
    """Select all gold TechQA dev docs + up to 1,200 hard distractor docs from V1.2 top-24."""
    gold_docs: set[str] = set()
    for q in ans_qs:
        gold_docs.update(q.reference_doc_ids)

    bge_tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)

    distractors: list[str] = []
    seen_dist: set[str] = set()
    for q in ans_qs:
        try:
            d_vec = bge_emb.embed_query(q.question)
        except EmbeddingTruncationError:
            continue
        pts = client.query_points(
            collection_name=v12_techqa_coll, using="dense", query=d_vec, limit=12, with_payload=True, with_vectors=False
        ).points
        for pt in pts:
            did = str(((pt.payload or {}).get("metadata") or {}).get("doc_id") or "")
            if did and did not in gold_docs and did not in seen_dist:
                seen_dist.add(did)
                distractors.append(did)
                if len(distractors) >= max_distractors:
                    break
        if len(distractors) >= max_distractors:
            break

    keep_ids = gold_docs | set(distractors)
    all_units = _load_cached_v12_docs(repo_root, "nvidia_techqa_rag_eval_corpus")
    selected = [u for u in all_units if str(u.metadata.get("doc_id")) in keep_ids]
    return selected, {"gold_doc_ids": len(gold_docs), "hard_distractor_doc_ids": len(distractors), "total_pool_docs": len(keep_ids), "selected_units": len(selected)}


def run_phase5_official_and_bm25(repo_root: Path) -> dict[str, Any]:
    """Run Phase 5.2, 5.3, and 5.4 bounded retrieval comparisons ($0.00 paid inference)."""
    t0 = time.perf_counter()
    v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    v12_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    eval_cfg = EvalConfig.model_validate(
        yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    )
    ks = list(eval_cfg.execution.retrieval_ks)

    bge_tok = EmbeddingTokenizer(v12_cfg.embedding.model_name, max_input_tokens=512)
    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)
    sparse_emb = CachedBM25SparseEmbeddings(cache=emb_cache)
    v1024_emb = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=emb_cache)
    v2048_emb = OllamaVoyageEmbeddings(dimensions=2048, num_ctx=2048, batch_size=8, cache=emb_cache)
    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)

    # 1. watsonxDocsQA (FULL 1,144-doc corpus, official n=27 dev)
    wx_qs = load_suite_questions(eval_cfg.suites["watsonx_docs_qa_v1.1"], "dev", repo_root=repo_root)
    wx_units = _load_cached_v12_docs(repo_root, "ibm_watsonx_docs_qa_corpus")
    wx_v12_chunks = _build_chunks(wx_units, tokenizer=bge_tok, chunk_size=448, overlap=64)
    wx_v2_chunks = _build_chunks(wx_units, tokenizer=bge_tok, chunk_size=300, overlap=32)

    wx_results: dict[str, Any] = {}
    for arm_id, cname, chs, emb, dim in (
        ("wx_v12_bge384", "techassist_v2exp__watsonx__v12_bge384", wx_v12_chunks, bge_emb, 384),
        ("wx_v12_voyage1024", "techassist_v2exp__watsonx__v12_voyage1024", wx_v12_chunks, v1024_emb, 1024),
        ("wx_v12_voyage2048", "techassist_v2exp__watsonx__v12_voyage2048", wx_v12_chunks, v2048_emb, 2048),
    ):
        idx_st = _index_experimental_collection(
            client=client, collection_name=cname, chunks=chs, dense_embedder=emb, sparse_embedder=sparse_emb, dense_dim=dim
        )
        ev = _eval_dense_and_sparse_arms(
            client=client, collection_name=cname, chunks=chs, questions=wx_qs, dense_embedder=emb, sparse_embedder=sparse_emb, ks=ks
        )
        ev["indexing"] = idx_st
        wx_results[arm_id] = ev
        print(f"[{arm_id}] rrf={ev['modes']['dense_qdrant_bm25_rrf']['summary']['hit_rate@8']} tech_rrf={ev['modes']['dense_tech_bm25_rrf']['summary']['hit_rate@8']}", flush=True)

    # Pick winning Voyage dim on watsonx for v2 chunking test
    wx_1024_m = wx_results["wx_v12_voyage1024"]["modes"]["dense_qdrant_bm25_rrf"]["summary"]
    wx_2048_m = wx_results["wx_v12_voyage2048"]["modes"]["dense_qdrant_bm25_rrf"]["summary"]
    wx_best_dim = 1024 if (wx_1024_m["hit_rate@8"], wx_1024_m["mrr@8"], 1) >= (wx_2048_m["hit_rate@8"], wx_2048_m["mrr@8"], 0) else 2048
    wx_best_emb = v1024_emb if wx_best_dim == 1024 else v2048_emb

    idx_st = _index_experimental_collection(
        client=client,
        collection_name=f"techassist_v2exp__watsonx__v2chunk_v{wx_best_dim}",
        chunks=wx_v2_chunks,
        dense_embedder=wx_best_emb,
        sparse_embedder=sparse_emb,
        dense_dim=wx_best_dim,
    )
    ev = _eval_dense_and_sparse_arms(
        client=client,
        collection_name=f"techassist_v2exp__watsonx__v2chunk_v{wx_best_dim}",
        chunks=wx_v2_chunks,
        questions=wx_qs,
        dense_embedder=wx_best_emb,
        sparse_embedder=sparse_emb,
        ks=ks,
    )
    ev["indexing"] = idx_st
    wx_results[f"wx_v2chunk_voyage{wx_best_dim}"] = ev

    # 2. TechQA (BOUNDED dev-pool: 306 gold docs + 1,200 hard distractors, NOT full 28,481-doc corpus!)
    tq_qs = load_suite_questions(eval_cfg.suites["techqa_rag_eval_v1.1"], "dev", repo_root=repo_root)
    tq_ans = [q for q in tq_qs if not q.is_unanswerable]
    tq_units, tq_pool_meta = _select_techqa_bounded_pool_docs(
        repo_root,
        client,
        v12_reg["nvidia_techqa_rag_eval_corpus"]["collection_name"],
        tq_ans,
        max_distractors=1200,
    )
    tq_v12_chunks = _build_chunks(tq_units, tokenizer=bge_tok, chunk_size=448, overlap=64)
    tq_v2_chunks = _build_chunks(tq_units, tokenizer=bge_tok, chunk_size=300, overlap=32)

    tq_results: dict[str, Any] = {}
    for arm_id, cname, chs, emb, dim in (
        ("tq_pool_v12_bge384", "techassist_v2exp__techqa_pool__v12_bge384", tq_v12_chunks, bge_emb, 384),
        ("tq_pool_v12_voyage1024", "techassist_v2exp__techqa_pool__v12_voyage1024", tq_v12_chunks, v1024_emb, 1024),
        ("tq_pool_v12_voyage2048", "techassist_v2exp__techqa_pool__v12_voyage2048", tq_v12_chunks, v2048_emb, 2048),
    ):
        idx_st = _index_experimental_collection(
            client=client, collection_name=cname, chunks=chs, dense_embedder=emb, sparse_embedder=sparse_emb, dense_dim=dim
        )
        ev = _eval_dense_and_sparse_arms(
            client=client, collection_name=cname, chunks=chs, questions=tq_ans, dense_embedder=emb, sparse_embedder=sparse_emb, ks=ks
        )
        ev["indexing"] = idx_st
        tq_results[arm_id] = ev
        print(f"[{arm_id}] rrf={ev['modes']['dense_qdrant_bm25_rrf']['summary']['hit_rate@8']} tech_rrf={ev['modes']['dense_tech_bm25_rrf']['summary']['hit_rate@8']}", flush=True)

    tq_1024_m = tq_results["tq_pool_v12_voyage1024"]["modes"]["dense_qdrant_bm25_rrf"]["summary"]
    tq_2048_m = tq_results["tq_pool_v12_voyage2048"]["modes"]["dense_qdrant_bm25_rrf"]["summary"]
    tq_best_dim = 1024 if (tq_1024_m["hit_rate@8"], tq_1024_m["mrr@8"], 1) >= (tq_2048_m["hit_rate@8"], tq_2048_m["mrr@8"], 0) else 2048
    tq_best_emb = v1024_emb if tq_best_dim == 1024 else v2048_emb

    idx_st = _index_experimental_collection(
        client=client,
        collection_name=f"techassist_v2exp__techqa_pool__v2chunk_v{tq_best_dim}",
        chunks=tq_v2_chunks,
        dense_embedder=tq_best_emb,
        sparse_embedder=sparse_emb,
        dense_dim=tq_best_dim,
    )
    ev = _eval_dense_and_sparse_arms(
        client=client,
        collection_name=f"techassist_v2exp__techqa_pool__v2chunk_v{tq_best_dim}",
        chunks=tq_v2_chunks,
        questions=tq_ans,
        dense_embedder=tq_best_emb,
        sparse_embedder=sparse_emb,
        ks=ks,
    )
    ev["indexing"] = idx_st
    tq_results[f"tq_pool_v2chunk_voyage{tq_best_dim}"] = ev

    # 3. Redbooks TechnicalBM25 vs Qdrant/bm25 on existing arm4_v12_voyage2048 collection
    rb_qs = load_suite_questions(eval_cfg.suites["redbooks_eval_v1"], "dev", repo_root=repo_root)
    pages_by_doc = _load_cached_redbooks_pages(repo_root)
    rb_v12_chunks: list[Document] = []
    rb_chunker = ConfigurableChunker(
        ChunkerSettings.model_validate(v12_cfg.chunking.model_dump()),
        bge_tok,
    )
    for did in sorted(pages_by_doc):
        rb_v12_chunks.extend(rb_chunker.chunk_documents(pages_by_doc[did]))
    rb_bm25 = _eval_dense_and_sparse_arms(
        client=client,
        collection_name="techassist_v2exp__redbooks__arm4_v12_voyage2048",
        chunks=rb_v12_chunks,
        questions=rb_qs,
        dense_embedder=v2048_emb,
        sparse_embedder=sparse_emb,
        ks=ks,
        is_page_level=True,
    )

    # Paired comparisons: Voyage 1024 vs 2048 and TechnicalBM25 vs Qdrant/bm25
    paired = {
        "techqa_pool_voyage2048_vs_1024_hit8": compute_paired_comparison(
            {q: s["hit_rate@8"] for q, s in tq_results["tq_pool_v12_voyage1024"]["modes"]["dense_qdrant_bm25_rrf"]["per_question"].items()},
            {q: s["hit_rate@8"] for q, s in tq_results["tq_pool_v12_voyage2048"]["modes"]["dense_qdrant_bm25_rrf"]["per_question"].items()},
            binary_metric=True,
        ),
        "techqa_pool_voyage2048_vs_bge384_hit8": compute_paired_comparison(
            {q: s["hit_rate@8"] for q, s in tq_results["tq_pool_v12_bge384"]["modes"]["dense_qdrant_bm25_rrf"]["per_question"].items()},
            {q: s["hit_rate@8"] for q, s in tq_results["tq_pool_v12_voyage2048"]["modes"]["dense_qdrant_bm25_rrf"]["per_question"].items()},
            binary_metric=True,
        ),
        "techqa_pool_tech_bm25_vs_qdrant_bm25_rrf_hit8": compute_paired_comparison(
            {q: s["hit_rate@8"] for q, s in tq_results[f"tq_pool_v12_voyage{tq_best_dim}"]["modes"]["dense_qdrant_bm25_rrf"]["per_question"].items()},
            {q: s["hit_rate@8"] for q, s in tq_results[f"tq_pool_v12_voyage{tq_best_dim}"]["modes"]["dense_tech_bm25_rrf"]["per_question"].items()},
            binary_metric=True,
        ),
    }

    def _strip_pq(d: dict[str, Any]) -> dict[str, Any]:
        return {
            "indexing": d.get("indexing"),
            "tech_bm25_stats": d.get("tech_bm25_stats"),
            "modes": {m: mv["summary"] for m, mv in d["modes"].items()},
        }

    out = {
        "report_version": "v2_phase5_official_and_bm25_v1",
        "generated_at": _utc_now(),
        "wall_time_s": round(time.perf_counter() - t0, 2),
        "cost_usd": 0.0,
        "watsonx_full_corpus": {k: _strip_pq(v) for k, v in wx_results.items()},
        "techqa_bounded_dev_pool_meta": {
            "note": "Bounded dev-pool probe (306 gold docs + 1,200 hard distractors); NOT full 28,481-doc corpus.",
            **tq_pool_meta,
        },
        "techqa_bounded_dev_pool": {k: _strip_pq(v) for k, v in tq_results.items()},
        "redbooks_provisional_bm25_comparison": _strip_pq(rb_bm25),
        "paired_comparisons": paired,
    }
    out_json = repo_root / "reports" / "experiments" / "v2_phase5_official_and_bm25_v1.json"
    tmp = out_json.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out_json)
    return out


if __name__ == "__main__":
    res = run_phase5_official_and_bm25(Path.cwd().resolve())
    print(json.dumps({"wall_time_s": res["wall_time_s"], "paired": res["paired_comparisons"]}, indent=2))
