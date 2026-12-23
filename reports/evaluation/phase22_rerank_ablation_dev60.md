# Phase 22: Dedicated Reranker Ablation (`Gemini Decision 1` vs `Voyage rerank-3`, `dev60`)

- **Collection:** `techqa_wholedoc_v3_1024d` | **Same frozen Nano `top-24` RRF candidate pools (`prefetch=24`, `rrf_k=60`).**
- **Identical text parity:** `query = q.question`, 24 identical `_short_snippet(max_chars=520)` documents.
- **Unchanged downstream:** `dedup_ranked_chunks(max_per_doc=1, pdf_page_dedup=False, top_k=8)`, `assemble_context(max_context_tokens=6000, compact_headers=True)`.
- **Phase 14 `top-24` parity verified:** `True` | **Cost:** `$0.00` | **Stopped before generation.**

## 1. Headline Retrieval & Packing Metrics (`n=40` Answerable in `dev60`)

| Metric | `Gemini Decision 1` | `Voyage rerank-3` | Delta (`voyage − gemini`) |
|---|---:|---:|---:|
| `Hit@1` | 0.7250 (`29/40`) | **0.6000** (`24/40`) | **-0.1250** |
| `Hit@8` | 0.8000 (`32/40`) | **0.7500** (`30/40`) | **-0.0500** |
| `MRR@8` | 0.7385 | **0.6500** | **-0.0885** |
| Packed hit (`≤6000` tok) | 0.8000 (`32/40`) | **0.7500** (`30/40`) | **-0.0500** |
| Packed answer-section coverage | 0.5750 (`23/40`) | **0.5250** (`21/40`) | **-0.0500** |
| Mean packed docs / tokens (all 60) | 6.78 / 5094.4 | 7.08 / 4930.9 | +0.30 / -163.5 |

## 2. Paired Gains & Losses (`Voyage rerank-3` vs `Gemini Decision 1`)
- **`Hit@1` gained:** `[]` | **lost:** `['DEV_Q209', 'DEV_Q291', 'TRAIN_Q205', 'TRAIN_Q302', 'TRAIN_Q554']`
- **`Hit@8` gained:** `[]` | **lost:** `['DEV_Q209', 'TRAIN_Q042']`
- **Packed hit gained:** `[]` | **lost:** `['DEV_Q209', 'TRAIN_Q042']`
- **Answer section gained:** `[]` | **lost:** `['DEV_Q209', 'TRAIN_Q042']`
- **Mean top-8 doc overlap (`|∩|/8`):** `5.23`
- **Exact identical `top-8` doc order:** `0/60`

## 3. Operations, Latency, Tokens & Limits

| Metric | `Gemini Decision 1` (cached) | `Voyage rerank-3` |
|---|---:|---:|
| API calls (total) | 60 (cached) | 67 (57 live, 3 cached) |
| Sub-batched questions (`>9.2k` est tok) | 0 | 6 |
| `429` hits / Errors | 0 / 0 | 2 / 0 |
| Tokens (mean / min / max / total) | 6879.6 / 6222 / 8215 / 412,775 | 5929.7 / 3943 / 17269 / 355,781 |
| Latency p50 / p95 / max (ms) | 1197.93 / 1696.64 / 1899.84 | 1508.26 / 4657.81 / 15391.29 |

## 4. Per-Question Answerable Changes (Where Gold Rank, Hit, Packed, or Ans-Sec Changed)

| Question | Gold Doc | RRF-24 Rank | `G->V` Top-8 Rank | `G->V` Packed Rank | `G->V` Ans Sec | `G->V` `Hit@1` | Top-8 Overlap |
|---|---|---:|---:|---:|---:|---:|---:|
| `DEV_Q088` | `swg21320206.txt` | 2 | 8 -> 6 | 8 -> 6 | True -> True | 0 -> 0 | 5/8 |
| `DEV_Q209` | `swg21696083.txt` | 8 | 1 -> None | 1 -> None | True -> False | 1 -> 0 | 6/8 |
| `DEV_Q258` | `swg21653905.txt` | 6 | 4 -> 6 | 4 -> 6 | True -> True | 0 -> 0 | 5/8 |
| `DEV_Q291` | `swg21639640.txt` | 1 | 1 -> 2 | 1 -> 2 | True -> True | 1 -> 0 | 5/8 |
| `TRAIN_Q042` | `swg21664629.txt` | 1 | 6 -> None | 6 -> None | True -> False | 0 -> 0 | 5/8 |
| `TRAIN_Q205` | `swg22004607.txt` | 1 | 1 -> 2 | 1 -> 2 | True -> True | 1 -> 0 | 5/8 |
| `TRAIN_Q302` | `swg22013955.txt` | 1 | 1 -> 2 | 1 -> 2 | False -> False | 1 -> 0 | 5/8 |
| `TRAIN_Q554` | `swg21438047.txt` | 3 | 1 -> 6 | 1 -> 6 | True -> True | 1 -> 0 | 6/8 |
