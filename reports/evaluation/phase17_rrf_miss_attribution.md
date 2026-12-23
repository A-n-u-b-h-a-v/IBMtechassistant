# Phase 17: RRF-48 Candidate-Pool Retrieval Failure Attribution (`techqa_wholedoc_v3_1024d`)

> **Scope:** Full TechQA `dev455` (`306` answerable) + `10` spotlight `not_in_rrf48` misses from `dev60 + val60`. **0 LLM calls**, **0 prompt engineering**, **\$0.00**, **0 `held_out` access**.

## 1. Recall@K Curve on Full TechQA `dev455` (`n=306` Answerable, Doc-Level)

| Depth `K` | Dense-Only (`voyage-4-nano`) | BM25-Only (`TechnicalBM25`) | RRF(`prefetch=K`, pool=`min(2K)`) |
|---:|---:|---:|---:|
| `8` | 0.7092 | 0.6699 | — |
| `24` | 0.8105 | 0.7484 | 0.8562 |
| `48` | 0.8627 | 0.7941 | 0.9052 |
| `100` | 0.8889 | 0.8464 | 0.9248 |
| `200` | 0.9183 | 0.8856 | 0.9477 |
| `500` | 0.9673 | 0.9248 | 0.9804 |

- **Baseline `rrf48` (`prefetch=24`, pool≤48) hits:** `262/306` (`0.8562`) | **Misses:** **`44`** (`swg1*` misses: `2/10`)
- **Pool-overlap stats (`prefetch=24`):** mean unique pool `40.0`

## 2. Failure Attribution Across All `dev455` `rrf48` Misses (`n=44`)

| Cause Bucket | Count | Share |
|---|---:|---:|
| `both_top25_100` | 11 | 25.0% |
| `dense_top101_500_bm25_gt500` | 9 | 20.5% |
| `both_top101_500` | 8 | 18.2% |
| `dense_top25_100_bm25_weak` | 6 | 13.6% |
| `deep_miss_both_gt500` | 6 | 13.6% |
| `bm25_top25_100_dense_weak` | 4 | 9.1% |

### Feature Comparison: `rrf48` Hits vs `rrf48` Misses (`dev455`)

| Feature | `rrf48` Hits (`n=262`) | `rrf48` Misses (`n=44`) |
|---|---:|---:|
| Mean / Median query chars | 346.8 / 284.0 | 380.6 / 354.5 |
| Has duplicated title | 17.2% | 25.0% |
| Has raw log/stack lines | 1.5% | 2.3% |
| Mean query token overlap in gold doc | 0.572 | 0.305 |
| Multi-part gold doc (`>1` chunk) | 15.7% | 15.9% |
| Mean gold cosine score vs Rank-1 gap | 0.6941 (gap `0.0184`) | 0.5807 (gap `0.1314`) |

## 3. Spotlight: The 10 Pure `not_in_rrf48` Misses (`dev60 + val60`)

