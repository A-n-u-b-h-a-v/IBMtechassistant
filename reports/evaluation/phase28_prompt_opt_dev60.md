# Phase 28: Controlled Prompt Optimization (`P0_en` vs `P0_en_v2`, Ungated `Large + Large`, `dev60`)

- **Control (`Arm A`):** Frozen Phase 27 Arm B (`P0_en`, ungated `Large + Large`).
- **Treatment (`Arm B`):** Targeted `P0_en_v2` (`grounded_qa_v1_en_v2`, SHA-256 `4388a1c4591c61f0…`, NO forced 3-section format).
- **Ops:** `gen_fresh=60`, `gen_errors=1`, `judge_live=59`, **`$0.00`**.
- **Guardrails:** zero `src/` edits, zero production default changes, zero `held_out` access, zero Voyage/rerank calls.

## 1. Benchmark-Label Results (`dev60`, `n=60` Original Labels)

| Metric | `P0_en` (control) | **`P0_en_v2`** | Delta (`v2 − P0_en`) |
|---|---:|---:|---:|
| Infra errors | 0 | 1 | — |
| **Abstention F1 (`TP/FP/FN/TN`)** | 0.4242 (`7/6/13/34`) | **0.3750 (`6/7/13/33`)** | **-0.0492** |
| Abstention Precision / Recall | 0.5385 / 0.3500 | 0.4615 / 0.3158 | — |
| **Answerable keep-rate** | 0.8500 | **0.8250** | **-0.0250** |
| Token F1 (standard, `n=40`) | 0.2818 | **0.2426** | **-0.0392** |
| **Token F1 (strict: `0` on abst)** | 0.2537 | **0.2078** | **-0.0459** |
| Cit. cov / Invalid / CJK | 0.9706 / 0 / 0 | 1.0 / 0 / 0 | — |
| Macro / Micro cit. doc precision | 0.4647 / 0.2947 | 0.4134 / 0.271 | — |

## 2. Disputed-Label Sensitivity (`n=56`)

| Metric | `P0_en` | **`P0_en_v2`** | Delta |
|---|---:|---:|---:|
| **Abstention F1 (`TP/FP/FN/TN`)** | 0.4828 (`7/6/9/34`) | **0.4138 (`6/7/10/33`)** | **-0.0690** |
| Answerable keep-rate | 0.8500 | **0.8250** | **-0.0250** |
| Strict token F1 | 0.2537 | **0.2078** | **-0.0459** |

## 3. Provisional Judge v2.1 — Secondary (**Circular**, Paired 95% CI)

> `n_paired_ok=59`, `n_ans_paired_ok=40`

| Dimension | `P0_en` | **`P0_en_v2`** | Delta (`v2 − P0_en`) | 95% CI | W/L/T |
|---|---:|---:|---:|---|---|
| `correctness` | 0.7118 | **0.6963** | **-0.0155** | `[-0.0416, 0.0047]` | `27/32/0` |
| `correctness_answerable_only` | 0.8357 | **0.8252** | **-0.0105** | `[-0.0463, 0.0153]` | `21/19/0` |
| `faithfulness` | 0.8641 | **0.8680** | **+0.0039** | `[-0.0104, 0.0195]` | `26/33/0` |
| `citation_support` | 0.8992 | **0.9206** | **+0.0214** | `[-0.0018, 0.0567]` | `32/27/0` |
| `technical_completeness` | 0.8319 | **0.8306** | **-0.0013** | `[-0.0224, 0.0188]` | `33/26/0` |
| `relevance` | 0.8824 | **0.8774** | **-0.0050** | `[-0.0165, 0.006]` | `26/33/0` |
| `context_relevance` | 0.8044 | **0.7920** | **-0.0124** | `[-0.0291, -0.0009]` | `26/33/0` |

## 4. Abstention Flips (`P0_en` → `P0_en_v2`)
- **Flipped `ANSWER → ABSTAIN`:** `['TRAIN_Q042']`
- **Flipped `ABSTAIN → ANSWER`:** `['TRAIN_Q078']`

## 5. Blinded Independent Review Packet
- **Pairs exported (`13` P27-flagged + all abstention flips):** `13`
- **Packet:** `/home/anubhav/Desktop/TechAssist/reports/audit/p28_p0_en_v2_blind_packet_dev60.md`
- **Restricted A/B key (`0600`):** `/home/anubhav/Desktop/TechAssist/reports/evaluation/.review_keys/p28_p0_en_v2_key.json`
