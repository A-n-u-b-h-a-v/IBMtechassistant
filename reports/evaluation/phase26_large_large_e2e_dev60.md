# Phase 26: End-to-End `Large + Large` vs Frozen `Nano + Nano` Baseline (`dev60`, `n=60`)

- **Nano baseline:** `techqa_wholedoc_v3_1024d` + `voyage-4-nano` query (frozen Phase 15) | **Large+Large:** `techqa_wholedoc_v4large_1024d` + `voyage-4-large` query (`0` new Voyage API calls!).
- **Identical:** BM25, `RRF(k=60, prefetch=24)`, `top-24` Gemini rerank, `max_per_doc=1`, `top_k=8`, `6000`-tok packing, binary gate `τ=0.35`, `P0_en`, `sensenova-6.8-flash-lite`.
- **Reuse stats:** `{'rr_cache_hits': 0, 'gate_cache_hits': 0, 'same_packed_context': 0, 'gen_reused': 0, 'gen_fresh': 34, 'gen_errors': 0, 'judge_reused': 0, 'judge_live': 60}`
- **Guardrails:** `$0.00`, zero validation tuning, zero `held_out` access, zero production changes.

## 1. Packed Evidence Coverage (`n=40` Answerable in `dev60`)

| Metric | `Nano + Nano` | `Nano + Large` *(P21B ref)* | **`Large + Large`** | Delta (`LL − NN`) |
|---|---:|---:|---:|---:|
| `Hit@1` (`dedup1`) | 0.7250 | 0.7250 | **0.6750** | **-0.0500** |
| **`Hit@8` (`dedup1`)** | 0.8000 (`32/40`) | 0.8500 (`34/40`) | **0.8500 (`34/40`)** | **+0.0500** |
| **`MRR@8` (`dedup1`)** | 0.7385 | 0.7573 | **0.7331** | **-0.0054** |
| **Packed hit (`≤6000` tok)** | 0.8000 (`32/40`) | 0.8500 (`34/40`) | **0.8500 (`34/40`)** | **+0.0500** |
| Packed answer-section coverage | 0.5750 (`23/40`) | 0.5750 (`23/40`) | **0.5750 (`23/40`)** | **+0.0000** |
| Mean packed tokens (all 60) | 5094.4 | 5082.6 | 5144.2 | +49.8 |

## 2. End-to-End Judge-Free Metrics (`dev60`, `n=60` Original Labels)

| Metric | `Nano + Nano` | `Nano + Large` *(P21B ref)* | **`Large + Large`** | Delta (`LL − NN`) |
|---|---:|---:|---:|---:|
| Infra errors | 0 | 0 | 0 | — |
| **Abstention F1** (`TP/FP/FN/TN`) | 0.3721 (`8/15/12/25`) | 0.3721 (`8/15/12/25`) | **0.4583 (`11/17/9/23`)** | **+0.0862** |
| **Answerable keep-rate** | 0.6250 | 0.6250 | **0.5750** | **-0.0500** |
| Token F1 (standard, `n=40`) | 0.2338 | 0.2442 | **0.2272** | **-0.0066** |
| **Token F1 (strict: 0 on abst)** | 0.2014 | 0.2065 | **0.1909** | **-0.0105** |
| Cit. cov / Invalid / CJK | 1.0 / 0 / 0 | 1.0 / 0 / 0 | 0.9565 / 0 / 0 | — |
| Macro / Micro cit. doc prec | 0.5413 / 0.377 | 0.5593 / 0.375 | 0.5175 / 0.3125 | — |
| Disputed sensitivity `n=56` F1 | 0.3684 | — | **0.4651** | **+0.0967** |

## 3. Provisional Judge v2.1 — Secondary (**Circular**, Paired 95% CI)

> `n_paired_ok=60`, `n_ans_paired_ok=40`

