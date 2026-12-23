# Product specification — TechAssist

> Status: draft v2, revised per human review 2026-12-05. Not approved. A coding agent must not implement product code until this specification is approved through Genesis.

## Problem

TechAssist AI is a complete evaluation-driven RAG engineering project that progressively investigates, measures and improves every major component of the RAG lifecycle. It is not merely a naive RAG application with an evaluation harness. Starting from IBM technical documentation and QA benchmark datasets, the project delivers the measurable engineering journey from naive RAG to an advanced RAG system whose architecture emerges from controlled experiments — never predetermined.

## Users

Primary: engineering team (project owner). The product's value is a governed, reproducible, evidence-driven RAG engineering case study with defensible metrics. Secondary persona: IBM technical support engineers querying WebSphere, DataPower, DB2 documentation with cited answers.

## Functional requirements

FR-1: Dataset acquisition, validation, versioning and provenance for all investigated datasets, including validated counts, licenses, checksums, overlap/duplicate and malformed-record checks, and reference evidence mappings.

FR-2: Ingestion of PDF, TXT, HTML and Markdown documents with configurable parsing.

FR-3: Document parsing with layout analysis and evidence preservation (headings, tables, code blocks, captions, page references); selective OCR within experimental scope, gated by a native-text availability audit.

FR-4: Configurable chunking with fixed-token, recursive, semantic, hierarchical, structure-aware and late-chunking strategies available as experimental candidates.

FR-5: Configurable embedding and indexing (model, dimension, metric, index type), using local embedding models wherever practical.

FR-6: Reproducible naive RAG pipeline (retrieve → augment → generate) with pinned configuration and citations to source passages.

FR-7: Grounded answer generation with verifiable citations (document, chunk, page).

FR-8: Separate benchmark suites and frozen development/validation/held-out evaluation splits, frozen before any optimization, with stable source evidence identifiers preserved across parsing and chunking experiments.

FR-9: Independent retrieval evaluation and independent generation evaluation, plus end-to-end diagnosis; closed-book, oracle-context and naive RAG conditions to separate retrieval limitations from generation limitations.

FR-10: End-to-end observability: per-call model identity, parameters, tokens, latency and cost; experiment-level tracking of configuration, dataset version and evaluation version.

FR-11: Failure classification and root-cause analysis that distinguishes infrastructure/inference failures from answer-quality failures, with a recorded failure taxonomy.

FR-12: Controlled optimization experiments under the experimental governance protocol: observed limitation or testable hypothesis, supporting evidence, experimental configuration, dataset and evaluation versions, model and parameter pins, before/after measurements, quality and performance trade-offs, regression analysis, and adoption/rejection decision. One major variable at a time where practical; negative results preserved.

FR-13: Evidence-based advanced RAG architecture emerging from experimental results rather than predetermined.

FR-14: Performance and scalability engineering: throughput, memory, index size and latency distributions.

FR-15: Automated regression testing and regression gates tied to the frozen evaluation version.

FR-16: Final held-out evaluation, ablation studies and a technical engineering case study with defensible metrics.

## Non-functional requirements

NFR-1: Cost discipline — development and evaluation default to free or local resources (FreeLLMAPI gateway, local embeddings/reranking, Ollama as optional offline candidate). No paid API usage without separate explicit human approval.

NFR-2: Evaluation integrity — verifiable model pinning, consistent generation parameters, no silent cross-model fallback, rate-limit-aware execution, complete inference observability. Advertised free quotas are not assumed available until verified through actual inference tests.

NFR-3: Reproducibility — every reported number is regenerable from pinned configuration, dataset version and evaluation version; evaluation methodology is frozen per evaluation version and never changed merely to improve reported scores.

NFR-4: Offline Ollama inference is a candidate capability subject to hardware and model feasibility, not a guaranteed feature.

NFR-5: Benchmark isolation — benchmark questions and reference answers are never indexed as knowledge documents; benchmark suite and split definitions are versioned artifacts.

NFR-6: Data integrity — dataset validation results (counts, checksums, licenses, overlaps, duplicates, malformed records, evidence mapping) are recorded per dataset version; datasets are versioned artifacts and never edited silently.

