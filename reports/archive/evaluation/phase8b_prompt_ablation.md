# Phase 8B Prompt Engineering & Evidence Sufficiency Report

- Generated: `2026-12-14T21:54:03Z` | Selected Prompt: `P2` | Paid Cost: `$0.00` | `held_out`: locked

## 1. Phase 8A Failure Taxonomy (`v2_doc2`, `n=72`)
- Total flagged cases: `19` | Counts: `{'incorrect_abstention': 11, 'retrieval_miss': 6, 'generation_error': 1, 'incomplete_evidence': 1}`

## 2. Full `n=48` Official Benchmark Comparison (`v1_2_fixed`, `v2_doc2 P0`, `v2_doc2 {selected_prompt}`)

| Condition | Scorable | Hit@8 | CtxRel | Groundedness | AnsRel | Correctness | Completeness | Cite Doc Prec | Cite Sup | Abst F1 | Unsup Claim Rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `v1_2_fixed` | 48/48 | 0.7632 | 0.8142 | 0.885 | 0.8725 | 0.7606 | 0.8012 | 0.5219 | 0.912 | 0.4545 | 0.0833 |
| `v2_doc2_P0` | 48/48 | 0.7895 | 0.8074 | 0.8679 | 0.8616 | 0.7203 | 0.7717 | 0.4786 | 0.9097 | 0.3636 | 0.0833 |
| `v2_doc2_P2` | 48/48 | 0.7895 | 0.8059 | 0.8341 | 0.8284 | 0.712 | 0.7802 | 0.394 | 0.8861 | 0.375 | 0.0714 |
