# Phase 7A Calibration v2.1 Change Log

- Generated: `2026-12-14T14:00:36Z` | Modified cases: `60/60` | `ai_assisted_review_only: true` | `human_reviewed_count: 0`

| Case ID | Source Q | Changed Fields | Reasons |
|---|---|---|---|
| `CAL50_01` | `DEV_Q290` | `answer_source, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_02` | `TRAIN_Q033` | `answer_source, failure_mode, expected_correct, expected_complete, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_03` | `TRAIN_Q212` | `answer_source, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_04` | `TRAIN_Q252` | `answer_source, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_05` | `TRAIN_Q276` | `unscorable_dimensions` | Original pilot packed chunks unrecoverable; marked citation_support and faithfulness unscorable without inventing evidence. |
| `CAL50_06` | `DEV_Q069` | `answer_source, failure_mode, expected_correct, expected_faithful, expected_relevant, expected_complete, target_abstention, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_07` | `DEV_Q118` | `answer_source, failure_mode, expected_correct, expected_faithful, expected_relevant, expected_complete, target_abstention, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_08` | `DEV_Q136` | `answer_source, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_09` | `DEV_Q166` | `answer_source, failure_mode, expected_correct, expected_faithful, expected_relevant, expected_complete, target_abstention, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_10` | `DEV_Q193` | `answer_source, failure_mode, expected_correct, expected_relevant, expected_complete, expected_citation_supported, target_abstention, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_11` | `TRAIN_Q019` | `answer_source, failure_mode, expected_correct, expected_relevant, expected_complete, expected_citation_supported, target_abstention, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_12` | `DEV_Q010` | `unscorable_dimensions` |  |
| `CAL50_13` | `DEV_Q011` | `unscorable_dimensions` |  |
| `CAL50_14` | `DEV_Q013` | `unscorable_dimensions` |  |
| `CAL50_15` | `DEV_Q021` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
| `CAL50_16` | `DEV_Q022` | `unscorable_dimensions` |  |
| `CAL50_17` | `DEV_Q027` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
| `CAL50_18` | `DEV_Q029` | `unscorable_dimensions` |  |
| `CAL50_19` | `DEV_Q003` | `unscorable_dimensions` |  |
| `CAL50_20` | `DEV_Q004` | `unscorable_dimensions` |  |
| `CAL50_21` | `train_10` | `answer_source, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_22` | `train_11` | `answer_source, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_23` | `train_18` | `answer_source, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_24` | `train_19` | `answer_source, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_25` | `train_22` | `answer_source, context, candidate_answer, unscorable_dimensions` | Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace. |
| `CAL50_26` | `train_1` | `unscorable_dimensions` |  |
| `CAL50_27` | `train_15` | `failure_mode, expected_correct, expected_complete, context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context.; Stopped penalizing concise definition for omitting optional examples (faithful_concise). |
| `CAL50_28` | `train_17` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
| `CAL50_29` | `train_20` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
| `CAL50_30` | `train_21` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
| `CAL50_31` | `train_26` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
| `CAL50_32` | `train_28` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
| `CAL50_33` | `train_29` | `unscorable_dimensions` |  |
| `CAL50_34` | `train_3` | `unscorable_dimensions` |  |
| `CAL50_35` | `RB_Q002` | `context, unscorable_dimensions` | Replaced truncated ~1,800-char context with full un-truncated excerpt(s) from frozen v1_2_fixed index. |
| `CAL50_36` | `RB_Q021` | `context, unscorable_dimensions` | Replaced truncated ~1,800-char context with full un-truncated excerpt(s) from frozen v1_2_fixed index. |
| `CAL50_37` | `RB_Q053` | `failure_mode, expected_faithful, expected_citation_supported, context, unscorable_dimensions` | Replaced truncated ~1,800-char context with full un-truncated excerpt(s) from frozen v1_2_fixed index.; RB_Q053 source excerpts omit local:/cert:; separated reference correctness (True) from source faithfulness/citation support (False). |
| `CAL50_38` | `RB_Q039` | `context, unscorable_dimensions` | Replaced truncated ~1,800-char context with full un-truncated excerpt(s) from frozen v1_2_fixed index. |
| `CAL50_39` | `RB_Q089` | `unscorable_dimensions` |  |
| `CAL50_40` | `RB_Q090` | `unscorable_dimensions` |  |
| `CAL50_41` | `RB_Q042` | `context, unscorable_dimensions` | Replaced truncated ~1,800-char context with full un-truncated excerpt(s) from frozen v1_2_fixed index. |
| `CAL50_42` | `RB_Q022` | `context, unscorable_dimensions` | Replaced truncated ~1,800-char context with full un-truncated excerpt(s) from frozen v1_2_fixed index. |
| `CAL50_43` | `RB_Q004` | `context, unscorable_dimensions` | Replaced truncated ~1,800-char context with full un-truncated excerpt(s) from frozen v1_2_fixed index. |
| `CAL50_44` | `RB_Q058` | `context, unscorable_dimensions` | Replaced truncated ~1,800-char context with full un-truncated excerpt(s) from frozen v1_2_fixed index. |
| `CAL50_45` | `RB_Q070` | `unscorable_dimensions` |  |
| `CAL50_46` | `RB_Q072` | `context, unscorable_dimensions` | Replaced truncated ~1,800-char context with full un-truncated excerpt(s) from frozen v1_2_fixed index. |
| `CAL50_47` | `RB_Q092` | `unscorable_dimensions` |  |
| `CAL50_48` | `RB_Q093` | `unscorable_dimensions` |  |
| `CAL50_49` | `RB_Q096` | `unscorable_dimensions` |  |
| `CAL50_50` | `RB_Q077` | `unscorable_dimensions` |  |
| `CAL60_UNSUP_01` | `DEV_Q290` | `unscorable_dimensions` |  |
| `CAL60_UNSUP_02` | `TRAIN_Q033` | `unscorable_dimensions` |  |
| `CAL60_UNSUP_03` | `TRAIN_Q212` | `unscorable_dimensions` |  |
| `CAL60_UNSUP_04` | `TRAIN_Q252` | `unscorable_dimensions` |  |
| `CAL60_UNSUP_05` | `TRAIN_Q276` | `unscorable_dimensions` |  |
| `CAL60_CITE_01` | `train_10` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
| `CAL60_CITE_02` | `train_11` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
| `CAL60_CITE_03` | `train_18` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
| `CAL60_CITE_04` | `train_19` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
| `CAL60_CITE_05` | `train_22` | `context, unscorable_dimensions` | Added missing [S1] source header to single-excerpt diagnostic context. |
