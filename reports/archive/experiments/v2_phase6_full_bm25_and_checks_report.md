# V2 Phase 6.6–6.8: Full-Search-Universe TechnicalBM25 & Matryoshka Check

- Generated: `2026-12-14T09:05:32Z` | Peak RSS: `2154.45 MiB`
- Matryoshka (`L2(voyage_2048[:1024])` vs `voyage_1024`, n=50): `max_abs_diff=6e-08`, `min_cosine_sim=0.99999954`, verified=`True`

## Full Search Universe Sparse & RRF Comparison (All 157,510 Chunks)

| Suite (Universe) | Mode | Hit@1 | Hit@8 | MRR@8 | nDCG@8 |
|---|---|---:|---:|---:|---:|
| `techqa_rag_eval_v1.1` (145159) | `qdrant_bm25_only_8` | 0.4052 | 0.5784 | 0.4576 | 0.4866 |
| `techqa_rag_eval_v1.1` (145159) | `tech_bm25_only_8` | 0.4085 | 0.634 | 0.4828 | 0.5195 |
| `techqa_rag_eval_v1.1` (145159) | `dense_qdrant_bm25_rrf24` | 0.4346 | 0.6601 | 0.5065 | 0.5436 |
| `techqa_rag_eval_v1.1` (145159) | `dense_tech_bm25_rrf24` | 0.4477 | 0.6699 | 0.5276 | 0.5627 |
| `techqa_rag_eval_v1.1` (145159) | `dense_qdrant_bm25_rrf100` | 0.4444 | 0.6503 | 0.5096 | 0.5436 |
| `techqa_rag_eval_v1.1` (145159) | `dense_tech_bm25_rrf100` | 0.451 | 0.6503 | 0.5238 | 0.5548 |
| `watsonx_docs_qa_v1.1` (5968) | `qdrant_bm25_only_8` | 0.6296 | 0.7778 | 0.6713 | 0.6964 |
| `watsonx_docs_qa_v1.1` (5968) | `tech_bm25_only_8` | 0.5556 | 0.8148 | 0.6214 | 0.6662 |
| `watsonx_docs_qa_v1.1` (5968) | `dense_qdrant_bm25_rrf24` | 0.6667 | 0.8889 | 0.742 | 0.7784 |
| `watsonx_docs_qa_v1.1` (5968) | `dense_tech_bm25_rrf24` | 0.7037 | 0.8889 | 0.7685 | 0.7986 |
| `watsonx_docs_qa_v1.1` (5968) | `dense_qdrant_bm25_rrf100` | 0.6667 | 0.9259 | 0.7411 | 0.7855 |
| `watsonx_docs_qa_v1.1` (5968) | `dense_tech_bm25_rrf100` | 0.7037 | 0.963 | 0.7716 | 0.8174 |
| `redbooks_eval_v1` (6383) | `qdrant_bm25_only_8` | 0.3636 | 0.8182 | 0.521 | 0.568 |
| `redbooks_eval_v1` (6383) | `tech_bm25_only_8` | 0.303 | 0.8485 | 0.5263 | 0.5677 |
| `redbooks_eval_v1` (6383) | `dense_qdrant_bm25_rrf24` | 0.3636 | 0.8182 | 0.5326 | 0.5895 |
| `redbooks_eval_v1` (6383) | `dense_tech_bm25_rrf24` | 0.4242 | 0.8182 | 0.5694 | 0.5958 |
| `redbooks_eval_v1` (6383) | `dense_qdrant_bm25_rrf100` | 0.3636 | 0.7879 | 0.5275 | 0.5721 |
| `redbooks_eval_v1` (6383) | `dense_tech_bm25_rrf100` | 0.4242 | 0.7879 | 0.5644 | 0.5939 |
