"""Unit tests for Phase 5 TechnicalBM25 and corpus-specific 448-token chunking policies."""

from __future__ import annotations

from pathlib import Path

import yaml
from langchain_core.documents import Document

from techassist.experiments import v2_phase5_structure_and_chunking as structure_audit
from techassist.indexing.technical_bm25 import TechnicalBM25Index, tokenize_technical


def test_technical_bm25_preserves_error_codes_versions_and_flags() -> None:
    toks = tokenize_technical("Check CWPKI0022E in WAS V8.5.5 using --timeout=30 and camelCaseKey")
    assert "cwpki0022e" in toks
    assert "v8.5.5" in toks
    assert "--timeout" in toks
    assert "camelcasekey" in toks
    assert "camel" in toks

    idx = TechnicalBM25Index(
        doc_ids=["d1", "d2", "d3"],
        chunk_ids=["c1", "c2", "c3"],
        pages=[1, 2, 3],
        texts=[
            "General WebSphere tuning overview for HTTP threads.",
            "Resolve CWPKI0022E SSL handshake failure on V8.5.5 with --timeout.",
            "DB2 buffer pool SQL0911N deadlock timeout troubleshooting.",
        ],
    )
    hits = idx.search("CWPKI0022E V8.5.5 --timeout", top_k=2)
    assert len(hits) == 2
    assert hits[0].doc_id == "d2"
    assert hits[0].chunk_id == "c2"

    # Tie-breaking is deterministic across repeated calls.
    assert idx.search("CWPKI0022E V8.5.5 --timeout", top_k=2) == hits


def test_techqa_watsonx_chunking_policies_respect_448_ceiling() -> None:
    pol = yaml.safe_load(
        Path("configs/experiments/techqa_watsonx_chunking_policies.v2.yaml").read_text(
            encoding="utf-8"
        )
    )
    assert pol["hard_max_content_tokens"] == 448
    for cname in ("ibm_watsonx_docs_qa_corpus", "nvidia_techqa_rag_eval_corpus"):
        c = pol["corpora"][cname]
        assert c["max_target_tokens"] <= 448
        assert c["logical_element_overlap_tokens"] == 0


def test_structure_audit_rerun_preserves_historical_outputs(tmp_path: Path, monkeypatch) -> None:
    class Tokenizer:
        def __init__(self, *_args, **_kwargs) -> None:
            pass

        def count_content_tokens(self, text: str) -> int:
            return len(text.split())

    def load_docs(_root: Path, corpus_id: str) -> list[Document]:
        return [Document(page_content="Symptom CWPKI0022E Solution", metadata={"doc_id": corpus_id})]

    monkeypatch.setattr(structure_audit, "EmbeddingTokenizer", Tokenizer)
    monkeypatch.setattr(structure_audit, "_load_cached_v12_docs", load_docs)

    reports = tmp_path / "reports/experiments"
    archived = tmp_path / "reports/archive/experiments"
    configs = tmp_path / "configs/experiments"
    for directory in (reports, archived, configs):
        directory.mkdir(parents=True)
    old_md = archived / "v2_phase5_structure_audit_report.md"
    old_md.write_text("historical markdown\n", encoding="utf-8")
    legacy_md = reports / old_md.name
    legacy_md.symlink_to(old_md)
    old_json = reports / "v2_phase5_structure_audit.json"
    old_json.write_text('{"historical": true}\n', encoding="utf-8")
    old_policy = configs / "techqa_watsonx_chunking_policies.v2.yaml"
    old_policy.write_text("historical: true\n", encoding="utf-8")

    structure_audit.run_phase5_structure_audit(tmp_path)

    assert legacy_md.is_symlink() and legacy_md.read_text(encoding="utf-8") == "historical markdown\n"
    assert old_json.read_text(encoding="utf-8") == '{"historical": true}\n'
    assert old_policy.read_text(encoding="utf-8") == "historical: true\n"
    assert (reports / "v2_phase5_structure_audit_report_current.md").is_file()
    assert (reports / "v2_phase5_structure_audit_current.json").is_file()
    assert (configs / "techqa_watsonx_chunking_policies.v2_current.yaml").is_file()
