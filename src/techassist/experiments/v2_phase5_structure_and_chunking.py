"""Phase 5.1 & 5.2: TechQA and watsonx structural analysis and corpus-specific chunking optimization."""

from __future__ import annotations

import json
import os
import re
import statistics
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from langchain_core.documents import Document

from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.indexing.technical_bm25 import tokenize_technical

_RE_ERR_CODE = re.compile(r"\b[A-Z]{2,8}\d{3,6}[A-Z]?\b")
_RE_TECHQA_SEC = re.compile(
    r"^\s*(?:#+\s*)?(Abstract|Symptom|Cause|Environment|Resolving the problem|Diagnosis|Solution|Problem|Error)\b",
    re.IGNORECASE | re.MULTILINE,
)


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _load_cached_v12_docs(repo_root: Path, corpus_id: str) -> list[Document]:
    art_root = repo_root / ".cache" / "ingestion" / corpus_id / "v1_2_fixed"
    art_dir = next(p for p in sorted(art_root.iterdir()) if p.is_dir() and (p / "documents.jsonl").is_file())
    docs: list[Document] = []
    with (art_dir / "documents.jsonl").open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            docs.append(Document(page_content=row["page_content"], metadata=row["metadata"]))
    return docs


def _pct(sorted_vals: list[int], q: float) -> int:
    if not sorted_vals:
        return 0
    idx = min(len(sorted_vals) - 1, max(0, int(q * (len(sorted_vals) - 1))))
    return sorted_vals[idx]


