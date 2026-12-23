# Phase 20: Targeted Semantic Query Rewriting (`dev60`, Retrieval-Only Screen)

> **Precondition verified:** Phase 8C `Q2_llm_rewrite` ran on the old `145k` collection (`n=48`) and sent the rewritten query to **both** dense and BM25. Phase 20 tests the **untested split-channel setup**: **concise `sensenova-6.8-flash-lite` rewrite for `voyage-4-nano` dense ONLY + original query unchanged for BM25**.

- **Collection:** `techqa_wholedoc_v3_1024d` | **`prefetch=24`**, **`RRF k=60`**, **reranker cutoff = `24`**
- **Zero-cost embedding check:** `PASS — local Ollama voyage-4-nano:latest ($0.00)` | **Paid cost:** **`$0.00`**
- **Scope:** `40` answerable `dev60` questions (unanswerables skipped in retrieval-only screen; `0` validation tuning, `0` `held_out`, `0` HyDE/multi-query, `0` production edits)
- **Rewrite errors / fallbacks:** `0` | **Mean identifier preservation:** `1.0000`
- **Gate:** **`≥ +2` net additional answerable hits at `Recall@24`** without material early-ranking regression (`Hit@1`, `Hit@8`, `MRR@8`).
- **Decision:** **`DO_NOT_PROMOTE_OR_EXPAND`**

## 1. Paired Metrics (`n=40` Answerable, `dev60`)

| Metric | Control (orig dense + orig BM25) | Treatment (rewrite dense + orig BM25) | Delta (`trt − ctrl`) |
|---|---:|---:|---:|
| Dense `Recall@24` | 0.8250 (`33/40`) | 0.8000 (`32/40`) | `-1` (`-0.0250`) |
| BM25 `Recall@24` (unchanged) | 0.7250 (`29/40`) | 0.7250 (`29/40`) | `+0` |
| **RRF `Recall@24` (reranker entry)** | **0.8000** (`32/40`) | **0.7750** (`31/40`) | **`-1` (`-0.0250`)** |
| `rrf48` Pool Recall (`≤48`) | 0.8750 (`35/40`) | 0.8500 (`34/40`) | `-1` (`-0.0250`) |
| `Hit@1` (`dedup1`) | 0.4750 | 0.5000 | `+0.0250` |
| **`Hit@8` (`dedup1`)** | **0.7000** | **0.6750** | **`-0.0250`** |
| **`MRR@8` (`dedup1`)** | **0.5573** | **0.5813** | **`+0.0240`** |

## 2. Recovered Misses & New Regressions
- **`Recall@24` recovered (`+0`):** `[]`
- **`Recall@24` regressed (`-1`):** `['TRAIN_Q328']`
- **`Hit@8` recovered (`+0`):** `[]`
- **`Hit@8` regressed (`-1`):** `['DEV_Q209']`
- **`rrf48` pool recovered / regressed:** `+0` `[]` / `-1` `['TRAIN_Q328']`

## 3. Five `dev60` Pure `rrf48` Retrieval Failure Cases

| Question | Gold Doc | Dense Rank (`ctrl -> trt`) | RRF-24 (`ctrl -> trt`) | Rewritten Query |
|---|---|---|---|---|
| `DEV_Q067` | `swg21615427.txt` | `>24` -> `>24` | `miss` -> `miss` | BPM AppTarget startup hang: CWLND0004W waiting for group replication lock, WSVR0605W thread server.startup hung in GroupCore.getAllGroups -The java |
| `TRAIN_Q033` | `swg21591076.txt` | `>24` -> `>24` | `miss` -> `miss` | Scheduled reports fail after changing password |
| `TRAIN_Q121` | `swg21514810.txt` | `>24` -> `>24` | `miss` -> `miss` | How to resolve ncp_poller Out-of-memory error F-RIV-002-014 in ITNM 3.9 FP4+IF1? The error indicates 32-bit application memory limit exceeded. -fo-memory -04-11T03 |
| `TRAIN_Q352` | `swg21425772.txt` | `>24` -> `>24` | `miss` -> `miss` | How to create an application with the WebSphere Adapter for Flat File using Hex05 delimiter? |
| `TRAIN_Q478` | `swg21634612.txt` | `>24` -> `>24` | `miss` -> `miss` | How to define shared libraries for ODM ruleApps on WAS traditional without giving up isolated mode of XU resource adapter, and is it by design that isolating XU prevents resource adapter from seeing shared lib classes from other classloaders? |

