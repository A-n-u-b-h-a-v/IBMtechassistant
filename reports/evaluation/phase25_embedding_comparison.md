# Phase 25: Controlled 4-Arm Embedding Comparison (`dev`, Per-Corpus — Never Pooled)

- **Mode:** `live_queries_completed` | **Voyage API ops:** `{'api_calls': 2, 'tokens_reported': 977, 'fetched_unique': 60}`
- **Identical:** chunk text, metadata, BM25, `RRF(k=60, prefetch=24)`, corpus-specific dedup (`techqa`: `max_per_doc=1`; `watsonx`: `max_per_doc=2`; `redbooks`: `max_per_doc=2, pdf_page_dedup=True`, page-span intersection, **provisional**).
- **Guardrails:** zero paid inference, zero validation tuning, zero `held_out` access, zero production changes. Stopped before downstream generation.

## TECHQA (`n=306` answerable, `document`)
- Collections: Nano=`techqa_wholedoc_v3_1024d` | Large=`techqa_wholedoc_v4large_1024d` | Dedup: `max_per_doc=1`, `pdf_page_dedup=False`

| Arm (`doc + query`) | Dense `R@8` | Dense `R@24` | **RRF `R@24`** | `Hit@1` | `Hit@8` | `MRR@8` |
|---|---:|---:|---:|---:|---:|---:|
| `nano_doc__nano_q` | 0.7092 (`217`) | 0.8105 (`248`) | **0.8301** (`254`) | 0.5196 (`159`) | 0.7418 (`227`) | 0.5974 |
| `nano_doc__large_q` | 0.7549 (`231`) | 0.8464 (`259`) | **0.8595** (`263`) | 0.5261 (`161`) | 0.7516 (`230`) | 0.6010 |
| `large_doc__nano_q` | 0.7222 (`221`) | 0.8268 (`253`) | **0.8301** (`254`) | 0.5229 (`160`) | 0.7484 (`229`) | 0.5955 |
| `large_doc__large_q` | 0.7745 (`237`) | 0.8725 (`267`) | **0.8693** (`266`) | 0.5490 (`168`) | 0.7810 (`239`) | 0.6254 |

**Paired vs `nano_doc__nano_q`:**
- `nano_doc__large_q`: Dense R@24 `+15/-4` (net `+11`), RRF R@24 `+11/-2` (net `+9`), Hit@8 `+9/-6` (net `+3`)
- `large_doc__nano_q`: Dense R@24 `+10/-5` (net `+5`), RRF R@24 `+5/-5` (net `+0`), Hit@8 `+5/-3` (net `+2`)
- `large_doc__large_q`: Dense R@24 `+21/-2` (net `+19`), RRF R@24 `+16/-4` (net `+12`), Hit@8 `+16/-4` (net `+12`)

### Previously Diagnosed `5` `dev60` Retrieval Failure Cases (Ranks: `dense / rrf24 / top8`)

| Question | `nano+nano` | `nano+large` | `large+nano` | `large+large` |
|---|---|---|---|---|
| `DEV_Q067` | `>24 / miss / miss` | `>24 / miss / miss` | `>24 / miss / miss` | `>24 / miss / miss` |
| `TRAIN_Q033` | `>24 / miss / miss` | `>24 / miss / miss` | `>24 / miss / miss` | `>24 / miss / miss` |
| `TRAIN_Q121` | `>24 / miss / miss` | `>24 / miss / miss` | `>24 / miss / miss` | `>24 / miss / miss` |
| `TRAIN_Q352` | `>24 / miss / miss` | `>24 / miss / miss` | `>24 / miss / miss` | `>24 / miss / miss` |
| `TRAIN_Q478` | `>24 / miss / miss` | `>24 / miss / miss` | `>24 / miss / miss` | `>24 / miss / miss` |

