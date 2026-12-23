"""Offline unit tests for Langfuse host resolution, Redbooks blank audit, and baseline readiness."""

from __future__ import annotations

import json
from pathlib import Path

from techassist.evaluation.verify_eval_config import load_eval_config
from techassist.observability.audit_redbooks_blank_pages import audit_redbooks_blank_pages
from techassist.observability.baseline_readiness import (
    _ForbiddenLLM,
    build_baseline_execution_matrix,
    build_benchmark_and_metric_classification,
)
from techassist.observability.models import ObservabilityConfig
from techassist.observability.security import TraceSanitizer
from techassist.observability.tracer import (
    LangfuseBridge,
    ObservabilityEnvSettings,
    _build_otlp_trace_payload,
)


def test_langfuse_env_resolves_base_url_and_builds_otlp_json() -> None:
    cfg = ObservabilityConfig()
    sanitizer = TraceSanitizer()

    # Prefers LANGFUSE_HOST when both set; falls back to LANGFUSE_BASE_URL when host absent.
    env_base = ObservabilityEnvSettings(
        _env_file=None,
        langfuse_host=None,
        langfuse_base_url="http://127.0.0.1:3000",
        langfuse_public_key="pk-lf-test",
        langfuse_secret_key="sk-lf-test",
    )
    bridge = LangfuseBridge(cfg, sanitizer, env_settings=env_base)
    assert bridge.resolved_host == "http://127.0.0.1:3000"
    assert bridge.status == "disabled_self_hosted_prohibited"

    otlp = _build_otlp_trace_payload(
        {
            "trace_id": "a" * 32,
            "trace_name": "unit_probe",
            "created_at": "2026-12-07T13:55:00Z",
            "total_latency_ms": 12.5,
            "pipeline_id": "v1_baseline",
            "split": "dev",
            "spans": [
                {
                    "stage": "retrieval",
                    "span_id": "b" * 16,
                    "latency_ms": 5.0,
                    "status": "ok",
                    "attributes": {"top_k": 8},
                }
            ],
        }
    )
    spans = otlp["resourceSpans"][0]["scopeSpans"][0]["spans"]
    assert len(spans) == 2
    assert spans[0]["traceId"] == "a" * 32
    assert spans[1]["parentSpanId"] == spans[0]["spanId"]
    assert spans[1]["name"] == "stage:retrieval"


def test_audit_redbooks_blank_pages_classifies_headers_vs_substantive_loss(tmp_path: Path) -> None:
    v0_file = tmp_path / "v0.jsonl"
    v1_file = tmp_path / "v1.jsonl"
    eval_file = tmp_path / "rb_eval.json"

    v0_rows = [
        {
            "page_content": "xiv   DB2 UDB/WebSphere Application Tuning Guide",
            "metadata": {"doc_id": "book.pdf", "page": 16, "blank_page": False},
        },
        {
            "page_content": "Real body content describing JDBC pool tuning steps in detail." * 6,
            "metadata": {"doc_id": "book.pdf", "page": 42, "blank_page": False},
        },
    ]
    v1_rows_ok = [
        {
            "page_content": "",
            "metadata": {
                "doc_id": "book.pdf",
                "page": 16,
                "blank_page": True,
                "element_types": ["blank"],
            },
        },
        {
            "page_content": "Real body content describing JDBC pool tuning steps in detail." * 6,
            "metadata": {"doc_id": "book.pdf", "page": 42, "blank_page": False},
        },
    ]
    v0_file.write_text("\n".join(json.dumps(r) for r in v0_rows) + "\n", encoding="utf-8")
    v1_file.write_text("\n".join(json.dumps(r) for r in v1_rows_ok) + "\n", encoding="utf-8")
    eval_file.write_text(
        json.dumps(
            {
                "questions": [
                    {"question_id": "Q1", "source_evidence": [{"doc_id": "book.pdf", "page": 42}]}
                ]
            }
        ),
        encoding="utf-8",
    )

    rep_ok = audit_redbooks_blank_pages(
        repo_root=tmp_path,
        v0_documents_path=v0_file,
        v1_documents_path=v1_file,
        redbooks_eval_path=eval_file,
        ocr_report_path=tmp_path / "missing_ocr.json",
        output_path=None,
    )
    assert rep_ok["v1_only_blank_count"] == 1
    assert rep_ok["classification_counts"]["running_header_only_blank_verso"] == 1
    assert rep_ok["meaningful_evidence_lost"] is False
    assert rep_ok["index_rebuild_required"] is False

    # Now make page 42 blank in V1 -> substantive text loss & benchmark overlap must trigger!
    v1_rows_bad = [v1_rows_ok[0], {"page_content": "", "metadata": {"doc_id": "book.pdf", "page": 42, "blank_page": True}}]
    v1_file.write_text("\n".join(json.dumps(r) for r in v1_rows_bad) + "\n", encoding="utf-8")
    rep_bad = audit_redbooks_blank_pages(
        repo_root=tmp_path,
        v0_documents_path=v0_file,
        v1_documents_path=v1_file,
        redbooks_eval_path=eval_file,
        ocr_report_path=tmp_path / "missing_ocr.json",
        output_path=None,
    )
    assert rep_bad["classification_counts"]["substantive_text_loss"] == 1
    assert rep_bad["benchmark_page_overlap"] == 1
    assert rep_bad["meaningful_evidence_lost"] is True
    assert rep_bad["index_rebuild_required"] is True


