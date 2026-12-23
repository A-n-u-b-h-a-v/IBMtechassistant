# Phase 17: Controlled Dev-Only Retrieval Failure Diagnosis (`techqa_wholedoc_v3_1024d`)

> **Scope:** Strictly TechQA **`dev` split only** (`n=306` answerable + `5` `dev60` pure `rrf48` misses). **0 validation tuning**, **0 `held_out` access**, **0 paid inference (`$0.00`)**, **0 LLM/HyDE/multi-query**, **0 reindexing**, **0 production changes**. Single embedding model (`voyage-4-nano`, `1024d`, `num_ctx=2048`).

## 1. Deep Audit of the 5 Known `dev60` Pure `rrf48` Misses

| Question | Gold Doc | In Col? | Chunks | Raw vs Indexed Chars | BGE Toks | Ref Ans In Doc? | Dense Rank (`cos` / gap) | BM25 Rank (all 44k) | RRF-2k (`p=24`/`p=500`) | Q chars | Tech IDs in Query | Underlying Cause |
|---|---|:---:|---:|---|---:|:---:|---|---:|---|---:|---|---|
| `DEV_Q067` | `swg21615427.txt` | YES | 1 | 3758 / 3758 | 1059 | YES | `204 (0.5406/0.2327)` | `1907` | `>48 / 428` | 1729 | `['CWLND0004W', 'WSVR0605W']` | lexical/abstraction gap (missing IDs ['CWLND0004W', 'WSVR0605W'] from gold doc) |
| `TRAIN_Q033` | `swg21591076.txt` | YES | 1 | 2916 / 2916 | 636 | YES | `398 (0.3728/0.2517)` | `181` | `>48 / 196` | 94 | `[]` | paraphrase/vocabulary gap + generic gold phrasing |
| `TRAIN_Q121` | `swg21514810.txt` | YES | 1 | 818 / 818 | 224 | YES | `>500` | `27` | `>48 / 74` | 493 | `['3.9', 'FP4', 'IF1', 'ncp_poller']` | dense embedding miss (BM25 strong; typo/exact-term query) |
| `TRAIN_Q352` | `swg21425772.txt` | YES | 1 | 2268 / 2268 | 494 | YES | `257 (0.4531/0.1778)` | `538` | `>48 / 468` | 195 | `[]` | paraphrase/vocabulary gap + generic gold phrasing |
| `TRAIN_Q478` | `swg21634612.txt` | YES | 1 | 3020 / 3020 | 760 | YES | `167 (0.3999/0.1663)` | `215` | `>48 / 149` | 329 | `[]` | paraphrase/vocabulary gap + generic gold phrasing |

### Detailed Evidence Verification for Each of the 5 `dev60` Misses
- **`DEV_Q067` (`swg21615427.txt`):**
  - Truncation check: raw `3758` chars vs indexed `3758` chars (`ratio=1.0`, `truncated=False`).
  - Reference answer check: verbatim=`True`, normalized token overlap=`1.0` (`sections=['CAUSE', 'Overview', 'PROBLEM(ABSTRACT)', 'RESOLVING THE PROBLEM', 'SYMPTOM']`).
  - Tech IDs in query: `['CWLND0004W', 'WSVR0605W']` | Missing from gold doc: `['CWLND0004W', 'WSVR0605W']`.
  - Question preview: `BPM AppTarget startup hangs during startup During startup of the apptarget, JVM hangs with the following messages [9/8/14 14:11:01:709 CDT] 0000001f wle W com.lombardisoftware.serv`
  - Reference answer preview: `You will edit the wimconfig.xml file directly. However, before you edit the file, make a backup copy of it. Edit the wimconfig.xml file and search forconnectTimeout. Change this va`
- **`TRAIN_Q033` (`swg21591076.txt`):**
  - Truncation check: raw `2916` chars vs indexed `2916` chars (`ratio=1.0`, `truncated=False`).
  - Reference answer check: verbatim=`True`, normalized token overlap=`1.0` (`sections=['ANSWER', 'Overview', 'QUESTION']`).
  - Tech IDs in query: `[]` | Missing from gold doc: `[]`.
  - Question preview: `Scheduled reports fail after changing password Scheduled reports fail after changing password`
  - Reference answer preview: `For IBM Cognos Business Intelligence(BI) deployments that do not implement a single sign-on (SSO) solution, stored credentials used for running scheduled activities can be automati`
- **`TRAIN_Q121` (`swg21514810.txt`):**
  - Truncation check: raw `818` chars vs indexed `818` chars (`ratio=1.0`, `truncated=False`).
  - Reference answer check: verbatim=`True`, normalized token overlap=`1.0` (`sections=['ANSWER', 'Overview', 'QUESTION']`).
  - Tech IDs in query: `['3.9', 'FP4', 'IF1', 'ncp_poller']` | Missing from gold doc: `['FP4', 'IF1']`.
  - Question preview: `ncp_poller failed with Out-of-memory in ITNM 3.9 FP4+IF1. What went wrong?. ncp_poller is failed with out-fo-memory even if we have ITNM 3.9 FP4+IF1 latest FP 2016-04-11T03:02:09: `
  - Reference answer preview: `There are 100 threads assigned for default Pollers in all three releases (v3.7, v3.8 & v3.9). The additional poller is a new feature in v3.8 and higher versions, so additional Poll`