| Split | Question | Gold Doc | Parts | Dense Rank (cos / gap) | BM25 Rank | Cause Bucket | Q chars | DupTitle | Log? | TechIDs in Gold | Tok Overlap |
|---|---|---|---:|---|---:|---|---:|:---:|:---:|---|---:|
| `dev60` | `DEV_Q067` | `swg21615427.txt` | 1 | `204` (`0.5406` / `0.2327`) | `>500` | `dense_top101_500_bm25_gt500` | 1729 | no | yes | `0/2` | 0.070 |
| `dev60` | `TRAIN_Q033` | `swg21591076.txt` | 1 | `398` (`0.3728` / `0.2517`) | `181` | `both_top101_500` | 94 | yes | no | `0/0` | 0.400 |
| `dev60` | `TRAIN_Q121` | `swg21514810.txt` | 1 | `>500` (`None` / `None`) | `27` | `bm25_top25_100_dense_weak` | 493 | no | no | `2/4` | 0.051 |
| `dev60` | `TRAIN_Q352` | `swg21425772.txt` | 1 | `257` (`0.4531` / `0.1778`) | `>500` | `dense_top101_500_bm25_gt500` | 195 | yes | no | `0/0` | 0.250 |
| `dev60` | `TRAIN_Q478` | `swg21634612.txt` | 1 | `167` (`0.3999` / `0.1663`) | `215` | `both_top101_500` | 329 | no | no | `0/0` | 0.174 |
| `val60` | `DEV_Q000` | `swg24042191.txt` | 12 | `215` (`0.6172` / `0.0747`) | `119` | `both_top101_500` | 306 | no | no | `1/4` | 0.500 |
| `val60` | `TRAIN_Q082` | `swg21902778.txt` | 1 | `>500` (`None` / `None`) | `45` | `bm25_top25_100_dense_weak` | 179 | no | no | `0/1` | 0.600 |
| `val60` | `TRAIN_Q141` | `swg21244384.txt` | 1 | `81` (`0.6147` / `0.0877`) | `89` | `both_top25_100` | 208 | no | no | `0/0` | 0.353 |
| `val60` | `TRAIN_Q368` | `swg21318303.txt` | 1 | `61` (`0.6306` / `0.1348`) | `193` | `dense_top25_100_bm25_weak` | 725 | no | no | `0/0` | 0.282 |
| `val60` | `TRAIN_Q543` | `swg21681093.txt` | 1 | `128` (`0.5755` / `0.1593`) | `>500` | `dense_top101_500_bm25_gt500` | 927 | no | yes | `0/3` | 0.114 |

### Missing Query Technical IDs / Tokens on the 10 Spotlight Misses
- **`DEV_Q067`** (`swg21615427.txt`, dense=`204`, bm25=`>500`): missing_tech=`['CWLND0004W', 'WSVR0605W']` | missing_toks=`['0000001f', '00000022', '193', '545', '566', '611', '654582', '662']`
- **`TRAIN_Q033`** (`swg21591076.txt`, dense=`398`, bm25=`181`): missing_tech=`[]` | missing_toks=`['changing', 'fail', 'reports']`
- **`TRAIN_Q121`** (`swg21514810.txt`, dense=`>500`, bm25=`27`): missing_tech=`['-fo-memory', '-of-memory']` | missing_toks=`['2016-04-11t03', '3.9', '31869t', '386', 'action', 'amount', 'application', 'bit']`
- **`TRAIN_Q352`** (`swg21425772.txt`, dense=`257`, bm25=`>500`): missing_tech=`[]` | missing_toks=`['application', 'create', 'delimeter', 'file', 'flat', 'hex05']`
- **`TRAIN_Q478`** (`swg21634612.txt`, dense=`167`, bm25=`215`): missing_tech=`[]` | missing_toks=`['adapter', 'classloaders', 'define', 'designed', 'giving', 'lib', 'libraries', 'mode']`
- **`DEV_Q000`** (`swg24042191.txt`, dense=`215`, bm25=`119`): missing_tech=`['3.1.0.3', '3.1.2.1', '8.1']` | missing_toks=`['1.8', '3.1.0.3', '3.1.2.1', '8.1', 'dash', 'displayed', 'fp7', 'later']`
- **`TRAIN_Q082`** (`swg21902778.txt`, dense=`>500`, bm25=`45`): missing_tech=`['5.3.0.6']` | missing_toks=`['5.3.0.6', 'replicate', 'repository', 'way']`
- **`TRAIN_Q141`** (`swg21244384.txt`, dense=`81`, bm25=`89`): missing_tech=`[]` | missing_toks=`['downgrade', 'issues', 'know', 'like', 'lower', 'major', 'method', 'prevent']`
- **`TRAIN_Q368`** (`swg21318303.txt`, dense=`61`, bm25=`193`): missing_tech=`[]` | missing_toks=`['2085', 'agent', 'alerts', 'causing', 'event', 'found', 'generates', 'infrared360']`
- **`TRAIN_Q543`** (`swg21681093.txt`, dense=`128`, bm25=`>500`): missing_tech=`['0x80090030', '11.1', '15.51.35.731323']` | missing_toks=`['000', '0x80090030', '11.1', '112', '2016-09-12-15.51.35.731323', '22991', '540', '70366596624816']`
