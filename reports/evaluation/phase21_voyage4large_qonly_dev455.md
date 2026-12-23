# Phase 21: `voyage-4-large` Query-Only Shared-Space Test (`dev455`, `n=306` Answerable)

- **Collection (unchanged `voyage-4-nano` `1024d` docs):** `techqa_wholedoc_v3_1024d`
- **Baseline reproduction vs Phase 18:** `{'r24_match': True, 'h8_match': True, 'mrr8_match': True}`
- **Voyage API usage:** `10` batch calls, **`25805` tokens reported**, `0` cache hits, `VOYAGE_API_KEY` redacted.
- **Guardrails:** zero validation tuning, zero `held_out` access, zero reindexing, zero production changes.

## 1. Paired Metrics (`n=306` Answerable, Same Existing Nano Doc Vectors + Same BM25)

| Metric | `voyage-4-nano` (query) | `voyage-4-large` (query) | Delta (`large − nano`) |
|---|---:|---:|---:|
| Dense `Recall@8` | 0.7092 (`217/306`) | 0.7549 (`231/306`) | `+14` (`+0.0457`) |
| **Dense `Recall@24`** | 0.8105 (`248/306`) | **0.8464** (`259/306`) | **`+11` (`+0.0359`)** |
| Dense `Recall@48` | 0.8627 (`264/306`) | 0.8758 (`268/306`) | `+4` (`+0.0131`) |
| Dense `Recall@100` | 0.8889 (`272/306`) | 0.9020 (`276/306`) | `+4` (`+0.0131`) |
| Mean gold cosine (`hits in top-100`) | 0.6897 | 0.6615 | `-0.0282` |
| **RRF `Recall@24` (reranker entry)** | **0.8301** (`254/306`) | **0.8595** (`263/306`) | **`+9` (`+0.0294`)** |
| `rrf48` Pool Recall (`≤48`) | 0.8562 (`262/306`) | 0.8889 (`272/306`) | `+10` (`+0.0327`) |
| `Hit@1` (`dedup1`) | 0.5196 | 0.5261 | `+0.0065` |
| **`Hit@8` (`dedup1`)** | **0.7418** | **0.7516** | **`+0.0098`** |
| **`MRR@8` (`dedup1`)** | **0.5974** | **0.6010** | **`+0.0036`** |

## 2. Paired Gains & Losses (`voyage-4-large` vs `voyage-4-nano`)
- **Dense `Recall@24`:** `+15` ['DEV_Q013', 'DEV_Q132', 'DEV_Q253', 'DEV_Q258', 'TRAIN_Q048', 'TRAIN_Q083', 'TRAIN_Q085', 'TRAIN_Q209', 'TRAIN_Q283', 'TRAIN_Q291', 'TRAIN_Q333', 'TRAIN_Q366', 'TRAIN_Q411', 'TRAIN_Q465', 'TRAIN_Q469'] | `-4` ['TRAIN_Q042', 'TRAIN_Q125', 'TRAIN_Q260', 'TRAIN_Q402']
- **RRF `Recall@24`:** `+11` ['DEV_Q013', 'DEV_Q149', 'TRAIN_Q017', 'TRAIN_Q083', 'TRAIN_Q085', 'TRAIN_Q209', 'TRAIN_Q291', 'TRAIN_Q366', 'TRAIN_Q450', 'TRAIN_Q465', 'TRAIN_Q469'] | `-2` ['DEV_Q210', 'TRAIN_Q402']
- **`rrf48` Pool:** `+10` ['DEV_Q013', 'DEV_Q132', 'TRAIN_Q085', 'TRAIN_Q283', 'TRAIN_Q291', 'TRAIN_Q333', 'TRAIN_Q366', 'TRAIN_Q411', 'TRAIN_Q465', 'TRAIN_Q469'] | `-0` []
- **`Hit@8` (`dedup1`):** `+9` ['TRAIN_Q015', 'TRAIN_Q048', 'TRAIN_Q083', 'TRAIN_Q154', 'TRAIN_Q209', 'TRAIN_Q319', 'TRAIN_Q372', 'TRAIN_Q373', 'TRAIN_Q433'] | `-6` ['DEV_Q210', 'TRAIN_Q042', 'TRAIN_Q097', 'TRAIN_Q260', 'TRAIN_Q339', 'TRAIN_Q402']

## 3. Five `dev60` Pure `rrf48` Retrieval Failure Cases

| Question | Gold Doc | Dense Rank (`nano -> large`) | RRF-24 (`nano -> large`) | `rrf48` Pool (`nano -> large`) |
|---|---|---|---|---|
| `DEV_Q067` | `swg21615427.txt` | `>100` -> `>100` | `miss` -> `miss` | `miss` -> `miss` |
| `TRAIN_Q033` | `swg21591076.txt` | `>100` -> `>100` | `miss` -> `miss` | `miss` -> `miss` |
| `TRAIN_Q121` | `swg21514810.txt` | `>100` -> `>100` | `miss` -> `miss` | `miss` -> `miss` |
| `TRAIN_Q352` | `swg21425772.txt` | `>100` -> `65` | `miss` -> `miss` | `miss` -> `miss` |
| `TRAIN_Q478` | `swg21634612.txt` | `>100` -> `83` | `miss` -> `miss` | `miss` -> `miss` |