| Dimension | `Nano + Nano` | **`Large + Large`** | Delta (`LL − NN`) | 95% CI | W/L/T |
|---|---:|---:|---:|---|---|
| `correctness` | 0.6588 | **0.6621** | **+0.0033** | `[-0.0472, 0.0604]` | `34/26/0` |
| `correctness_answerable_only` | 0.7335 | **0.7084** | **-0.0251** | `[-0.0798, 0.0188]` | `23/17/0` |
| `faithfulness` | 0.8893 | **0.8962** | **+0.0069** | `[-0.0067, 0.0216]` | `31/29/0` |
| `citation_support` | 0.9277 | **0.9262** | **-0.0015** | `[-0.0351, 0.0213]` | `35/25/0` |
| `technical_completeness` | 0.8280 | **0.8138** | **-0.0143** | `[-0.0535, 0.0204]` | `24/36/0` |
| `relevance` | 0.8498 | **0.8367** | **-0.0130** | `[-0.0507, 0.02]` | `26/34/0` |
| `context_relevance` | 0.7803 | **0.7658** | **-0.0145** | `[-0.0501, 0.0222]` | `29/31/0` |

## 4. Gate Behavior on Packed Gold Hits (`n=40` Answerable)
- **Nano+Nano:** `{'packed_gold_hits': 32, 'gate_accepted': 25, 'gate_rejected_false_abst': 7, 'rejected_ids': ['DEV_Q088', 'DEV_Q141', 'TRAIN_Q064', 'TRAIN_Q328', 'TRAIN_Q473', 'TRAIN_Q562', 'TRAIN_Q576']}`
- **Large+Large:** `{'packed_gold_hits': 34, 'gate_accepted': 23, 'gate_rejected_false_abst': 11, 'rejected_ids': ['DEV_Q088', 'DEV_Q141', 'DEV_Q149', 'TRAIN_Q017', 'TRAIN_Q064', 'TRAIN_Q199', 'TRAIN_Q328', 'TRAIN_Q473', 'TRAIN_Q554', 'TRAIN_Q562', 'TRAIN_Q576']}`

## 5. Paired Changes Where Context or Answer Changed

