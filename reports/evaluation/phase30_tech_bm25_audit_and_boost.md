# Phase 30: `TechnicalBM25` Identifier Audit & Targeted Boosting (`dev455`, `n=306` Ans, `$0.00`)

- **Collection:** `techqa_wholedoc_v4large_1024d` (frozen `Large + Large`, Phase 25 parity=`True`).
- **Guardrails:** zero API calls, zero hard metadata filters, zero generic query rewriting, zero `src/` edits, zero `held_out` access.

## 1. Remaining `RRF@24` Misses Audit (`n=40` / `306`)
- **Misses sharing a rare technical identifier with gold doc:** **`4/40`** (`error_code=0`, `apar=0`, `version=4`, `product=24`).

## 2. Standalone BM25 `Recall@24`

| BM25 Variant | Hits (`n=306`) | `Recall@24` |
|---|---:|---:|
| `base` | `229/306` | `0.7484` |
| `enh_tok` | `235/306` | `0.7680` |
| `id_bm25_2x` | `229/306` | `0.7484` |
| `enh_plus_2x` | `228/306` | `0.7451` |

## 3. Full Hybrid RRF Comparison (`n=306` Answerable, Original Query Preserved)

| Arm | **RRF `R@24`** | `Hit@1` | `Hit@8` | `MRR@8` | `RRF@24` `+/-/net` | `Hit@8` `+/-/net` |
|---|---:|---:|---:|---:|---|---|
| `baseline_ll` | **0.8693** (`266`) | 0.5490 (`168`) | 0.7810 (`239`) | 0.6254 | baseline | baseline |
| `arm_a_enh_tok` | **0.8758** (`268`) | 0.5686 (`174`) | 0.7974 (`244`) | 0.6417 | `+2/-0` (`+2`) | `+5/-0` (`+5`) |
| `arm_b_id_bm25_2x` | **0.8693** (`266`) | 0.5425 (`166`) | 0.7876 (`241`) | 0.6262 | `+0/-0` (`+0`) | `+2/-0` (`+2`) |
| `arm_ab_enh_plus_2x` | **0.8758** (`268`) | 0.5490 (`168`) | 0.7908 (`242`) | 0.6285 | `+2/-0` (`+2`) | `+5/-2` (`+3`) |
| `arm_c_post_rrf_002` | **0.8660** (`265`) | 0.5359 (`164`) | 0.7712 (`236`) | 0.6141 | `+1/-2` (`-1`) | `+1/-4` (`-3`) |
| `arm_c_post_rrf_004` | **0.8627** (`264`) | 0.5294 (`162`) | 0.7680 (`235`) | 0.6065 | `+1/-3` (`-2`) | `+1/-5` (`-4`) |

## 4. Five Previously Diagnosed `dev60` Misses (`rrf24 / top8`)

| Question | `baseline_ll` | `arm_a_enh_tok` | `arm_b_id_bm25_2x` | `arm_c_post_rrf_004` |
|---|---|---|---|---|
| `DEV_Q067` | `miss / miss` | `miss / miss` | `miss / miss` | `miss / miss` |
| `TRAIN_Q033` | `miss / miss` | `miss / miss` | `miss / miss` | `miss / miss` |
| `TRAIN_Q121` | `miss / miss` | `22 / miss` | `miss / miss` | `miss / miss` |
| `TRAIN_Q352` | `miss / miss` | `miss / miss` | `miss / miss` | `miss / miss` |
| `TRAIN_Q478` | `miss / miss` | `miss / miss` | `miss / miss` | `miss / miss` |
