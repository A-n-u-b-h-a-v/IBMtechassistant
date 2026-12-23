# TechAssist AI — Final Architecture Freeze Manifest

- **Manifest version:** `architecture_freeze_v1` | **Frozen UTC:** `2026-12-22T21:37:12Z`
- **Public default:** `v4_large` + `corpus_id="all"` + `P0_en` (`grounded_qa_v1_en`, SHA `f89481c661df9c02843a3e8bbd1078b85b2f35554579fc074054d90c188df433`)
- **P0 replay SHA:** `15781106c3ab289ba6ee2bbdac0c53baee416023e88ed5f5d4b2faafb2a1f91f`
- **Qdrant collections:** `39` total (`36` original intact + `3` `*_v4large_1024d`)
- **Privacy backend:** `presidio_plus_regex` (`en_core_web_sm`, `presidio_active=True`, pinned in `pyproject.toml` + `uv.lock`)
- **Offline verification:** `uv run ruff check src tests` (`All checks passed!`) | **`238 passed, 1 deselected`** (`91.38s`) | `uv sync --frozen` OK
- **Total spend:** `$0.00` | **`held_out` locked:** **`True`** (`configs/eval.v1.yaml`: `allow_held_out_access: false`, `locked_until_task: TASK-FINAL-01`)

## Frozen Runtime Files (SHA-256)

| File | SHA-256 |
|---|---|
| `src/techassist/api/app.py` | `179b62761a60c3e5ef752f60193337036dfc2fceb75c9d58f1251735aa8e2bcc` |
| `src/techassist/api/schemas.py` | `c0966a280d9a7d8bc67debc30e6912f4fd5b0f508498d0b07f638b4f3020d4f5` |
| `src/techassist/api/service.py` | `5a0647a3f02aa17b6703dc0b07b169c85bb972c86a4ad9b8362052a30baa25a5` |
| `src/techassist/api/guardrails.py` | `9ade815c16ef2e4b48ee50f0ef72634009ff8113126489f798c8d7bc88c0e867` |
| `src/techassist/config.py` | `8295098d1d758cb66b9b709c8bfbe4ea3a15cc1174160dc2556a0677692ca8e8` |
| `src/techassist/indexing/technical_bm25.py` | `178954b1f5613c43507f21747c8f52306c468e97f9c066fc7b3f7f5b3ff3f630` |
| `src/techassist/observability/models.py` | `9a79b9af5663314aff185183da719d5f8352cd4a7db8777193d9852aa5373c48` |
| `src/techassist/observability/privacy.py` | `2e8fe43d860251c6152eb3eefecacc765a230ef1dcdcf619e451308686bb0373` |
| `src/techassist/observability/security.py` | `e2f9e00ed713cc01f21be9894418a383161ca5923dec2dd2063956eed3529d7f` |
| `src/techassist/observability/verify_langfuse.py` | `3b9dddf7908ce5565a815542dd8f52a40ad8797d703b84b79a9edc355c8650dd` |
| `src/techassist/rag/pipeline.py` | `0754345a7924e79d3afda6fe99c8ef0f98d7eb37c019882aba5f817c1711bc57` |
| `src/techassist/rag/prompts.py` | `5e83d284a59772b7a8d3716cf5e7869732230a5bae0e891b57a02f15da27fdd6` |
| `src/techassist/rag/v4_retrieval.py` | `d4be61a204e7409b9761240b209d2167fdfe45162cfa1253c1cd0246494f06b3` |
| `pyproject.toml` | `ba9f21806e8c2f01f72d5f89d047e1ca04c39a799f23e626435de66eddc4eac6` |
| `uv.lock` | `8a06e334a62ce4819355a6753e44193d0cc7d45f82266ed740819a88d924c43c` |

## Frozen Configs (SHA-256)

