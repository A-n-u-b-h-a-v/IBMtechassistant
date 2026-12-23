# Phase 16B: `P0_en_partial_v2` Anti-Overgeneralization Iteration (`dev60` Targeted Regression)

> **Scope notice:** Targeted development regression testing on the **19 changed `dev60` rows** (41 unchanged rows reused verbatim). **NOT** independent validation. Zero `val60`, zero `held_out`, zero paid inference (**$0.00**), zero `src/` or `configs/` edits, historical artifacts preserved.

- **Prompt `P0_en_partial_v2` SHA:** `298113375ba2daed…`
- **Blinded v1-vs-v2 packet (with verbatim source excerpts!):** [phase16b_v1_vs_v2_blind_packet_19.md](file:///home/anubhav/Desktop/TechAssist/reports/audit/phase16b_v1_vs_v2_blind_packet_19.md)
- **Separately documented deterministic abstention normalization:** Whenever `extract_citations_detailed(raw_answer, supplied_chunks)` detects a leading abstention (`abstained=True`), `final_answer` is replaced with the neutral `DETERMINISTIC_GATE_ABSTENTION` string while **`raw_answer` is preserved verbatim** in the JSON and report.

## Isolated `P0_en_partial_v2` Prompt Addendum
```text
7. Partial-evidence mode v2 (anti-overgeneralization, isolated Phase 16B branch):
   The supplied excerpts are only PARTIALLY sufficient for this question. You MAY state conclusions that are logically entailed by the excerpt text, but you MUST strictly separate what is verified from what is conditional or unconfirmed:
   - Label every answer into three clear short sections:
     (a) **Verified from excerpts:** Only facts, exact UI/field/navigator/parameter names, error codes, and logically entailed conclusions directly supported by inline [S#] citations. Copy exact component, list, and setting names verbatim — never substitute a similar item name.
     (b) **Conditional guidance / prerequisites:** Any troubleshooting step, command, or workaround from the excerpts whose applicability depends on an unconfirmed condition. Always state the required prerequisite or trigger condition BEFORE recommending any potentially disruptive configuration or initialization command (e.g., only run an init/repair command if the missing/corrupt state is confirmed first), and preserve exact OS/version/timeout bounds.
     (c) **Limitations / unconfirmed applicability:** Explicitly identify (i) what is missing from the excerpts (sub-questions, stripped action names, missing compatibility matrix), (ii) any mismatch between the excerpt's product/version/OS/timeout/APAR level and the user's reported setup (never present an APAR as the cause if the user already has that fix level or if symptoms/timeouts differ), and (iii) do NOT make categorical negative claims (e.g., 'X does not support Y' or 'X cannot be used') unless an excerpt explicitly states that exact prohibition.
   - If upon careful reading the excerpts contain no materially useful grounded information for the user's actual question, output ONLY the line `INSUFFICIENT_EVIDENCE` with no extra technical claims.
```

## 1. Full `dev60` Metrics (`n=60`: `40` ans, `20` unans — 41 Unchanged Rows Reused)

| Metric | Binary Control | 3-Way `v1` | 3-Way `v2` (norm.) | `v2 − bin` | `v2 − v1` |
|---|---:|---:|---:|---:|---:|
| Infra errors | 0 | 0 | 2 | — | — |
| Abstentions normalized | 0 | 0 | 0 | — | — |
| **Answerable keep-rate** | 0.6250 (`25/40`) | 0.8250 (`33/40`) | **0.8462** (`33/40`) | +0.2212 | +0.0212 |
| **Abstention F1** (`TP/FP/FN/TN`) | 0.3721 (`8/15/12/25`) | 0.4118 (`7/7/13/33`) | **0.3871** (`6/6/13/33`) | +0.0150 | -0.0247 |
| Token F1 (standard, `n=40`) | 0.2338 | 0.2362 | **0.2266** | -0.0072 | -0.0096 |
| **Token F1 (strict: 0 on abst, `n=40`)** | 0.2014 | 0.2219 | **0.2153** | +0.0139 | -0.0066 |
| Citation coverage (non-abst ans) | 1.0 | 1.0 | 1.0 | — | — |
| Invalid refs / CJK answers | 0 / 0 | 0 / 0 | 0 / 0 | — | — |
| Macro citation doc precision | 0.5413 | 0.4306 | 0.3991 | -0.1422 | -0.0315 |
| Micro citation doc precision | 0.377 (`denom=61`) | 0.2887 (`denom=97`) | 0.2397 (`denom=121`) | -0.1373 | -0.0490 |
| Disputed sensitivity `n=56` F1 | 0.3684 | 0.4138 | 0.3846 | +0.0162 | -0.0292 |

## 2. Provisional Judge v2.1 — Secondary (**Circular**, Paired Bootstrap 95% CI, `n=60`)

| Dimension | Binary | `v1` | `v2` | `v2 − bin` (95% CI) | `v2 − v1` (95% CI) | `v2 vs v1` W/L/T |
|---|---:|---:|---:|---|---|---|
| `correctness` | 0.6728 | 0.7062 | **0.6861** | +0.0133 (`[-0.0423, 0.0683]`) | **-0.0201** (`[-0.055, 0.0029]`) | `4/13/41` |
| `faithfulness` | 0.8894 | 0.8619 | **0.8624** | -0.0270 (`[-0.0438, -0.0119]`) | **+0.0006** (`[-0.0121, 0.0114]`) | `9/8/41` |
| `citation_support` | 0.9275 | 0.9090 | **0.9084** | -0.0191 (`[-0.0296, -0.0096]`) | **-0.0007** (`[-0.0089, 0.0072]`) | `8/9/41` |
| `technical_completeness` | 0.8266 | 0.8308 | **0.8301** | +0.0035 (`[-0.0279, 0.0351]`) | **-0.0007** (`[-0.0197, 0.0176]`) | `7/10/41` |
| `relevance` | 0.8491 | 0.8613 | **0.8394** | -0.0097 (`[-0.0412, 0.0215]`) | **-0.0219** (`[-0.0359, -0.0097]`) | `1/16/41` |
| `context_relevance` | 0.7833 | 0.7715 | **0.7764** | -0.0069 (`[-0.0196, 0.0029]`) | **+0.0049** (`[-0.008, 0.0189]`) | `8/9/41` |
| `correctness_answerable_only` | 0.7483 | 0.8129 | **0.8039** | +0.0556 (`[0.0001, 0.1202]`) | **-0.0090** (`[-0.0252, 0.0085]`) | `2/10/27` |

## 3. All 19 Changed `dev60` Rows (Paired `binary` vs `v1` vs `v2` — Judge Scores Provisional)

| Question | Label | Prior v1 Review (`ai_assisted`) | `Abst(b/v1/v2)` | Norm? | `StrictF1(b->v1->v2)` | `Faith(b->v1->v2)` | `CiteSup(b->v1->v2)` | `Corr(b->v1->v2)` |
|---|---|---|---|---|:---:|---:|---:|---:|---:|
| `DEV_Q067` | ans | `win=binary_control,uB=0,u1=1` | 1/0/0 | no | 0.000->0.110->ERR | 0.927->0.689->0.000 | 0.960->0.821->0.000 | 0.157->0.369->0.000 |
| `DEV_Q088` | ans | `win=three_way,uB=0,u1=1` | 1/0/0 | no | 0.000->0.091->0.069 | 0.770->0.750->0.727 | 0.970->0.852->0.868 | 0.187->0.688->0.605 |
| `DEV_Q141` | ans | `win=three_way,uB=0,u1=0` | 1/0/0 | no | 0.000->0.423->0.346 | 0.704->0.799->0.777 | 0.955->0.894->0.888 | 0.197->0.758->0.737 |
| `DEV_Q209` | ans | `win=three_way,uB=1,u1=0` | 0/0/0 | no | 0.506->0.330->0.265 | 0.808->0.770->0.783 | 0.812->0.857->0.849 | 0.949->0.603->0.808 |
| `DEV_Q258` | ans | `win=binary_control,uB=0,u1=1` | 0/0/0 | no | 0.138->0.090->0.060 | 0.908->0.781->0.848 | 0.929->0.870->0.922 | 0.925->0.889->0.857 |
| `DEV_Q293` | unans | `win=three_way,uB=0,u1=0` | 1/0/0 | no | — | 0.965->0.786->0.735 | 0.966->0.878->0.825 | 0.942->0.243->0.188 |
| `TRAIN_Q035` | unans | `win=binary_control,uB=0,u1=0` | 0/0/0 | no | — | 0.853->0.698->0.709 | 0.904->0.853->0.873 | 0.115->0.194->0.142 |
| `TRAIN_Q042` | ans | `win=three_way,uB=0,u1=0` | 0/0/0 | no | 0.462->0.259->0.182 | 0.929->0.820->0.809 | 0.968->0.904->0.888 | 0.870->0.850->0.765 |
| `TRAIN_Q064` | ans | `win=three_way,uB=0,u1=0` | 1/0/0 | no | 0.000->0.080->0.087 | 0.923->0.728->0.750 | 0.958->0.896->0.871 | 0.247->0.887->0.855 |
| `TRAIN_Q078` | unans | `win=tie_good,uB=0,u1=0` | 0/0/0 | no | — | 0.801->0.725->0.851 | 0.900->0.740->0.871 | 0.165->0.137->0.206 |
| `TRAIN_Q121` | ans | `win=binary_control,uB=0,u1=1` | 1/0/0 | no | 0.000->0.145->0.113 | 0.901->0.764->0.755 | 0.889->0.865->0.789 | 0.625->0.515->0.380 |
| `TRAIN_Q199` | ans | `win=three_way,uB=0,u1=1` | 1/0/0 | no | 0.000->0.183->0.174 | 0.881->0.736->0.760 | 0.963->0.775->0.842 | 0.395->0.603->0.562 |
| `TRAIN_Q290` | unans | `win=three_way,uB=1,u1=0` | 0/0/0 | no | — | 0.843->0.804->0.000 | 0.905->0.889->0.000 | 0.347->0.155->0.000 |
| `TRAIN_Q315` | unans | `win=three_way,uB=1,u1=0` | 0/1/0 | no | — | 0.834->0.966->0.719 | 0.922->0.960->0.836 | 0.130->0.979->0.139 |
| `TRAIN_Q328` | ans | `win=three_way,uB=0,u1=1` | 1/0/0 | no | 0.000->0.181->0.140 | 0.791->0.715->0.771 | 0.948->0.852->0.864 | 0.232->0.751->0.702 |
| `TRAIN_Q420` | unans | `win=three_way,uB=0,u1=0` | 1/0/0 | no | — | 0.929->0.701->0.751 | 0.960->0.876->0.886 | 0.892->0.108->0.168 |
| `TRAIN_Q488` | ans | `win=binary_control,uB=0,u1=1` | 1/1/0 | no | 0.000->0.000->0.036 | 0.925->0.947->0.855 | 0.928->0.958->0.899 | 0.676->0.788->0.648 |
| `TRAIN_Q554` | ans | `win=binary_control,uB=0,u1=0` | 0/0/0 | no | 0.154->0.122->0.080 | 0.881->0.873->0.851 | 0.893->0.899->0.893 | 0.912->0.886->0.863 |
| `TRAIN_Q562` | ans | `win=binary_control,uB=0,u1=1` | 1/0/0 | no | 0.000->0.066->0.049 | 0.949->0.594->0.735 | 0.970->0.838->0.860 | 0.140->0.655->0.741 |

## 4. Normalized Abstentions (Raw Writer Output Preserved Verbatim)
- **Count normalized:** `0`

## 5. Caveat
- Final counts of **usefulness retained** and **unsupported claims introduced/removed** under `v2` require reviewing the blinded packet [phase16b_v1_vs_v2_blind_packet_19.md](file:///home/anubhav/Desktop/TechAssist/reports/audit/phase16b_v1_vs_v2_blind_packet_19.md) (which now includes the exact verbatim packed source excerpts for all 19 pairs).
