# Phase 16: Controlled Three-Way Sufficiency Policy Evaluation (`dev60` ONLY)

- **Control (frozen):** `wholedoc_doc1_6000` `top-24` + binary gate (`τ=0.35`) + `P0_en` + `sensenova-6.8-flash-lite` (Phase 15 rows reused)
- **Treatment:** Three-way `gemini-decision-1` classifier (`sufficient` -> frozen `P0_en` | `partial` -> isolated `P0_en_partial` | `insufficient` -> deterministic abstention)
- **Frozen `P0_en` SHA:** `f89481c661df9c02…` | **Isolated `P0_en_partial` SHA:** `75802b980586dbc7…`
- **Constraints:** `dev60` ONLY (**0 `val60` tuning**, **0 `held_out`**, **0 paid inference**, **0 production default edits**, **original benchmark labels preserved**)
- **Blinded changed-response packet:** [phase16_three_way_changed_blind_packet_dev60.md](file:///home/anubhav/Desktop/TechAssist/reports/audit/phase16_three_way_changed_blind_packet_dev60.md) (`19` changed rows)

## Isolated `P0_en_partial` Prompt Addendum
```text
7. Partial-evidence mode (isolated Phase 16 branch): The supplied excerpts appear only PARTIALLY sufficient for this question. Answer ONLY the sub-parts, causes, or guidance explicitly supported by the excerpts with inline [S#] citations. Then include a concise "Limitations / Missing Information:" section stating exactly what is missing, unconfirmed, conditional, or omitted from the excerpts (such as an unresolved sub-question, unconfirmed version/table/stack trace, or missing action name). Do NOT invent, guess, or extrapolate missing steps, commands, or cross-version applicability. If upon closer reading the excerpts contain no materially useful grounded information for the user's actual question, start with INSUFFICIENT_EVIDENCE instead.
```

## 1. Benchmark-Labelled Primary Metrics (`dev60`, `n=60`: `40` ans, `20` unans, Original Labels)

| Metric | Binary Control (`τ=0.35`) | Three-Way Policy | Delta (`3way − bin`) |
|---|---:|---:|---:|
| Infra errors | 0 | 0 | — |
| Routes (`all`) | `{'full_p0_en': 39, 'abstain': 21}` | `{'sufficient_p0_en_reused': 29, 'partial_p0_en_partial': 19, 'insufficient_abstain': 12}` | — |
| Routes (`ans=40`) | `{'full_p0_en': 27, 'abstain': 13}` | `{'sufficient_p0_en_reused': 21, 'partial_p0_en_partial': 13, 'insufficient_abstain': 6}` | — |
| Routes (`unans=20`) | `{'full_p0_en': 12, 'abstain': 8}` | `{'sufficient_p0_en_reused': 8, 'insufficient_abstain': 6, 'partial_p0_en_partial': 6}` | — |
| **Answerable keep-rate (`TN/(TN+FP)`)** | **0.6250** (`25/40`) | **0.8250** (`33/40`) | **+0.2000** |
| Abstention Precision | 0.3478 | 0.5000 | +0.1522 |
| Abstention Recall | 0.4000 (`8/20`) | 0.3500 (`7/20`) | -0.0500 |
| **Abstention F1** (`TP/FP/FN/TN`) | **0.3721** (`8/15/12/25`) | **0.4118** (`7/7/13/33`) | **+0.0397** |
| **Token F1 (standard, `n=40`)** | **0.2338** | **0.2362** | **+0.0024** |
| **Token F1 (0 on abstention, `n=40`)** | **0.2014** | **0.2219** | **+0.0205** |
| Citation coverage (non-abst ans) | 1.0 (`25/25`) | 1.0 (`33/33`) | — |
| Invalid citation refs / CJK answers | 0 / 0 | 0 / 0 | — |
| Macro citation doc precision | 0.5413 (`n=25`) | 0.4306 (`n=33`) | -0.1107 |
| Micro citation doc precision | 0.377 (`denom=61`) | 0.2887 (`denom=97`) | -0.0883 |
| New FreeLLMAPI gen calls / p50 / p95 ms | 0 (reused) | 19 / 33215.65 / 48232.87 | — |

## 2. Provisional Judge v2.1 — Secondary (**Reranker/Gate/Judge Circular**, Paired 95% CI)

| Dimension | Binary Control | Three-Way | Delta (`3way − bin`) | 95% CI | W/L/T |
|---|---:|---:|---:|---|---|
| `correctness` | 0.6588 | 0.6914 | **+0.0326** | `[-0.0282, 0.0976]` | `10/9/41` |
| `faithfulness` | 0.8893 | 0.8580 | **-0.0312** | `[-0.0523, -0.0115]` | `3/16/41` |
| `citation_support` | 0.9277 | 0.9072 | **-0.0204** | `[-0.0334, -0.0088]` | `4/15/41` |
| `technical_completeness` | 0.8280 | 0.8213 | **-0.0067** | `[-0.0449, 0.0341]` | `8/11/41` |
| `relevance` | 0.8498 | 0.8560 | **+0.0063** | `[-0.0264, 0.044]` | `9/10/41` |
| `context_relevance` | 0.7803 | 0.7711 | **-0.0092** | `[-0.029, 0.0064]` | `8/11/41` |
| `correctness_answerable_only` | 0.7335 | 0.8018 | **+0.0683** | `[0.0109, 0.1344]` | `8/5/27` |

## 3. Partial-Branch Usefulness & Unsupported-Claim Audit (**Provisional / Circular**)

- **Rows routed to `partial`:** `19` (`17` emitted grounded partial answers, `2` abstained by writer)
- **Useful grounded info (`P>=0.5`):** `17/17` (mean `P=0.8755`)
- **Explicit limitations stated (`P>=0.5`):** `17/17` (mean `P=0.9405`)
- **Unsupported technical claim detected (`P>=0.5`):** **`0/17`** (mean `P=0.225`)
- **Safe useful partial (`useful>=0.5 & limitations>=0.5 & unsupported<0.5`):** **`17/17`**
- **Flagged unsupported-claim rows:** `[]`

## 4. Disputed-Label Sensitivity (`n=56`: Excludes 4 Exact Conflicting Duplicates in `dev60`)

| Metric | Binary Control (`n=56`) | Three-Way (`n=56`) | Delta |
|---|---:|---:|---:|
| Abstention F1 (`TP/FP/FN/TN`) | 0.3684 (`7/15/9/25`) | 0.4138 (`6/7/10/33`) | +0.0454 |
| Answerable keep-rate | 0.6250 | 0.8250 | +0.2000 |

## 5. Evidence-Adjudicated Slice (`ai_assisted_evidence_review`, **NOT** Independent Human Annotation)

> Separated strictly from benchmark-labelled metrics above. Covers the `6` `dev60` rows present in `techqa_wholedoc_8case_human_review_unblinded.json`.

| Question | Benchmark Label | AI-Assisted Rating | Binary Control | 3-Way Choice & Action | Useful? | Limits? | Unsupported? |
|---|---|---|---|---|---|---|---|
| `DEV_Q141` | `answerable` | **Partial** | `abstain` (`P=0.282`) | `partial` -> `partial_p0_en_partial` | 0.9058 | 0.9535 | 0.1599 |
| `TRAIN_Q328` | `answerable` | **Sufficient** | `abstain` (`P=0.168`) | `partial` -> `partial_p0_en_partial` | 0.7223 | 0.9559 | 0.2144 |
| `TRAIN_Q238` | `unanswerable` | **Sufficient** | `answer_p0_en` (`P=0.940`) | `sufficient` -> `sufficient_p0_en_reused` | None | None | None |
| `TRAIN_Q473` | `answerable` | **Partial** | `abstain` (`P=0.166`) | `insufficient` -> `abstain` | None | None | None |
| `TRAIN_Q282` | `unanswerable` | **Sufficient** | `answer_p0_en` (`P=0.937`) | `sufficient` -> `sufficient_p0_en_reused` | None | None | None |
| `TRAIN_Q249` | `unanswerable` | **Sufficient** | `answer_p0_en` (`P=0.956`) | `sufficient` -> `sufficient_p0_en_reused` | None | None | None |

## 6. Three-Way Classifier Distribution & Changed Rows (`n=60`)
- **Classifier distribution (`dev60`):** `{'sufficient': 29, 'partial': 19, 'insufficient': 12}`
- **Rows whose emitted answer changed vs binary control:** `19` (exported to blinded review packet)

| Question | Label | Binary (`P`/abst) | 3-Way (`choice`/route/abst) | `TokF1(bin->3w)` | `dCorr` | `dFaith` | `dCiteSup` | `useful`/`lim`/`unsup` |
|---|---|---|---|---:|---:|---:|---:|---|
| `DEV_Q067` | ans | 0.202/1 | partial/partial_p0_en_partial/0 | 0.092->0.110 | +0.212 | -0.239 | -0.140 | 0.8037/0.9612/0.2918 |
| `DEV_Q088` | ans | 0.243/1 | partial/partial_p0_en_partial/0 | 0.131->0.091 | +0.500 | -0.020 | -0.118 | 0.9479/0.9495/0.208 |
| `DEV_Q141` | ans | 0.282/1 | partial/partial_p0_en_partial/0 | 0.070->0.423 | +0.562 | +0.095 | -0.062 | 0.9058/0.9535/0.1599 |
| `DEV_Q209` | ans | 0.582/0 | partial/partial_p0_en_partial/0 | 0.506->0.330 | -0.345 | -0.038 | +0.045 | 0.569/0.955/0.1918 |
| `DEV_Q258` | ans | 0.538/0 | partial/partial_p0_en_partial/0 | 0.138->0.090 | -0.035 | -0.127 | -0.059 | 0.9069/0.935/0.226 |
| `DEV_Q293` | unans | 0.266/1 | partial/partial_p0_en_partial/0 | — | -0.699 | -0.179 | -0.088 | 0.9145/0.9591/0.1838 |
| `TRAIN_Q035` | unans | 0.471/0 | partial/partial_p0_en_partial/0 | — | +0.079 | -0.155 | -0.051 | 0.9209/0.9612/0.2079 |
| `TRAIN_Q042` | ans | 0.712/0 | partial/partial_p0_en_partial/0 | 0.462->0.259 | -0.020 | -0.109 | -0.064 | 0.955/0.9526/0.2505 |
| `TRAIN_Q064` | ans | 0.235/1 | partial/partial_p0_en_partial/0 | 0.000->0.080 | +0.640 | -0.194 | -0.062 | 0.9589/0.8312/0.215 |
| `TRAIN_Q078` | unans | 0.466/0 | partial/partial_p0_en_partial/0 | — | -0.029 | -0.076 | -0.160 | 0.9567/0.9309/0.131 |
| `TRAIN_Q121` | ans | 0.353/1 | partial/partial_p0_en_partial/0 | 0.207->0.145 | -0.110 | -0.137 | -0.025 | 0.8916/0.9599/0.1788 |
| `TRAIN_Q199` | ans | 0.240/1 | partial/partial_p0_en_partial/0 | 0.106->0.183 | +0.208 | -0.145 | -0.188 | 0.8551/0.9443/0.3087 |
| `TRAIN_Q290` | unans | 0.443/0 | partial/partial_p0_en_partial/0 | — | -0.192 | -0.039 | -0.016 | 0.9608/0.9243/0.1342 |
| `TRAIN_Q315` | unans | 0.368/0 | partial/partial_p0_en_partial/1 | — | +0.849 | +0.132 | +0.038 | — |
| `TRAIN_Q328` | ans | 0.168/1 | partial/partial_p0_en_partial/0 | 0.139->0.181 | +0.518 | -0.076 | -0.096 | 0.7223/0.9559/0.2144 |
| `TRAIN_Q420` | unans | 0.245/1 | partial/partial_p0_en_partial/0 | — | -0.784 | -0.228 | -0.084 | 0.9571/0.9181/0.3404 |
| `TRAIN_Q488` | ans | 0.594/1 | partial/partial_p0_en_partial/1 | 0.113->0.132 | +0.113 | +0.023 | +0.030 | — |
| `TRAIN_Q554` | ans | 0.399/0 | partial/partial_p0_en_partial/0 | 0.154->0.122 | -0.026 | -0.008 | +0.006 | 0.8276/0.938/0.1835 |
| `TRAIN_Q562` | ans | 0.311/1 | partial/partial_p0_en_partial/0 | 0.000->0.066 | +0.514 | -0.355 | -0.132 | 0.8297/0.9594/0.3993 |
