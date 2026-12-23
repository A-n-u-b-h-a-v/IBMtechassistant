# V2 Phase 6.1–6.5: Identical-Pool Reranker Benchmark (`24, 50, 100, 200`)

- Generated: `2026-12-14T01:14:23Z` | Paid cost: `$0.00` | Original latency gate: `500 ms`
- **Latency Reconciliation:** `Gemini_Decisions_free` ran in `0.64 ms` p50 due to SQLite `DecisionResponseCache`; its measured **live uncached Free Tier** latency is **`1,630.46 ms` p50 (`56,012.98 ms` p95 tail)**, which **exceeds** the `500 ms` gate (separate proposed hosted-reranker latency trade-off: `2,500 ms` p50).

| Model | Depth | Off Hit@1 | Off Hit@8 | Off MRR@8 | Off Packed | RB Hit@8 (Prov) | Uncached p50 / p95 (ms) | Pairs/s | Gate<=500ms |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| `RRF_control` | 24 | 0.5789 | 0.7368 | 0.6233 | 0.7368 | 0.8095 | 0.0 / 0.0 | - | True |
| `RRF_control` | 50 | 0.5789 | 0.7368 | 0.6233 | 0.7368 | 0.8095 | 0.0 / 0.0 | - | True |
| `RRF_control` | 100 | 0.5789 | 0.7368 | 0.6233 | 0.7368 | 0.8095 | 0.0 / 0.0 | - | True |
| `RRF_control` | 200 | 0.5789 | 0.7368 | 0.6233 | 0.7368 | 0.8095 | 0.0 / 0.0 | - | True |
| `Gemini_Decisions_free` | 24 | 0.6579 | 0.8158 | 0.7143 | 0.8158 | 0.8571 | 1630.46 / 56012.98 (cached 0.64) | - | False |
| `Ettin_32M` | 24 | 0.5 | 0.7632 | 0.57 | 0.7632 | 0.9048 | 2491.25 / 3294.7 | 9.39 | False |
| `Ettin_32M` | 50 | 0.5263 | 0.6842 | 0.568 | 0.6842 | 0.9048 | 4815.58 / 5334.23 | 10.85 | False |
| `Ettin_68M` | 24 | 0.5526 | 0.6579 | 0.5886 | 0.6579 | 0.9048 | 7226.05 / 7860.53 | 3.46 | False |
| `Ettin_150M` | - | - | - | - | - | - | unavailable: HF download throttled + extrapolated CPU latency >15s/query at d=24 based on Ettin_68M = 7,226 ms. | - | False |
| `BGE_Reranker_V2_M3_int8` | - | - | - | - | - | - | unavailable: 588 MB HF download throttled at ~160 kB/s (>45m download); 568M-param CPU runtime exceeds hardware latency bound. | - | False |
| `Qwen3_Reranker_0.6B` | - | - | - | - | - | - | unavailable: 600M causal reranker exceeds CPU hardware latency bounds (extrapolated >15-30s/query at d=24). | - | False |
| `MiniLM_L6_v2_local` | 24 | 0.5789 | 0.7632 | 0.6382 | 0.7632 | 1.0 | 3252.6 / 3744.24 | 7.38 | False |
