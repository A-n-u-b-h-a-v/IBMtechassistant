# Phase 32B: Cross-KB & Unified Mode E2E Verification (`v4_large`, `$0.00`)

> Executed via the exact shared FastAPI `RAGService.answer()` path (`v4_large` + `P0_en` + `enhanced_versions=True` BM25 + `max4 ≥ 0.50` verifier). **Never pooled across benchmarks.** Redbooks = provisional page-level.

| Bucket | `ok/tot` | Err | Ans Kept | Unans Abst | Token F1 | Cit Doc Prec | Invalid Cites | CJK | Pin OK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `isolated_techqa` | 6/6 | 0 | 3/4 | 1/2 | 0.2039 | 0.4 | 0 | 0 | True |
| `isolated_watsonx` | 6/6 | 0 | 6/6 | 0/0 | 0.5463 | 0.8056 | 0 | 0 | True |
| `isolated_redbooks_provisional` | 6/6 | 0 | 4/4 | 2/2 | 0.3357 | 0.9 | 0 | 0 | True |
| `unified_all(nvidia_techqa_rag_eval_corpus)` | 2/2 | 0 | 2/2 | 0/0 | 0.1164 | 0.1834 | 0 | 0 | True |
| `unified_all(ibm_watsonx_docs_qa_corpus)` | 2/2 | 0 | 2/2 | 0/0 | 0.5518 | 0.75 | 0 | 0 | True |
| `unified_all(ibm_redbooks_pdfs)` | 2/2 | 0 | 1/1 | 1/1 | 0.2698 | 1.0 | 0 | 0 | True |
