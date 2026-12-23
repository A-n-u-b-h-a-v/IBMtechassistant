# TechAssist V0 vs V1 Measured Baseline Report (TASK-BASE-02)

- **Generated:** 2026-12-13T01:47:27Z | **Eval:** `v1.1` | **Dataset:** `v1.1` (`dev` split; `held_out` locked)
- **Cost:** `$0.00` | **Generator Pin:** `sensenova-6.8-flash-lite` | **Provisional Judge:** `gemma-4-31b` | **Ragas:** `0.4.4` (`deepeval` not installed)
- **Stage 1 Retrieval:** Complete (`522/522` dev Qs, `0` LLM calls) | **Stage 2 Generation:** Complete (`288/288` Q×cond) | **Stage 3 Semantic:** `incomplete_provider_quota_blocked` (`102/288` Gemma judge ok; Ragas `infra_rate_limit_blocked`)

> **Honesty, Attribution & Benchmark Classification Notice:** Observed V1 vs V0 differences reflect combined ingestion + chunking + hybrid retrieval changes; no individual V1 technique is claimed causal without isolated ablation. `techqa_rag_eval_v1.1` and `watsonx_docs_qa_v1.1` are **official approved benchmarks**; `redbooks_eval_v1` is **provisional pending independent human review** (never pooled into official aggregates). Stage 3 semantic evaluation is explicitly **INCOMPLETE** due to upstream FreeLLMAPI HTTP 429 `provider_limit` exhaustion without `Retry-After`; missing scores are NEVER imputed as `0.0`.

## 1. Stage 1 — Full Dev Retrieval (`n=522`, `0` LLM Calls)

- **Official Pooled Hit@8 (`n=333` answerable):** V0 `0.6547` (`65.47%`) -> V1 `0.6697` (`66.97%`), paired Δ `+1.50 pp` (`+0.0150`), 95% paired bootstrap CI `[-0.0180, +0.0480]` — **includes zero** (not statistically significant at α=0.05; McNemar `p=0.48685`, `19` V1-only wins vs `14` V0-only).
- **Long-Query (>512 BGE Token) Accounting:** `3` TechQA dev queries (`DEV_Q067, DEV_Q152, TRAIN_Q083`) failed BGE-small encoding due to >512-token length and are preserved in the original primary denominator (`n=306` TechQA answerable / `n=333` official pooled); conditional retrievable sensitivity (`n=304` / `n=331`) is reported alongside.

| Suite | Status | V0 Hit@1 | V1 Hit@1 | Δ Hit@1 | V0 Hit@8 | V1 Hit@8 | Δ Hit@8 (95% CI) | V0 MRR@8 | V1 MRR@8 | V0 nDCG@8 | V1 nDCG@8 |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| `techqa_rag_eval_v1.1` | official_approved | 0.4248 | 0.4412 | +0.0163 | 0.634 | 0.6471 | +0.0131 [-0.0229, +0.0490] | 0.5004 | 0.5114 | 0.5334 | 0.5444 |
| `watsonx_docs_qa_v1.1` | official_approved | 0.7037 | 0.7037 | +0.0000 | 0.8889 | 0.9259 | +0.0370 [-0.0741, +0.1481] | 0.7759 | 0.7883 | 0.8041 | 0.8226 |
| `redbooks_eval_v1` | provisional_pending_human_review | 0.3939 | 0.4242 | +0.0303 | 0.7273 | 0.8788 | +0.1515 [+0.0000, +0.3030] | 0.5252 | 0.5864 | 0.5556 | 0.633 |
| **Official Pooled (`n=333`)** | official_approved | 0.4474 | 0.4625 | +0.0150 | 0.6547 | 0.6697 | +0.0150 [-0.0180, +0.0480] | 0.5227 | 0.5339 | 0.5553 | 0.5669 |

## 2. Stage 2 — Representative 72-Question Generation (`288/288` Complete) & Control Limitations

