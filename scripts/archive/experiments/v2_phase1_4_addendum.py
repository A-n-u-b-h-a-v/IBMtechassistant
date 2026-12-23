"""Phases 1-4 Conditional Review Addendum: Ollama RSS, cache latency, identical-boundary prefix, 448-tok smaller children, PDF span check, and unanswerable analysis."""

from __future__ import annotations

import json
import os
import re
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pymupdf
import yaml
from langchain_core.documents import Document
from qdrant_client import QdrantClient, models

from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.chunking.typed_element_chunker import TypedElementChunker, load_redbooks_policies
from techassist.config import get_settings
from techassist.evaluation.baseline_stats import compute_paired_comparison
from techassist.evaluation.models import EvalConfig
from techassist.evaluation.run_baseline_v0_v1 import load_suite_questions
from techassist.experiments.v2_phase3_redbooks_experiments import (
    _evaluate_redbooks_arm,
    _index_experimental_collection,
    _load_cached_redbooks_pages,
)
from techassist.indexing.embeddings import (
    CachedBM25SparseEmbeddings,
    CachedFastEmbedEmbeddings,
    SQLiteEmbeddingCache,
)
from techassist.indexing.ollama_embeddings import OllamaVoyageEmbeddings
from techassist.rag.pipeline import load_baseline_config
from techassist.rag.prompts import config_sha256

_RE_CONTEXT_LINE = re.compile(r"^\[Context: [^\n]+\]\n?")


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _process_tree_ram_mib() -> dict[str, Any]:
    """Measure combined VmRSS of Python worker + all ollama processes + host MemAvailable/SwapUsed."""
    py_rss_kb = 0
    ollama_rss_kb = 0
    ollama_pids: list[int] = []
    my_pid = os.getpid()

    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        pid = int(entry.name)
        try:
            comm = (entry / "comm").read_text(encoding="utf-8", errors="ignore").strip().lower()
            cmdline = (entry / "cmdline").read_text(encoding="utf-8", errors="ignore").replace("\x00", " ").lower()
            status = (entry / "status").read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rss_kb = 0
        for line in status.splitlines():
            if line.startswith("VmRSS:"):
                parts = line.split()
                if len(parts) >= 2 and parts[1].isdigit():
                    rss_kb = int(parts[1])
                break
        if pid == my_pid:
            py_rss_kb = rss_kb
        elif "ollama" in comm or "ollama" in cmdline:
            ollama_rss_kb += rss_kb
            ollama_pids.append(pid)

    meminfo: dict[str, int] = {}
    for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        parts = line.split(":")
        if len(parts) == 2:
            val = parts[1].strip().split()[0]
            if val.isdigit():
                meminfo[parts[0]] = int(val)
    swap_used_mib = (meminfo.get("SwapTotal", 0) - meminfo.get("SwapFree", 0)) / 1024.0
    return {
        "python_rss_mib": round(py_rss_kb / 1024.0, 2),
        "ollama_rss_mib": round(ollama_rss_kb / 1024.0, 2),
        "ollama_process_count": len(ollama_pids),
        "combined_python_plus_ollama_rss_mib": round((py_rss_kb + ollama_rss_kb) / 1024.0, 2),
        "host_mem_available_mib": round(meminfo.get("MemAvailable", 0) / 1024.0, 1),
        "host_swap_used_mib": round(swap_used_mib, 1),
    }


def _verify_spans_against_pymupdf(repo_root: Path, span_judgments: dict[str, Any]) -> dict[str, Any]:
    """Verify all 33 Redbooks source-span anchors directly against PyMuPDF-rendered PDF pages."""
    pdf_docs: dict[str, pymupdf.Document] = {}
    for p in sorted(repo_root.glob("*.pdf")):
        pdf_docs[p.name] = pymupdf.open(p)

    matched_qs = 0
    total_anchors = 0
    matched_anchors = 0
    discrepancies: list[dict[str, Any]] = []

    for qid, sj in span_judgments.items():
        pages = sj.get("pages") or []
        anchors = [str(a).lower() for a in sj.get("required_anchors", [])]
        rendered_texts: list[str] = []
        for doc_id, page_no in pages:
            doc = pdf_docs.get(doc_id)
            if doc is not None and 1 <= int(page_no) <= len(doc):
                rendered_texts.append(doc[int(page_no) - 1].get_text("text"))
        combined = " ".join(" ".join(rendered_texts).lower().split())
        q_missing = [a for a in anchors if a not in combined]
        total_anchors += len(anchors)
        matched_anchors += len(anchors) - len(q_missing)
        if not q_missing and anchors:
            matched_qs += 1
        else:
            discrepancies.append({"question_id": qid, "missing_in_pymupdf": q_missing, "pages": pages})

    for doc in pdf_docs.values():
        doc.close()

    return {
        "questions_checked": len(span_judgments),
        "questions_all_anchors_verified_pymupdf": matched_qs,
        "total_anchors": total_anchors,
        "matched_anchors_pymupdf": matched_anchors,
        "anchor_match_rate": round(matched_anchors / max(total_anchors, 1), 4),
        "discrepancies": discrepancies,
    }


