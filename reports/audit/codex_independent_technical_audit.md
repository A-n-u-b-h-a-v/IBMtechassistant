# TechAssist AI — Independent Technical Audit

- **Audit Mode:** Strictly read-only investigation (zero production, experimental, or test files modified; zero reindexing; zero model installations; `held_out` locked; `\$0.00` paid inference).
- **Supporting Machine-Readable Artifact:** `reports/audit/codex_failure_attribution.json`
- **Confidence Taxonomy:** Every finding below is classified as **`CONFIRMED`** (directly verified in source code, live read-only Qdrant state, or cached evaluation artifacts), **`LIKELY`** (substantial converging evidence, not conclusively isolated), or **`UNVERIFIED`** (hypothesis requiring a targeted experiment).
- **Judge Caveat:** All semantic metrics (RAG Triad, correctness, technical completeness, citation support) come from provisional `gemini-decision-1` (`rubric v2.1`, calibrated against 60 AI-reviewed cases with `0/60` independent human labels).

---

## 1. Executive Technical Assessment

**Why higher `Hit@8` has not consistently translated into higher RAG Triad, correctness, completeness, or abstention scores (`CONFIRMED`):**

1. **Intra-Document Section Competition + Hard `max_per_doc` Eviction (`CONFIRMED`, Primary Cause):**
   In IBM Technotes (`TechQA`) and multi-section guides (`watsonx`), the user's question embeds closest to the **`Question`**, **`Overview`**, and **`Symptom`** chunks because those chunks mirror the user's phrasing. Under `max_per_doc=1` (Phase 7B `v2_candidate`) and even `max_per_doc=2` (Phase 8A `v2_doc2`), those problem-statement chunks occupy the allowed per-document slots and **systematically evict the `Answer`, `Cause`, and `Resolving the Problem` chunks** ranked immediately behind them.
   - Direct Qdrant dense-pool proof: on **`DEV_Q206`**, Voyage 4 Nano 1024d ranks all 4 chunks of gold doc `swg21672071.txt` in the **Top 5** (`rank 1=overview`, `rank 2=symptom`, `rank 3=cause`, `rank 5=resolving-the-problem`), yet `max_per_doc=2` keeps only `overview` + `symptom` and drops `cause` and `resolution`. On **`DEV_Q290`**, all 3 chunks of `swg21967756.txt` rank **`1=question`, `2=overview`, `3=answer`**; `v1_2_fixed` (uncapped) packs all 3 and scores **`0.940`** correctness, whereas `v2_doc2` (`max_per_doc=2`) evicts `answer` and abstains (**`0.694`**). On **`train_19`**, `v1_2_fixed` packs 7 chunks of the gold watsonx doc (`0.839`), whereas `v2_doc2` caps it at 2 chunks (`0.648`).
   - Document-level `Hit@8` counts a `Symptom`-only hit as `1.0`, masking complete loss of the actual answer passage.

2. **Stronger Retrieval Increases Plausible-Distractor Answering on TechQA Unanswerables (`CONFIRMED`):**
   On `n=48` official dev questions, `v1_2_fixed` still leads `v2_doc2` in provisional correctness (`0.7606` vs `0.7203`, `Δ = -0.0403`). **42% of that entire gap (`-0.8159 / 48 = -0.0170`) comes from a single unanswerable question (`DEV_Q166`)**: `v2_doc2` retrieved relevant WAS APARs mentioning MQ JCA Resource Adapter fix packs and gave a cited answer (`corr=0.158`), whereas `v1_2_fixed` abstained (`corr=0.974`). Across all 10 TechQA unanswerables, `sensenova-6.8-flash-lite` answers 5–7/10 whenever superficially related Technotes/APARs appear in context.

3. **Generator Limitations: Hidden Reasoning Burn & Spontaneous Language Drift (`CONFIRMED`):**
   `sensenova-6.8-flash-lite` exhibits a strong negative correlation between `completion_tokens` and `correctness` (`r = -0.6578` in `v1_2_fixed`, `-0.6705` in `Q1_det_norm`), burning 1,500–2,000+ opaque reasoning tokens on fragmented contexts before abstaining or degrading. Furthermore, this audit uncovered an **undocumented language-drift bug**: `sensenova-6.8-flash-lite` spontaneously answers English technical queries in **Simplified Chinese (CJK)** on 1–2/72 questions per run (`v1_2_fixed: train_19`; `v2_doc2: TRAIN_Q420, train_3`; `Q3_multi_query: DEV_Q077, TRAIN_Q212`).

4. **Production vs. Evaluation Architecture Divergence & Measurement Confounds (`CONFIRMED`):**
   The live FastAPI application (`src/techassist/api/service.py`) executes **only `v0_naive` and `v1_baseline`** (`BGE-small 384d + Qdrant/bm25`); it rejects `v1_2_fixed` with HTTP 400 and contains **zero** V2 components (`Voyage 4 Nano`, `TechnicalBM25`, `dedup_ranked_chunks`, `P1/P2`, `query_engineering`). Meanwhile, `judge_v2.py` silently converts missing dimension outputs into `0.0` with `eval_status="ok"`, `unsupported_claim_rate` is an answer-level faithfulness threshold rather than a claim-level metric, and Phase 7B historical V0/V1 comparison mixes bare reconstructed contexts with live wrapped compact-header contexts.

---

## 2. Actual Active Architecture

| Pipeline Stage | Active FastAPI Production Path (`src/techassist/api/service.py`) | Offline Experimental Evaluation Path (`phase7b`/`8a`/`8b`/`8c`) | Parity Status |
|---|---|---|---|
| **Entry & Routing** | `src/techassist/api/schemas.py:9,41–73` defaults to `v1_baseline`, `ibm_watsonx_docs_qa_corpus`, `interactive`. `service.py:55–61,163–196` loads `configs/collections.v1.1.yaml` only. `v1_2_fixed` is accepted by schema but rejected with HTTP 400. | Direct Python scripts loading `configs/collections.v1.2.yaml` and `configs/collections.v2_cand.yaml`. Bypass FastAPI completely. | **DIVERGENT (`CONFIRMED`)** |
| **Ingestion & Parsing** | V0: PyMuPDF; V1: audit-gated Docling + structured HTML/TXT/MD parsers (`src/techassist/ingestion/pipeline.py`, `parsers.py`). | `v1.2` / `v2_cand` indexes built with repaired `configs/ingestion.v1.2.yaml` (HTML `<dl>` preservation, title/breadcrumb injection). | **DIVERGENT (`CONFIRMED`)** |
| **Chunking** | `v1_baseline.yaml`: 448-token boundary-aware, 64 overlap, 512 hard max (`src/techassist/chunking/chunker.py`), no title/breadcrumbs. | `v1.2_fixed`: 448-token boundary-aware with `include_title_and_breadcrumbs: true`. Redbooks `v2_cand` also has typed-element chunks (`typed_element_chunker.py`), though `source_pages` is dropped at retrieval time. | **DIVERGENT (`CONFIRMED`)** |
| **Dense & Sparse Encoding** | `BAAI/bge-small-en-v1.5` (384d cosine) + `Qdrant/bm25` sparse (`src/techassist/indexing/embeddings.py`), SQLite-cached. | `v2_cand`: Local Ollama `voyage-4-nano` Q8_0 (1024d, `num_ctx=2048`, `truncate=False`, NFC + official prefixes) (`ollama_embeddings.py`) + in-memory `TechnicalBM25Index` (`technical_bm25.py`) rebuilt via full Qdrant scroll every run. | **DIVERGENT (`CONFIRMED`)** |
| **Retrieval & Fusion** | Qdrant server-side RRF (`prefetch_limit=24`, `top_k=8`) in `qdrant_index.py:340–380`. No dedup cap, no reranker, no query transform. | Deterministic client-side RRF (`k=60`, `dense=24`, `sparse=24`, fused pool=48) + `dedup_ranked_chunks(max_per_doc=1|2|3|None, pdf_page_dedup=is_pg, top_k=8)`. | **DIVERGENT (`CONFIRMED`)** |
| **Context Assembly** | `assemble_context()` (`prompts.py:165–204`), 3,000 BGE tokens, verbose headers (`compact_headers=False` in V1), `<untrusted_source_excerpts>` XML wrapper. | `assemble_context()` with `compact_headers=True`, 3,000 BGE tokens. Historical V0/V1 rows in Phase 7B reconstruct bare `[S#] text` without wrappers (`phase7b_semantic_eval.py:174`). | **PARTIAL (`CONFIRMED`)** |
| **Prompt & Generation** | `P0` (`grounded_qa_v1`, `prompts.py:18–36`) + `PinnedChatModel` (`sensenova-6.8-flash-lite`, `temp=0.0`, `max_tokens=2048`, `seed=42`, zero fallback). | Same `PinnedChatModel` (`sensenova-6.8-flash-lite`), testing `P0`, `P1`, `P2` (`prompts.py:63–106`) and `Q1`/`Q2`/`Q3` (`query_engineering.py`). | **SAME MODEL, DIFFERENT PROMPTS/FLOW (`CONFIRMED`)** |
| **Abstention & Citations** | Substring check `"INSUFFICIENT_EVIDENCE" in answer_text.upper()` and regex `\[S(\d+)\]` (`prompts.py:206–247`). Pure model discretion; no retrieval score gate. | Same substring/regex check, plus `deterministic_citation_precheck()` inside `judge_v2.py:28–46`. | **SHARED (`CONFIRMED`)** |
| **Observability** | Local JSONL + hosted Langfuse via `RAGObservabilityManager` (`pipeline.py:251–291,325–425`). Finalized only on success path. | Phase 8C Langfuse traces (`phase8c_query_eval.py:642–672`) emit retrospective retrieval-only spans, not live `/ask` execution. | **PARTIAL (`CONFIRMED`)** |

