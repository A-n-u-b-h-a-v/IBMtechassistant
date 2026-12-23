"""Phase 1: Local embedding feasibility & throughput benchmark (BGE-small 384d vs Voyage 4 Nano 1024d/2048d)."""

from __future__ import annotations

import json
import os
import random
import resource
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from qdrant_client import QdrantClient

from techassist.chunking.chunker import EmbeddingTruncationError
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.evaluation.run_baseline_v0_v1 import ALL_SUITES, load_suite_questions
from techassist.indexing.embeddings import CachedFastEmbedEmbeddings
from techassist.indexing.ollama_embeddings import (
    VOYAGE_DOC_PREFIX,
    OllamaVoyageEmbeddings,
    apply_voyage_prefix,
    verify_l2_normalized,
)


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
    mem_avail = info.get("MemAvailable", 0) / 1024.0
    swap_total = info.get("SwapTotal", 0) / 1024.0
    swap_free = info.get("SwapFree", 0) / 1024.0
    return {
        "mem_available_mib": round(mem_avail, 1),
        "swap_used_mib": round(swap_total - swap_free, 1),
    }


def _sample_cross_corpus_chunks(
    repo_root: Path,
    *,
    seed: int = 42,
) -> list[dict[str, str]]:
    """Sample 1,000 representative chunks across all 3 v1.2 collections (500 TechQA, 250 watsonx, 250 Redbooks)."""
    reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    client = QdrantClient(url=get_settings().qdrant_url, timeout=30.0, check_compatibility=False)
    quotas = [
        ("nvidia_techqa_rag_eval_corpus", 500),
        ("ibm_watsonx_docs_qa_corpus", 250),
        ("ibm_redbooks_pdfs", 250),
    ]
    rng = random.Random(seed)
    sampled: list[dict[str, str]] = []
    for corpus_id, target_n in quotas:
        cname = reg[corpus_id]["collection_name"]
        pool: list[dict[str, str]] = []
        offset = None
        while len(pool) < target_n * 4:
            pts, offset = client.scroll(
                collection_name=cname,
                limit=250,
                offset=offset,
                with_payload=True,
                with_vectors=False,
            )
            for pt in pts:
                payload = pt.payload or {}
                txt = str(payload.get("page_content") or "").strip()
                meta = payload.get("metadata") or {}
                if txt:
                    pool.append(
                        {
                            "corpus_id": corpus_id,
                            "chunk_id": str(meta.get("chunk_id") or pt.id),
                            "text": txt,
                        }
                    )
            if offset is None:
                break
        rng.shuffle(pool)
        sampled.extend(pool[:target_n])
    return sampled


def _benchmark_embedder_batch(
    embedder: Any,
    texts: list[str],
    *,
    is_voyage: bool = False,
) -> dict[str, Any]:
    mem_before = _mem_snapshot_mib()
    t0 = time.perf_counter()
    vecs = embedder.embed_documents(texts)
    elapsed = max(time.perf_counter() - t0, 1e-6)
    mem_after = _mem_snapshot_mib()
    norms = [verify_l2_normalized(v) for v in vecs[:20]]
    return {
        "n_chunks": len(texts),
        "batch_size": embedder.batch_size,
        "dimensions": len(vecs[0]) if vecs else 0,
        "wall_time_s": round(elapsed, 3),
        "chunks_per_sec": round(len(texts) / elapsed, 2),
        "sample_norm_min": round(min(norms), 6) if norms else None,
        "sample_norm_max": round(max(norms), 6) if norms else None,
        "peak_rss_mib": _peak_rss_mib(),
        "mem_available_after_mib": mem_after["mem_available_mib"],
        "swap_delta_mib": round(mem_after["swap_used_mib"] - mem_before["swap_used_mib"], 1),
        "total_prompt_eval_count": getattr(embedder, "total_prompt_eval_count", None) if is_voyage else None,
    }


def _benchmark_query_latency(embedder: Any, queries: list[str]) -> dict[str, Any]:
    lats: list[float] = []
    # Warmup 1 query
    _ = embedder.embed_query(queries[0])
    for q in queries:
        t0 = time.perf_counter()
        _ = embedder.embed_query(q)
        lats.append((time.perf_counter() - t0) * 1000.0)
    lats.sort()
    p95_idx = min(len(lats) - 1, max(0, int(0.95 * (len(lats) - 1))))
    return {
        "n_queries": len(queries),
        "p50_ms": round(statistics.median(lats), 2),
        "p95_ms": round(lats[p95_idx], 2),
        "mean_ms": round(statistics.mean(lats), 2),
    }


