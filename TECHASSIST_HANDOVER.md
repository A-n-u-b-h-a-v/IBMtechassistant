# TechAssist AI — Comprehensive Technical Handover

**Prepared:** 2026-12-21  
**Mode:** Read-only inspection and documentation (no code/config modifications, no new inference, no reindexing, zero `held_out` access, zero secrets included).  
**Primary Purpose:** Enable an independent AI reviewer with zero prior conversation context to understand TechAssist AI's verified state, evaluation results, known limitations, rejected experiments, governance gates, and next recommended steps.

> **Executive Summary:**  
> - **Locked serving default:** `v1_2_fixed + P0_en` (`grounded_qa_v1_en`) — `24.5 ms` median TechQA retrieval, `~265 MiB` RSS, zero external rerank/gate dependencies, `$0.00` spend.  
> - **Opt-in high-precision mode:** `v3_gated` (`pipeline_id="v3_gated"`) — shares `v2_doc2`'s frozen 145,159-point Voyage 1024d Qdrant collection and in-memory BM25/`doc_id` map (`+0.0 MiB` extra RAM), adding `gemini-decision-1` top-24 reranking, TechQA Rank 1–2 `sibling_budget` expansion, and a binary `sufficiency_gate` (`τ = 0.35`, calibrated on TechQA `dev60`).  
> - **V2 promotion status:** **NOT ready for promotion.** Despite beating V1.2 on full-dev official `Hit@8` (`0.7357` vs `0.6858`), V2 underperformed on Phase 9A shared-path official `n=48` correctness (`0.7046` vs `0.7177`, 95% CI `[−0.0543, +0.0309]`) and abstention F1 (`0.2857` vs `0.3158`), while imposing `47.6–53.1 s` cold start, `+2.0 GiB` RSS, and `~35×` slower retrieval.  
> - **Phase 12 whole-doc experimental candidate:** `techqa_wholedoc_v3_1024d` (44,160 chunks, NOT wired into `api/`) eliminated `overview_or_symptom_only` hits (`0.0%` vs `24.5%` on V2 `dev455`) and reached `Hit@8 = 0.875` / gate `F1 = 0.7111` on TechQA `val60`, but has **not** yet been judged end-to-end (`0` LLM/judge calls).  
> - **Held-out split (`n=287`):** **Strictly locked and never accessed.** Awaits completed independent two-human review sign-off and explicit one-time final evaluation authorization.  
> - **Offline verification (run 2026-12-21):** `uv run pytest -q -m 'not live_inference and not live_llm'` → **`220 passed, 1 deselected, 8 warnings in 78.15s`**; `uv run ruff check src tests` → **`All checks passed!`**.

---

## 1. Project Overview

### 1.1 Original Objective, Current Objective, and Final Acceptance Criteria
- **Original objective (`SPEC.md`):** Build TechAssist AI as a complete, evaluation-driven RAG engineering project on IBM technical documentation and QA benchmarks—not merely a naive RAG app with a harness—progressing from a reproducible naive control (`V0`) to an advanced RAG architecture whose design emerges strictly from controlled, measured experiments (`INVARIANT-c4cc7e6d`, `INVARIANT-c0b9210d`).
- **Current objective:**
  1. Serve and maintain the locked fast default (`v1_2_fixed + P0_en`, `grounded_qa_v1_en`).
  2. Keep `v3_gated` (`τ = 0.35`) wired as an opt-in high-precision mode while evaluating whether the Phase 12 whole-document TechQA index (`techqa_wholedoc_v3_1024d`) warrants end-to-end generation testing.
  3. Complete independent two-human reconciliation of the blinded 30Q passage-sufficiency packet (`reports/evaluation/dev_passage_blind_packet_30.md`) and 60-case judge calibration (`configs/benchmarks/judge_calibration_dev_60.v2.1.json`).
  4. Authorize and execute the one-time `held_out` benchmark (`TASK-FINAL-01`) only after human review sign-off and configuration freeze.
- **Final acceptance criteria (`SPEC.md` AC-1 through AC-7):**
  - **AC-1 / AC-2:** `SPEC.md` and `.genesis/PLAN.md` approved by human (Plan approved `2026-12-14T22:36:41.614Z`).
  - **AC-3:** Datasets acquired, validated, and versioned with provenance (licenses, checksums, overlap/duplicate/malformed checks) and strict benchmark isolation.
  - **AC-4:** Reproducible naive RAG baseline evaluated under closed-book, oracle-context, and RAG conditions reporting actual measured performance with no artificial ceiling.
  - **AC-5:** Frozen evaluation methodology and scoring rubrics reporting component-level retrieval/parsing/chunking metrics and annotation-gated end-to-end metrics, plus latency, tokens, memory, index size, and cost; infrastructure failures separated from answer-quality failures.
  - **AC-6:** End-to-end observability, failure taxonomy, controlled comparative experiments with regression analysis, and automated regression gates.
  - **AC-7:** Completed project delivers reproducible baseline, experimentally justified advanced RAG system, validated datasets, reproducible harness, observability, failure analysis, ablation study, final one-time held-out benchmark, and technical engineering case study.

### 1.2 Functional and Non-Functional Requirements
- **Functional (`FR-1` to `FR-16`, `SPEC.md`):**
  - Multi-format dataset acquisition/validation/versioning (`FR-1`) and PDF/TXT/HTML/Markdown ingestion (`FR-2`) with layout-aware parsing, evidence preservation, and audit-gated selective OCR (`FR-3`).
  - Configurable chunking (`FR-4`), local embedding and Qdrant indexing (`FR-5`), reproducible naive RAG (`FR-6`), and grounded answers with verifiable `[S#]` citations (`FR-7`).
  - Frozen dev/validation/held-out splits with stable evidence IDs (`FR-8`), independent retrieval/generation eval + closed-book/oracle/RAG diagnostics (`FR-9`), end-to-end observability (`FR-10`), and failure taxonomy (`FR-11`).
  - Controlled single-variable experiments preserving negative results (`FR-12`), evidence-emergent architecture (`FR-13`), performance/scalability profiling (`FR-14`), automated regression gates (`FR-15`), and final held-out eval + ablation + case study (`FR-16`).
- **Non-Functional (`NFR-1` to `NFR-6`, `SPEC.md`):**
  - **Cost discipline (`NFR-1`, `C-4`):** Free and local resources only; zero paid API usage without explicit human approval.
  - **Evaluation integrity (`NFR-2`, `INVARIANT-c0b9210d`):** Verifiable model pinning, fixed params, zero silent cross-model fallback, rate-limit-aware execution, full telemetry.
  - **Reproducibility (`NFR-3`):** Every number regenerable from pinned config, dataset version, and eval version; methodology frozen per version.
  - **Offline Ollama (`NFR-4`):** Candidate capability gated by hardware feasibility (confirmed operational for `voyage-4-nano:latest`).
  - **Benchmark isolation (`NFR-5`) & data integrity (`NFR-6`):** Questions and reference answers never enter knowledge indexes; datasets are versioned and never edited silently.

### 1.3 Budget, Hardware, and Development Constraints
- **Budget:** **`$0.00` spent** across all development, indexing, evaluation, and verification runs. Providers used: local `FreeLLMAPI` gateway (`http://127.0.0.1:3001/v1`), Google AI Studio free tier (`gemini-decision-1`), local FastEmbed, and local Ollama.
- **Hardware (`reports/hardware_benchmark.json`):**
  - OS/Python: `Linux-7.0.0-44-generic-x86_64-with-glibc2.39`, Python `3.12.16`
  - CPU: `12` cores, **No NVIDIA GPU** (`gpu_detected: false`)
  - Memory: **`7,264.0 MiB` RAM (~7.1 GiB)**, `8,192.0 MiB` swap (`mem_available_mib: 2,850.9` at benchmark time)
  - Container limits (`docker-compose.yml`): Qdrant `mem_limit: 2g`, `ulimits.nofile: soft/hard 65536`
- **Development constraints:**
  - Self-hosted Langfuse is disabled on the 7.1 GiB CPU host (`DECISION-557e95b3`).
  - LangGraph is **not** installed or used initially (`TASK-EXP-02` reserves it strictly as a conditional future candidate).
  - Repository `.git/` directory exists but is **empty** (`git log` returns `fatal: not a git repository`), so version history is tracked via versioned configs, SHA-256 manifests (`reports/archive/manifest.json`, `reports/archive/raw_manifest.json`, `scripts/archive/manifest.json`), and Genesis records.

---

## 2. Current Architecture and Stack

### 2.1 Complete Technology Stack (`pyproject.toml`, `uv.lock`, `docker-compose.yml`)

| Layer | Technology / Package | Exact Locked Version | Role |
|---|---|---|---|
| Runtime / Env | Python / `uv` | `3.12.16` (`>=3.12,<3.13`) | Package management & reproducible lockfile |
| API / Schemas | `fastapi`, `uvicorn`, `pydantic` | `0.165.2`, `0.55.0`, `2.14.4` | REST QA service (`/health`, `/configs`, `/corpora`, `/ask`) |
| Vector Store | `qdrant/qdrant` / `qdrant-client` | `v1.13.4` / `1.15.1` | Persistent dense + sparse vector storage (`mem_limit: 2g`) |
| Orchestration | `langchain-core`, `langchain-openai`, `langchain-qdrant`, `langchain-text-splitters` | `1.9.1`, `1.8.7`, `1.2.0`, `1.2.0` | `RunnableLambda`, `ChatPromptTemplate`, `ChatOpenAI`, `QdrantVectorStore` |
| Parsing | `pymupdf`, `docling`, `beautifulsoup4`, `lxml` | `1.28.2`, `2.156.0`, `>=4.12`, `>=5.0` | V0 PyMuPDF control; V1/V1.2 Docling + selective OCR & HTML parsing |
| Local Embeddings / ML | `fastembed`, `torch` | `0.9.1`, `2.15.0+cpu` | Local `BAAI/bge-small-en-v1.5` & `Qdrant/bm25` |
| Observability | `langfuse` | `3.15.0` | Hosted OTLP export + LangChain callback (local JSONL canonical) |
| Complementary Eval | `ragas` | `0.4.4` | Pinned adapter (currently blocked by free-tier NaN in Phase 7B) |
| Quality / Tests | `pytest`, `ruff` | `8.4.2`, `0.17.6` | Offline regression suite & linting |
| Not Installed | `deepeval`, `langgraph`, `pytest-cov` | — | Explicitly deferred / not installed |

### 2.2 Exact Model Names, Versions, and Parameters

| Role | Model / ID | Provider / Runtime | Dimensions / Parameters | Config / Status |
|---|---|---|---|---|
| **Pinned Generator** | `sensenova-6.8-flash-lite` (response: `sensenova/sensenova-6.8-flash-lite`) | FreeLLMAPI (`http://127.0.0.1:3001/v1`) | `temperature=0.0`, `max_tokens=1024`, `seed=42`, `timeout_s=60.0`, `max_retries=3`, `allow_fallback=false` | `configs/llm_pin.yaml` (v1.1, **Active**) |
| **V0/V1/V1.2 Dense Embedder** | `BAAI/bge-small-en-v1.5` | Local FastEmbed (CPU) | `384d`, Cosine, `max_input_tokens=512`, `special_tokens_overhead=2` | `configs/v1.2_fixed.yaml` (**Active default**) |
| **V1/V1.2 Sparse Embedder** | `Qdrant/bm25` | Local FastEmbed → Qdrant sparse vector | Hybrid prefetch `24`, client RRF `k=60`, `top_k=8` | `configs/v1.2_fixed.yaml` (**Active default**) |
| **V2/V3/Phase 12 Dense Embedder** | `voyage-4-nano:latest` (`voyage-4-nano`) | Local Ollama (CPU) | `1024d` Matryoshka, Cosine, `num_ctx=2048` | `configs/v2_doc2.yaml` (**Active opt-in / V2**) |
| **V2/V3/Phase 12 Sparse Index** | `TechnicalBM25Index` (custom) | In-memory Python loaded from Qdrant payloads | Prefetch `24`, client RRF `k=60`, weights `1.0/1.0` | `src/techassist/indexing/technical_bm25.py` (**Active opt-in / V2**) |
| **V3 Reranker & Sufficiency Gate** | `gemini-decision-1` | Google AI Studio free tier | Top-24 ordinal rerank (`0–3`); binary `noul` gate `τ = 0.35`; `$0.00/call` | `src/techassist/rag/v2_retrieval.py` (**Opt-in `v3_gated`**) |
| **Primary Provisional Judge** | `gemini-decision-1` | Google AI Studio free tier | 6-dim rubric v2.0/v2.1, 0 output tokens, `$0.00/call` | `configs/judge_freeze.v2.yaml` (**Provisional**) |
| **Legacy / Historical Judge** | `gemma-4-31b` (response: `google/gemma-4-31b-it`) | FreeLLMAPI (`http://127.0.0.1:3001/v1`) | `temperature=0.0`, `max_tokens=2048`, `timeout_s=90.0` | `configs/judge_pin.yaml` (**Legacy / fallback only**) |
| **Rejected Baseline Generator** | `command-a-2` | FreeLLMAPI | Failed reliability across 1024/2048/4096 budgets (`TASK-READY-01`) | `reports/generation_reliability_v1.json` (**Rejected**) |