- **`closed_book` Control Label:** `no-context grounded control (strict grounded_qa_v1 prompt retained; 72/72 abstained — measures prompt-abiding abstention rather than unconstrained parametric recall)`.
- **`oracle_context` Limitations (`reliable_generation_upper_bound = false`):** Oracle results MUST NOT be treated as reliable generation upper bounds: TechQA oracle_contexts pass full Technote documents (up to 10,864 tokens), causing 2/20 answerable cases to exceed the 3,000-token context budget and heavy needle-in-haystack dilution (8/20 FP abstentions); Redbooks oracle_contexts are short 7-27 token verbatim anchors lacking surrounding explanation, causing 14/21 FP abstentions under strict grounding.

| Suite | Condition | Comp Rate | Token F1 | Cite Validity | Cite Doc Prec (Macro / Micro) | Abstention F1 | Judge Reconciliation (`ok / exp`, `att`) | Cond. Judge Correctness* | Cond. Judge Faithfulness* |
|---|---|---:|---:|---:|---|---:|---|---:|---:|
| `techqa_rag_eval_v1.1` | `closed_book (no-context grounded control)` | 1.0 | 0.1706 | None | n/a | 0.5 | 30/30 (att=30, infra=0, unatt=0) | 1.0 | 1.0 |
| `techqa_rag_eval_v1.1` | `oracle_context` | 1.0 | 0.3885 | 1.0 | 1.0 / 1.0 | 0.7143 | 30/30 (att=30, infra=0, unatt=0) | 0.8067 | 0.9667 |
| `techqa_rag_eval_v1.1` | `v0_naive` | 1.0 | 0.2368 | 1.0 | 0.2943 / 0.1087 | 0.2308 | 28/30 (att=30, infra=1, unatt=0) | 0.8214 | 0.9429 |
| `techqa_rag_eval_v1.1` | `v1_baseline` | 1.0 | 0.2303 | 1.0 | 0.3125 / 0.1275 | 0.3 | 14/30 (att=30, infra=13, unatt=0) | 0.9286 | 0.9286 |
| `watsonx_docs_qa_v1.1` | `closed_book (no-context grounded control)` | 1.0 | 0.1961 | None | n/a | n/a (abs=1.0) | 0/18 (att=18, infra=18, unatt=0) | None | None |
| `watsonx_docs_qa_v1.1` | `oracle_context` | 1.0 | 0.6949 | 1.0 | 1.0 / 1.0 | n/a (abs=0.0) | 0/18 (att=18, infra=18, unatt=0) | None | None |
| `watsonx_docs_qa_v1.1` | `v0_naive` | 1.0 | 0.4669 | 1.0 | 0.6537 / 0.5625 | n/a (abs=0.0556) | 0/18 (att=15, infra=15, unatt=3) | None | None |
| `watsonx_docs_qa_v1.1` | `v1_baseline` | 1.0 | 0.5401 | 1.0 | 0.6546 / 0.5106 | n/a (abs=0.0) | 0/18 (att=0, infra=0, unatt=18) | None | None |
| `redbooks_eval_v1` | `closed_book (no-context grounded control)` | 1.0 | 0.2004 | None | n/a | 0.2222 | 0/24 (att=0, infra=0, unatt=24) | None | None |
| `redbooks_eval_v1` | `oracle_context` | 1.0 | 0.3355 | 1.0 | 1.0 / 1.0 | 0.3 | 0/24 (att=0, infra=0, unatt=24) | None | None |
| `redbooks_eval_v1` | `v0_naive` | 1.0 | 0.3496 | 1.0 | 0.7278 / 0.7083 | 0.6 | 0/24 (att=0, infra=0, unatt=24) | None | None |
| `redbooks_eval_v1` | `v1_baseline` | 1.0 | 0.325 | 1.0 | 0.7648 / 0.6667 | 0.8571 | 0/24 (att=0, infra=0, unatt=24) | None | None |

*`Cond. Judge Correctness` and `Faithfulness` are provisional `gemma-4-31b` scores conditional strictly on `scored_ok` responses (`None` when `scored_ok=0`).*

### Matched V0 vs V1 Failure & Context Fragmentation Summary (72-Question Sample)