## Constraints

C-1: Evidence-driven architecture — no advanced RAG technique is introduced without a recorded, measured failure or testable hypothesis; the final architecture emerges from experiments (project invariant).

C-2: Dataset licenses are recorded at acquisition and use complies with each license (TechManualQA datasets: CC BY 4.0).

C-3: Free LLM quotas are not assumed available until verified through actual inference tests. Baseline LLM selection requires a recorded feasibility assessment (available providers, model quality, context windows, free quotas, usage restrictions, structured-output support, model-pinning capabilities) as a Genesis architectural decision record.

C-4: Minimal spend — free and local resources first; paid API calls require separate explicit human approval.

C-5: During discovery, specification and planning phases, no product implementation code (Genesis phase instruction).

## Non-goals

NG-1: Full image understanding and multimodal reasoning are not required for v1. Document intelligence is NOT excluded: layout, tables, headings, code blocks, captions, page references and selective OCR remain in experimental scope, and native PDF text availability is audited before deciding whether OCR is required.

NG-2: No production support chatbot for external end users in v1; the deliverable is the engineering case study and governed system.

NG-3: No integration with IBM internal systems.

NG-4: No arbitrary user document uploads in v1; the ingestion set is the validated datasets of this project.

NG-5: No invented accuracy or performance targets before baseline; optimization targets emerge from measured baseline observations and must account for answer-quality trade-offs.

## Datasets in scope (investigation set)

The project investigates the following datasets, verifying against the repository which files actually exist (see Genesis KNOWLEDGE-64427883 for verified facts):

1. NVIDIA TechQA-RAG-Eval, including its available corpus.zip and evaluation annotations.
2. The five existing IBM Redbooks PDFs (DataPower; DB2/WebSphere tuning; WAS V8.5 admin; WAS V8 admin; WAS V8 concepts).
3. IBM watsonxDocsQA, downloaded through Hugging Face using the environment-managed token (token provisioning required — none found in env or config at discovery).
4. TechManualQA-350 and TechManualQA-700 (verified NOT independent: the 350's 10-manual set is a strict subset of the 700's 20 manuals; both CC BY 4.0; source manuals are consumer product PDFs not present in this repository).
5. Original full IBM TechQA corpus as an optional later scalability dataset.

Benchmark suites maintain separate frozen splits where appropriate; benchmark questions and reference answers are never indexed as knowledge documents.

## Acceptance criteria

AC-1: SPEC.md approved through Genesis (`genesis spec approve`) by the human.

AC-2: PLAN.md approved through Genesis (`genesis plan approve`) by the human.

AC-3: Datasets acquired, validated, versioned with provenance records in Genesis, including license, checksum, overlap/duplicate and malformed-record checks; benchmark questions/answers never indexed as knowledge.

AC-4: Reproducible naive RAG baseline built and evaluated under closed-book, oracle-context and naive RAG conditions, reporting actual measured performance with no artificial accuracy ceiling.

AC-5: Evaluation methodology and scoring rubrics defined before comparing system versions and frozen per evaluation version; the framework reports component-level metrics (retrieval: Recall@K, Precision@K, Hit Rate@K, MRR, nDCG; parsing accuracy and evidence preservation; chunk evidence coverage and fragmentation) and end-to-end metrics (answer correctness, relevance, faithfulness, completeness, citation accuracy, evidence coverage, unsupported claim rate, abstention precision/recall/F1, product-version-specific correctness) only when appropriate annotations exist, plus P50/P95 latency, throughput, tokens, memory, index size and inference cost; infrastructure/inference failures distinguished from answer-quality failures.

AC-6: End-to-end observability with per-call model/params/tokens/latency/cost and experiment-level tracking; documented failure classification; controlled comparative experiments with before/after measurements and regression analysis; automated regression gates.

AC-7: Completed project delivers: reproducible naive RAG baseline; functioning advanced RAG system containing experimentally justified improvements; validated and versioned datasets; reproducible benchmark and evaluation harness; end-to-end observability; documented failure analysis; controlled comparative experiments; automated regression gates; final held-out benchmark; ablation study; technical engineering case study with defensible metrics.

