# Phase 19: Controlled RRF Fusion Ablation (`dev455`, `n=306` Answerable)

> **Fixed:** `techqa_wholedoc_v3_1024d`, cached `voyage-4-nano` (`1024d`), `TechnicalBM25Index`, reranker entry cutoff = **`24`**. **0 new embeddings**, **0 score normalization**, **0 query transforms**, **0 live API calls**, **0 validation tuning**, **0 `held_out` access**, **`$0.00`**.

- **Phase 18 parity check (`base_p24_k60` & `ctrl_p48_k60`):** `{'base_r24_match': True, 'ctrl_r24_match': True, 'base_h8_match': True, 'ctrl_h8_match': True}`
- **Gate:** `Recall@24` **≥ `+7` net** (`≥ 261/306 = 0.8529`) without material early-ranking regression.
- **Verdict:** **`CLOSE_RRF_OPTIMIZATION_BRANCH`**

## 1. Paired Metrics (`n=306` Answerable)

| Arm | Prefetch / `k` | **`Recall@24` (reranker entry)** | Δ vs Base | `Hit@1` (`dedup1`) | `Hit@8` (`dedup1`) | `MRR@8` (`dedup1`) | `MRR@24` (raw) | Gate Pass? |
|---|---|---:|---:|---:|---:|---:|---:|:---:|
| `base_p24_k60` | `24` / `60` | **0.8301** (`254/306`) | `+0` (`+0.0000`) | 0.5196 (+0.0000) | 0.7418 (+0.0000) | 0.5974 (+0.0000) | 0.6032 | NO |
| `ctrl_p48_k60` | `48` / `60` | **0.8268** (`253/306`) | `-1` (`-0.0033`) | 0.5163 (-0.0033) | 0.7157 (-0.0261) | 0.5915 (-0.0059) | 0.5985 | NO |
| `trtA_p48_k20` | `48` / `20` | **0.8268** (`253/306`) | `-1` (`-0.0033`) | 0.5196 (+0.0000) | 0.7353 (-0.0065) | 0.5962 (-0.0012) | 0.6018 | NO |
| `trtB_p48_k10` | `48` / `10` | **0.8301** (`254/306`) | `+0` (`+0.0000`) | 0.5196 (+0.0000) | 0.7386 (-0.0032) | 0.5991 (+0.0017) | 0.6049 | NO |

## 2. Paired Document Gains & Losses vs Frozen Baseline (`base_p24_k60`)

| Comparison | `Recall@24` Gained | `Recall@24` Lost | Net | `Hit@8` Gained / Lost |
|---|---|---|---:|---|
| `ctrl_p48_k60` vs base | `+2` ['TRAIN_Q083', 'TRAIN_Q469'] | `-3` ['TRAIN_Q331', 'TRAIN_Q373', 'TRAIN_Q473'] | **`-1`** | `+1` / `-9` |
| `trtA_p48_k20` vs base | `+2` ['TRAIN_Q083', 'TRAIN_Q469'] | `-3` ['TRAIN_Q331', 'TRAIN_Q373', 'TRAIN_Q473'] | **`-1`** | `+2` / `-4` |
| `trtB_p48_k10` vs base | `+2` ['TRAIN_Q083', 'TRAIN_Q469'] | `-2` ['TRAIN_Q331', 'TRAIN_Q473'] | **`+0`** | `+3` / `-4` |

## 3. Five `dev60` Pure `rrf48` Retrieval Failure Cases

| Question | Gold Doc | `base_p24_k60` | `ctrl_p48_k60` | `trtA_p48_k20` | `trtB_p48_k10` |
|---|---|---|---|---|---|
| `DEV_Q067` | `swg21615427.txt` | `pool=miss, r24=miss` | `pool=miss, r24=miss` | `pool=miss, r24=miss` | `pool=miss, r24=miss` |
| `TRAIN_Q033` | `swg21591076.txt` | `pool=miss, r24=miss` | `pool=miss, r24=miss` | `pool=miss, r24=miss` | `pool=miss, r24=miss` |
| `TRAIN_Q121` | `swg21514810.txt` | `pool=miss, r24=miss` | `pool=42, r24=miss` | `pool=42, r24=miss` | `pool=42, r24=miss` |
| `TRAIN_Q352` | `swg21425772.txt` | `pool=miss, r24=miss` | `pool=miss, r24=miss` | `pool=miss, r24=miss` | `pool=miss, r24=miss` |
| `TRAIN_Q478` | `swg21634612.txt` | `pool=miss, r24=miss` | `pool=miss, r24=miss` | `pool=miss, r24=miss` | `pool=miss, r24=miss` |
