# Unblinded 8-Case AI-Assisted Evidence Review (`EC_01`–`EC_08`)

> **Designation note:** This review is an **AI-assisted evidence review**, **not** an independent human annotation. Historical artifacts and original benchmark labels remain preserved and unmodified.

- **Source blind packet:** [techqa_wholedoc_8case_blind_packet.md](file:///home/anubhav/Desktop/TechAssist/reports/audit/techqa_wholedoc_8case_blind_packet.md)
- **Key used:** [techqa_wholedoc_8case_key.json](file:///home/anubhav/Desktop/TechAssist/reports/evaluation/.review_keys/techqa_wholedoc_8case_key.json)
- **Totals:** `5/8` **Sufficient**, `3/8` **Partial**, `0/8` **Insufficient**
- **Review type:** `ai_assisted_evidence_review` (not independent human annotation)
- **Original benchmark labels modified:** `False` | **`held_out` accessed:** `False`

| Blind ID | `question_id` | Split | Audit Bucket | Benchmark Label | Gate `P` (`τ=0.35`) | AI-Assisted Rating | Reason |
|---|---|---|---|---|---:|---|---|
| `EC_01` | `DEV_Q141` | `dev60` | `rank1_answerable_gate_fp` | `answerable` | `0.2815` | **Partial** | S1 explains the cause, but the actual corrective action is missing from the extracted text. |
| `EC_02` | `DEV_Q125` | `val60` | `high_p_unanswerable_gate_fn` | `unanswerable` | `0.8626` | **Sufficient** | S1 contains the matching exception, workaround and available fix. |
| `EC_03` | `TRAIN_Q328` | `dev60` | `rank1_answerable_gate_fp` | `answerable` | `0.1685` | **Sufficient** | S2 explains the limitations of multiple management consoles and provides deployment guidance. Exact diagnosis remains conditional. |
| `EC_04` | `DEV_Q306` | `val60` | `rank1_answerable_gate_fp` | `answerable` | `0.2278` | **Partial** | S1 provides the batch-limit configuration but does not fully resolve the Pending-status issue. |
| `EC_05` | `TRAIN_Q238` | `dev60` | `high_p_unanswerable_gate_fn` | `unanswerable` | `0.9400` | **Sufficient** | S1 contains the exact requested security bulletin. |
| `EC_06` | `TRAIN_Q473` | `dev60` | `rank1_answerable_gate_fp` | `answerable` | `0.1658` | **Partial** | S1 supplies a plausible cause and fix, but the exact table-specific cause is unconfirmed. |
| `EC_07` | `TRAIN_Q282` | `dev60` | `high_p_unanswerable_gate_fn` | `unanswerable` | `0.9371` | **Sufficient** | S1 contains the exact requested security bulletin. |
| `EC_08` | `TRAIN_Q249` | `dev60` | `high_p_unanswerable_gate_fn` | `unanswerable` | `0.9561` | **Sufficient** | S1 contains the exact requested security bulletin. |

## Key Findings
- **4/4 high-`P` "unanswerable" (`gate FN`) rows were rated `Sufficient` in the AI-assisted evidence review** (`DEV_Q125`, `TRAIN_Q238`, `TRAIN_Q249`, `TRAIN_Q282`). The sufficiency gate was right; the benchmark labels appear to be false negatives (`TRAIN_Q238` also has an exact conflicting duplicate `DEV_Q082` labeled answerable in `dev`). Pending independent human confirmation before treating as adjudicated ground truth.
- **3/4 low-`P` Rank-1 "answerable" (`gate FP`) rows were rated `Partial`** (`DEV_Q141` missing corrective action in extracted text, `DEV_Q306` unresolved `Pending`-status issue, `TRAIN_Q473` unconfirmed `AIX_LPAR` table-specific cause). Only **1/4** (`TRAIN_Q328`, `P=0.1685`) was rated `Sufficient` (from `[S2]`, with conditional diagnosis).
- **Implication:** Both **TechQA benchmark false-unanswerables** and **binary hard-abstention on `Partial` evidence** explain why `dev60` gate AUROC (`0.59`) and abstention F1 (`0.37–0.43`) looked artificially low. This points toward a **3-way gate policy (`sufficient` -> answer, `partial` -> answer with explicit missing-detail caveats, `insufficient` -> abstain)** and a separately reported clean label slice — rather than broad query transformation or `top-48` reranking.
