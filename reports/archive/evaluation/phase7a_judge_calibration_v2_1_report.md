# Phase 7A Repaired Calibration v2.1 Judge Report

- Generated: `2026-12-14T14:03:13Z` | Model: `gemini-decision-1` | Rubric: `v2.0` (thresholds unchanged) | Cost: `$0.00`
- Status: `unfrozen_provisional_pending_independent_human_review` | `human_reviewed_count=0` | Completion: `60/60`

## 1. Overall Scorable v2.1 vs Historical v2

| Dimension | v2 Acc / Kappa | v2.1 N (Unscorable) | v2.1 Acc | v2.1 F1 | v2.1 Kappa | v2.1 Spearman |
|---|---:|---|---:|---:|---:|---:|
| `correctness` | 0.9 / 0.8 | 60 (0) | 0.9 | 0.8846 | 0.7984 | 0.7154 |
| `faithfulness` | 0.7667 / 0.557 | 59 (1) | 0.7966 | 0.7778 | 0.6067 | 0.7187 |
| `relevance` | 0.7333 / 0.447 | 60 (0) | 0.75 | 0.7826 | 0.4921 | 0.5849 |
| `technical_completeness` | 0.8 / 0.6 | 60 (0) | 0.7667 | 0.7813 | 0.5359 | 0.5614 |
| `citation_support` | 0.7 / 0.3779 | 59 (1) | 0.8305 | 0.8 | 0.6566 | 0.7288 |

- `abstention` 4-class accuracy: v2 `0.8667` -> **v2.1 `0.8667`**.

## 2. Natural Responses (`stage2_v1_baseline_real` + unrecovered pilot) (`n=16`, abstention acc=`1.0`)

| Dimension | N | Acc | Prec | Rec | F1 | Kappa | Rho |
|---|---:|---:|---:|---:|---:|---:|---:|
| `correctness` | 16 | 0.9375 | 1.0 | 0.9167 | 0.9565 | 0.8462 | 0.7202 |
| `faithfulness` | 15 | 0.9333 | 1.0 | 0.9167 | 0.9565 | 0.8148 | 0.6558 |
| `relevance` | 16 | 0.9375 | 0.9286 | 1.0 | 0.963 | 0.7647 | 0.6426 |
| `technical_completeness` | 16 | 0.75 | 0.8333 | 0.8333 | 0.8333 | 0.3333 | 0.5323 |
| `citation_support` | 15 | 0.8667 | 1.0 | 0.8667 | 0.9286 | 0.0 | 0.0 |

## 3. Controlled Diagnostic Variants (`n=44`, abstention acc=`0.8182`)

| Dimension | N | Acc | Prec | Rec | F1 | Kappa | Rho |
|---|---:|---:|---:|---:|---:|---:|---:|
| `correctness` | 44 | 0.8864 | 1.0 | 0.7059 | 0.8276 | 0.7465 | 0.5823 |
| `faithfulness` | 44 | 0.75 | 1.0 | 0.4762 | 0.6452 | 0.4873 | 0.7059 |
| `relevance` | 44 | 0.6818 | 0.7778 | 0.5833 | 0.6667 | 0.374 | 0.4924 |
| `technical_completeness` | 44 | 0.7727 | 0.6522 | 0.8824 | 0.75 | 0.5501 | 0.5605 |
| `citation_support` | 44 | 0.8182 | 0.7778 | 0.5385 | 0.6364 | 0.5204 | 0.5653 |

## 4. Grouped Split — `rubric_dev` (`n=30`, abstention acc=`0.9333`)

| Dimension | N | Acc | Prec | Rec | F1 | Kappa | Rho |
|---|---:|---:|---:|---:|---:|---:|---:|
| `correctness` | 30 | 0.9 | 1.0 | 0.8235 | 0.9032 | 0.8018 | 0.8266 |
| `faithfulness` | 29 | 0.7586 | 1.0 | 0.6316 | 0.7742 | 0.5418 | 0.6634 |
| `relevance` | 30 | 0.7333 | 0.8333 | 0.75 | 0.7895 | 0.4286 | 0.58 |
| `technical_completeness` | 30 | 0.7667 | 0.7778 | 0.8235 | 0.8 | 0.5205 | 0.5557 |
| `citation_support` | 29 | 0.7586 | 0.8462 | 0.6875 | 0.7586 | 0.5224 | 0.7053 |

## 5. Grouped Split — `judge_verify` (`n=30`, abstention acc=`0.8`)

| Dimension | N | Acc | Prec | Rec | F1 | Kappa | Rho |
|---|---:|---:|---:|---:|---:|---:|---:|
| `correctness` | 30 | 0.9 | 1.0 | 0.75 | 0.8571 | 0.7826 | 0.5959 |
| `faithfulness` | 30 | 0.8333 | 1.0 | 0.6429 | 0.7826 | 0.6575 | 0.7565 |
| `relevance` | 30 | 0.7667 | 0.8571 | 0.7059 | 0.7742 | 0.5374 | 0.579 |
| `technical_completeness` | 30 | 0.7667 | 0.6471 | 0.9167 | 0.7586 | 0.5455 | 0.5896 |
| `citation_support` | 30 | 0.9 | 1.0 | 0.75 | 0.8571 | 0.7826 | 0.717 |
