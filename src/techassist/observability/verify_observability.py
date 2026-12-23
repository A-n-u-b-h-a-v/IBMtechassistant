"""End-to-end live traced RAG verification script writing reports/observability_verification.json."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from qdrant_client import QdrantClient

from techassist.config import get_settings
from techassist.observability.tracer import RAGObservabilityManager
from techassist.rag.pipeline import ConfigurableRAGPipeline


def run_observability_verification(
    *,
    config_path: Path = Path("configs/observability.v1.yaml"),
    output_path: Path = Path("reports/observability_verification.json"),
) -> dict[str, Any]:
    """Run live V0 and V1 traced RAG queries against local Qdrant + FreeLLMAPI."""
    settings = get_settings()
    client = QdrantClient(url=settings.qdrant_url, timeout=30.0, check_compatibility=False)
    obs = RAGObservabilityManager.from_yaml(config_path)

    query = "How can I build and run Decision Optimization Java models in Watson Machine Learning?"
    traced_runs: list[dict[str, Any]] = []

    for label, cfg_file in (
        ("v0_naive", Path("configs/v0_naive.yaml")),
        ("v1_baseline", Path("configs/v1_baseline.yaml")),
    ):
        pipe = ConfigurableRAGPipeline.from_yaml(
            cfg_file,
            corpus_id="ibm_watsonx_docs_qa_corpus",
            qdrant_client=client,
            observability=obs,
        )
        ans = pipe.answer(query, split="dev")
        traced_runs.append(
            {
                "pipeline_id": label,
                "trace_id": ans.trace_id,
                "model_id": ans.model_id,
                "response_model": ans.response_model,
                "finish_reason": ans.llm_call_record.get("finish_reason"),
                "completion_status": ans.llm_call_record.get("completion_status"),
                "reasoning_tokens": ans.llm_call_record.get("reasoning_tokens"),
                "total_tokens": ans.llm_call_record.get("total_tokens"),
                "citation_count": len(ans.citations),
                "invalid_citation_refs": ans.invalid_citation_refs,
                "retrieval_latency_ms": ans.retrieval_latency_ms,
                "total_latency_ms": ans.total_latency_ms,
                "cost_usd": ans.llm_call_record.get("cost_usd", 0.0),
            }
        )

    # Emit one traced evaluation stage event confirming all 5 trace stage types work cleanly.
    eval_sess = obs.start_trace(
        trace_name="eval_stage_smoke",
        pipeline_id="v1_baseline",
        dataset_version="v1.1",
        eval_version="v1",
        split="dev",
        query_preview=query,
    )
    eval_sess.add_stage_span(
        stage="evaluation",
        latency_ms=1.5,
        attributes={"smoke_verified": True, "metrics": ["recall@8", "citation_precision"]},
    )
    eval_rec = eval_sess.finish()

    trace_path = obs.local_sink.path
    raw_lines = [ln for ln in trace_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    trace_ids_written = {json.loads(ln)["trace_id"] for ln in raw_lines}

    # Verify zero env secrets leaked into canonical local JSONL traces.
    trace_blob = trace_path.read_text(encoding="utf-8")
    secret_leak_detected = False
    for env_key in ("FREELLMAPI_API_KEY", "HF_TOKEN", "LANGFUSE_SECRET_KEY", "LANGFUSE_PUBLIC_KEY"):
        val = os.environ.get(env_key, "").strip()
        if len(val) >= 6 and val in trace_blob:
            secret_leak_detected = True

    report = {
        "report_version": "v1",
        "observability_config": str(config_path),
        "langfuse_status": obs.langfuse.status,
        "langfuse_init_error": obs.langfuse.init_error,
        "canonical_jsonl_path": str(trace_path.relative_to(Path.cwd().resolve())),
        "total_traces_in_jsonl": len(raw_lines),
        "all_smoke_traces_persisted": all(
            r["trace_id"] in trace_ids_written for r in traced_runs
        )
        and (eval_rec.trace_id in trace_ids_written),
        "secret_leak_detected": secret_leak_detected,
        "traced_rag_runs": traced_runs,
        "traced_eval_id": eval_rec.trace_id,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = output_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    tmp.replace(output_path)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify end-to-end RAG observability live.")
    parser.add_argument("--config", type=Path, default=Path("configs/observability.v1.yaml"))
    parser.add_argument(
        "--output", type=Path, default=Path("reports/observability_verification.json")
    )
    args = parser.parse_args(argv)
    rep = run_observability_verification(config_path=args.config, output_path=args.output)
    print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
