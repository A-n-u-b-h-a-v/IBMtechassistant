# Phase 27: Controlled Gate Removal Ablation (`Large + Large`, `dev60`, `n=60`)

- **Arm A (control):** Frozen Phase 26 `Large + Large` **WITH** binary sufficiency gate (`τ=0.35`).
- **Arm B (treatment):** Identical `Large + Large` **WITHOUT** external gate (`P0_en` handles abstention).
- **Reuse stats:** `{'gen_reused': 34, 'gen_fresh': 26, 'gen_errors': 0, 'judge_reused': 34, 'judge_live': 26}` | **Cost:** `$0.00` | **Zero prompt edits, zero per-document gating, zero `held_out` access.**

## 1. Benchmark-Label Results (`dev60`, `n=60` Original Labels)

| Metric | Arm A (`Gated τ=0.35`) | Arm B (`Ungated P0_en`) | Delta (`B − A`) |
|---|---:|---:|---:|
| Infra errors | 0 | 0 | — |
| **Abstention F1 (`TP/FP/FN/TN`)** | 0.4583 (`11/17/9/23`) | **0.4242 (`7/6/13/34`)** | **-0.0341** |
| Abstention Precision / Recall | 0.3929 / 0.5500 | 0.5385 / 0.3500 | — |
| **Answerable keep-rate** | 0.5750 | **0.8500** | **+0.2750** |
| Token F1 (standard, `n=40`) | 0.2272 | **0.2818** | **+0.0546** |
| **Token F1 (strict: `0` on abst)** | 0.1909 | **0.2537** | **+0.0628** |
| Cit. cov / Invalid / CJK | 0.9565 / 0 / 0 | 0.9706 / 0 / 0 | — |
| Macro / Micro cit. doc precision | 0.5175 / 0.3125 | 0.4647 / 0.2947 | — |

## 2. Disputed-Label Sensitivity (`n=56`, Excluding 4 Disputed Duplicate Rows)

| Metric | Arm A (`Gated τ=0.35`) | Arm B (`Ungated P0_en`) | Delta (`B − A`) |
|---|---:|---:|---:|
| **Abstention F1 (`TP/FP/FN/TN`)** | 0.4651 (`10/17/6/23`) | **0.4828 (`7/6/9/34`)** | **+0.0177** |
| Answerable keep-rate | 0.5750 | **0.8500** | **+0.2750** |
| Strict token F1 | 0.1909 | **0.2537** | **+0.0628** |

## 3. Provisional Judge v2.1 — Secondary (**Circular**, Paired 95% CI)

> `n_paired_ok=60`, `n_ans_paired_ok=40`

| Dimension | Arm A (`Gated`) | **Arm B (`Ungated`)** | Delta (`B − A`) | 95% CI | W/L/T |
|---|---:|---:|---:|---|---|
| `correctness` | 0.6621 | **0.7045** | **+0.0424** | `[-0.0279, 0.1129]` | `20/6/34` |
| `correctness_answerable_only` | 0.7084 | **0.8357** | **+0.1273** | `[0.0575, 0.2033]` | `15/1/24` |
| `faithfulness` | 0.8962 | **0.8629** | **-0.0333** | `[-0.0601, -0.0107]` | `8/18/34` |
| `citation_support` | 0.9262 | **0.8984** | **-0.0278** | `[-0.0427, -0.0151]` | `1/25/34` |
| `technical_completeness` | 0.8138 | **0.8330** | **+0.0192** | `[-0.0357, 0.076]` | `17/9/34` |
| `relevance` | 0.8367 | **0.8816** | **+0.0449** | `[0.0016, 0.0918]` | `18/8/34` |
| `context_relevance` | 0.7658 | **0.8024** | **+0.0367** | `[0.0164, 0.061]` | `21/5/34` |

## 4. Previously Gate-Blocked Rows (`26` Rows: `11` Unans TP, `15` Ans FP)

