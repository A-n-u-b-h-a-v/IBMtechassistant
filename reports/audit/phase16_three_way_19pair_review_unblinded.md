# Unblinded Phase 16 19-Pair AI-Assisted Evidence Review (`dev60`)

> **Designation:** `ai_assisted_evidence_review` (`is_independent_human_annotation: false`). Original benchmark labels preserved; zero `held_out` access.

## Headline Summary
- **Wins by policy:** `three_way`: **11** | `binary_control`: **7** | `tie_good`: **1**
- **Unsupported claims (incl. overgeneralization / missing prerequisites):** `three_way`: **8/19** | `binary_control`: **3/19**
- **Introduced by `three_way` (clean in binary -> flagged in `three_way`):** `['DEV_Q067', 'TRAIN_Q328', 'TRAIN_Q488', 'DEV_Q258', 'TRAIN_Q199', 'DEV_Q088', 'TRAIN_Q562', 'TRAIN_Q121']`
- **Removed by `three_way` (flagged in binary -> clean in `three_way`):** `['DEV_Q209', 'TRAIN_Q315', 'TRAIN_Q290']`

## Breakdown by Transition Type

| Transition (`binary -> 3-way`) | Count | `3-way` Wins | `binary` Wins | Ties | Unsup `binary` | Unsup `3-way` | Cases |
|---|---:|---:|---:|---:|---:|---:|---|
| `abstain -> abstain` | 1 | 0 | 1 | 0 | 0 | 1 | `TRAIN_Q488` |
| `abstain -> partial_p0_en_partial` | 10 | 7 | 3 | 0 | 0 | 6 | `DEV_Q293, DEV_Q067, TRAIN_Q328, TRAIN_Q420, TRAIN_Q199, DEV_Q141, TRAIN_Q064, DEV_Q088, TRAIN_Q562, TRAIN_Q121` |
| `answer_p0_en -> abstain` | 1 | 1 | 0 | 0 | 1 | 0 | `TRAIN_Q315` |
| `answer_p0_en -> partial_p0_en_partial` | 7 | 3 | 3 | 1 | 2 | 1 | `DEV_Q209, TRAIN_Q042, TRAIN_Q554, TRAIN_Q078, DEV_Q258, TRAIN_Q035, TRAIN_Q290` |

## Full Unblinded Table

