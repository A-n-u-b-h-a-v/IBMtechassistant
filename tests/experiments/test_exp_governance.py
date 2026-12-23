"""Offline unit and governance tests for TASK-EXP-01 (EXP-01A, EXP-01B, EXP-01C)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx
import pytest

from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.evaluation.circuit_breaker import ProviderQuotaCircuitOpenError
from techassist.evaluation.splits_guard import HeldOutAccessError, load_suite_questions
from techassist.evaluation.verify_eval_config import load_eval_config
from techassist.experiments.exp01a_retrieval import (
    client_weighted_rrf,
    corpus_aware_dedup,
    normalize_query_text,
)
from techassist.experiments.exp01b_abstention import (
    apply_deterministic_gate_to_rows,
    compute_evidence_support_signals,
    reconcile_techqa_fp_abstentions,
)
from techassist.experiments.gemini_decisions import (
    PINNED_DECISION_MODEL,
    DecisionResponseCache,
    GeminiDecisionsClient,
    GeminiDecisionsError,
    extract_choice_value,
    extract_expected_score,
    extract_noul_probability,
    noul_question,
)
from techassist.experiments.governance import (
    AdoptionDecision,
    ExperimentProposal,
    ExperimentResultSummary,
    register_codex_rejected_experiments,
)
from techassist.rag.models import RetrievedChunk

REPO_ROOT = Path(__file__).resolve().parents[2]


def _chunk(
    *,
    chunk_id: str,
    doc_id: str,
    rank: int = 1,
    score: float = 0.5,
    page: int | None = None,
    source_format: str = "txt",
) -> RetrievedChunk:
    return RetrievedChunk(
        rank=rank,
        score=score,
        chunk_id=chunk_id,
        doc_id=doc_id,
        evidence_id=f"{doc_id}#{chunk_id}",
        corpus_id="test_corpus",
        dataset_version="v1.1",
        source_format=source_format,  # type: ignore[arg-type]
        page=page,
        retrieval_mode="hybrid_rrf",
        pipeline_id="v1_baseline",
        config_sha256="a" * 64,
        page_content="Sample technical text for retrieval tests.",
    )


class TestExperimentGovernance:
    def test_proposal_and_codex_registry_models(self, tmp_path: Path) -> None:
        prop = ExperimentProposal(
            experiment_id="EXP-01A",
            track="retrieval",
            hypothesis="Granularity-safe dedup increases doc coverage.",
            single_variable_changed="dedup",
            primary_metrics=["hit_rate@8"],
        )
        dec = AdoptionDecision(
            experiment_id="EXP-01A",
            variant_id="dedup_pdf_page_doc1",
            status="adopted_candidate_for_v2",
            passes_dev_gate=True,
            passes_validation_gate=True,
            rationale="Passed dev and validation.",
        )
        summary = ExperimentResultSummary(
            proposal=prop,
            measured_metrics={"hit_rate@8": 0.6877},
            decision=dec,
        )
        assert summary.proposal.held_out_locked is True
        assert summary.decision.status == "adopted_candidate_for_v2"

        fake_codex = tmp_path / "codex_out"
        fake_codex.mkdir()
        (fake_codex / "techassist-v2-rerank-results.json").write_text('{"ok": false}', encoding="utf-8")
        out_reg = tmp_path / "reg.json"
        reg = register_codex_rejected_experiments(
            repo_root=tmp_path, codex_dir=fake_codex, output_path=out_reg
        )
        assert reg["default_pipeline_preserved"] == "v1_baseline"
        assert reg["held_out_locked"] is True
        assert len(reg["entries"]) >= 5
        assert out_reg.is_file()

    def test_held_out_remains_strictly_locked(self) -> None:
        cfg = load_eval_config(REPO_ROOT / "configs" / "eval.v1.yaml")
        with pytest.raises(HeldOutAccessError):
            load_suite_questions(cfg.suites["techqa_rag_eval_v1.1"], "held_out", repo_root=REPO_ROOT)


class TestExp01ARetrievalHelpers:
    def test_normalize_query_long_and_all(self) -> None:
        tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
        short_q = "Hi team,\nWhy does Error ABC123 occur in WAS V8.5?\nThanks,\nUser"
        d_long, _s_long, ch_long = normalize_query_text(short_q, mode="long_only", tokenizer=tok)
        assert ch_long is False
        assert d_long == short_q

        d_all, _s_all, ch_all = normalize_query_text(short_q, mode="normalize_all", tokenizer=tok)
        assert ch_all is True
        assert "Hi team" not in d_all
        assert "ABC123" in d_all

        huge_q = "ERROR CWWKZ0001E: Stack trace line.\n" + ("noise token filler word " * 350) + "\nHow to fix?"
        d_bounded, _, ch_huge = normalize_query_text(
            huge_q, mode="long_only", tokenizer=tok, max_dense_content_tokens=480
        )
        assert ch_huge is True
        assert tok.count_content_tokens(d_bounded) <= 480

    def test_corpus_aware_dedup_pdf_vs_non_pdf(self) -> None:
        pdf_pool = [
            _chunk(chunk_id="c1", doc_id="redbook.pdf", page=10, source_format="pdf", rank=1),
            _chunk(chunk_id="c2", doc_id="redbook.pdf", page=10, source_format="pdf", rank=2),
            _chunk(chunk_id="c3", doc_id="redbook.pdf", page=25, source_format="pdf", rank=3),
            _chunk(chunk_id="c4", doc_id="redbook.pdf", page=42, source_format="pdf", rank=4),
        ]
        ded_pdf = corpus_aware_dedup(pdf_pool, is_pdf_suite=True, final_limit=8)
        assert [c.chunk_id for c in ded_pdf] == ["c1", "c3", "c4"]

        txt_pool = [
            _chunk(chunk_id="t1", doc_id="docA", rank=1),
            _chunk(chunk_id="t2", doc_id="docA", rank=2),
            _chunk(chunk_id="t3", doc_id="docB", rank=3),
            _chunk(chunk_id="t4", doc_id="docC", rank=4),
        ]
        ded_txt = corpus_aware_dedup(txt_pool, is_pdf_suite=False, non_pdf_max_per_doc=1, final_limit=8)
        assert [c.chunk_id for c in ded_txt] == ["t1", "t3", "t4"]

    def test_client_weighted_rrf_deterministic_tie_break(self) -> None:
        d_hits = [_chunk(chunk_id="b_chunk", doc_id="d1", rank=1), _chunk(chunk_id="a_chunk", doc_id="d2", rank=2)]
        s_hits = [_chunk(chunk_id="a_chunk", doc_id="d2", rank=1), _chunk(chunk_id="b_chunk", doc_id="d1", rank=2)]
        fused = client_weighted_rrf(d_hits, s_hits, dense_weight=0.5, sparse_weight=0.5, rrf_k=60)
        # Equal RRF scores -> deterministic ascending chunk_id tie-break puts a_chunk first
        assert [c.chunk_id for c in fused] == ["a_chunk", "b_chunk"]


class TestExp01BAbstention:
    def test_4_vs_7_reconciliation_and_deterministic_gate(self) -> None:
        rows = [
            {"suite_id": "techqa", "question_id": "Q1", "is_unanswerable": False, "abstained": True, "gold_in_assembled_context": True, "reference_answer": "x", "cost_usd": 0.0},
            {"suite_id": "techqa", "question_id": "Q2", "is_unanswerable": False, "abstained": True, "gold_in_assembled_context": False, "reference_answer": "x", "cost_usd": 0.0},
            {"suite_id": "techqa", "question_id": "Q3", "is_unanswerable": False, "abstained": False, "gold_in_assembled_context": True, "reference_answer": "fix ssl cipher", "cost_usd": 0.0},
            {"suite_id": "techqa", "question_id": "Q4", "is_unanswerable": True, "abstained": False, "gold_in_assembled_context": None, "reference_answer": "", "cost_usd": 0.0},
        ]
        rec = reconcile_techqa_fp_abstentions(rows)
        assert rec["v1_fp_abstentions_total"] == 2
        assert rec["v1_fp_with_gold_in_assembled_context"] == 1
        assert rec["v1_fp_without_gold_in_assembled_context_retrieval_miss"] == 1
        assert rec["v1_fn_missed_abstentions"] == 1

        sig = compute_evidence_support_signals(
            question="How to fix ssl cipher?",
            chunk_texts=["Unrelated general overview text."],
            top1_retrieval_score=0.2,
        )
        assert sig["ctx_term_coverage"] == 0.0
        gated = apply_deterministic_gate_to_rows(
            [rows[3]],
            signals_by_qid={("techqa", "Q4"): sig},
            min_top1_score=0.35,
            min_keyword_overlap=0.15,
        )
        assert gated[0]["abstained"] is True


class TestGeminiDecisionsClient:
    def test_mocked_decide_cache_and_zero_output_tokens(self, tmp_path: Path) -> None:
        calls = {"count": 0}

        def handler(request: httpx.Request) -> httpx.Response:
            calls["count"] += 1
            assert request.headers.get("x-goog-api-key") == "dummy-test-key"
            return httpx.Response(
                200,
                json={
                    "answers": {
                        "ev": {"type": "noul", "noul": 0.91, "confidence": 0.91},
                        "rubric": {"type": "score", "score": 3.2},
                        "verdict": {"type": "choice", "choice": "pass"},
                    },
                    "usage": {"total_input_tokens": 50, "total_output_tokens": 0, "total_tokens": 50},
                },
            )

        with pytest.raises(GeminiDecisionsError):
            GeminiDecisionsClient(api_key="dummy-test-key", model_id="gemini-2.5-pro")

        cache = DecisionResponseCache(tmp_path / "dec.sqlite")
        client = GeminiDecisionsClient(
            api_key="dummy-test-key",
            model_id=PINNED_DECISION_MODEL,
            cache=cache,
            transport=httpx.MockTransport(handler),
        )
        res1 = client.decide(input_text="Sample input", questions={"ev": noul_question("Evident?")})
        res2 = client.decide(input_text="Sample input", questions={"ev": noul_question("Evident?")})
        assert calls["count"] == 1
        assert res1["from_cache"] is False
        assert res2["from_cache"] is True
        assert res1["output_tokens"] == 0
        assert extract_noul_probability(res1["answers"]["ev"]) == pytest.approx(0.91)
        assert extract_expected_score(res1["answers"]["rubric"], num_levels=5) == pytest.approx(0.8)
        assert extract_choice_value(res1["answers"]["verdict"]) == "pass"

    def test_circuit_breaker_trips_on_resource_exhausted_without_retry_after(self, tmp_path: Path) -> None:
        def err_handler(_request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                429,
                json={"error": {"status": "RESOURCE_EXHAUSTED", "message": "Quota exceeded"}},
            )

        client = GeminiDecisionsClient(
            api_key="dummy-test-key",
            model_id=PINNED_DECISION_MODEL,
            max_retries=0,
            transport=httpx.MockTransport(err_handler),
        )
        with pytest.raises(ProviderQuotaCircuitOpenError):
            client.decide(input_text="hi", questions={"q": noul_question("Test?")})
        assert client.breaker.is_open is True
        with pytest.raises(ProviderQuotaCircuitOpenError):
            client.decide(input_text="other", questions={"q": noul_question("Test2?")})

    def test_generated_experiment_reports_respect_constraints(self) -> None:
        exp_dir = REPO_ROOT / "reports" / "experiments"
        if not exp_dir.is_dir():
            pytest.skip("Experiment reports directory not generated yet.")
        for fname in ("exp01a_retrieval_v1.json", "exp01b_abstention_v1.json", "exp01c_gemini_decisions_v1.json"):
            fpath = exp_dir / fname
            if not fpath.is_file():
                continue
            data: dict[str, Any] = json.loads(fpath.read_text(encoding="utf-8"))
            assert data.get("held_out_locked") is True
            assert data.get("held_out_accessed", False) is False
            assert float(data.get("cost_usd", -1.0)) == 0.0