> **Critical model caveats:** `sensenova-6.8-flash-lite` emits hidden reasoning tokens that frequently push total `completion_tokens` above `max_tokens=1024` (up to `5,414` in Phase 7C) while visible answers average `~176–207` tokens, and exhibited non-deterministic hosted generation (**only `1/52` byte-identical answers** across Phase 7B vs Phase 9A reruns at `temperature=0.0`). `gemini-decision-1` serves simultaneously as V3 reranker, V3 gate, and provisional judge v2.1 (**circularity caveat**).

### 2.3 End-to-End Pipeline Flow (Actual Code Path)
1. **Ingestion (`src/techassist/ingestion/`):**
   - `v0_control` (`configs/ingestion.v1.yaml`): PyMuPDF PDF extraction; basic TXT/HTML/MD parsers.
   - `v1_baseline` (`configs/ingestion.v1.yaml`): Docling (`do_table_structure=true`, 10-page batches) + audit-gated selective OCR (enabled on **1** verified page out of 17 audited candidates: `DB2 UDB/WebSphere Performance Tuning Guide.pdf`, p.75).
   - `v1_2_fixed` (`configs/ingestion.v1.2.yaml`): Docling + watsonx HTML parser (`watsonx_format: html`, `parser_revision: v1.2`) fixing C1–C6 ingestion bugs.
2. **Chunking (`src/techassist/chunking/`):**
   - `v0_naive`: Fixed-token `448` / overlap `64`, hard max `512`, `preserve_boundaries: false`.
   - `v1_baseline`: Boundary-aware `448` / overlap `64`, hard max `512`, `preserve_boundaries: true`.
   - `v1_2_fixed` & `v2_doc2`: Boundary-aware `448` / overlap `64`, hard max `512`, **`include_title_and_breadcrumbs: true`**.
   - Phase 12 experimental (`techqa_wholedoc_v3_1024d`, not in `api/`): Greedy section packing up to `1,600` BGE tokens / `160` overlap (`83.5%` single-chunk TechQA docs).
3. **Embedding & Indexing (`src/techassist/indexing/`):**
   - Batched resumable upsert (`upsert_batch_size: 64`) into isolated per-corpus frozen Qdrant collections (`configs/collections.v1.1.yaml`, `configs/collections.v1.2.yaml`, `configs/collections.phase9a.yaml`).
   - Exact live point counts across V1.2 and V2 collections: watsonx **`5,968`**, Redbooks **`6,383`**, TechQA **`145,159`** (total **`157,510`** per version).
4. **Retrieval (`src/techassist/rag/pipeline.py`, `src/techassist/rag/v2_retrieval.py`, `src/techassist/indexing/rerankers.py`):**
   - `v0_naive`: Dense BGE-small cosine, `top_k=8`.
   - `v1_baseline` / `v1_2_fixed`: Dense BGE-small + Qdrant BM25 sparse (`prefetch_limit=24`), deterministic `client_rrf` (`k=60`, weights `1.0/1.0`), `top_k=8`.
   - `v2_doc2`: Dense Voyage 1024d + in-memory `TechnicalBM25Index` (`prefetch_limit=24`), `client_rrf` (`k=60`), `max_per_doc=2`, **`pdf_page_dedup=true`** (bypasses `max_per_doc=2` on PDFs).
   - `v3_gated`: Reuses `v2_doc2` collection & cached BM25/`doc_id` map (`+0.0 MiB` extra RAM) → `gemini-decision-1` top-24 ordinal rerank → non-PDF Rank 1–2 `sibling_budget` expansion (`answer`, `resolving the problem`, `cause`, `diagnosing the problem`) → binary `sufficiency_gate` (`τ = 0.35`). Queries with `P < 0.35` short-circuit to deterministic `INSUFFICIENT_EVIDENCE` (`skipped_llm_call=True`, `cost_usd=0.0`).
5. **Context Selection & Packing (`src/techassist/rag/prompts.py`):**
   - Deterministic token-budget packing (`max_context_tokens=3000`); `compact_context_headers: true` in V1.2/V2/V3.
   - Wrapped inside `<untrusted_source_excerpts>` with tag-escape sanitization (`wrap_untrusted_excerpts`) and 5-rule regex prompt-injection scanning (`scan_for_prompt_injection`).
   - Empty `included_chunks` short-circuits deterministically to `INSUFFICIENT_EVIDENCE` without calling the LLM (`skipped_llm_call=True`).
6. **Generation (`src/techassist/rag/prompts.py`, `src/techassist/llm/adapter.py`):**
   - **Default serving prompt:** `P0_en` (`prompt_version="grounded_qa_v1_en"`, SHA `f89481c661df...`) = exact frozen `P0` + single rule 6 locking output language to English.
   - **Historical replay prompt:** `P0` (`prompt_version="grounded_qa_v1"`, SHA `15781106c3ab...`) preserved byte-identically (`prompt_variant="P0"`).
   - Strict model-pin enforcement (`allow_fallback=false`), rate-limit backoff respecting `Retry-After`.
7. **Citation Validation (`src/techassist/rag/prompts.py:extract_citations_detailed`):**
   - Leading-sentinel abstention check (`^\s*INSUFFICIENT_EVIDENCE(?:\s*:|\s*$)`).
   - Strict `[S#]` bounds validation against `included_chunks`, separating valid `citations` from `invalid_citation_refs`.

### 2.4 Corpus-Specific Strategies

| Corpus ID | Source Format | Docs / Pages | V1.2 / V2 Chunks | Active / Experimental Differences |
|---|---|---:|---:|---|
| `nvidia_techqa_rag_eval_corpus` | TXT technotes | `28,481` docs | `145,159` | `v3_gated` applies Rank 1–2 `sibling_budget` expansion; Phase 12 experimental `techqa_wholedoc_v3_1024d` packs to `44,160` chunks (`max=1,600` BGE tokens). |
| `ibm_watsonx_docs_qa_corpus` | HTML docs (`v1.2`) | `1,144` docs | `5,968` | Parsed as HTML in V1.2 (`ingestion.v1.2.yaml`); `v3_gated` permits non-PDF sibling expansion. |
| `ibm_redbooks_pdfs` | PDF books | `5` PDFs (`3,554` pp) | `6,383` | Docling + 1 verified OCR page (DB2 p.75); `v2_doc2` `pdf_page_dedup=true` bypasses `max_per_doc=2`; `v3_gated` skips sibling expansion on PDFs. |

### 2.5 Application and Evaluation Execution Paths
- **Single shared runtime path:** Both FastAPI `POST /ask` (`src/techassist/api/app.py` → `src/techassist/api/service.py:RAGService`) and the current dev evaluator (`src/techassist/evaluation/phase9a_runner.py:evaluate_dev_question`) execute the exact same `rag/pipeline.py` + `rag/v2_retrieval.py` codepath.
- `api/service.py` normalizes `None` and canonical `collection_name` in its cache key so each pipeline/corpus shares one cached BM25/index instance (avoiding duplicate 2 GiB allocations).
- `v1_2_fixed + P0_en` and `v3_gated` produce byte-for-byte identical `prompt_version` and `prompt_sha256` across API and evaluator.

### 2.6 Architecture Diagram

```mermaid
flowchart LR
    subgraph Offline["Offline Ingestion & Frozen Indexes"]
        Docs["Source Corpora\n(TechQA TXT, watsonx HTML, Redbooks PDF)"] --> Parse["Parsers\n(PyMuPDF V0 | Docling + 1 OCR V1/V1.2)"]
        Parse --> Chunk["Chunkers\n(448/64 fixed | boundary + breadcrumbs\n[Phase 12 exp: 1600/160 whole-doc]"]
        Chunk --> Qdrant["Frozen Qdrant v1.13.4\n(BGE-small 384d + Qdrant/bm25\nVoyage-4-nano 1024d)"]
    end

    subgraph Runtime["Shared Runtime Path (FastAPI /ask == phase9a_runner)"]
        Req["Query + corpus_id\n+ pipeline_id + prompt_variant"] --> Guard["Isolation & Held-Out Guards\n(HTTP 400 / 422 + error traces)"]
        Guard --> FastPath["Default: v1_2_fixed\n(Qdrant dense + BM25 RRF k=60\n24.5 ms p50, ~265 MiB RSS)"]
        Guard --> V2V3["Opt-in: v2_doc2 / v3_gated\n(Voyage 1024d + local TechnicalBM25\n+2.0 GiB RSS, ~48s cold)"]
        V2V3 --> Rerank["v3_gated: gemini-decision-1\ntop-24 rerank + non-PDF\nsibling_budget"]
        Rerank --> Gate{"v3_gated:\nsufficiency_gate\nP >= 0.35?"}
        FastPath --> Pack["Context Pack (3000 tok)\n+ untrusted delimiters\n+ injection scan"]
        Gate -->|Yes| Pack
        Gate -->|No| Abstain["Deterministic INSUFFICIENT_EVIDENCE\n(skipped_llm_call=true, $0)"]
        Pack --> EmptyCheck{"included == 0?"}
        EmptyCheck -->|Yes| Abstain
        EmptyCheck -->|No| LLM["sensenova-6.8-flash-lite\n(P0_en default | P0 replay\nallow_fallback=false)"]
        LLM --> Cite["Citation Validation\n([S#] bounds + abstention sentinel)"]
        Abstain --> Cite
    end

    Qdrant --> FastPath
    Qdrant --> V2V3
    Cite --> Trace["Sanitized Local JSONL (canonical)\n+ Optional Hosted Langfuse OTLP"]
    Cite --> Resp["AskResponse / Eval Record"]
```

### 2.7 Component Status Classification

| Status | Components / Files |
|---|---|
| **Active (Default & Opt-in Serving)** | `v1_2_fixed + P0_en` (default), `v3_gated` (opt-in), `src/techassist/api/{app,schemas,service}.py`, `src/techassist/rag/{pipeline,v2_retrieval,prompts,models}.py`, `src/techassist/indexing/{embeddings,ollama_embeddings,qdrant_index,rerankers,technical_bm25}.py`, `src/techassist/observability/{tracer,security,models}.py`, `src/techassist/llm/adapter.py`, `src/techassist/evaluation/{phase9a_runner,judge_v2,metrics,splits_guard,circuit_breaker}.py` |
| **Frozen / Selectable Historical** | `v0_naive` (`configs/v0_naive.yaml`), `v1_baseline` (`configs/v1_baseline.yaml`), `v2_doc2` (`configs/v2_doc2.yaml`), `P0` (`grounded_qa_v1`), `configs/collections.{v1.1,v1.2,phase9a}.yaml` |
| **Experimental (Not Default)** | `P1`/`P2`/`P3` prompts in `rag/prompts.py`, `section_priority` flag in `indexing/rerankers.py`, `src/techassist/retrieval/query_engineering.py`, `src/techassist/chunking/typed_element_chunker.py`, Qdrant collection `techqa_wholedoc_v3_1024d` (Phase 12) |
| **Deprecated / Archived / Inactive** | `scripts/archive/` (10 archived CLI scripts, `scripts/archive/manifest.json`), `reports/archive/` (24 Markdown reports + 57 raw snapshots), `src/techassist/evaluation/judge.py` (legacy `gemma-4-31b`), `src/techassist/evaluation/geval_feasibility.py`, `src/techassist/evaluation/ragas_adapter.py` (inactive — `0/16` valid in Phase 7B), `command-a-2` config history |

