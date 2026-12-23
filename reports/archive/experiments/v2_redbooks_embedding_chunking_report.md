# V2 Phase 3 & 4: Controlled Redbooks Embedding & Chunking Report

- Generated: `2026-12-13T19:53:53Z` | Status: `provisional_pending_human_review` | Cost: `$0.00`
- Frozen RRF: `client_rrf`, `k=60`, `prefetch=24`, `top_k=8`, `max_context_tokens=3000`, `compact_headers=True`
- Selected Voyage 4 Nano dimension (Arms 3 vs 4): **`2048d`**

## Primary & Ablation Arms (`redbooks_eval_v1` dev, n=33 answerable)

| Arm | Chunks | Vec MiB | Hit@1 | Hit@8 | MRR@8 | nDCG@8 | P@8 | Span Complete | Wrong Ver Top3 | p50 / p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `arm1_v12_bge384` | 6383 | 9.35 | 0.3636 | 0.8182 | 0.5326 | 0.5895 | 0.1326 | 0.7879 | 1.0 | 15.04 / 30.26 |
| `arm2_v2chunk_bge384` | 5910 | 8.66 | 0.4545 | 0.8485 | 0.6121 | 0.6465 | 0.1856 | 0.7273 | 1.0 | 7.54 / 10.84 |
| `arm3_v12_voyage1024` | 6383 | 24.93 | 0.5152 | 0.8788 | 0.6498 | 0.6777 | 0.1364 | 0.8182 | 0.6667 | 39.02 / 42.92 |
| `arm4_v12_voyage2048` | 6383 | 49.87 | 0.5455 | 0.8788 | 0.664 | 0.6892 | 0.1364 | 0.7879 | 0.6667 | 38.97 / 46.52 |
| `arm5_v2chunk_voyage2048` | 5910 | 46.17 | 0.5152 | 0.8788 | 0.6503 | 0.6733 | 0.1742 | 0.7273 | 0.7778 | 11.72 / 14.14 |
| `ablation_no_prefix_voyage2048` | 5476 | 42.78 | 0.303 | 0.9394 | 0.5381 | 0.6288 | 0.1591 | 0.7879 | 0.8889 | 14.9 / 22.64 |
| `ablation_parent_expand_voyage2048` | 5910 | 46.17 | 0.5152 | 0.8788 | 0.6503 | 0.6733 | 0.1742 | 0.5758 | 0.7778 | 14.3 / 20.8 |

## Evidence Survival Funnel

| Arm | Dense@24 | Sparse@24 | Union@24 | Fused@8 | Packed@3000 |
|---|---:|---:|---:|---:|---:|
| `arm1_v12_bge384` | 0.8485 | 0.9394 | 0.9394 | 0.8182 | 0.8182 |
| `arm2_v2chunk_bge384` | 0.8182 | 0.9697 | 0.9697 | 0.8485 | 0.8485 |
| `arm3_v12_voyage1024` | 0.9394 | 0.9394 | 0.9394 | 0.8788 | 0.8788 |
| `arm4_v12_voyage2048` | 0.9394 | 0.9394 | 0.9394 | 0.8788 | 0.8788 |
| `arm5_v2chunk_voyage2048` | 0.9091 | 0.9697 | 0.9697 | 0.8788 | 0.8485 |
| `ablation_no_prefix_voyage2048` | 1.0 | 0.9697 | 1.0 | 0.9394 | 0.9091 |
| `ablation_parent_expand_voyage2048` | 0.9091 | 0.9697 | 0.9697 | 0.8788 | 0.7273 |