| Suite | Cond | Gold in Ret | Gold in 3k Ctx | Truncations | Multi-Chunk Same-Doc Dup | Avg Uniq Docs | FP Abstain (w/ Gold in Ctx) | FN Missed Abstain |
|---|---|---:|---:|---:|---:|---:|---|---:|
| `techqa_rag_eval_v1.1` | `v0_naive` | 12/20 | 12/20 | 9 | 15/20 | 6.25 | 13 (7) | 7 |
| `techqa_rag_eval_v1.1` | `v1_baseline` | 11/20 | 11/20 | 14 | 14/20 | 6.05 | 7 (4) | 7 |
| `watsonx_docs_qa_v1.1` | `v0_naive` | 17/18 | 17/18 | 17 | 13/18 | 4.33 | 1 (1) | 0 |
| `watsonx_docs_qa_v1.1` | `v1_baseline` | 17/18 | 17/18 | 6 | 15/18 | 4.94 | 0 (0) | 0 |
| `redbooks_eval_v1` | `v0_naive` | 15/21 | 15/21 | 11 | 21/21 | 1.9 | 4 (0) | 0 |
| `redbooks_eval_v1` | `v1_baseline` | 20/21 | 19/21 | 11 | 21/21 | 2.1 | 1 (0) | 0 |

## 3. Stage 3 — Incomplete Provisional Semantic Evaluation Reconciliation

- **Semantic Evaluation Status:** `incomplete_provider_quota_blocked`
- **Gemma 4 31B Judge Totals (`n=288`):** `attempted=171`, `scored_ok=102`, `parse_error=0`, `truncated=4`, `infra_error=65`, `unattempted=117` (`102 + 0 + 4 + 65 + 117 = 288`).
- **Ragas `0.4.4` Status:** `infra_rate_limit_blocked` across all 6 `(suite × V0/V1)` sub-runs; missing scores are left empty (`{}`), never imputed as `0.0`.
- **Provider Circuit Breaker:** `ProviderCircuitBreaker` implemented in `src/techassist/evaluation/circuit_breaker.py` to halt live dispatch immediately on persistent HTTP 429 `provider_limit` without `Retry-After`.

## 4. Prioritized V2 Hypotheses & Proposed `TASK-EXP-01` (Retrieval-Only Ablations)

- **P0 (`HYP-V2-01_RERANKING`):** Sub-optimal top-rank precision / rank gap between HitRate@1 and HitRate@8 -> Cross-encoder reranking over wider dense+BM25 RRF candidate pool (isolated variable vs frozen V1)
- **P1 (`HYP-V2-02_EVIDENCE_EXPANSION_AND_COALESCING`):** Same-document chunk duplication, context-budget truncation, and FP abstentions when gold is retrieved -> Document-coalescing / sibling-chunk merge & bounded top-k budget tuning (first tested as retrieval-only ablation, then generation)
- **P2 (`HYP-V2-03_LONG_QUERY_AND_VERSION_HANDLING`):** Hard BGE >512-token query rejections and product-version / multi-hop misses -> Deterministic query sliding-window / chunk-pooled embedding for >512-token queries + metadata version-aware filtering

### Proposed `TASK-EXP-01` Retrieval-Only Ablations (`0` LLM calls, `$0.00`)

- **P0 (`EXP-01A_CROSS_ENCODER_RERANKING`):** Add local cross-encoder reranker (e.g., BAAI/bge-reranker-base) over top-24 RRF candidates before top-8 cutoff — Hypothesis: Close the 20.72 pp gap between official V1 Hit@1 (0.4625) and Hit@8 (0.6697) without losing recall.
- **P1 (`EXP-01B_EVIDENCE_EXPANSION_COALESCING`):** Per-doc chunk diversity cap / adjacent-chunk window coalescing on retrieved top-k — Hypothesis: Reduce same-doc chunk duplication (TechQA 14/20, watsonx 15/18, Redbooks 21/21) and eliminate gold losses under the 3,000-token budget (RB_Q013).
- **P2 (`EXP-01C_LONG_QUERY_HANDLING`):** Mean-pooled sliding window BGE embedding + BM25 for queries >512 tokens (replacing hard EmbeddingTruncationError rejection) — Hypothesis: Recover deterministic retrieval for the 3 long TechQA stacktrace queries without altering <=512-token embeddings.
