"""Live end-to-end verification CLI for the consolidated v4_large FastAPI QA service."""

from __future__ import annotations

import argparse
import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient
from qdrant_client import QdrantClient

from techassist.api.app import create_app
from techassist.api.service import RAGService
from techassist.config import get_settings
from techassist.rag.v4_retrieval import V4_LARGE_COLLECTIONS


def _redact_secrets(text: str) -> str:
    cleaned = re.sub(r"Bearer\s+[A-Za-z0-9._\-]+", "Bearer ***REDACTED***", text)
    for key_name in ("FREELLMAPI_API_KEY", "VOYAGE_API_KEY", "GEMINI_API_KEY", "LANGFUSE_SECRET_KEY"):
        val = os.environ.get(key_name, "").strip()
        if len(val) >= 8 and val in cleaned:
            cleaned = cleaned.replace(val, "***REDACTED***")
    return cleaned


def run_live_api_e2e_verification(
    *,
    repo_root: Path | None = None,
    output_path: Path = Path("reports/api_qa_e2e_verification.json"),
) -> dict[str, Any]:
    """Verify live FastAPI v4_large unified endpoints against existing Qdrant + pinned free-tier LLM."""
    root = (repo_root or Path.cwd()).resolve()
    settings = get_settings()
    if settings.freellmapi_api_key is None:
        raise RuntimeError("FREELLMAPI_API_KEY must be set to execute live API E2E verification.")

    qdrant_client = QdrantClient(url=settings.qdrant_url, timeout=30.0, check_compatibility=False)
    existing_cols = {c.name for c in qdrant_client.get_collections().collections}
    missing = set(V4_LARGE_COLLECTIONS.values()) - existing_cols
    if missing:
        raise RuntimeError(f"Missing required v4_large Qdrant collections: {sorted(missing)}")

    service = RAGService(repo_root=root, qdrant_client=qdrant_client)
    application = create_app(settings=settings, rag_service=service)
    client = TestClient(application)

    # 1. System, privacy, config & legacy-retirement checks
    openapi_resp = client.get("/openapi.json")
    assert openapi_resp.status_code == 200
    paths = set(openapi_resp.json()["paths"].keys())
    assert {"/health", "/configs", "/corpora", "/stats", "/ask"}.issubset(paths)

    cfg_resp = client.get("/configs")
    assert cfg_resp.status_code == 200
    assert cfg_resp.json()["active_pipeline"] == "v4_large"
    assert list(cfg_resp.json()["configs"]) == ["v4_large"]

    stats_resp = client.get("/stats")
    assert stats_resp.status_code == 200
    privacy_status = stats_resp.json().get("privacy", {})

    corpora_resp = client.get("/corpora")
    assert corpora_resp.status_code == 200
    assert len(corpora_resp.json()["corpora"]) == 3

    retired_resp = client.post(
        "/ask",
        json={"question": "What is AMQ9208?", "pipeline_id": "v1_2_fixed", "corpus_id": "ibm_watsonx_docs_qa_corpus"},
    )
    assert retired_resp.status_code == 400
    assert retired_resp.json()["error_code"] == "legacy_pipeline_retired"

    # 2. Live v4_large unified answerable & unanswerable queries
    trace_path = root / ".cache" / "traces" / "techassist_traces.jsonl"
    recorded_runs: list[dict[str, Any]] = []

    for case_name, question, expect_abstain in (
        ("v4_large_answerable", "Which classification algorithms are available for custom watsonx classification models?", False),
        ("v4_large_unanswerable", "What is the exact AWS Lambda cold-start pricing per GB-second for Rust binaries?", True),
    ):
        resp = client.post(
            "/ask",
            json={
                "question": question,
                "pipeline_id": "v4_large",
                "prompt_variant": "P0_en",
                "corpus_id": "all",
                "split": "interactive",
            },
        )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["status"] == "ok"
        assert body["pipeline_id"] == "v4_large"
        assert body["model_identity"]["cost_usd"] == 0.0
        assert body["trace_id"]
        if expect_abstain:
            assert body["abstained"] is True
        recorded_runs.append(
            {
                "case": case_name,
                "http_status": resp.status_code,
                "status": body["status"],
                "answer_complete": body["answer_complete"],
                "abstained": body["abstained"],
                "retrieved_evidence_count": len(body["retrieved_evidence"]),
                "citation_count": len(body["citations"]),
                "invalid_citation_refs": body["invalid_citation_refs"],
                "model_id": body["model_identity"]["requested_model"],
                "response_model": body["model_identity"]["response_model"],
                "trace_id": body["trace_id"],
                "total_latency_ms": body["total_latency_ms"],
                "cost_usd": body["model_identity"]["cost_usd"],
            }
        )

    # 3. Cross-corpus isolation & held_out protection
    iso_resp = client.post(
        "/ask",
        json={
            "question": "What is DataPower standby control?",
            "pipeline_id": "v4_large",
            "corpus_id": "ibm_watsonx_docs_qa_corpus",
            "suite_id": "techqa_rag_eval_v1.1",
        },
    )
    assert iso_resp.status_code == 400
    assert iso_resp.json()["error_code"] == "corpus_isolation_violation"

    held_resp = client.post(
        "/ask",
        json={
            "question": "What is classification?",
            "pipeline_id": "v4_large",
            "corpus_id": "all",
            "split": "held_out",
        },
    )
    assert held_resp.status_code == 422

    # 4. Trace persistence check (verifies unredacted UUID4 hex trace_id)
    trace_ids = {r["trace_id"] for r in recorded_runs if r.get("trace_id")}
    persisted_ids: set[str] = set()
    if trace_path.is_file():
        for ln in trace_path.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                persisted_ids.add(str(json.loads(ln).get("trace_id")))
    assert trace_ids.issubset(persisted_ids), f"Missing trace_ids: {trace_ids - persisted_ids}"

    report = {
        "report_version": "v4_large_consolidated",
        "verified_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "qdrant_url": settings.qdrant_url,
        "active_pipeline": "v4_large",
        "v4_collections": V4_LARGE_COLLECTIONS,
        "privacy_status": privacy_status,
        "openapi_paths": sorted(paths),
        "live_qa_runs": recorded_runs,
        "guardrail_checks": {
            "retired_pipeline_status": retired_resp.status_code,
            "retired_pipeline_error_code": retired_resp.json()["error_code"],
            "cross_corpus_status": iso_resp.status_code,
            "cross_corpus_error_code": iso_resp.json()["error_code"],
            "held_out_status": held_resp.status_code,
        },
        "all_traces_persisted_in_jsonl": trace_ids.issubset(persisted_ids),
        "total_cost_usd": 0.0,
    }
    out_abs = output_path if output_path.is_absolute() else (root / output_path)
    out_abs.parent.mkdir(parents=True, exist_ok=True)
    raw_json = _redact_secrets(json.dumps(report, indent=2) + "\n")
    out_abs.write_text(raw_json, encoding="utf-8")
    return json.loads(raw_json)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify consolidated v4_large FastAPI QA live.")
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
