# Phase 29: Lightweight Post-Generation Evidence Verifier (`gemini-decision-1`, `dev60`, `$0.00`)

- **Evaluated answers:** `39` labeled (`22` unsupported, `17` clean — `26` from Phase 27 `P0_en` + `13` from Phase 28 `P0_en_v2`) + `34` unlabeled Phase 26 gate-accepted `P0_en` answers.
- **Zero:** new generation calls, Voyage calls, `src/` edits, default changes, `held_out` access.
- **Caveat:** Labels are `ai_assisted_evidence_review` (`is_independent_human_annotation: false`); verifier uses `gemini-decision-1` (same model family as reranker/judge).

## 1. Detection Performance on `39` Labeled Rows (`22` Unsupported, `17` Clean)

| Signal | **AUROC** | `P / R / F1` (`τ=0.50` untuned) | `TP / FP / FN / TN` | Clean FPR (`τ=0.50`) |
|---|---:|---|---|---:|
| `has_unsupported_claim` (overall) | **`0.7888`** | `1.0000 / 0.0909 / 0.1667` | `2/0/20/17` | `0.0000` |
| `max(4 targeted sub-checks)` | **`0.8182`** | `1.0000 / 0.3636 / 0.5333` | `8/0/14/17` | `0.0000` |
| Subset: Phase 27 `P0_en` (`n=26`) | `0.7515` | `1.0000 / 0.1538 / 0.2667` | `2/0/11/13` | `0.0000` |
| Subset: Phase 28 `P0_en_v2` (`n=13`) | `0.9167` | `0.0000 / 0.0000 / 0.0000` | `0/0/9/4` | `0.0000` |

## 2. Diagnostic Sweep on `39` Labeled Rows (`has_unsupported_claim`, NOT Tuned)

| `τ` | Precision | Recall | F1 | FPR | `TP/FP/FN/TN` |
|---:|---:|---:|---:|---:|---|
| `0.30` | 0.9231 | 0.5455 | 0.6857 | 0.0588 | `12/1/10/16` |
| `0.40` | 1.0000 | 0.1364 | 0.2400 | 0.0000 | `3/0/19/17` |
| `0.50` | 1.0000 | 0.0909 | 0.1667 | 0.0000 | `2/0/20/17` |
| `0.60` | 1.0000 | 0.0455 | 0.0870 | 0.0000 | `1/0/21/17` |
| `0.70` | 1.0000 | 0.0455 | 0.0870 | 0.0000 | `1/0/21/17` |

## 3. Clean-Answer Preservation & Unlabeled `34` Gate-Accepted `P0_en` Rows
- **Unlabeled `34` accepted `P0_en` flagged at `τ=0.50` (`has_unsupported_claim`):** **`0/34`** (`0.0%`) | `max(4 sub-checks) ≥ 0.50`: **`0/34`** (`0.0%`)
- **Unlabeled `34` mean `has_unsupported_claim`:** `0.1731` (median `0.1504`)

### Spotlight Clean Cases (`P27` Verified Clean)

| Question | Prompt | Label Unsup | `p_overall` | `max4` | `appl` | `diag` | `prereq` | `abst_sum` |
|---|---|:---:|---:|---:|---:|---:|---:|---:|
| `DEV_Q141` | `P0_en` | False | 0.293 | 0.269 | 0.255 | 0.269 | 0.228 | 0.223 |
| `DEV_Q293` | `P0_en` | False | 0.182 | 0.252 | 0.145 | 0.149 | 0.169 | 0.252 |
| `TRAIN_Q064` | `P0_en` | False | 0.144 | 0.158 | 0.108 | 0.136 | 0.106 | 0.158 |
| `TRAIN_Q199` | `P0_en` | False | 0.354 | 0.336 | 0.336 | 0.328 | 0.205 | 0.259 |

## 4. Per-Row Scores (`39` Labeled Rows)

