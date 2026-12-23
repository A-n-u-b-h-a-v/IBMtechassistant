"""Regression tests for every confirmed C1-C6 foundation defect (TASK-FOUNDATION-01)."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from openai import RateLimitError
from qdrant_client import QdrantClient

from techassist.api.schemas import AskRequest
from techassist.api.service import RAGService
from techassist.chunking.chunker import ChunkerSettings, ConfigurableChunker
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.evaluation.baseline_stats import holm_bonferroni_adjust
from techassist.evaluation.cache import EvalResponseCache
from techassist.evaluation.metrics import (
    aggregate_citation_metrics,
    compute_citation_metrics,
    compute_token_f1_em,
    evaluate_retrieval_for_question,
    get_relevance_granularity,
)
from techassist.evaluation.models import EvalConfig, EvalQuestion
from techassist.evaluation.runner import ResumableEvalRunner
from techassist.indexing.embeddings import (
    CachedBM25SparseEmbeddings,
    CachedFastEmbedEmbeddings,
    SQLiteEmbeddingCache,
)
from techassist.indexing.qdrant_index import QdrantIndexer
from techassist.ingestion.parsers import DoclingPDFParser, HTMLDocumentParser
from techassist.llm.adapter import PinnedChatModel, RateLimitExhaustedError
from techassist.llm.models import LLMPinConfig
from techassist.rag.models import RetrievedChunk
from techassist.rag.pipeline import load_baseline_config
from techassist.rag.prompts import assemble_context, config_sha256, format_source_header


def test_frozen_v0_v1_config_hashes_preserved_and_v12_distinct() -> None:
    v0_sha = config_sha256(load_baseline_config("configs/v0_naive.yaml").model_dump())
    v1_sha = config_sha256(load_baseline_config("configs/v1_baseline.yaml").model_dump())
    v12_sha = config_sha256(load_baseline_config("configs/v1.2_fixed.yaml").model_dump())
    assert v0_sha == "3b87ce3b35f50cd61f0e9450fa919b3ffbe9d12a5f553ba81a94832b2b7af084"
    assert v1_sha == "cf01cb6dca2e9d9f8b066173c9800809f2a07da8439c23b3e1ce9fb46293ae68"
    assert v12_sha not in {v0_sha, v1_sha}


def test_c1_deterministic_client_rrf_tie_breaking_and_formula(tmp_path: Path) -> None:
    cfg = load_baseline_config("configs/v1.2_fixed.yaml")
    cfg.embedding.cache_dir = str(tmp_path / "emb")
    cfg.qdrant.checkpoint_root = str(tmp_path / "ckpt")
    client = QdrantClient(":memory:")
    indexer = QdrantIndexer(cfg, client=client, repo_root=tmp_path)
    indexer.dense_embeddings.embed_query = MagicMock(return_value=[0.1] * 384)  # type: ignore[method-assign]
    assert indexer.sparse_embeddings is not None
    indexer.sparse_embeddings.embed_query = MagicMock(  # type: ignore[method-assign]
        return_value=SimpleNamespace(indices=[1, 2], values=[1.0, 0.5])
    )

    def _pt(uid: str, cid: str, score: float) -> SimpleNamespace:
        return SimpleNamespace(
            id=uid,
            score=score,
            payload={
                "page_content": f"body {cid}",
                "metadata": {
                    "chunk_id": cid,
                    "doc_id": "doc_1",
                    "evidence_id": f"doc_1#page=1::{cid}",
                    "corpus_id": "ibm_watsonx_docs_qa_corpus",
                    "dataset_version": "v1.1",
                    "source_format": "html",
                },
            },
        )

    # Identical scores on dense & sparse force tie-breaking by chunk_id ascending.
    dense_pts = [_pt("u2", "chunk_b", 0.9), _pt("u1", "chunk_a", 0.9)]
    sparse_pts = [_pt("u3", "chunk_c", 2.0), _pt("u1", "chunk_a", 1.0)]

    mock_client = MagicMock()
    mock_client.collection_exists.return_value = True
    mock_client.get_collection.return_value = SimpleNamespace(
        config=SimpleNamespace(
            params=SimpleNamespace(
                vectors={"dense": SimpleNamespace(size=384, distance="Cosine")},
                sparse_vectors={"sparse": SimpleNamespace()},
            )
        )
    )
    mock_client.query_points.side_effect = [
        SimpleNamespace(points=dense_pts),
        SimpleNamespace(points=sparse_pts),
        SimpleNamespace(points=list(reversed(dense_pts))),
        SimpleNamespace(points=list(reversed(sparse_pts))),
    ]
    indexer.client = mock_client

    r1 = indexer.retrieve("test_coll", "query", top_k=3)
    r2 = indexer.retrieve("test_coll", "query", top_k=3)
    assert [c.chunk_id for c in r1] == [c.chunk_id for c in r2]
    # chunk_a gets dense rank 1 (score 0.9, 'a' < 'b') + sparse rank 2 -> 1/61 + 1/62
    assert r1[0].chunk_id == "chunk_a"
    assert abs(r1[0].score - (1.0 / 61.0 + 1.0 / 62.0)) < 1e-6


def test_c2_chunker_preserves_title_and_parent_breadcrumbs() -> None:
    tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
    chunker = ConfigurableChunker(
        ChunkerSettings(
            strategy="boundary_aware",
            chunk_size_tokens=256,
            chunk_overlap_tokens=16,
            hard_max_tokens=512,
            preserve_boundaries=True,
            include_title_and_breadcrumbs=True,
        ),
        tokenizer=tok,
    )
    doc = Document(
        page_content="#### Leaf Step\n" + ("Configure parameter X with value Y. " * 15),
        metadata={
            "doc_id": "d1",
            "corpus_id": "ibm_watsonx_docs_qa_corpus",
            "dataset_version": "v1.1",
            "source_format": "html",
            "evidence_id": "d1#section=leaf&passage=p0001",
            "title": "watsonx.ai Guide",
            "headings": ["Overview", "Security", "TLS Setup", "Leaf Step"],
        },
    )
    chunks = chunker.chunk_document(doc)
    assert len(chunks) >= 1
    first = chunks[0].page_content
    # Leaf heading is already at start of text, so title & parent headings must still be kept!
    assert "watsonx.ai Guide" in first
    assert "Overview > Security > TLS Setup" in first


def test_c3_html_parser_preserves_dl_and_bare_div_text() -> None:
    html = """
    <html><head><title>API Ref</title></head><body>
      <main>
        <h2>Parameters</h2>
        <dl>
          <dt>temperature</dt>
          <dd>Controls sampling randomness.</dd>
          <dt>max_tokens</dt>
          <dd>Maximum generated tokens.</dd>
        </dl>
        <div class="note">Important bare div note outside paragraph tags.</div>
      </main>
    </body></html>
    """
    parser = HTMLDocumentParser()
    legacy_docs = parser.parse_html(
        html,
        doc_id="api_doc",
        corpus_id="ibm_watsonx_docs_qa_corpus",
        dataset_version="v1.1",
        source_sha256="a" * 64,
        preserve_dl_and_text=False,
    )
    fixed_docs = parser.parse_html(
        html,
        doc_id="api_doc",
        corpus_id="ibm_watsonx_docs_qa_corpus",
        dataset_version="v1.1",
        source_sha256="a" * 64,
        preserve_dl_and_text=True,
    )
    legacy_txt = "\n".join(d.page_content for d in legacy_docs)
    fixed_txt = "\n".join(d.page_content for d in fixed_docs)
    assert "temperature" not in legacy_txt
    assert "**temperature**: Controls sampling randomness." in fixed_txt
    assert "**max_tokens**: Maximum generated tokens." in fixed_txt
    assert "Important bare div note outside paragraph tags." in fixed_txt


def test_c4_compact_headers_and_retrieved_vs_supplied_chunks(tmp_path: Path) -> None:
    tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
    chunks = [
        RetrievedChunk(
            rank=i,
            score=1.0 / i,
            chunk_id=f"c{i}",
            doc_id="doc_1",
            evidence_id=f"doc_1#page={i}",
            corpus_id="ibm_redbooks_pdfs",
            dataset_version="v1.1",
            source_format="pdf",
            page=i,
            retrieval_mode="hybrid_rrf",
            pipeline_id="v1_2_fixed",
            config_sha256="b" * 64,
            page_content=("Tokenized evidence sentence. " * 25).strip(),
        )
        for i in range(1, 5)
    ]
    verbose_h = format_source_header(1, chunks[0], compact=False)
    compact_h = format_source_header(1, chunks[0], compact=True)
    assert len(compact_h) < len(verbose_h)
    assert "evidence_id=" not in compact_h

    ctx, included, _ = assemble_context(
        chunks, tokenizer=tok, max_context_tokens=220, compact_headers=True
    )
    assert len(included) < len(chunks)
    assert "[S1] (doc_1, p.1)" in ctx

    # Verify AskResponse exposes retrieved_count vs supplied_count separately.
    fake_ans = SimpleNamespace(
        query="test question?",
        answer="Grounded answer [S1].",
        abstained=False,
        pipeline_id="v1_2_fixed",
        config_sha256="c" * 64,
        dataset_version="v1.1",
        prompt_version="grounded_qa_v1",
        prompt_sha256="d" * 64,
        collection_name="techassist_v1_2__ibm_redbooks_pdfs__v1_2__deadbeef",
        retrieval_mode="hybrid_rrf",
        model_id="sensenova-6.8-flash-lite",
        response_model="sensenova-6.8-flash-lite",
        context_tokens_used=180,
        retrieved_chunks=chunks,
        supplied_chunks=included,
        citations=[],
        retrieval_latency_ms=10.0,
        llm_call_record={"completion_status": "complete"},
        total_latency_ms=50.0,
        trace_id="tr_1",
        invalid_citation_refs=[],
        security_flags=[],
    )
    fake_pipe = SimpleNamespace(
        cfg_sha="c" * 64,
        collection_name=fake_ans.collection_name,
        config=SimpleNamespace(config_version="v1.2"),
        llm_pin=SimpleNamespace(
            gateway_name="gw", provider_name="prov", temperature=0.0, max_tokens=512
        ),
        indexer=SimpleNamespace(client=SimpleNamespace(collection_exists=lambda _c: True)),
        answer=lambda *_a, **_kw: fake_ans,
    )
    svc = RAGService(repo_root=Path.cwd(), pipeline_factory=lambda *_a, **_kw: fake_pipe)
    # Inject a trusted registry entry for v1_2_fixed to test AskResponse serialization.
    from techassist.api.service import TrustedCollectionEntry

    svc._collection_registry[("v1_2_fixed", "ibm_redbooks_pdfs")] = TrustedCollectionEntry(
        pipeline_id="v1_2_fixed",
        corpus_id="ibm_redbooks_pdfs",
        collection_name=fake_ans.collection_name,
        config_path="configs/v1.2_fixed.yaml",
        config_sha256="c" * 64,
        dataset_version="v1.1",
        ingestion_profile="v1_2_fixed",
        retrieval_mode="hybrid_rrf",
        top_k=8,
        expected_points=10,
        suite_id="redbooks_eval_v1",
        benchmark_status="provisional_pending_human_review",
    )
    resp = svc.answer(
        AskRequest(
            question="test question?",
            pipeline_id="v1_2_fixed",
            corpus_id="ibm_redbooks_pdfs",
        )
    )
    assert resp.retrieved_count == len(chunks)
    assert resp.supplied_count == len(included)
    assert len(resp.supplied_evidence) < len(resp.retrieved_evidence)


def test_c5a_query_and_doc_embedding_cache_keys_isolated(tmp_path: Path) -> None:
    cache = SQLiteEmbeddingCache(tmp_path / "emb.sqlite")
    dense = CachedFastEmbedEmbeddings("BAAI/bge-small-en-v1.5", cache=cache)
    fake_dense_model = MagicMock()
    fake_dense_model.embed.return_value = [[0.1] * 384]
    fake_dense_model.query_embed.return_value = [[0.9] * 384]
    dense._model = fake_dense_model

    doc_vec = dense.embed_documents(["same text"])[0]
    qry_vec = dense.embed_query("same text")
    assert doc_vec[0] == pytest.approx(0.1)
    assert qry_vec[0] == pytest.approx(0.9)
    # Second query call must hit isolated query cache without calling model again.
    qry_vec2 = dense.embed_query("same text")
    assert qry_vec2[0] == pytest.approx(0.9)
    assert fake_dense_model.query_embed.call_count == 1

    sparse = CachedBM25SparseEmbeddings("Qdrant/bm25", cache=cache)
    fake_sparse_model = MagicMock()
    fake_sparse_model.embed.return_value = [
        SimpleNamespace(indices=SimpleNamespace(tolist=lambda: [1]), values=SimpleNamespace(tolist=lambda: [2.0]))
    ]
    fake_sparse_model.query_embed.return_value = [
        SimpleNamespace(indices=SimpleNamespace(tolist=lambda: [1]), values=SimpleNamespace(tolist=lambda: [5.0]))
    ]
    sparse._model = fake_sparse_model
    assert sparse.embed_documents(["same text"])[0].values == [2.0]
    assert sparse.embed_query("same text").values == [5.0]


def test_c5b_no_nested_retry_amplification(tmp_path: Path) -> None:
    pin_cfg = LLMPinConfig(
        gateway_name="gw",
        base_url="http://localhost:3001/v1",
        provider_name="prov",
        model_id="sensenova-6.8-flash-lite",
        temperature=0.0,
        max_tokens=128,
        max_retries=2,
        allow_fallback=False,
        cost_tier="free",
        verified_at="2026-12-13T00:00:00Z",
        feasibility_report_path="reports/llm_pin.json",
        feasibility_report_sha256="a" * 64,
    )
    mock_client = MagicMock()
    mock_client.invoke.side_effect = RateLimitError(
        "rate limited",
        response=MagicMock(status_code=429, headers={}),
        body=None,
    )
    pinned = PinnedChatModel(pin_cfg, api_key="test", sleep_fn=lambda _s: None, client=mock_client)

    import yaml

    raw_eval = yaml.safe_load(Path("configs/eval.v1.yaml").read_text(encoding="utf-8"))
    raw_eval["execution"]["max_retries"] = 2
    raw_eval["execution"]["cache_dir"] = str(tmp_path / "cache")
    raw_eval["execution"]["runs_dir"] = str(tmp_path / "runs")
    eval_cfg = EvalConfig.model_validate(raw_eval)
    runner = ResumableEvalRunner(
        eval_cfg,
        cache=EvalResponseCache(tmp_path / "resp.sqlite"),
        sleep_fn=lambda _s: None,
        repo_root=tmp_path,
    )
    with pytest.raises(RateLimitExhaustedError):
        runner._invoke_with_rate_limit(pinned, [])
    # Linear 3 attempts (1 + max_retries=2), never quadratic 3*3=9!
    assert mock_client.invoke.call_count == 3


def test_c5c_tokenizer_never_splits_mid_word_or_skips_tokens() -> None:
    tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)
    text = " ".join(["supercalifragilisticexpialidocious"] * 25)
    pieces = tok.split_by_exact_tokens(text, max_content_tokens=20, overlap_tokens=4)
    assert len(pieces) >= 2
    for p in pieces:
        assert not p.startswith("##")
        assert tok.count_total_tokens(p) <= 22


def test_c5d_docling_multipage_prov_and_running_headings(tmp_path: Path) -> None:
    parser = DoclingPDFParser(do_table_structure=True)
    p1_items = [
        (SimpleNamespace(label="section_header", text="Chapter 3: Tuning", prov=[SimpleNamespace(page_no=1)]), 1),
        (SimpleNamespace(label="table", text="", prov=[SimpleNamespace(page_no=1), SimpleNamespace(page_no=2)]), 1),
    ]
    p2_items = [
        (SimpleNamespace(label="table", text="", prov=[SimpleNamespace(page_no=1), SimpleNamespace(page_no=2)]), 1),
    ]
    fake_dl_doc = SimpleNamespace(
        pages={1: object(), 2: object()},
        export_to_markdown=lambda page_no: f"Page {page_no} content",
        iterate_items=lambda page_no: p1_items if page_no == 1 else p2_items,
    )
    fake_converter = MagicMock()
    fake_converter.convert.return_value = SimpleNamespace(document=fake_dl_doc)
    parser._get_converter = lambda do_ocr=False: fake_converter  # type: ignore[method-assign]

    docs = parser.parse_batch(
        tmp_path / "dummy.pdf",
        corpus_id="ibm_redbooks_pdfs",
        dataset_version="v1.1",
        source_sha256="e" * 64,
        start_page=1,
        end_page=2,
        do_ocr=False,
        preserve_multipage_prov=True,
    )
    assert docs[0].metadata["page_span"] == [1, 2]
    assert docs[1].metadata["page_span"] == [1, 2]
    assert docs[1].metadata["headings"] == ["Chapter 3: Tuning"]


def test_c6_metrics_unicode_f1_citations_pk_and_holm_bonferroni() -> None:
    # Unicode-aware Token F1
    f1, em = compute_token_f1_em("Latency is 50 μs at Café", "Latency is 50 μs at café")
    assert f1 == 1.0 and em == 1.0

    # Citation precision penalizes invalid_citation_refs and aggregates micro & macro
    p, _cov = compute_citation_metrics(
        ["doc_1"], ["doc_1#page=1"], ["doc_1"], ["doc_1#page=1"], invalid_citation_refs=["S9"]
    )
    assert p == 0.5
    agg = aggregate_citation_metrics(
        [
            {"cited_doc_ids": ["doc_1", "doc_2"], "reference_doc_ids": ["doc_1"], "invalid_citation_refs": []},
            {"cited_doc_ids": ["doc_1"], "reference_doc_ids": ["doc_1"], "invalid_citation_refs": ["S9"]},
        ]
    )
    assert agg["macro_citation_doc_precision"] == 0.5
    assert agg["micro_citation_doc_precision"] == 0.5
    assert agg["total_citations_denominator"] == 4

    # Retrieval P@K uses K in denominator even when fewer than K docs returned
    q = EvalQuestion(
        question_id="q1",
        suite_id="watsonx_docs_qa_v1.1",
        split="dev",
        question="test?",
        reference_doc_ids=["doc_1"],
        reference_pages=[],
    )
    assert get_relevance_granularity(q) == "doc"
    m = evaluate_retrieval_for_question(q, ["doc_1", "doc_2"], [("doc_1", None), ("doc_2", None)], [8])
    assert m["precision@8"] == round(1 / 8, 4)
    assert m["unique_precision@8"] == round(1 / 8, 4)

    # Holm-Bonferroni step-down adjustment
    adj = holm_bonferroni_adjust({"m1": 0.001, "m2": 0.02, "m3": 0.04})
    assert adj["m1"] == 0.003
    assert adj["m2"] == 0.04
    assert adj["m3"] == 0.04
    # Ensure AIMessage import used/lint-clean
    assert AIMessage(content="ok").content == "ok"
