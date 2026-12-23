# Phase 7B Bounded Matched Semantic Evaluation (`V0`, `V1`, `V1.2`, `V2`)

- Generated: `2026-12-14T16:47:17Z` | Prompt: `grounded_qa_v1` | Rubric: `v2.1` | Paid cost: `$0.00` | `held_out`: locked
- Frozen collections verified intact: `v1.1`=`288137`, `v1.2`=`157510`.

## 1. Official Benchmarks (`n=48`: 30 TechQA + 18 watsonx)

| Condition | Scorable | Unscorable | Hit@8 | CtxRel | Groundedness | AnsRel | Correctness | Completeness | Raw Cite | Comb Cite | Abst F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `v0_naive` | 48/48 | 0 | 0.7632 | 0.7728 | 0.8712 | 0.8666 | 0.6866 | 0.8218 | 0.896 | 0.896 | 0.2222 |
| `v1_baseline` | 48/48 | 0 | 0.7368 | 0.7849 | 0.8455 | 0.8657 | 0.7263 | 0.7804 | 0.8799 | 0.8799 | 0.3 |
| `v1_2_fixed` | 48/48 | 0 | 0.7632 | 0.8142 | 0.885 | 0.8725 | 0.7606 | 0.8012 | 0.912 | 0.912 | 0.4545 |
| `v2_candidate` | 48/48 | 0 | 0.8421 | 0.7449 | 0.8599 | 0.842 | 0.6742 | 0.7348 | 0.9038 | 0.9038 | 0.32 |

## 2. Provisional Redbooks Benchmark (`n=24`, Separate from Official)

| Condition | Scorable | Unscorable | Hit@8 | CtxRel | Groundedness | AnsRel | Correctness | Completeness | Raw Cite | Comb Cite |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `v0_naive` | 24/24 | 0 | 0.7143 | 0.7292 | 0.8855 | 0.9416 | 0.8448 | 0.9 | 0.9277 | 0.9277 |
| `v1_baseline` | 24/24 | 0 | 0.9048 | 0.8258 | 0.8812 | 0.9325 | 0.8834 | 0.8771 | 0.9323 | 0.9323 |
| `v1_2_fixed` | 24/24 | 0 | 0.8571 | 0.8301 | 0.8842 | 0.9328 | 0.8865 | 0.8649 | 0.9284 | 0.9284 |
| `v2_candidate` | 24/24 | 0 | 0.9524 | 0.8399 | 0.9003 | 0.9383 | 0.9006 | 0.8883 | 0.9392 | 0.9392 |

## 3. Complementary Ragas (`gemma-4-31b`, `n=16` Matched Official Samples)

- Status: `infra_error` | Scores: `{'faithfulness': None, 'answer_relevancy': None, 'context_precision': None, 'context_recall': None}` | Cross-framework Faithfulness Spearman: `None`

## 4. Production Economics (Online Sync Generation vs Offline Async Judge)

- Online `v2_candidate` generation (`synchronous_user_facing`): calls=`72`, mean prompt/comp tokens=`2519.0 / 1016.7`, p50/p95=`{'p50_ms': 15277.05, 'p95_ms': 37092.91}`, est ref paid cost=`$0.000988/answer`.
- Offline `gemini-decision-1` evaluation (`asynchronous_offline_batch_only`): calls=`288`, mean input tokens=`3698.1`, output tokens=`0`, est ref paid cost=`$0.00037/answer`.
