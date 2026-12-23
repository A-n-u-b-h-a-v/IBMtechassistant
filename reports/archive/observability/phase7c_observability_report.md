# Phase 7C Lightweight Observability & Output-Token Audit

- Generated: `2026-12-14T17:54:28Z` | Langfuse Status: `active_hosted` | Paid Cost: `$0.00` | `held_out`: locked
- Canonical JSONL: `.cache/traces/techassist_traces.jsonl` | Configured `max_tokens`: `1024` (`sensenova-6.8-flash-lite`)

## 1. Output-Token Consumption & Truncation Audit (`n=288` Saved Responses)

- Provider-reported `completion_tokens` are separated from `estimated_visible_tokens_bge_tok`; `implied_hidden_reasoning_tokens` is an **estimate** (not confirmed provider telemetry). Historical `finish_reason` values not recorded in prior caches are marked `unknown` (`v0_naive`: 72/72 `unknown`, `v1_baseline`: 72/72 `unknown`, `v1_2_fixed`: 72/72 `unknown`, `v2_candidate`: 72/72 `unknown`; provider error and retry accounting preserved).

| Condition | n | Mean Provider Comp Tok | Median Provider Comp Tok | Max Provider Comp Tok | >=1020 Tok | Mean Est. Visible Tok | Mean Est. Implied Hidden Reasoning Tok | Mean Visible Words |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `v0_naive` | 72 | 849.4 | 502.0 | 3566 | 19 | 176.2 | 675.0 | 107.2 |
| `v1_baseline` | 72 | 913.4 | 565.0 | 5414 | 21 | 197.2 | 716.1 | 116.9 |
| `v1_2_fixed` | 72 | 988.7 | 656.5 | 3077 | 25 | 188.7 | 800.2 | 112.4 |
| `v2_candidate` | 72 | 1016.7 | 836.5 | 3375 | 29 | 194.8 | 821.9 | 119.7 |

## 2. Live 2-Question Reasoning-Token & Finish-Reason Probe

- `DEV_Q077`: status=`ok`, finish_reason=`stop`, reasoning_tokens_field=`None`, completion_tokens=`2849`, est_visible_tokens=`126`, visible_words=`102`
- `DEV_Q206`: status=`ok`, finish_reason=`stop`, reasoning_tokens_field=`None`, completion_tokens=`617`, est_visible_tokens=`175`, visible_words=`119`

## 3. Hosted Langfuse Trace & Score Verification (`8/8` Tested Traces — Not Universal Production Coverage)

| Condition | Question | Trace ID | Remote Obs | Remote Scores | Correctness | CtxRel |
|---|---|---|---:|---:|---:|---:|
| `v1_2_fixed` | `DEV_Q077` | `9f0f362839f2...` | 6 (True) | 6 (True) | 0.5143 | 0.733 |
| `v1_2_fixed` | `DEV_Q206` | `bac6c1d1ceb5...` | 6 (True) | 6 (True) | 0.8154 | 0.6166 |
| `v1_2_fixed` | `train_4` | `bd06b9802a73...` | 6 (True) | 6 (True) | 0.9523 | 0.9746 |
| `v1_2_fixed` | `DEV_Q069` | `fdb4e304cff8...` | 6 (True) | 6 (True) | 0.1457 | 0.7679 |
| `v2_candidate` | `DEV_Q077` | `af832b2c5ac4...` | 6 (True) | 6 (True) | 0.4734 | 0.6383 |
| `v2_candidate` | `DEV_Q206` | `9ecfcf4c2c3f...` | 6 (True) | 6 (True) | 0.4189 | 0.5124 |
| `v2_candidate` | `train_4` | `33c22f6124e8...` | 6 (True) | 6 (True) | 0.5296 | 0.4264 |
| `v2_candidate` | `DEV_Q069` | `2d68100dd9b8...` | 6 (True) | 6 (True) | 0.1745 | 0.9392 |