def run_phase5_structure_audit(repo_root: Path) -> dict[str, Any]:
    """Analyze cached v1_2_fixed TechQA and watsonx documents (read-only) and emit chunking policies."""
    bge_tok = EmbeddingTokenizer("BAAI/bge-small-en-v1.5", max_input_tokens=512)

    # 1. watsonxDocsQA (full 1,144 docs grouped by doc_id, and section-level units)
    wx_units = _load_cached_v12_docs(repo_root, "ibm_watsonx_docs_qa_corpus")
    wx_by_doc: dict[str, list[Document]] = {}
    for d in wx_units:
        wx_by_doc.setdefault(str(d.metadata["doc_id"]), []).append(d)

    wx_doc_tokens = sorted(
        bge_tok.count_content_tokens("\n\n".join(u.page_content for u in units))
        for units in wx_by_doc.values()
    )
    wx_unit_tokens = sorted(bge_tok.count_content_tokens(u.page_content) for u in wx_units)
    wx_tables = sum(int(u.metadata.get("table_count") or 0) for u in wx_units)
    wx_codes = sum(int(u.metadata.get("code_block_count") or 0) for u in wx_units)
    wx_headings = sum(1 for u in wx_units if u.metadata.get("headings"))

    # 2. TechQA (sample first 5,000 + check full unit count & section headers)
    tq_units = _load_cached_v12_docs(repo_root, "nvidia_techqa_rag_eval_corpus")
    tq_by_doc: dict[str, list[Document]] = {}
    sec_counter: Counter[str] = Counter()
    err_code_docs = 0
    for d in tq_units:
        tq_by_doc.setdefault(str(d.metadata["doc_id"]), []).append(d)

    tq_doc_char_lens = sorted(
        sum(len(u.page_content) for u in units) for units in tq_by_doc.values()
    )
    # Tokenize a deterministic 2,000-doc sample for BGE token percentiles (exact & fast)
    sample_doc_ids = sorted(tq_by_doc.keys())[:2000]
    tq_sample_toks: list[int] = []
    for did in sample_doc_ids:
        full_txt = "\n\n".join(u.page_content for u in tq_by_doc[did])
        tq_sample_toks.append(bge_tok.count_content_tokens(full_txt))
        if _RE_ERR_CODE.search(full_txt):
            err_code_docs += 1
        for m in _RE_TECHQA_SEC.finditer(full_txt):
            sec_counter[m.group(1).lower()] += 1
    tq_sample_toks.sort()

    # Check technical tokenizer ratio on sample
    sample_tech_toks = [len(tokenize_technical(tq_by_doc[did][0].page_content)) for did in sample_doc_ids[:500]]

    audit = {
        "report_version": "v2_phase5_structure_audit_v1",
        "generated_at": _utc_now(),
        "watsonx_docs_qa": {
            "unique_doc_ids": len(wx_by_doc),
            "parsed_section_units": len(wx_units),
            "doc_bge_tokens_p50": _pct(wx_doc_tokens, 0.50),
            "doc_bge_tokens_p90": _pct(wx_doc_tokens, 0.90),
            "doc_bge_tokens_p99": _pct(wx_doc_tokens, 0.99),
            "section_unit_bge_tokens_p50": _pct(wx_unit_tokens, 0.50),
            "section_unit_bge_tokens_p90": _pct(wx_unit_tokens, 0.90),
            "total_tables": wx_tables,
            "total_code_blocks": wx_codes,
            "units_with_headings_rate": round(wx_headings / max(len(wx_units), 1), 4),
        },
        "techqa_rag_eval": {
            "unique_doc_ids": len(tq_by_doc),
            "parsed_section_units": len(tq_units),
            "doc_chars_p50": _pct(tq_doc_char_lens, 0.50),
            "doc_chars_p90": _pct(tq_doc_char_lens, 0.90),
            "doc_chars_p99": _pct(tq_doc_char_lens, 0.99),
            "sample_n_docs": len(sample_doc_ids),
            "sample_doc_bge_tokens_p50": _pct(tq_sample_toks, 0.50),
            "sample_doc_bge_tokens_p90": _pct(tq_sample_toks, 0.90),
            "sample_doc_bge_tokens_p99": _pct(tq_sample_toks, 0.99),
            "sample_docs_with_error_codes_rate": round(err_code_docs / len(sample_doc_ids), 4),
            "sample_top_technote_sections": dict(sec_counter.most_common(10)),
            "sample_avg_technical_bm25_tokens_per_unit": round(statistics.mean(sample_tech_toks), 1),
        },
    }

    # Emit corpus-specific chunking policy YAML for watsonx & TechQA (strict <= 448 BGE token ceiling)
    policy_cfg = {
        "policy_version": "v2.0",
        "hard_max_content_tokens": 448,
        "max_breadcrumb_tokens": 48,
        "corpora": {
            "ibm_watsonx_docs_qa_corpus": {
                "strategy": "html_dl_table_section_aware",
                "min_target_tokens": 240,
                "max_target_tokens": 320,
                "prose_overlap_tokens": 32,
                "logical_element_overlap_tokens": 0,
            },
            "nvidia_techqa_rag_eval_corpus": {
                "strategy": "technote_section_errorcode_aware",
                "min_target_tokens": 260,
                "max_target_tokens": 340,
                "prose_overlap_tokens": 32,
                "logical_element_overlap_tokens": 0,
            },
        },
    }
    pol_path = repo_root / "configs" / "experiments" / "techqa_watsonx_chunking_policies.v2_current.yaml"
    pol_path.parent.mkdir(parents=True, exist_ok=True)
    pol_path.write_text(yaml.safe_dump(policy_cfg, sort_keys=False), encoding="utf-8")

    out_json = repo_root / "reports" / "experiments" / "v2_phase5_structure_audit_current.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_json.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out_json)

    wx = audit["watsonx_docs_qa"]
    tq = audit["techqa_rag_eval"]
    md = "\n".join(
        [
            "# V2 Phase 5.1: TechQA & watsonx Structural Audit",
            "",
            f"- Generated: `{audit['generated_at']}`",
            f"- **watsonxDocsQA (`{wx['unique_doc_ids']}` docs / `{wx['parsed_section_units']}` section units):** doc BGE tokens p50=`{wx['doc_bge_tokens_p50']}`, p90=`{wx['doc_bge_tokens_p90']}`, p99=`{wx['doc_bge_tokens_p99']}`; section unit p50=`{wx['section_unit_bge_tokens_p50']}`, p90=`{wx['section_unit_bge_tokens_p90']}`; tables=`{wx['total_tables']}`, code_blocks=`{wx['total_code_blocks']}`",
            f"- **TechQA (`{tq['unique_doc_ids']}` docs / `{tq['parsed_section_units']}` section units):** doc chars p50=`{tq['doc_chars_p50']}`, p90=`{tq['doc_chars_p90']}`, p99=`{tq['doc_chars_p99']}`; sample(n=2000) BGE tokens p50=`{tq['sample_doc_bge_tokens_p50']}`, p90=`{tq['sample_doc_bge_tokens_p90']}`, p99=`{tq['sample_doc_bge_tokens_p99']}`; error-code doc rate=`{tq['sample_docs_with_error_codes_rate']}`",
            f"- Top TechQA Technote sections: `{tq['sample_top_technote_sections']}`",
            "- Emitted policies: `configs/experiments/techqa_watsonx_chunking_policies.v2_current.yaml` (`watsonx: 240-320 tok`, `TechQA: 260-340 tok`, hard ceiling `<= 448`).",
        ]
    )
    out_md = repo_root / "reports" / "experiments" / "v2_phase5_structure_audit_report_current.md"
    tmp_md = out_md.with_suffix(".md.tmp")
    tmp_md.write_text(md + "\n", encoding="utf-8")
    os.replace(tmp_md, out_md)
    return audit


if __name__ == "__main__":
    res = run_phase5_structure_audit(Path.cwd().resolve())
    print(json.dumps(res, indent=2))
