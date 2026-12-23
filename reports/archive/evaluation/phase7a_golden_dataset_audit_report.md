# Phase 7A Golden Dataset Audit Report

- Generated: `2026-12-14T13:18:56Z` | Total questions audited: `1085` (`dev=522`, `validation=276`, `held_out=287`)
- `held_out_text_accessed`: `False` | Prior validation note: `EXP-01A previously evaluated retrieval ablations on validation split; treat validation as previously exposed.`

## 1. Split & Manifest Integrity (`1,085` Questions)

| Suite | Status | Dev | Validation | Held-Out | Total | Cross-Split ID Overlap | Held-Out Locked |
|---|---|---:|---:|---:|---:|---:|---|
| `techqa_rag_eval_v1.1` | `official_approved` | 455 | 228 | 227 | 910 | 0 | True |
| `watsonx_docs_qa_v1.1` | `official_approved` | 27 | 18 | 30 | 75 | 0 | True |
| `redbooks_eval_v1` | `provisional_pending_independent_human_review` | 40 | 30 | 30 | 100 | 0 | True |

## 2. Development Split Verification (`522` Questions against Frozen `v1_2_fixed` Collections)

| Suite | Dev Total | Answerable | Unanswerable | Missing Doc | Missing Page | Low Ref Overlap (<0.35) | Short Ref (<6w) | Long Query (>512 BGE) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `techqa_rag_eval_v1.1` | 455 | 306 | 149 | 0 | 0 | 0 | 13 | 3 |
| `watsonx_docs_qa_v1.1` | 27 | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| `redbooks_eval_v1` | 40 | 33 | 7 | 0 | 0 | 0 | 1 | 0 |

## 3. Calibration v2 Dataset (`60` Dev-Only Cases, Pending Independent Human Review)

- SHA-256: `dcc3b4bc73fac9520b8f0900269a50359cac3732d20571fb51b5f297ed6114e2` | `human_reviewed_count=0` | `pending_human_review_count=60`
- Breakdown by failure mode: `{'faithful_exact': 14, 'proper_abstention': 6, 'false_positive_abstention': 5, 'incomplete_procedure': 8, 'hallucinated_claim': 7, 'version_confusion': 5, 'missed_abstention': 5, 'unsupported_claim_no_context_support': 5, 'misattributed_or_missing_citation': 5}`
