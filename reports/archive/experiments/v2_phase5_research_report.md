# V2 Phase 5 Research Report (Official Benchmarks, Technical BM25, Pool Depths & Rerankers)

- Generated: `2026-12-13T21:54:40Z` | Paid cost: `$0.00` | `held_out`: locked

## Candidate Pool Depths (`24, 50, 100, 200`) on Full `v1_2_fixed` Collections

| Suite | Depth | Dense Pool | Sparse Pool | Union Pool | RRF Hit@1 | RRF Hit@8 | RRF MRR@8 | p50 / p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `techqa_rag_eval_v1.1` | 24 | 0.7059 | 0.6863 | 0.7908 | 0.4346 | 0.6569 | 0.506 | 11.59 / 14.95 |
| `techqa_rag_eval_v1.1` | 50 | 0.7712 | 0.7484 | 0.8595 | 0.4412 | 0.6471 | 0.5064 | 15.99 / 20.63 |
| `techqa_rag_eval_v1.1` | 100 | 0.8333 | 0.7974 | 0.8987 | 0.4444 | 0.6503 | 0.5096 | 21.62 / 24.92 |
| `techqa_rag_eval_v1.1` | 200 | 0.8562 | 0.8529 | 0.9183 | 0.4444 | 0.6503 | 0.5096 | 31.08 / 36.85 |
| `watsonx_docs_qa_v1.1` | 24 | 0.963 | 0.8889 | 1.0 | 0.6667 | 0.8889 | 0.742 | 8.85 / 11.12 |
| `watsonx_docs_qa_v1.1` | 50 | 0.963 | 0.9259 | 1.0 | 0.6667 | 0.8519 | 0.7275 | 12.65 / 15.51 |
| `watsonx_docs_qa_v1.1` | 100 | 1.0 | 1.0 | 1.0 | 0.6667 | 0.9259 | 0.7411 | 20.19 / 25.05 |
| `watsonx_docs_qa_v1.1` | 200 | 1.0 | 1.0 | 1.0 | 0.6667 | 0.9259 | 0.7411 | 31.16 / 35.76 |
| `redbooks_eval_v1` | 24 | 0.8485 | 0.9394 | 0.9394 | 0.3636 | 0.8182 | 0.5326 | 7.89 / 10.6 |
| `redbooks_eval_v1` | 50 | 0.8788 | 0.9394 | 0.9394 | 0.3636 | 0.7879 | 0.5275 | 11.8 / 13.13 |
| `redbooks_eval_v1` | 100 | 0.9091 | 0.9697 | 0.9697 | 0.3636 | 0.7879 | 0.5275 | 18.67 / 21.91 |
| `redbooks_eval_v1` | 200 | 0.9394 | 0.9697 | 0.9697 | 0.3636 | 0.7879 | 0.5275 | 41.19 / 45.98 |

## Identical-Pool Reranker Comparison (Official Answerables n=38, top-24 `v1_2_fixed` pools)

| Arm | Official Hit@1 | Official Hit@8 | Official MRR@8 | Official nDCG@8 | Redbooks Hit@8 (Prov) | Rerank p50 / p95 (ms) |
|---|---:|---:|---:|---:|---:|---|
| `R0_v12_rrf_baseline` | 0.5789 | 0.7368 | 0.6318 | 0.6574 | 0.8571 | 0.0 / 0.0 |
| `R1_local_minilm_l6_v2` | 0.5789 | 0.7632 | 0.6382 | 0.6686 | 1.0 | 3252.6 / 3744.24 |
| `R2_gemini_decisions_free` | 0.6842 | 0.8158 | 0.7346 | 0.7551 | 0.9524 | 1630.46 / 56012.98 |
- `R3_voyage_hosted_reranker`: `not_run_unconfigured` (`VOYAGE_API_KEY` not present in `.env`; zero paid inference enforced).