---

## 3. Verified Implementation Bugs, Ranked by Severity

| ID | Severity | Confidence | Location | Technical Defect & Verified Evidence |
|---|---|---|---|---|
| **BUG-01** | **Critical** | `CONFIRMED` | `src/techassist/api/schemas.py:9`, `service.py:55–61,163–196`, `app.py:95–115` | **Broken API Routing Contract & Production/Eval Divergence.** `AskRequest` advertises `pipeline_id="v1_2_fixed"`, but `RAGService` loads only `configs/collections.v1.1.yaml` (`v0_naive`, `v1_baseline`), raising `CorpusIsolationViolationError` (HTTP 400). None of V2 (`Voyage`, `TechnicalBM25`, `dedup_ranked_chunks`, `query_engineering`) exists in `ConfigurableRAGPipeline`. |
| **BUG-02** | **High** | `CONFIRMED` | `src/techassist/indexing/rerankers.py:60–75`, `phase8a_context_selection.py:221` | **Hard Per-Document Capping Evicts Answer/Cause/Resolution Chunks.** `dedup_ranked_chunks(max_per_doc=2)` keeps the top-2 scoring chunks per doc — typically `Question`/`Overview`/`Symptom` — and drops `Answer`/`Cause`/`Resolution` at rank 3+. Directly verified on `DEV_Q206`, `DEV_Q290`, and `train_19`. |
| **BUG-03** | **High** | `CONFIRMED` | `src/techassist/rag/prompts.py:18–28`, `src/techassist/api/service.py:317–342` | **Undetected Generator Language Drift (Simplified Chinese in English QA).** `sensenova-6.8-flash-lite` outputs Simplified Chinese on 1–2/72 English questions per arm (`train_19` in V1.2; `TRAIN_Q420`, `train_3` in V2 Max2; `DEV_Q077`, `TRAIN_Q212` in Q3). No prompt language constraint or response validator exists; Gemini judge scored Chinese `train_19` at `0.839`. |
| **BUG-04** | **High** | `CONFIRMED` | `src/techassist/evaluation/judge_v2.py:173–193` | **Silent Coercion of Missing Judge Scores to Valid Zeros.** `scores[dim] = 0.0 if val is None else float(val)` (L176) and `abst_cls = ... or "appropriate_answer"` (L178), followed unconditionally by `eval_status="ok"` (L193). Malformed/partial judge responses masquerade as valid `0.0` quality scores and valid non-abstentions. |
| **BUG-05** | **High** | `CONFIRMED` | `src/techassist/indexing/embeddings.py:204–211`, `qdrant_index.py:271–272,344–345`, `api/app.py:146–201`, `api/schemas.py:43` | **Unhandled HTTP 500 on Long Queries (>512 BGE Tokens).** `AskRequest.question` allows 2,000 chars, which can exceed 512 BGE tokens. `QdrantIndexer.retrieve()` runs dense encoding before sparse, raising `EmbeddingTruncationError`, which `app.py` does not catch. Caused 3/522 failures in historical V0/V1 dev runs. |
| **BUG-06** | **High** | `CONFIRMED` | `src/techassist/evaluation/phase7b_semantic_eval.py:135–200`, `run_baseline_v0_v1.py:1068–1073` | **Inconsistent Historical vs. Live Context Representation in Phase 7B.** `_load_verified_historical_traces()` reconstructs bare `[S1] text` strings (no compact headers, no `<untrusted_source_excerpts>` XML tags) from `included_chunk_texts` while live V1.2/V2 arms pass wrapped compact-header contexts to the judge and store raw Top-8 IDs. |
| **BUG-07** | **High** | `CONFIRMED` | `src/techassist/evaluation/phase8b_prompt_eval.py:99–135` | **Conflation of Document Hit with Sufficient Evidence in Failure Taxonomy.** `classify_failure_taxonomy()` labels any answerable question with `gold_in_assembled_context=True` + `abstained=True` as `"incorrect_abstention"` (L126–127), misattributing passage-missing context failures (`DEV_Q206`, `DEV_Q290`) to generator conservatism. |
| **BUG-08** | **Medium** | `CONFIRMED` | `src/techassist/evaluation/phase8a_context_selection.py:112–131`, `phase8c_query_eval.py:607` | **Misnamed `unsupported_claim_rate` Metric.** Computes `count(faithfulness < 0.67) / count(non-abstained scorable answers)` — an answer-level threshold rate whose denominator shifts with abstention rate, causing it to move opposite to mean faithfulness between P0 (`0.0833` at `faith=0.8679`) and P2 (`0.0714` at `faith=0.8341`). |
| **BUG-09** | **Medium** | `CONFIRMED` | `src/techassist/indexing/rerankers.py:48–58` | **PDF Dedup Early Return Bypasses Exact Dedup and `max_per_doc`.** When `pdf_page_dedup=True`, `dedup_ranked_chunks()` returns before exact text dedup and `max_per_doc`, silently dropping distinct chunks on the same PDF page and making `v2_max1`, `v2_max2`, and `v2_max3` 100% identical on Redbooks (`0.9006`). |
| **BUG-10** | **Medium** | `CONFIRMED` | `src/techassist/chunking/typed_element_chunker.py:511–513`, `qdrant_index.py:394–412`, `phase7b_semantic_eval.py:99–119` | **Multi-Page Provenance Dropped at Retrieval Time.** Typed chunks store `source_pages` and `page_span` in Qdrant, but retrieval conversion extracts only `meta.get("page")` (first page), breaking page-level recall/citation checks for multi-page tables/procedures. |
| **BUG-11** | **Medium** | `CONFIRMED` | `src/techassist/rag/prompts.py:165–204` | **Context Budget Accounting & First-Nonfit Break.** `assemble_context()` counts tokens with BGE WordPiece (not generator tokenizer), estimates separators as 2 tokens, adds `<untrusted_source_excerpts>` *after* the budget loop without re-enforcing `max_context_tokens`, breaks at first non-fit (skipping shorter later chunks), and appends the unclipped `chunk` object on single-chunk trim (L191–193). |
| **BUG-12** | **Medium** | `CONFIRMED` | `src/techassist/api/service.py:382–383`, `llm/adapter.py:198–231`, `api/app.py:171–178` | **Misleading API Evidence Fallback & Error Mapping.** `service.py:382` substitutes `retrieved_chunks` when `supplied_chunks` is empty; `adapter.py:228` wraps `APITimeoutError`, `APIConnectionError`, and 5xx `APIStatusError` in `RateLimitExhaustedError`, which `app.py:172` returns as HTTP 429 `rate_limit_exhausted`. |
| **BUG-13** | **Medium** | `CONFIRMED` | `src/techassist/indexing/technical_bm25.py:53–93`, `phase8a_context_selection.py:162–175` | **Non-Production In-Memory Technical BM25.** Rebuilt from scratch via full Qdrant scroll (`145,159` TechQA points) on every eval run; lacks stopword filtering and title/heading field boosting; emits sub-tokens alongside full tokens, inflating `dl` for identifier-dense chunks. |
| **BUG-14** | **Low** | `CONFIRMED` | `src/techassist/rag/prompts.py:213`, `phase8a_context_selection.py:215–219`, `api/app.py:85–93` | **Brittle Abstention Substring, Denominator Skew, Liveness-Only `/health`.** `prompts.py:213` flags any mention of `INSUFFICIENT_EVIDENCE` (including explanatory text); Phase 8A skips `gold_ctx_hits.append(0)` on `EmbeddingTruncationError`; `/health` does not probe Qdrant or Ollama. |

