# Phase 21B: End-to-End `voyage-4-large` Query-Only Evaluation (`dev60`, `n=60`)

- **Collection (unchanged Nano docs):** `techqa_wholedoc_v3_1024d` | **BM25, `RRF(k=60, prefetch=24)`, `top-24` rerank, `6000`-tok packing, gate `τ=0.35`, `P0_en`, `sensenova-6.8-flash-lite` all unchanged.**
- **Voyage API ops (new unanswerables only; 40 ans reused from Phase 21 cache):** `{'api_calls': 1, 'cache_hits': 42, 'total_tokens_reported': 1518}` (`VOYAGE_API_KEY` redacted)
- **Exact reuse stats:** `{'rr_cache_hits': 0, 'gate_cache_hits': 0, 'same_packed_context': 0, 'gen_reused': 0, 'gen_fresh': 39, 'gen_errors': 0, 'judge_reused': 0, 'judge_live': 60}`
- **Guardrails:** zero paid inference, zero validation tuning, zero `held_out` access, zero reindexing launched, zero production changes.

## 1. Packed Evidence Coverage (`n=40` Answerable in `dev60`)

| Metric | Nano Query Baseline | Large Query (`voyage-4-large`) | Delta |
|---|---:|---:|---:|
| `Hit@1` (`dedup1`) | 0.7250 | 0.7250 | +0.0000 |
| `Hit@8` (`dedup1`) | 0.8000 (`32/40`) | 0.8500 (`34/40`) | +0.0500 |
| `MRR@8` (`dedup1`) | 0.7385 | 0.7573 | +0.0188 |
| Packed hit (`≤6000` tok) | 0.8000 (`32/40`) | 0.8500 (`34/40`) | +0.0500 |
| Packed answer-section coverage | 0.5750 (`23/40`) | 0.5750 (`23/40`) | +0.0000 |
| Mean packed tokens (all 60) | 5094.4 | 5082.6 | -11.8 |

## 2. End-to-End Judge-Free Metrics (`dev60`, `n=60` Original Labels)

| Metric | Nano Query Baseline | Large Query (`voyage-4-large`) | Delta |
|---|---:|---:|---:|
| Infra errors (reported separately) | 0 | 0 | — |
| **Abstention F1** (`TP/FP/FN/TN`) | 0.3721 (`8/15/12/25`) | **0.3721** (`8/15/12/25`) | +0.0000 |
| **Answerable keep-rate** | 0.6250 | **0.6250** | +0.0000 |
| Token F1 (standard, `n=40`) | 0.2338 | 0.2442 | +0.0104 |
| **Token F1 (strict: 0 on abst)** | 0.2014 | **0.2065** | +0.0051 |
| Citation coverage / Invalid / CJK | 1.0 / 0 / 0 | 1.0 / 0 / 0 | — |
| Macro / Micro cit. doc precision | 0.5413 / 0.377 | 0.5593 / 0.375 | — |
| Disputed sensitivity `n=56` F1 | 0.3684 | 0.4103 | +0.0419 |

## 3. Provisional Judge v2.1 — Secondary (**Circular**, Paired 95% CI)

> `n_paired_ok=60`, `n_ans_paired_ok=40`

| Dimension | Nano Baseline | Large Query | Delta (`large − nano`) | 95% CI | W/L/T |
|---|---:|---:|---:|---|---|
| `correctness` | 0.6588 | **0.6505** | **-0.0083** | `[-0.0812, 0.0706]` | `31/29/0` |
| `correctness_answerable_only` | 0.7335 | **0.7228** | **-0.0107** | `[-0.0925, 0.069]` | `22/18/0` |
| `faithfulness` | 0.8893 | **0.8887** | **-0.0006** | `[-0.0179, 0.0156]` | `29/31/0` |
| `citation_support` | 0.9277 | **0.9225** | **-0.0051** | `[-0.0187, 0.0079]` | `31/29/0` |
| `technical_completeness` | 0.8280 | **0.8013** | **-0.0267** | `[-0.07, 0.0136]` | `28/32/0` |
| `relevance` | 0.8498 | **0.8401** | **-0.0096** | `[-0.0598, 0.0395]` | `32/28/0` |
| `context_relevance` | 0.7803 | **0.7899** | **+0.0095** | `[-0.0221, 0.0457]` | `30/30/0` |