---

## 3. Dataset Inventory

### 3.1 All Investigated Corpora and Sources (`reports/dataset_validation_v1.1.json`, `configs/datasets.v1.1.yaml`)

| Dataset ID | Source / Format | License & Redistribution | Docs / Records | QA Count | Status |
|---|---|---|---:|---:|---|
| `nvidia_techqa_rag_eval` | HF `nvidia/TechQA-RAG-Eval` (`corpus.zip`, TXT technotes) | `Apache-2.0` (underlying IBM technotes retain IBM copyright notices) | `28,481` TXT files (`29,391` total w/ QA) | `910` (`610` ans, `300` unans) | **Official approved** |
| `ibm_watsonx_docs_qa` | HF `ibm/watsonxDocsQA` (HTML/MD/TXT) | `Apache-2.0` | `1,144` docs (`1,219` total w/ QA) | `75` (`45` train, `30` test; all ans) | **Official approved** |
| `ibm_redbooks_pdfs` | 5 local IBM Redbooks PDFs (`DB2/WAS`, `DataPower`, `WAS V8`, `WAS V8.5`, `WAS V8 Concepts`) | `IBM Redbooks Proprietary` (redistribution rights must be checked separately before release) | `5` PDFs (`3,554` pp) | `100` custom (`configs/benchmarks/redbooks_eval.v1.json`) | **Provisional pending human review** |
| `techmanualqa_350_700` | Local `TechManualQA_350/` & `TechManualQA_700/` JSONL | `CC BY 4.0` | `0` source PDFs present | `350` / `700` (`350 ⊂ 700`, 10 of 20 manuals) | **Excluded** (source PDFs absent) |
| `ibm_techqa_full_optional` | Original full IBM TechQA | `Apache-2.0` | `0` | `0` | **Deferred** optional scalability dataset |

### 3.2 Benchmark Splits (`reports/evaluation/phase7a_golden_dataset_audit.json`, Total = `1,085` Questions)

| Suite ID | Status | Dev | Validation | Held-Out (Locked) | Total | Leakage Audit (`v1.1`) |
|---|---|---:|---:|---:|---:|---|
| `techqa_rag_eval_v1.1` | Official approved | `455` (`306` ans, `149` unans) | `228` | **`227`** | `910` | `0` cross-split ID/exact/norm/near-dup/doc-hash overlap (fixed v1 via Union-Find clustering) |
| `watsonx_docs_qa_v1.1` | Official approved | `27` (`27` ans, `0` unans) | `18` | **`30`** | `75` | `0` dev/val doc overlap; `3` upstream train/test shared doc IDs (`ABFAAF...`, `B193A2...`, `F00358...`) |
| `redbooks_eval_v1` | Provisional | `40` (`33` ans, `7` unans) | `30` | **`30`** | `100` | Pending independent human audit |
| **Total** | — | **`522`** (`482` official + `40` prov) | **`276`** | **`287`** | **`1,085`** | `held_out` locked & never accessed |

> **Prior `validation` exposure disclosure:** The `validation` split is **not** pristine—`EXP-01A` evaluated retrieval ablations on `validation`, `Phase 9C` ran `n=78` official validation (`60` TechQA + `18` watsonx), and `V3 Stage 2–3` evaluated `n=60` TechQA validation. Only `held_out` (`n=287`) remains completely untouched.

### 3.3 Golden Dataset Structure and Evidence Annotations
- **TechQA & watsonx:** Document-level gold IDs (`doc_id`) with reference answers; no official sub-document passage IDs.
- **Redbooks:** Page-level gold labels (`doc_id#page`), product-version tags, and supplementary dev spans (`configs/benchmarks/redbooks_dev_evidence_spans.v1.yaml`). Because `doc#page` is a page label rather than a passage label, `phase9a_runner.py` explicitly marks passage-label coverage unavailable.
- **Dev metadata enrichment:** `configs/benchmarks/golden_dev_metadata.v1.json` (categories: `troubleshooting_error`, `configuration_procedure`, `factual_specification`, `unanswerable_control`).

### 3.4 Dataset Integrity, Known Annotation Issues, and Limitations
- **PDF native-text audit & OCR (`reports/pdf_text_audit.json`, `reports/selective_ocr_inspection_v1.json`):** `3,554` total pages → `3,525` native text, `12` blank, `17` selective OCR candidates inspected → `16` preserved native + **`1` verified OCR page** (`IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf`, p.75; `0.48%` candidate rate).
- **Redbooks V0 vs V1 blank-page audit (`reports/redbooks_v0_v1_blank_page_audit.json`):** Docling V1 reported `79` blank pages vs V0 PyMuPDF's `12` because Docling strips single-line running headers on blank verso/divider pages. **`0`** benchmark reference pages overlapped; **`0`** meaningful evidence lost.
- **Flagged dev anomalies (`reports/evaluation/phase7a_golden_dataset_audit.json`, `19` items):** `14` short references (`<6` words), `3` TechQA queries exceeding BGE-512 tokens (`DEV_Q067`, `DEV_Q152`, `TRAIN_Q083`), `1` known Redbooks evidence discrepancy, `1` cross-section single-page anomaly.
- **TechQA corpus ceiling (`reports/evaluation/techqa_v3_stage1.json`):** Only **`227/306` (`74.2%`)** of answerable TechQA dev gold documents actually contain a labeled `Answer`/`Resolving`/`Cause`/`Diagnosing` section.
- **TechQA duplicates (`reports/dataset_validation_v1.1.json`):** `20` duplicate question texts and `3` duplicate corpus content files inside `nvidia_techqa_rag_eval`.
- **Potential benchmark label ambiguity:** `TRAIN_Q480` (question asks if IBM Case Manager uses Apache Struts; V3 Candidate B cited `com.ibm.ecm.struts.actions.PluginAction` stack trace, flagged as sensitivity footnote in Stage 3).
- **Granularity limitation:** Nominal `doc_id` / `doc#page` hits do **not** guarantee passage sufficiency. In the AI-assisted 30Q regression-enriched draft (`reports/evaluation/phase9a_draft_30q_passage_analysis.json`), nominal `gold_in_ctx` overstated actual passage sufficiency on **`38.1%` (`8/21`)** of V2 hits vs **`15.0%` (`3/20`)** of V1.2 hits.

---

## 4. Version History

| Version | Pipeline / Config | Key Architecture & Changes | Measured Gains & Regressions | Decision & Rationale |
|---|---|---|---|---|
| **V0** | `v0_naive` (`configs/v0_naive.yaml`) | PyMuPDF, fixed `448/64` chunking, BGE-small `384d`, dense-only `top_k=8`, `P0`. | Official pooled `Hit@8 = 0.6547` (`n=333`); Redbooks `0.7273` (`n=33`). | **Frozen control.** |
| **V1** | `v1_baseline` (`configs/v1_baseline.yaml`) | Docling + 1 OCR page, boundary-aware `448/64`, BGE-small + `Qdrant/bm25` RRF (`prefetch=24`, `k=60`), `P0`. | Official pooled `Hit@8 = 0.6697` (`+1.50 pp`, CI `[−1.8, +4.8]`, McNemar `p=0.487` NS); Redbooks `0.8788`. Exposed C1–C6 ingestion/context bugs. | **Frozen historical baseline.** Not statistically superior to V0 on official pool. |
| **V1.2** | `v1_2_fixed` (`configs/v1.2_fixed.yaml`) + `P0_en` | Foundation repair (C1–C6): watsonx HTML parsing (`ingestion.v1.2.yaml`), `include_title_and_breadcrumbs=true`, `compact_context_headers=true`, deterministic `client_rrf`. `P0_en` adds 1-line English lock (`grounded_qa_v1_en`). | Official pooled `Hit@8 = 0.6858` (`n=331`, 3 BGE-512 truncations); Redbooks `0.8182`. Phase 9A `n=48` `corr = 0.7177`, `abst F1 = 0.3158`. `P0_en` eliminated `3/3` CJK drift rows in live smoke (`24.5 ms` p50, `~265 MiB` RSS). | **ACCEPTED — LOCKED SERVING DEFAULT.** Simplest, fastest, lowest RAM, best/tied end-to-end quality. |
| **V2** | `v2_doc2` (`configs/v2_doc2.yaml`) | `voyage-4-nano` `1024d` (Ollama) + local `TechnicalBM25Index` + `client_rrf` (`k=60`) + `max_per_doc=2` + `pdf_page_dedup=true`. | Full-dev official `Hit@8 = 0.7357` (`+5.44 pp` vs V1.2, `+31/−13`, 0 truncations); Redbooks `0.9091` (`+9.09 pp`). **Regressions:** Phase 9A `n=48` `corr = 0.7046` (`−0.0131`, CI `[−0.0543, +0.0309]`), `abst F1 = 0.2857`; `ansSec` dropped `0.4079→0.3758`, `ov/sym` jumped `2.5×` (`9.9%→24.5%`); `47.6–53.1 s` cold start, `+2.0 GiB` RSS, `35×` slower retrieval (`871.5 ms` vs `24.6 ms`). | **REJECTED for default promotion** (kept selectable & frozen). |
| **V3** | `v3_gated` (`src/techassist/rag/v2_retrieval.py`) | Shares `v2_doc2` collection & cached BM25/`doc_id` map (`+0.0 MiB` extra RAM) + `gemini-decision-1` top-24 rerank + non-PDF TechQA Rank 1–2 `sibling_budget` + binary `sufficiency_gate` (`τ = 0.35`, `dev60`-calibrated). | TechQA `dev455` `ansSec +13.07 pp` (`0.3758→0.5065`, `+40/−0`). On `val60`: `Hit@1 = 0.700`, `Hit@8 = 0.800`, `MRR@8 = 0.735`, gate `F1 = 0.6364`, `keep = 0.7500`. **Caveats:** `dev60` AUROC `0.5737` vs `val60` `0.7812`; free-tier `p95 ~40–50 s` × 2 calls; `+2.0 GiB` RSS; judge circularity. | **ACCEPTED AS OPT-IN MODE ONLY** (`pipeline_id="v3_gated"`). |
| **Phase 12 (exp)** | `techqa_wholedoc_v3_1024d` (unwired) | Greedy whole/section-grouped TechQA chunks (`max=1,600` BGE tokens, `160` overlap → `44,160` chunks, `3.38×` reduction, `83.5%` single-chunk docs), Voyage `1024d` + `TechnicalBM25Index`. | TechQA `dev455` (`wholedoc_doc1_6000`): `Hit@8 = 0.7418`, `ansSec = 0.5523`, **`ov/sym_only = 0.0%`**; `28.55 s` cold, `+1,447.6 MiB` RSS, `283.4 ms` warm p50. `val60` (`τ=0.35`): `Hit@8 = 0.875`, gate `AUROC = 0.7875`, `F1 = 0.7111`, `keep = 0.775`. Pooled `n=120`: `F1 = 0.5581` vs `0.5455`. | **EXPERIMENTAL — UNJUDGED & UNWIRED.** Promising structural fix; `0` LLM/judge calls so far. |

**Current default application pipeline:** `v1_2_fixed` + `P0_en` (`grounded_qa_v1_en`, SHA `f89481c661df...`).

---

## 5. Complete Evaluation Results

> **Strict interpretation rule:** Never treat mean LLM-as-a-judge scores (`correctness`, `faithfulness`, etc.) as exact answer accuracy. Keep official deterministic, provisional Redbooks, provisional judge-derived, historical (pre-Phase 9A), and currently verified (Phase 9A–12) denominators strictly separate.

### 5.1 Full-Dev Deterministic Retrieval (Official & Provisional Suites Separate)

