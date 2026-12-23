# Phase 33: Global Unified Retrieval vs Phase 32A (`$0.00`, identical dev queries)

> Shared BM25 index: **`56511` chunks** across 3 `*_v4large_1024d` collections (warm load `79.97 s`). Global dense ranking + single shared BM25 + single global RRF (`k=60`, `prefetch=24`). **Reported per corpus — never pooled.** Redbooks = provisional page-span.

| Suite / Corpus | `n` | Mode | Hit@1 | Hit@8 | MRR@8 | RRF@24 | Exp Top-1 | Top-8 Share | p50 / p95 ms | Δ Hit@8 vs P32A |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `techqa_rag_eval_v1.1` | 306 | isolated (parity) | 0.5686 (174) | 0.7974 (244) | 0.6417 | 0.8758 (268) | 1.0000 | 1.0000 | 330.08 / 582.47 | 0.0000 |
| `techqa_rag_eval_v1.1` | 306 | unified P32A (naive) | 0.4804 (147) | 0.6993 (214) | 0.5633 | 0.8007 (245) | 0.7386 | 0.5764 | 469.06 / 867.46 | — |
| `techqa_rag_eval_v1.1` | 306 | **unified P33 (global)** | 0.5654 (173) | 0.7941 (243) | 0.6390 | 0.8758 (268) | 0.9837 | 0.9788 | 392.85 / 734.51 | **+0.0948** |
| `watsonx_docs_qa_v1.1` | 27 | isolated (parity) | 0.7037 (19) | 0.9630 (26) | 0.7898 | 1.0000 (27) | 1.0000 | 1.0000 | 20.95 / 200.51 | 0.0000 |
| `watsonx_docs_qa_v1.1` | 27 | unified P32A (naive) | 0.5556 (15) | 0.8148 (22) | 0.6454 | 0.9259 (25) | 0.6667 | 0.5046 | 204.38 / 297.65 | — |
| `watsonx_docs_qa_v1.1` | 27 | **unified P33 (global)** | 0.6667 (18) | 0.9630 (26) | 0.7615 | 1.0000 (27) | 0.9630 | 0.9398 | 173.11 / 262.12 | **+0.1482** |
| `redbooks_eval_v1` | 33 | isolated (parity) | 0.4545 (15) | 0.8485 (28) | 0.6222 | 0.9697 (32) | 1.0000 | 1.0000 | 32.94 / 101.36 | 0.0000 |
| `redbooks_eval_v1` | 33 | unified P32A (naive) | 0.4242 (14) | 0.8182 (27) | 0.5664 | 0.9394 (31) | 0.7879 | 0.6439 | 294.29 / 450.69 | — |
| `redbooks_eval_v1` | 33 | **unified P33 (global)** | 0.3939 (13) | 0.8182 (27) | 0.5629 | 0.9697 (32) | 0.9394 | 0.8068 | 269.69 / 468.9 | **+0.0000** |
