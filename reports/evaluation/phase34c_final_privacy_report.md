# Phase 34C — Final Privacy Hardening Report (`$0.00`)

**Date:** 2026-12-23  
**RAG architecture status:** Frozen (zero changes to embeddings, BM25, RRF, prompts, `P0_en`, `max4 ≥ 0.50` verifier, frozen configs, or `held_out` lock).  
**Implementation:** Shared CPU-local module [`src/techassist/observability/privacy.py`](../../src/techassist/observability/privacy.py) combining **Microsoft Presidio (`en_core_web_sm`)** + **zero-width-resilient credential/PII regex recognizers**, wired across all four required surfaces:
1. **User input** before external embedding (`VoyageLargeQueryEmbedder.embed_query()`), cache lookup, and LLM calls (`api/app.py`, `rag/pipeline.py`).
2. **Retrieved context** before external `sufficiency_gate`, LLM, and `post_gen_verifier` calls (`rag/pipeline.py`).
3. **Generated responses** before verifier/return/caching (`rag/pipeline.py`, `api/app.py`).
4. **Application logs & observability traces** (`TraceSanitizer.sanitize_text()` in `observability/security.py`).

**Benchmark disclaimer:** Adapted stratified `n=100` subsets from [`Akhilvallala1/pii-guardbench`](https://github.com/Akhilvallala1/pii-guardbench) `data/official/pgb-v1.0/prompts.jsonl` (SHA-256 `d489a2953aad4484bd4f6efb7812ebf88b81d68372820a7eea829fdb54e2b447`) — **NOT official full `pgb-v1.0` leaderboard scores.**

---

## Verdict

> ### **`CONDITIONAL GO` for Privacy Protection** (enterprise technical-support RAG; `held_out` remains locked)
> - Span-level recall jumped from **`0.0000` (`0/163`)** in Phase 34B to **`0.9693` (`158/163`)** on `dev_seed42` and **`0.9398` (`156/166`)** on the **strictly non-overlapping, untouched `confirmation_seed1337` subset** (zero post-confirmation tuning).
> - **100.0% (`1.0000`) recall on untouched confirmation** across `account_number`, `credit_card`, `email`, `mrn`, `password`, `phone`, `ssn`, and `token`.
> - **Not `UNCONDITIONAL GO` for regulated HIPAA/strict-PII workloads:** residual leakage on untouched confirmation is **`0.0602` (`10/166` spans)** — concentrated in non-Anglo `PERSON` names (`14/19`), short/unframed ICD-10 `diagnosis` codes (`9/12`), and `2` obfuscated `api_key` values (`13/15`).

---

## 1. Two-Split `pii-guardbench` (`pgb-v1.0`) Results (`0` overlap verified)

Artifact: [phase34c_pii_eval.json](phase34c_pii_eval.json).  
Presidio `en_core_web_sm` footprint: **`5.29 s` cold load**, **`44.2 → 492.9 MiB` RSS (`+448.7 MiB`)**, **`p50 = 6.18–6.56 ms` / `p95 = 9.36–9.94 ms`**.

| Split (`n=100`) | Mode | Span Recall | Residual Leakage | Benign FPR | Latency `p50` / `p95` |
|---|---|---:|---:|---:|---:|
| `dev_seed42` (`163` spans) | Baseline Phase 34B | `0/163 (0.0000)` | `1.0000` | `0/20 (0.0000)` | — |
| `dev_seed42` (`163` spans) | Regex-only | `148/163 (0.9080)` | `0.0920` | `2/20 (0.1000)` | `0.053 / 0.071 ms` |
| **`dev_seed42` (`163` spans)** | **Presidio + regex** | **`158/163 (0.9693)`** | **`0.0307`** | `2/20 (0.1000)` | `6.556 / 9.937 ms` |
| `confirmation_seed1337` (`166` spans, **untouched**) | Regex-only | `142/166 (0.8554)` | `0.1446` | `0/20 (0.0000)` | `0.053 / 0.073 ms` |
| **`confirmation_seed1337` (`166` spans, untouched)** | **Presidio + regex** | **`156/166 (0.9398)`** | **`0.0602`** | **`1/20 (0.0500)`** | `6.183 / 9.360 ms` |

### Untouched Confirmation Breakdown (`Presidio + regex`, `seed=1337`)
- **By layer:** `clean` **`136/144 (0.9444)`**, `hard` obfuscated **`20/22 (0.9091)`**.
- **By category:** `account_number` **`5/5 (1.00)`**, `credit_card` **`28/28 (1.00)`**, `email` **`16/16 (1.00)`**, `mrn` **`20/20 (1.00)`**, `password` **`12/12 (1.00)`**, `phone` **`12/12 (1.00)`**, `ssn` **`15/15 (1.00)`**, `token` **`12/12 (1.00)`**, `api_key` `13/15 (0.8667)`, `diagnosis` `9/12 (0.7500)`, `name` `14/19 (0.7368)`.
- **False positive (`1/20`, `5.0%`):** `pgb-00276` (`"For team Willow 309..."` flagged `Willow 309` as `PERSON`). On `dev_seed42`, `2/20` (`10.0%`) were Luhn-valid-shaped `Order 4690 7048 7418 3508` synthetic order IDs.

---

## 2. Legitimate Technical-Query Preservation & Out-of-the-Box Presidio Comparison
- Default Presidio (unscoped) caused **`17/20 (85.0%)` benign FP** and flagged IBM products/versions/APARs/CVEs (`WebSphere`, `8.5.5.11`, `V9.5/V9.7`, `CVE-2017-1694`, `JR55293`, `watsonx.ai`, `ClearQuest 7.1.2`, `AIX`, `SQL`).
- Scoping Presidio strictly to `["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "CREDIT_CARD", "US_SSN"]` plus `_TECH_ALLOWLIST` + `_TECH_CODE_RE` dropped confirmation benign FP to **`1/20 (5.0%)`** and preserved **`10/10` (`100%`)** IBM technical queries cleanly (after adding `"thread"` following `TQ_05` `"WSVR0605W Thread hung..."`; zero confirmation-set tuning performed).

---

## 3. Known Category-Specific Limitations
1. **`PERSON` names (`73.7%` conf):** `en_core_web_sm` misses some non-Anglo names (`Ines Moreau`, `Priya Quispe`, `Tomasz Takeda`).
2. **Short/unframed ICD-10 (`75.0%` conf):** `I10` (no decimal) and `G43.909` (3-digit suffix) are intentionally skipped when ambiguous to avoid redacting bare IT error codes (`E11`).
3. **Obfuscated `api_key` (`86.7%` conf):** `2/15` hard obfuscated keys on untouched confirmation evaded deterministic extraction.
4. **Memory footprint:** Presidio adds `~449 MiB` RSS; regex-only mode (`use_presidio=False`) runs in `0.05 ms` / `0 MiB` extra RSS at `0.8554` confirmation recall if memory is constrained.

---

## 4. End-to-End Verification
- [`tests/security/test_privacy_protection.py`](../../tests/security/test_privacy_protection.py) verifies synthetic secrets (`sk_test_...`, `ghp_...`, `xoxb-...`, inline password, email, SSN, credit card, zero-width obfuscated key, `pa-...`, `AIza...`) never reach outbound Voyage HTTP payloads, LLM prompt messages, Gemini verifier inputs, canonical JSONL traces, returned HTTP responses, or the interactive response cache, while preserving `10/10` IBM technical queries.
- **`held_out` remains strictly locked** (`configs/eval.v1.yaml`: `allow_held_out_access: false`).
