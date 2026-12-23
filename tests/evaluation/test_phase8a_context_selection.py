"""Offline unit tests for Phase 8A controlled context-selection ablation."""

from __future__ import annotations

from techassist.evaluation.phase8a_context_selection import (
    _sha256_text,
    compute_abstention_prf,
    compute_low_faithfulness_non_abstained_rate,
    select_promising_configs,
)
from techassist.indexing.rerankers import dedup_ranked_chunks
from techassist.rag.models import RetrievedChunk


def _chunk(cid: str, doc_id: str, rank: int, text: str, *, page: int | None = None) -> RetrievedChunk:
    return RetrievedChunk(
        chunk_id=cid,
        doc_id=doc_id,
        evidence_id=f"ev_{cid}",
        corpus_id="techqa",
        dataset_version="v1.1",
        source_format="html",
        retrieval_mode="hybrid_rrf",
        config_sha256="a" * 64,
        pipeline_id="v2",
        rank=rank,
        score=1.0 / rank,
        page_content=text,
        page=page,
    )


def test_dedup_ranked_chunks_caps_and_uncapped_exact_duplicate_removal() -> None:
    """Verify max_per_doc=1, 2, 3, None (uncapped + exact dup removal) and pdf_page_dedup unchanged."""
    chunks = [
        _chunk("c1", "docA", 1, "Step 1: open console."),
        _chunk("c2", "docA", 2, "Step 1:   open console."),  # whitespace-normalized exact dup
        _chunk("c3", "docA", 3, "Step 2: check logs."),
        _chunk("c4", "docA", 4, "Step 3: restart node."),
        _chunk("c5", "docA", 5, "Step 4: verify port."),
        _chunk("c6", "docB", 6, "DocB info."),
    ]
    assert [c.chunk_id for c in dedup_ranked_chunks(chunks, max_per_doc=1, top_k=8)] == ["c1", "c6"]
    assert [c.chunk_id for c in dedup_ranked_chunks(chunks, max_per_doc=2, top_k=8)] == ["c1", "c3", "c6"]
    assert [c.chunk_id for c in dedup_ranked_chunks(chunks, max_per_doc=3, top_k=8)] == ["c1", "c3", "c4", "c6"]
    # Uncapped removes exact dup c2, keeps all 4 distinct chunks from docA + c6 from docB
    assert [c.chunk_id for c in dedup_ranked_chunks(chunks, max_per_doc=None, top_k=8)] == [
        "c1",
        "c3",
        "c4",
        "c5",
        "c6",
    ]

    # PDF page-aware dedup remains unchanged
    pdf_chunks = [
        _chunk("p1", "rb1", 1, "Page 10 chunk A", page=10),
        _chunk("p2", "rb1", 2, "Page 10 chunk B", page=10),
        _chunk("p3", "rb1", 3, "Page 11 chunk A", page=11),
    ]
    assert [c.chunk_id for c in dedup_ranked_chunks(pdf_chunks, max_per_doc=1, pdf_page_dedup=True, top_k=8)] == [
        "p1",
        "p3",
    ]


def test_select_promising_configs_balances_retrieval_and_packed_evidence() -> None:
    """Verify composite selection considers MRR, Recall, and packed evidence, not Hit@8 alone."""
    stage1_off = {
        "v2_doc2": {
            "retrieval": {"hit_rate@8": 0.80, "mrr@8": 0.65, "recall@8": 0.72},
            "gold_in_assembled_context_rate": 0.80,
        },
        "v2_doc3": {
            "retrieval": {"hit_rate@8": 0.78, "mrr@8": 0.66, "recall@8": 0.74},
            "gold_in_assembled_context_rate": 0.78,
        },
        "v2_uncapped": {
            "retrieval": {"hit_rate@8": 0.74, "mrr@8": 0.60, "recall@8": 0.68},
            "gold_in_assembled_context_rate": 0.72,
        },
    }
    assert select_promising_configs(stage1_off, k=2) == ["v2_doc2", "v2_doc3"]


def test_abstention_prf_and_low_faithfulness_non_abstained_rate() -> None:
    """Verify abstention precision/recall/F1 and unsupported claim rate calculations."""
    prf = compute_abstention_prf(tp=6, fp=2, fn=4)
    assert prf["abstention_precision"] == 0.75
    assert prf["abstention_recall"] == 0.6
    assert prf["abstention_f1"] == 0.6667

    rows = [
        {"suite_id": "s1", "question_id": "q1", "completion_status": "complete", "abstained": False},
        {"suite_id": "s1", "question_id": "q2", "completion_status": "complete", "abstained": False},
        {"suite_id": "s1", "question_id": "q3", "completion_status": "complete", "abstained": True},  # excluded
    ]
    j_map = {
        ("v2_doc2", "s1", "q1"): {"eval_status": "ok", "faithfulness": 0.90},
        ("v2_doc2", "s1", "q2"): {"eval_status": "ok", "faithfulness": 0.40},  # < 0.67 unsupported
        ("v2_doc2", "s1", "q3"): {"eval_status": "ok", "faithfulness": 0.20},
    }
    assert compute_low_faithfulness_non_abstained_rate(rows, j_map, "v2_doc2") == 0.5
    assert _sha256_text("abc") != _sha256_text("abcd")