## 4. Exact Document Reindex Token Estimate (NOT Launched)
- **Total chunks in `techqa_wholedoc_v3_1024d`:** `44160` (`28481` unique docs)
- **Exact sum of BGE tokens across all chunks:** **`31,279,281`**
- **Exact sum of characters across all chunks:** `112,968,567`
- **Estimated Voyage tokens (`×1.05`–`×1.30` of BGE):** **`32,843,245` – `40,663,065`** (**16.4% – 20.3%** of `200M` free tokens)
- **Estimated wall time at card-free `10K TPM` cap:** **`54.7 – 67.8` hours**

## 5. Paired Answer Changes (Wins & Regressions Where Context or Answer Changed)

| Question | Label | Gold Packed (`n->l`) | Gate `P` (`n->l`) | Abst (`n->l`) | `StrictF1` (`n->l`) | `dCorr` | `dFaith` | `dCiteSup` | Status |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| `DEV_Q008` | ans | `1->1` | 0.772->0.643007 | 0->0 | 0.131->0.130 | -0.067 | -0.026 | -0.012 | `complete` |
| `DEV_Q030` | ans | `1->1` | 0.925->0.926261 | 0->0 | 0.292->0.284 | +0.016 | +0.004 | +0.001 | `complete` |
| `DEV_Q067` | ans | `None->None` | 0.202->0.285498 | 1->1 | 0.000->0.000 | +0.075 | -0.021 | +0.002 | `complete` |
| `DEV_Q076` | unans | `None->None` | 0.405->0.527941 | 0->0 | — | -0.055 | +0.020 | -0.004 | `complete` |
| `DEV_Q088` | ans | `8->6` | 0.243->0.475651 | 1->0 | 0.000->0.095 | +0.429 | -0.034 | -0.153 | `complete` |
| `DEV_Q106` | ans | `1->1` | 0.830->0.74828 | 0->0 | 0.231->0.170 | -0.012 | -0.059 | -0.005 | `complete` |
| `DEV_Q107` | unans | `None->None` | 0.059->0.064962 | 1->1 | — | -0.008 | -0.010 | -0.007 | `complete` |
| `DEV_Q141` | ans | `1->1` | 0.282->0.347148 | 1->1 | 0.000->0.000 | -0.053 | +0.167 | +0.005 | `complete` |
| `DEV_Q147` | unans | `None->None` | 0.656->0.596069 | 0->0 | — | +0.254 | +0.031 | +0.006 | `complete` |
| `DEV_Q149` | ans | `None->8` | 0.100->0.434201 | 1->0 | 0.000->0.217 | +0.491 | -0.095 | -0.034 | `complete` |
| `DEV_Q153` | ans | `1->1` | 0.476->0.583944 | 0->0 | 0.284->0.392 | +0.036 | +0.006 | +0.002 | `complete` |
| `DEV_Q159` | unans | `None->None` | 0.047->0.059242 | 1->1 | — | -0.016 | -0.008 | +0.004 | `complete` |
| `DEV_Q178` | unans | `None->None` | 0.123->0.154903 | 1->1 | — | -0.004 | -0.012 | -0.007 | `complete` |
| `DEV_Q189` | unans | `None->None` | 0.849->0.831874 | 0->0 | — | -0.186 | +0.026 | +0.134 | `complete` |
| `DEV_Q209` | ans | `1->1` | 0.582->0.4038 | 0->0 | 0.506->0.603 | -0.005 | +0.074 | +0.059 | `complete` |
| `DEV_Q258` | ans | `4->3` | 0.538->0.189419 | 0->1 | 0.138->0.000 | -0.755 | +0.007 | +0.007 | `complete` |
| `DEV_Q291` | ans | `1->3` | 0.800->0.808376 | 0->0 | 0.298->0.247 | -0.017 | -0.021 | -0.004 | `complete` |
| `DEV_Q292` | ans | `1->1` | 0.688->0.681704 | 0->0 | 0.423->0.464 | -0.008 | -0.020 | -0.039 | `complete` |
| `DEV_Q293` | unans | `None->None` | 0.266->0.494661 | 1->0 | — | -0.701 | -0.276 | -0.084 | `complete` |
| `TRAIN_Q001` | ans | `1->1` | 0.866->0.905549 | 0->0 | 0.310->0.323 | +0.014 | +0.023 | +0.046 | `complete` |
| `TRAIN_Q002` | unans | `None->None` | 0.135->0.111197 | 1->1 | — | +0.015 | -0.007 | +0.013 | `complete` |
| `TRAIN_Q017` | ans | `None->1` | 0.098->0.1559 | 1->1 | 0.000->0.000 | -0.062 | -0.019 | +0.001 | `complete` |
| `TRAIN_Q022` | unans | `None->None` | 0.533->0.516087 | 0->0 | — | -0.086 | +0.084 | +0.008 | `complete` |
| `TRAIN_Q033` | ans | `None->None` | 0.702->0.701595 | 0->0 | 0.231->0.311 | -0.022 | +0.048 | +0.001 | `complete` |
| `TRAIN_Q035` | unans | `None->None` | 0.471->0.119667 | 0->1 | — | +0.821 | +0.114 | +0.082 | `complete` |
| `TRAIN_Q042` | ans | `6->1` | 0.712->0.184832 | 0->1 | 0.462->0.000 | -0.707 | -0.061 | -0.033 | `complete` |
| `TRAIN_Q060` | ans | `1->1` | 0.949->0.95228 | 0->0 | 0.313->0.343 | +0.009 | +0.017 | +0.014 | `complete` |
| `TRAIN_Q064` | ans | `1->1` | 0.235->0.419283 | 1->0 | 0.000->0.114 | +0.679 | -0.117 | -0.037 | `complete` |
| `TRAIN_Q068` | ans | `1->1` | 0.926->0.925531 | 0->0 | 0.380->0.574 | +0.003 | +0.004 | +0.034 | `complete` |
| `TRAIN_Q075` | ans | `1->1` | 0.770->0.820389 | 0->0 | 0.364->0.304 | -0.019 | -0.042 | -0.067 | `complete` |
| `TRAIN_Q076` | ans | `1->1` | 0.828->0.808999 | 0->0 | 0.478->0.544 | +0.003 | -0.018 | +0.009 | `complete` |
| `TRAIN_Q078` | unans | `None->None` | 0.466->0.623687 | 0->0 | — | +0.037 | +0.058 | -0.015 | `complete` |
| `TRAIN_Q121` | ans | `None->None` | 0.353->0.185464 | 1->1 | 0.000->0.000 | -0.039 | +0.038 | +0.088 | `complete` |
| `TRAIN_Q126` | ans | `1->1` | 0.897->0.943454 | 0->0 | 0.301->0.300 | +0.018 | -0.015 | -0.013 | `complete` |
| `TRAIN_Q199` | ans | `None->None` | 0.240->0.153771 | 1->1 | 0.000->0.000 | +0.024 | +0.014 | -0.004 | `complete` |
| `TRAIN_Q205` | ans | `1->1` | 0.909->0.906061 | 0->0 | 0.354->0.390 | +0.007 | -0.045 | -0.019 | `complete` |
| `TRAIN_Q238` | unans | `None->None` | 0.940->0.855604 | 0->0 | — | +0.034 | +0.054 | +0.133 | `complete` |
| `TRAIN_Q249` | unans | `None->None` | 0.956->0.938106 | 0->0 | — | -0.043 | -0.017 | +0.012 | `complete` |
| `TRAIN_Q282` | unans | `None->None` | 0.937->0.913775 | 0->0 | — | -0.080 | -0.076 | -0.112 | `complete` |
| `TRAIN_Q290` | unans | `None->None` | 0.443->0.450193 | 0->0 | — | -0.137 | +0.054 | +0.026 | `complete` |
| `TRAIN_Q302` | ans | `1->1` | 0.877->0.901411 | 0->0 | 0.245->0.281 | +0.023 | -0.020 | -0.017 | `complete` |
| `TRAIN_Q315` | unans | `None->None` | 0.368->0.134715 | 0->1 | — | +0.803 | +0.134 | +0.061 | `complete` |
| `TRAIN_Q328` | ans | `1->1` | 0.168->0.116719 | 1->1 | 0.000->0.000 | +0.107 | +0.098 | +0.001 | `complete` |
| `TRAIN_Q352` | ans | `None->None` | 0.057->0.076992 | 1->1 | 0.000->0.000 | -0.280 | -0.019 | -0.011 | `complete` |
| `TRAIN_Q357` | ans | `1->1` | 0.824->0.906956 | 0->0 | 0.667->0.643 | +0.019 | +0.072 | -0.020 | `complete` |
| `TRAIN_Q369` | ans | `1->1` | 0.709->0.840549 | 0->0 | 0.396->0.333 | -0.008 | -0.025 | -0.214 | `complete` |
| `TRAIN_Q405` | unans | `None->None` | 0.683->0.642807 | 0->0 | — | +0.045 | +0.046 | +0.005 | `complete` |
| `TRAIN_Q420` | unans | `None->None` | 0.245->0.209367 | 1->1 | — | +0.010 | +0.026 | +0.005 | `complete` |
| `TRAIN_Q448` | ans | `1->1` | 0.658->0.503918 | 0->0 | 0.339->0.441 | +0.005 | +0.022 | -0.003 | `complete` |
| `TRAIN_Q451` | ans | `1->1` | 0.682->0.637311 | 0->0 | 0.115->0.093 | +0.000 | +0.005 | +0.007 | `complete` |
| `TRAIN_Q452` | ans | `1->1` | 0.852->0.81906 | 0->0 | 0.436->0.495 | -0.005 | -0.018 | +0.007 | `complete` |
| `TRAIN_Q473` | ans | `1->1` | 0.166->0.155533 | 1->1 | 0.000->0.000 | +0.042 | -0.012 | -0.007 | `complete` |
| `TRAIN_Q478` | ans | `None->None` | 0.074->0.149198 | 1->1 | 0.000->0.000 | +0.098 | +0.086 | -0.001 | `complete` |
| `TRAIN_Q488` | ans | `1->1` | 0.594->0.51034 | 1->1 | 0.000->0.000 | +0.118 | +0.007 | +0.008 | `complete` |
| `TRAIN_Q508` | unans | `None->None` | 0.186->0.049112 | 1->1 | — | +0.032 | +0.011 | +0.009 | `complete` |
| `TRAIN_Q538` | ans | `1->1` | 0.786->0.743032 | 0->0 | 0.210->0.170 | -0.016 | -0.075 | -0.061 | `complete` |
| `TRAIN_Q551` | unans | `None->None` | 0.119->0.470916 | 1->0 | — | -0.801 | -0.133 | -0.075 | `complete` |
| `TRAIN_Q554` | ans | `1->3` | 0.399->0.266883 | 0->1 | 0.154->0.000 | -0.642 | -0.015 | +0.019 | `complete` |
| `TRAIN_Q562` | ans | `1->1` | 0.311->0.413827 | 1->1 | 0.000->0.000 | +0.431 | -0.061 | -0.048 | `complete` |
| `TRAIN_Q576` | ans | `1->1` | 0.102->0.120237 | 1->1 | 0.000->0.000 | -0.359 | -0.013 | -0.011 | `complete` |
