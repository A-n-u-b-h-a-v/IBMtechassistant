# V2 Phase 1: Local Embedding Feasibility (`BGE-small 384d` vs `Voyage 4 Nano 1024d/2048d`)

- Generated: `2026-12-13T19:06:56Z` | Paid cost: `$0.00`
- Sample: `1,000` chunks (`500` TechQA, `250` watsonx, `250` Redbooks) + `50` dev queries
- Verification: dims 1024/2048=`True/True`, L2 norm=`1.0`, repro max diff=`0.0`, single-prefix idempotent=`True`, silent truncation blocked=`True`
- Token counts: BGE max=`450` (mean `226.5`); Voyage `prompt_eval_count` (n=100) max=`571` (mean `250.0`) vs `num_ctx=2048`

## Full 1,000-Chunk Benchmark (Best Batch Size per Model)

| Model | Batch | Dim | Throughput (chunks/s) | Wall (s) | Query p50/p95 (ms) | Peak RSS (MiB) | Projected watsonx / Redbooks / TechQA (min) |
|---|---:|---:|---:|---:|---:|---:|---|
| `bge_small_384d` | 1 | 384 | 18.24 | 54.811 | 8.77 / 29.85 | 938.29 | 5.45 / 5.83 / 132.64 |
| `voyage_4_nano_1024d` | 8 | 1024 | 16.97 | 58.944 | 28.2 / 49.32 | 938.29 | 5.86 / 6.27 / 142.56 |
| `voyage_4_nano_2048d` | 8 | 2048 | 17.11 | 58.441 | 30.86 / 50.38 | 938.29 | 5.81 / 6.22 / 141.4 |

## Batch Size Sweep (200 Chunks)

| Model | Batch 1 (c/s) | Batch 4 (c/s) | Batch 8 (c/s) | Batch 16 (c/s) |
|---|---:|---:|---:|---:|
| `bge_small_384d` | 19.19 | 9.1 | 7.05 | 6.46 |
| `voyage_4_nano_1024d` | 13.87 | 13.55 | 14.49 | 14.4 |
| `voyage_4_nano_2048d` | 16.99 | 17.36 | 18.87 | 17.4 |