## WATSONX (`n=27` answerable, `document`)
- Collections: Nano=`techassist_v2_cand__ibm_watsonx_docs_qa_corpus__v2_0__voyage1024` | Large=`watsonx_v2_v4large_1024d` | Dedup: `max_per_doc=2`, `pdf_page_dedup=False`

| Arm (`doc + query`) | Dense `R@8` | Dense `R@24` | **RRF `R@24`** | `Hit@1` | `Hit@8` | `MRR@8` |
|---|---:|---:|---:|---:|---:|---:|
| `nano_doc__nano_q` | 0.9630 (`26`) | 1.0000 (`27`) | **0.9630** (`26`) | 0.6296 (`17`) | 0.9259 (`25`) | 0.7432 |
| `nano_doc__large_q` | 0.9630 (`26`) | 1.0000 (`27`) | **1.0000** (`27`) | 0.7037 (`19`) | 0.9630 (`26`) | 0.7852 |
| `large_doc__nano_q` | 0.9630 (`26`) | 1.0000 (`27`) | **0.9630** (`26`) | 0.6667 (`18`) | 0.9259 (`25`) | 0.7790 |
| `large_doc__large_q` | 0.9630 (`26`) | 1.0000 (`27`) | **1.0000** (`27`) | 0.7037 (`19`) | 0.9630 (`26`) | 0.7898 |

**Paired vs `nano_doc__nano_q`:**
- `nano_doc__large_q`: Dense R@24 `+0/-0` (net `+0`), RRF R@24 `+1/-0` (net `+1`), Hit@8 `+1/-0` (net `+1`)
- `large_doc__nano_q`: Dense R@24 `+0/-0` (net `+0`), RRF R@24 `+0/-0` (net `+0`), Hit@8 `+0/-0` (net `+0`)
- `large_doc__large_q`: Dense R@24 `+0/-0` (net `+0`), RRF R@24 `+1/-0` (net `+1`), Hit@8 `+1/-0` (net `+1`)

## REDBOOKS (`n=33` answerable, `page_span_intersection`) *(PROVISIONAL — page-level)*
- Collections: Nano=`techassist_v2_cand__ibm_redbooks_pdfs__v2_0__voyage1024` | Large=`redbooks_v2_v4large_1024d` | Dedup: `max_per_doc=2`, `pdf_page_dedup=True`

| Arm (`doc + query`) | Dense `R@8` | Dense `R@24` | **RRF `R@24`** | `Hit@1` | `Hit@8` | `MRR@8` |
|---|---:|---:|---:|---:|---:|---:|
| `nano_doc__nano_q` | 0.8788 (`29`) | 0.9394 (`31`) | **0.9394** (`31`) | 0.4848 (`16`) | 0.9091 (`30`) | 0.6415 |
| `nano_doc__large_q` | 0.8788 (`29`) | 0.9697 (`32`) | **0.9697** (`32`) | 0.4848 (`16`) | 0.9394 (`31`) | 0.6523 |
| `large_doc__nano_q` | 0.8485 (`28`) | 0.9394 (`31`) | **0.9394** (`31`) | 0.4848 (`16`) | 0.9091 (`30`) | 0.6396 |
| `large_doc__large_q` | 0.8788 (`29`) | 0.9697 (`32`) | **0.9697** (`32`) | 0.4545 (`15`) | 0.8788 (`29`) | 0.6348 |

**Paired vs `nano_doc__nano_q`:**
- `nano_doc__large_q`: Dense R@24 `+1/-0` (net `+1`), RRF R@24 `+1/-0` (net `+1`), Hit@8 `+1/-0` (net `+1`)
- `large_doc__nano_q`: Dense R@24 `+0/-0` (net `+0`), RRF R@24 `+0/-0` (net `+0`), Hit@8 `+0/-0` (net `+0`)
- `large_doc__large_q`: Dense R@24 `+1/-0` (net `+1`), RRF R@24 `+1/-0` (net `+1`), Hit@8 `+1/-2` (net `-1`)