| Question | Label | Gold Packed (`NN->LL`) | Gate `P` (`NN->LL`) | Abst (`NN->LL`) | `StrictF1` (`NN->LL`) | `dCorr` | `dFaith` | `dCiteSup` | Status |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| `DEV_Q008` | ans | `1->1` | 0.772->0.718 | 0->0 | 0.131->0.144 | -0.112 | -0.061 | -0.021 | `complete` |
| `DEV_Q030` | ans | `1->1` | 0.925->0.899 | 0->0 | 0.292->0.301 | -0.024 | -0.016 | -0.068 | `complete` |
| `DEV_Q067` | ans | `None->None` | 0.202->0.167 | 1->1 | 0.000->0.000 | +0.013 | -0.006 | +0.003 | `complete` |
| `DEV_Q076` | unans | `None->None` | 0.405->0.494 | 0->0 | — | +0.019 | -0.026 | -0.042 | `complete` |
| `DEV_Q088` | ans | `8->5` | 0.243->0.332 | 1->1 | 0.000->0.000 | +0.158 | +0.124 | +0.001 | `complete` |
| `DEV_Q106` | ans | `1->1` | 0.830->0.794 | 0->0 | 0.231->0.140 | -0.039 | -0.036 | -0.047 | `complete` |
| `DEV_Q107` | unans | `None->None` | 0.059->0.089 | 1->1 | — | +0.001 | -0.005 | +0.002 | `complete` |
| `DEV_Q141` | ans | `1->1` | 0.282->0.315 | 1->1 | 0.000->0.000 | +0.062 | -0.070 | -0.030 | `complete` |
| `DEV_Q147` | unans | `None->None` | 0.656->0.399 | 0->0 | — | +0.077 | +0.063 | +0.085 | `complete` |
| `DEV_Q149` | ans | `None->8` | 0.100->0.301 | 1->1 | 0.000->0.000 | -0.278 | -0.146 | -0.007 | `complete` |
| `DEV_Q153` | ans | `1->1` | 0.476->0.406 | 0->0 | 0.284->0.412 | +0.006 | +0.011 | -0.006 | `complete` |
| `DEV_Q159` | unans | `None->None` | 0.047->0.091 | 1->1 | — | -0.019 | -0.010 | -0.001 | `complete` |
| `DEV_Q178` | unans | `None->None` | 0.123->0.155 | 1->1 | — | -0.013 | -0.006 | -0.009 | `complete` |
| `DEV_Q189` | unans | `None->None` | 0.849->0.878 | 0->0 | — | -0.142 | +0.062 | +0.187 | `complete` |
| `DEV_Q209` | ans | `1->2` | 0.582->0.660 | 0->0 | 0.506->0.488 | -0.018 | +0.015 | -0.812 | `complete` |
| `DEV_Q258` | ans | `4->3` | 0.538->0.602 | 0->0 | 0.138->0.088 | -0.051 | -0.053 | +0.011 | `complete` |
| `DEV_Q291` | ans | `1->2` | 0.800->0.755 | 0->0 | 0.298->0.290 | +0.030 | +0.015 | +0.019 | `complete` |
| `DEV_Q292` | ans | `1->1` | 0.688->0.720 | 0->0 | 0.423->0.433 | -0.005 | -0.022 | +0.008 | `complete` |
| `DEV_Q293` | unans | `None->None` | 0.266->0.143 | 1->1 | — | +0.009 | +0.006 | +0.017 | `complete` |
| `TRAIN_Q001` | ans | `1->1` | 0.866->0.850 | 0->0 | 0.310->0.366 | +0.029 | +0.059 | +0.041 | `complete` |
| `TRAIN_Q002` | unans | `None->None` | 0.135->0.138 | 1->1 | — | -0.010 | -0.003 | +0.007 | `complete` |
| `TRAIN_Q017` | ans | `None->1` | 0.098->0.158 | 1->1 | 0.000->0.000 | +0.090 | +0.003 | +0.013 | `complete` |
| `TRAIN_Q022` | unans | `None->None` | 0.533->0.421 | 0->0 | — | -0.039 | +0.029 | +0.045 | `complete` |
| `TRAIN_Q033` | ans | `None->None` | 0.702->0.744 | 0->0 | 0.231->0.264 | +0.023 | -0.002 | -0.003 | `complete` |
| `TRAIN_Q035` | unans | `None->None` | 0.471->0.077 | 0->1 | — | +0.842 | +0.105 | +0.071 | `complete` |
| `TRAIN_Q042` | ans | `6->None` | 0.712->0.124 | 0->1 | 0.462->0.000 | -0.487 | +0.011 | +0.002 | `complete` |
| `TRAIN_Q060` | ans | `1->1` | 0.949->0.973 | 0->0 | 0.313->0.305 | +0.018 | +0.023 | +0.023 | `complete` |
| `TRAIN_Q064` | ans | `1->1` | 0.235->0.197 | 1->1 | 0.000->0.000 | +0.107 | +0.019 | +0.009 | `complete` |
| `TRAIN_Q068` | ans | `1->1` | 0.926->0.920 | 0->0 | 0.380->0.400 | -0.020 | -0.009 | +0.011 | `complete` |
| `TRAIN_Q075` | ans | `1->1` | 0.770->0.938 | 0->0 | 0.364->0.248 | +0.023 | -0.062 | -0.048 | `complete` |
| `TRAIN_Q076` | ans | `1->1` | 0.828->0.836 | 0->0 | 0.478->0.438 | -0.085 | -0.015 | +0.008 | `complete` |
| `TRAIN_Q078` | unans | `None->None` | 0.466->0.553 | 0->1 | — | +0.106 | +0.010 | -0.026 | `complete` |
| `TRAIN_Q121` | ans | `None->None` | 0.353->0.159 | 1->1 | 0.000->0.000 | +0.202 | +0.043 | +0.079 | `complete` |
| `TRAIN_Q126` | ans | `1->1` | 0.897->0.872 | 0->0 | 0.301->0.300 | +0.004 | -0.016 | -0.016 | `complete` |
| `TRAIN_Q199` | ans | `None->1` | 0.240->0.212 | 1->1 | 0.000->0.000 | -0.066 | +0.061 | -0.028 | `complete` |
| `TRAIN_Q205` | ans | `1->1` | 0.909->0.796 | 0->0 | 0.354->0.341 | +0.011 | +0.010 | +0.001 | `complete` |
| `TRAIN_Q238` | unans | `None->None` | 0.940->0.901 | 0->0 | — | +0.019 | +0.013 | +0.102 | `complete` |
| `TRAIN_Q249` | unans | `None->None` | 0.956->0.901 | 0->0 | — | -0.020 | -0.029 | +0.006 | `complete` |
| `TRAIN_Q282` | unans | `None->None` | 0.937->0.931 | 0->0 | — | +0.039 | -0.024 | +0.022 | `complete` |
| `TRAIN_Q290` | unans | `None->None` | 0.443->0.415 | 0->0 | — | -0.206 | -0.021 | -0.009 | `complete` |
| `TRAIN_Q302` | ans | `1->1` | 0.877->0.908 | 0->0 | 0.245->0.271 | +0.012 | +0.005 | -0.006 | `complete` |
| `TRAIN_Q315` | unans | `None->None` | 0.368->0.211 | 0->1 | — | +0.804 | +0.136 | +0.064 | `complete` |
| `TRAIN_Q328` | ans | `1->1` | 0.168->0.196 | 1->1 | 0.000->0.000 | +0.081 | +0.129 | -0.004 | `complete` |
| `TRAIN_Q352` | ans | `None->None` | 0.057->0.061 | 1->1 | 0.000->0.000 | -0.293 | -0.037 | -0.020 | `complete` |
| `TRAIN_Q357` | ans | `1->1` | 0.824->0.780 | 0->0 | 0.667->0.643 | +0.019 | +0.076 | -0.009 | `complete` |
| `TRAIN_Q369` | ans | `1->1` | 0.709->0.798 | 0->0 | 0.396->0.502 | +0.016 | +0.051 | +0.208 | `complete` |
| `TRAIN_Q405` | unans | `None->None` | 0.683->0.650 | 0->0 | — | +0.017 | +0.047 | +0.011 | `complete` |
| `TRAIN_Q420` | unans | `None->None` | 0.245->0.324 | 1->1 | — | -0.293 | -0.172 | +0.000 | `complete` |
| `TRAIN_Q448` | ans | `1->1` | 0.658->0.461 | 0->0 | 0.339->0.492 | -0.016 | -0.015 | +0.008 | `complete` |
| `TRAIN_Q451` | ans | `1->1` | 0.682->0.738 | 0->0 | 0.115->0.090 | -0.012 | -0.035 | -0.016 | `complete` |
| `TRAIN_Q452` | ans | `1->1` | 0.852->0.866 | 0->0 | 0.436->0.503 | -0.039 | -0.019 | -0.015 | `complete` |
| `TRAIN_Q473` | ans | `1->3` | 0.166->0.087 | 1->1 | 0.000->0.000 | +0.150 | +0.026 | +0.011 | `complete` |
| `TRAIN_Q478` | ans | `None->None` | 0.074->0.099 | 1->1 | 0.000->0.000 | +0.065 | +0.099 | -0.002 | `complete` |
| `TRAIN_Q488` | ans | `1->1` | 0.594->0.754 | 1->1 | 0.000->0.000 | +0.162 | +0.021 | +0.021 | `complete` |
| `TRAIN_Q508` | unans | `None->None` | 0.186->0.181 | 1->1 | — | +0.016 | -0.000 | +0.001 | `complete` |
| `TRAIN_Q538` | ans | `1->1` | 0.786->0.921 | 0->0 | 0.210->0.176 | +0.065 | +0.059 | -0.023 | `complete` |
| `TRAIN_Q551` | unans | `None->None` | 0.119->0.129 | 1->1 | — | -0.006 | -0.006 | -0.003 | `complete` |
| `TRAIN_Q554` | ans | `1->3` | 0.399->0.239 | 0->1 | 0.154->0.000 | -0.636 | +0.033 | +0.071 | `complete` |
| `TRAIN_Q562` | ans | `1->1` | 0.311->0.228 | 1->1 | 0.000->0.000 | +0.107 | -0.049 | +0.009 | `complete` |
| `TRAIN_Q576` | ans | `1->1` | 0.102->0.055 | 1->1 | 0.000->0.000 | -0.278 | +0.019 | +0.004 | `complete` |
