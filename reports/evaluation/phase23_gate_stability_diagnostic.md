# Phase 23: Bounded Gate-Stability Diagnostic (`gemini-decision-1`, `τ=0.35`, `cache=None`)

- **Closed prior phase:** Phase 22 (`Voyage rerank-3`) closed as **rejected**.
- **Model / prompt / threshold (frozen):** `gemini-decision-1` / `V3_GATE_INSTRUCTIONS` / `τ=0.35`
- **Cache bypassed explicitly:** `cache=None` on **all `48` live calls** (`from_cache=False` asserted on every row).
- **Guardrails:** zero threshold tuning, zero new gate architecture, zero generation, zero paid inference (`$0.00`), zero validation tuning, zero `held_out` access, zero production changes.

## 1. Repeatability — 3× Fresh Repetitions on Byte-Identical Contexts

| Case | Group | Arm | Original Cached `P` | Rep1 `P` | Rep2 `P` | Rep3 `P` | Min–Max Range | Std | Any Flip vs Orig? |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| `TRAIN_Q042` | `flip` | `nano` | 0.7115 | 0.7115 | 0.7115 | 0.7115 | 0.0000 | 0.0000 | False |
| `TRAIN_Q042` | `flip` | `large_qonly` | 0.1848 | 0.1848 | 0.1848 | 0.1848 | 0.0000 | 0.0000 | False |
| `DEV_Q258` | `flip` | `nano` | 0.5379 | 0.5379 | 0.5379 | 0.5379 | 0.0000 | 0.0000 | False |
| `DEV_Q258` | `flip` | `large_qonly` | 0.1894 | 0.1894 | 0.1894 | 0.1894 | 0.0000 | 0.0000 | False |
| `TRAIN_Q554` | `flip` | `nano` | 0.3986 | 0.3986 | 0.3986 | 0.3986 | 0.0000 | 0.0000 | False |
| `TRAIN_Q554` | `flip` | `large_qonly` | 0.2669 | 0.2669 | 0.2669 | 0.2669 | 0.0000 | 0.0000 | False |
| `DEV_Q030` | `control` | `nano` | 0.9245 | 0.9245 | 0.9245 | 0.9245 | 0.0000 | 0.0000 | False |
| `TRAIN_Q205` | `control` | `nano` | 0.9091 | 0.9091 | 0.9091 | 0.9091 | 0.0000 | 0.0000 | False |
| `DEV_Q292` | `control` | `nano` | 0.6882 | 0.6882 | 0.6882 | 0.6882 | 0.0000 | 0.0000 | False |

## 2. Order Sensitivity — Reversed Document Ordering (Identical Chunk Set & Content)

| Case | Group | Arm | Gold Slot (`Orig→Rev`) | Orig Fresh Mean `P` | Reversed `P` | Delta (`Rev − Orig`) | Flip (`τ=0.35`)? |
|---|---|---|---|---:|---:|---:|:---:|
| `TRAIN_Q042` | `flip` | `nano` | `S6 → S3` | 0.7115 | **0.3425** | **-0.3690** | True |
| `TRAIN_Q042` | `flip` | `large_qonly` | `S1 → S8` | 0.1848 | **0.3806** | **+0.1958** | True |
| `DEV_Q258` | `flip` | `nano` | `S4 → S3` | 0.5379 | **0.3257** | **-0.2122** | True |
| `DEV_Q258` | `flip` | `large_qonly` | `S3 → S4` | 0.1894 | **0.2936** | **+0.1042** | False |
| `TRAIN_Q554` | `flip` | `nano` | `S1 → S7` | 0.3986 | **0.3852** | **-0.0134** | False |
| `TRAIN_Q554` | `flip` | `large_qonly` | `S3 → S6` | 0.2669 | **0.1882** | **-0.0787** | False |
| `DEV_Q030` | `control` | `nano` | `S1 → S6` | 0.9245 | **0.9509** | **+0.0264** | False |
| `TRAIN_Q205` | `control` | `nano` | `S1 → S6` | 0.9091 | **0.9325** | **+0.0234** | False |
| `DEV_Q292` | `control` | `nano` | `S1 → S8` | 0.6882 | **0.8390** | **+0.1508** | False |

## 3. Distractor Sensitivity — Controlled Single-Document Replacement

| Case | Group | Swap Description | Orig Fresh Mean `P` | Swapped `P` | Delta (`Swap − Orig`) | Flip (`τ=0.35`)? |
|---|---|---|---:|---:|---:|:---:|
| `TRAIN_Q042` | `flip` | `swg1PI30765.txt (S1) -> swg21385627.txt (top Large-only doc)` | 0.7115 | **0.4941** | **-0.2174** | False |
| `DEV_Q258` | `flip` | `swg1PM41799.txt -> swg1PI27310.txt (exact 1-doc diff vs Large)` | 0.5379 | **0.5674** | **+0.0295** | False |
| `TRAIN_Q554` | `flip` | `swg21442682.txt chunk swap (Nano 1444 tok -> Large 732 tok)` | 0.3986 | **0.3112** | **-0.0874** | True |
| `DEV_Q030` | `control` | `swg21384096.txt (S6) -> swg21264612.txt (top fitting unpacked non-gold)` | 0.9245 | **0.8581** | **-0.0665** | False |
| `TRAIN_Q205` | `control` | `swg21902318.txt (S6) -> swg21883479.txt (top fitting unpacked non-gold)` | 0.9091 | **0.9236** | **+0.0145** | False |
| `DEV_Q292` | `control` | `swg1PJ44351.txt (S8) -> swg1PJ43446.txt (top fitting unpacked non-gold)` | 0.6882 | **0.6874** | **-0.0008** | False |

## 4. Oracle Diagnostic — Gold-Only `[S1]` (`ORACLE_DIAGNOSTIC_NOT_DEPLOYABLE`)

> **Warning:** Gold-only single-document scoring requires oracle knowledge of the reference document and is **NOT a deployable strategy**.

| Case | Group | Gold Doc | Gold Tokens | Full Nano Mean `P` | Gold-Only `P` | Delta (`Oracle − Full`) | Decision |
|---|---|---|---:|---:|---:|---:|---|
| `TRAIN_Q042` | `flip` | `swg21664629.txt` | 978 | 0.7115 | **0.2784** | **-0.4331** | `ABSTAIN` |
| `DEV_Q258` | `flip` | `swg21653905.txt` | 928 | 0.5379 | **0.8265** | **+0.2885** | `ANSWER` |
| `TRAIN_Q554` | `flip` | `swg21438047.txt` | 723 | 0.3986 | **0.3146** | **-0.0840** | `ABSTAIN` |
| `DEV_Q030` | `control` | `swg21636533.txt` | 903 | 0.9245 | **0.9114** | **-0.0131** | `ANSWER` |
| `TRAIN_Q205` | `control` | `swg22004607.txt` | 882 | 0.9091 | **0.7923** | **-0.1169** | `ANSWER` |
| `DEV_Q292` | `control` | `swg21566663.txt` | 536 | 0.6882 | **0.9029** | **+0.2146** | `ANSWER` |
