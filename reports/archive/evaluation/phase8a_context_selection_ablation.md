# Phase 8A Controlled Context-Selection Ablation

- Generated: `2026-12-14T20:05:49Z` | Selected for Stage 2: `['v2_doc2', 'v2_doc3']` | Winner: `v2_doc2` | Paid Cost: `$0.00` | `held_out`: locked

## 1. Stage 1 Deterministic Retrieval & Evidence Coverage (`n=422` Official Dev)

| Config | Hit@1 | Hit@8 | Prec@8 | Rec@8 | MRR@8 | nDCG@8 | Gold In Packed Ctx | Mean Gold Chunks | Avg Uniq Docs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `v2_doc1` | 0.5405 | 0.7568 | 0.0946 | 0.7568 | 0.6167 | 0.6511 | 0.7568 | 0.757 | 7.88 |
| `v2_doc2` | 0.5405 | 0.7417 | 0.167 | 0.7417 | 0.6122 | 0.6441 | 0.7417 | 1.333 | 6.25 |
| `v2_doc3` | 0.5405 | 0.7387 | 0.2181 | 0.7387 | 0.6114 | 0.6428 | 0.7387 | 1.742 | 5.73 |
| `v2_uncapped` | 0.5405 | 0.7357 | 0.2774 | 0.7357 | 0.6109 | 0.6418 | 0.7357 | 2.21 | 5.36 |

## 2. Stage 2 Matched Semantic Evaluation (`n=48` Official Dev)

| Condition | Scorable | Hit@8 | Gold Packed | CtxRel | Groundedness | AnsRel | Correctness | Completeness | Cite Doc Prec | Cite Sup | Abst F1 | Unsup Claim Rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `v1_2_fixed` | 48/48 | 0.7632 | 0.7632 | 0.8142 | 0.885 | 0.8725 | 0.7606 | 0.8012 | 0.5219 | 0.912 | 0.4545 | 0.0833 |
| `v2_doc1` | 48/48 | 0.8421 | 0.8421 | 0.7449 | 0.8599 | 0.842 | 0.6742 | 0.7348 | 0.3558 | 0.9038 | 0.32 | 0.1212 |
| `v2_doc2` | 48/48 | 0.7895 | 0.7895 | 0.8074 | 0.8679 | 0.8616 | 0.7203 | 0.7717 | 0.4786 | 0.9097 | 0.3636 | 0.0833 |
| `v2_doc3` | 48/48 | 0.7895 | 0.7895 | 0.803 | 0.8524 | 0.8427 | 0.7013 | 0.7531 | 0.5117 | 0.9072 | 0.381 | 0.1081 |