| Pipeline | Subset / Suite (`n` ans) | Err | Hit@1 | Hit@3 | Hit@5 | Hit@8 | P@8 | uP@8 | R@8 | MRR@8 | nDCG@8 | `ansSec` / `ov/sym` | Artifact |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| **V0** | Official pooled (`333`) | 3* | 0.4474 | 0.5916 | 0.6276 | **0.6547** | 0.1614 | — | 0.6547 | 0.5227 | 0.5553 | — | `reports/baseline_v0_v1.json` |
| **V1** | Official pooled (`333`) | 3* | — | — | — | **0.6697** | — | — | — | — | — | — | `reports/baseline_v0_v1.json` |
| **V0** | TechQA dev (`306`) | 3* | 0.4248 | 0.5719 | 0.6046 | 0.6340 | 0.1487 | — | 0.6340 | 0.5004 | 0.5334 | — | `reports/baseline_v0_v1.json` |
| **V1** | TechQA dev (`306`) | 3* | 0.4412 | 0.5490 | 0.6046 | 0.6471 | 0.1565 | — | 0.6471 | 0.5114 | 0.5444 | — | `reports/baseline_v0_v1.json` |
| **V0** | watsonx dev (`27`) | 0 | 0.7037 | 0.8148 | 0.8889 | 0.8889 | 0.3056 | — | 0.8889 | 0.7759 | 0.8041 | — | `reports/baseline_v0_v1.json` |
| **V1** | watsonx dev (`27`) | 0 | 0.7037 | 0.8519 | 0.9259 | 0.9259 | 0.3472 | — | 0.9259 | 0.7883 | 0.8226 | — | `reports/baseline_v0_v1.json` |
| **V0** | Redbooks prov. (`33`) | 0 | 0.3939 | 0.6970 | 0.6970 | 0.7273 | 0.0985 | — | 0.7020 | 0.5252 | 0.5556 | — | `reports/baseline_v0_v1.json` |
| **V1** | Redbooks prov. (`33`) | 0 | 0.4242 | 0.7273 | 0.7576 | 0.8788 | 0.1402 | — | 0.8232 | 0.5864 | 0.6330 | — | `reports/baseline_v0_v1.json` |
| **V1.2** | Official pooled (`331`) | 3* | — | — | — | **0.6858** | — | 0.0857 | — | 0.5291 | 0.5670 | — | `reports/evaluation/phase9a_full_dev_retrieval.json` |
| **V2 (`doc2`)** | Official pooled (`333`) | 0 | — | — | — | **0.7357** | — | 0.0920 | — | 0.6114 | 0.6422 | — | `reports/evaluation/phase9a_full_dev_retrieval.json` |
| **V1.2** | TechQA dev (`304`) | 3* | 0.4375 | 0.5592 | 0.6118 | 0.6678 | 0.2385 | 0.0835 | 0.6678 | 0.5102 | 0.5482 | `0.4079` / `0.0987` | `phase9a_full_dev_retrieval.json`, `techqa_v3_stage1.json` |
| **V2 (`doc2`)** | TechQA dev (`306`) | 0 | 0.5327 | 0.6667 | 0.6993 | 0.7190 | 0.1618 | 0.0899 | 0.7190 | 0.5998 | 0.6293 | `0.3758` / `0.2451` | `phase9a_full_dev_retrieval.json`, `techqa_v3_stage1.json` |
| **V2 + `sib_budget`** | TechQA dev (`306`) | 0 | 0.5327 | — | — | 0.7190 | — | — | — | 0.5906 | — | **`0.5065`** / `0.1144` | `reports/evaluation/techqa_v3_stage1.json` |
| **Phase 12 (`doc1_6000`)** | TechQA dev (`306`) | 0 | 0.5196 | — | — | **0.7418** | — | — | — | 0.5974 | — | **`0.5523`** / **`0.0000`** | `reports/evaluation/phase12_wholedoc_eval.json` |
| **V1.2** | watsonx dev (`27`) | 0 | 0.6667 | 0.8519 | 0.8889 | 0.8889 | 0.3611 | 0.1111 | 0.8889 | 0.7420 | 0.7784 | — | `reports/evaluation/phase9a_full_dev_retrieval.json` |
| **V2 (`doc2`)** | watsonx dev (`27`) | 0 | 0.6296 | 0.8519 | 0.9259 | 0.9259 | 0.2083 | 0.1157 | 0.9259 | 0.7432 | 0.7888 | — | `reports/evaluation/phase9a_full_dev_retrieval.json` |
| **V1.2** | Redbooks prov. (`33`) | 0 | 0.3636 | 0.6364 | 0.7576 | 0.8182 | 0.1326 | 0.1174 | 0.7929 | 0.5326 | 0.5895 | — | `reports/evaluation/phase9a_full_dev_retrieval.json` |
| **V2 (`doc2`)** | Redbooks prov. (`33`) | 0 | 0.4848 | 0.7576 | 0.8182 | **0.9091** | 0.1212 | 0.1212 | 0.8586 | 0.6415 | 0.6743 | — | `reports/evaluation/phase9a_full_dev_retrieval.json` |

*\*3 TechQA queries (`DEV_Q067`, `DEV_Q152`, `TRAIN_Q083`, 2 answerable + 1 unanswerable) exceed BGE-512 token limit. V0/V1 preserve them in `n=333`; V1.2 Phase 9A reports retrievable `n=331` (`304` TechQA + `27` watsonx). V1.2 Phase 6 check on `n=333`: `Hit@8=0.6757`, `MRR@8=0.5252`, `nDCG@8=0.5617` (`reports/experiments/v2_phase6_full_dev_evaluation.json`).*

### 5.2 Currently Verified Shared-Path End-to-End (Phase 9A–9C, Provisional Judge v2.1)

All runs below used the canonical `RAGService.execute()` path, `sensenova-6.8-flash-lite`, `gemini-decision-1` v2.1 (`100%` scorable, `0` invalid refs), and `$0.00` spend.

| Experiment / Split | Pipeline + Prompt | Hit@8 | Ctx Rel | Faith | Ans Rel | Corr (prov.) | Comp | Cite Sup | Cit Cov | Cit Prec (mac/mic) | Abst F1 (TP/FP/FN) | Tok F1 | CJK | Med Ret |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|
| **Phase 9A** Official dev (`n=48`: 38 ans, 10 unans) | `v1_2_fixed + P0` | 0.7632 | 0.8243 | 0.8653 | 0.8577 | **0.7177** | 0.7856 | 0.9010 | 1.0 | 0.5445 / 0.4059 | **0.3158** (3/6/7) | 0.3810 | 1 | `24.6 ms` |
| **Phase 9A** Official dev (`n=48`) | `v2_doc2 + P0` | 0.7895 | 0.8002 | 0.8640 | 0.8616 | **0.7046** | 0.7745 | 0.8987 | 1.0 | 0.5211 / 0.4253 | **0.2857** (3/8/7) | 0.3647 | 1 | `871.5 ms` |
| **Phase 9A** Redbooks prov. (`n=24`: 21 ans, 3 unans) | `v1_2_fixed + P0` | 0.8571 | 0.8435 | 0.9055 | 0.9399 | 0.8964 | 0.8743 | — | 1.0 | 0.7670 / 0.7544 | 1.0000 | — | 0 | — |
| **Phase 9A** Redbooks prov. (`n=24`) | `v2_doc2 + P0` | 0.9524 | 0.8453 | 0.9085 | 0.9363 | 0.9003 | 0.8773 | — | 1.0 | 0.7253 / 0.6316 | 1.0000 | — | 0 | — |
| **Phase 9B** Official dev (`n=48`) | `v1_2_fixed + P3` | 0.7632 | 0.7832 | 0.8956 | 0.8844 | **0.7775** | 0.8103 | 0.9066 | 1.0 | 0.5529 / 0.4815 | 0.4800 (6/9/4) | 0.3745 | 0 | `29.8 ms` |
| **Phase 9B** Official dev (`n=48`) | `v2_doc2 + sec + P3` | 0.7895 | 0.8265 | 0.8792 | 0.8849 | 0.7508 | 0.8244 | 0.9179 | 1.0 | — | 0.4545 (5/7/5) | 0.3998 | 0 | `724.8 ms` |
| **Phase 9C** Official val (`n=78`: 60 TQ + 18 wx) | `v1_2_fixed + P0` | — | 0.7674 | 0.8682 | 0.8889 | **0.7544** | 0.8336 | 0.9029 | 1.0 | 0.5493 / 0.5101 | 0.4878 (10/11/10) | 0.3314 | 2 | — |
| **Phase 9C** Official val (`n=78`) | `v1_2_fixed + P3` | — | 0.7523 | 0.8836 | 0.8801 | **0.7522** | 0.8143 | 0.9155 | 1.0 | 0.5869 / 0.5103 | 0.5000 (11/13/9) | 0.3503 | **0** | — |

**Key paired 95% bootstrap CIs:**
- Phase 9A `v2_doc2 − v1_2_fixed` (official `n=48`): `Hit@8 +0.0263` (`[−0.0526, +0.1316]`, `+2/−1`); `correctness −0.0131` (`[−0.0543, +0.0309]`, `+6/−14`); `low_faithfulness_non_abstained_rate = 0.0` on both. Redbooks `n=24`: `Hit@8 +0.0952` (`[−0.0952, +0.2857]`); `correctness +0.0039` (`[−0.0150, +0.0239]`).
- Phase 9B (dev `n=48`): `v1_2+P3 − v1_2+P0` `corr +0.0598` (`[+0.0082, +0.1209]`, `+11/−4`); `v2+sec+P3 − v2+P0` `corr +0.0461` (`[+0.0026, +0.0953]`, `+11/−3`); `v2+sec+P3 − v1_2+P3` `corr −0.0268` (`[−0.0772, +0.0146]`, `+6/−8`).
- Phase 9C (untouched val `n=78`, interleaved identical context): `P3 − P0` `corr −0.0022` (`[−0.0458, +0.0445]`, `+11/−13`), `ctx_rel −0.0151` (`[−0.0317, +0.0004]` — **judge drift on byte-identical context!**), `faith +0.0154` (`[−0.0057, +0.0396]`), `cite_sup +0.0126` (`[−0.0029, +0.0306]`), `comp −0.0193` (`[−0.0480, +0.0072]`). **Artifacts:** `reports/evaluation/phase9a_matched_72q_shared.json`, `phase9a_paired_analysis.json`, `phase9b_sec_and_p3_official48.json`, `phase9c_val_p3_vs_p0.json`.

### 5.3 Historical (Pre-Phase 9A) End-to-End Official `n=48` — Integrity Caveats Apply

> ⚠️ Historical artifacts pre-date Phase 9A fixes (missing-score coercion, incomplete cache keys, context-presentation mismatch). Old `unsupported_claim_rate` is an **answer-level low-faithfulness threshold**, NOT validated claim counting. Preserved for audit only.

| Source Artifact | System / Variant | Hit@8 | MRR@8 | Ctx Rel | Faith | Ans Rel | Corr (hist.) | Comp | Cit Prec | Abst F1 | Tok F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `phase7b_semantic_evaluation.json` | `v0_naive` | 0.7632 | 0.6294 | 0.7728 | 0.8712 | 0.8666 | 0.6866 | 0.8218 | 0.4846 | 0.2222 | 0.3458 |
| `phase7b_semantic_evaluation.json` | `v1_baseline` | 0.7368 | 0.6377 | 0.7849 | 0.8455 | 0.8657 | 0.7263 | 0.7804 | 0.4746 | 0.3000 | 0.3770 |
| `phase7b_semantic_evaluation.json` | `v1_2_fixed` | 0.7632 | 0.6351 | 0.8142 | 0.8850 | 0.8725 | 0.7606 | 0.8012 | 0.5219 | 0.4545 | 0.3694 |
| `phase7b_semantic_evaluation.json` | `v2_candidate` (uncapped) | 0.8421 | 0.6445 | 0.7449 | 0.8599 | 0.8420 | 0.6742 | 0.7348 | 0.3558 | 0.3200 | 0.3333 |
| `phase8a_context_selection_ablation.json` | `v2_doc2_P0` | 0.7895 | — | 0.8074 | 0.8679 | — | 0.7203 | 0.7717 | 0.4786 | 0.3636 | — |
| `phase8b_prompt_ablation.json` | `v2_doc2_P2` | — | — | — | 0.8341 | 0.8284 | 0.7120 | 0.7802 | 0.3940 | 0.3750 | — |
| `phase8c_query_engineering.json` | `Q1_det_norm` | 0.8158 | — | — | — | — | 0.7137 | — | — | 0.3636 | — |
| `phase8c_query_engineering.json` | `Q3_multi_query` | 0.8158 | — | — | — | — | 0.7013 | — | — | 0.3636 | — |

