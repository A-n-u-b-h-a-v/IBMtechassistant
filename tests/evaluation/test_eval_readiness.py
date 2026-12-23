"""Offline deterministic tests for judge calibration, Redbooks audit, G-Eval, and eval freeze."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
from langchain_core.messages import AIMessage
from openai import RateLimitError

from techassist.evaluation.audit_redbooks_benchmark import audit_redbooks_benchmark
from techassist.evaluation.calibrate_judge import (
    CalibrationDataset50,
    build_calibration_dataset_50,
    compute_binary_agreement,
    compute_spearman_rho,
    run_expanded_judge_calibration,
)
from techassist.evaluation.freeze_methodology import build_eval_methodology_freeze
from techassist.evaluation.geval_feasibility import parse_geval_json, run_geval_feasibility
from techassist.evaluation.judge import PinnedLLMJudge
from techassist.llm.models import LLMCallRecord, LLMPinConfig


def _judge_pin_cfg() -> LLMPinConfig:
    return LLMPinConfig(
        config_version="v1.1",
        gateway_name="freellmapi",
        provider_name="freellmapi_gateway",
        base_url="http://127.0.0.1:3001/v1",
        model_id="gemma-4-31b",
        accepted_response_models=["google/gemma-4-31b-it"],
        temperature=0.0,
        max_tokens=2048,
        seed=42,
        timeout_s=90.0,
        max_retries=2,
        allow_fallback=False,
        cost_tier="free",
        verified_at="2026-12-07T00:00:00Z",
        feasibility_report_path="reports/llm_feasibility.json",
        feasibility_report_sha256="0" * 64,
    )


class _ScriptedJudgeChat:
    def __init__(self, responses: list[object]) -> None:
        self.config = _judge_pin_cfg()
        self._responses = list(responses)
        self.calls = 0

    def invoke(self, _messages: list[object]) -> tuple[AIMessage, LLMCallRecord]:
        self.calls += 1
        nxt = self._responses.pop(0) if self._responses else '{"correctness": 1.0, "relevance": 1.0, "faithfulness": 1.0, "completeness": 1.0, "unsupported_claim_rate": 0.0, "rationale": "ok"}'
        if isinstance(nxt, Exception):
            raise nxt
        msg = AIMessage(content=str(nxt), response_metadata={"finish_reason": "stop"})
        rec = LLMCallRecord(
            gateway_name="freellmapi",
            base_url="http://127.0.0.1:3001/v1",
            provider_name="freellmapi_gateway",
            requested_model="gemma-4-31b",
            response_model="google/gemma-4-31b-it",
            model_pin_verified=True,
            temperature=0.0,
            max_tokens=2048,
            prompt_tokens=100,
            completion_tokens=40,
            total_tokens=140,
            finish_reason="stop",
            latency_ms=120.0,
            cost_usd=0.0,
            status="ok",
        )
        return msg, rec


def _fake_rl_error() -> RateLimitError:
    req = httpx.Request("POST", "http://127.0.0.1:3001/v1/chat/completions")
    resp = httpx.Response(429, headers={"Retry-After": "1"}, request=req)
    return RateLimitError("rate limited", response=resp, body=None)


def test_calibration_dataset_50_is_dev_only_and_balanced(tmp_path: Path) -> None:
    ds_out = tmp_path / "judge_cal_50.json"
    ds = build_calibration_dataset_50(repo_root=Path("."), output_path=ds_out)
    assert ds.total_cases == 50
    assert ds.split_used == "dev"
    assert ds.held_out_excluded is True
    assert ds.validation_excluded is True
    assert all(c.split == "dev" for c in ds.cases)
    assert ds.counts_by_suite == {
        "techqa_rag_eval_v1.1": 20,
        "watsonx_docs_qa_v1.1": 14,
        "redbooks_eval_v1": 16,
    }
    assert sum(ds.counts_by_failure_mode.values()) == 50

    # Confirm zero overlap with validation or held_out IDs across all 3 suites.
    rb_data = json.loads(Path("configs/benchmarks/redbooks_eval.v1.json").read_text(encoding="utf-8"))
    forbidden = {
        q["question_id"] for q in rb_data["questions"] if q["split"] != "dev"
    }
    for sp in ("techqa_rag_eval_v1.1.json", "watsonx_docs_qa_v1.1.json"):
        d = json.loads((Path("data/manifests/v1.1/splits") / sp).read_text(encoding="utf-8"))
        forbidden.update(d.get("validation_ids", []))
        forbidden.update(d.get("held_out_ids", []))
    assert all(c.source_question_id not in forbidden for c in ds.cases)


def test_agreement_metrics_and_resumable_calibration_runner(tmp_path: Path) -> None:
    ag = compute_binary_agreement([True, True, False, False], [True, False, False, False])
    assert ag["tp"] == 1 and ag["fp"] == 0 and ag["tn"] == 2 and ag["fn"] == 1
    assert ag["accuracy"] == 0.75
    assert ag["cohens_kappa"] == 0.5
    assert compute_spearman_rho([0.0, 0.5, 1.0], [0.1, 0.5, 0.9]) == 1.0

    # Build minimal 2-case subset for fast resume & failure-separation test
    full_ds = build_calibration_dataset_50(
        repo_root=Path("."), output_path=tmp_path / "full50.json"
    )
    mini = CalibrationDataset50.model_validate(
        {
            **full_ds.model_dump(),
            "total_cases": 2,
            "cases": [full_ds.cases[0].model_dump(), full_ds.cases[25].model_dump()],
        }
    )
    mini_path = tmp_path / "mini.json"
    mini_path.write_text(json.dumps(mini.model_dump()), encoding="utf-8")
    cp_path = tmp_path / "cp.jsonl"
    out_path = tmp_path / "cal_rep.json"

    good_json = json.dumps(
        {
            "correctness": 0.95,
            "relevance": 1.0,
            "faithfulness": 0.95,
            "completeness": 0.9,
            "unsupported_claim_rate": 0.05,
            "rationale": "Accurate and grounded.",
        }
    )
    # First run: case 1 succeeds, case 2 hits simulated RateLimitError -> infra_error
    chat1 = _ScriptedJudgeChat([good_json, _fake_rl_error()])
    j1 = PinnedLLMJudge(_judge_pin_cfg(), pinned_model=chat1, min_interval_s=0.0)
    rep1 = run_expanded_judge_calibration(
        j1, dataset_path=mini_path, checkpoint_path=cp_path, output_path=out_path, repo_root=Path(".")
    )
    assert rep1["evaluated_ok_cases"] == 1
    assert rep1["infra_error_cases"] == 1
    assert rep1["cost_usd"] == 0.0

    # Second run resumes: skips case 1, retries & completes case 2 with invalid JSON test first -> check resume!
    bad_json = "not valid json"
    chat2 = _ScriptedJudgeChat([bad_json])
    j2 = PinnedLLMJudge(_judge_pin_cfg(), pinned_model=chat2, min_interval_s=0.0)
    rep2 = run_expanded_judge_calibration(
        j2, dataset_path=mini_path, checkpoint_path=cp_path, output_path=out_path, repo_root=Path(".")
    )
    assert chat2.calls == 1
    assert rep2["evaluated_ok_cases"] == 1
    assert rep2["parse_or_schema_error_cases"] == 1
    assert rep2["infra_error_cases"] == 0
    assert rep2["structured_output_reliability"]["json_parse_success_rate"] == 0.5


def test_redbooks_audit_never_exposes_held_out_text(tmp_path: Path) -> None:
    out_rep = tmp_path / "rb_audit.json"
    rep = audit_redbooks_benchmark(
        repo_root=Path("."),
        output_path=out_rep,
        run_dev_semantic_audit=False,
    )
    assert rep["benchmark_review_status"] == "provisional_pending_independent_human_review"
    assert rep["held_out_locked"] is True
    assert rep["held_out_text_exposed_in_report"] is False
    assert rep["integrity_checks"]["pdf_anchors_verified"] is True
    assert rep["integrity_checks"]["cross_split_exact_text_overlap"] == 0

    raw_text = out_rep.read_text(encoding="utf-8")
    rb_manifest = json.loads(Path("configs/benchmarks/redbooks_eval.v1.json").read_text(encoding="utf-8"))
    for q in rb_manifest["questions"]:
        if q["split"] == "held_out":
            assert q["question"] not in raw_text
            assert q["reference_answer"] not in raw_text


def test_geval_parser_and_freeze_manifest(tmp_path: Path) -> None:
    parsed = parse_geval_json(
        '```json\n{"cot_steps_summary": "Version mismatch.", "technical_correctness_1_to_5": 2, "product_version_accuracy_1_to_5": 1, "procedural_completeness_1_to_5": 3}\n```'
    )
    assert parsed["technical_correctness"] == 0.25
    assert parsed["product_version_accuracy"] == 0.0
    assert parsed["procedural_completeness"] == 0.5
    assert parsed["composite_score"] == 0.25

    ds_path = tmp_path / "ds50.json"
    build_calibration_dataset_50(repo_root=Path("."), output_path=ds_path)
    geval_json = json.dumps(
        {
            "cot_steps_summary": "Checked version and steps.",
            "technical_correctness_1_to_5": 5,
            "product_version_accuracy_1_to_5": 5,
            "procedural_completeness_1_to_5": 5,
        }
    )
    chat = _ScriptedJudgeChat([geval_json] * 12)
    j = PinnedLLMJudge(_judge_pin_cfg(), pinned_model=chat, min_interval_s=0.0)
    geval_out = tmp_path / "geval.json"
    grep = run_geval_feasibility(
        repo_root=Path("."),
        judge=j,
        dataset_path=ds_path,
        calibration_report_path=tmp_path / "missing_cal.json",
        output_path=geval_out,
    )
    assert grep["sample_size"] == 12
    assert grep["ok_count"] == 12
    assert grep["cost_usd"] == 0.0

    # Dummy calibration & redbooks audit paths for freeze_methodology unit test
    cal_rep = tmp_path / "cal.json"
    cal_rep.write_text(
        json.dumps(
            {
                "held_out_excluded": True,
                "cost_usd": 0.0,
                "calibration_status": "provisional_pending_independent_human_review",
                "evaluated_ok_cases": 50,
                "total_cases": 50,
                "range_agreement": {"agreement_rate": 0.9},
                "binary_correctness_agreement": {"cohens_kappa": 0.8},
                "binary_faithfulness_agreement": {"cohens_kappa": 0.8},
                "structured_output_reliability": {"json_parse_success_rate": 1.0},
            }
        ),
        encoding="utf-8",
    )
    rb_rep = tmp_path / "rb.json"
    rb_rep.write_text(
        json.dumps(
            {
                "suite_id": "redbooks_eval_v1",
                "total_questions": 100,
                "benchmark_review_status": "provisional_pending_independent_human_review",
                "human_reviewed_count": 0,
                "pending_human_review_count": 100,
                "held_out_text_exposed_in_report": False,
                "integrity_checks": {
                    "pdf_anchors_verified": True,
                    "docling_v1_blank_benchmark_pages_count": 0,
                },
            }
        ),
        encoding="utf-8",
    )
    freeze = build_eval_methodology_freeze(
        repo_root=Path("."),
        calibration_report_path=cal_rep,
        redbooks_audit_path=rb_rep,
        geval_report_path=geval_out,
        output_path=tmp_path / "freeze.json",
    )
    assert freeze["primary_retrieval_metrics"] == ["hit_rate@k", "recall@k", "mrr@k", "ndcg@k"]
    assert freeze["held_out_policy"]["allow_held_out_access"] is False
    assert freeze["cost_usd"] == 0.0
