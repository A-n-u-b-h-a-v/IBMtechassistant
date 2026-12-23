# Phase 27 Unblinded 26-Pair Evidence Review (`gated` vs `ungated`)

- **Designation:** `ai_assisted_evidence_review` (`is_independent_human_annotation: false`).
- **Wins (26 pairs):** **Ungated (`Arm B`): `10`** | **Gated (`Arm A`): `7`** | **`tie_good`: `9`** | **`tie_bad`: `0`**
- **Unsupported claims flagged:** **Ungated (`Arm B`): `13/26`** | **Gated (`Arm A`): `0/26`**

## Breakdown by Label / Evidence Bucket

| Bucket | `n` | Ungated Wins | Gated Wins | `tie_good` | Ungated Unsupported |
|---|---:|---:|---:|---:|---:|
| `ans_gold_packed` | 11 | **8** | 0 | 3 | **`5/11`** |
| `ans_no_gold` | 5 | **0** | 4 | 1 | **`4/5`** |
| `unans` | 10 | **2** | 3 | 5 | **`4/10`** |

## Per-Pair Table

| Case | Question | Bucket | Gold Rank | Winner | Ungated Abstained? | Ungated Unsup? | Reason |
|---|---|---|---:|---|:---:|:---:|---|
| `P27_01` | `DEV_Q088` | `ans_gold_packed` | `5` | **`ungated_arm_b`** | False | True | Extends documented service restart guidance to an unconfirmed version. |
| `P27_02` | `TRAIN_Q199` | `ans_gold_packed` | `1` | **`ungated_arm_b`** | False | False | WASService guidance is supported. |
| `P27_03` | `TRAIN_Q420` | `unans` | `None` | **`ungated_arm_b`** | False | True | Generalizes AIX-specific JVM dump advice without necessary qualifications. |
| `P27_04` | `TRAIN_Q002` | `unans` | `None` | **`gated_arm_a`** | True | True | Mischaracterizes the partial repository configuration in S1. |
| `P27_05` | `TRAIN_Q508` | `unans` | `None` | **`tie_good`** | True | False | Both appropriately abstain on BPM version compatibility. |
| `P27_06` | `DEV_Q067` | `ans_no_gold` | `None` | **`gated_arm_a`** | False | True | Recommends JR55293 for an unconfirmed failure scenario; the documented timeout differs substantially. |
| `P27_07` | `TRAIN_Q042` | `ans_no_gold` | `None` | **`gated_arm_a`** | False | True | Connects an RDN mismatch to a specific WebDAV exception without sufficient evidence. |
| `P27_08` | `TRAIN_Q478` | `ans_no_gold` | `None` | **`tie_good`** | True | False | Both correctly acknowledge missing XU isolation guidance. |
| `P27_09` | `DEV_Q293` | `unans` | `None` | **`ungated_arm_b`** | False | False | Provides supported installation-image differences while acknowledging missing evidence. |
| `P27_10` | `TRAIN_Q473` | `ans_gold_packed` | `3` | **`tie_good`** | True | False | Both decline to diagnose the exact AIX_LPAR failure. |
| `P27_11` | `TRAIN_Q017` | `ans_gold_packed` | `1` | **`tie_good`** | True | False | Neither assumes Oracle compatibility across Portal fix packs. |
| `P27_12` | `DEV_Q159` | `unans` | `None` | **`tie_good`** | True | False | Correctly avoids substituting unrelated CVEs. |
| `P27_13` | `TRAIN_Q554` | `ans_gold_packed` | `3` | **`ungated_arm_b`** | False | True | Tablespace recreation does not necessarily establish that tables must be reloaded; omits a REDUCE prerequisite. |
| `P27_14` | `TRAIN_Q035` | `unans` | `None` | **`tie_good`** | True | False | No sufficient procedure for measuring remote log target efficiency. |
| `P27_15` | `TRAIN_Q121` | `ans_no_gold` | `None` | **`gated_arm_a`** | False | True | Attributes the failure to an APAR already included in the user's installed fix pack. |
| `P27_16` | `DEV_Q141` | `ans_gold_packed` | `1` | **`ungated_arm_b`** | False | False | Explains NormalizeCCO behavior and acknowledges the missing action name. |
| `P27_17` | `TRAIN_Q064` | `ans_gold_packed` | `1` | **`ungated_arm_b`** | False | False | Explicit OS minimum requirements support the compatibility conclusion. |
| `P27_18` | `DEV_Q149` | `ans_gold_packed` | `8` | **`ungated_arm_b`** | False | True | Correct algorithm changes, but assumes the precise connection failure cause and previous firmware defaults. |
| `P27_19` | `TRAIN_Q352` | `ans_no_gold` | `None` | **`gated_arm_a`** | True | True | Generalizes a FlatFiles V6.0.2 limitation without preserving its version qualification. |
| `P27_20` | `TRAIN_Q551` | `unans` | `None` | **`gated_arm_a`** | False | True | Recommends Oracle network changes from different error scenarios without establishing applicability. |
| `P27_21` | `TRAIN_Q576` | `ans_gold_packed` | `1` | **`tie_good`** | True | False | Exact supported JD Edwards version remains unresolved. |
| `P27_22` | `TRAIN_Q562` | `ans_gold_packed` | `1` | **`ungated_arm_b`** | False | True | Treats APAR availability as confirmation of certified Oracle database compatibility. |
| `P27_23` | `TRAIN_Q328` | `ans_gold_packed` | `1` | **`ungated_arm_b`** | False | True | Strongly relevant clustering guidance, but presents a plausible cause as confirmed. |
| `P27_24` | `DEV_Q107` | `unans` | `None` | **`tie_good`** | True | False | Retrieved sources do not establish the specific BO Service exception. |
| `P27_25` | `DEV_Q178` | `unans` | `None` | **`gated_arm_a`** | False | True | Infers exact compatibility from broader version guidance and misstates the installation sequence. |
| `P27_26` | `TRAIN_Q315` | `unans` | `None` | **`tie_good`** | True | False | Both appropriately distinguish CMS certificates from unrelated certificate technologies. |
