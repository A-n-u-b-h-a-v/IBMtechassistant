# V2 Phase 6 Addendum — Chunking, Latency, V1.2 Reconciliation, Dedup & Gemini@50

- Generated: `2026-12-14T12:14:35Z` | Paid cost: `$0.00` | `held_out`: locked | Validation exposure note: `EXP-01A` previously accessed validation.
- Frozen collections verified intact: `v1.1` = `288137` pts, `v1.2` = `157510` pts.

## 1. Controlled Chunking Comparisons (Item 6 & Item 7)

### watsonxDocsQA Full Corpus (`1,144` docs, `n=27` answerables, chunk delta `+18.35%`: `5,968 -> 7,063`)

| Arm | Dim | Lexicon | Hit@1 | Hit@8 | MRR@8 | nDCG@8 | Packed@3000 |
|---|---:|---|---:|---:|---:|---:|---:|
| `wx_v12_1024` | 1024 | Qdrant/bm25 | 0.6667 | 0.9259 | 0.7262 | 0.7723 | 0.9259 |
| `wx_v12_1024` | 1024 | TechnicalBM25 | 0.6296 | 0.9259 | 0.7432 | 0.7888 | 0.9259 |
| `wx_v2chunk_1024_matryoshka` | 1024 | Qdrant/bm25 | 0.6667 | 0.963 | 0.7452 | 0.7959 | 0.963 |
| `wx_v2chunk_1024_matryoshka` | 1024 | TechnicalBM25 | 0.7037 | 0.9259 | 0.7698 | 0.8078 | 0.9259 |
| `wx_v12_2048` | 2048 | Qdrant/bm25 | 0.6667 | 0.963 | 0.7322 | 0.7853 | 0.963 |
| `wx_v12_2048` | 2048 | TechnicalBM25 | 0.6667 | 0.9259 | 0.7617 | 0.8025 | 0.9259 |
| `wx_v2chunk_2048` | 2048 | Qdrant/bm25 | 0.6667 | 0.9259 | 0.7349 | 0.7794 | 0.9259 |
| `wx_v2chunk_2048` | 2048 | TechnicalBM25 | 0.7037 | 0.9259 | 0.7679 | 0.8062 | 0.9259 |

### TechQA Controlled Bounded Dev Pool (`1,399` docs: 199 gold + 1,200 hard distractors; NOT full corpus; `+29.41%`: `7,791 -> 10,082`)

| Arm | Dim | Lexicon | Hit@1 | Hit@8 | MRR@8 | nDCG@8 | Packed@3000 |
|---|---:|---|---:|---:|---:|---:|---:|
| `tq_pool_v12_1024` | 1024 | Qdrant/bm25 | 0.5556 | 0.7745 | 0.623 | 0.6594 | 0.768 |
| `tq_pool_v12_1024` | 1024 | TechnicalBM25 | 0.5817 | 0.7876 | 0.6492 | 0.6828 | 0.7843 |
| `tq_pool_v2chunk_1024` | 1024 | Qdrant/bm25 | 0.585 | 0.768 | 0.6398 | 0.6705 | 0.768 |
| `tq_pool_v2chunk_1024` | 1024 | TechnicalBM25 | 0.5719 | 0.7843 | 0.6409 | 0.6759 | 0.7843 |

- **Redbooks Smaller-Typed Candidate (Item 7):** `6383 -> 9829` chunks (`+54.0%`), Hit@8=`0.9394`, complete source-span evidence unchanged at `0.7879` (`retained_as_candidate_not_promoted`).

## 2. Per-Mode Uncached Latency Breakdown (`p50 / p95 ms` vs `500 ms` Gate)

| Suite | `qdrant_bm25_rrf24` (Gate<=500ms) | `tech_bm25_rrf24` (Py) | `tech_bm25_rrf100` (Py) | Ollama Embed p50 | Qdrant Dense+Sparse p50 | Py TechBM25 p50 |
|---|---:|---:|---:|---:|---:|---:|
| `techqa_rag_eval_v1.1` | 61.11 / 214.59 (p95<=500: True) | 854.44 / 1466.4 | 890.64 / 1312.64 | 36.61 | 20.66 | 809.12 |
| `watsonx_docs_qa_v1.1` | 51.23 / 71.72 (p95<=500: True) | 61.5 / 85.84 | 70.08 / 92.05 | 35.25 | 15.77 | 16.93 |
| `redbooks_eval_v1` | 42.68 / 46.09 (p95<=500: True) | 55.83 / 63.37 | 61.59 / 66.89 | 31.13 | 10.66 | 18.02 |

## 3. True Frozen V1.2 Reconciliation, V2 Pool Recall & Dedup Ablation (`n=333` Official)

