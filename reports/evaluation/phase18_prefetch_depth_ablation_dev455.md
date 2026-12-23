# Phase 18: Prefetch Depth Ablation (`24` vs `48` vs `100`, TechQA `dev455`)

> **Fixed:** `techqa_wholedoc_v3_1024d`, cached `voyage-4-nano` (`1024d`), `TechnicalBM25Index`, `RRF(k=60)`, **reranker candidate limit = `24` (actual RRF top-24 cutoff)**. **0 live API calls**, **0 Ollama calls**, **0 query transforms**, **0 new pre-filters**, **0 validation tuning**, **0 `held_out` access**, **`$0.00`**.

- **Baseline reproduction check vs Phase 12 `dev455` (`wholedoc_doc1_6000`):** `{'p12_hit1': 0.5196, 'repro_hit1': 0.5196, 'hit1_match': True, 'p12_hit8': 0.7418, 'repro_hit8': 0.7418, 'hit8_match': True, 'p12_mrr8': 0.5974, 'repro_mrr8': 0.5974, 'mrr8_match': True}`

## 1. Headline Metrics (`n=306` Answerable Development Questions)

| Prefetch Depth | Mean Pool Size | Candidate-Pool Recall (`≤2P`) | **RRF `top-24` Recall (reaches reranker)** | `Hit@1` (`dedup=1`) | `Hit@8` (`dedup=1`) | `MRR@8` (`dedup=1`) | `Hit@1` (raw) | `MRR@24` (raw) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`24`** | 40.0 | **0.8562** (`262/306`) | **0.8301** (`254/306`) | 0.5196 | 0.7418 | 0.5974 | 0.5196 | 0.6032 |
| **`48`** | 79.2 | **0.9052** (`277/306`) | **0.8268** (`253/306`) | 0.5163 | 0.7157 | 0.5915 | 0.5163 | 0.5985 |
| **`100`** | 165.6 | **0.9248** (`283/306`) | **0.8105** (`248/306`) | 0.5196 | 0.7255 | 0.5952 | 0.5196 | 0.6003 |

## 2. Paired Document Gains & Losses (Exact Question IDs)

| Comparison | Pool Gained | Pool Lost | **RRF `top-24` Gained (reached reranker!)** | **RRF `top-24` Lost (pushed out!)** | `dedup1 Hit@8` Gained / Lost |
|---|---|---|---|---|---|
| `48_vs_24` | `+15` | `-0` | **`+2`** ['TRAIN_Q083', 'TRAIN_Q469'] | **`-3`** ['TRAIN_Q331', 'TRAIN_Q373', 'TRAIN_Q473'] | `+1` / `-9` |
| `100_vs_24` | `+21` | `-0` | **`+8`** ['TRAIN_Q083', 'TRAIN_Q085', 'TRAIN_Q209', 'TRAIN_Q351', 'TRAIN_Q411', 'TRAIN_Q450', 'TRAIN_Q469', 'TRAIN_Q579'] | **`-14`** ['DEV_Q145', 'DEV_Q221', 'DEV_Q261', 'TRAIN_Q234', 'TRAIN_Q247', 'TRAIN_Q272', 'TRAIN_Q305', 'TRAIN_Q306'] | `+4` / `-9` |
| `100_vs_48` | `+6` | `-0` | **`+6`** ['TRAIN_Q085', 'TRAIN_Q209', 'TRAIN_Q351', 'TRAIN_Q411', 'TRAIN_Q450', 'TRAIN_Q579'] | **`-11`** ['DEV_Q145', 'DEV_Q221', 'DEV_Q261', 'TRAIN_Q234', 'TRAIN_Q247', 'TRAIN_Q272', 'TRAIN_Q305', 'TRAIN_Q306'] | `+3` / `-0` |

## 3. Do Additional Pool Documents Actually Reach the Reranker (`RRF top-24`)?

| Comparison | New Docs Entering Pool (`pool_gained`) | **Entered RRF `top-24`!** | Stayed Outside `top-24` (lost to cutoff!) | Conversion Rate |
|---|---:|---:|---:|---:|
| `48_vs_24` | 15 | **2** | 13 | **`13.3%`** |
| `100_vs_24` | 21 | **8** | 13 | **`38.1%`** |

## 4. Exact Effect on the 5 `dev60` Pure `rrf48` Misses

| Question | Gold Doc | Pool Hit (`24`/`48`/`100`) | RRF Rank (`24`/`48`/`100`) | Reaches `top-24`? |
|---|---|---|---|---|
| `DEV_Q067` | `swg21615427.txt` | `False`/`False`/`False` | `miss` / `miss` / `miss` | `False` / `False` |
| `TRAIN_Q033` | `swg21591076.txt` | `False`/`False`/`False` | `miss` / `miss` / `miss` | `False` / `False` |
| `TRAIN_Q121` | `swg21514810.txt` | `False`/`True`/`True` | `miss` / `42` / `48` | `False` / `False` |
| `TRAIN_Q352` | `swg21425772.txt` | `False`/`False`/`False` | `miss` / `miss` / `miss` | `False` / `False` |
| `TRAIN_Q478` | `swg21634612.txt` | `False`/`False`/`False` | `miss` / `miss` / `miss` | `False` / `False` |
