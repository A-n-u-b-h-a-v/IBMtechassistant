"""Unit tests for deterministic retrieval/component metrics, annotation gates, and split/corpus guards."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from langchain_core.documents import Document

from techassist.evaluation.metrics import (
    aggregate_retrieval_metrics,
    compute_abstention_prf1,
    compute_chunk_coverage_metrics,
    compute_citation_metrics,
    compute_latency_percentiles,
    compute_parsing_metrics,
    compute_product_version_accuracy,
    compute_token_f1_em,
    evaluate_retrieval_for_question,
)
from techassist.evaluation.models import (
    EvalConfig,
    EvalQuestion,
    EvalSuiteConfig,
    PerQuestionResult,
)
from techassist.evaluation.splits_guard import (
    CorpusIsolationError,
    HeldOutAccessError,
    assert_corpus_isolated,
    assert_split_allowed,
    load_suite_questions,
    sample_representative_dev,
)


def test_deterministic_retrieval_metrics_and_aggregation() -> None:
    q = EvalQuestion(
        question_id="Q1",
        suite_id="techqa_rag_eval_v1.1",
        split="dev",
        question="What is MAX_CONNECTIONS?",
        reference_doc_ids=["d1.txt", "d3.txt"],
    )
    # Relevant docs ranked at positions 2 and 4 -> MRR@5 = 0.5, Recall@3 = 0.5, Recall@5 = 1.0
    m = evaluate_retrieval_for_question(
        q,
        retrieved_doc_ids=["d0.txt", "d1.txt", "d2.txt", "d3.txt", "d4.txt"],
        retrieved_pages=[("d0.txt", None), ("d1.txt", None), ("d2.txt", None), ("d3.txt", None), ("d4.txt", None)],
        ks=[1, 3, 5],
    )
    assert m["hit_rate@1"] == 0.0
    assert m["hit_rate@3"] == 1.0
    assert m["recall@3"] == 0.5
    assert m["recall@5"] == 1.0
    assert m["mrr@5"] == 0.5
    assert m["precision@5"] == 0.4
    assert 0.5 < m["ndcg@5"] < 1.0

    agg = aggregate_retrieval_metrics([m, {}])
    assert agg["recall@5"] == 1.0


def test_page_level_retrieval_metrics_distinguish_pages() -> None:
    q = EvalQuestion(
        question_id="RB1",
        suite_id="redbooks_eval_v1",
        split="dev",
        question="DataPower quiesce version?",
        reference_doc_ids=["dp.pdf"],
        reference_pages=[("dp.pdf", 98)],
    )
    m = evaluate_retrieval_for_question(
        q,
        retrieved_doc_ids=["dp.pdf", "dp.pdf"],
        retrieved_pages=[("dp.pdf", 12), ("dp.pdf", 98)],
        ks=[1, 3],
    )
    assert m["hit_rate@1"] == 0.0
    assert m["hit_rate@3"] == 1.0
    assert m["mrr@3"] == 0.5


def test_parsing_and_chunk_coverage_metrics() -> None:
    docs = [
        Document(
            page_content="DB2 bufferpool tuning uses TPCDDATABP.",
            metadata={"doc_id": "a.pdf", "source_format": "pdf", "evidence_id": "a.pdf#page=10", "page": 10},
        ),
        Document(
            page_content="   ",
            metadata={"doc_id": "a.pdf", "source_format": "pdf", "evidence_id": "a.pdf#page=11", "page": 11, "blank_page": True},
        ),
    ]
    pm = compute_parsing_metrics(docs)
    assert pm["document_count"] == 2
    assert pm["evidence_preservation_rate"] == 1.0
    assert pm["blank_page_count"] == 1

    chunks = [
        Document(page_content="DB2 bufferpool tuning uses TPCDDATABP.", metadata={"evidence_id": "a.pdf#page=10", "chunk_content_tokens": 9}),
        Document(page_content="Extra paragraph.", metadata={"evidence_id": "a.pdf#page=10", "chunk_content_tokens": 4}),
    ]
    cm = compute_chunk_coverage_metrics(chunks, reference_snippets=["TPCDDATABP", "missing snippet"])
    assert cm["fragmentation_ratio"] == 2.0
    assert cm["evidence_coverage"] == 0.5


def test_annotation_gated_metrics_and_latency_cache_exclusion() -> None:
    base = {
        "run_id": "r1",
        "eval_version": "v1",
        "dataset_version": "v1.1",
        "suite_id": "s1",
        "split": "dev",
        "condition": "v1_baseline",
        "pipeline_config_sha256": "a" * 64,
        "prompt_hash": "b" * 64,
        "context_hash": "c" * 64,
        "model_id": "command-a-2",
        "recorded_at": "2026-12-06T00:00:00Z",
    }
    # No unanswerable labels -> abstention metric must return None.
    r_no_labels = [
        PerQuestionResult(question_id="q1", answer="Answer [S1]", total_latency_ms=1000.0, **base)
    ]
    assert compute_abstention_prf1(r_no_labels) is None
    assert compute_product_version_accuracy(r_no_labels) is None

    # With unanswerable + product_version_tag labels + cached/infra exclusions:
    r_mixed = [
        PerQuestionResult(
            question_id="q1",
            answer="INSUFFICIENT_EVIDENCE: missing.",
            abstained=True,
            is_unanswerable=True,
            from_cache=True,
            total_latency_ms=1.0,
            **base,
        ),
        PerQuestionResult(
            question_id="q2",
            answer="RMI is deprecated in WAS V8.5 [S1].",
            abstained=False,
            is_unanswerable=False,
            product_version_tag="WAS V8.5",
            from_cache=False,
            total_latency_ms=1500.0,
            **base,
        ),
        PerQuestionResult(
            question_id="q3",
            answer="",
            completion_status="infra_error",
            failure_category="infra_rate_limit",
            total_latency_ms=200.0,
            **base,
        ),
    ]
    abst = compute_abstention_prf1(r_mixed)
    assert abst is not None and abst["f1"] == 1.0
    assert compute_product_version_accuracy(r_mixed) == 1.0

    # Latency stats MUST exclude cached (1.0 ms) and infra_error (200.0 ms) -> only 1500.0 ms measured.
    lat = compute_latency_percentiles(r_mixed)
    assert lat["measured_uncached_count"] == 1
    assert lat["excluded_cached_count"] == 1
    assert lat["p50_ms"] == 1500.0

    f1, em = compute_token_f1_em("IBM WebSphere V8.5", "IBM WebSphere V8.5")
    assert f1 == 1.0 and em == 1.0
    cprec, ccov = compute_citation_metrics(["d1.txt"], ["d1.txt#p1"], ["d1.txt"], ["d1.txt#p1"])
    assert cprec == 1.0 and ccov == 1.0


def _load_eval_config(path: Path) -> EvalConfig:
    return EvalConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def test_held_out_lock_corpus_isolation_and_real_suite_loaders() -> None:
    cfg = _load_eval_config(Path("configs/eval.v1.yaml"))
    tq_suite: EvalSuiteConfig = cfg.suites["techqa_rag_eval_v1.1"]

    with pytest.raises(HeldOutAccessError, match="held_out split is locked"):
        assert_split_allowed(tq_suite, "held_out")

    with pytest.raises(HeldOutAccessError):
        load_suite_questions(tq_suite, "held_out")

    with pytest.raises(CorpusIsolationError, match="requires isolated corpus"):
        assert_corpus_isolated(tq_suite, target_corpus_id="ibm_watsonx_docs_qa_corpus")

    # Dev loading works for all three benchmark suites.
    rb_dev = load_suite_questions(cfg.suites["redbooks_eval_v1"], "dev")
    assert len(rb_dev) == 40
    sample = sample_representative_dev(rb_dev, 12, seed=42)
    assert len(sample) == 12
    assert len({q.category for q in sample}) == 6


def test_aggregate_citation_metrics_reports_uncited_denominators() -> None:
    from techassist.evaluation.metrics import aggregate_citation_metrics

    agg = aggregate_citation_metrics([
        {"reference_doc_ids": ["D1"], "cited_doc_ids": ["D1"], "invalid_citation_refs": []},
        {"reference_doc_ids": ["D2"], "cited_doc_ids": [], "invalid_citation_refs": []},
    ])
    assert agg["total_answers_with_gold_docs"] == 2
    assert agg["answers_with_citations"] == 1
    assert agg["uncited_answer_count"] == 1
    assert agg["citation_coverage"] == 0.5
    assert agg["macro_citation_doc_precision"] == 1.0
    assert agg["micro_citation_doc_precision"] == 1.0