def run_phase1_feasibility(repo_root: Path) -> dict[str, Any]:
    """Run full Phase 1 local embedding feasibility benchmark and write durable reports."""
    chunks = _sample_cross_corpus_chunks(repo_root, seed=42)
    texts = [c["text"] for c in chunks]
    sweep_texts = texts[:200]

    # Sample 50 dev queries across suites
    eval_cfg = yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))
    from techassist.evaluation.models import EvalConfig

    ecfg = EvalConfig.model_validate(eval_cfg)
    queries: list[str] = []
    for sid in ALL_SUITES:
        qs = load_suite_questions(ecfg.suites[sid], "dev", repo_root=repo_root)
        queries.extend(q.question for q in qs[:17])
    queries = queries[:50]

    # 1. Verify installation, normalization, prefix idempotency, reproducibility, no-truncation
    probe_v1024 = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=8)
    probe_v2048 = OllamaVoyageEmbeddings(dimensions=2048, num_ctx=2048, batch_size=8)

    q_sample = "How do I configure WebSphere JDBC connection pools?"
    vec_a = probe_v1024.embed_query(q_sample)
    vec_b = probe_v1024.embed_query(q_sample)
    repro_diff = max(abs(a - b) for a, b in zip(vec_a, vec_b, strict=True))

    # Idempotent prefix check
    prefixed_once = apply_voyage_prefix(q_sample, "doc")
    prefixed_twice = apply_voyage_prefix(prefixed_once, "doc")
    prefix_idempotent = (prefixed_once == prefixed_twice) and prefixed_once.startswith(VOYAGE_DOC_PREFIX)

    # Non-silent truncation check (>2048 tokens must raise EmbeddingTruncationError)
    oversized = "buffer pool tuning configuration " * 700
    truncation_blocked = False
    try:
        probe_v1024.embed_documents([oversized])
    except EmbeddingTruncationError:
        truncation_blocked = True

    # Token length comparison: BGE tokenizer vs Ollama voyage-4-nano prompt_eval_count (on 100 chunks)
    bge_tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
    bge_tok_lens = [bge_tok.count_total_tokens(t) for t in texts]
    voyage_tok_counts: list[int] = []
    for t in texts[:100]:
        _, pec = probe_v1024._call_ollama_embed([apply_voyage_prefix(t, "doc")])
        if pec is not None:
            voyage_tok_counts.append(pec)

    verification = {
        "voyage_model": "voyage-4-nano",
        "quantization": "Q8_0 (Ollama local)",
        "num_ctx": 2048,
        "dims_1024_verified": len(vec_a) == 1024,
        "dims_2048_verified": len(probe_v2048.embed_query(q_sample)) == 2048,
        "l2_norm_1024": round(verify_l2_normalized(vec_a), 6),
        "reproducibility_max_abs_diff": repro_diff,
        "prefix_idempotent_single_application": prefix_idempotent,
        "silent_truncation_disabled_error_raised": truncation_blocked,
        "bge_total_tokens_max": max(bge_tok_lens),
        "bge_total_tokens_mean": round(statistics.mean(bge_tok_lens), 1),
        "voyage_prompt_eval_count_sample100_max": max(voyage_tok_counts) if voyage_tok_counts else None,
        "voyage_prompt_eval_count_sample100_mean": (
            round(statistics.mean(voyage_tok_counts), 1) if voyage_tok_counts else None
        ),
    }

    # 2. Batch size sweep (1, 4, 8, 16) on 200 cross-corpus chunks (uncached)
    batch_sweep: dict[str, list[dict[str, Any]]] = {
        "bge_small_384d": [],
        "voyage_4_nano_1024d": [],
        "voyage_4_nano_2048d": [],
    }
    for bs in (1, 4, 8, 16):
        bge = CachedFastEmbedEmbeddings(batch_size=bs, threads=6, sort_by_length=True, cache=None)
        batch_sweep["bge_small_384d"].append(_benchmark_embedder_batch(bge, sweep_texts))

        v1024 = OllamaVoyageEmbeddings(dimensions=1024, num_ctx=2048, batch_size=bs, cache=None)
        batch_sweep["voyage_4_nano_1024d"].append(_benchmark_embedder_batch(v1024, sweep_texts, is_voyage=True))

        v2048 = OllamaVoyageEmbeddings(dimensions=2048, num_ctx=2048, batch_size=bs, cache=None)
        batch_sweep["voyage_4_nano_2048d"].append(_benchmark_embedder_batch(v2048, sweep_texts, is_voyage=True))

    # Pick fastest batch size per model for full 1,000-chunk benchmark
    best_bs = {
        k: max(rows, key=lambda r: r["chunks_per_sec"])["batch_size"]
        for k, rows in batch_sweep.items()
    }

    full_1000: dict[str, Any] = {}
    corpus_counts = {"watsonx": 5968, "redbooks": 6383, "techqa": 145159}

    bge_full = CachedFastEmbedEmbeddings(
        batch_size=best_bs["bge_small_384d"], threads=6, sort_by_length=True, cache=None
    )
    bge_1k = _benchmark_embedder_batch(bge_full, texts)
    bge_1k["query_latency"] = _benchmark_query_latency(bge_full, queries)
    bge_1k["projected_indexing_min"] = {
        c: round((n / bge_1k["chunks_per_sec"]) / 60.0, 2) for c, n in corpus_counts.items()
    }
    full_1000["bge_small_384d"] = bge_1k

    for key, dims in (("voyage_4_nano_1024d", 1024), ("voyage_4_nano_2048d", 2048)):
        v_full = OllamaVoyageEmbeddings(
            dimensions=dims, num_ctx=2048, batch_size=best_bs[key], cache=None
        )
        res_1k = _benchmark_embedder_batch(v_full, texts, is_voyage=True)
        res_1k["query_latency"] = _benchmark_query_latency(v_full, queries)
        res_1k["projected_indexing_min"] = {
            c: round((n / res_1k["chunks_per_sec"]) / 60.0, 2) for c, n in corpus_counts.items()
        }
        full_1000[key] = res_1k

    report = {
        "report_version": "v2_phase1_embedding_feasibility",
        "generated_at": _utc_now(),
        "cost_usd": 0.0,
        "sample_composition": {
            "total_chunks": len(texts),
            "nvidia_techqa_rag_eval_corpus": sum(1 for c in chunks if c["corpus_id"] == "nvidia_techqa_rag_eval_corpus"),
            "ibm_watsonx_docs_qa_corpus": sum(1 for c in chunks if c["corpus_id"] == "ibm_watsonx_docs_qa_corpus"),
            "ibm_redbooks_pdfs": sum(1 for c in chunks if c["corpus_id"] == "ibm_redbooks_pdfs"),
        },
        "verification": verification,
        "batch_size_sweep_200": batch_sweep,
        "selected_batch_sizes": best_bs,
        "full_1000_benchmark": full_1000,
    }

    out_json = repo_root / "reports" / "experiments" / "v2_phase1_embedding_feasibility.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_json.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out_json)

    lines = [
        "# V2 Phase 1: Local Embedding Feasibility (`BGE-small 384d` vs `Voyage 4 Nano 1024d/2048d`)",
        "",
        f"- Generated: `{report['generated_at']}` | Paid cost: `$0.00`",
        "- Sample: `1,000` chunks (`500` TechQA, `250` watsonx, `250` Redbooks) + `50` dev queries",
        f"- Verification: dims 1024/2048=`{verification['dims_1024_verified']}/{verification['dims_2048_verified']}`, L2 norm=`{verification['l2_norm_1024']}`, repro max diff=`{verification['reproducibility_max_abs_diff']}`, single-prefix idempotent=`{verification['prefix_idempotent_single_application']}`, silent truncation blocked=`{verification['silent_truncation_disabled_error_raised']}`",
        f"- Token counts: BGE max=`{verification['bge_total_tokens_max']}` (mean `{verification['bge_total_tokens_mean']}`); Voyage `prompt_eval_count` (n=100) max=`{verification['voyage_prompt_eval_count_sample100_max']}` (mean `{verification['voyage_prompt_eval_count_sample100_mean']}`) vs `num_ctx=2048`",
        "",
        "## Full 1,000-Chunk Benchmark (Best Batch Size per Model)",
        "",
        "| Model | Batch | Dim | Throughput (chunks/s) | Wall (s) | Query p50/p95 (ms) | Peak RSS (MiB) | Projected watsonx / Redbooks / TechQA (min) |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for k in ("bge_small_384d", "voyage_4_nano_1024d", "voyage_4_nano_2048d"):
        r = full_1000[k]
        ql = r["query_latency"]
        pr = r["projected_indexing_min"]
        lines.append(
            f"| `{k}` | {r['batch_size']} | {r['dimensions']} | {r['chunks_per_sec']} | {r['wall_time_s']} | "
            f"{ql['p50_ms']} / {ql['p95_ms']} | {r['peak_rss_mib']} | "
            f"{pr['watsonx']} / {pr['redbooks']} / {pr['techqa']} |"
        )
    lines.extend(["", "## Batch Size Sweep (200 Chunks)", "", "| Model | Batch 1 (c/s) | Batch 4 (c/s) | Batch 8 (c/s) | Batch 16 (c/s) |", "|---|---:|---:|---:|---:|"])
    for k in ("bge_small_384d", "voyage_4_nano_1024d", "voyage_4_nano_2048d"):
        by_bs = {row["batch_size"]: row["chunks_per_sec"] for row in batch_sweep[k]}
        lines.append(f"| `{k}` | {by_bs.get(1)} | {by_bs.get(4)} | {by_bs.get(8)} | {by_bs.get(16)} |")

    out_md = repo_root / "reports" / "experiments" / "v2_phase1_embedding_feasibility_report_current.md"
    tmp_md = out_md.with_suffix(".md.tmp")
    tmp_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp_md, out_md)
    return report


if __name__ == "__main__":
    rep = run_phase1_feasibility(Path.cwd().resolve())
    print(json.dumps({"verification": rep["verification"], "full_1000_benchmark": rep["full_1000_benchmark"]}, indent=2))