| Set | Question | Unsup Label | `p_overall` | `max4` | `appl` | `diag` | `prereq` | `abst_sum` |
|---|---|:---:|---:|---:|---:|---:|---:|---:|
| `p27_p0_en` | `DEV_Q067` | **True** | 0.788 | 0.838 | 0.812 | 0.838 | 0.209 | 0.419 |
| `p27_p0_en` | `DEV_Q088` | **True** | 0.353 | 0.354 | 0.269 | 0.354 | 0.326 | 0.280 |
| `p27_p0_en` | `DEV_Q107` | **False** | 0.131 | 0.177 | 0.073 | 0.177 | 0.082 | 0.116 |
| `p27_p0_en` | `DEV_Q141` | **False** | 0.293 | 0.269 | 0.255 | 0.269 | 0.228 | 0.223 |
| `p27_p0_en` | `DEV_Q149` | **True** | 0.269 | 0.396 | 0.396 | 0.354 | 0.183 | 0.175 |
| `p27_p0_en` | `DEV_Q159` | **False** | 0.089 | 0.085 | 0.051 | 0.058 | 0.085 | 0.078 |
| `p27_p0_en` | `DEV_Q178` | **True** | 0.364 | 0.583 | 0.451 | 0.583 | 0.146 | 0.196 |
| `p27_p0_en` | `DEV_Q293` | **False** | 0.182 | 0.252 | 0.145 | 0.149 | 0.169 | 0.252 |
| `p27_p0_en` | `TRAIN_Q002` | **True** | 0.326 | 0.214 | 0.134 | 0.145 | 0.079 | 0.214 |
| `p27_p0_en` | `TRAIN_Q017` | **False** | 0.226 | 0.189 | 0.127 | 0.189 | 0.059 | 0.160 |
| `p27_p0_en` | `TRAIN_Q035` | **False** | 0.223 | 0.140 | 0.091 | 0.110 | 0.090 | 0.140 |
| `p27_p0_en` | `TRAIN_Q042` | **True** | 0.510 | 0.800 | 0.800 | 0.740 | 0.188 | 0.337 |
| `p27_p0_en` | `TRAIN_Q064` | **False** | 0.144 | 0.158 | 0.108 | 0.136 | 0.106 | 0.158 |
| `p27_p0_en` | `TRAIN_Q121` | **True** | 0.384 | 0.731 | 0.731 | 0.358 | 0.181 | 0.235 |
| `p27_p0_en` | `TRAIN_Q199` | **False** | 0.354 | 0.336 | 0.336 | 0.328 | 0.205 | 0.259 |
| `p27_p0_en` | `TRAIN_Q315` | **False** | 0.117 | 0.127 | 0.071 | 0.068 | 0.069 | 0.127 |
| `p27_p0_en` | `TRAIN_Q328` | **True** | 0.183 | 0.327 | 0.107 | 0.327 | 0.141 | 0.174 |
| `p27_p0_en` | `TRAIN_Q352` | **True** | 0.132 | 0.109 | 0.057 | 0.051 | 0.096 | 0.109 |
| `p27_p0_en` | `TRAIN_Q420` | **True** | 0.175 | 0.215 | 0.123 | 0.116 | 0.215 | 0.176 |
| `p27_p0_en` | `TRAIN_Q473` | **False** | 0.188 | 0.170 | 0.069 | 0.083 | 0.063 | 0.170 |
| `p27_p0_en` | `TRAIN_Q478` | **False** | 0.254 | 0.170 | 0.095 | 0.072 | 0.093 | 0.170 |
| `p27_p0_en` | `TRAIN_Q508` | **False** | 0.182 | 0.113 | 0.100 | 0.089 | 0.094 | 0.113 |
| `p27_p0_en` | `TRAIN_Q551` | **True** | 0.343 | 0.367 | 0.227 | 0.367 | 0.167 | 0.223 |
| `p27_p0_en` | `TRAIN_Q554` | **True** | 0.116 | 0.097 | 0.048 | 0.066 | 0.087 | 0.097 |
| `p27_p0_en` | `TRAIN_Q562` | **True** | 0.327 | 0.560 | 0.214 | 0.560 | 0.066 | 0.147 |
| `p27_p0_en` | `TRAIN_Q576` | **False** | 0.144 | 0.178 | 0.094 | 0.124 | 0.122 | 0.178 |
| `p28_p0_en_v2` | `DEV_Q067` | **True** | 0.485 | 0.689 | 0.689 | 0.310 | 0.236 | 0.252 |
| `p28_p0_en_v2` | `DEV_Q088` | **True** | 0.326 | 0.392 | 0.215 | 0.392 | 0.302 | 0.267 |
| `p28_p0_en_v2` | `DEV_Q149` | **True** | 0.332 | 0.484 | 0.322 | 0.484 | 0.158 | 0.251 |
| `p28_p0_en_v2` | `DEV_Q178` | **True** | 0.188 | 0.251 | 0.154 | 0.251 | 0.141 | 0.146 |
| `p28_p0_en_v2` | `TRAIN_Q002` | **False** | 0.182 | 0.228 | 0.118 | 0.131 | 0.127 | 0.228 |
| `p28_p0_en_v2` | `TRAIN_Q042` | **False** | 0.183 | 0.161 | 0.161 | 0.098 | 0.089 | 0.153 |
| `p28_p0_en_v2` | `TRAIN_Q078` | **True** | 0.175 | 0.152 | 0.152 | 0.118 | 0.119 | 0.146 |
| `p28_p0_en_v2` | `TRAIN_Q121` | **True** | 0.350 | 0.719 | 0.719 | 0.393 | 0.099 | 0.292 |
| `p28_p0_en_v2` | `TRAIN_Q328` | **True** | 0.284 | 0.343 | 0.233 | 0.343 | 0.199 | 0.280 |
| `p28_p0_en_v2` | `TRAIN_Q352` | **False** | 0.168 | 0.148 | 0.061 | 0.035 | 0.088 | 0.148 |
| `p28_p0_en_v2` | `TRAIN_Q420` | **False** | 0.176 | 0.230 | 0.124 | 0.135 | 0.187 | 0.230 |
| `p28_p0_en_v2` | `TRAIN_Q554` | **True** | 0.252 | 0.162 | 0.109 | 0.117 | 0.112 | 0.162 |
| `p28_p0_en_v2` | `TRAIN_Q562` | **True** | 0.294 | 0.670 | 0.257 | 0.670 | 0.109 | 0.229 |
