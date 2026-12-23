"""Bounded real-corpus V0/V1 chunking, indexing, retrieval, and E2E LCEL verification runner."""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from qdrant_client import QdrantClient

from techassist.config import get_settings
from techassist.ingestion.pipeline import IngestionPipeline
from techassist.rag.pipeline import ConfigurableRAGPipeline


def _qdrant_container_mem() -> str:
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        out = subprocess.check_output(
            ["docker", "stats", "--no-stream", "--format", "{{.Name}} {{.MemUsage}}"],
            text=True,
            timeout=10,
        )
        for line in out.splitlines():
            if "qdrant" in line.lower():
                return line.strip()
    return "unavailable"


def run_bounded_validation(
    *,
    v0_config: Path = Path("configs/v0_naive.yaml"),
    v1_config: Path = Path("configs/v1_baseline.yaml"),
    output_path: Path = Path(".cache/indexing/baseline_validation_summary.json"),
    with_live_llm: bool = True,
) -> dict[str, Any]:
    """Validate V0 and V1 on bounded real-corpus slices against live Qdrant and pinned LLM."""
    repo_root = Path.cwd().resolve()
    settings = get_settings()
    client = QdrantClient(url=settings.qdrant_url, timeout=30.0, check_compatibility=False)

    # 1. Load bounded real corpora from IngestionPipeline (zero-reprocessing if cached).
    v0_ingest = IngestionPipeline("configs/ingestion.v1.yaml", profile_name="v0_control")
    v1_ingest = IngestionPipeline("configs/ingestion.v1.yaml", profile_name="v1_baseline")

    datapower_pdf = Path(
        "IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf"
    )

    from techassist.ingestion.pipeline import load_persisted_documents

    corpora_docs: dict[str, dict[str, list[Any]]] = {
        "ibm_watsonx_docs_qa_corpus": {},
        "nvidia_techqa_rag_eval_corpus": {},
        "ibm_redbooks_pdfs": {},
    }

    wx_v0_sum = v0_ingest.ingest_watsonx_corpus(limit=100, batch_size=100)
    wx_v1_sum = v1_ingest.ingest_watsonx_corpus(limit=100, batch_size=100)
    corpora_docs["ibm_watsonx_docs_qa_corpus"]["v0"] = load_persisted_documents(Path(wx_v0_sum.artifact_dir))
    corpora_docs["ibm_watsonx_docs_qa_corpus"]["v1"] = load_persisted_documents(Path(wx_v1_sum.artifact_dir))

    tq_v0_sum = v0_ingest.ingest_techqa_corpus(limit=100, batch_size=100)
    tq_v1_sum = v1_ingest.ingest_techqa_corpus(limit=100, batch_size=100)
    corpora_docs["nvidia_techqa_rag_eval_corpus"]["v0"] = load_persisted_documents(Path(tq_v0_sum.artifact_dir))
    corpora_docs["nvidia_techqa_rag_eval_corpus"]["v1"] = load_persisted_documents(Path(tq_v1_sum.artifact_dir))

    pdf_v0_sum = v0_ingest.ingest_redbooks_pdfs(
        pdf_paths=[datapower_pdf], start_page=1, max_pages_per_pdf=10
    )
    pdf_v1_sum = v1_ingest.ingest_redbooks_pdfs(
        pdf_paths=[datapower_pdf], start_page=1, max_pages_per_pdf=10
    )
    corpora_docs["ibm_redbooks_pdfs"]["v0"] = load_persisted_documents(Path(pdf_v0_sum.artifact_dir))
    corpora_docs["ibm_redbooks_pdfs"]["v1"] = load_persisted_documents(Path(pdf_v1_sum.artifact_dir))

    results: dict[str, Any] = {
        "qdrant_url": settings.qdrant_url,
        "indexing": {},
        "live_rag_smoke": [],
    }

    has_llm_creds = bool(settings.freellmapi_api_key and settings.freellmapi_base_url)

    pipelines: dict[tuple[str, str], ConfigurableRAGPipeline] = {}
    for corpus_id, docs_pair in corpora_docs.items():
        results["indexing"][corpus_id] = {}
        for label, cfg_path in (("v0_naive", v0_config), ("v1_baseline", v1_config)):
            docs = docs_pair["v0"] if label == "v0_naive" else docs_pair["v1"]
            pipe = ConfigurableRAGPipeline.from_yaml(
                cfg_path,
                corpus_id=corpus_id,
                qdrant_client=client,
                repo_root=repo_root,
            )
            stats_first = pipe.chunk_and_index(docs)
            stats_resume = pipe.chunk_and_index(docs)
            results["indexing"][corpus_id][label] = {
                "first_run": stats_first,
                "resume_run": {
                    "batches_executed": stats_resume["batches_executed"],
                    "batches_skipped_resumed": stats_resume["batches_skipped_resumed"],
                    "wall_time_s": stats_resume["wall_time_s"],
                    "collection_stats": stats_resume["collection_stats"],
                },
            }
            pipelines[(corpus_id, label)] = pipe

    # 2. Deterministic retrieval checks + bounded live LLM checks (max 4 calls total = $0.00)
    smoke_queries = [
        (
            "ibm_watsonx_docs_qa_corpus",
            "How can I build and run Decision Optimization Java models in Watson Machine Learning?",
        ),
        (
            "nvidia_techqa_rag_eval_corpus",
            "Which IBM products or components are affected by PHP or Java vulnerabilities in the security bulletins?",
        ),
    ]
    for corpus_id, question in smoke_queries:
        for label in ("v0_naive", "v1_baseline"):
            pipe = pipelines[(corpus_id, label)]
            if with_live_llm and has_llm_creds:
                ans = pipe.answer(question)
                results["live_rag_smoke"].append(
                    {
                        "corpus_id": corpus_id,
                        "pipeline_id": label,
                        "query": question,
                        "model_id": ans.model_id,
                        "response_model": ans.response_model,
                        "abstained": ans.abstained,
                        "context_tokens_used": ans.context_tokens_used,
                        "retrieval_latency_ms": ans.retrieval_latency_ms,
                        "total_latency_ms": ans.total_latency_ms,
                        "citation_count": len(ans.citations),
                        "citations": [c.model_dump() for c in ans.citations],
                        "top3_retrieved": [
                            {
                                "rank": c.rank,
                                "score": c.score,
                                "chunk_id": c.chunk_id,
                                "doc_id": c.doc_id,
                                "evidence_id": c.evidence_id,
                            }
                            for c in ans.retrieved_chunks[:3]
                        ],
                        "cost_usd": ans.llm_call_record.get("cost_usd", 0.0),
                        "answer_preview": ans.answer[:350],
                    }
                )
            else:
                retrieved = pipe.retrieve_only(question)
                results["live_rag_smoke"].append(
                    {
                        "corpus_id": corpus_id,
                        "pipeline_id": label,
                        "query": question,
                        "retrieval_only": True,
                        "top3_retrieved": [
                            {
                                "rank": c.rank,
                                "score": c.score,
                                "chunk_id": c.chunk_id,
                                "doc_id": c.doc_id,
                                "evidence_id": c.evidence_id,
                            }
                            for c in retrieved[:3]
                        ],
                    }
                )

    cache_sqlite = Path(".cache/embeddings/embeddings_cache.sqlite")
    results["resources"] = {
        "qdrant_container_mem": _qdrant_container_mem(),
        "embedding_cache_sqlite_bytes": cache_sqlite.stat().st_size if cache_sqlite.is_file() else 0,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = output_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, output_path)
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate V0/V1 chunking, Qdrant indexing, and RAG.")
    parser.add_argument("--no-live-llm", action="store_true", help="Skip live LLM calls.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(".cache/indexing/baseline_validation_summary.json"),
    )
    args = parser.parse_args(argv)
    res = run_bounded_validation(
        output_path=args.output,
        with_live_llm=not args.no_live_llm,
    )
    compact = {
        "indexing_summary": {
            corpus: {
                lbl: {
                    "chunks": info["first_run"]["chunk_count"],
                    "max_tokens": info["first_run"]["max_chunk_total_tokens"],
                    "avg_tokens": info["first_run"]["avg_chunk_content_tokens"],
                    "tput_chunks_s": info["first_run"]["throughput_chunks_per_sec"],
                    "wall_s": info["first_run"]["wall_time_s"],
                    "resume_skipped": info["resume_run"]["batches_skipped_resumed"],
                    "points": info["first_run"]["collection_stats"]["points_count"],
                    "dense_hits": info["first_run"]["dense_cache_hits"],
                    "dense_misses": info["first_run"]["dense_cache_misses"],
                    "rss_mib": info["first_run"]["peak_rss_mib"],
                }
                for lbl, info in per_lbl.items()
            }
            for corpus, per_lbl in res["indexing"].items()
        },
        "resources": res["resources"],
        "smoke_count": len(res["live_rag_smoke"]),
        "smoke_models": [
            {
                "corpus": s["corpus_id"],
                "pipeline": s["pipeline_id"],
                "response_model": s.get("response_model"),
                "citations": s.get("citation_count"),
                "retrieval_ms": s.get("retrieval_latency_ms"),
                "total_ms": s.get("total_latency_ms"),
            }
            for s in res["live_rag_smoke"]
        ],
    }
    print(json.dumps(compact, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