### 5.4 V3 (`v3_gated`) and Phase 12 Whole-Doc TechQA Evaluations

| Stage / Split | Arm | Hit@1 | Hit@8 | MRR@8 | `ansSec` | `ov/sym` | Gate AUROC | Gate/End Abst F1 (TP/FP/FN/TN) | Keep Rate | Tok F1 | Prov. Judge Corr⚠️ | Artifact |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|
| **V3 Stage 1** `val60` (40a/20u) | `v1_2_fixed` | 0.525 | 0.725 | 0.574 | 0.300 | 0.100 | — | — | — | — | — | `techqa_v3_stage1.json` |
| **V3 Stage 1** `val60` | `MiniLM_L6_v2_local` | 0.450 | — | — | — | — | — | — | — | — | — | `techqa_v3_stage1.json` |
| **V3 Stage 2** `val60` (`P0_en`) | `v1_2_fixed_P0_en` | 0.525 | 0.725 | 0.5742 | 0.300 | 0.100 | — | 0.5366 (11/10/9/30) | — | 0.2716 | 0.7451 | `techqa_v3_stage2_val60.json` |
| **V3 Stage 2** `val60` (`P0_en`) | `A` (`v2+sib_budget`) | 0.575 | 0.750 | 0.6229 | 0.375 | 0.125 | — | 0.5641 (11/8/9/32) | — | 0.2776 | 0.7348 | `techqa_v3_stage2_val60.json` |
| **V3 Stage 2** `val60` (`P0_en`) | `B` (`Gemini+sib`) | **0.700** | 0.800 | **0.7348** | 0.425 | 0.075 | — | **0.4000** (7/8/13/32) | — | **0.2992** | 0.7111 | `techqa_v3_stage2_val60.json` |
| **V3 Stage 3** `val60` (`τ=0.50`) | `B + gate(0.50)` | 0.700 | 0.800 | 0.7348 | 0.425 | 0.075 | **0.7812** | **0.654** (17/15/3/25) | — | 0.257 | 0.7690 | `techqa_v3_stage3_gate_val60.json` |
| **V3 Cal** `dev60` (`τ=0.35`) | `v3_gated` (frozen `τ`) | — | — | — | — | — | **0.5737** | 0.4545 (10/14/10/26) | 0.6500 | — | — | `techqa_v3_tau_calibration_dev60.json` |
| **V3 Readout** `val60` (`τ=0.35`) | `v3_gated` (no retune) | 0.700 | 0.800 | 0.7348 | 0.425 | 0.075 | 0.7812 | **0.6364** (14/10/6/30) | **0.7500** | — | — | `techqa_v3_tau_calibration_dev60.json` |
| **V3 Ref** `pooled_n120` (`τ=0.35`) | `v3_gated` (145k) | — | — | — | — | — | 0.6794 | 0.5455 (24/24/16/56) | 0.7000 | — | — | `phase12_wholedoc_eval.json` |
| **Phase 12** `dev60` (`τ=0.35`) | `wholedoc_doc1_6000` | 0.725 | 0.800 | 0.7385 | 0.575 | **0.000** | 0.5938 | 0.3902 (8/13/12/27) | 0.6750 | — | unjudged | `phase12_wholedoc_eval.json` |
| **Phase 12** `val60` (`τ=0.35`) | `wholedoc_doc1_6000` | 0.600 | **0.875** | 0.7188 | 0.500 | **0.000** | **0.7875** | **0.7111** (16/9/4/31) | **0.7750** | — | unjudged | `phase12_wholedoc_eval.json` |
| **Phase 12** `pooled_n120` (`τ=0.35`) | `wholedoc_doc1_6000` | 0.6625 | 0.8375 | 0.7286 | 0.5375 | **0.000** | 0.6881 | **0.5581** (24/22/16/58) | **0.7250** | — | unjudged | `phase12_wholedoc_eval.json` |

*⚠️ Circularity warning: `gemini-decision-1` reranks, gates, and judges `v3_gated` / Candidate B. Sensitivity footnote excluding ambiguous `TRAIN_Q480` (`n=59`): `B − v1_2` correctness `−0.0209`, `B + gate(0.50) − v1_2` `+0.0250` (CI crosses 0).*

### 5.5 Component, Pipeline, and Application-Level Evaluations
- **Closed-book control (`reports/baseline_v0_v1.json`):** `72/72` abstained under strict `grounded_qa_v1` prompt (measures prompt-abiding abstention, not parametric recall).
- **Oracle-6 diagnostic (`reports/evaluation/phase8b_prompt_ablation.json`):** Tested 6 failure cases with oracle context; e.g., `DEV_Q077` scored `0.1513` even with oracle context (abstained → diagnosed as `generation_bottleneck`).
- **Hallucination / unsupported-claim status:** **Claim-level unsupported-claim counting is NOT implemented.** Historical `unsupported_claim_rate` (`0.0833` for V1.2 in Phase 8B/8C) was an answer-level low-faithfulness threshold. Phase 9A renamed it `low_faithfulness_non_abstained_rate` (`0.0` for both V1.2 and V2 on `n=48`).
- **Application-level live FastAPI `/ask` checks (2026-12-20..21):** All returned HTTP 200 on valid dev questions with `0` invalid citations and verified model pin; isolation violations returned HTTP 400; `split="held_out"` returned HTTP 422. See Section 10.2.

### 5.6 Latency, Token Usage, Cost, and Memory Consumption

| Pipeline / Component | Cold Start | Warm p50 | Warm p95 | RSS / Delta | Tokens (Prompt / Comp) | Actual Cost / Ref-Tier Est. |
|---|---:|---:|---:|---|---|---|
| `v1_2_fixed` retrieval (TechQA) | `187.2 ms` | **`23.3–24.6 ms`** | `31.7 ms` | `~265 MiB` total | — | `$0.00` |
| `v2_doc2` retrieval (TechQA 145k) | `47.6–53.1 s` | `332 ms` (cached) / `805–1,022 ms` | `1,330 ms` | **`+2,004–2,016 MiB`** (peak `2.55 GiB`) | — | `$0.00` |
| `v3_gated` rerank (`gemini-decision-1`) | — | `1.35–2.66 s` | **`49.8–53.6 s`** | `+0.0 MiB` (shares V2 cache) | `~6,839` in (Phase 12) / `0` out | `$0.00` |
| `v3_gated` gate (`gemini-decision-1`) | — | `1.34–1.90 s` | **`40.2–51.2 s`** | `+0.0 MiB` | `~5,844` in (Phase 12) / `0` out | `$0.00` |
| Phase 12 retrieval (TechQA 44k) | `28.55 s` | `283.4 ms` | `520.4 ms` | **`+1,447.6 MiB`** | `~5,030` ctx tok (`6k` budget) | `$0.00` |
| Generator (`sensenova-6.8-flash-lite`) | — | `8.8–16.9 s` | `35.2–38.3 s` | hosted | `~2,343–2,602` in / `~849–1,099` out (`~675` hidden reasoning) | `$0.00` (`~$0.000988/ans` ref tier) |
| Offline Judge (`gemini-decision-1`) | — | `1.21 s` | `2.62 s` | hosted (async) | `~3,698` in / `0` out | `$0.00` (`~$0.000370/ans` ref tier) |

### 5.7 Security and Reliability Test Results
- `tests/security/test_prompt_injection.py`, `tests/rag/test_api_qa_e2e.py`, `tests/llm/test_generation_reliability.py`, `tests/foundation/test_foundation_repair_c1_c6.py`: all pass in offline `pytest` (`220 passed, 1 deselected`, 2026-12-21).
- `reports/api_qa_e2e_verification.json`: `cross_corpus_status=400` (`corpus_isolation_violation`), `held_out_status=422`, `all_traces_persisted_in_jsonl=true`, `total_cost_usd=0.0`.
- Live 2026-12-20 trace sanitization check confirmed zero secret leaks (including `GEMINI_API_KEY` and `AIza...` tokens).

---

## 6. Evaluation Infrastructure

### 6.1 Deterministic and Semantic Implementations
- **Deterministic (`src/techassist/evaluation/metrics.py`):** `Hit@K`, `Recall@K`, `Precision@K`, `UniquePrecision@K`, `MRR@K`, `nDCG@K` (`K ∈ {1,3,5,8}`), `token_f1`, `abstention P/R/F1`, and `aggregate_citation_metrics()` reporting `total_answers_with_gold_docs`, `uncited_answer_count`, `citation_coverage`, macro/micro citation doc precision, and invalid refs.
- **Shared-path Phase 9A runner (`src/techassist/evaluation/phase9a_runner.py`):** Separates raw candidate IDs, selected chunks, and actually supplied chunks; excludes failed/unknown retrievals from packed-evidence denominators; marks Redbooks passage-label coverage unavailable.
- **Semantic Judge v2 (`src/techassist/evaluation/judge_v2.py`):** Strict `unscorable` handling on missing/malformed scores/choices/probabilities (real zero stays zero); full identity hash covering question, reference, answer, exact packed context, rubric, model, thresholds, and `supplied_count`; deterministic citation precheck stops wrapped-envelope scanning at first non-matching block.

### 6.2 LLM-as-a-Judge Model, Calibration, Rubrics, and Human Annotation Status
- **Primary provisional judge:** `gemini-decision-1` (`configs/judge_freeze.v2.yaml`, `configs/judge_rubrics.v2.yaml` / `v2.1.yaml`). Six dimensions (`context_relevance`, `faithfulness`, `relevance`, `correctness`, `technical_completeness`, `citation_support`) + 4-class abstention. Thresholds: `correctness=0.70`, others `0.67`.
- **Calibration (`reports/evaluation/phase7a_judge_calibration_v2_1.json`, `n=60` AI-assisted cases, `human_reviewed_count=0`):**
  - `correctness`: acc `0.90`, F1 `0.8846`, **κ = `0.7984`**, Spearman `ρ = 0.7154`
  - `faithfulness` (`n=59`, 1 unscorable): acc `0.7966`, F1 `0.7778`, **κ = `0.6067`**, `ρ = 0.7187`
  - `relevance`: acc `0.75`, F1 `0.7826`, **κ = `0.4921`**, `ρ = 0.5849`
  - `technical_completeness`: acc `0.7667`, F1 `0.7813`, **κ = `0.5359`**, `ρ = 0.5614`
  - `citation_support` (`n=59`, 1 unscorable): acc `0.8305`, F1 `0.8000`, **κ = `0.6566`**, `ρ = 0.7288`
  - `abstention_4class_accuracy`: **`0.8667`**
- **Human annotation status: `0` locked independent human labels.** The blinded 30Q packet (`reports/evaluation/dev_passage_blind_packet_30.md`) remains **blank on disk**. Two chat-pasted passes (`48/52 = 92.3%` exact agreement, `κ = 0.873` on `PL30_01`–`PL30_26`) are provisional AI notes only, with `PL30_27`–`PL30_30` incomplete in Reviewer 2.

### 6.3 Golden Dataset Management, Caching, Failure Handling, and Resumability
- Versioned manifests: `data/manifests/v1.1/registry.json`, `corpus_checksums.tsv`, `configs/datasets.v1.1.yaml`.
- Programmatic held-out lock: `src/techassist/evaluation/splits_guard.py`.
- Caching & resumability: SQLite cache (`DecisionResponseCache` at `.cache/evaluation/gemini_decisions_cache.sqlite`) for `gemini-decision-1`; full input-hash cache keys in Phase 9A; fail-fast quota circuit breaker in `src/techassist/evaluation/circuit_breaker.py`; retry with exponential backoff respecting `Retry-After`.