---

## 4. Component-Level Failure Attribution

### Aggregate Failure Attribution (`n=48` Official + `n=24` Provisional Redbooks)

| Arm | Official `n=48` (38 ans / 10 unans) | Answerable Abstentions (`FP`) | Of Which Gold Doc Packed (`Context/Section Loss` or `Abstention`) | Answerable No-Gold-Doc Yet Answered | Unanswerable Answered (`FN`, Distractor Over-Answering) | Provisional Redbooks `n=24` (21 ans / 3 unans) |
|---|---:|---:|---:|---:|---:|---|
| `v1_2_fixed` (uncapped) | `Corr=0.7606` | `7` | `5/7` | `7` | `5/10` | `Corr=0.8865`, `FP=0`, `FN=0`, `Abst F1=1.000` |
| `v2_max1` (`max_per_doc=1`) | `Corr=0.6742` | `11` | **`11/11`** (4 on watsonx!) | `6` | `6/10` | `Corr=0.9006`, `FP=0`, `FN=0`, `Abst F1=1.000` |
| `v2_max2_P0` (`max_per_doc=2`) | `Corr=0.7203` | `8` | `5/8` (0 on watsonx) | `5` | `6/10` | `Corr=0.9006`, `FP=0`, `FN=0`, `Abst F1=1.000` |
| `v2_max2_P2` (`P2` prompt) | `Corr=0.7120` | `3` | — | — | **`7/10`** | `Corr=0.8900`, `FP=1`, `FN=0`, `Abst F1=0.857` |

### 12-Checkpoint Trace of Representative Failed & Divergent Dev Questions (`CONFIRMED` via Live Read-Only Qdrant + Cached Traces)

1. **`DEV_Q206` (`techqa`, gold=`swg21672071.txt`) — `CONFIRMED` Intra-Doc Section Competition + Cap Eviction:**
   - **Checkpoints 1–3 (Source/Extract/Index):** Source Technote explicitly states the menu refers to a tool that "no longer exists." Extracted cleanly; `4` chunks indexed in `v2_cand`.
   - **Checkpoints 4–8 (Dense/RRF/Dedup):** In `v2_cand` dense search, all 4 gold chunks appear in Top 5: `rank 1 = overview (0.7213)`, `rank 2 = symptom (0.7020)`, `rank 3 = cause (0.6685)`, `rank 5 = resolving-the-problem (0.6060)`. `max_per_doc=1` keeps only `overview`; `max_per_doc=2` keeps `overview` + `symptom` and **evicts `cause` and `resolution`**.
   - **Checkpoints 9–11 (Pack/Generate/Judge):** Packed context lacks the Cause passage. Generator abstains in both `V1.2` (`corr=0.815`) and `V2_doc2` (`corr=0.562`). Note the judge asymmetry: identical abstention received `0.253` lower correctness in `V2_doc2`.

2. **`DEV_Q290` (`techqa`, gold=`swg21967756.txt`) — `CONFIRMED` Context-Induced Abstention from `max_per_doc=2`:**
   - **Checkpoints 1–4:** Question asks if monitored JBoss with ITCAM is supported as a Windows Service. All `3` indexed chunks rank Top 3 in `v2_cand` dense search: `rank 1 = question (0.7526)`, `rank 2 = overview (0.7349)`, `rank 3 = answer (0.7177)`.
   - **Checkpoints 8–10:** `V1.2` (uncapped) packs all 3 chunks (`ctxR=0.976`) and answers accurately: *"No, using a monitored JBoss Application Server with ITCAM for J2EE is not supported when running as a Windows service"* (`corr=0.940`). `V2_doc2` (`max_per_doc=2`) drops `answer` (`rank 3`), packs only `question` + `overview` (`ctxR=0.405`), and **abstains** (*"The excerpts include the question itself ([S1])..."*, `corr=0.694`).

3. **`DEV_Q166` (`techqa`, `is_unanswerable=True`) — `CONFIRMED` Distractor Over-Answering + Benchmark Label Ambiguity:**
   - **Checkpoints 1, 9–11:** Labeled unanswerable in TechQA (no single gold Technote), but the 801K-doc corpus contains WAS APARs (`swg1PI89985.txt`, `swg1PI06627.txt`, `swg1PI50816.txt`) detailing MQ JCA Resource Adapter versions shipped per WAS fix pack. `V1.2` abstained (`corr=0.974`), whereas `V2_doc2` retrieved those APARs (`ctxR=0.748`) and gave a substantive cited answer (*"not a single fixed version — it depends on the specific WAS release and fix pack level"*). Because `judge_v2.py:136` feeds `Is Unanswerable Ground Truth: True` to the judge, `V2_doc2` was penalized to `corr=0.158` (`Δ = -0.8159`, **42% of the entire `V1.2` vs `V2_doc2` official gap**).

4. **`TRAIN_Q398` (`techqa`, gold=`swg21681464.txt`) — `CONFIRMED` `max_per_doc=1` Eviction Repaired by `max_per_doc=2`:**
   - **Checkpoints 3–8:** `8` indexed chunks; `v2_cand` dense Top 3 are `rank 1 = problem (0.7375)`, `rank 2 = resolving-the-problem (0.6994)`, `rank 3 = cause (0.6901)`. `max_per_doc=1` dropped `resolving-the-problem`; `max_per_doc=2` retained it, lifting correctness from `0.499` (V1.2 abstained) to **`0.862`** (`+0.3629`).