## Risks

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Free quota exhaustion / gateway instability | Medium | High | Verify quotas by actual inference tests; Ollama offline backend as candidate fallback; no silent fallback; human approval before any paid usage |
| PDF extraction quality | High | Medium | Audit native text availability per PDF; PyMuPDF provisional parser; Docling + selective OCR as experimental candidates; evidence-preservation checks |
| Model hallucination | High | High | Require citations; evaluate citation accuracy and unsupported-claim rate; abstention evaluation |
| Provider/gateway changes | Low | Medium | Provider-agnostic OpenAI-compatible adapter; pins and observability catch drift; adapter changes recorded as ADRs |
| Scope creep | High | High | Genesis gates; new ideas recorded as future tasks, not v1; single-variable experiments |
| Missing source PDFs for TechManualQA | High | Medium | Consumer product manuals not in repo; acquisition is a dataset task with provenance; if unobtainable, restrict benchmark to obtainable docs and record the limitation |
| No HF token for watsonxDocsQA | Medium | Medium | Token provisioning is a Phase 00 task; fallback: proceed without it and record the limitation |
| Genesis CLI quirks | Low | Low | Papercut traces recorded; harness issues worked around and documented |

## Open questions

- Which embedding model for baseline? Provisional candidate: BAAI/bge-small-en-v1.5 (local). (Correction: text-embedding-3-small is NOT a local model and is out of baseline scope.) Alternatives (BGE-M3, E5) are advanced experimental candidates.
- Which LLM passes the feasibility assessment? Genesis ADR required before baseline implementation.
- Chunk size/overlap baseline: 256 tokens with 32-token overlap is the provisional candidate, validated by experiments — not fixed here.
- Ollama feasibility on available hardware: unverified; candidate capability (NFR-4).
- Which datasets land in which benchmark suite, and split sizes — decided in Phase 00 with provenance records.

## Records referenced in specification

- DECISION-90a0724d — LLM strategy: FreeLLMAPI gateway, provider-agnostic adapter, local models
- INVARIANT-c0b9210d — Evaluation integrity (model pin, params, no fallback, observability)
- INVARIANT-c4cc7e6d — Evidence-driven architecture (no technique without measured failure)
- KNOWLEDGE-711ed5ae — Discovery answers: users, budget, v1 scope
- KNOWLEDGE-1f11424f — Data assets at start
- KNOWLEDGE-64427883 — Dataset relationships verified from archives (TechManualQA 350 ⊂ 700; corpus composition; no HF token found)
- KNOWLEDGE-69ae8f72 — Dataset strategy revised v2 (supersedes ASSUMPTION-9ea8226c: verified relationships, investigation set, benchmark isolation)
- DECISION-e98d5011 — Provisional technology candidates recorded; none preapproved
- KICKOFF phase instruction — no product implementation code during discovery/specification/planning

## Technology candidates (provisional, not preapproved requirements)

Foundational: Python 3.12, uv, FastAPI, Pydantic, Qdrant, Pytest, Docker Compose, GitHub Actions.

Baseline candidates: PyMuPDF (PDFs); basic HTML/TXT/Markdown parsing; fixed-token chunking (initially 256 tokens, 32 overlap); BAAI/bge-small-en-v1.5 local embeddings; dense vector retrieval top-5; FreeLLMAPI via provider-independent inference adapter; custom Python evaluation harness; structured logging; native Python orchestration.

Advanced experimental candidates: Docling and selective OCR; recursive, semantic, hierarchical, structure-aware and late chunking; BGE-M3 and E5 embeddings; BM25, sparse, hybrid retrieval and reciprocal rank fusion; cross-encoder reranking; query rewriting and decomposition; context selection and compression; citation verification, corrective retrieval and abstention; Langfuse observability and Ragas evaluation; Redis caching and retrieval performance optimization.

These are candidates, not preapproved advanced implementation requirements; each adoption follows the experimental governance protocol (FR-12).

---
*Spec v2 revised per human review 2026-12-05, implementing all 9 revision points. Not approved — do not proceed to implementation.*