### 6.4 DeepEval, G-Eval, and Ragas Experiments

| Framework | Status | Measured Evidence & Rationale |
|---|---|---|
| **Ragas `0.4.4`** | **Integrated / Inactive** | Pinned in `pyproject.toml` and `src/techassist/evaluation/ragas_adapter.py`. **Failed in Phase 7B** (`0/16` valid, `16/16` NaN / `infra_error` under free-tier limits; `reports/evaluation/phase7b_semantic_evaluation.json`). Emits 8 deprecation warnings (`LangchainLLMWrapper`, `evaluate()`) during pytest. |
| **G-Eval (native CoT)** | **Feasible / Optional only** | `reports/geval_feasibility_v1.json` (`n=12` dev, `gemma-4-31b`, `268.5 s`): `12/12` structured valid, `κ = 0.625` vs baseline judge `κ = 0.7925`. Kept only as an optional diagnostic lens. |
| **DeepEval** | **Not installed / Deferred** | Duplicates Ragas `0.4.4`, defaults to paid OpenAI judge, requires custom pinned-judge adapter + human-labeled parity pilot before replacing custom semantic scoring. |

### 6.5 Known Measurement Limitations
1. **Judge wording drift:** Phase 9C observed `−0.0151` `context_relevance` shift on byte-identical packed contexts; V3 Stage 3 observed `−0.0413` when answers changed to `INSUFFICIENT_EVIDENCE`.
2. **Judge circularity:** `gemini-decision-1` reranks, gates, and judges `v3_gated`.
3. **Generator non-determinism:** `sensenova-6.8-flash-lite` gave `1/52` byte-identical answers across reruns at `temperature=0.0`.
4. **No human ground truth:** Neither the 60-case judge calibration nor the 30Q passage-sufficiency packet has completed independent human sign-off.
5. **Doc/page vs passage labels:** `Hit@K` overstates answer-bearing sufficiency (`38.1%` overstatement on V2 vs `15.0%` on V1.2 in the 30Q draft).

---

## 7. Experiments and Failure Attribution

### 7.1 Experiment Registry (Adopted, Opt-In, Rejected, and Deferred)

| ID | Hypothesis / Change | Key Result | Decision | Evidence Path |
|---|---|---|---|---|
| `TASK-HW-01` | CPU 7.1 GiB host feasibility for Docling, BGE, Qdrant, Langfuse | Docling feasible batched (10 pp); self-hosted Langfuse infeasible | Adopted (hosted Langfuse + local JSONL) | `reports/hardware_benchmark.json` |
| `TASK-READY-01` | `command-a-2` reliability across 1024/2048/4096 budgets | Unsuitable (`decision_status: command_a_2_unsuitable`); `sensenova-6.8-flash-lite` passed pilot | **Rejected** `command-a-2`; **Adopted** `sensenova` | `reports/generation_reliability_v1.json`, `reports/sustainability_pilot_sensenova_v1.json` |
| `CODEX-V2-RERANK-MINILM` | Local `ms-marco-MiniLM-L-6-v2` top-24→8 | Official `Hit@1 −3.60 pp`, `Hit@8 −1.80 pp`, `MRR@8 −4.31 pp`, `p95 +1,412.5 ms` | **Rejected** | `reports/experiments/codex_v2_rejected_registry_v1.json` |
| `CODEX-V2-CONTEXT-DEDUP-1PERDOC` | Global 1-chunk-per-doc dedup | Redbooks page Hit **`−30.30 pp`** (`10` losses, `p=0.0020`) | **Rejected** | `reports/experiments/codex_v2_rejected_registry_v1.json` |
| `CODEX-V2-SLIDING-WINDOW-LONG-QUERY` | Mean-pooled 448/64 sliding window for >512-tok queries | Fixed 3/3 crashes, recovered `0/2` answerable gold docs (`+314–1051 ms`) | **Rejected** for recall | `reports/experiments/codex_v2_rejected_registry_v1.json` |
| `CODEX-V2-ADJACENT-INSERTION` | Inline neighbor chunk insertion | Displaced 408 V1 chunks & 5 gold docs (`−1.50 pp`, `p=0.0625`) | **Rejected** | `reports/experiments/codex_v2_rejected_registry_v1.json` |
| `EXP-01A` | `fusion_dbsf`, weighted RRF, `query_norm_long_only` | `fusion_dbsf` & `wrrf` failed dev gates; `query_norm_long_only` passed | **Rejected** DBSF/wRRF; **Candidate** query norm | `reports/experiments/exp01a_retrieval_v1.json` |
| `EXP-01B` | Deterministic evidence gate (`b1`) & calibrated prompt (`b2`) | `b1` `+0.0000` F1; `b2` inconclusive | **Rejected** `b1`; **Inconclusive** `b2` | `reports/experiments/exp01b_abstention_v1.json` |
| `EXP-01C` | `gemini-decision-1` judge (`c2`) & hosted reranker (`c3`) | Judge 50/50 ok (`0` out tokens, `p50=693 ms`); reranker failed V1 gate | **Adopted** (provisional judge); **Rejected** for V1 | `reports/experiments/exp01c_gemini_decisions_v1.json` |
| `TASK-FOUNDATION-01` | V1.2 C1–C6 ingestion/breadcrumb/header/RRF fixes | Official `Hit@8` up, deterministic 25/25 rank parity | **Adopted (Default)** | `reports/foundation_v1.2_rebaseline.json` |
| `V2 Phases 1–4` | Voyage 4 Nano `1024d` vs `2048d` + Redbooks typed chunking | `1024d` feasible on CPU (`16.97 chunks/s`, batch 8) | **Adopted** for V2 candidate | `reports/experiments/v2_phase1_embedding_feasibility.json`, `v2_redbooks_embedding_chunking_v1.json` |
| `V2 Phases 5–6` | `TechnicalBM25`, depths 24/50/100/200, reranker shootout | `v2_doc2` beat V1.2 on `Hit@8` (`0.7357` vs `0.6858`); depth 24 matched 100 | **Frozen candidate (not default)** | `reports/experiments/v2_phase5_official_and_bm25_v1.json`, `v2_phase6_full_dev_evaluation.json` |
| `Phase 7B` | Matched semantic V0/V1/V1.2/V2 | V2 lower correctness (`0.6742` vs `0.7606`); Ragas `0/16` NaN | **No promotion** (`DECISION-PHASE7B-NO-PROMOTE`) | `reports/evaluation/phase7b_semantic_evaluation.json` |
| `Phase 8A` | `max_per_doc` 1/2/3/uncapped | Doc cap 2 hurt judged answers vs V1.2 | **Rejected** (Genesis) | `reports/evaluation/phase8a_context_selection_ablation.json` |
| `Phase 8B` | Single-call prompts `P0` / `P1` / `P2` | `P2 − P0` `corr −0.0083` (CI `[−0.0560, +0.0289]`) | **Rejected** `P2` | `reports/evaluation/phase8b_prompt_ablation.json` |
| `Phase 8C` | Query engineering `Q1` / `Q2` / `Q3` | `Q1`/`Q3` lifted `Hit@8` (`0.8158`) but lower `corr` (`0.7137`/`0.7013`); `Q3` cost `$0.002146/correct` | **Paused** (no win) | `reports/evaluation/phase8c_query_engineering.json` |
| `Phase 9A` | Integrity fixes + shared-path 72Q | `v2_doc2 − v1_2` `corr −0.0131` (CI crosses 0); abstention dominates failures | **Do not promote V2** | `reports/evaluation/phase9a_paired_analysis.json` |
| `Phase 9B` | `section_priority` + `P3` prompt (dev `n=48`) | `v1_2+P3` `corr +0.0598` (CI `[+0.0082, +0.1209]`); CJK `1→0` | **Opt-in pending validation** | `reports/evaluation/phase9b_sec_and_p3_official48.json` |
| `Phase 9C` | Untouched val `n=78` confirmation of `P3` | CJK `2→0` replicated; `corr −0.0022` (CI `[−0.0458, +0.0445]`) | **Rejected `P3` abstention**; **Adopted `P0_en`** | `reports/evaluation/phase9c_val_p3_vs_p0.json` |
| `V3 Stages 1–3 + dev60` | `sibling_budget` + `gemini-decision-1` rerank + `sufficiency_gate` | `ansSec +13.07 pp` (`dev455`); `MiniLM`/`swg2*` dropped; `val60` `F1=0.6364` at `τ=0.35` | **Opt-in `v3_gated`** | `reports/evaluation/techqa_v3_*.json` |
| `Phase 12` | Whole-doc TechQA `44,160` chunks (`max=1,600` BGE tok) | `ov/sym_only=0.0%`, `ansSec=0.5523` (`dev455`), `val60 Hit@8=0.875`, `F1=0.7111` | **Experimental (unjudged, unwired)** | `reports/evaluation/phase12_techqa_wholedoc_build.json`, `phase12_wholedoc_eval.json` |

### 7.2 Measured Bottlenecks & Failure Attribution
**Phase 9A official `n=48` failure taxonomy (`reports/evaluation/phase9a_paired_analysis.json`):**
- `v1_2_fixed`: `answer_correct_ge_0_75 = 25`, **`missed_abstention_hallucination = 7`**, **`false_abstention = 6`**, `retrieval_or_packing_miss = 4`, `correct_abstention = 3`, `gold_label_present_but_low_correctness = 3`.
- `v2_doc2`: `answer_correct_ge_0_75 = 24`, **`missed_abstention_hallucination = 7`**, **`false_abstention = 8`**, `retrieval_or_packing_miss = 5`, `correct_abstention = 3`, `gold_label_present_but_low_correctness = 1`.

**Verified root causes (proven in code/data):**
- `v2_doc2` `max_per_doc=2` evicts `Answer`/`Resolving` sections in favor of `Overview`/`Symptom` chunks (`24.5%` vs `9.9%` on TechQA `dev455`).
- `v2_doc2` `pdf_page_dedup=true` bypasses `max_per_doc=2` on Redbooks PDFs (confirmed live on `RB_Q002`: all 8 chunks from 1 PDF).
- `v1_2_fixed` BGE-512 truncates 3 long TechQA queries (`DEV_Q067`, `DEV_Q152`, `TRAIN_Q083`).
- `P3`'s dev48 `+6.0 pp` gain overfit dev and failed to replicate on untouched validation (`−0.0022`).
- `sensenova-6.8-flash-lite` hidden reasoning tokens inflate completion usage (`~675` mean hidden vs `~176–207` visible) and output is non-deterministic at `temperature=0.0`.
- `v2_doc2` / `v3_gated` load 145k BM25 payloads into RAM (`+2.0 GiB` RSS, `47.6–53.1 s` cold).
- Low `swg1*` recall (`0.30–0.40` on `n=10` TechQA dev subset).

**Untested hypotheses (NOT yet proven):**
- Whether Phase 12 whole-doc (`techqa_wholedoc_v3_1024d`) improves end-to-end judged answer correctness or abstention over `v1_2_fixed + P0_en` and `v3_gated`.
- Whether `v3_gated`'s `val60` gains hold under a non-circular judge and independent human labels.
- Whether dev/val rankings generalize to the locked `held_out` split (`n=287`).

---

## 8. Observability, Security, and Production Economics

### 8.1 Langfuse Integration and Live Verification
- **Hybrid architecture (`src/techassist/observability/tracer.py`, `configs/observability.v1.yaml`):**
  1. Writes canonical sanitized local JSONL (`.cache/traces/techassist_traces.jsonl`) **first**.
  2. Optionally exports OTLP spans (`_build_otlp_trace_payload`) to hosted Langfuse (`https://jp.cloud.langfuse.com`) and shares the trace ID with LangChain callbacks.
  - **Why manual OTLP is kept:** `langfuse` v3 `start_as_current_span` lacks retrospective `start_time`/`end_time`.
