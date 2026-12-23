# Phase 8C Targeted Query Engineering Report

- Generated: `2026-12-15T00:38:20Z` | Selected: `['Q1_det_norm', 'Q3_multi_query']` | Paid Cost: `$0.00` | `held_out`: locked

## 1. Component-Level Screening (`n=48` Official Dev)

| Strategy | Hit@1 | Hit@8 | Prec@8 | Rec@8 | MRR@8 | nDCG@8 | Recall@48 | Gold Packed | Ident Pres | Fallbacks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Q0_control` | 0.5263 | 0.7895 | 0.1776 | 0.7895 | 0.6368 | 0.6756 | 0.8421 | 0.7895 | 1.0 | 0 |
| `Q1_det_norm` | 0.5263 | 0.8158 | 0.1809 | 0.8158 | 0.6434 | 0.6869 | 0.8421 | 0.8158 | 1.0 | 0 |
| `Q2_llm_rewrite` | 0.4737 | 0.7368 | 0.1711 | 0.7368 | 0.5765 | 0.6163 | 0.8158 | 0.7368 | 1.0 | 0 |
| `Q3_multi_query` | 0.5 | 0.8158 | 0.1776 | 0.8158 | 0.6129 | 0.6628 | 0.8684 | 0.8158 | 1.0 | 1 |

## 2. Pipeline-Level Official Evaluation (`n=48`, `P0` Prompt)

| Condition | Scorable | Hit@8 | CtxRel | Groundedness | AnsRel | Correctness | Completeness | Cite Doc Prec | Cite Sup | Abst F1 | Unsup Claim | Est \$/Ans | Est \$/Correct |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `v1_2_fixed` | 48/48 | 0.7632 | 0.8142 | 0.885 | 0.8725 | 0.7606 | 0.8012 | 0.5219 | 0.912 | 0.4545 | 0.0833 | 0.000988 | 0.001394 |
| `v2_doc2_P0` | 48/48 | 0.7895 | 0.8074 | 0.8679 | 0.8616 | 0.7203 | 0.7717 | 0.4786 | 0.9097 | 0.3636 | 0.0833 | 0.001011 | 0.001516 |
| `Q1_det_norm` | 48/48 | 0.8158 | 0.8026 | 0.8666 | 0.858 | 0.7137 | 0.7552 | 0.5153 | 0.8979 | 0.3636 | 0.0833 | 0.00089 | 0.001423 |
| `Q3_multi_query` | 48/48 | 0.8158 | 0.7752 | 0.8522 | 0.8355 | 0.7013 | 0.7484 | 0.4511 | 0.8951 | 0.3636 | 0.1389 | 0.001207 | 0.002146 |
