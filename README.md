# TechAssist AI

TechAssist is an evaluation-driven technical-support RAG application. It ingests IBM documentation and PDF material, stores passages in Qdrant, retrieves evidence, and returns answers with source citations through FastAPI. Six selectable pipelines share one execution path:

- **`v4_large` + unified `corpus_id="all"` + `P0_en` (`grounded_qa_v1_en`) — public application default** (uses the 3 isolated Phase 24B `*_v4large_1024d` collections, `voyage-4-large` 1024d query embeddings, single shared `enhanced_versions=True` `TechnicalBM25` index across `56,511` chunks, single global RRF `k=60`, `P0_en`, and the `max4 ≥ 0.50` post-generation claim verifier).
- **`v1_2_fixed` — fast local historical baseline** (`24.5 ms` median TechQA retrieval, `~265 MiB` RSS, zero external rerank/gate calls; selectable via `pipeline_id="v1_2_fixed"`).
- **`v3_gated` — opt-in high-precision V3 mode** (reuses `v2_doc2`'s frozen Voyage 1024d Qdrant collection and in-memory BM25/`doc_id` map, adding `gemini-decision-1` top-24 reranking, TechQA Rank 1–2 sibling-section expansion within `3000` tokens, and a binary `sufficiency_gate` at **`τ = 0.35`** calibrated on TechQA `dev60` that short-circuits insufficient queries to `INSUFFICIENT_EVIDENCE` with `skipped_llm_call=True`).
- `v0_naive` (dense control), `v1_baseline` (historical hybrid baseline), and `v2_doc2` (Voyage + technical BM25, non-default).

## Architecture

```mermaid
flowchart LR
    Docs[Source documents] --> Parse[Parsing and chunking]
    Parse --> Qdrant[Frozen Qdrant collections]
    Question --> API[FastAPI /ask]
    API --> Shared[Shared configured pipeline]
    Qdrant --> Shared
    Shared --> Evidence[Selected and packed evidence]
    Evidence --> Gate[Optional V3 sufficiency_gate<br/>tau = 0.35]
    Gate -->|insufficient| Abstain[Deterministic INSUFFICIENT_EVIDENCE<br/>skipped_llm_call=true]
    Gate -->|sufficient / default| Model[Pinned answer model]
    Model --> Citation[Citation checks]
    Citation --> Response[Answer and evidence trace]
    Shared --> Eval[Development evaluation]
```

The API and current development evaluator share the exact retrieval-to-answer implementation in `src/techassist/rag/pipeline.py`, `src/techassist/rag/v2_retrieval.py`, `src/techassist/rag/v4_retrieval.py`, `src/techassist/api/service.py`, and `src/techassist/evaluation/phase9a_runner.py`. Frozen `configs/*.yaml` files and original `P0` (`PROMPT_VERSION = "grounded_qa_v1"`) are preserved byte-identically for historical replay (`prompt_variant="P0"`). The default serving prompt `P0_en` (`"grounded_qa_v1_en"`) is exact `P0` plus only the single-line English output rule matching the user's question language. `src/techassist/observability/tracer.py` writes sanitized local JSONL traces (including `sufficiency_gate` and `post_gen_verifier` spans) and optionally sends them to hosted Langfuse. All provider keys (`FREELLMAPI_API_KEY`, `FREEAIAPI_API_KEY`, `GEMINI_API_KEY`, `VOYAGE_API_KEY`, `HF_TOKEN`, Langfuse keys) and token patterns (`pa-`, `AIza`, `sk-`, `hf_`, `Bearer`) are redacted by `TraceSanitizer`.

## Local setup

Requires Python 3.12, [uv](https://docs.astral.sh/uv/), Qdrant, and the model services configured for the pipeline you run. The repository includes `docker-compose.yml` for local Qdrant. Existing frozen collections must be available for `/ask`; starting Qdrant alone does not index the corpus.

```bash
uv sync --frozen
test -f .env || cp .env.example .env
docker compose up -d qdrant
uv run uvicorn techassist.api.app:app --host 127.0.0.1 --port 8000
```

Set `FREELLMAPI_API_KEY` for the pinned answer model. The serving gateway URL comes from `configs/llm_pin.yaml` (currently `http://127.0.0.1:3001/v1`). `v2_doc2` and `v3_gated` additionally need local Ollama (`voyage-4-nano:latest`), `v4_large` needs `VOYAGE_API_KEY` (cached query embeddings supported) and `GEMINI_API_KEY` (post-generation verifier), and `v3_gated` requires `GEMINI_API_KEY` (free tier `gemini-decision-1`; missing key, timeout, or HTTP 429 fail explicitly with structured HTTP 502/504/429 errors — never treated as unanswerable). Keep credentials in the environment or `.env` (`0600`), never in source. Public defaults are **`pipeline_id="v4_large"`**, **`corpus_id="all"`**, and **`prompt_variant="P0_en"`**. `POST /ask` enforces security headers, streamed ASGI body-size limit (`32 KiB`, `413`; malformed `Content-Length`, `400`), auth on `/ask`, `/stats`, and `/configs` (constant-time `TECHASSIST_API_KEY`, rejects mismatched dual headers `401`, fails closed `503` outside dev/test), sliding-window rate limiting (`30 RPM`), preventive zero-paid-inference host/tier/token checks (`403` / `429`), pre-LLM blocking of high-confidence direct injection/exfiltration (`400 prompt_injection_blocked`), and bounded LRU+TTL interactive response caching keyed on full `(config_sha256, prompt_sha256, collection_name, dataset_version)` + case-preserving query (`X-TechAssist-Cache: HIT|MISS`, bypass with `X-TechAssist-No-Cache: 1`). Runtime stats are exposed at `GET /stats` (zero credentials). API documentation is at `/docs`.

```bash
# Fast default (v1_2_fixed + P0_en)
curl -X POST http://127.0.0.1:8000/ask \
  -H 'content-type: application/json' \
  -d '{"question":"Which classification algorithms are available?","corpus_id":"ibm_watsonx_docs_qa_corpus"}'

# Opt-in high-precision mode (v3_gated, tau=0.35)
curl -X POST http://127.0.0.1:8000/ask \
  -H 'content-type: application/json' \
  -d '{"question":"Why is MQ pattern showing 8.0.0.2 instead of 8.0.0.4?","pipeline_id":"v3_gated","corpus_id":"nvidia_techqa_rag_eval_corpus"}'
```

Run the offline regression suite without model calls:

```bash
uv run pytest -q -m 'not live_inference and not live_llm'
uv run ruff check src tests
```

## Evidence and project state

- [Current decisions and remaining work](PROJECT_STATUS.md)
- [Consolidated V0–V4 results](reports/RESULTS.md)
- Frozen pipeline and collection definitions: `configs/` (all 12 registry hashes verified unchanged)
- Machine-readable evaluation artifacts: `reports/**/*.json`; [preservation snapshot](reports/archive/raw_manifest.json) records pre-refactor copies and hashes.
- Historical narrative reports: `reports/archive/` ([path and SHA-256 manifest](reports/archive/manifest.json)); original paths remain usable for Genesis references.
- Historical workflow evidence: `.genesis/`

The held-out split remains strictly locked pending independent human review sign-off and explicit authorization for a one-time final evaluation. See [results](reports/RESULTS.md) and the [integrity audit](reports/audit/phase9a_implementation_report.md).
