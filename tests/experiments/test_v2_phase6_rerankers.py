"""Unit tests for Phase 6 rerankers, deterministic tie-breaking, and Matryoshka L2 check."""

from __future__ import annotations

import math
from typing import Any

import pytest

from techassist.indexing.rerankers import (
    HFSequenceReranker,
    dedup_ranked_chunks,
    rank_candidates_by_score,
)
from techassist.rag.models import RetrievedChunk


def _chunk(cid: str, doc_id: str = "d1", rank: int = 1) -> RetrievedChunk:
    return RetrievedChunk(
        rank=rank,
        score=0.5,
        chunk_id=cid,
        doc_id=doc_id,
        evidence_id=f"{doc_id}#p1",
        corpus_id="ibm_watsonx_docs_qa_corpus",
        dataset_version="v1.1",
        source_format="html",
        section="Overview",
        passage_id="p0001",
        retrieval_mode="hybrid_rrf",
        pipeline_id="v1_2_fixed",
        config_sha256="a" * 64,
        page_content=f"Content for {cid}",
    )


def test_rank_candidates_by_score_deterministic_tie_break() -> None:
    cands = [_chunk("c_z", rank=1), _chunk("c_a", rank=2), _chunk("c_m", rank=3)]
    scores = [0.8, 0.8, 0.9]
    ranked = rank_candidates_by_score(cands, scores, top_k=3)
    assert [c.chunk_id for c in ranked] == ["c_m", "c_a", "c_z"]
    assert [c.rank for c in ranked] == [1, 2, 3]


