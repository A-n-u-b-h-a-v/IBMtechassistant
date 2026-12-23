# Phase 24B: Isolated `voyage-4-large` Full Corpus Build (`56,511` Chunks)

- **Endpoint:** Standard synchronous `POST /v1/embeddings` (**NOT** Batch API). Single `VOYAGE_API_KEY` (redacted).
- **Model / params:** `voyage-4-large`, `input_type="document"`, `output_dimension=1024`, `Cosine`.
- **Hard token cap:** `40,000,000` (peak `committed+pending=33,049,403`).
- **Cost (within `200M` free allowance):** **`$0.00`** (`16.81%` estimated lifetime usage of `200M`).

## 1. Isolated Collections Created (All `36` Original Collections Untouched)

| Corpus | Source Collection (Read-Only) | New Collection | Points Verified | Bad Vectors | Upsert Time (s) |
|---|---|---|---:|---:|---:|
| `techqa` | `techqa_wholedoc_v3_1024d` | **`techqa_wholedoc_v4large_1024d`** | **`44,160`** | `0` | `45.9` |
| `watsonx` | `techassist_v2_cand__ibm_watsonx_docs_qa_corpus__v2_0__voyage1024` | **`watsonx_v2_v4large_1024d`** | **`5,968`** | `0` | `6.28` |
| `redbooks` | `techassist_v2_cand__ibm_redbooks_pdfs__v2_0__voyage1024` | **`redbooks_v2_v4large_1024d`** | **`6,383`** | `0` | `5.61` |
| **Total** | — | `3` new collections | **`56,511`** | **`0`** | — |

## 2. Token Accounting & Throughput
- **Global unique text hashes:** `56,376` (`1,000` reused from Phase 24A cache, `55,376` newly embedded across `709` batches).
- **New `voyage-4-large` tokens this run:** **`33,007,326`** (`0.9885×` vs BGE; **`16.50%`** of `200M`).
- **Estimated lifetime `voyage-4-large` tokens (incl. prior phases):** **`~33,624,326`** (**`16.81%`** of `200M`).
- **Embed wall time:** **`806.16 s`** (`13.44 min`) | **Sustained TPM:** **`2,456,620`**
- **`429` hits / Retries / Errors:** **`0` / `0` / `0`**
- **Total end-to-end wall time:** **`872.29 s`** (`14.54 min`)
- **Qdrant collections:** `36` original (all verified intact) → **`39`** total.