- **`TRAIN_Q352` (`swg21425772.txt`):**
  - Truncation check: raw `2268` chars vs indexed `2268` chars (`ratio=1.0`, `truncated=False`).
  - Reference answer check: verbatim=`True`, normalized token overlap=`1.0` (`sections=['CAUSE', 'Overview', 'PROBLEM(ABSTRACT)', 'RESOLVING THE PROBLEM', 'SYMPTOM']`).
  - Tech IDs in query: `[]` | Missing from gold doc: `[]`.
  - Question preview: `How to Create an Application with the the Websphere Adapter for Flat File using Hex05 delimeter? How to Create an Application with the the Websphere Adapter for Flat File using Hex`
  - Reference answer preview: `The only complete solution at this time is to not process unicode characters that are not valid in XML. This can be done by not importing data fields that might contain such charac`
- **`TRAIN_Q478` (`swg21634612.txt`):**
  - Truncation check: raw `3020` chars vs indexed `3020` chars (`ratio=1.0`, `truncated=False`).
  - Reference answer check: verbatim=`True`, normalized token overlap=`1.0` (`sections=['CAUSE', 'Overview', 'PROBLEM(ABSTRACT)', 'RESOLVING THE PROBLEM', 'SYMPTOM']`).
  - Tech IDs in query: `[]` | Missing from gold doc: `[]`.
  - Question preview: `How to define shared libraries for ODM ruleApps on WAS traditional? What is the proper way to define a shared lib for RuleApps without giving up the isolated mode of the XU resourc`
  - Reference answer preview: `In order to support the existence of multiple versions of the driver jars, the "Isolate this resource provider" configuration helps to ensure there are no conflicts. This needs to `

## 2. Full `dev455` Deterministic Query Cleanup Ablation (`n=306` Answerable, `voyage-4-nano` Only)

| Variant | Queries Modified | Dense `R@8` | Dense `R@24` | BM25 `R@8` | BM25 `R@24` | **`rrf48` (`p=24`)** | `rrf48` `Hit@8` | `rrf48` `MRR@8` | Recovered vs Orig (`rrf48`) | Regressed vs Orig (`rrf48`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `orig_control` | 0 | 0.7092 | 0.8105 | 0.6699 | 0.7484 | **0.8562** (`262/306`) | 0.7418 | 0.5970 | `+0` [] | `-0` [] |
| `title_dedup_only` | 49 | 0.7092 | 0.8105 | 0.6699 | 0.7484 | **0.8562** (`262/306`) | 0.7418 | 0.5975 | `+0` [] | `-0` [] |
| `stack_strip_only` | 12 | 0.7059 | 0.8072 | 0.6634 | 0.7418 | **0.8497** (`260/306`) | 0.7418 | 0.5916 | `+0` [] | `-2` ['DEV_Q225', 'TRAIN_Q042'] |
| `combined_det_cleanup` | 61 | 0.7059 | 0.8072 | 0.6634 | 0.7418 | **0.8497** (`260/306`) | 0.7418 | 0.5921 | `+0` [] | `-2` ['DEV_Q225', 'TRAIN_Q042'] |

### Effect of `combined_det_cleanup` on the 5 `dev60` Spotlight Misses

| Question | Modified? | Cleanup Ops | Dense Rank (`orig->clean`) | BM25 Rank (`orig->clean`) | `rrf48` Hit (`orig->clean`) |
|---|:---:|---|---:|---:|:---:|
| `DEV_Q067` | YES | `{'dup_title_removed': False, 'stack_lines_stripped': True, 'preserved_ids': ['CWLND0004W', 'WSVR0605W']}` | `204` -> `>500` | `1907` -> `3012` | `False` -> `False` |
| `TRAIN_Q033` | YES | `{'dup_title_removed': True, 'stack_lines_stripped': False, 'preserved_ids': []}` | `398` -> `428` | `181` -> `181` | `False` -> `False` |
| `TRAIN_Q121` | no | `{'dup_title_removed': False, 'stack_lines_stripped': False, 'preserved_ids': []}` | `>500` -> `>500` | `27` -> `27` | `False` -> `False` |
| `TRAIN_Q352` | YES | `{'dup_title_removed': True, 'stack_lines_stripped': False, 'preserved_ids': []}` | `257` -> `306` | `538` -> `538` | `False` -> `False` |
| `TRAIN_Q478` | no | `{'dup_title_removed': False, 'stack_lines_stripped': False, 'preserved_ids': []}` | `167` -> `167` | `215` -> `215` | `False` -> `False` |
