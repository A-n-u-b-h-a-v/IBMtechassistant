"""Offline tests for TASK-BASE-02 baseline report, stats helpers, and circuit breaker."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from openai import RateLimitError

from techassist.evaluation.baseline_stats import (
    classify_failure_tags,
    compute_paired_comparison,
    exact_mcnemar_pvalue,
    paired_bootstrap_ci,
    paired_permutation_pvalue,
)
from techassist.evaluation.circuit_breaker import (
    ProviderCircuitBreaker,
    ProviderQuotaCircuitOpenError,
    is_persistent_provider_limit,
    is_rate_limit_without_retry_after,
)
from techassist.evaluation.verify_report import verify_baseline_report

REPO_ROOT = Path(__file__).resolve().parents[2]


def _make_429(body_text: str, *, retry_after: str | None = None) -> RateLimitError:
    headers = {"Retry-After": retry_after} if retry_after is not None else {}
    req = httpx.Request("POST", "http://127.0.0.1:3001/v1/chat/completions")
    resp = httpx.Response(429, headers=headers, json={"error": {"message": body_text}}, request=req)
    return RateLimitError(body_text, response=resp, body={"error": {"message": body_text}})


class TestProviderCircuitBreaker:
    def test_persistent_provider_limit_trips_immediately(self) -> None:
        exc = _make_429(
            "Error code: 429 - {'cause': 'provider_limit', "
            "'message': 'All available keys hit provider free limits right now'}"
        )
        assert is_persistent_provider_limit(exc) is True
        assert is_rate_limit_without_retry_after(exc) is True

        breaker = ProviderCircuitBreaker(
            provider="freellmapi",
            model_id="gemma-4-31b",
            consecutive_limit_threshold=3,
            trip_immediately_on_provider_limit=True,
        )
        assert breaker.is_open is False
        tripped = breaker.record_failure(exc)
        assert tripped is True
        assert breaker.is_open is True

        with pytest.raises(ProviderQuotaCircuitOpenError) as exc_info:
            breaker.check_allowed()
        assert exc_info.value.model_id == "gemma-4-31b"
        snap = breaker.snapshot()
        assert snap["state"] == "open"
        assert snap["skipped_dispatches"] == 1
        assert snap["tripped_reason"] == "persistent_provider_limit_without_retry_after"

    def test_retry_after_header_prevents_circuit_trip(self) -> None:
        exc = _make_429(
            "provider_limit temporary cooldown",
            retry_after="12",
        )
        assert is_persistent_provider_limit(exc) is False
        assert is_rate_limit_without_retry_after(exc) is False

        breaker = ProviderCircuitBreaker(
            provider="freellmapi",
            model_id="gemma-4-31b",
            consecutive_limit_threshold=2,
            trip_immediately_on_provider_limit=True,
        )
        for _ in range(5):
            assert breaker.record_failure(exc) is False
        assert breaker.is_open is False
        breaker.check_allowed()

    def test_consecutive_429_without_retry_after_threshold_and_success_reset(self) -> None:
        exc = _make_429("Generic rate limit without header")
        breaker = ProviderCircuitBreaker(
            provider="freellmapi",
            model_id="sensenova-6.8-flash-lite",
            consecutive_limit_threshold=3,
            trip_immediately_on_provider_limit=True,
        )
        assert breaker.record_failure(exc) is False
        assert breaker.record_failure(exc) is False
        breaker.record_success()
        assert breaker.snapshot()["consecutive_failures"] == 0

        assert breaker.record_failure(exc) is False
        assert breaker.record_failure(exc) is False
        assert breaker.record_failure(exc) is True
        assert breaker.is_open is True
        assert breaker.snapshot()["tripped_reason"] == "consecutive_429_without_retry_after>=3"


class TestBaselineStats:
    def test_paired_bootstrap_and_permutation_deterministic(self) -> None:
        deltas = [1.0, 0.0, 1.0, -1.0, 1.0, 1.0, 0.0, 1.0]
        r1 = paired_bootstrap_ci(deltas, n_resamples=1000, seed=42)
        r2 = paired_bootstrap_ci(deltas, n_resamples=1000, seed=42)
        assert r1 == r2
        assert r1["n"] == 8
        assert r1["wins"] == 5
        assert r1["ties"] == 2
        assert r1["losses"] == 1
        assert float(r1["ci95_low"]) <= float(r1["mean_delta"]) <= float(r1["ci95_high"])

        p_val = paired_permutation_pvalue(deltas, n_resamples=1000, seed=42)
        assert p_val is not None
        assert 0.0 < p_val <= 1.0

    def test_mcnemar_and_binary_paired_comparison(self) -> None:
        # Discordant: b=19 V1-only wins, c=14 V0-only wins
        p = exact_mcnemar_pvalue(19, 14)
        assert abs(p - 0.48685) < 1e-4

        v0 = {f"q{i}": 0.0 for i in range(10)}
        v1 = {f"q{i}": 1.0 if i < 6 else 0.0 for i in range(10)}
        comp = compute_paired_comparison(v0, v1, binary_metric=True)
        assert comp["mcnemar_b_v1_only"] == 6
        assert comp["mcnemar_c_v0_only"] == 0
        assert comp["mcnemar_p_value"] < 0.05

    def test_classify_failure_tags_separates_infra_and_quality(self) -> None:
        infra_rec = {"completion_status": "infra_error", "failure_category": "infra_rate_limit"}
        assert classify_failure_tags(infra_rec) == ["infra_rate_limit"]

        qual_rec = {
            "completion_status": "complete",
            "condition": "v1_baseline",
            "is_unanswerable": False,
            "abstained": True,
            "gold_in_retrieved": True,
            "gold_in_assembled_context": True,
            "retrieved_doc_ids": ["d1", "d1", "d2"],
            "citation_doc_precision": 0.5,
            "invalid_citation_refs": ["S9"],
        }
        tags = classify_failure_tags(qual_rec)
        assert "false_positive_abstention" in tags
        assert "invalid_citation_marker" in tags
        assert "distractor_or_wrong_doc_citation" in tags
        assert "context_fragmentation_suspected" in tags


class TestVerifyBaselineReport:
    def test_actual_durable_report_verifies_read_only_with_option2_invariants(self) -> None:
        rep_path = REPO_ROOT / "reports" / "baseline_v0_v1.json"
        if not rep_path.is_file():
            pytest.skip("reports/baseline_v0_v1.json not generated yet.")

        before_bytes = rep_path.read_bytes()
        before_sha = hashlib.sha256(before_bytes).hexdigest()

        ok, errs, summary = verify_baseline_report(rep_path, repo_root=REPO_ROOT)
        assert ok is True, f"Verification errors: {errs}"
        assert errs == []
        assert summary["verified"] is True

        # Strictly read-only invariant
        assert hashlib.sha256(rep_path.read_bytes()).hexdigest() == before_sha

        data: dict[str, Any] = json.loads(before_bytes.decode("utf-8"))
        assert data["semantic_evaluation_status"] == "incomplete_provider_quota_blocked"
        assert data["cost_usd"] == 0.0
        assert data["held_out_locked"] is True
        assert data["held_out_accessed"] is False
        assert data["v2_optimizations_implemented"] is False
        assert data["deepeval_installed"] is False

        # Stage 1 Pooled Hit@8 CI includes zero + 3 TechQA >512-token failures in denominator
        p8 = data["official_pooled_hit8_summary"]
        assert abs(p8["v0_hit_rate_8"] - 0.6547) < 1e-4
        assert abs(p8["v1_hit_rate_8"] - 0.6697) < 1e-4
        assert p8["ci_includes_zero"] is True
        assert p8["ci95_low"] <= 0.0 <= p8["ci95_high"]

        tq_v1 = data["stage1_retrieval_summary"]["official_benchmarks"]["techqa_rag_eval_v1.1"][
            "conditions"
        ]["v1_baseline"]
        assert tq_v1["query_token_limit_failures_total"] == 3
        assert tq_v1["answerable_evaluated"] == 306
        assert tq_v1["answerable_retrievable_within_512_tokens"] == 304

        # Stage 2 control & oracle limitations
        assert "no-context grounded control" in data["closed_book_label"].lower()
        assert data["oracle_context_limitations"]["reliable_generation_upper_bound"] is False

        # Stage 3 exact 288 judge reconciliation & blocked Ragas
        s3 = data["stage3_semantic_summary"]
        rel = s3["overall_judge_reliability"]
        assert rel["total_expected"] == 288
        assert rel["attempted"] == 171
        assert rel["scored_ok"] == 102
        assert rel["parse_error_count"] == 0
        assert rel["truncated_count"] == 4
        assert rel["infra_error_count"] == 65
        assert rel["unattempted_count"] == 117
        assert (
            rel["scored_ok"]
            + rel["parse_error_count"]
            + rel["truncated_count"]
            + rel["infra_error_count"]
            + rel["skipped_incomplete_stage2"]
            + rel["unattempted_count"]
            == 288
        )

        for sec in ("official_benchmarks", "provisional_benchmarks"):
            for sub_by_cond in s3["ragas_evaluation"][sec].values():
                for sub in sub_by_cond.values():
                    assert sub["status"] == "infra_rate_limit_blocked"
                    assert sub["scores"] == {}

        # Redbooks must remain provisional and separate
        assert data["benchmark_classification"]["provisional_pending_human_review"] == [
            "redbooks_eval_v1"
        ]
        assert data["matched_v0_v1_analysis"]["by_suite"]
        assert data["task_exp_01_proposal"]["experiments"]

    def test_verify_report_rejects_tampered_and_imputed_reports(self, tmp_path: Path) -> None:
        src = REPO_ROOT / "reports" / "baseline_v0_v1.json"
        if not src.is_file():
            pytest.skip("reports/baseline_v0_v1.json not generated yet.")
        base = json.loads(src.read_text(encoding="utf-8"))

        # 1. Reject imputed 0.0 scores on blocked Ragas sub-run
        bad1 = copy.deepcopy(base)
        bad1["stage3_semantic_summary"]["ragas_evaluation"]["official_benchmarks"][
            "techqa_rag_eval_v1.1"
        ]["v0_naive"]["scores"] = {"faithfulness": 0.0}
        p1 = tmp_path / "bad_imputed_ragas.json"
        p1.write_text(json.dumps(bad1), encoding="utf-8")
        ok1, errs1, _ = verify_baseline_report(p1, repo_root=REPO_ROOT)
        assert ok1 is False
        assert any("empty scores" in e for e in errs1)

        # 2. Reject broken 288 reconciliation sum
        bad2 = copy.deepcopy(base)
        bad2["stage3_semantic_summary"]["overall_judge_reliability"]["unattempted_count"] = 99
        p2 = tmp_path / "bad_reconcile.json"
        p2.write_text(json.dumps(bad2), encoding="utf-8")
        ok2, errs2, _ = verify_baseline_report(p2, repo_root=REPO_ROOT)
        assert ok2 is False
        assert any("288" in e for e in errs2)

        # 3. Reject held_out access & nonzero cost & secret leakage
        bad3 = copy.deepcopy(base)
        bad3["held_out_accessed"] = True
        bad3["cost_usd"] = 1.25
        bad3["leaked"] = "sk-abcdef0123456789abcdef"
        p3 = tmp_path / "bad_policy.json"
        p3.write_text(json.dumps(bad3), encoding="utf-8")
        ok3, errs3, _ = verify_baseline_report(p3, repo_root=REPO_ROOT)
        assert ok3 is False
        assert any("held_out_accessed" in e for e in errs3)
        assert any("cost_usd" in e for e in errs3)
        assert any("secret material" in e.lower() for e in errs3)