def test_execution_matrix_classification_and_forbidden_llm() -> None:
    root = Path(__file__).resolve().parent.parent.parent
    eval_cfg = load_eval_config(root / "configs" / "eval.v1.yaml")
    matrix = build_baseline_execution_matrix(root, eval_cfg)
    assert matrix["total_representative_dev_questions"] == 72
    assert matrix["phases"]["phase_b_e2e_generation"]["expected_api_calls"] == 288
    assert matrix["phases"]["phase_a_retrieval_only"]["llm_calls"] == 0
    assert matrix["failure_handling_policy"]["silent_model_fallback_allowed"] is False

    cls = build_benchmark_and_metric_classification()
    official_ids = {b["suite_id"] for b in cls["official_approved_benchmarks"]}
    provisional_ids = {b["suite_id"] for b in cls["provisional_benchmarks"]}
    assert official_ids == {"techqa_rag_eval_v1.1", "watsonx_docs_qa_v1.1"}
    assert provisional_ids == {"redbooks_eval_v1"}
    assert cls["strictly_locked_splits"]["locked_until_task"] == "TASK-FINAL-01"

    sentinel = _ForbiddenLLM()
    try:
        sentinel.invoke(["hello"])
        raised = False
    except AssertionError:
        raised = True
    assert raised and sentinel.calls == 1


def test_durable_readiness_reports_exist_and_agree() -> None:
    root = Path(__file__).resolve().parent.parent.parent
    lf = json.loads((root / "reports" / "langfuse_verification_v1.json").read_text(encoding="utf-8"))
    assert lf["canonical_jsonl_enabled"] is True
    assert lf["secret_leak_detected"] is False
    assert lf["langfuse_status"] == "active_hosted"
    assert lf["remote_trace_verified"] is True

    rb = json.loads(
        (root / "reports" / "redbooks_v0_v1_blank_page_audit.json").read_text(encoding="utf-8")
    )
    assert rb["v1_only_blank_count"] == 67
    assert rb["classification_counts"]["running_header_only_blank_verso"] == 67
    assert rb["meaningful_evidence_lost"] is False
    assert rb["index_rebuild_required"] is False

    gate_path = root / "reports" / "baseline_readiness_gate.json"
    if gate_path.is_file():
        gate = json.loads(gate_path.read_text(encoding="utf-8"))
        assert gate["all_checks_passed"] is True
        assert gate["collections_and_indexes"]["total_points"] == 288137
        assert gate["retrieval_only_independence"]["llm_calls"] == 0
        assert gate["official_baseline_execution_authorized"] is False