| Config | SHA-256 |
|---|---|
| `configs/collections.phase9a.yaml` | `7f2854e182f1c2841c4a2b21f79ccbe503a98ae8cb16c50f8e5d7bb3a670e6de` |
| `configs/collections.v1.1.yaml` | `fff6b88c415b1275dbf6b9a713387dd60fd8c6277fb070003f29cebb075a5978` |
| `configs/collections.v1.2.yaml` | `ed52cd9cc9ea2e08cef028170a2857449a0e91bc85d764eb23cb295981146e12` |
| `configs/collections.v2_cand.yaml` | `e807e82e5dfd2019f059955ad197914f60805617fad3307b6ff05fcca260c4af` |
| `configs/datasets.v1.1.yaml` | `af8868d53074bbed5e58ff9523b7ad0ecbb6553a9302183433252fa9e449414d` |
| `configs/datasets.v1.yaml` | `020e7948389f0a5f1b520daf41ce173cbccdb169b422457ad86dece95b812acf` |
| `configs/eval.v1.historical.yaml` | `f0b26ae40f42827eaed5271a222101711f3232d5a30426bae8ec19a57770314b` |
| `configs/eval.v1.yaml` | `069cacd1c7653e7f7c2fcbcb1dcbb97f622b179b8d9b8755ea13dd874a798ca4` |
| `configs/hardware_benchmark.v1.yaml` | `8eb4c2ee4377356606e0f0e97083bce912db2cb97e5be1b9c8da71740d08281c` |
| `configs/ingestion.v1.2.yaml` | `82791ff29b70fc4c36fc981872b27eb229ee65d0beccaa0dd49afdfafa6a8a02` |
| `configs/ingestion.v1.yaml` | `55173451b8ce5902453f6045657742dc5ce02a3165c0ac682ed4a7c71278f2ff` |
| `configs/judge_freeze.v2.yaml` | `db20cba41898492dfa47b15e541b4ce1ad08d5e3d869631a87348e515857292f` |
| `configs/judge_pin.v1.yaml` | `af75adf99247267cf7ff9d173b9110259ac3e26f47ad6297cb01b5f6583e0ec9` |
| `configs/judge_pin.yaml` | `71a2e5caa1cc0d8475cbe71664f7a666376cc594eb01af6d5479979a03fe0d45` |
| `configs/judge_rubrics.v2.1.yaml` | `d7f24f419e85643df1bb489c8628078991e2935953d8e7cff0950b4856bb527b` |
| `configs/judge_rubrics.v2.yaml` | `79b25808c36ef95ded4538d9fd41c5b65235494d1ff520d2a1d4ce5b1e0a0472` |
| `configs/llm_pin.v1.yaml` | `31c70410782a4102e09b9269417b5d208f6bf267b51fd91085836c0b4cbfab61` |
| `configs/llm_pin.yaml` | `ae479cb9667a1bea015b3a7830b24839bdbd15afeec931f9d4096bd3f99ca240` |
| `configs/observability.v1.yaml` | `5aca3f58d478110244a6b8661a0f0d67bd1fa6b1ee658223ba589bd16def5298` |
| `configs/v0_naive.v1.yaml` | `577af2b7b3ae0c41dd35116eae8ef0dfe1d19af5a76ed5339e7eea532ce5a109` |
| `configs/v0_naive.yaml` | `d0d23aaf976b18c20c4ba10ae97f1b4349de42765adf32634e5a5e462e9bd9f7` |
| `configs/v1.2_fixed.yaml` | `1e230a199b68d49c10a719621a73e4576fc21e6252ea18fe9fd25060bf50c2e4` |
| `configs/v1_baseline.v1.yaml` | `35d41d8958054d59aeec100574f7a4d69fb4b0494c29f19c2f7fc36df2437edc` |
| `configs/v1_baseline.yaml` | `3bf158f825416c2c609dbd319ed810f97dbf64d8c137d88f9d976c11e15d759f` |
| `configs/v2_doc2.yaml` | `5a643c257f42310c50e39be599d128f6d777ff9098cd55a8f2884e05d74ee816` |

Full machine-readable manifest (including all 39 Qdrant collection names): [architecture_freeze_manifest.json](architecture_freeze_manifest.json).
