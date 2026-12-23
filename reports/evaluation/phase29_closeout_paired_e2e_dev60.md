# Phase 29 Closeout: Paired E2E Metrics (`dev60`, Frozen `max4 ≥ 0.50`, Cached Decisions)

- **Corrected denominators (never pooled):**
  - Labeled unsupported recall: **`8/22` (`0.3636`)**
  - **Labeled clean false-positive rate (FPR):** **`0/17` (`0.0000`)** *(corrected denominator = `17` labeled clean rows)*
  - **Unlabeled Phase 26 gate-accepted rows (reported separately, NOT FPR):** **`0/34` (`0.0%`)** flagged
- **Rows flipped `ANSWER → ABSTAIN` by `max4 ≥ 0.50`:** `['DEV_Q067', 'DEV_Q178', 'TRAIN_Q042', 'TRAIN_Q121', 'TRAIN_Q562']` (`0` API calls; Judge v2.1 not rerun on replaced texts).

## Primary `dev60` (`n=60` Original Labels)

| Metric | Phase 26 Gated (`τ=0.35`) | Phase 27 Ungated (`P0_en`) | **Phase 29 Ungated + Verifier (`max4≥0.50`)** |
|---|---:|---:|---:|
| Abstention F1 | 0.4583 (`11/17/9/23`) | 0.4242 (`7/6/13/34`) | **0.4211 (`8/10/12/30`)** |
| Precision / Recall | 0.3929 / 0.5500 | 0.5385 / 0.3500 | **0.4444 / 0.4000** |
| Answerable keep-rate | 0.575 | 0.85 | **0.75** |
| Token F1 (standard) | 0.2272 | 0.2818 | **0.2692** |
| Token F1 (strict: `0` on abst) | 0.1909 | 0.2537 | **0.2362** |
| Citation coverage | 0.9565 | 0.9706 | **0.9667** |
| Invalid cites | 0 | 0 | **0** |
| Macro / Micro cit. prec | 0.5175 / 0.3125 | 0.4647 / 0.2947 | **0.5173 / 0.3176** |

## Disputed-Label Sensitivity (`n=56`)

| Metric | Phase 26 Gated | Phase 27 Ungated | **Phase 29 Ungated + Verifier** |
|---|---:|---:|---:|
| Abstention F1 | 0.4651 (`10/17/6/23`) | 0.4828 (`7/6/9/34`) | **0.4706 (`8/10/8/30`)** |
| Answerable keep-rate | 0.575 | 0.85 | **0.75** |
| Strict token F1 | 0.1909 | 0.2537 | **0.2362** |