def test_hf_sequence_reranker_rejects_missing_classifier_weights(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _DummyTok:
        pass

    class _DummyModel:
        def eval(self) -> None:
            return None

    monkeypatch.setattr(
        "transformers.AutoTokenizer.from_pretrained",
        lambda *_args, **_kwargs: _DummyTok(),
    )
    monkeypatch.setattr(
        "transformers.AutoModelForSequenceClassification.from_pretrained",
        lambda *_args, **_kwargs: (
            _DummyModel(),
            {"missing_keys": ["classifier.weight", "classifier.bias"]},
        ),
    )
    with pytest.raises(RuntimeError, match="missing_keys"):
        HFSequenceReranker("dummy/model-without-head")


def test_matryoshka_truncation_l2_normalization() -> None:
    vec_2048: list[float] = [float((i % 7) + 1) for i in range(2048)]
    norm_full = math.sqrt(sum(x * x for x in vec_2048))
    vec_2048_norm = [x / norm_full for x in vec_2048]

    prefix = vec_2048_norm[:1024]
    pnorm = math.sqrt(sum(x * x for x in prefix))
    renorm = [x / pnorm for x in prefix]
    assert abs(math.sqrt(sum(x * x for x in renorm)) - 1.0) < 1e-9
    # Truncation + renormalization preserves cosine direction with first 1024 components.
    dot: Any = sum(x * y for x, y in zip(renorm, [v / pnorm for v in prefix], strict=True))
    assert abs(dot - 1.0) < 1e-9


def test_dedup_ranked_chunks_doc_cap_and_pdf_page_dedup() -> None:
    non_pdf = [
        _chunk("c2", doc_id="d1", rank=1),
        _chunk("c1", doc_id="d1", rank=2),
        _chunk("c3", doc_id="d1", rank=3),
        _chunk("c4", doc_id="d2", rank=4),
        _chunk("c5", doc_id="d3", rank=5),
    ]
    cap1 = dedup_ranked_chunks(non_pdf, max_per_doc=1, pdf_page_dedup=False, top_k=3)
    assert [c.chunk_id for c in cap1] == ["c2", "c4", "c5"]
    assert [c.rank for c in cap1] == [1, 2, 3]

    cap2 = dedup_ranked_chunks(non_pdf, max_per_doc=2, pdf_page_dedup=False, top_k=4)
    assert [c.chunk_id for c in cap2] == ["c2", "c1", "c4", "c5"]

    pdf_chunks = [
        _chunk("p10a", doc_id="rb1", rank=1).model_copy(update={"page": 10, "source_format": "pdf"}),
        _chunk("p10b", doc_id="rb1", rank=2).model_copy(update={"page": 10, "source_format": "pdf"}),
        _chunk("p11a", doc_id="rb1", rank=3).model_copy(update={"page": 11, "source_format": "pdf"}),
        _chunk("p02a", doc_id="rb2", rank=4).model_copy(update={"page": 2, "source_format": "pdf"}),
    ]
    ded_pdf = dedup_ranked_chunks(pdf_chunks, max_per_doc=1, pdf_page_dedup=True, top_k=4)
    assert [c.chunk_id for c in ded_pdf] == ["p10a", "p11a", "p02a"]
    assert [c.rank for c in ded_pdf] == [1, 2, 3]

    # Deterministic tie-breaking on identical rank and score -> chunk_id ascending.
    tied = [
        _chunk("c_z", doc_id="d1", rank=1).model_copy(update={"score": 0.5}),
        _chunk("c_a", doc_id="d1", rank=1).model_copy(update={"score": 0.5}),
    ]
    ded_tied = dedup_ranked_chunks(tied, max_per_doc=1, pdf_page_dedup=False, top_k=2)
    assert [c.chunk_id for c in ded_tied] == ["c_a"]


def test_pdf_page_dedup_opt_in_policies_and_continue_packing() -> None:
    from techassist.rag.prompts import assemble_context, extract_citations_detailed

    cands = [
        _chunk("c1", doc_id="rb1", rank=1).model_copy(
            update={"page": 42, "source_format": "pdf", "page_content": "Symptom: hangs on startup"}
        ),
        _chunk("c2", doc_id="rb1", rank=2).model_copy(
            update={"page": 42, "source_format": "pdf", "page_content": "Cause: heap exhausted"}
        ),
        _chunk("c3", doc_id="rb1", rank=3).model_copy(
            update={"page": 43, "source_format": "pdf", "page_content": "Symptom: hangs on startup"}
        ),
        _chunk("c4", doc_id="rb1", rank=4).model_copy(
            update={"page": 44, "source_format": "pdf", "page_content": "Resolution: raise -Xmx"}
        ),
    ]
    # Opt-in exact-text dedup removes duplicate across pages while preserving default API shape.
    exact = dedup_ranked_chunks(cands, max_per_doc=2, pdf_page_dedup=True, top_k=8, dedup_exact_text=True)
    assert [c.chunk_id for c in exact] == ["c1", "c4"]

    # Opt-in distinct same-page preserves symptom + cause and drops exact cross-page dup.
    distinct = dedup_ranked_chunks(
        cands, max_per_doc=2, pdf_page_dedup=True, top_k=8, preserve_distinct_same_page=True
    )
    assert [c.chunk_id for c in distinct] == ["c1", "c2", "c4"]

    # Opt-in respect_max_per_doc enforces cap=2 even under PDF page dedup.
    capped = dedup_ranked_chunks(
        cands,
        max_per_doc=2,
        pdf_page_dedup=True,
        top_k=8,
        preserve_distinct_same_page=True,
        respect_max_per_doc=True,
    )
    assert [c.chunk_id for c in capped] == ["c1", "c2"]

    class _WordTok:
        def count_content_tokens(self, text: str) -> int:
            return len(text.split())

        def split_by_exact_tokens(
            self, text: str, *, max_content_tokens: int, overlap_tokens: int = 0
        ) -> list[str]:
            return [" ".join(text.split()[:max_content_tokens])]

    pack_in = [
        _chunk("a", doc_id="d1", rank=1).model_copy(update={"page_content": " ".join(["w"] * 10)}),
        _chunk("b", doc_id="d2", rank=2).model_copy(update={"page_content": " ".join(["x"] * 60)}),
        _chunk("c", doc_id="d3", rank=3).model_copy(update={"page_content": "short answer here"}),
    ]
    _ctx_def, inc_def, _ = assemble_context(pack_in, tokenizer=_WordTok(), max_context_tokens=40, compact_headers=True)
    assert [c.chunk_id for c in inc_def] == ["a"]

    ctx_cont, inc_cont, used_cont = assemble_context(
        pack_in, tokenizer=_WordTok(), max_context_tokens=40, compact_headers=True, continue_on_oversized=True
    )
    assert [c.chunk_id for c in inc_cont] == ["a", "c"]
    assert used_cont <= 40
    assert "[S2] (" in ctx_cont and "[S3] (" not in ctx_cont
    cites, invalid, _ = extract_citations_detailed("See [S1] and [S2].", inc_cont)
    assert len(cites) == 2 and invalid == []


def test_section_priority_upgrades_techqa_doc_slots_and_p3_prompt_exists() -> None:
    from techassist.rag.prompts import (
        build_prompt_variant,
        compute_prompt_sha256,
        compute_prompt_variant_sha256,
    )

    cands = [
        _chunk("q1", doc_id="swg1", rank=1).model_copy(update={"section": "Question", "page_content": "QUESTION body"}),
        _chunk("ov1", doc_id="swg1", rank=2).model_copy(update={"section": "Overview", "page_content": "OVERVIEW body"}),
        _chunk("ans1", doc_id="swg1", rank=3).model_copy(update={"section": "Answer", "page_content": "ANSWER body"}),
        _chunk("o1", doc_id="swg2", rank=4).model_copy(update={"section": "Overview", "page_content": "Other overview"}),
    ]
    # Default preserves original rank order (Question, Overview, Other).
    ctrl = dedup_ranked_chunks(cands, max_per_doc=2, pdf_page_dedup=False, top_k=3)
    assert [c.chunk_id for c in ctrl] == ["q1", "ov1", "o1"]

    # Opt-in section_priority keeps swg1 slots [0, 1] and swg2 slot [2], upgrading swg1 to Answer first.
    upgraded = dedup_ranked_chunks(
        cands, max_per_doc=2, pdf_page_dedup=False, top_k=3, section_priority=True
    )
    assert [c.doc_id for c in upgraded] == ["swg1", "swg1", "swg2"]
    assert upgraded[0].chunk_id == "ans1"
    assert [c.rank for c in upgraded] == [1, 2, 3]

    # P0 remains identical; P3 is distinct and contains English language lock.
    assert compute_prompt_variant_sha256("P0") == compute_prompt_sha256()
    assert compute_prompt_variant_sha256("P3") != compute_prompt_sha256()
    p3_text = build_prompt_variant("P3").format(question="Q?", context="[S1] C")
    assert "Always respond in English" in p3_text