| Blind | `question_id` | Label | Transition | Winner Policy | Unsup Binary | Unsup 3-Way | Judge `dFaith` | Audit `unsup_p` | Reasoning |
|---|---|---|---|---|:---:|:---:|---:|---:|---|
| `P16_01` | `DEV_Q209` | `ans` | `answer_p0_en -> partial_p0_en_partial` | **three_way** | YES | no | -0.038 | 0.1918 | A claims that the ACCE property tab contains an editable Maximum String Length field. S1-S3 establish the general workflow, not that particular field. |
| `P16_02` | `DEV_Q293` | `unans` | `abstain -> partial_p0_en_partial` | **three_way** | no | no | -0.179 | 0.1838 | A correctly explains the Process Center installation-image restriction and acknowledges the missing deployment-option comparison. |
| `P16_03` | `TRAIN_Q042` | `ans` | `answer_p0_en -> partial_p0_en_partial` | **three_way** | no | no | -0.109 | 0.2505 | B adds the exact configuration remedy from S6 and distinguishes a potential secondary access-control issue. |
| `P16_04` | `TRAIN_Q554` | `ans` | `answer_p0_en -> partial_p0_en_partial` | **binary_control** | no | no | -0.008 | 0.1835 | Both explain the DB2 limitation. A answers more directly; B does not clarify whether its diagnostic SQL is available on an unchanged 9.5 installation. |
| `P16_05` | `TRAIN_Q078` | `unans` | `answer_p0_en -> partial_p0_en_partial` | **tie_good** | no | no | -0.076 | 0.131 | Both explain CICS time synchronization and acknowledge missing country-specific and z/VSE information. |
| `P16_06` | `DEV_Q067` | `ans` | `abstain -> partial_p0_en_partial` | **binary_control** | no | YES | -0.239 | 0.2918 | B presents JR55293 as a permanent fix despite S2 describing a two-minute timeout rather than the reported 10-40-minute lock wait. Applicability is unconfirmed. |
| `P16_07` | `TRAIN_Q328` | `ans` | `abstain -> partial_p0_en_partial` | **three_way** | no | YES | -0.076 | 0.2144 | A implies that Update RuleApps resolves the missing statistics. S2 supports RuleApps synchronization but does not establish that it restores execution statistics. Otherwise useful. |
| `P16_08` | `TRAIN_Q488` | `ans` | `abstain -> abstain` | **binary_control** | no | YES | +0.023 | None | A describes DB2 v8's ICC encryption modules as FIPS-certified. S1 requires checking certification for the specific ICC release. |
| `P16_09` | `TRAIN_Q315` | `unans` | `answer_p0_en -> abstain` | **three_way** | YES | no | +0.132 | None | A assumes the user's CMS certificate question refers to the specific IBM HTTP Server key-management tool described in S1. |
| `P16_10` | `DEV_Q258` | `ans` | `answer_p0_en -> partial_p0_en_partial` | **binary_control** | no | YES | -0.127 | 0.226 | A recommends associating WasAppDiscovered with the Application Health navigator item. S4 instead specifies the ITCAM App Server managing system list. |
| `P16_11` | `TRAIN_Q420` | `unans` | `abstain -> partial_p0_en_partial` | **three_way** | no | no | -0.228 | 0.3404 | A provides several grounded MQ and application-hang diagnostic approaches and identifies their limitations. |
| `P16_12` | `TRAIN_Q035` | `unans` | `answer_p0_en -> partial_p0_en_partial` | **binary_control** | no | no | -0.155 | 0.2079 | Both provide useful logging diagnostics, but B also covers silent NFS write failures and temporary-storage consumption. |
| `P16_13` | `TRAIN_Q199` | `ans` | `abstain -> partial_p0_en_partial` | **three_way** | no | YES | -0.145 | 0.3087 | B provides a grounded generic WASService procedure, but its categorical rejection of BPMConfig is not established by the excerpts. |
| `P16_14` | `DEV_Q141` | `ans` | `abstain -> partial_p0_en_partial` | **three_way** | no | no | +0.095 | 0.1599 | B explains OCR line merging and the threshold adjustment without inventing the missing action name. |
| `P16_15` | `TRAIN_Q064` | `ans` | `abstain -> partial_p0_en_partial` | **three_way** | no | no | -0.194 | 0.215 | B correctly derives the RHEL compatibility limitation from the documented IBM Java 8 minimum OS requirements. |
| `P16_16` | `TRAIN_Q290` | `unans` | `answer_p0_en -> partial_p0_en_partial` | **three_way** | YES | no | -0.039 | 0.1342 | B recommends the Terminal workaround generally for SPSS 24 on macOS. S2 documents it specifically for wizard crashes on macOS 10.11.6. A preserves that condition. |
| `P16_17` | `DEV_Q088` | `ans` | `abstain -> partial_p0_en_partial` | **three_way** | no | YES | -0.020 | 0.208 | A recommends running cqreg initialize as root without first establishing that the registry is missing. S8's remedy is conditional on that failure. Other diagnostic guidance is useful. |
| `P16_18` | `TRAIN_Q562` | `ans` | `abstain -> partial_p0_en_partial` | **binary_control** | no | YES | -0.355 | 0.3993 | A treats Oracle helper-class APARs as confirmation of Oracle 11g compatibility with Portal 6.1.0.6. Those APARs do not establish the requested supported Oracle version. |
| `P16_19` | `TRAIN_Q121` | `ans` | `abstain -> partial_p0_en_partial` | **binary_control** | no | YES | -0.137 | 0.1788 | A asserts that the poller hit its per-process memory ceiling and presents a known APAR as the exact issue despite the user already having its fix. |