| Question | Label | Gold Packed | Arm A `P` | Arm B Abstained? | Arm B `StrictF1` | `dCorr` | `dFaith` | `dCiteSup` |
|---|---|---:|---:|:---:|---:|---:|---:|---:|
| `DEV_Q067` | ans | `None` | 0.167 | False | 0.156 | +0.163 | -0.247 | -0.136 |
| `DEV_Q088` | ans | `5` | 0.332 | False | 0.101 | +0.281 | -0.151 | -0.131 |
| `DEV_Q107` | unans | `None` | 0.089 | True | — | +0.006 | -0.025 | -0.020 |
| `DEV_Q141` | ans | `1` | 0.315 | False | 0.571 | +0.610 | +0.170 | -0.002 |
| `DEV_Q149` | ans | `8` | 0.301 | False | 0.221 | +0.747 | +0.049 | -0.028 |
| `DEV_Q159` | unans | `None` | 0.091 | True | — | +0.005 | -0.010 | -0.006 |
| `DEV_Q178` | unans | `None` | 0.155 | False | — | -0.815 | -0.426 | -0.290 |
| `DEV_Q293` | unans | `None` | 0.143 | False | — | -0.734 | -0.121 | -0.116 |
| `TRAIN_Q002` | unans | `None` | 0.138 | True | — | +0.017 | -0.028 | -0.055 |
| `TRAIN_Q017` | ans | `1` | 0.158 | True | 0.000 | +0.018 | -0.032 | -0.048 |
| `TRAIN_Q035` | unans | `None` | 0.077 | True | — | +0.020 | +0.012 | -0.028 |
| `TRAIN_Q042` | ans | `None` | 0.124 | False | 0.327 | +0.541 | -0.135 | -0.063 |
| `TRAIN_Q064` | ans | `1` | 0.197 | False | 0.152 | +0.551 | -0.110 | -0.054 |
| `TRAIN_Q121` | ans | `None` | 0.159 | False | 0.148 | -0.372 | -0.214 | -0.078 |
| `TRAIN_Q199` | ans | `1` | 0.212 | False | 0.228 | +0.452 | -0.382 | -0.195 |
| `TRAIN_Q315` | unans | `None` | 0.211 | True | — | +0.036 | +0.003 | -0.004 |
| `TRAIN_Q328` | ans | `1` | 0.196 | False | 0.299 | +0.521 | -0.023 | -0.018 |
| `TRAIN_Q352` | ans | `None` | 0.061 | True | 0.000 | +0.112 | +0.036 | -0.019 |
| `TRAIN_Q420` | unans | `None` | 0.324 | False | — | -0.400 | +0.073 | -0.034 |
| `TRAIN_Q473` | ans | `3` | 0.087 | True | 0.000 | +0.326 | +0.017 | -0.014 |
| `TRAIN_Q478` | ans | `None` | 0.099 | True | 0.000 | +0.084 | +0.034 | +0.002 |
| `TRAIN_Q508` | unans | `None` | 0.181 | True | — | -0.009 | -0.067 | -0.041 |
| `TRAIN_Q551` | unans | `None` | 0.129 | False | — | -0.674 | -0.169 | -0.127 |
| `TRAIN_Q554` | ans | `3` | 0.239 | False | 0.241 | +0.623 | -0.025 | -0.019 |
| `TRAIN_Q562` | ans | `1` | 0.228 | False | 0.070 | +0.285 | -0.186 | -0.099 |
| `TRAIN_Q576` | ans | `1` | 0.055 | True | 0.000 | +0.149 | -0.038 | -0.047 |

## 5. Blinded Independent Review Packet
- **Changed-answer pairs exported:** `26` (with exact original `[S1..Sk]` source excerpts)
- **Packet:** `/home/anubhav/Desktop/TechAssist/reports/audit/p27_changed_answers_blind_packet_dev60.md`
- **Restricted A/B key (`0600`):** `/home/anubhav/Desktop/TechAssist/reports/evaluation/.review_keys/p27_changed_answers_key.json`