- `v1_2_fixed` fail-closed (matches `reports/foundation_v1.2_rebaseline.json`=False): Hit@1=`0.4535`, Hit@8=`0.6817`, MRR@8=`0.5259`.
- `v1_2_fixed` sparse-fallback on long queries: Hit@1=`0.4535`, Hit@8=`0.6817`, MRR@8=`0.5259`.

| Pool Depth | Dense Pool Recall | TechnicalBM25 Recall | Qdrant BM25 Recall | Union(Dense+Tech) Recall | RRF@D Recall |
|---:|---:|---:|---:|---:|---:|
| 24 | 0.8048 | 0.7417 | 0.7027 | 0.8559 | 0.8168 |
| 50 | 0.8378 | 0.7778 | 0.7628 | 0.8769 | 0.8679 |
| 100 | 0.8739 | 0.8438 | 0.8138 | 0.9189 | 0.8829 |
| 200 | 0.9069 | 0.8739 | 0.8649 | 0.9369 | 0.9249 |

- **V1.2 Reconciliation Note:** Live `ConfigurableRAGPipeline.from_yaml('configs/v1.2_fixed.yaml')` against the frozen `v1_2_fixed` Qdrant collections yields `203/306` TechQA + `24/27` watsonx = `227/333` (**`0.6817`** Hit@8) vs `201/306 + 24/27` (**`0.6757`**) in historical `reports/foundation_v1.2_rebaseline.json` (2 borderline HNSW queries). Answerable truncated queries (`DEV_Q067`, `TRAIN_Q083`) score `0/2` under both fail-closed and sparse-fallback.

| Variant (`V2 Voyage1024 + TechBM25`) | Hit@1 | Hit@8 | MRR@8 | Packed@3000 | Delta Hit@8 vs Live V1.2 Fail-Closed (0.6817) | Delta Hit@8 vs V1.2 SparseFB (0.6817) |
|---|---:|---:|---:|---:|---|---|
| `v2_tech_bm25_rrf24_raw` | 0.5405 | 0.7297 | 0.6102 | 0.7297 | `+0.0480` ([0.009, 0.0871], p=0.022629) | `+0.0480` ([0.009, 0.0871], p=0.022629) |
| `v2_tech_bm25_rrf24_dedup_doc2_pdfpage` | 0.5405 | 0.7357 | 0.6114 | 0.7357 | `+0.0541` ([0.015, 0.0931], p=0.00956) | `+0.0541` ([0.015, 0.0931], p=0.00956) |
| `v2_tech_bm25_rrf24_dedup_doc1_pdfpage` | 0.5405 | 0.7508 | 0.616 | 0.7508 | `+0.0691` ([0.03, 0.1081], p=0.001089) | `+0.0691` ([0.03, 0.1081], p=0.001089) |
| `v2_tech_bm25_rrf100_raw` | 0.5405 | 0.7237 | 0.6045 | 0.7237 | `+0.0420` ([0.003, 0.0811], p=0.048767) | `+0.0420` ([0.003, 0.0811], p=0.048767) |
| `v2_tech_bm25_rrf100_dedup_doc2_pdfpage` | 0.5405 | 0.7267 | 0.6061 | 0.7267 | `+0.0450` ([0.006, 0.0841], p=0.035698) | `+0.0450` ([0.006, 0.0841], p=0.035698) |
| `v2_tech_bm25_rrf100_dedup_doc1_pdfpage` | 0.5405 | 0.7447 | 0.6117 | 0.7447 | `+0.0631` ([0.024, 0.1021], p=0.002459) | `+0.0631` ([0.024, 0.1021], p=0.002459) |

## 4. Stratified 72-Q Sample: `Gemini_Decisions_free` Over V2 `RRF@50` (`$0.00`)

- Official (`n=38`): `V2 RRF@24` Hit@1=`0.5263`, Hit@8=`0.7895`, MRR@8=`0.6368`
- **`V2 RRF@50 + Gemini Decisions (raw top-8)`**: **Hit@1=`0.6842`**, **Hit@8=`0.7632`**, **MRR@8=`0.7193`**, Packed@3000=`0.7632` (delta vs RRF@24 Hit@8=`-0.0263`, p=1.0).
- **`V2 RRF@50 + Gemini Decisions + Dedup(doc1/pdfpage)`**: **Hit@1=`0.6842`**, **Hit@8=`0.7632`**, **MRR@8=`0.7193`**, Packed@3000=`0.7632` (delta vs RRF@24 Hit@8=`-0.0263`, p=1.0).
- Redbooks Provisional (`n=21`): raw Hit@1=`0.4762`, Hit@8=`0.8571`, MRR@8=`0.5989` | dedup(doc_id,page) Hit@1=`0.4762`, Hit@8=`0.8571`, MRR@8=`0.6077`.
- Uncached latency (`n=59`): p50=`2440.82 ms`, p95=`59057.67 ms` (500ms gate pass=`False`, single-shot-50=`True`, errors=`0`, circuit_tripped=`False`).
