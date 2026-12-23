# Phase 24A: Voyage 4 Large Tier 1 Throughput Benchmark (`1,000` Chunks)

- **Model / Config:** `voyage-4-large`, `input_type="document"`, `output_dimension=1024`, standard `/v1/embeddings` (**NOT** Batch API).
- **Cache key:** `voyage-4-large::dim=1024::api::document` in `.cache/embeddings/embeddings_cache.sqlite` (`readback_verified=True`).
- **Safety cap:** `1,500,000` tokens (peak `committed+pending=576,260`).
- **Guardrails:** zero Qdrant modifications, zero `held_out` access, zero secret exposure, **stopped before full reindex**.

## 1. Tier 1 Verification Probe
- `4` concurrent 1-chunk requests: **`4/4` HTTP 200**, **`0/4` HTTP 429**, wall **`1680.54 ms`** (`exceeded_old_3rpm_cap=True`).
- **Rate-limit headers present:** `False` | **Remaining quota REST API:** `False` (check Voyage dashboard `Usage / Free Usage` tab manually).

## 2. Benchmark Throughput & Reliability (`700` TechQA + `150` watsonx + `150` Redbooks)

| Metric | Value |
|---|---:|
| Chunks embedded (`skipped cache/dup`) | **`1000`** (`0`) |
| Batches (`max_workers=6`) | `23/23` |
| Wall time (s) | **`8.41`** |
| **Actual TPM** | **`3,962,499`** |
| **Chunks / second** | **`118.96`** |
| **Tokens / second** | **`66,041.6`** |
| Latency p50 / p95 / mean / max (ms) | `2051.28` / `2655.45` / `2070.63` / `2935.97` |
| Voyage tokens (bench / incl. probe) | `555,157` / `555,669` |
| `Voyage / BGE` token ratio (overall) | **`0.9931×`** |
| `429` hits / Retries / Errors | `0` / `0` / `0` |
| L2 norm range | `[1.0, 1.0]` |
| Expected cost (within `200M` free) | **`$0.00`** *(hypothetical if unfree: `$0.0667`)* |

## 3. Exact Token Requirements Across All `56,511` Chunks

| Corpus | Collection | Chunks | Unique Hashes | Exact BGE Tokens | Measured Ratio | Projected Voyage Tokens | Hypothetical Cost (if unfree) |
|---|---|---:|---:|---:|---:|---:|---:|
| `techqa` | `techqa_wholedoc_v3_1024d` | `44,160` | `44,143` | `31,279,281` | **`1.0011×`** | **`31,312,200`** | `$3.76` |
| `watsonx` | `techassist_v2_cand__ibm_watsonx_docs_qa_corpus__v2_0__voyage1024` | `5,968` | `5,961` | `931,594` | **`0.9248×`** | **`861,544`** | `$0.10` |
| `redbooks` | `techassist_v2_cand__ibm_redbooks_pdfs__v2_0__voyage1024` | `6,383` | `6,273` | `1,767,375` | **`0.9372×`** | **`1,656,378`** | `$0.20` |
| **Total** | `3` collections | **`56,511`** | — | **`33,978,250`** | — | **`33,830,122`** (**`16.92%`** of `200M`) | `$4.06` |

## 4. Estimated Full-Corpus Indexing Time (`56,511` Chunks)
- **Remaining tokens after Phase 24A cache:** **`33,274,965`**
- **At measured TPM (`3,962,499`):** **`8.54` min**
- **At conservative `2.5M TPM`:** **`13.53` min**
- **At Tier 1 `3.0M TPM` ceiling:** **`11.28` min**
- **Expected cost (within `200M` free):** **`$0.00`**