5. **`train_19` (`watsonx`, gold=`9E2277EC...`) — `CONFIRMED` Multi-Section Doc Cap Loss + CJK Language Drift:**
   - **Checkpoints 3–10:** `21` indexed chunks; `14` appear in `v2_cand` dense Top 50 (`rank 2=overview`, `4=ensemble`, `5=choosing algorithm`, `9=runtime`). `V1.2` (uncapped) packed **7 chunks** of the gold doc and listed all algorithm classes (`corr=0.839`) — **but output the entire answer in Simplified Chinese (`根据提供的资料...`)**. `V2_doc2` answered in English, but `max_per_doc=2` capped it to 2 chunks, omitting algorithm families (`corr=0.648`).

6. **`train_26` (`watsonx`, gold=`F0035817...`, 245-chunk Glossary) — `CONFIRMED` `max_per_doc=1` Glossary Fragmentation:**
   - `v2_cand` dense ranks `time series model` (1), `univariate` (3), `multivariate` (4), `time series` (5). `max_per_doc=1` kept 1 entry and abstained (`faith=0.9613`, `corr=0.4271`); `max_per_doc=2` recovered definitions.

7. **`TRAIN_Q344` (`techqa`, `is_unanswerable=True`) — `CONFIRMED` Prompt `P2` Over-Answering on Identical Context:**
   - On byte-identical packed contexts with no gold doc, `V1.2` and `V2_doc2_P0` abstained (`corr=0.9682`), while `V2_doc2_P2` generated BPEDB tablespace instructions (`corr=0.1086`).

8. **`TRAIN_Q252` (`techqa`, gold=`swg21598779.txt`) — `CONFIRMED` Doc Hit Without Resolution:**
   - `v2_cand` dense ranks `question` (4), `answer` (6, 8), `cause` (10). `Q1_det_norm` flipped doc `Hit@8` to `True`, yet the generator still abstained on clustered ODM 8.7.0.1 resolution.

9. **`TRAIN_Q576` (`techqa`, gold=`swg27021012.txt`) — `LIKELY` 37-Chunk Matrix Fragmentation + Label Ambiguity:**
   - `37` indexed chunks (`21` in dense Top 50); `max_per_doc=2` keeps only 2/37 rows of a system-requirements matrix. Both `V1.2` (`corr=0.800`) and `V2_doc2` (`corr=0.550`) abstained.

10. **`TRAIN_Q024` (`techqa`, gold=`swg21996088.txt`) — `CONFIRMED` Dense Candidate-Pool Miss:**
    - `3` indexed chunks in `v2_cand`, **`0` hits in dense Top 50**. `V1.2` answered without the gold doc (`corr=0.564`); `V2_doc2` abstained (`corr=0.715`).

11. **`RB_Q013` & `RB_Q063` (`redbooks_eval_v1`) — `CONFIRMED` Assembly Loss (V1) & `prefetch_limit=24` Cutoff (V2):**
    - `RB_Q013` (page 163): V1 dropped page 163 during 3,000-token assembly (stopped at 2,739 tokens); V2 ranked page 163 at dense rank 2 and packed it cleanly.
    - `RB_Q063` (pages 54 & 165): In `v2_cand` dense search, page 165 is at **rank 5**, while page 54 is at **rank 34** — **outside `prefetch_limit=24`**, proving `prefetch_limit=24` truncates multi-page Redbooks evidence before fusion.

---

## 5. Cross-Triad and Cross-Version Analysis

### Matched Official (`n=48`: 30 TechQA + 18 watsonx) & Provisional Redbooks (`n=24`) Comparison

| Arm | Official `n` | Ctx Rel | Groundedness | Ans Rel | Correctness | Tech Comp | Cite Supp | TechQA `n=30` Corr | watsonx `n=18` Corr | Redbooks `n=24` Corr (Prov) | Official Abst F1 (TP/FP/FN) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `v0_naive` | 48 | 0.7728 | 0.8712 | 0.8666 | 0.6866 | 0.8218 | 0.8960 | 0.5585 | 0.9001 | 0.8448 | 0.2222 (3/14/7) |
| `v1_baseline` | 48 | 0.7849 | 0.8455 | 0.8657 | 0.7263 | 0.7804 | 0.8799 | 0.6139 | 0.9136 | 0.8834 | 0.3000 (3/7/7) |
| **`v1_2_fixed`** | **48** | **0.8142** | **0.8850** | **0.8725** | **0.7606** | **0.8012** | **0.9120** | **0.6635** | **0.9224** | 0.8865 | **0.4545 (5/7/5)** |
| `v2_max1` | 48 | 0.7449 | 0.8599 | 0.8420 | 0.6742 | 0.7348 | 0.9038 | 0.5932 | 0.8092 | **0.9006** | 0.3200 (4/11/6) |
| `v2_max2_P0` | 48 | 0.8074 | 0.8679 | 0.8616 | 0.7203 | 0.7717 | 0.9097 | 0.6240 | 0.8809 | **0.9006** | 0.3636 (4/8/6) |
| `v2_max3` | 48 | 0.8030 | 0.8524 | 0.8427 | 0.7013 | 0.7531 | 0.9072 | 0.6112 | 0.8515 | **0.9006** | 0.3810 (4/7/6) |
| `v2_max2_P1`* | 17* | 0.7459 | 0.8668 | 0.8414 | 0.6795 | 0.8242 | 0.9125 | 0.5495 | 0.9179 | — | 0.3636 (2/4/3) |
| `v2_max2_P2` | 48 | 0.8059 | 0.8341 | 0.8284 | 0.7120 | 0.7802 | 0.8861 | 0.5916 | 0.9127 | 0.8900 | 0.3750 (3/3/7) |
| `Q1_det_norm` | 48 | 0.8026 | 0.8666 | 0.8580 | 0.7137 | 0.7552 | 0.8979 | 0.6135 | 0.8809 | **0.9006** | 0.3636 (4/8/6) |
| `Q3_multi_query` | 48 | 0.7752 | 0.8522 | 0.8355 | 0.7013 | 0.7484 | 0.8951 | 0.6135 | 0.8476 | 0.8831 | 0.3636 (4/8/6) |

*\*`P1` was evaluated only on an enrichment-biased `n=17` diagnostic subset and cannot be compared directly to `n=48` totals.*

### Per-Question Correlations (`n=48` Official / `n=38` Answerable)

