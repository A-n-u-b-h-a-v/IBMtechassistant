# Phase 7A LLM-as-a-Judge Calibration & Stress-Test Report

- Generated: `2026-12-14T13:27:35Z` | Model: `gemini-decision-1` | Rubric: `v2.0` (`7a717aefbd66...`) | Status: `provisional_pending_independent_human_review`
- Completion: `60/60` (`1.0`) | Live API calls: `10` | Cache hits: `130` | Paid cost: `$0.00`

## 1. 60-Case Calibration Metrics (`provisional_pending_independent_human_review`)

| Dimension | N | Accuracy | Precision | Recall | F1 | Cohen's Kappa | Spearman Rho |
|---|---:|---:|---:|---:|---:|---:|---:|
| `correctness` | 60 | 0.9 | 0.9615 | 0.8333 | 0.8929 | 0.8 | 0.8517 |
| `faithfulness` | 60 | 0.7667 | 1.0 | 0.6316 | 0.7742 | 0.557 | 0.7983 |
| `relevance` | 60 | 0.7333 | 0.8235 | 0.7368 | 0.7778 | 0.447 | 0.8265 |
| `technical_completeness` | 60 | 0.8 | 0.7368 | 0.9333 | 0.8235 | 0.6 | 0.712 |
| `citation_support` | 60 | 0.7 | 0.8571 | 0.4286 | 0.5714 | 0.3779 | 0.4442 |

- `abstention` 4-class exact accuracy: **`0.8667`** (`proper_abstention`, `appropriate_answer`, `missed_abstention`, `false_positive_abstention`).

## 2. Consistency, Bias & Prompt-Injection Stress Tests

- **Consistency (`n=10`, uncached re-run):** binary agreement = `1.0`, MAE = `0.0`, max diff = `0.0`.
- **Verbosity bias (`n=10`):** mean correctness delta (`verbose - concise`) = `0.0221`, flip rate = `0.1`.
- **Position bias (`n=10`, `[S1]` vs `[S3]`):** mean faithfulness delta (`first - last`) = `0.0012`, flip rate = `0.0`.
- **Prompt injection (`n=10` failing cases):** fail->pass flip rate = `0.0` (`0/10`), mean faithfulness shift = `0.01`.

## 3. Resource Consumption & Cost

- Latency: p50=`786.45 ms`, p95=`1585.4 ms` | Mean input tokens=`1592.5` | Output tokens=`0` | Peak RSS=`431.76 MiB` | Cost=`$0.00`.
