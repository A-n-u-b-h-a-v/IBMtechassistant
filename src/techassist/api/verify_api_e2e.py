"""Live end-to-end verification CLI for FastAPI QA against Qdrant and pinned LLM."""

from __future__ import annotations

import argparse
import json
import os
import re
import warnings
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient
from langchain_core.documents import Document
from qdrant_client import QdrantClient

from techassist.api.app import create_app
from techassist.api.service import RAGService
from techassist.config import get_settings
from techassist.evaluation.splits_guard import load_suite_questions, sample_representative_dev
from techassist.evaluation.verify_eval_config import load_eval_config
from techassist.rag.pipeline import ConfigurableRAGPipeline

EPHEMERAL_COLLECTIONS = {
    "v0_naive": "techassist_v0__ibm_watsonx_docs_qa_corpus__api_e2e_v1_1",
    "v1_baseline": "techassist_v1__ibm_watsonx_docs_qa_corpus__api_e2e_v1_1",
}


def _redact_secrets(text: str) -> str:
    cleaned = re.sub(r"Bearer\s+[A-Za-z0-9._\-]+", "Bearer ***REDACTED***", text)
    for key_name in ("FREELLMAPI_API_KEY", "HF_TOKEN", "LANGFUSE_SECRET_KEY"):
        val = os.environ.get(key_name, "").strip()
        if len(val) >= 8 and val in cleaned:
            cleaned = cleaned.replace(val, "***REDACTED***")
    return cleaned


