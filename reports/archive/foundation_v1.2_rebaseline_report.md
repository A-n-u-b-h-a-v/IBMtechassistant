# Foundation Repair (`v1.2_fixed`) Re-Baseline Report

- Generated: `2026-12-13T17:41:22Z`
- Scope: C1–C6 foundation corrections (`configs/v1.2_fixed.yaml`), keeping frozen V0/V1 configs, collections (`288,137` pts), and `held_out` untouched.

## Stage 1 Dev Retrieval (`v1_2_fixed` vs Frozen `v1_baseline`, n=522, 0 LLM calls)

- **Official Pooled (n=319 answerable):** Hit@1=`0.4535`, Hit@8=`0.6757`, MRR@8=`0.5252`, nDCG@8=`0.5617`
- **Paired Delta vs V1 (Official Pooled):** Hit@8 `+0.0060` (95% CI `[-0.021, 0.036]`, McNemar p=`0.83882`), MRR@8 `-0.0087` (perm p=`0.4217`)

| Suite | Status | N (Ans) | Hit@1 | Hit@8 | MRR@8 | nDCG@8 | P@8 | p50 ms | p95 ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `techqa_rag_eval_v1.1` | `official_approved` | 455 (306) | 0.4346 | 0.6569 | 0.506 | 0.5426 | 0.2361 | 12.94 | 14.47 |
| `watsonx_docs_qa_v1.1` | `official_approved` | 27 (27) | 0.6667 | 0.8889 | 0.742 | 0.7784 | 0.3611 | 9.51 | 12.97 |
| `redbooks_eval_v1` | `provisional_pending_human_review` | 40 (33) | 0.3636 | 0.8182 | 0.5326 | 0.5895 | 0.1326 | 11.03 | 12.03 |

## Determinism Check (2 Consecutive Runs, n=25 per suite)

- `techqa_rag_eval_v1.1`: `25/25` exact chunk-rank matches
- `watsonx_docs_qa_v1.1`: `25/25` exact chunk-rank matches
- `redbooks_eval_v1`: `25/25` exact chunk-rank matches

## Evidence-Survival Analysis (`v1_2_fixed`, Answerable Dev Questions)

| Suite | Ans N | Index Present | Dense@24 | Sparse@24 | Union@24 | Fused@8 | In-Budget Compact | In-Budget Legacy | Tokens Saved | Loss (Idx / Pool / Fus / Ctx) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `techqa_rag_eval_v1.1` | 306 | 1.0 | 0.7059 | 0.6863 | 0.7908 | 0.6569 | 0.6569 | 0.6471 | 341.89 | 0 / 64 / 41 / 0 |
| `watsonx_docs_qa_v1.1` | 27 | 1.0 | 0.963 | 0.8889 | 1.0 | 0.8889 | 0.8889 | 0.8889 | 730.44 | 0 / 0 / 3 / 0 |
| `redbooks_eval_v1` | 33 | 1.0 | 0.8485 | 0.9394 | 0.9394 | 0.8182 | 0.8182 | 0.8182 | 151.06 | 0 / 2 / 4 / 0 |

## Historical Metric Correction Recomputation (Measurement Only — Not Architectural Gains)

| Condition | Completed Ans | Legacy Token F1 | Unicode Token F1 | Macro Cite Prec | Micro Cite Prec (Denom) |
|---|---:|---:|---:|---:|---:|
| `closed_book` | 59 | 0.189 | 0.189 | None | None (0) |
| `oracle_context` | 59 | 0.4631 | 0.4599 | 1.0 | 1.0 (62) |
| `v0_naive` | 59 | 0.3471 | 0.3465 | 0.5687 | 0.461 (154) |
| `v1_baseline` | 59 | 0.3585 | 0.3574 | 0.5779 | 0.4386 (171) |
