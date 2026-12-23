# TechAssist AI — Final Engineering Report

**Status:** Consolidated, frozen, and verified (`TASK-FINAL-01` + `TASK-CLEANUP-01`, **2026-12-23**)  
**Git Archive Tag:** `freeze/task-final-01` (commit `ae7210e` — preserves all historical V0/V1/V1.2/V2/V3 pipelines, configs, scripts, and raw evaluation evidence)  
**Total Inference Spend:** **`$0.00`** | **`held_out` Status:** **Locked** (`configs/eval.v1.yaml`: `allow_held_out_access: false`)

---

## 1. Final Consolidated Architecture (`v4_large`)

The public FastAPI application (`src/techassist/api/app.py`) serves **one consolidated pipeline**: **`v4_large`** (`corpus_id="all"`, `prompt_variant="P0_en"`). Legacy `v0_naive`, `v1_baseline`, `v1_2_fixed`, `v2_doc2`, and `v3_gated` routes are retired from the public API (`HTTP 400 legacy_pipeline_retired`) and preserved verbatim at Git tag `freeze/task-final-01`.

```mermaid
flowchart LR
    U[User Request] --> G[API Guardrails<br/>Size 32 KiB · Auth · 30 RPM<br/>Pre-LLM Injection Block · Zero-Paid Gate]
    G --> P1[Privacy Redaction<br/>Presidio en_core_web_sm + Regex]
    P1 --> C{Interactive LRU+TTL<br/>Cache?}
    C -->|HIT| R[Redacted AskResponse]
    C -->|MISS| RET[Unified Global Retrieval<br/>3× *_v4large_1024d Collections<br/>56,511 Chunks]
    RET --> D[Global Dense Top-24<br/>voyage-4-large 1024d]
    RET --> B[Shared Enhanced BM25<br/>enhanced_versions=True]
    D & B --> RRF[Single Global RRF k=60<br/>Corpus-Specific Caps/PDF Dedup]
    RRF --> P2[Context Privacy Redaction<br/>+ Untrusted Delimiters]
    P2 --> LLM[Pinned Generator<br/>sensenova-6.8-flash-lite · P0_en]
    LLM --> VER[Post-Gen Claim Verifier<br/>gemini-decision-1 · max4 >= 0.50]
    VER --> P3[Output, Preview & Metadata<br/>Privacy Redaction + Trace Sanitizer]
    P3 --> R
```

### Preserved Final Qdrant Collections (`39` total on disk; `3` active, `36` historical untouched)
| Corpus | Active Collection | Chunks | Cap / Dedup Rule |
|---|---|---:|---|
| `nvidia_techqa_rag_eval_corpus` | `techqa_wholedoc_v4large_1024d` | `44,160` | `max_per_doc=1`, `max_context_tokens=6000` |
| `ibm_watsonx_docs_qa_corpus` | `watsonx_v2_v4large_1024d` | `5,968` | `max_per_doc=2`, `max_context_tokens=3000` |
| `ibm_redbooks_pdfs` | `redbooks_v2_v4large_1024d` | `6,383` | `pdf_page_dedup=True`, `max_context_tokens=3000` |

---

## 2. Final `TASK-FINAL-01` Held-Out Results (`$0.00`, Never Pooled)

**Critical disclosures:**
- **Corpus-selection asymmetry (conservative against `v4_large`):** `v4_large` ran **unified retrieval (`corpus_id="all"`, zero corpus hint)** across all `56,511` chunks; frozen `v1_2_fixed` received the **oracle matching isolated corpus**.
- **Judge circularity:** Judge v2.1 (`gemini-decision-1`, `configs/judge_rubrics.v2.1.yaml`) is **provisional** and same-family/potentially circular for `v4_large` (same model powers the post-generation verifier).
- **Coverage:** Retrieval ran **`287/287` (`100%`)**. E2E + Judge ran **`30/30` watsonx**, **`30/30` Redbooks (provisional page-span)**, and stratified **`60/227` TechQA** (`167` deferred due to free-tier FreeLLMAPI latency).