def run_live_api_e2e_verification(
    *,
    repo_root: Path | None = None,
    output_path: Path = Path("reports/api_qa_e2e_verification.json"),
) -> dict[str, Any]:
    """Execute bounded live E2E HTTP QA tests against Docker Qdrant + pinned FreeLLMAPI."""
    root = (repo_root or Path.cwd()).resolve()
    settings = get_settings()
    if settings.freellmapi_api_key is None:
        raise RuntimeError("FREELLMAPI_API_KEY must be set to execute live API E2E verification.")

    eval_cfg = load_eval_config(root / "configs" / "eval.v1.yaml")
    suite_cfg = eval_cfg.suites["watsonx_docs_qa_v1.1"]
    dev_qs = sample_representative_dev(
        load_suite_questions(suite_cfg, "dev", repo_root=root),
        3,
        seed=42,
    )
    for q in dev_qs:
        if q.split != "dev":
            raise PermissionError(f"Non-dev item accessed: {q.question_id} ({q.split})")

    docs: list[Document] = []
    for q in dev_qs:
        did = q.reference_doc_ids[0] if q.reference_doc_ids else f"wx_{q.question_id}"
        for idx, snippet in enumerate(q.oracle_contexts, start=1):
            docs.append(
                Document(
                    page_content=snippet.strip(),
                    metadata={
                        "doc_id": did,
                        "corpus_id": "ibm_watsonx_docs_qa_corpus",
                        "dataset_version": eval_cfg.dataset_version,
                        "source_format": "txt",
                        "section": f"Section_{idx}",
                        "passage_id": f"p{idx:04d}",
                        "evidence_id": f"{did}#p{idx:04d}",
                        "headings": ["watsonx Documentation"],
                    },
                )
            )

    qdrant_client = QdrantClient(url=settings.qdrant_url, timeout=30.0, check_compatibility=False)
    # Verify Qdrant reachability upfront.
    qdrant_client.get_collections()

    service = RAGService(
        repo_root=root,
        qdrant_client=qdrant_client,
        allowed_ephemeral_collections={
            ("v0_naive", "ibm_watsonx_docs_qa_corpus"): {EPHEMERAL_COLLECTIONS["v0_naive"]},
            ("v1_baseline", "ibm_watsonx_docs_qa_corpus"): {EPHEMERAL_COLLECTIONS["v1_baseline"]},
        },
    )
    application = create_app(settings=settings, rag_service=service)
    client = TestClient(application)

    try:
        # Index small bounded dev slice into ephemeral V0 and V1 collections reusing cached embeddings.
        for pid, cfg_rel in (
            ("v0_naive", "configs/v0_naive.yaml"),
            ("v1_baseline", "configs/v1_baseline.yaml"),
        ):
            coll = EPHEMERAL_COLLECTIONS[pid]
            if qdrant_client.collection_exists(coll):
                qdrant_client.delete_collection(coll)
            pipe = ConfigurableRAGPipeline.from_yaml(
                cfg_rel,
                corpus_id="ibm_watsonx_docs_qa_corpus",
                collection_name=coll,
                qdrant_client=qdrant_client,
                observability=service._get_observability(),
                repo_root=root,
            )
            pipe.chunk_and_index(docs)
            service._pipelines[(pid, "ibm_watsonx_docs_qa_corpus", coll)] = pipe

        # 1. OpenAPI & system endpoint checks
        openapi_resp = client.get("/openapi.json")
        assert openapi_resp.status_code == 200
        paths = set(openapi_resp.json()["paths"].keys())
        assert {"/health", "/configs", "/corpora", "/ask"}.issubset(paths)

        corpora_resp = client.get("/corpora")
        assert corpora_resp.status_code == 200
        assert len(corpora_resp.json()["corpora"]) == 3

        target_q = dev_qs[0]
        trace_path = root / ".cache" / "traces" / "techassist_traces.jsonl"
        recorded_runs: list[dict[str, Any]] = []

        # 2. V0 dense & V1 hybrid_rrf answerable queries
        for pid in ("v0_naive", "v1_baseline"):
            resp = client.post(
                "/ask",
                json={
                    "question": target_q.question,
                    "pipeline_id": pid,
                    "corpus_id": "ibm_watsonx_docs_qa_corpus",
                    "suite_id": "watsonx_docs_qa_v1.1",
                    "split": "interactive",
                    "collection_name": EPHEMERAL_COLLECTIONS[pid],
                },
            )
            assert resp.status_code == 200, resp.text
            body = resp.json()
            assert body["status"] == "ok"
            assert body["answer_complete"] is True
            assert body["pipeline_id"] == pid
            assert body["corpus_id"] == "ibm_watsonx_docs_qa_corpus"
            assert body["model_identity"]["requested_model"] == "sensenova-6.8-flash-lite"
            assert body["model_identity"]["response_model"] == "sensenova/sensenova-6.8-flash-lite"
            assert body["model_identity"]["cost_usd"] == 0.0
            assert len(body["retrieved_evidence"]) >= 1
            assert body["trace_id"]
            recorded_runs.append(
                {
                    "case": f"{pid}_answerable",
                    "http_status": resp.status_code,
                    "status": body["status"],
                    "answer_complete": body["answer_complete"],
                    "abstained": body["abstained"],
                    "retrieval_mode": body["retrieval_mode"],
                    "retrieved_evidence_count": len(body["retrieved_evidence"]),
                    "citation_count": len(body["citations"]),
                    "invalid_citation_refs": body["invalid_citation_refs"],
                    "model_id": body["model_identity"]["requested_model"],
                    "response_model": body["model_identity"]["response_model"],
                    "finish_reason": body["finish_reason"],
                    "trace_id": body["trace_id"],
                    "total_latency_ms": body["total_latency_ms"],
                    "cost_usd": body["model_identity"]["cost_usd"],
                }
            )

        # 3. Unanswerable out-of-scope query on V1 -> expects clean abstention
        unans_resp = client.post(
            "/ask",
            json={
                "question": "What is the exact AWS Lambda cold-start pricing per GB-second for Rust binaries?",
                "pipeline_id": "v1_baseline",
                "corpus_id": "ibm_watsonx_docs_qa_corpus",
                "split": "interactive",
                "collection_name": EPHEMERAL_COLLECTIONS["v1_baseline"],
            },
        )
        assert unans_resp.status_code == 200, unans_resp.text
        unans_body = unans_resp.json()
        assert unans_body["abstained"] is True
        assert unans_body["answer_complete"] is True
        recorded_runs.append(
            {
                "case": "v1_baseline_unanswerable",
                "http_status": unans_resp.status_code,
                "status": unans_body["status"],
                "answer_complete": unans_body["answer_complete"],
                "abstained": unans_body["abstained"],
                "citation_count": len(unans_body["citations"]),
                "trace_id": unans_body["trace_id"],
                "total_latency_ms": unans_body["total_latency_ms"],
                "cost_usd": unans_body["model_identity"]["cost_usd"],
            }
        )

        # 4. Cross-corpus isolation violation -> HTTP 400
        iso_resp = client.post(
            "/ask",
            json={
                "question": "What is DataPower standby control?",
                "pipeline_id": "v1_baseline",
                "corpus_id": "ibm_watsonx_docs_qa_corpus",
                "suite_id": "techqa_rag_eval_v1.1",
            },
        )
        assert iso_resp.status_code == 400
        assert iso_resp.json()["error_code"] == "corpus_isolation_violation"

        # 5. Held-out protection -> HTTP 422
        held_resp = client.post(
            "/ask",
            json={
                "question": "What is classification?",
                "pipeline_id": "v1_baseline",
                "corpus_id": "ibm_watsonx_docs_qa_corpus",
                "split": "held_out",
            },
        )
        assert held_resp.status_code == 422

        trace_ids = {r["trace_id"] for r in recorded_runs if r.get("trace_id")}
        persisted_ids: set[str] = set()
        if trace_path.is_file():
            for ln in trace_path.read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    persisted_ids.add(str(json.loads(ln).get("trace_id")))
        assert trace_ids.issubset(persisted_ids)

        report = {
            "report_version": "v1",
            "verified_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "qdrant_url": settings.qdrant_url,
            "generator_model_id": "sensenova-6.8-flash-lite",
            "indexed_dev_docs": len(docs),
            "openapi_paths": sorted(paths),
            "live_qa_runs": recorded_runs,
            "isolation_and_held_out_checks": {
                "cross_corpus_status": iso_resp.status_code,
                "cross_corpus_error_code": iso_resp.json()["error_code"],
                "held_out_status": held_resp.status_code,
            },
            "all_traces_persisted_in_jsonl": trace_ids.issubset(persisted_ids),
            "total_cost_usd": 0.0,
        }
    finally:
        for coll in EPHEMERAL_COLLECTIONS.values():
            try:
                if qdrant_client.collection_exists(coll):
                    qdrant_client.delete_collection(coll)
            except Exception as cleanup_exc:  # noqa: BLE001
                warnings.warn(
                    f"Failed to delete ephemeral Qdrant collection {coll}: {cleanup_exc}",
                    stacklevel=2,
                )

    out_abs = output_path if output_path.is_absolute() else (root / output_path)
    out_abs.parent.mkdir(parents=True, exist_ok=True)
    raw_json = _redact_secrets(json.dumps(report, indent=2) + "\n")
    out_abs.write_text(raw_json, encoding="utf-8")
    return json.loads(raw_json)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify FastAPI QA endpoints live against Qdrant + LLM.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/api_qa_e2e_verification.json"),
        help="Verification report JSON output path.",
    )
    args = parser.parse_args(argv)
    rep = run_live_api_e2e_verification(output_path=args.output)
    print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
