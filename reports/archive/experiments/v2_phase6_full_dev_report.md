# V2 Phase 6 Full-Corpus Experimental Index & 522-Question Dev Evaluation

- Generated: `2026-12-14T11:18:16Z` | Index: `voyage-4-nano 1024d` (`157,510` pts across all 3 corpora) | Paid cost: `$0.00` | `held_out`: locked | Long-query failures: `0`

## Official Pooled Results (`n=333` Answerables: 306 TechQA + 27 watsonx)

| Config | Hit@1 | Hit@8 | MRR@8 | nDCG@8 | P@8 | Delta Hit@8 vs V1.2 (95% CI, McNemar p) |
|---|---:|---:|---:|---:|---:|---|
| `v1_2_fixed` (`BGE 384d + Qdrant/bm25`, P=24) | 0.4535 | 0.6817 | 0.5259 | 0.5636 | 0.247 | baseline |
| `v2_voyage1024_qdrant_bm25_rrf24` | 0.5195 | 0.7237 | 0.5837 | 0.6175 | 0.2827 | `+0.0420` ([0.003, 0.0811], p=0.048767) |
| `v2_voyage1024_tech_bm25_rrf24` | 0.5405 | 0.7297 | 0.6102 | 0.6399 | 0.2755 | `+0.0480` ([0.009, 0.0871], p=0.022629) |
| `v2_voyage1024_tech_bm25_rrf100` | 0.5405 | 0.7237 | 0.6045 | 0.6336 | 0.2744 | `+0.0420` ([0.003, 0.0811], p=0.048767) |

## Per-Suite Breakdown (`n=522` Total Dev Questions)

| Mode | Suite | Hit@1 | Hit@8 | MRR@8 | Packed@3000 | Uncached p50 / p95 (ms) |
|---|---|---:|---:|---:|---:|---|
| `v2_voyage1024_qdrant_bm25_rrf24` | `techqa_rag_eval_v1.1` | 0.5065 | 0.7059 | 0.5711 | 0.6993 | 863.32 / 1159.59 |
| `v2_voyage1024_qdrant_bm25_rrf24` | `watsonx_docs_qa_v1.1` | 0.6667 | 0.9259 | 0.7262 | 0.9259 | 53.69 / 60.66 |
| `v2_voyage1024_qdrant_bm25_rrf24` | `redbooks_eval_v1` | 0.5152 | 0.8788 | 0.6498 | 0.8788 | 56.51 / 62.3 |
| `v2_voyage1024_tech_bm25_rrf24` | `techqa_rag_eval_v1.1` | 0.5327 | 0.7124 | 0.5984 | 0.7124 | 863.32 / 1159.59 |
| `v2_voyage1024_tech_bm25_rrf24` | `watsonx_docs_qa_v1.1` | 0.6296 | 0.9259 | 0.7432 | 0.9259 | 53.69 / 60.66 |
| `v2_voyage1024_tech_bm25_rrf24` | `redbooks_eval_v1` | 0.4848 | 0.8788 | 0.6346 | 0.8788 | 56.51 / 62.3 |
| `v2_voyage1024_tech_bm25_rrf100` | `techqa_rag_eval_v1.1` | 0.5327 | 0.7092 | 0.5935 | 0.7092 | 863.32 / 1159.59 |
| `v2_voyage1024_tech_bm25_rrf100` | `watsonx_docs_qa_v1.1` | 0.6296 | 0.8889 | 0.7296 | 0.8889 | 53.69 / 60.66 |
| `v2_voyage1024_tech_bm25_rrf100` | `redbooks_eval_v1` | 0.4848 | 0.8788 | 0.6346 | 0.8788 | 56.51 / 62.3 |

## Stratified 72-Q Sample: `Voyage1024 + TechnicalBM25` + `Gemini Decisions` Reranker

- Official Answerables (`n=38`): `V2 RRF@24` Hit@1=`0.5263`, Hit@8=`0.7895`, MRR@8=`0.6368` → **`+ Gemini Decisions`**: Hit@1=`0.7105`, **Hit@8=`0.7895`**, MRR@8=`0.7456` (errors=`0`, cost=`$0.00`).
- Redbooks Provisional (`n=21`): **Hit@8=`0.8571`**, Hit@1=`0.6667`.
