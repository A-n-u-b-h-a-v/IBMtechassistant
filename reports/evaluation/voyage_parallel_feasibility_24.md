# Voyage `voyage-4-large` Parallel Embedding Feasibility Test (24 Chunks)

- **Account:** Single authorized `VOYAGE_API_KEY` (zero key rotation, zero multi-account bypass).
- **Config:** `voyage-4-large`, `input_type="document"`, `output_dimension=1024`, limits `3 RPM / 9500 TPM`.
- **Sample:** `24` stratified chunks from `techqa_wholedoc_v3_1024d` (`min=237`, `mean=701.1`, `max=1461`, `sum=16,827` BGE tok; `6` batches × `4` chunks).
- **Guardrails:** `$0.00`, zero Qdrant modifications, zero `held_out` access, zero secret exposure.

## 1. Sequential vs Parallel (`max_workers=3`, Shared Org Rate Limiter)

| Metric | Sequential | Parallel (`3` workers) |
|---|---:|---:|
| Wall time (s) | 125.11 | **125.7** |
| Throughput (chunks/s) | 0.1918 | **0.1909** |
| Throughput (tokens/s) | 130.07 | **129.47** |
| Effective TPM | 7,804.4 | **7,767.9** |
| API latency p50 / mean / max (ms) | 1865.38 / 1664.08 / 1944.99 | 1197.76 / 1303.5 / 1674.85 |
| Sum of API latencies (ms) | 9984.47 | 7820.98 |
| Voyage tokens (`total_tokens`) | 16,274 | 16,274 |
| `Voyage / BGE` token ratio | 0.9671 | 0.9671 |
| `429` hits / Errors | 0 / 0 | 0 / 0 |
| Valid vectors (`dim=1024`, finite, `0` zero) | True | True |
| L2 norm range | `[1.0, 1.0]` | `[1.0, 1.0]` |

**Sequential vs Parallel Cosine Parity:** min=`1.0`, mean=`1.0`, max=`1.0`.

## 2. Updated Full-Corpus Projection (`44,160` Chunks, `31,279,281` BGE Tokens)

- **Measured `Voyage / BGE` ratio (24 stratified chunks):** **`0.9671×`**
- **Projected total `voyage-4-large` tokens:** **`30,250,192`** (**`15.13%`** of `200M` free tokens)
- **Theoretical minimum at `10K TPM`:** **`50.4 hours`**
- **At measured sequential effective TPM (`7,804.4`):** **`64.6 hours`**
- **At measured parallel effective TPM (`7,767.9`):** **`64.9 hours`**