## 4. All Changed Rows (`dense_r24`, `r24`, `Hit@8`, or rank changed)

| Question | Dense (`c->t`) | RRF-24 (`c->t`) | `Hit@8` (`c->t`) | Rewrite Error? | Rewrite Preview |
|---|---|---|---|---:|---|
| `DEV_Q088` | `8` -> `1` | `2` -> `2` | `1` -> `1` | `ok` | CQWEB cannot retrieve repository dropdown list options on RedHat Linux with Oracle database, CQ 7.1.2, LRKS 8. |
| `DEV_Q141` | `1` -> `1` | `11` -> `9` | `0` -> `0` | `ok` | Why does OCR in an APT application combine multiple detail lines into a single line in the .TXT file, and how  |
| `DEV_Q149` | `18` -> `15` | `miss` -> `miss` | `0` -> `0` | `ok` | Why do SSH connections fail after upgrade to v7.5.2 and above when same configuration works on v7.2? |
| `DEV_Q209` | `20` -> `>24` | `8` -> `10` | `1` -> `0` | `ok` | How to change maximum string length for properties in FileNet ACCE when the option is missing from the More ta |
| `DEV_Q258` | `>24` -> `21` | `6` -> `4` | `1` -> `1` | `ok` | What does the ITCAM WAS Application_Health_Status.Application_Status value "Unknown" mean and why does it occu |
| `DEV_Q291` | `2` -> `1` | `1` -> `1` | `1` -> `1` | `ok` | Is Java 8 supported for BPM? WebSphere Application Server Java 6 support ending April 2018, considering Java 7 |
| `TRAIN_Q017` | `19` -> `21` | `miss` -> `miss` | `0` -> `0` | `ok` | Portal Server WPS 6.1.0.6 supported Oracle versions, specifically Oracle 12c support and which Oracle 11g vers |
| `TRAIN_Q042` | `20` -> `10` | `1` -> `1` | `1` -> `1` | `ok` | Non-admin users cannot access webDAV filestore, portal logs show DBAccessException: User id can not be null at |
| `TRAIN_Q064` | `12` -> `5` | `1` -> `1` | `1` -> `1` | `ok` | Is RHEL 5.8 and 5.11 with Liberty 8.5.5.11 and Java 8.0 supported? |
| `TRAIN_Q199` | `14` -> `23` | `miss` -> `miss` | `0` -> `0` | `ok` | How to start BPM 8.5.0.1 Process Center DMgr/Node/WASND as Windows service on Windows 2008 R2? Logout stops se |
| `TRAIN_Q328` | `9` -> `>24` | `17` -> `miss` | `0` -> `0` | `ok` | RulesMgrSvr cluster second member view statistics fails no statistics or error messages shown first node works |
| `TRAIN_Q357` | `8` -> `11` | `2` -> `2` | `1` -> `1` | `ok` | DataPower support for SHA-256 cryptographic hash function |
| `TRAIN_Q448` | `2` -> `2` | `3` -> `2` | `1` -> `1` | `ok` | ASE 9035 XML export: Does it support same scan results XML as ASD legacy File > Export > Scan Results as XML? |
| `TRAIN_Q473` | `>24` -> `>24` | `24` -> `23` | `0` -> `0` | `ok` | Summarization and pruning fail with SQL Error Code -4220 on AIX_LPAR table; what is the fix? |
| `TRAIN_Q554` | `3` -> `2` | `3` -> `2` | `1` -> `1` | `ok` | DB2 9.5 tablespaces non-reclaimable storage conversion without reloading tables |
| `TRAIN_Q562` | `13` -> `9` | `23` -> `20` | `0` -> `0` | `ok` | What is the newest supported Oracle version for Portal Server v6.1.0.6, specifically which Oracle 11g version  |
| `TRAIN_Q576` | `1` -> `1` | `3` -> `1` | `1` -> `1` | `ok` | JD Edwards Adapter support in IBM BPM 8.5.6: what is the most current JD Edwards version supported? 8.5.5 |
