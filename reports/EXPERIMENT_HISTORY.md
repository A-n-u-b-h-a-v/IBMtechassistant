# TechAssist AI — Consolidated Experiment History (V0 → `TASK-FINAL-01`)

Complete chronological engineering trail preserved alongside Git tag `freeze/task-final-01` and raw JSON artifacts under `reports/evaluation/` and `reports/archive/`.

| Version / Phase | Summary | Decision | Key Evidence |
|---|---|---|---|
| **V0 / V1** | Dense control (`v0_naive`) vs hybrid RRF (`v1_baseline`), BGE-small 384d (`n=333` ans dev: `0.6547` vs `0.6697` Hit@8) | Baseline | [baseline JSON](archive/raw/reports/baseline_v0_v1.json) |
| **V1.2** | Ingestion & context-packing foundation repair; `v1_2_fixed` | Adopted (former fast default) | [V1.2 JSON](archive/raw/reports/foundation_v1.2_rebaseline.json) |
| **V2 (`v2_doc2`)** | `voyage-4-nano` 1024d + `TechnicalBM25`; improved doc Hit@8 (`+5.44 pp`) but dropped answer-bearing sections | Non-default | [Phase 9A JSON](evaluation/phase9a_full_dev_retrieval.json) |
| **Phase 8B / 8C** | `P2` prompt ablation & query engineering (multi-query / norm) | Rejected | [Phase 8B](archive/raw/reports/evaluation/phase8b_prompt_ablation.json), [Phase 8C](archive/raw/reports/evaluation/phase8c_query_engineering.json) |
| **Phase 9A** | Shared execution path, strict `supplied_count`, citation & cache-identity fixes (`72Q` matched) | Adopted | [Phase 9A audit](audit/phase9a_implementation_report.md) |
| **Phase 9B / 9C** | `P3` abstention wording (`+0.0598` dev, did not replicate on val `−0.0022`); 1-line English rule `P0_en` kept (`CJK 3→0`) | `P3` rejected / `P0_en` adopted | [Phase 9C JSON](evaluation/phase9c_val_p3_vs_p0.json) |
| **V3 (`v3_gated`)** | `sibling_budget` + `gemini-decision-1` rerank + `sufficiency_gate` (`τ=0.35` calibrated on `dev60`) | Archived opt-in | [Calibration JSON](evaluation/techqa_v3_tau_calibration_dev60.json) |
| **Phase 12–13** | TechQA whole-doc re-chunking (`145k → 44,160` chunks, `Hit@8 0.875` on val60); `gpt-4.1` writer rejected vs `sensenova` | Whole-doc adopted / `gpt-4.1` rejected | [Phase 12](evaluation/phase12_wholedoc_eval.json) |
| **Phase 14–20** | Top-48 rerank, 3-way gate (`P0_en_partial_v2`), query cleanup, prefetch `48/100`, `RRF k=20/10`, Sensenova rewriting | All rejected & closed | `reports/evaluation/phase1*–phase20*` |
| **Phase 22–23** | `Voyage rerank-3` lost vs Gemini on snippets; `sufficiency_gate` deterministically order-sensitive (`−0.369` to `+0.196`) | Rerank-3 rejected; gate replaced | [Phase 22](evaluation/phase22_rerank_ablation_dev60.json), [Phase 23](evaluation/phase23_gate_stability_diagnostic.json) |
| **Phase 24B / 25** | Isolated `voyage-4-large` 1024d build (`56,511` chunks, 3 new collections); TechQA `RRF@24 0.8301→0.8693`, watsonx `1.0000` | Adopted | [Phase 24B](evaluation/phase24b_voyage_full_build.json), [Phase 25](evaluation/phase25_embedding_comparison.json) |
| **Phase 26–28** | Monolithic gate removal (`keep 0.575→0.850`, `ans_gold 8–0–3`); `P0_en_v2` prompt opt (`+17%` length, unsup `12/13→9/13`) | Gate removed / `P0_en_v2` closed | [Phase 27](evaluation/phase27_gate_removal_dev60.json), [Phase 28](evaluation/phase28_prompt_opt_dev60.json) |
| **Phase 29** | Post-generation claim verifier (`gemini-decision-1`, `max4 ≥ 0.50`, `AUROC 0.8182`, `0/17` labeled FPR) | Adopted | [Phase 29 closeout](evaluation/phase29_closeout_paired_e2e_dev60.json) |
| **Phase 30–31** | `TechnicalBM25` slash-version fix (`enhanced_versions=True`, `Hit@8 0.7810→0.7974`, `+5/−0`); boosting & corrective retry rejected | Tokenizer fix adopted / retry rejected | [Phase 30](evaluation/phase30_tech_bm25_audit_and_boost.json), [Phase 31](evaluation/phase31_corrective_retrieval_dev60.json) |
| **Phase 32–33** | Cross-KB eval exposed naive per-corpus RRF bleed; fixed via global dense + shared BM25 + single global RRF (`TechQA +9.48 pp`, `watsonx +14.82 pp` Hit@8) | Adopted | [Phase 33](evaluation/phase33_global_unified_retrieval.json) |
| **Phase 34 / 34B** | `v4_large`+`all` public default, streamed size limit, auth, cache-key & zero-paid fixes; `60Q` ASR `0.06→0.00`, fresh `20Q` E2E, `100Q pgb-v1.0` exposed `0.0%` PII recall | Security pass; PII blocker found | [Phase 34B Report](evaluation/phase34b_final_security_validation.md) |
| **Phase 34C** | Shared Presidio (`en_core_web_sm`) + regex privacy across all 4 surfaces + serialization/cache + pinned `uv.lock`; `pgb-v1.0` untouched conf recall **`0.9398`** | **CONDITIONAL GO** | [Phase 34C Report](evaluation/phase34c_final_privacy_report.md) |
| **`TASK-FINAL-01`** | One-time `held_out` eval (`287/287` ret, `236/240` E2E+Judge, exact TechQA `n=57` paired `Abst F1 0.6471` vs `0.6000`) | **Complete, lock restored** | [FINAL_ENGINEERING_REPORT.md](FINAL_ENGINEERING_REPORT.md) |

## Rejected Branches (Do Not Re-Open Without New Evidence)
- `P2` / `P3` / `P0_en_v2` prompt engineering cycles
- `gpt-4.1` writer via FreeAIAPI
- `MiniLM_L6_v2_local` and `Voyage rerank-3` on 520-char snippets
- `swg2* ×1.20` prior, BM25 `2×` ID boost, post-RRF `0.002/0.004` bonuses
- Query rewriting (`Phase 20`), deterministic cleanup (`Phase 17`), prefetch `48/100` (`Phase 18`), `RRF k=20/10` (`Phase 19`)
- Monolithic pre-generation `sufficiency_gate` (`τ=0.35`) and Phase 16/16B 3-way gate
- Phase 31 corrective-retrieval retry (`1/7` accepted, minor grounding drift)