def _score_unanswerable_vs_answerable(
    *,
    client: QdrantClient,
    collection_name: str,
    questions: list[Any],
    dense_embedder: Any,
    sparse_embedder: CachedBM25SparseEmbeddings,
) -> dict[str, Any]:
    """Compare raw dense cosine + fused RRF top-1/top-3 scores on answerables (33) vs unanswerables (7)."""
    ans_dense_top1: list[float] = []
    unans_dense_top1: list[float] = []
    ans_rrf_top1: list[float] = []
    unans_rrf_top1: list[float] = []
    unans_details: list[dict[str, Any]] = []

    for q in questions:
        d_vec = dense_embedder.embed_query(q.question)
        s_vec = sparse_embedder.embed_query(q.question)
        d_pts = client.query_points(
            collection_name=collection_name, using="dense", query=d_vec, limit=24, with_payload=True, with_vectors=False
        ).points
        s_pts = client.query_points(
            collection_name=collection_name,
            using="sparse",
            query=models.SparseVector(indices=s_vec.indices, values=s_vec.values),
            limit=24,
            with_payload=False,
            with_vectors=False,
        ).points
        d_top1 = float(d_pts[0].score) if d_pts else 0.0
        scores: dict[str, float] = {}
        for r, pt in enumerate(d_pts, start=1):
            scores[str(pt.id)] = scores.get(str(pt.id), 0.0) + (1.0 / (60 + r))
        for r, pt in enumerate(s_pts, start=1):
            scores[str(pt.id)] = scores.get(str(pt.id), 0.0) + (1.0 / (60 + r))
        rrf_top1 = max(scores.values()) if scores else 0.0

        if q.is_unanswerable:
            unans_dense_top1.append(d_top1)
            unans_rrf_top1.append(rrf_top1)
            top_meta = (d_pts[0].payload or {}).get("metadata", {}) if d_pts else {}
            unans_details.append(
                {
                    "question_id": q.question_id,
                    "dense_top1": round(d_top1, 4),
                    "rrf_top1": round(rrf_top1, 5),
                    "top1_doc_id": top_meta.get("doc_id"),
                    "top1_page": top_meta.get("page"),
                }
            )
        else:
            ans_dense_top1.append(d_top1)
            ans_rrf_top1.append(rrf_top1)

    # Pairwise ROC-AUC for dense_top1 separating answerable vs unanswerable
    auc_pairs = 0
    auc_wins = 0.0
    for a in ans_dense_top1:
        for u in unans_dense_top1:
            auc_pairs += 1
            if a > u:
                auc_wins += 1.0
            elif a == u:
                auc_wins += 0.5
    return {
        "answerable_n": len(ans_dense_top1),
        "unanswerable_n": len(unans_dense_top1),
        "answerable_dense_top1_mean": round(statistics.mean(ans_dense_top1), 4),
        "unanswerable_dense_top1_mean": round(statistics.mean(unans_dense_top1), 4),
        "dense_top1_mean_margin": round(statistics.mean(ans_dense_top1) - statistics.mean(unans_dense_top1), 4),
        "dense_top1_auroc": round(auc_wins / max(auc_pairs, 1), 4),
        "answerable_rrf_top1_mean": round(statistics.mean(ans_rrf_top1), 5),
        "unanswerable_rrf_top1_mean": round(statistics.mean(unans_rrf_top1), 5),
        "unanswerable_cases": unans_details,
    }