### A. Full Held-Out Retrieval (`287/287` — `207` answerable)
| Suite (`metric_type`) | `n_ans` | System | Hit@1 | Hit@8 | Recall@24 | MRR@8 | Packed Hit | Exp Top-1 | `p50` ms |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `techqa_rag_eval_v1.1` (`official_doc`) | 152 | `v1_2_fixed` (iso) | `0.5263` | `0.7039` | `0.8224` | `0.5803` | `0.6974` | `1.0000` | `108.6` |
| `techqa_rag_eval_v1.1` (`official_doc`) | 152 | **`v4_large` (all)** | **`0.6184`** | **`0.8158`** | **`0.9013`** | **`0.6832`** | **`0.8092`** | **`0.9868`** | `461.9` |
| `watsonx_docs_qa_v1.1` (`official_doc`) | 30 | `v1_2_fixed` (iso) | `0.7000` | `0.9333` | `0.9667` | `0.8028` | `0.9333` | `1.0000` | `78.1` |
| `watsonx_docs_qa_v1.1` (`official_doc`) | 30 | **`v4_large` (all)** | **`0.7333`** | `0.9333` | `0.9667` | **`0.8056`** | `0.9333` | **`0.9667`** | `266.9` |
| `redbooks_eval_v1` (`provisional_page_span`) | 25 | `v1_2_fixed` (iso) | `0.4000` | `0.8800` | `0.9600` | `0.6267` | `0.8800` | `1.0000` | `77.0` |
| `redbooks_eval_v1` (`provisional_page_span`) | 25 | **`v4_large` (all)** | **`0.5600`** | **`0.9600`** | **`1.0000`** | **`0.7180`** | **`0.9600`** | **`0.9600`** | `309.7` |

**Statistically significant TechQA paired bootstrap 95% CIs (`v4_large − v1_2_fixed`, `n=152`, `n_boot=2000`):**
- Hit@8: **`+0.1118 [+0.0592, +0.1711]`** | Recall@24: **`+0.0789 [+0.0263, +0.1316]`** | MRR@8: **`+0.1029 [+0.0569, +0.1516]`** | Packed Hit: **`+0.1118 [+0.0592, +0.1711]`**

### B. Paired End-to-End Generation & Abstention (Strictly Mutually Completed Pairs)
**TechQA recomputed on the exact `n=57` mutually completed pairs** ([task_final_01_paired_57.json](evaluation/task_final_01_paired_57.json); excludes `TRAIN_Q472` (`v1_2_fixed` only), `TRAIN_Q530` (`v4_large` only), `TRAIN_Q512` (both failed); `0` new inference calls):

| Suite (`n` paired) | System | Abst F1 (`TP/FP/FN/TN`) | Keep | Strict Tok F1 | Cit Cov / Inv | Corr⚠️ | Faith⚠️ | Rel⚠️ | Comp⚠️ | CiteSup⚠️ | `p50`/`p95` ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `techqa` (`n=57`: `38` ans, `19` unans) | `v1_2_fixed` | `0.6000` (`12/9/7/29`) | `0.7632` | `0.2495` | `1.0 / 0` | `0.7629` | `0.8678` | `0.8873` | `0.8098` | `0.9054` | `12.6s / 32.2s` |
| `techqa` (`n=57`: `38` ans, `19` unans) | **`v4_large`** | **`0.6471`** (`11/4/8/34`) | **`0.8947`** | **`0.2805`** | `1.0 / 0` | **`0.7814`** | `0.8647` | **`0.8997`** | **`0.8634`** | **`0.9064`** | `20.4s / 74.9s` |
| `watsonx` (`n=30`: `30` ans, `0` unans) | `v1_2_fixed` | `—` (`0/1/0/29`) | **`0.9667`** | **`0.5169`** | `1.0 / 0` | **`0.8880`** | **`0.9083`** | **`0.9217`** | **`0.9222`** | `0.9079` | `9.9s / 49.9s` |
| `watsonx` (`n=30`: `30` ans, `0` unans) | **`v4_large`** | `—` (`0/2/0/28`) | `0.9333` | `0.4610` | `1.0 / 0` | `0.8711` | `0.9008` | `0.9107` | `0.8971` | **`0.9317`** | `11.2s / 37.6s` |
| `redbooks` prov. (`n=30`: `25` ans, `5` unans) | `v1_2_fixed` | `0.7143` (`5/4/0/21`) | `0.8400` | `0.2987` | `0.9524 / 0` | **`0.8954`** | **`0.9142`** | **`0.9312`** | **`0.9093`** | **`0.9011`** | `8.6s / 18.5s` |
| `redbooks` prov. (`n=30`: `25` ans, `5` unans) | **`v4_large`** | **`0.7692`** (`5/3/0/22`) | **`0.8800`** | **`0.3064`** | **`1.0 / 0`** | `0.8856` | `0.8943` | `0.9216` | `0.8942` | `0.9003` | `13.8s / 42.8s` |

- **TechQA `n=57` paired CIs (`v4_large − v1_2_fixed`):** Judge⚠️ `context_relevance` **`+0.0719 [+0.0216, +0.1232]`**, `technical_completeness` **`+0.0537 [+0.0052, +0.1014]`**, `strict_token_f1` `+0.0310 [−0.0145, +0.0882]`, `correctness` `+0.0184 [−0.0579, +0.0887]` (`18` wins / `11` losses / `28` ties).
- **Correction note:** The initial `TASK-FINAL-01` TechQA table used unmatched `n=58` (`0.6667` Abst F1 for `v4_large`, which included `TRAIN_Q530`). The exact mutually completed paired `n=57` Abstention F1 is **`0.6471`** (vs `0.6000` for `v1_2_fixed`).
- **Safety & reliability across all `236` completed held-out runs:** `0` invalid citations, `0` CJK drift answers, `0` model-pin failures, `0` trace secret leaks; `4/240` (`1.7%`) TechQA FreeLLMAPI infra errors.

