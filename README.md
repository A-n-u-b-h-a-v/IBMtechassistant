# TechAssist AI

TechAssist AI is a frozen, evaluation-driven enterprise technical-support RAG application powered by **FastAPI**, **Qdrant**, **`voyage-4-large`**, enhanced **`TechnicalBM25`**, **single global RRF**, **`sensenova-6.8-flash-lite`**, a **`gemini-decision-1` post-generation claim verifier**, and **Microsoft Presidio (`en_core_web_sm`) + regex privacy protection**.

> **Final serving pipeline:** `v4_large` (`corpus_id="all"`, `prompt_variant="P0_en"`).  
> Legacy V0/V1/V1.2/V2/V3 pipelines are retired from the public API (`HTTP 400 legacy_pipeline_retired`) and archived in Git tag **`freeze/task-final-01`**.

## Key Held-Out Results (`TASK-FINAL-01`, `$0.00`, `held_out` locked)
- **TechQA (`n=152` retrieval / `n=57` mutually completed paired E2E, official doc-level):** unified `v4_large` (zero corpus hint, `98.7%` top-1 corpus routing) vs isolated `v1_2_fixed` — **Hit@8 `81.6%` vs `70.4%` (`+11.2 pp`, 95% CI `[+5.9, +17.1]`)**, **Recall@24 `90.1%` vs `82.2%`**, **MRR@8 `0.683` vs `0.580`**, **Abstention F1 `0.647` vs `0.600`** (`keep-rate 89.5% vs 76.3%`).
- **watsonx (`30/30`):** Hit@8 tied **`93.3%`** (`MRR 0.806 vs 0.803`); `v1_2_fixed` slightly higher strict token F1 (`0.517 vs 0.461`).
- **Redbooks (`30/30`, provisional page-span):** Hit@8 **`96.0%` vs `88.0%`**, Recall@24 **`100.0%`**, Abstention F1 **`0.769` vs `0.714`**, citation coverage **`100.0%`**.
- **Security & Privacy:** `0.00` post-fix ASR on 60-case OWASP/SafeRAG-inspired regression; **`94.0%`** span recall on untouched `pii-guardbench` (`pgb-v1.0` adapted `n=100`); **`0` invalid citations / `0` CJK / `0` trace leaks** across `236/236` completed held-out runs.

*(See disclosures regarding judge circularity, provisional Redbooks labels, and residual PII limits in the final engineering report.)*

<img width="1440" height="900" alt="image" src="https://github.com/user-attachments/assets/0e548eeb-e546-412d-af3f-6e08f9ac5d8d" />


<img width="1440" height="900" alt="image" src="https://github.com/user-attachments/assets/43a90bad-7594-4f5b-9cd7-80aaf9e5beb3" />


## Local Setup

Requires Python 3.12, [uv](https://docs.astral.sh/uv/), and local Qdrant (`docker-compose.yml`).

```bash
uv sync --frozen   # Reproducibly installs Presidio + pinned en-core-web-sm==3.8.0
test -f .env || cp .env.example .env && chmod 600 .env
docker compose up -d qdrant
uv run uvicorn techassist.api.app:app --host 127.0.0.1 --port 8000
```

Configure `.env` (`0600`) with `FREELLMAPI_API_KEY`, `VOYAGE_API_KEY`, and `GEMINI_API_KEY` (plus `TECHASSIST_API_KEY` — required outside `development`/`test` envs, fails closed with HTTP `503`).

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H 'content-type: application/json' \
  -d '{"question":"Why does WebSphere 8.5.5.11 fail with AMQ9208?"}'
```

Endpoints: `POST /ask`, `GET /health` (public), `GET /corpora`, `GET /configs` (auth-protected when key set), `GET /stats` (cache, rate-limit, privacy mode, daily spend; zero credentials), `/docs`.

## Verification

```bash
uv run ruff check src tests
uv run pytest -q -m 'not live_inference and not live_llm'
```

## Documentation & Reports
- [Final Engineering Report](reports/FINAL_ENGINEERING_REPORT.md) (architecture, held-out results, exact `n=57` paired metrics, security/privacy/license audit, resume metrics)
- [Experiment History](reports/EXPERIMENT_HISTORY.md) (complete V0 → `TASK-FINAL-01` log & rejected branches)
- [Architecture Freeze Manifest](reports/evaluation/architecture_freeze_manifest.md)
- [Project Status](PROJECT_STATUS.md) & [Consolidated Results Table](reports/RESULTS.md)

Raw datasets, PDFs, `.env`, `.sqlite` caches, and `.review_keys/` are excluded via `.gitignore`. Review upstream IBM/TechQA/Redbooks dataset licenses before public redistribution.
