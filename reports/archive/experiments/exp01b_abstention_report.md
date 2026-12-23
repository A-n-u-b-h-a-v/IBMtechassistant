# EXP-01B: Abstention Calibration Ablations (TASK-EXP-01)

- **Generated:** 2026-12-13T02:40:33Z | **Generator:** `sensenova-6.8-flash-lite` | **Cost:** `$0.00` | **Held-out:** Locked
- **4-vs-7 TechQA FP Reconciliation:** `7` total FP abstentions on `n=20` TechQA answerables = `4` with gold in 3k context (`DEV_Q158, DEV_Q206, TRAIN_Q398, TRAIN_Q576`) + `3` retrieval misses (`DEV_Q193, TRAIN_Q024, TRAIN_Q505`). Plus `7/10` FN missed abstentions -> V1 Abstention F1 = `0.3`.

## 1. Comparison Table (Frozen 72-Question Dev Sample)

| Arm | TechQA Abs F1 (FP/FN) | watsonx Ans Abs Rate | Redbooks (Prov.) Abs F1 | Off Token F1 | Off Cite Macro/Micro | Off New Ans FP Reg | Gate |
|---|---|---|---|---:|---|---:|---|
| `v1_control` | 0.3 (7/7) | 0.0 | 0.8571 | 0.377 | 0.4746 / 0.2483 | 0 | control |
| `arm_b1_best` (s=0.0, ov=0.15) | 0.3 (7/7) | 0.0 | 0.8571 | 0.377 | 0.4746 / 0.2483 | 0 | FAIL |
| `arm_b2_calibrated_prompt` | 0.5714 (5/1) | 0.0 | 1.0 | 0.3245 | 0.5792 / 0.2857 | 1 | FAIL |

## 2. Blinded Review Packet (`15` Changed Cases Saved to `reports/experiments/exp01b_blinded_review_v1.json`)

- `techqa_rag_eval_v1.1` `DEV_Q166` (`unans=True`, `gold_in_ctx=None`): V1 abstained=`False` (F1=None) -> Arm B2 abstained=`True` (F1=None)
- `techqa_rag_eval_v1.1` `DEV_Q069` (`unans=True`, `gold_in_ctx=None`): V1 abstained=`False` (F1=None) -> Arm B2 abstained=`True` (F1=None)
- `techqa_rag_eval_v1.1` `TRAIN_Q182` (`unans=False`, `gold_in_ctx=True`): V1 abstained=`False` (F1=0.5133) -> Arm B2 abstained=`False` (F1=0.3851)
- `techqa_rag_eval_v1.1` `TRAIN_Q033` (`unans=False`, `gold_in_ctx=False`): V1 abstained=`False` (F1=0.0172) -> Arm B2 abstained=`False` (F1=0.2946)
- `techqa_rag_eval_v1.1` `TRAIN_Q019` (`unans=False`, `gold_in_ctx=True`): V1 abstained=`False` (F1=0.2795) -> Arm B2 abstained=`True` (F1=0.3542)
- `techqa_rag_eval_v1.1` `TRAIN_Q278` (`unans=False`, `gold_in_ctx=True`): V1 abstained=`False` (F1=0.2302) -> Arm B2 abstained=`False` (F1=0.3519)
- `techqa_rag_eval_v1.1` `TRAIN_Q398` (`unans=False`, `gold_in_ctx=True`): V1 abstained=`True` (F1=0.2329) -> Arm B2 abstained=`False` (F1=None)
- `techqa_rag_eval_v1.1` `TRAIN_Q410` (`unans=True`, `gold_in_ctx=None`): V1 abstained=`True` (F1=None) -> Arm B2 abstained=`False` (F1=None)
- `techqa_rag_eval_v1.1` `TRAIN_Q505` (`unans=False`, `gold_in_ctx=False`): V1 abstained=`True` (F1=0.0506) -> Arm B2 abstained=`False` (F1=None)
- `techqa_rag_eval_v1.1` `TRAIN_Q576` (`unans=False`, `gold_in_ctx=True`): V1 abstained=`True` (F1=0.4783) -> Arm B2 abstained=`False` (F1=None)
- `watsonx_docs_qa_v1.1` `train_44` (`unans=None`, `gold_in_ctx=True`): V1 abstained=`False` (F1=0.7468) -> Arm B2 abstained=`False` (F1=0.3297)
- `redbooks_eval_v1` `RB_Q013` (`unans=False`, `gold_in_ctx=False`): V1 abstained=`False` (F1=0.16) -> Arm B2 abstained=`False` (F1=0.3158)
- `redbooks_eval_v1` `RB_Q063` (`unans=False`, `gold_in_ctx=False`): V1 abstained=`True` (F1=0.1064) -> Arm B2 abstained=`False` (F1=0.1386)
- `redbooks_eval_v1` `RB_Q072` (`unans=False`, `gold_in_ctx=True`): V1 abstained=`False` (F1=0.5882) -> Arm B2 abstained=`False` (F1=0.3048)
- `redbooks_eval_v1` `RB_Q070` (`unans=False`, `gold_in_ctx=True`): V1 abstained=`False` (F1=0.5312) -> Arm B2 abstained=`False` (F1=0.4103)
