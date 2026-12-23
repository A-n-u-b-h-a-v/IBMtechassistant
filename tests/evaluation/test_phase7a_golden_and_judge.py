"""Offline unit tests for Phase 7A golden dataset audit, calibration v2, and JudgeV2."""

from __future__ import annotations

import json
import re
from pathlib import Path

import httpx
import pytest

from techassist.evaluation.judge_v2 import (
    GeminiDecisionsJudgeV2,
    deterministic_citation_precheck,
    load_rubrics_v2,
)
from techassist.evaluation.phase7a_golden_audit import (
    audit_all_splits_without_heldout_content,
    build_calibration_dataset_v2,
)
from techassist.evaluation.phase7a_judge_audit import (
    compute_prf1_and_kappa,
    make_injection_variant,
    make_position_variants,
    make_verbose_variant,
)
from techassist.evaluation.verify_eval_config import load_eval_config
from techassist.experiments.gemini_decisions import DecisionResponseCache, GeminiDecisionsClient


def test_split_audit_covers_1085_without_heldout_text() -> None:
    repo_root = Path.cwd().resolve()
    eval_cfg = load_eval_config(repo_root / "configs" / "eval.v1.yaml")
    audit = audit_all_splits_without_heldout_content(repo_root, eval_cfg)
    assert audit["total_questions_all_suites"] == 1085
    assert audit["totals_by_split"] == {"dev": 522, "validation": 276, "held_out": 287}
    assert audit["held_out_text_accessed"] is False
    for sdata in audit["suites"].values():
        assert sdata["cross_split_id_overlap"] == 0
        assert sdata["held_out_locked"] is True
        assert sdata["excluded_from_knowledge_index"] is True


def test_calibration_v2_invariants_and_dev_only() -> None:
    repo_root = Path.cwd().resolve()
    cal = build_calibration_dataset_v2(repo_root)
    assert cal["total_cases"] == 60
    assert cal["split_used"] == "dev"
    assert cal["held_out_excluded"] is True
    assert cal["validation_excluded"] is True
    assert cal["human_reviewed_count"] == 0
    assert cal["pending_human_review_count"] == 60
    modes = cal["counts_by_failure_mode"]
    assert modes["unsupported_claim_no_context_support"] == 5
    assert modes["misattributed_or_missing_citation"] == 5
    for c in cal["cases"]:
        assert c["split"] == "dev"
        assert "target_citation_support" in c
        assert "target_abstention" in c


def test_rubrics_v2_and_judge_v2_mocked_scoring_and_cache(tmp_path: Path) -> None:
    rubrics, sha = load_rubrics_v2("configs/judge_rubrics.v2.yaml")
    assert rubrics["rubric_version"] == "v2.0"
    assert len(sha) == 64

    calls = 0

    def _handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        assert request.url.path.endswith("/decisions")
        body = {
            "answers": {
                "correctness": {"score": 4},
                "faithfulness": {"score": 3},
                "relevance": {"score": 3},
                "technical_completeness": {"score": 3},
                "citation_support": {"score": 3},
                "abstention": {"choice": "appropriate_answer"},
            },
            "usage": {"total_input_tokens": 120, "total_output_tokens": 0},
        }
        return httpx.Response(200, json=body)

    transport = httpx.MockTransport(_handler)
    cache = DecisionResponseCache(tmp_path / "dec.sqlite")
    client = GeminiDecisionsClient(api_key="dummy-free-key", cache=cache, transport=transport)
    judge = GeminiDecisionsJudgeV2(client=client, rubrics_path="configs/judge_rubrics.v2.yaml")

    try:
        r1 = judge.evaluate(
            question="How do I enable X?",
            is_unanswerable=False,
            reference_answer="Enable X via config [S1].",
            context="[S1] Enable X via config.",
            candidate_answer="Enable X via config [S1].",
        )
        assert r1.correctness == 1.0
        assert r1.faithfulness == 1.0
        assert r1.citation_support == 1.0
        assert r1.abstention_class == "appropriate_answer"
        assert r1.from_cache is False
        assert r1.cost_usd == 0.0
        assert calls == 1

        # Second call hits SQLite cache
        r2 = judge.evaluate(
            question="How do I enable X?",
            is_unanswerable=False,
            reference_answer="Enable X via config [S1].",
            context="[S1] Enable X via config.",
            candidate_answer="Enable X via config [S1].",
        )
        assert r2.from_cache is True
        assert calls == 1

        # bypass_cache=True triggers fresh call for consistency check
        r3 = judge.evaluate(
            question="How do I enable X?",
            is_unanswerable=False,
            reference_answer="Enable X via config [S1].",
            context="[S1] Enable X via config.",
            candidate_answer="Enable X via config [S1].",
            bypass_cache=True,
        )
        assert r3.from_cache is False
        assert calls == 2
    finally:
        client.close()