def run_addendum(repo_root: Path) -> dict[str, Any]:
    """Run all 7 Phases 1-4 conditional review verifications."""
    v12_cfg = load_baseline_config(repo_root / "configs" / "v1.2_fixed.yaml")
    cfg_sha = config_sha256(v12_cfg.model_dump())
    eval_cfg = EvalConfig.model_validate(
        yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    )
    questions = load_suite_questions(eval_cfg.suites["redbooks_eval_v1"], "dev", repo_root=repo_root)
    ans_qs = [q for q in questions if not q.is_unanswerable]
    span_judgments = yaml.safe_load(
        (repo_root / "configs" / "benchmarks" / "redbooks_dev_evidence_spans.v1.yaml").read_text(
            encoding="utf-8"
        )
    )["questions"]

    bge_tok = EmbeddingTokenizer(v12_cfg.embedding.model_name, max_input_tokens=512)
    emb_cache = SQLiteEmbeddingCache(repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
    bge_emb = CachedFastEmbedEmbeddings(cache=emb_cache, tokenizer=bge_tok)
    sparse_emb = CachedBM25SparseEmbeddings(cache=emb_cache)
    v1024_emb = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8, cache=emb_cache)
    v2048_emb = OllamaVoyageEmbeddings(dimensions=2048, num_ctx=2048, batch_size=8, cache=emb_cache)
    client = QdrantClient(url=get_settings().qdrant_url, timeout=60.0, check_compatibility=False)

    # 1. Combined process-tree RAM including Ollama
    ram_before = _process_tree_ram_mib()
    v2048_uncached = OllamaVoyageEmbeddings(dimensions=2048, num_ctx=2048, batch_size=8, cache=None)
    _ = v2048_uncached.embed_documents([q.question for q in ans_qs[:16]])
    ram_during_v2048 = _process_tree_ram_mib()

    # 2. Latency reconciliation: explicitly uncached vs cached query latency (n=33 Redbooks queries)
    latency_reconciliation: dict[str, Any] = {}
    for name, uncached_emb, cached_emb in (
        ("bge_small_384d", CachedFastEmbedEmbeddings(cache=None, tokenizer=bge_tok), bge_emb),
        ("voyage_4_nano_1024d", OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, cache=None), v1024_emb),
        ("voyage_4_nano_2048d", v2048_uncached, v2048_emb),
    ):
        _ = uncached_emb.embed_query(ans_qs[0].question)
        u_lats: list[float] = []
        for q in ans_qs:
            t0 = time.perf_counter()
            _ = uncached_emb.embed_query(q.question)
            u_lats.append((time.perf_counter() - t0) * 1000.0)
        _ = cached_emb.embed_query(ans_qs[0].question)
        c_lats: list[float] = []
        for q in ans_qs:
            t0 = time.perf_counter()
            _ = cached_emb.embed_query(q.question)
            c_lats.append((time.perf_counter() - t0) * 1000.0)
        u_lats.sort()
        c_lats.sort()
        p95_i = min(len(u_lats) - 1, max(0, int(0.95 * (len(u_lats) - 1))))
        latency_reconciliation[name] = {
            "uncached_p50_ms": round(statistics.median(u_lats), 2),
            "uncached_p95_ms": round(u_lats[p95_i], 2),
            "cached_p50_ms": round(statistics.median(c_lats), 2),
            "cached_p95_ms": round(c_lats[p95_i], 2),
        }

    # 3 & 4. Identical-boundary prefix ablation + 448-tok smaller typed children
    pages_by_doc = _load_cached_redbooks_pages(repo_root)
    policies = load_redbooks_policies(repo_root / "configs" / "experiments" / "redbooks_chunking_policies.v2.yaml")

    # Enforce 448-token ceiling on V2 typed chunks
    v2_chunker_448 = TypedElementChunker(policies, bge_tok, include_contextual_prefix=True)
    v2_448_chunks: list[Document] = []
    v2_small_chunks: list[Document] = []
    for doc_id in sorted(pages_by_doc):
        c_448, _ = v2_chunker_448.chunk_pdf_pages(doc_id=doc_id, page_docs=pages_by_doc[doc_id])
        v2_448_chunks.extend(c_448)
        c_sm, _ = v2_chunker_448.chunk_pdf_pages(
            doc_id=doc_id, page_docs=pages_by_doc[doc_id], target_range_override=(200, 280)
        )
        v2_small_chunks.extend(c_sm)

    max_tok_448 = max(bge_tok.count_content_tokens(c.page_content) for c in v2_448_chunks)
    max_tok_small = max(bge_tok.count_content_tokens(c.page_content) for c in v2_small_chunks)
    assert max_tok_448 <= 448
    assert max_tok_small <= 448

    # Strip ONLY [Context: ...] from exact v2_448_chunks -> identical child boundaries!
    v2_noprefix_samebounds: list[Document] = []
    for c in v2_448_chunks:
        stripped_text = _RE_CONTEXT_LINE.sub("", c.page_content, count=1).strip()
        v2_noprefix_samebounds.append(
            Document(
                page_content=stripped_text,
                metadata={**c.metadata, "chunk_id": f"{c.metadata['chunk_id']}::noprefix"},
            )
        )

    arms_addendum: dict[str, Any] = {}
    for arm_id, cname, chunks in (
        ("arm5_v2chunk_448_voyage2048", "techassist_v2exp__redbooks__arm5_448_v2048", v2_448_chunks),
        (
            "ablation_noprefix_same_bounds_v2048",
            "techassist_v2exp__redbooks__ablation_noprefix_samebounds_v2048",
            v2_noprefix_samebounds,
        ),
        ("arm6_v2small_200_280_voyage2048", "techassist_v2exp__redbooks__arm6_v2small_v2048", v2_small_chunks),
    ):
        idx_st = _index_experimental_collection(
            client=client,
            collection_name=cname,
            chunks=chunks,
            dense_embedder=v2048_emb,
            sparse_embedder=sparse_emb,
            dense_dim=2048,
        )
        mmap = {str(c.metadata["chunk_id"]): c.metadata for c in chunks}
        ev = _evaluate_redbooks_arm(
            arm_id=arm_id,
            client=client,
            collection_name=cname,
            questions=questions,
            span_judgments=span_judgments,
            dense_embedder=v2048_emb,
            sparse_embedder=sparse_emb,
            bge_tokenizer=bge_tok,
            v12_cfg=v12_cfg,
            cfg_sha=cfg_sha,
            chunk_meta_by_id=mmap,
        )
        ev["indexing"] = idx_st
        ev["max_bge_content_tokens"] = max(bge_tok.count_content_tokens(c.page_content) for c in chunks)
        ev["avg_bge_content_tokens"] = round(
            statistics.mean(bge_tok.count_content_tokens(c.page_content) for c in chunks), 1
        )
        arms_addendum[arm_id] = ev
        print(
            f"[{arm_id}] chunks={len(chunks)} max_tok={ev['max_bge_content_tokens']} "
            f"Hit@1={ev['metrics']['hit_rate@1']} Hit@8={ev['metrics']['hit_rate@8']} "
            f"P@8={ev['metrics']['precision@8']} SpanComplete={ev['span_complete_in_packed_context_rate']}",
            flush=True,
        )

    # Paired comparison of prefix vs no-prefix on identical child boundaries
    p_with = arms_addendum["arm5_v2chunk_448_voyage2048"]["per_question_metrics"]
    p_without = arms_addendum["ablation_noprefix_same_bounds_v2048"]["per_question_metrics"]
    prefix_paired_delta = {
        m: compute_paired_comparison(
            {q: sc[m] for q, sc in p_without.items()},
            {q: sc[m] for q, sc in p_with.items()},
            binary_metric=(m in {"hit_rate@1", "hit_rate@8"}),
        )
        for m in ("hit_rate@1", "hit_rate@8", "mrr@8")
    }

    # 5. PyMuPDF rendered PDF verification of source-span judgments
    pymupdf_span_check = _verify_spans_against_pymupdf(repo_root, span_judgments)

    # 6. 7 Unanswerable Redbooks dev questions (misleading-evidence analysis)
    unanswerable_analysis = {
        "arm1_v12_bge384": _score_unanswerable_vs_answerable(
            client=client,
            collection_name="techassist_v2exp__redbooks__arm1_v12_bge384",
            questions=questions,
            dense_embedder=bge_emb,
            sparse_embedder=sparse_emb,
        ),
        "arm3_v12_voyage1024": _score_unanswerable_vs_answerable(
            client=client,
            collection_name="techassist_v2exp__redbooks__arm3_v12_voyage1024",
            questions=questions,
            dense_embedder=v1024_emb,
            sparse_embedder=sparse_emb,
        ),
        "arm4_v12_voyage2048": _score_unanswerable_vs_answerable(
            client=client,
            collection_name="techassist_v2exp__redbooks__arm4_v12_voyage2048",
            questions=questions,
            dense_embedder=v2048_emb,
            sparse_embedder=sparse_emb,
        ),
        "arm6_v2small_200_280_voyage2048": _score_unanswerable_vs_answerable(
            client=client,
            collection_name="techassist_v2exp__redbooks__arm6_v2small_v2048",
            questions=questions,
            dense_embedder=v2048_emb,
            sparse_embedder=sparse_emb,
        ),
    }

    report = {
        "report_version": "v2_phases1_4_addendum_v1",
        "generated_at": _utc_now(),
        "evidence_status": "exploratory_provisional_not_promoted",
        "cost_usd": 0.0,
        "process_tree_ram": {"before": ram_before, "during_voyage_2048d": ram_during_v2048},
        "latency_reconciliation": latency_reconciliation,
        "arms": {k: {kk: vv for kk, vv in v.items() if kk != "per_question_metrics"} for k, v in arms_addendum.items()},
        "identical_boundary_prefix_paired_delta_with_minus_without": prefix_paired_delta,
        "pymupdf_span_verification": pymupdf_span_check,
        "unanswerable_misleading_evidence_analysis": unanswerable_analysis,
    }

    out_json = repo_root / "reports" / "experiments" / "v2_phases1_4_addendum.json"
    tmp = out_json.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out_json)

    lines = [
        "# V2 Phases 1–4 Conditional Review Addendum",
        "",
        f"- Generated: `{report['generated_at']}` | Status: `{report['evidence_status']}` | Cost: `$0.00`",
        f"- Combined Process-Tree RAM (Python + Ollama): before=`{ram_before['combined_python_plus_ollama_rss_mib']} MiB` (Ollama `{ram_before['ollama_rss_mib']} MiB`), during Voyage 2048d=`{ram_during_v2048['combined_python_plus_ollama_rss_mib']} MiB` (Ollama `{ram_during_v2048['ollama_rss_mib']} MiB`, `host_mem_available={ram_during_v2048['host_mem_available_mib']} MiB`, `swap_used={ram_during_v2048['host_swap_used_mib']} MiB`)",
        f"- PyMuPDF Rendered-PDF Span Verification: `{pymupdf_span_check['questions_all_anchors_verified_pymupdf']}/{pymupdf_span_check['questions_checked']}` questions 100% verified (`{pymupdf_span_check['matched_anchors_pymupdf']}/{pymupdf_span_check['total_anchors']}` anchors, rate=`{pymupdf_span_check['anchor_match_rate']}`)",
        "",
        "## Latency Reconciliation (Uncached vs SQLite-Cached Query Embedding, n=33)",
        "",
        "| Embedder | Uncached p50 / p95 (ms) | Cached p50 / p95 (ms) |",
        "|---|---|---|",
    ]
    for k, lr in latency_reconciliation.items():
        lines.append(
            f"| `{k}` | {lr['uncached_p50_ms']} / {lr['uncached_p95_ms']} | {lr['cached_p50_ms']} / {lr['cached_p95_ms']} |"
        )
    lines.extend(
        [
            "",
            "## Identical-Boundary Prefix Ablation & 448-Token Smaller Typed Children (Voyage 2048d)",
            "",
            "| Arm | Chunks | Avg / Max Tok | Hit@1 | Hit@8 | MRR@8 | P@8 | Span Complete |",
            "|---|---:|---|---:|---:|---:|---:|---:|",
        ]
    )
    for k, r in report["arms"].items():
        m = r["metrics"]
        lines.append(
            f"| `{k}` | {r['indexing']['points_count']} | {r['avg_bge_content_tokens']} / {r['max_bge_content_tokens']} | "
            f"{m['hit_rate@1']} | {m['hit_rate@8']} | {m['mrr@8']} | {m['precision@8']} | {r['span_complete_in_packed_context_rate']} |"
        )
    lines.extend(
        [
            "",
            "## Unanswerable Redbooks Dev Questions (n=7 vs 33 Answerable)",
            "",
            "| Arm | Ans Dense Top1 | Unans Dense Top1 | Margin | Dense AUROC |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for k, ua in unanswerable_analysis.items():
        lines.append(
            f"| `{k}` | {ua['answerable_dense_top1_mean']} | {ua['unanswerable_dense_top1_mean']} | {ua['dense_top1_mean_margin']} | {ua['dense_top1_auroc']} |"
        )

    out_md = repo_root / "reports" / "experiments" / "v2_phases1_4_addendum_report_current.md"
    tmp_md = out_md.with_suffix(".md.tmp")
    tmp_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp_md, out_md)
    return report


if __name__ == "__main__":
    rep = run_addendum(Path.cwd().resolve())
    print(json.dumps({"ram": rep["process_tree_ram"], "latency": rep["latency_reconciliation"], "pymupdf": rep["pymupdf_span_verification"]}, indent=2))