| Arm | `r(CtxR, Corr)` | `ρ(CtxR, Corr)` | `r(Faith, Corr)` | `r(PTok, Corr)` | `r(CTok, Corr)` | `r(Hit@8, CtxR)` (`n=38`) | `r(Hit@8, Corr)` (`n=38`) | `r(Prec@8, Corr)` (`n=38`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `v1_2_fixed` | 0.1599 | 0.2966 | **0.7363** | -0.2790 | **-0.6578** | 0.2749 | 0.4447 | 0.3805 |
| `v2_max1` | 0.1547 | 0.2924 | 0.5832 | -0.2342 | **-0.5265** | **-0.0189** | 0.2789 | 0.2789 |
| `v2_max2_P0` | 0.1289 | 0.3545 | 0.6160 | -0.3020 | -0.2807 | 0.3682 | 0.3187 | **0.4119** |
| `Q1_det_norm` | 0.0548 | 0.3068 | 0.6749 | -0.3327 | **-0.6705** | 0.0344 | 0.3165 | **0.4297** |

### Explaining All Five Observed Paradoxes (`CONFIRMED`)

1. **Why higher `Hit@8` lowered Context Relevance (`v1_2_fixed` → `v2_max1`):** `Hit@8` rose `0.7632 → 0.8421` (`n=38`), yet `r(Hit@8, CtxR)` collapsed to **`-0.0189`** and `CtxR` fell `-0.0693`. Forcing 8 unique documents (`max_per_doc=1`) packed 1 fragment of a gold doc plus 7 distractor docs — crashing watsonx correctness from `0.9224 → 0.8092` (4 FP abstentions on gold hits). Notice `r(Prec@8, Corr)` (`0.4119`–`0.4297`) outperforms `r(Hit@8, Corr)` (`0.3165`–`0.3187`) because **multi-chunk gold density** drives answerability.
2. **Why high Groundedness coexists with low Correctness:** An evidence-grounded abstention on an answerable question with incomplete context (`DEV_Q193`: `faith=0.9384, corr=0.4033`; `train_26`: `faith=0.9613, corr=0.4271`) is 100% faithful to the supplied context while failing to answer the user's question.
3. **Why better retrieval (`Voyage 1024d + TechBM25`, full dev `Hit@8` `0.6817 → 0.7297`, `p=0.023`) did not beat `V1.2` in correctness:** Three compounding factors: (a) `max_per_doc=2` evicted rank-3+ `Answer`/`Cause` chunks (`DEV_Q290`, `DEV_Q206`, `train_19`), (b) `DEV_Q166` alone caused `-0.0170` via unanswerable APAR answering, and (c) `V1.2` had zero per-doc cap, giving watsonx multi-chunk coverage (`0.9224` vs `0.8809`).
4. **Why `Q1_det_norm` improved `Hit@8` (`0.7895 → 0.8158`) without improving semantics (`Δ = -0.0066`):** Its single official packed-gold flip was `TRAIN_Q252`, where the retrieved chunk still lacked the clustered ODM 8.7.0.1 resolution, so the model still abstained.
5. **Why `P2` reduced FP abstentions (`8 → 3`) while degrading Groundedness (`0.8679 → 0.8341`):** `P2`'s "partial relevant evidence" instruction pushed the model to synthesize answers from tangential chunks on both unanswerables (`TRAIN_Q344`: `0.9682 → 0.1086`, FN rose `6 → 7`) and weak contexts, lowering TechQA correctness (`0.6240 → 0.5916`) even though it helped well-retrieved watsonx (`0.8809 → 0.9127`).

---

## 6. Retrieval and Chunking Diagnosis

- **Dense Embeddings (`CONFIRMED` Strong):** `voyage-4-nano` 1024d + `TechnicalBM25` delivers a statistically significant full-dev (`n=333`) improvement over `v1_2_fixed`: `Hit@1` **`0.4535 → 0.5405` (`+8.70 pp`)**, `Hit@8` **`0.6817 → 0.7297` (`+4.80 pp`, `p=0.0226`)**, `MRR@8` **`0.5259 → 0.6102` (`+8.43 pp`)**, with `0` long-query failures (`reports/experiments/v2_phase6_full_dev_report.md`).
- **Sparse Retrieval (`CONFIRMED` Architectural Debt):** `TechnicalBM25Index` adds `+2.10 pp` Hit@1 and `+2.65 pp` MRR@8 over `Qdrant/bm25` on TechQA (`0.5327` vs `0.5065` Hit@1), proving technical identifier preservation helps. However, it is currently an unindexed in-memory Python loop requiring a full Qdrant scroll (`technical_bm25.py:53–93`) and needs native Qdrant sparse indexing + field/section weighting before production use.
- **Chunking (`CONFIRMED` Structural Bottleneck, Not Extraction Failure):** Extraction preserved the answer text in all inspected Technotes and Redbooks. The bottleneck is **section-level fragmentation** (IBM Technotes split into `Overview`/`Question`/`Symptom`/`Cause`/`Resolution` chunks) combined with **retrieval-time section competition** where `Question`/`Symptom` outrank `Cause`/`Resolution` in cosine similarity.
- **Candidate Depth (`CONFIRMED` Trade-off):** Phase 5 (`reports/experiments/v2_phase5_research_report.md`) proved TechQA union pool recall rises from `0.7908` (`d=24`) → `0.8595` (`d=50`) → `0.8987` (`d=100`) → **`0.9183` (`d=200`)** at only `31 ms` p50, yet raw RRF `Hit@8` stays flat (`0.6569 → 0.6503`). Wider candidate pools only pay off when paired with **section-aware selection or a reranker**; without one, `d=24` misses multi-page evidence (`RB_Q063` page 54 at rank 34) while `d=100` dilutes unweighted RRF.

---

## 7. Generation and Abstention Diagnosis

### Current System Behavior Across All Six Evidence States (`CONFIRMED`)

| Evidence State | Actual Runtime Behavior (`src/techassist/rag/pipeline.py`, `prompts.py`) |
|---|---|
| **1. No relevant doc retrieved** | Still invokes LLM (`pipeline.py:305–320`); pure model discretion. In `v2_doc2`, answered `5` answerable official questions with zero gold doc in context. |
| **2. Relevant doc retrieved, answer passage absent** | Generator frequently abstains (`DEV_Q206`, `DEV_Q290`), or hedges with related symptoms (`TRAIN_Q398` under Max1). No mechanism to pull sibling `Cause`/`Answer`/`Resolution` chunks. |
| **3. Incomplete evidence** | Under `P0`, `sensenova-6.8-flash-lite` burns heavy hidden reasoning tokens (`r(CTok, Corr) = -0.6578`) and tends to abstain (`FP=7–8`). Under `P2`, answers partially but hallucinates/extrapolates (`faith -0.0337`). |
| **4. Contradictory / multi-version evidence** | Handled solely by generic prompt text; no version-conflict detection or metadata filtering. |
| **5. Answer absent from KB (unanswerable)** | No retrieval score threshold or deterministic refusal gate. On TechQA unanswerables (`n=10`), `v1_2_fixed` abstains on only `5/10`, `v2_doc2` on `4/10`, `P2` on `3/10`. On Redbooks unanswerables (`n=3`), all V1.2/V2 arms achieve `3/3` (`100%`). |
| **6. Complete supporting evidence** | Strong performance (`watsonx` `0.9224` in V1.2, `Redbooks` `0.9006` in V2), marred only by occasional CJK language drift (`BUG-03`). |

- **Abstention Mechanism (`CONFIRMED`):** 100% prompt-instructed model discretion. No application-level retrieval threshold, no entailment verifier, and a brittle substring detector (`"INSUFFICIENT_EVIDENCE" in answer_text.upper()`).
- **Pretrained Knowledge / Parametric Leakage (`LIKELY`):** Across `v1_2_fixed` and `v2_doc2`, 5–7 answerable questions without any gold document in packed context still received substantive answers, and 5–7/10 TechQA unanswerables received substantive answers (e.g., `TRAIN_Q344` under `P2`). While some cite superficially relevant corpus APARs (`DEV_Q166`), ungrounded extrapolations occur under `P2` (`faithfulness` drop).

---

## 8. Evaluation Correctness Findings

1. **Document-Level vs. Passage-Level Relevance (`CONFIRMED`):** `metrics.py:42–101` uses page-level targets for Redbooks and doc-level targets for TechQA/watsonx. On TechQA, `Hit@8` and `gold_in_assembled_context` credit a `Symptom`-only hit identically to a `Resolution` hit, invalidating doc-level hits as proof of sufficient context.
2. **Precision@K vs. Unique-Document Precision (`CONFIRMED`):** `metrics.py:84–85` correctly separates chunk-level `precision@k` from `unique_precision@k`, but for single-gold-doc questions `unique_precision@8` is mathematically capped at `0.125`.
3. **`unsupported_claim_rate` (`CONFIRMED` Defect — `BUG-08`):** Defined in `phase8a_context_selection.py:112–131` as `faithfulness < 0.67` over non-abstained answers, NOT claim-level verification. Must be renamed `low_faithfulness_non_abstained_rate` and reported with its denominator.
4. **Judge Missing-Output Coercion (`CONFIRMED` Defect — `BUG-04`):** `judge_v2.py:176–193` silently converts `None` scores to `0.0` with `eval_status="ok"`.
5. **Judge Calibration & Human Validation Gap (`CONFIRMED`):** `reports/evaluation/phase7a_judge_calibration_v2_1.json` has **`0/60` human-reviewed labels** (`44/60` synthetic diagnostic variants, `16/60` natural pilot outputs); natural `technical_completeness` Cohen's $\kappa = 0.333$ and natural `citation_support` $\kappa = 0.0$ (despite `0.8667` raw accuracy due to class imbalance). Ragas remains 100% provider-blocked (`16/16` null in Phase 7B). Historical Gemma Stage 3 (`102/288`) is a different judge and is properly kept separate.
6. **Cost Per Correct Answer (`CONFIRMED` Proxy):** `phase8c_query_eval.py:586–590` computes modeled reference-tier cost divided by `count(judge_correctness >= 0.70) / n` — a provisional thresholded proxy, not billed or human-verified cost.
7. **Cache Resume Identity (`CONFIRMED` Gap):** `phase8b_prompt_eval.py:69–96` has strong SHA-256 generation cache keys, but Phase 8A Stage 1 (`phase8a_context_selection.py:144`) caches by filename alone and judge JSONL resume trusts `(condition, suite, question_id)` without verifying packed-context or answer hashes.
8. **Denominators & Held-Out Isolation (`CONFIRMED`):** Official full dev is `482` (`333` answerable, `149` unanswerable) and Redbooks provisional is `40` (`33` answerable, `7` unanswerable); Phase 8A headings mistakenly wrote `n=422`/`100` (reconciled in Phase 8B closure). `held_out` remains strictly locked.

---

## 9. Application-Level Findings & Three-Level Evaluation Coverage

- **API Contract & Runtime Bugs (`CONFIRMED`):** `v1_2_fixed` returns HTTP 400 (`BUG-01`); queries >512 BGE tokens return unhandled HTTP 500 (`BUG-05`); timeouts/5xx map to HTTP 429 (`BUG-12`); empty `supplied_evidence` falls back to `retrieved_evidence` (`BUG-12`); `/health` checks process liveness only (`BUG-14`); no language-drift guard (`BUG-03`); traces finalize only on success (`pipeline.py:325–425`).

### Three-Level Evaluation Coverage Audit (`32` test files, `148` offline tests)

| Level | Area | Status | Concrete Evidence (`tests/`) |
|---|---|---|---|
| **Component** | Parsing, OCR & Chunking | **Thoroughly Tested** | `test_ingestion_pipeline.py` (8), `test_ocr_inspection.py` (2), `test_chunker.py` (2), `test_truncation_guard.py` (4), `test_foundation_repair_c1_c6.py` (10) |
| **Component** | Embeddings, Indexing & BM25 | **Thoroughly Tested** | `test_qdrant_indexing.py` (2), `test_corpus_readiness.py` (5), `test_v2_voyage_and_chunking.py` (3), `test_v2_phase5_bm25_and_chunking.py` (2) |
| **Component** | Rerankers & Query Engineering | **Partially Tested** | `test_v2_phase6_rerankers.py` (4), `test_phase8c_query_eval.py` (3); missing multi-page provenance & PDF-dedup edge tests |
| **Component** | Metrics, Judge & Cache | **Partially Tested** | `test_metrics_and_guards.py` (5), `test_phase7a_golden_and_judge.py` (7), `test_runner_cache_and_ragas.py` (4); missing tests for `judge_v2` `None`-score handling and language drift |
| **Pipeline** | Offline E2E & Prompt/Context Ablations | **Partially Tested** | `test_baseline_pipeline.py` (3), `test_phase7b_semantic_eval.py` (4), `test_phase8a_context_selection.py` (3), `test_phase8b_prompt_eval.py` (4); **zero** parity tests ensuring FastAPI `/ask` matches eval pipeline |
| **Pipeline** | Live E2E Retrieval-to-Generation | **Partially Tested** | Marked `@pytest.mark.live_llm` (1 deselected in offline CI); no passage-level sufficiency test suite |
| **Application** | FastAPI Contracts, Isolation & Errors | **Partially Tested** | `test_api_qa_e2e.py` (7); does **not** test `v1_2_fixed` routing (`BUG-01`), >512-token query 500 (`BUG-05`), or timeout->429 (`BUG-12`) |
| **Application** | Security & Prompt Injection | **Partially Tested** | `test_prompt_injection.py` (4) + Phase 8B component diagnostic; no adversarial HTTP API fuzzing |
| **Application** | Observability & Tracing | **Partially Tested** | `test_observability.py` (4), `test_phase7c_observability.py` (2); no failure-path trace finalization tests |
| **Application** | Concurrency, Load, Multi-Turn & Auth | **Untested** | Zero load/concurrency tests, zero multi-turn conversation tests, zero production latency/RAM soak tests |

---

## 10. What Is Already Working and Should Remain Unchanged

1. **Frozen `voyage-4-nano` 1024d Q8_0 Local Embeddings (`CONFIRMED`):** Verified `+8.70 pp` Hit@1 and `+4.80 pp` Hit@8 (`p=0.0226`) over BGE-small on full dev (`n=333`), zero long-query failures (`num_ctx=2048`), unit L2-normalized, NFC-clean, SQLite-cached, `\$0.00`. Do not re-open embedding model selection.
2. **Repaired `v1.2` Ingestion & Breadcrumb Metadata (`CONFIRMED`):** Preserves HTML `<dl>`, document titles, and heading breadcrumbs; lifted V1 → V1.2 official correctness `0.7263 → 0.7606`.
3. **Deterministic Client-Side RRF (`k=60`) & Strict Model Pinning (`CONFIRMED`):** Zero silent fallback, exact model-ID verification, SQLite caching, circuit breakers, and held-out isolation gates work reliably.
4. **Canonical Local JSONL + Hosted Langfuse Observability (`CONFIRMED`):** 8/8 hosted traces verified; no second observability framework needed.
5. **Separated Official vs. Provisional Redbooks Reporting (`CONFIRMED`):** Prevents provisional Redbooks gains (`0.9006`) from masking official TechQA regressions.

---

## 11. Which Proposed Optimizations Are Justified

*(HyDE is excluded entirely per audit mandate.)*

| Improvement | Verdict | Verified Problem Addressed & Supporting Evidence | Expected Benefit, Limitations & Implementation Cost |
|---|---|---|---|
| **1. Section-Aware Sibling / Resolution Expansion (Targeted, NOT Blind Append)** | **HIGH PRIORITY — JUSTIFIED (`CONFIRMED`)** | Fixes `BUG-02`: `DEV_Q206`, `DEV_Q290`, `TRAIN_Q398`, `TRAIN_Q252` where `Question`/`Symptom`/`Overview` chunks crowd out `Cause`/`Answer`/`Resolution` chunks from the same gold doc. | **Benefit:** Directly recovers missing answer passages without adding cross-doc distractors (unlike blind append-only, which regressed `TRAIN_Q331`). **Cost:** Low — fetch sibling chunks matching `section in {answer, cause, resolving-the-problem}` or next chunk from Top-2 retrieved docs only, inside existing 3,000-token budget. |
| **2. Adaptive / Corpus-Aware Per-Doc Cap (`watsonx` uncapped or `max=4`, `TechQA` section-paired `max=3`)** | **HIGH PRIORITY — JUSTIFIED (`CONFIRMED`)** | Fixes `train_19` (`0.839 → 0.648`), `DEV_Q290` (`0.940 → 0.694`), and `v2_max1` watsonx crash (`0.9224 → 0.8092`). | **Benefit:** Restores multi-section coverage while preventing one 37-chunk doc from consuming all 8 slots. **Cost:** Trivial (`rerankers.py`). |
| **3. Native Qdrant Technical BM25 (Productionizing `TechnicalBM25Index`)** | **JUSTIFIED (`CONFIRMED`)** | Fixes `BUG-13`: preserves `+2.10 pp` Hit@1 / `+2.65 pp` MRR@8 gain over `Qdrant/bm25` without scrolling 145K points into RAM; add stopword filtering + title/heading boost. | **Benefit:** Production-ready sub-50ms hybrid retrieval with technical-identifier precision. **Cost:** Medium (one-time sparse-vector upsert into existing `v2_cand` collections or a clean sparse field). |
| **4. Stronger Reranking — Hosted `Gemini Decisions` (or GPU/Faster Reranker) on Deeper Pools (`d=50`)** | **JUSTIFIED WITH LATENCY TRADE-OFF (`CONFIRMED`)** | Phase 5/6 proved `Gemini_Decisions_free` lifted `V2 RRF@24` Hit@1 **`0.5263 → 0.7105` (`+18.42 pp`)** and MRR@8 **`0.6368 → 0.7456`**, while `d=50` raises TechQA union pool recall `0.7908 → 0.8595` and captures `RB_Q063` page 54 (rank 34). | **Benefit:** Solves ranking/section competition when scoring `Answer`/`Cause` chunks above `Symptom` chunks. **Limitation:** Uncached `Gemini_Decisions_free` latency is `1,630 ms` p50 (`56 s` p95 tail); requires explicit latency-budget approval + timeout fallback to RRF. |
| **5. Local Cross-Encoder Rerankers (`Ettin-150M`, `Qwen3-Reranker-0.6B`, `BGE-Reranker-v2-m3`)** | **CONDITIONALLY JUSTIFIED ONLY ON GPU / ACCELERATED HARDWARE (`CONFIRMED`)** | Not rejected solely for `>500 ms` latency — rejected on *current CPU* because Phase 6 already measured `Ettin-32M` (`2.49 s`, Hit@1 dropped `0.5789 → 0.5000`), `Ettin-68M` (`7.23 s`, Hit@8 dropped `0.7368 → 0.6579`), and `MiniLM-L6-v2` (`3.25 s`, flat Hit@1), while `Ettin-150M`, `BGE-Reranker-v2-m3`, and `Qwen3-0.6B` extrapolate to **`15–30+ s/query`** on CPU. | **Benefit:** `BGE-Reranker-v2-m3` or `Qwen3-0.6B` are strong candidates *if* GPU inference is added later. **Limitation:** Unviable on current CPU-only box (`7–30s/query` and `Ettin-32M/68M` degraded official Hit@1/Hit@8). |
| **6. Evidence-Sufficiency & Abstention Calibration (Deterministic Gate + Language Guard)** | **HIGH PRIORITY — JUSTIFIED (`CONFIRMED`)** | Fixes `BUG-03` (CJK drift), `BUG-14` (substring sentinel), and TechQA unanswerable `FN=6/10` (`Abst F1=0.3636`). | **Benefit:** Adds explicit English-language constraint to `P0`, calibrates a retrieval/reranker confidence abstain threshold on dev, and avoids `P2`'s faithfulness regression. **Cost:** Low. |
| **7. Better Metadata Utilization (Preserve `source_pages` + Section Metadata in Ranking/Headers)** | **JUSTIFIED (`CONFIRMED`)** | Fixes `BUG-10` and enables section-aware selection (`Cause`/`Answer`/`Resolution` vs `Symptom`/`Question`) and version-aware headers. | **Cost:** Low (metadata already exists in Qdrant payloads). |
| **8. Context Ordering (Group Same-Doc Chunks in Logical Document Order)** | **LIKELY JUSTIFIED (`LIKELY`)** | Currently chunks from the same doc appear scattered by RRF score (e.g., `[S1]` and `[S6]`), fragmenting procedures and increasing generator reasoning-token burn. | **Benefit:** Coherent reading order (`Overview → Cause → Resolution`) within the same token budget. **Cost:** Trivial. |
| **9. Stronger Generator (Bounded Comparative Probe Only)** | **JUSTIFIED AS DIAGNOSTIC (`LIKELY`)** | `sensenova-6.8-flash-lite` shows CJK drift (`BUG-03`), `r(CTok, Corr) = -0.66`, and `5–6/10` TechQA unanswerable FN. | **Benefit:** Isolates how much remaining error is generator-limited vs context-limited after fixing `BUG-02`. **Constraint:** Free-tier only (`\$0.00`), only after context-selection fix. |

---

## 12. Which Proposed Optimizations Are Unnecessary (or Already Falsified)

| Improvement | Verdict | Measured Evidence Against Adoption |
|---|---|---|
| **1. Unconditional Parent-Child Retrieval** | **REJECTED (`CONFIRMED`)** | Already tested in V2 Phase 3/4 and rejected due to measured retrieval/context regression; inflates context with irrelevant sibling text. |
| **2. Blind Adjacent-Chunk Expansion** | **REJECTED (`CONFIRMED`)** | Blinded 12-pair dev review (`techassist-append-blind-review.json`): **`0` wins, `11` ties, `1` regression (`TRAIN_Q331`)**, `+337` tokens/query. Replace with *section-targeted* sibling expansion only. |
| **3. LLM Query Rewriting (`Q2`) & Multi-Query (`Q3`)** | **REJECTED (`CONFIRMED`)** | Phase 8C measured `Q2` screen Hit@8 regression (`0.7895 → 0.7368`) and `Q3` official correctness regression (`0.7203 → 0.7013`), `CtxR` drop (`0.8074 → 0.7752`), and `2–3x` retrieval/LLM cost. |
| **4. Deterministic Query Normalization (`Q1`) as Default** | **DEFER / LONG-QUERY GUARD ONLY (`CONFIRMED`)** | Official correctness slightly regressed (`0.7203 → 0.7137`). Useful **only** as a >512-token long-query fallback for `BGE` (`BUG-05`), not as a default rewrite for `Voyage` (`num_ctx=2048`). |
| **5. `P2` Prompt Variant** | **REJECTED (`CONFIRMED`)** | Lowered groundedness (`0.8679 → 0.8341`), citation support (`0.9097 → 0.8861`), and TechQA correctness (`0.6240 → 0.5916`) via over-answering unanswerables (`TRAIN_Q344`). |
| **6. Full-Corpus Re-Chunking / Reindexing Right Now** | **UNNECESSARY NOW (`CONFIRMED`)** | Extraction and indexing already preserve answer passages (`DEV_Q206`, `DEV_Q290`, `TRAIN_Q398` are all in dense Top 5!). Reindexing before fixing `BUG-01`, `BUG-02`, and `BUG-04` wastes hours without solving the bottleneck. |
| **7. Reducing Fixed `K=8` Merely to Save Tokens** | **REJECTED (`CONFIRMED`)** | Relevant evidence is not concentrated exclusively at rank 1–3 (`TRAIN_Q252` at ranks 4/6/8/10; `RB_Q063` at ranks 5/34). Keep `K=8` (or adaptive `K` within 3,000 tokens once section-grouped). |
| **8. Weighted RRF Without Reranker / Deeper Unfiltered RRF (`d=100/200`)** | **UNNECESSARY ALONE (`CONFIRMED`)** | Phase 6 showed `RRF@100` slightly regressed `Hit@8` vs `RRF@24` (`0.7237` vs `0.7297`) when no reranker filters the wider pool. |
| **9. HyDE** | **EXCLUDED** | Excluded entirely by audit policy and governance (risk of hallucinated technical parameters/codes). |

---

## 13. Prioritized Corrective Roadmap

1. **P0 — Unify Production & Evaluation Pipelines + Fix Critical Runtime Bugs (`BUG-01`, `BUG-03`, `BUG-05`, `BUG-12`, `BUG-14`):**
   - Load versioned collection registries (`v1.1`, `v1.2`, `v2_cand`) cleanly in `RAGService`; wire the winning V2 retrieval/context path into `ConfigurableRAGPipeline` so FastAPI `/ask` and evaluation execute identical code.
   - Add an explicit English-language instruction to `P0` + response-level CJK/language-drift detector (`BUG-03`).
   - Map `EmbeddingTruncationError` to structured HTTP 400 (or route long queries cleanly) (`BUG-05`), separate `APITimeoutError`/5xx from HTTP 429 (`BUG-12`), and remove the `supplied_evidence` fallback mask (`BUG-12`).
2. **P0 — Repair Evaluation Integrity (`BUG-04`, `BUG-06`, `BUG-07`, `BUG-08`, `BUG-10`):**
   - Fix `judge_v2.py` so missing dimension outputs set `eval_status="unscorable"` instead of `0.0` + `"ok"`.
   - Rename `unsupported_claim_rate` to `low_faithfulness_non_abstained_rate` with explicit denominator.
   - Preserve `source_pages` in `RetrievedChunk` conversion (`BUG-10`).
   - Enforce strict SHA-256 cache keys (including packed context + answer + rubric hash) on all resume caches.
3. **P1 — Fix Context Selection & Intra-Doc Section Competition (`BUG-02`, `BUG-09`, `BUG-11`):**
   - Replace hard `max_per_doc=2` with **section-aware sibling pairing** (when a `Question`/`Symptom`/`Overview` chunk from a Top-2 doc is selected, co-select its `Cause`/`Answer`/`Resolution` sibling) + corpus-aware cap (`watsonx` cap=4, `TechQA` cap=3) + logical in-doc chunk ordering.
   - Fix `dedup_ranked_chunks` PDF branch so exact text dedup runs and distinct multi-chunk pages aren't silently dropped.
   - Fix `assemble_context()` to account for XML wrapper tokens before budget exit and skip-not-break on oversized chunks.
4. **P1 — Calibrate Abstention & Human-Verify a Small Passage-Level Gold Audit Set:**
   - Perform independent human review on a bounded 30–50 case subset (including `DEV_Q166`, `DEV_Q206`, `DEV_Q290`, `TRAIN_Q344`, `TRAIN_Q576`) to separate *passage-sufficient* vs *passage-missing* vs *truly unanswerable*.
   - Test a deterministic retrieval/reranker confidence abstention gate on TechQA unanswerables without degrading answerable recall.
5. **P2 — Productionize Technical BM25 & Evaluate `d=50` + Reranking (`BUG-13`):**
   - Move `TechnicalBM25` into native Qdrant sparse vectors with stopword filtering and title/heading boosts.
   - Test `d=50` + `Gemini Decisions` reranking (with timeout fallback to RRF and explicit latency-budget sign-off) on top of the fixed section-aware context selector.

---

## 14. Smallest Controlled Experiments Required to Validate Recommendations

| Exp | Hypothesis | Exact Controlled Comparison | Sample & Cost | Pass Criterion |
|---|---|---|---|---|
| **EXP-A1** | Section-aware sibling pairing + corpus-aware cap (`TechQA=3`, `watsonx=4`) + in-doc ordering resolves the `V2` vs `V1.2` correctness gap. | `v1_2_fixed` vs `v2_doc2` vs `v2_section_aware` on identical `v2_cand` index, `P0` (+ English guard), `sensenova-6.8-flash-lite`. | `n=48` official + `n=24` Redbooks (`\$0.00`; 72 gen + 72 judge calls). | Beats `v1_2_fixed` (`0.7606`) on official correctness AND recovers `DEV_Q206`, `DEV_Q290`, `train_19` with zero CJK drift and `groundedness >= 0.87`. |
| **EXP-A2** | Retrieval-score abstention threshold reduces TechQA unanswerable `FN` (`6/10`) without raising answerable `FP`. | Threshold sweep on `n=482` dev retrieval scores (zero LLM calls), then validate top 1 threshold on `n=48` official. | `\$0.00` (offline sweep + <=10 gen calls). | Official `Abst F1 > 0.55` (vs `0.4545` V1.2 / `0.3636` V2) with `<=1` new answerable FP. |
| **EXP-A3** | `d=50` + `Gemini Decisions` reranker + section-aware context selection reaches the V2 `80–85%` Hit@8 target AND improves semantic correctness. | `v2_section_aware (RRF@24)` vs `v2_section_aware + Gemini Rerank (d=50)` with 5s timeout fallback. | `n=48` official + `n=24` Redbooks (`\$0.00`, cached where identical). | Official `Hit@8 >= 0.82` AND paired correctness `Δ > +0.03` with `groundedness >= 0.87`. |
| **EXP-A4** | FastAPI `/ask` parity & regression verification. | Replay 10 dev queries through `TestClient(/ask)` vs offline runner. | `\$0.00` (offline/mocked + 3 live smoke). | 100% identical retrieved chunk IDs, packed context hashes, and structured error codes for `>512`-token queries and timeouts. |

---

## 15. Unresolved Uncertainties and Missing Evidence

1. **Zero Independent Human Validation (`UNVERIFIED`):** All semantic scores (`0.7606` V1.2, `0.7203` V2 Max2, `0.9006` Redbooks) rely on provisional `gemini-decision-1` calibrated on `0/60` human-verified labels (`κ=0.333` on natural completeness, `κ=0.0` on natural citation support). True human-judged correctness and faithfulness remain unmeasured.
2. **Passage-Level Sufficiency Ground Truth (`UNVERIFIED`):** TechQA and watsonx provide document-level gold IDs only, not passage-level entailment spans. Across the 7–8 answerable FP abstentions, we directly verified passage loss on `DEV_Q206` and `DEV_Q290`, but an exhaustive human passage-sufficiency audit of all remaining cases (`DEV_Q158`, `TRAIN_Q576`, etc.) has not been performed.
3. **True Prevalence of `judge_v2` Silent-Zero Coercions in Historical Runs (`UNVERIFIED`):** Cached judge JSONL files save final coerced floats (`0.0`) without preserving raw API responses, so we cannot retroactively confirm how many historical `0.0` scores were true zeros vs silent `None` coercions (`BUG-04`).
4. **Hidden Reasoning-Token Accounting (`UNVERIFIED`):** `sensenova-6.8-flash-lite` reports `reasoning_tokens=None` while returning ~1,000–1,444 `completion_tokens` for ~200–350 visible tokens. Whether reasoning-token exhaustion causes subtle answer truncation even when `finish_reason="stop"` is inferred (`LIKELY`), not confirmed by provider telemetry.
5. **Production Concurrency, Latency Under Load & Multi-Turn Behavior (`UNVERIFIED`):** No concurrent load test has measured Qdrant + Ollama `voyage-4-nano` + `TechnicalBM25` RAM/latency behavior under simultaneous FastAPI requests.
6. **Held-Out Generalization (`UNVERIFIED`):** `held_out` remains properly locked; dev and validation splits have already been inspected across Phases 5–8C, so all dev deltas are exploratory until final locked evaluation.
