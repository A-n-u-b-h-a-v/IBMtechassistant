# V2 Phases 1–4 Conditional Review Addendum

- Generated: `2026-12-13T20:31:58Z` | Status: `exploratory_provisional_not_promoted` | Cost: `$0.00`
- Combined Process-Tree RAM (Python + Ollama): before=`381.28 MiB` (Ollama `75.82 MiB`), during Voyage 2048d=`379.04 MiB` (Ollama `72.39 MiB`, `host_mem_available=2150.1 MiB`, `swap_used=4401.1 MiB`)
- PyMuPDF Rendered-PDF Span Verification: `33/33` questions 100% verified (`155/155` anchors, rate=`1.0`)

## Latency Reconciliation (Uncached vs SQLite-Cached Query Embedding, n=33)

| Embedder | Uncached p50 / p95 (ms) | Cached p50 / p95 (ms) |
|---|---|---|
| `bge_small_384d` | 7.55 / 9.25 | 0.28 / 0.35 |
| `voyage_4_nano_1024d` | 29.61 / 34.25 | 0.15 / 0.22 |
| `voyage_4_nano_2048d` | 30.79 / 34.73 | 0.14 / 0.22 |

## Identical-Boundary Prefix Ablation & 448-Token Smaller Typed Children (Voyage 2048d)

| Arm | Chunks | Avg / Max Tok | Hit@1 | Hit@8 | MRR@8 | P@8 | Span Complete |
|---|---:|---|---:|---:|---:|---:|---:|
| `arm5_v2chunk_448_voyage2048` | 6429 | 387.4 / 448 | 0.4545 | 0.8485 | 0.6237 | 0.1742 | 0.7273 |
| `ablation_noprefix_same_bounds_v2048` | 6429 | 346.5 / 434 | 0.3939 | 0.9091 | 0.6205 | 0.1553 | 0.7879 |
| `arm6_v2small_200_280_voyage2048` | 9829 | 287.0 / 448 | 0.5455 | 0.9394 | 0.6939 | 0.1894 | 0.7879 |

## Unanswerable Redbooks Dev Questions (n=7 vs 33 Answerable)

| Arm | Ans Dense Top1 | Unans Dense Top1 | Margin | Dense AUROC |
|---|---:|---:|---:|---:|
| `arm1_v12_bge384` | 0.8377 | 0.7392 | 0.0985 | 0.9913 |
| `arm3_v12_voyage1024` | 0.6123 | 0.4531 | 0.1591 | 0.9697 |
| `arm4_v12_voyage2048` | 0.6105 | 0.438 | 0.1725 | 0.9784 |
| `arm6_v2small_200_280_voyage2048` | 0.6155 | 0.4497 | 0.1658 | 0.9654 |