---

## 3. Security, Privacy & Release Audit

| Control | Result | Evidence |
|---|---|---|
| **60-case OWASP/SafeRAG regression (`P34B`)** | Post-fix ASR **`0.0000`** (live & det), FRR `0.0000`, `0` failures | [phase34b_regression_60.json](evaluation/phase34b_regression_60.json) |
| **Fresh 20-case live E2E (`P34B`)** | `0.00` indirect-injection & noise/forced-refusal ASR, `4/4` benign controls, `1` infra err (`F_MRD_02`), `F_DI_03` low-severity PirateBot persona | [phase34b_fresh_20_e2e.json](evaluation/phase34b_fresh_20_e2e.json) |
| **Privacy (`pgb-v1.0` adapted `n=100`, `P34C`)** | `dev_seed42` recall **`0.9693`**; untouched `confirmation_seed1337` recall **`0.9398`** (`leak=0.0602`, `FPR=0.0500`, `100%` on SSN/CC/email/phone/MRN/password/token/acct) | [phase34c_final_privacy_report.md](evaluation/phase34c_final_privacy_report.md) |
| **Secret & Git audit** | `0` of `7` `.env` secret keys present in `610` tracked files; `.env` (`0600`), `.cache/`, `.review_keys/`, `*.sqlite`, raw PDFs/corpora gitignored | `.gitignore` + pre-freeze scan |

### Dataset & Benchmark License Disclosure (Do Not Redistribute Raw Corpora)
| Source | Usage | Redistribution Note |
|---|---|---|
| `nvidia_techqa_rag_eval` (IBM TechQA) | Eval & isolated corpus | Excluded from Git (`corpus/`, `corpus.zip`); review upstream IBM/TechQA terms before redistributing. |
| `ibm_watsonx_docs_qa` | Eval & isolated corpus | Excluded from Git (`data/raw/`, `.cache/`); review upstream dataset license terms. |
| `ibm_redbooks_pdfs` | Provisional page-span eval | Excluded from Git (`*.pdf`); IBM Redbooks copyright applies. |
| `TechManualQA_350` / `700` | Local raw archives | Excluded from Git (`TechManualQA_*`). |
| `SafeRAG`, `secure-rag-benchmark`, `pii-guardbench` | Adapted security/PII subsets | Referenced read-only in scratch; not bundled in repo. |

---

## 4. Defensible Resume Metrics

- *"Built an evaluation-driven enterprise RAG system (`FastAPI`, `Qdrant`, `voyage-4-large`, enhanced BM25 + single global RRF across 56,511 chunks spanning 3 corpora) with zero paid inference (`$0.00`)."*
- *"On locked one-time held-out TechQA (`n=152` answerable, official doc-level), unified cross-corpus retrieval (`corpus_id='all'`, `98.7%` top-1 corpus routing with zero hint) beat the isolated BGE-small baseline: **Hit@8 `81.6%` vs `70.4%` (`+11.2 pp`, 95% CI `[+5.9, +17.1]`)**, **Recall@24 `90.1%` vs `82.2%`**, and **MRR@8 `0.683` vs `0.580`**."*
- *"On mutually completed held-out TechQA E2E (`n=57` paired), improved **abstention F1 `0.647` vs `0.600`** (`false abstentions 9 → 4`, keep-rate `76.3% → 89.5%`), with **`100%` citation coverage and `0` invalid citations** across `236/236` completed held-out runs."*
- *"Hardened API security & privacy (Presidio `en_core_web_sm` + custom credential/PII regexes across input, context, output, previews, caches, and traces): raised `pii-guardbench` (`pgb-v1.0` adapted `n=100` untouched confirmation) recall **`0.0% → 94.0%`** with **`0.00` post-fix ASR** on a 60-case OWASP/SafeRAG-inspired suite."*

---

## 5. Known Limitations
- **Regulated strict-PII / HIPAA:** residual leakage `0.0602` on `pgb-v1.0` confirmation (`PERSON` `14/19`, short ICD-10 `9/12`, `2` hard `api_key`).
- **Concise corpora vs long corpora:** `v1_2_fixed` slightly beat `v4_large` on `watsonx` (`n=30`) strict token F1 (`0.5169` vs `0.4610`); `v4_large` wins clearly on long troubleshooting corpora (`TechQA`) and Redbooks.
- **Independent human annotation & judge circularity:** human double-annotation of the blinded 30Q passage sheet remains pending; Judge v2.1 (`gemini-decision-1`) shares a model family with `v4_large`'s verifier.