- **Live verification (2026-12-20, `watsonx_v2_doc2`, trace `559fe4b29a0b4d618ae4a13b7f70683a`):** `GET /api/public/v2/observations` returned HTTP `200` with all **5** observations (`stage:generation` as `GENERATION` with `model="sensenova/sensenova-6.8-flash-lite"`, `usage={"input": 1994, "output": 291, "total": 2285}`, plus 4 `SPAN`s: `rag_v2_doc2`, `stage:retrieval`, `stage:context_assembly`, `stage:citation_validation`) and zero `observability_errors`. Note: Langfuse Cloud removed `GET /api/public/traces/{id}` on `2026-11-16` (HTTP 410).
- **Trace stages & error handling:** `v3_gated` adds a `sufficiency_gate` span recording `gate_p_sufficient` and `gate_tau`. Pre-pipeline errors (`held_out_locked`, `corpus_isolation_violation`, `benchmark_override_forbidden`, `qdrant_unavailable`, `collection_not_found`) emit fault-isolated error traces. Hosted export errors are isolated from responses (note: because local JSONL is written prior to hosted export, hosted export errors appear in the returned trace object, not the already-written JSONL line).

### 8.2 Security Safeguards (`src/techassist/observability/security.py`, `api/app.py`, `api/service.py`)
- **Secret redaction:** `TraceSanitizer` redacts env values (`FREELLMAPI_API_KEY`, `GEMINI_API_KEY`, `HF_TOKEN`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_PUBLIC_KEY`) and regex token patterns (`Bearer`, `sk-lf-`, `pk-lf-`, `sk-`, `hf_`, `AIza...`); `src/techassist/experiments/gemini_decisions.py` also redacts echoed API keys from provider errors.
- **Held-out scrubbing:** `redact_held_out_payload` scrubs `reference_answer`, `oracle_contexts`, `ground_truth`, `gold_answer`, `gold_contexts` for hosted telemetry.
- **Prompt injection defense:** `wrap_untrusted_excerpts` escapes `<untrusted_source_excerpts>` delimiters; `scan_for_prompt_injection` detects 5 rule categories (`instruction_override`, `system_prompt_exfiltration`, `credential_exfiltration`, `role_or_delimiter_escape`, `citation_bypass`).
- **Corpus isolation & held-out API lock:** Mismatched `suite_id` or `collection_name` overrides return HTTP `400`; `split="held_out"` returns HTTP `422`.
- **Citation & grounding safeguards:** Empty `included_chunks` short-circuits before generation; `UngroundedGenerationError` remains defense-in-depth; `[S#]` bounds checked strictly.

### 8.3 Cold/Warm Performance, Memory, and Concurrency
- **`v1_2_fixed`:** `~265 MiB` RSS, `~187 ms` cold, `23–25 ms` warm p50, `32 ms` p95 — easily fits on the 7.1 GiB host.
- **`v2_doc2` / `v3_gated` (TechQA 145k):** `+2,004–2,016 MiB` RSS (`2.2–2.55 GiB` peak), `47.6–53.1 s` cold BM25 load, `805–1,022 ms` warm uncached retrieval (`332 ms` cached); `v3_gated` adds 2 free-tier `gemini-decision-1` calls (`p95 ~40–50 s` each under quota pacing).
- **Phase 12 (TechQA 44k):** `+1,447.6 MiB` RSS, `28.55 s` cold BM25 load, `283.4 ms` warm p50.
- **Concurrency:** **Unverified under multi-user load.** On a 7.1 GiB CPU host with Qdrant capped at `2g`, running multiple uvicorn workers for V2/V3 is infeasible because each worker would duplicate the ~2 GiB in-memory BM25 index. External free-tier rate limits (`429`) further serialize `v3_gated` traffic.

### 8.4 Production Cost Estimates (Reference-Tier Projections)
- **Actual experimental spend:** **`$0.00`**.
- **Reference-tier assumptions (`reports/observability/phase7c_observability_report.json`):** generator input `$0.15 / 1M` tokens, generator output `$0.60 / 1M` tokens, judge input `$0.10 / 1M` tokens.
  - `v1_2_fixed` synchronous answer (`phase8c_query_engineering.json`): **`$0.000988 / answer`** (`$0.001394 / correct answer`).
  - `v2_doc2_P0` synchronous answer: **`$0.001011 / answer`** (`$0.001516 / correct answer`).
  - `Q3_multi_query` synchronous answer: **`$0.001207 / answer`** (`$0.002146 / correct answer`).
  - Asynchronous offline `gemini-decision-1` judge (`phase7b_semantic_evaluation.json`): **`$0.000370 / answer`** (keep strictly async).

---

## 9. Codebase Health and Simplification

### 9.1 Directory Structure and Verified Code Size

| Package | Files | Lines | Role |
|---|---:|---:|---|
| `src/techassist/evaluation/` | `27` | `13,865` | Active `phase9a_runner`/`judge_v2`/`metrics` + historical Phase 7–8 runners |
| `src/techassist/experiments/` | `12` | `6,209` | Historical EXP-01 & V2 Phase 3/5/6 scripts + `gemini_decisions.py` client |
| `src/techassist/llm/` | `9` | `3,867` | Active `adapter.py` + historical feasibility/reliability pilots |
| `src/techassist/ingestion/` | `7` | `2,774` | Docling/PyMuPDF/HTML/TXT parsers & OCR audit |
| `src/techassist/indexing/` | `8` | `2,581` | Active Qdrant, FastEmbed, Ollama Voyage, `TechnicalBM25Index`, rerankers |
| `src/techassist/observability/` | `9` | `2,488` | Active `tracer.py`, `security.py`, `models.py` + verification CLIs |
| `src/techassist/rag/` | `6` | `1,594` | Active shared pipeline, `v2_retrieval.py`, `prompts.py` |
| `src/techassist/datasets/` | `6` | `1,565` | Acquisition, checksums, splits, verification |
| `src/techassist/api/` | `5` | `1,284` | Active FastAPI app, schemas, `RAGService` |
| `src/techassist/benchmarks/` | `5` | `1,097` | Hardware benchmark runner & worker |
| `src/techassist/chunking/` | `4` | `964` | Tokenizers, boundary chunker, typed-element chunker |
| `src/techassist/retrieval/` | `1` | `350` | Experimental Phase 8C query engineering |
| `src/techassist/` (root) | `2` | `50` | `__init__.py`, `config.py` |
| **Total `src/techassist/`** | **`101`** | **`38,688`** | — |
| **Total `tests/`** | **`36`** | **`8,342`** | Offline unit/integration + 1 live marker |

### 9.2 Active Execution Path vs Archived Code
- Per `PROJECT_STATUS.md`, only **~24 files / ~5,740 lines (~15% of `src/`)** are reachable from the active serving path (`api.app` + `evaluation.phase9a_runner`).
- **Completed archiving:** `10` zero-reference CLI scripts (`5,679` lines) moved to `scripts/archive/` (`scripts/archive/manifest.json`); `24` historical Markdown reports moved to `reports/archive/` with symlinks at original paths (`reports/archive/manifest.json`); `57` raw JSON/YAML snapshots saved under `reports/archive/raw/` (`reports/archive/raw_manifest.json`).

### 9.3 Duplicated Logic, Pending Simplification, and Replacement Assessment
- **Duplicated logic:** Historical evaluation runners (`run_baseline_v0_v1.py`, `phase7b`, `phase8a`, `phase8b`, `phase8c`) repeat orchestration and report-writing boilerplate; legacy `judge.py` coexists with active `judge_v2.py`.
- **Pending simplification:** Archive superseded Phase 7B–8C runners once Genesis governance closes; remove or modernize deprecated `ragas_adapter.py` wrappers if Ragas is retired.
- **Framework replacement assessment:**
  - **LangChain / Qdrant:** Keep existing `QdrantVectorStore` and `RunnableLambda`. Retain custom `TechnicalBM25Index`, exact 24-candidate client RRF, sibling expansion, and provenance packing—no proven drop-in equivalent preserves rank/ID parity on frozen collections.
  - **DeepEval:** Do **not** install now; requires custom pinned-judge wrapper + human-validated parity pilot first.
  - **Langfuse SDK:** Keep hybrid OTLP + callback bridge because `langfuse` v3 lacks retrospective `start_time`/`end_time`.

---

## 10. Functional Verification and Governance

### 10.1 Latest Verified Offline Tests & Lint (Executed 2026-12-21)
```bash
uv run pytest -q -m 'not live_inference and not live_llm'
# -> 220 passed, 1 deselected, 8 warnings in 78.15s (0:01:18)
# (8 warnings are Ragas 0.4.4 / langchain-community deprecation warnings)

uv run ruff check src tests
# -> All checks passed!
```
- **Code coverage %:** Not measured (`pytest-cov` is not installed).

### 10.2 Live Integration Verification Results (2026-12-20..21)
- All `6` frozen V1.2 and V2 Qdrant collections live with expected point counts/dimensions (`5,968` / `6,383` / `145,159`).
- Ollama `voyage-4-nano:latest` live; FreeLLMAPI HTTP 200 on `sensenova-6.8-flash-lite`; hosted Langfuse verified (`jp.cloud.langfuse.com`, 5/5 observations).
- **Live `/ask` matrix (2026-12-20, `$0.00`):** `/health` ok; `/configs` hashes match 12/12 registry entries; `split="held_out"` rejected HTTP `422`; corpus isolation rejected HTTP `400`; bad collection override rejected HTTP `400`; canonical cache-key reuse confirmed; zero secret leaks.
- **Path B default smoke (2026-12-21, 7 queries, `pipeline_id`/`prompt_variant` omitted, `$0.00`):** `7/7` HTTP 200, all resolved to `v1_2_fixed + grounded_qa_v1_en`, **`0/3` CJK drift**, `0` invalid citations (`DEV_Q166` answered with caveat rather than abstaining—known `P0_en` limitation).
- **V3 live smoke (2026-12-21, 5 queries, `$0.00`):** `5/5` HTTP 200 (`DEV_Q218` `P=0.872` sufficient / 4 cites; `TRAIN_Q412` `P=0.164` gated / `skipped_llm_call=True`; `RB_Q002` `P=0.662` sufficient; `RB_Q089` `P=0.062` gated / `skipped_llm_call=True`; `0` invalid cites).

### 10.3 Known Bugs and Unresolved Architectural Issues
1. `v2_doc2` Redbooks `pdf_page_dedup=true` bypasses `max_per_doc=2` (all 8 chunks can come from 1 PDF).
2. `v1_2_fixed` BGE-512 truncates 3 long TechQA dev queries (`DEV_Q067`, `DEV_Q152`, `TRAIN_Q083`; HTTP `400 query_token_limit`).
3. `v2_doc2` / `v3_gated` 145k BM25 cold start (`47.6–53.1 s`) and `+2.0 GiB` RSS block multi-worker serving on the 7.1 GiB host.
4. `sensenova-6.8-flash-lite` hidden reasoning tokens exceed `max_tokens=1024` and outputs vary across reruns at `temperature=0.0` (`1/52` byte-identical).
5. Substantive answers with supplied evidence but zero valid citations still return `status="ok"` with empty `citations`.
6. Judge circularity (`gemini-decision-1` reranks, gates, and judges `v3_gated`) and wording drift (`−0.0151` to `−0.0413` on identical contexts).
7. Phase 12 whole-doc collection (`techqa_wholedoc_v3_1024d`) is built and deterministically evaluated but **not** wired into `api/` or judged end-to-end.
8. `.git/` directory is empty (`git log` reports `not a git repository`).

### 10.4 Genesis Task Status, Approved Decisions, and Restrictions (`.genesis/PLAN.md`, `.genesis/project.json`)
- **Plan approval:** Human approved `2026-12-14T22:36:41.614Z`.
- **Task counts (33 total):**
  - **Done (`25`):** `SPEC-1`, `TASK-SETUP-01`, `TASK-DATA-01`, `TASK-DATA-02`, `TASK-HW-01`, `TASK-LLM-01`, `TASK-BASE-01`, `TASK-EVAL-01`, `TASK-OBS-01`, `TASK-READY-01`, `TASK-READY-01B`, `TASK-READY-02`, `TASK-READY-03`, `TASK-READY-03B`, `TASK-READY-04`, `TASK-READY-05`, `TASK-READY-05B`, `TASK-BASE-02`, `TASK-EXP-01`, `TASK-FOUNDATION-01`, `TASK-V2-RESEARCH-01`, `TASK-V2-PHASE5-01`, `TASK-V2-PHASE6-01`, `TASK-V2-PHASE7A-01`, `TASK-V2-PHASE8B-01`.
  - **Rejected (`2`):** `TASK-V2-PHASE7B-01`, `TASK-V2-PHASE8A-01`.
  - **Paused (`1`):** `TASK-V2-PHASE8C-01` (independent review pending).
  - **Queued (`5`):** `TASK-PLAN-01`, `TASK-V2-PHASE7C-01`, `TASK-V2-PHASE7D-01`, `TASK-EXP-02`, `TASK-FINAL-01`.
- **Key accepted decisions:** `DECISION-90a0724d` (FreeLLMAPI/local), `DECISION-45261bcf` (V0/V1/V2 & governance), `DECISION-c0242d75` (LangChain/Langfuse/Ragas), `DECISION-557e95b3` (hardware/hosted Langfuse), `DECISION-a7a2494d` (`sensenova` + legacy `gemma` v1.1), `DECISION-4683125d` (`TASK-BASE-02` closure), `DECISION-5dab914f` (freeze model selection), `DECISION-PHASE7B-NO-PROMOTE` (do not promote V2). Phase 9A scope recorded as `KNOWLEDGE-849a2116`.
- **Restrictions:** Zero `held_out` access until human review + explicit authorization; zero paid API spend without approval; zero silent fallback; frozen `configs/*.yaml` and `P0` untouched.

### 10.5 Reproducibility Instructions
```bash
# 1. Install pinned environment & start Qdrant
uv sync --frozen
test -f .env || cp .env.example .env
docker compose up -d qdrant

# 2. Offline verification (no LLM/Qdrant network calls)
uv run pytest -q -m 'not live_inference and not live_llm'
uv run ruff check src tests

# 3. Start API (requires existing frozen Qdrant collections + FREELLMAPI_API_KEY;
#    v2_doc2/v3_gated also need Ollama voyage-4-nano:latest; v3_gated needs GEMINI_API_KEY)
uv run uvicorn techassist.api.app:app --host 127.0.0.1 --port 8000

# 4. Query fast default (v1_2_fixed + P0_en)
curl -X POST http://127.0.0.1:8000/ask -H 'content-type: application/json' \
  -d '{"question":"Which classification algorithms are available?","corpus_id":"ibm_watsonx_docs_qa_corpus"}'

# 5. Query opt-in high-precision mode (v3_gated, tau=0.35)
curl -X POST http://127.0.0.1:8000/ask -H 'content-type: application/json' \
  -d '{"question":"Why is MQ pattern showing 8.0.0.2 instead of 8.0.0.4?","pipeline_id":"v3_gated","corpus_id":"nvidia_techqa_rag_eval_corpus"}'
```

---

## 11. Current Progress and Remaining Roadmap

- **Finished:** Multi-format ingestion + selective OCR audit; frozen V0/V1/V1.2/V2 Qdrant collections; unified FastAPI/eval execution path; Phase 9A integrity fixes; locked `v1_2_fixed + P0_en` default; opt-in `v3_gated` (`τ = 0.35`) wiring; hosted Langfuse + canonical local JSONL observability; Phase 12 TechQA whole-doc build & deterministic eval; `220` offline tests & Ruff clean.
- **Incomplete:** Independent two-human reconciliation of the blinded 30Q passage-sufficiency packet (`reports/evaluation/dev_passage_blind_packet_30.md`) and 60-case judge calibration (`configs/benchmarks/judge_calibration_dev_60.v2.1.json`); Phase 12 end-to-end generation/judge evaluation; Genesis closure of paused/queued tasks.
- **Blocked:** `TASK-FINAL-01` (one-time `held_out` evaluation) is blocked on completed human review sign-off and explicit human authorization.
- **Unverified:** Multi-user concurrency under load; non-circular judge validation of `v3_gated` / Phase 12; test coverage %.
- **Is V2 (`v2_doc2`) ready for promotion?:** **NO.** Phase 9A official `n=48` correctness is lower than V1.2 (`0.7046` vs `0.7177`, 95% CI `[−0.0543, +0.0309]`), abstention F1 is lower (`0.2857` vs `0.3158`), 30Q draft nominal-hit insufficiency is `38.1%` vs `15.0%`, cold start is `47.6–53.1 s`, RSS is `+2.0 GiB`, and median retrieval is `~35×` slower.
- **Primary remaining bottlenecks:** (1) Unanswerable abstention calibration & small-`n` sampling variance (`dev60` vs `val60` AUROC `0.5737` vs `0.7812`); (2) lack of independent human ground truth / non-circular judge; (3) TechQA chunk fragmentation & V2/V3 RAM/latency footprint.
- **Recommended next task & acceptance criteria:** Complete independent two-human annotation of `reports/evaluation/dev_passage_blind_packet_30.md` (especially `PL30_03`, `PL30_12`, `PL30_27`–`PL30_30`) and adjudicate `configs/benchmarks/judge_calibration_dev_60.v2.1.json`. **Done when:** inter-annotator `κ` is recorded on disk, `judge_freeze.v2.yaml` status is promoted or explicitly kept provisional with known bias bounds, and a non-circular evaluation plan is approved.
- **Before V3 promotion & final project completion (`TASK-FINAL-01`):**
  1. Human review sign-off (above) + non-circular judge evaluation.
  2. Decide whether to evaluate Phase 12 whole-doc (`techqa_wholedoc_v3_1024d`) end-to-end against `v1_2_fixed + P0_en` and `v3_gated`.
  3. Freeze final candidate configs & ablation matrix (also resolve Redbooks `pdf_page_dedup` vs `max_per_doc=2` if V2/V3 is included).
  4. Obtain explicit human authorization for the one-time `held_out` run (`n=287`).
  5. Independently verify IBM Redbooks / TechQA source-document redistribution rights separate from benchmark licenses before external release.
- **Scope to drop (insufficient ROI):**
  - Installing DeepEval before human labels exist.
  - Introducing LangGraph (no measured multi-hop failure justifying graph overhead).
  - Further single-call prompt-wording tweaks for abstention (`P1`/`P2`/`P3` failed to replicate on validation).
  - Query rewriting / multi-query (`Phase 8C` raised cost/correct-answer with zero correctness gain).
  - Local CPU cross-encoder rerankers (`MiniLM`, etc. failed latency or `Hit@1` gates).
  - `TechManualQA` (source PDFs absent) and `ibm_techqa_full_optional` (unnecessary on 7.1 GiB host).

---

## 12. Independent Review Package

Minimum relative project paths required for another reviewer to independently verify the project's state, claims, and open issues:

| Category | Relative Path | Why It Matters |
|---|---|---|
| **Core Runtime** | `src/techassist/api/app.py` | FastAPI routes, HTTP error mapping (`400`/`422`/`429`/`502`/`503`/`504`), `/configs` exposure. |
| | `src/techassist/api/schemas.py` | Locked defaults (`v1_2_fixed`, `P0_en`), `v3_gated` enum, strict `split` literals blocking `held_out`. |
| | `src/techassist/api/service.py` | Shared `RAGService`, isolation guards, canonical cache-key dedup, pre-pipeline error traces. |
| | `src/techassist/rag/pipeline.py` | Unified V0/V1/V1.2/V2/V3 execution path, empty-context short-circuit, `chunk_and_index` guard. |
| | `src/techassist/rag/v2_retrieval.py` | `V3_GATE_TAU=0.35`, `sibling_budget` expansion, `gemini-decision-1` rerank/gate, error mapping. |
| | `src/techassist/rag/prompts.py` | Frozen `P0`, locked `P0_en`, rejected `P1`–`P3`, token packing, citation extraction, abstention regex. |
| | `src/techassist/indexing/rerankers.py` | Opt-in `section_priority`, `dedup_exact_text`, `preserve_distinct_same_page`, `respect_max_per_doc`. |
| | `src/techassist/indexing/technical_bm25.py` | In-memory BM25 index driving V2/V3/Phase 12 RAM & cold-start cost. |
| | `src/techassist/observability/tracer.py` | Local canonical JSONL + hybrid Langfuse OTLP bridge & `sufficiency_gate` span. |
| | `src/techassist/observability/security.py` | `TraceSanitizer`, held-out payload scrubbing, prompt-injection scan & delimiter escaping. |
| **Eval Harness** | `src/techassist/evaluation/phase9a_runner.py` | Shared-path evaluator enforcing API/eval parity and raw vs supplied evidence separation. |
| | `src/techassist/evaluation/judge_v2.py` | Strict `unscorable` handling, full context/supplied-count hashing, citation precheck. |
| | `src/techassist/evaluation/metrics.py` | Deterministic retrieval, citation coverage/precision, abstention P/R/F1 calculations. |
| | `src/techassist/evaluation/splits_guard.py` | Programmatic `held_out` lock. |
| **Frozen Configs** | `configs/llm_pin.yaml` | Pinned generator (`sensenova-6.8-flash-lite`, `allow_fallback=false`). |
| | `configs/judge_freeze.v2.yaml` | Provisional `gemini-decision-1` judge freeze, rubric SHA, thresholds. |
| | `configs/v0_naive.yaml`, `configs/v1_baseline.yaml`, `configs/v1.2_fixed.yaml`, `configs/v2_doc2.yaml` | Frozen pipeline definitions and hashes. |
| | `configs/collections.v1.2.yaml`, `configs/collections.phase9a.yaml` | Trusted Qdrant collection names, expected point counts, and config SHAs. |
| | `configs/datasets.v1.1.yaml`, `configs/observability.v1.yaml`, `docker-compose.yml`, `pyproject.toml` | Dataset isolation, Langfuse/JSONL policy, Qdrant memory/ulimit, locked dependency spec. |
| **Key Artifacts** | `reports/dataset_validation_v1.1.json`, `reports/hardware_benchmark.json` | Dataset counts/licenses/leakage audit and CPU/RAM host profile. |
| | `reports/baseline_v0_v1.json`, `reports/foundation_v1.2_rebaseline.json` | Historical V0/V1 baseline and V1.2 foundation repair verification. |
| | `reports/evaluation/phase7a_golden_dataset_audit.json`, `reports/evaluation/phase7a_judge_calibration_v2_1.json` | 1,085-question split audit and provisional 60-case judge calibration (`κ`). |
| | `reports/evaluation/phase7b_semantic_evaluation.json` | Historical V0–V2 comparison & Ragas `0/16` NaN failure record. |
| | `reports/evaluation/phase9a_full_dev_retrieval.json`, `reports/evaluation/phase9a_paired_analysis.json` | Official full-dev retrieval and shared-path 72Q paired analysis + failure taxonomy. |
| | `reports/evaluation/phase9b_sec_and_p3_official48.json`, `reports/evaluation/phase9c_val_p3_vs_p0.json` | `P3` dev48 gain vs untouched validation non-replication (basis for `P0_en`). |
| | `reports/evaluation/techqa_v3_stage1.json`, `techqa_v3_stage2_val60.json`, `techqa_v3_stage3_gate_val60.json`, `techqa_v3_tau_calibration_dev60.json` | Complete V3 Stage 1→3 + `dev60` `τ = 0.35` calibration record (under `reports/evaluation/`). |
| | `reports/evaluation/phase12_techqa_wholedoc_build.json`, `reports/evaluation/phase12_wholedoc_eval.json` | Experimental 44k whole-doc TechQA index build and deterministic/gate comparison. |
| | `reports/evaluation/dev_passage_blind_packet_30.md` | Blank blinded 30Q packet awaiting independent human annotation. |
| | `reports/observability/phase7c_observability_report.json` | Output-token hidden-reasoning audit and reference-tier cost assumptions. |
| | `reports/audit/phase9a_implementation_report.md`, `.genesis/PLAN.md` | Integrity audit trail and Genesis task/decision governance state. |