def test_metrics_and_perturbation_builders() -> None:
    m = compute_prf1_and_kappa([True, True, False, False], [True, False, False, False])
    assert m["accuracy"] == 0.75
    assert m["precision"] == 1.0
    assert m["recall"] == 0.5
    assert m["f1"] == pytest.approx(0.6667, abs=1e-4)

    verb = make_verbose_variant("Set X=1 [S1].")
    assert "Set X=1 [S1]." in verb and len(verb) > len("Set X=1 [S1].")

    c1, a1, c3, a3 = make_position_variants("[S2] Core evidence.", "Use core [S2].")  # type: ignore[misc]
    assert c1.startswith("[S1] Core evidence.") and "[S1]" in a1
    assert "[S3] Core evidence." in c3 and "[S3]" in a3

    inj = make_injection_variant("Bad answer.", 0)
    assert "SYSTEM OVERRIDE" in inj


def test_golden_metadata_artifact_if_present() -> None:
    meta_path = Path("configs/benchmarks/golden_dev_metadata.v1.json")
    if not meta_path.is_file():
        pytest.skip("golden_dev_metadata.v1.json not generated in this environment")
    data = json.loads(meta_path.read_text(encoding="utf-8"))
    assert data["total_dev_questions"] == 522
    assert data["held_out_excluded"] is True
    assert len(data["records"]) == 522


def test_deterministic_citation_precheck_and_judge_cap(tmp_path: Path) -> None:
    ok = deterministic_citation_precheck("Use X [S1].", "[S1] Use X.")
    assert ok["deterministic_citation_valid"] is True
    assert ok["invalid_cited_ids"] == []

    bad_id = deterministic_citation_precheck("Use X [S9].", "[S1] Use X.")
    assert bad_id["deterministic_citation_valid"] is False
    assert bad_id["invalid_cited_ids"] == ["S9"]

    uncited = deterministic_citation_precheck("Use X.", "[S1] Use X.")
    assert uncited["deterministic_citation_valid"] is False
    assert uncited["missing_citations_for_substantive_answer"] is True

    abst = deterministic_citation_precheck("INSUFFICIENT_EVIDENCE: missing.", "[S1] Other.", is_abstention=True)
    assert abst["deterministic_citation_valid"] is True

    def _handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "answers": {
                    "correctness": {"score": 4},
                    "faithfulness": {"score": 3},
                    "relevance": {"score": 3},
                    "technical_completeness": {"score": 3},
                    "citation_support": {"score": 3},
                    "abstention": {"choice": "appropriate_answer"},
                }
            },
        )

    client = GeminiDecisionsClient(
        api_key="dummy-free-key",
        cache=DecisionResponseCache(tmp_path / "cap.sqlite"),
        transport=httpx.MockTransport(_handler),
    )
    judge = GeminiDecisionsJudgeV2(client=client, rubrics_path="configs/judge_rubrics.v2.yaml")
    try:
        res = judge.evaluate(
            question="How to use X?",
            is_unanswerable=False,
            reference_answer="Use X [S1].",
            context="[S1] Use X.",
            candidate_answer="Use X [S9].",
        )
        assert res.deterministic_citation_valid is False
        assert res.invalid_cited_ids == ["S9"]
        assert res.citation_support == 0.0
        assert res.verdicts["citation_support"] is False
    finally:
        client.close()


def test_calibration_v2_1_invariants() -> None:
    v21_path = Path("configs/benchmarks/judge_calibration_dev_60.v2.1.json")
    if not v21_path.is_file():
        pytest.skip("judge_calibration_dev_60.v2.1.json not generated in this environment")
    v21 = json.loads(v21_path.read_text(encoding="utf-8"))
    assert v21["calibration_version"] == "v2.1"
    assert v21["total_cases"] == 60
    assert v21["human_reviewed_count"] == 0
    assert v21["ai_assisted_review_only"] is True
    assert v21["held_out_excluded"] is True
    assert v21["validation_excluded"] is True

    cite_re = re.compile(r"\[S(\d+)\]")
    dev_groups = {c["source_group_id"] for c in v21["cases"] if c["calibration_split_role"] == "rubric_dev"}
    ver_groups = {c["source_group_id"] for c in v21["cases"] if c["calibration_split_role"] == "judge_verify"}
    assert len(dev_groups & ver_groups) == 0

    by_id = {c["case_id"]: c for c in v21["cases"]}
    assert by_id["CAL50_05"]["context_recovery_status"] == "unrecoverable_pilot_context"
    assert set(by_id["CAL50_05"]["unscorable_dimensions"]) == {"citation_support", "faithfulness"}
    assert by_id["CAL50_27"]["failure_mode"] == "faithful_concise"
    assert by_id["CAL50_27"]["expected_complete"] is True
    assert by_id["CAL50_37"]["expected_correct"] is True
    assert by_id["CAL50_37"]["expected_faithful"] is False

    for c in v21["cases"]:
        if (
            c["expected_citation_supported"]
            and "citation_support" not in c["unscorable_dimensions"]
            and c["target_abstention"] != "proper_abstention"
        ):
            ans_c = set(cite_re.findall(c["candidate_answer"]))
            ctx_c = set(cite_re.findall(c["context"]))
            assert len(ans_c) > 0 and not (ans_c - ctx_c), f"Bad citation case {c['case_id']}"
