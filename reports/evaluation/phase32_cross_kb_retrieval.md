# Phase 32A: Cross-KB & Unified Mode Deterministic Retrieval (`v4_large`, `$0.00`)

> Single wired `V4LargeUnifiedRetriever` (`voyage-4-large` 1024d + `enhanced_versions=True` BM25 + RRF `k=60`, `prefetch=24`). **Metrics reported per corpus — never pooled.** Redbooks remains **provisional (page-span)**.

| Suite / Corpus | Mode | Metric Type | `n` | Hit@1 | Hit@8 | MRR@8 | RRF@24 | Exp-Corpus Top-1 | Top-8 Share | p50 / p95 ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `techqa_rag_eval_v1.1` | isolated | `official_doc` | 306 | 0.5686 (174) | 0.7974 (244) | 0.6417 | 0.8758 (268) | 1.0000 | 1.0000 | 365.55 / 689.23 |
| `techqa_rag_eval_v1.1` | unified `all` | `official_doc` | 306 | 0.4804 (147) | 0.6993 (214) | 0.5633 | 0.8007 (245) | 0.7386 | 0.5764 | 469.06 / 867.46 |
| `watsonx_docs_qa_v1.1` | isolated | `official_doc` | 27 | 0.7037 (19) | 0.9630 (26) | 0.7898 | 1.0000 (27) | 1.0000 | 1.0000 | 21.86 / 28.11 |
| `watsonx_docs_qa_v1.1` | unified `all` | `official_doc` | 27 | 0.5556 (15) | 0.8148 (22) | 0.6454 | 0.9259 (25) | 0.6667 | 0.5046 | 204.38 / 297.65 |
| `redbooks_eval_v1` | isolated | `provisional_page_span` | 33 | 0.4545 (15) | 0.8485 (28) | 0.6222 | 0.9697 (32) | 1.0000 | 1.0000 | 30.01 / 40.84 |
| `redbooks_eval_v1` | unified `all` | `provisional_page_span` | 33 | 0.4242 (14) | 0.8182 (27) | 0.5664 | 0.9394 (31) | 0.7879 | 0.6439 | 294.29 / 450.69 |
