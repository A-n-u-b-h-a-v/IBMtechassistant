# Phase 31: Final Controlled Corrective-Retrieval Experiment (`dev60`, `$0.00`)

- **Attempt 1 packed gold hits (`enhanced_versions=True` BM25):** **`33/40 (0.8250)`**
- **Ops:** `{'ctrl_reused': 60, 'ctrl_fresh': 0, 'verifier_flagged': 7, 'retried': 7, 'accepted_after_retry': 1}` | **Wall:** `208.88 s`

## Primary `dev60` (`n=60` Original Labels)

| Metric | Control (no retry) | **Treatment (1 retry)** | Delta |
|---|---:|---:|---:|
| **Abstention F1 (`TP/FP/FN/TN`)** | 0.3590 (`7/12/13/28`) | **0.3684 (`7/11/13/29`)** | **+0.0094** |
| Answerable keep-rate | 0.7000 | **0.7250** | **+0.0250** |
| Strict token F1 | 0.2264 | **0.2328** | **+0.0064** |
| **`n=56` Disputed sensitivity F1** | 0.4000 | **0.4118** | **+0.0118** |

## Retry Review Packet
- Saved to `/home/anubhav/Desktop/TechAssist/reports/audit/p31_retry_outputs_review_dev60.md`
