# EXP-01C: Google Gemini Decisions API Feasibility, Calibration & Ablations

- **Model:** `models/gemini-decision-1` (Free Tier only, `outputTokenLimit=1` / `total_output_tokens=0`, Cost: `$0.00`)
- **Live HTTP Calls:** `126` | **Cache Hits:** `0` | **Wall Time:** `1210.96s`
- **Billing Caveat:** The Google Developer API key metadata endpoint does not report Cloud Billing account attachment. Free-tier $0.00 guarantee requires confirming in Google AI Studio that this key belongs to an unbilled free-tier project; zero paid fallback models are allowed.

## 1. 50-Case Calibration Comparison (Separate Namespaces)

| Judge Model | Completion | Corr Acc / F1 / Kappa (`noul`) | Faith Acc / F1 / Kappa (`noul`) | Spearman Rho (C/F) | p50 / p95 ms | Cost |
|---|---|---|---|---|---|---:|
| `gemma-4-31b` (hist.) | 48/50 (0.96) | 0.9583 / 0.9474 / 0.9129 | 0.8958 / 0.9123 / 0.7865 | 0.8836 / 0.7694 | 16900 / 47724 | $0.00 |
| `gemini-decision-1` | 50/50 (1.0) | 0.98 / 0.9756 / 0.9587 | 0.74 / 0.7547 / 0.5113 | 0.8999 / 0.856 | 693 / 996 | $0.00 |

## 2. Hosted Top-24 Ablations (72-Question Stratified Dev Sample)

- **C3a Hosted Reranking (Official Pooled `n=38`):** Hit@1 Δ `+0.1579` `[+0.0000, +0.3158]`, Hit@8 Δ `+0.1053`, MRR@8 Δ `+0.1338`, Provisional Redbooks Hit@1 Δ `+0.1429`.

