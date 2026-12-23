# Phase 15: Controlled End-to-End Answer-Quality Evaluation (`top-24` vs `top-48`, `dev60`)

- **Collection:** `techqa_wholedoc_v3_1024d` (`max_per_doc=1`, `top_k=8`, `max_context_tokens=6000`)
- **Prompt:** `P0_en` (`grounded_qa_v1_en`, SHA `f89481c661df9c02…`)
- **Generator:** `sensenova-6.8-flash-lite` (via local FreeLLMAPI, **$0.00**, executed ONLY when gate `P >= 0.35`)
- **Gate:** `V3_GATE_INSTRUCTIONS` (`gemini-decision-1`) at frozen `τ=0.35` (cached reused only on exact input/question match)
- **Judge:** Provisional `gemini-decision-1` Judge v2.1 (**potentially circular**: same model family reranks, gates, and judges)
- **Constraints:** **0 paid inference**, **0 `held_out` access**, **no model/prompt/threshold/label changes**, **no production promotion**
- **Blinded answer packet:** [phase15_rerank_depth_blind_answer_packet_dev60.md](file:///home/anubhav/Desktop/TechAssist/reports/audit/phase15_rerank_depth_blind_answer_packet_dev60.md)

## 1. Judge-Free Metrics — Primary (`dev60`, `n=60`: `40` ans, `20` unans, Original Labels)

| Metric | `top-24` | `top-48` | Delta (`48 − 24`) |
|---|---:|---:|---:|
| Infra errors (gate / generation) | 0 / 0 | 0 / 1 | — |
| Gate AUROC | 0.5938 | 0.5787 | -0.0151 |
| Gate-only abstention F1 (`TP/FP/FN/TN`) | 0.3902 (`8/13/12/27`) | 0.4286 (`9/13/11/27`) | +0.0384 |
| **E2E abstention Precision** | 0.3478 | 0.3913 | +0.0435 |
| **E2E abstention Recall** | 0.4000 | 0.4737 | +0.0737 |
| **E2E abstention F1** (`TP/FP/FN/TN`) | **0.3721** (`8/15/12/25`) | **0.4286** (`9/14/10/26`) | **+0.0565** |
| Answerable keep rate (E2E `TN/(TN+FP)`) | 0.6250 | 0.6500 | +0.0250 |
| Extra unans caught by writer beyond gate | 0 | 0 | — |
| **Answerable-only mean token F1** (`n=40`/`40`) | **0.2338** | **0.2379** | **+0.0041** |
| Citation coverage (non-abst ans) | 1.0 (`25/25`) | 1.0 (`26/26`) | — |
| Invalid citation refs | 0 | 0 | — |
| Macro citation doc precision | 0.5413 (`n=25`) | 0.4404 (`n=26`) | -0.1009 |
| Micro citation doc precision | 0.377 (`denom=61`) | 0.3158 (`denom=76`) | -0.0612 |
| CJK answer count | 0 | 0 | — |
| Gate calls (cache / live / 429) | 60 / 0 / 0 | 60 / 0 / 0 | — |
| Gen calls (made / gate-skipped / 429) | 39 / 21 / 10 | 37 / 22 / 1 | — |
| Gen latency p50 / p95 ms (non-skipped) | 14926.58 / 39083.8 | 14884.01 / 37616.27 | — |

## 2. Provisional Judge v2.1 — Secondary (`dev60`, Paired Bootstrap 95% CI, **Potentially Circular**)

> Reranker, sufficiency gate, and judge all use `gemini-decision-1`. Treat scores as provisional only (`n_paired_ok=59`, `n_ans_paired_ok=40`).

| Dimension | `top-24` | `top-48` | Delta (`48 − 24`) | 95% CI | Wins / Losses / Ties |
|---|---:|---:|---:|---|---|
| `context_relevance` | 0.7781 | 0.7761 | **-0.0020** | `[-0.0355, 0.0334]` | `32/26/1` |
| `faithfulness` | 0.8904 | 0.8913 | **+0.0009** | `[-0.0141, 0.0159]` | `27/32/0` |
| `relevance` | 0.8505 | 0.8654 | **+0.0149** | `[-0.0212, 0.0484]` | `32/27/0` |
| `correctness` | 0.6668 | 0.6819 | **+0.0151** | `[-0.0466, 0.0807]` | `28/31/0` |
| `technical_completeness` | 0.8265 | 0.8211 | **-0.0055** | `[-0.0445, 0.031]` | `30/29/0` |
| `citation_support` | 0.9279 | 0.9350 | **+0.0071** | `[-0.0064, 0.0234]` | `23/36/0` |
| `correctness_answerable_only` | 0.7335 | 0.7408 | **+0.0073** | `[-0.0515, 0.0703]` | `22/18/0` |

## 3. Disputed-Label Sensitivity (`n=56`: Excludes 4 Exact Conflicting Duplicates in `dev60`; Original Labels Preserved)

> Excluded ONLY in this sensitivity row: `['DEV_Q189', 'TRAIN_Q022', 'TRAIN_Q238', 'TRAIN_Q551']` (each has an exact normalized duplicate in `dev` with conflicting `is_unanswerable`/`reference_doc_ids` labels). Additional note: Security Bulletin rows `['TRAIN_Q249', 'TRAIN_Q282']` remain included here because they had no conflicting duplicate inside `dev`/`validation`.

| Metric | `top-24` (`n=56`) | `top-48` (`n=56`) | Delta (`48 − 24`) |
|---|---:|---:|---:|
| Gate AUROC | 0.6359 | 0.6141 | -0.0218 |
| E2E abstention F1 (`TP/FP/FN/TN`) | 0.3684 (`7/15/9/25`) | 0.4324 (`8/14/7/26`) | +0.0640 |
| Provisional correctness (all `n=56`) | 0.6854 | 0.7036 | +0.0182 (`[-0.0451, 0.0848]`) |
| Provisional faithfulness (`n=56`) | 0.8938 | 0.8911 | -0.0027 (`[-0.0187, 0.012]`) |
| Provisional technical completeness (`n=56`) | 0.8189 | 0.8143 | -0.0046 (`[-0.0463, 0.0351]`) |
| Provisional citation support (`n=56`) | 0.9346 | 0.9356 | +0.0010 (`[-0.0111, 0.0152]`) |

## 4. Spotlight: 3 Recovered & 2 Lost Packed Gold-Document Cases

### Recovered by `top-48`

#### `DEV_Q149` — Gold `['swg21974106.txt']`
- **Gate `P` (`24 -> 48`):** `0.1004` (`True`) -> `0.5461` (`False`)
- **Abstained E2E (`24 -> 48`):** `True` -> `False` | **Token F1:** `0.0755` -> `0.1702` (`+0.0947`)
- **Provisional Judge (`24 -> 48`):** corr `0.4173` -> `0.8629` (`+0.4456`), faith `0.9553` -> `0.8366`, comp `0.83` -> `0.8416`, cite_sup `0.9657` -> `0.9245`
- **Reference answer:** `Disabled diffie-hellman-group-exchange-sha1 and diffie-hellman-group1-sha1 algorithms by default. Disabled MD5-based MAC algorithms. Limited DH-GEX to 4096 bits for Cisco devices.`
**`top-24` answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```
**`top-48` answer:**
```text
After upgrading to DataPower 7.5.2, SSH connections can fail because DataPower changed its default SSH algorithm configuration. In 7.5, DataPower disabled the legacy key exchange algorithms `diffie-hellman-group-exchange-sha1` and `diffie-hellman-group1-sha1`, and disabled MD5-based MAC algorithms by default [S8]. If your SSH client or peer is configured to use one of these older algorithms, the handshake will fail.

To restore compatibility, enable legacy KEX with the `enable-legacy-kex yes` command in the SSH server profile (available in 7.5.2.0) or SSH client profile (available in 7.5.2.7) [S8]. This change was introduced in 7.5.2, which explains why the same configuration worked on 7.2.

Additionally, DataPower changed its SSH version banner to `DataPowerSSH_1.12` and now uses a customized open source SSH implementation [S2], which may affect clients that expect the old banner. If the connection ends with reason code 255, APAR IT18467 documents this behavior after upgrade to 7.5.2, with a fix in 7.5.2.3 [S1]. If you are using DataPower as an outbound SSH/SFTP client, APAR IT24620 also documents occasional I/O errors and handshake failures, fixed in 7.5.2.14 [S4].
```

#### `TRAIN_Q017` — Gold `['swg27019359.txt']`
- **Gate `P` (`24 -> 48`):** `0.0985` (`True`) -> `0.0937` (`True`)
- **Abstained E2E (`24 -> 48`):** `True` -> `True` | **Token F1:** `0.0000` -> `0.0000` (`+0.0000`)
- **Provisional Judge (`24 -> 48`):** corr `0.6404` -> `0.323` (`-0.3174`), faith `0.9579` -> `0.9637`, comp `0.7641` -> `0.8527`, cite_sup `0.9667` -> `0.9732`
- **Reference answer:** `Oracle 11gR2 V11.2.0.1 (including RAC)`
**`top-24` answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```
**`top-48` answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

#### `TRAIN_Q199` — Gold `['swg21397335.txt']`
- **Gate `P` (`24 -> 48`):** `0.2396` (`True`) -> `0.4123` (`False`)
- **Abstained E2E (`24 -> 48`):** `True` -> `False` | **Token F1:** `0.1064` -> `0.2266` (`+0.1202`)
- **Provisional Judge (`24 -> 48`):** corr `0.3946` -> `0.7036` (`+0.3090`), faith `0.8812` -> `0.6957`, comp `0.6898` -> `0.4256`, cite_sup `0.9629` -> `0.8578`
- **Reference answer:** `Place the WASServiceCmd.exe utility in the following directory:
    
    install_root\bin 
    
 2. Launch the command from the command line. 
    
    
 3. The WASServiceCmd utility prompts you to select specific options and settings from a list and then calls the WASService.exe command passing all selected parameters. This greatly reduces the time it takes to create a Windows service for WebSphere Application Server and reduces the opportunity for user errors.`
**`top-24` answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```
**`top-48` answer:**
```text
To start the BPM 8.5.0.1 Process Center Deployment Manager (DMgr) as a managed Windows service, use the **WASService.exe** utility (or **WASServiceHelper.bat** for WebSphere Application Server v8 and later) that ships with the product [S1]. This creates a Windows service that starts the DMgr independently of the logged‑in user, so it will not stop when you log out [S2][S4].

**Steps:**

1. Open a command prompt and navigate to the WebSphere bin directory, for example:
   ```
   cd C:\IBM\WebSphere\AppServer\bin
   ```
   [S2]

2. Run the `WASService` command to add the DMgr service. Use the following syntax (replace the paths with your actual installation and profile locations):
   ```
   WASService -add "Deployment Manager" -serverName "dmgr" -profilePath "C:\IBM\WebSphere\AppServer\profiles\Dmgr01" -wasHome "C:\IBM\WebSphere\AppServer" -logRoot "C:\IBM\WebSphere\AppServer\profiles\Dmgr01\logs\dmgr" -logFile "C:\IBM\WebSphere\AppServer\profiles\Dmgr01\logs\dmgr\startServer.log" -restart true -startType automatic
   ```
   [S2][S4]

   - `-serverName` is the name of the server (here `dmgr`) [S2][S4].
   - `-profilePath` is the full path to the DMgr profile [S2][S4].
   - `-wasHome` is the WebSphere installation root [S2][S4].
   - `-logRoot` and `-logFile` specify the log location [S2][S4].
   - `-restart true` automatically restarts the service if it fails [S4].
   - `-startType` can be `automatic`, `manual`, or `disabled` [S7]. Use `automatic` to start the service when the OS reboots [S2].

3. For the Node Agent and application servers (e.g., the Process Server), create similar services with the appropriate `-serverName` and `-profilePath` values [S4].

**Note on BPMConfig:** The provided sources do not mention `BPMConfig -start dmgrprofile` as a method for creating a Windows service. The documented approach is to use `WASService.exe` (or `WASServiceHelper.bat`) as shown above [S1][S2][S4].
```

### Lost packed gold doc under `top-48`

#### `DEV_Q258` — Gold `['swg21653905.txt']`
- **Gate `P` (`24 -> 48`):** `0.5379` (`False`) -> `0.0851` (`True`)
- **Abstained E2E (`24 -> 48`):** `False` -> `True` | **Token F1:** `0.1376` -> `0.1463` (`+0.0087`)
- **Provisional Judge (`24 -> 48`):** corr `0.9246` -> `0.5817` (`-0.3429`), faith `0.9079` -> `0.9422`, comp `0.9527` -> `0.4459`, cite_sup `0.9288` -> `0.9726`
- **Reference answer:** `If you see Unknown, then you know the baselining has not started or not been calculated.`
**`top-24` answer:**
```text
Based on the provided excerpts, the **“Unknown” value for the ITCAM WAS Application Status attribute** in the Application Health workspace means that **baselining has not started or has not been calculated** for that application [S4]. In other words, no baseline threshold has been established yet, so the health status cannot yet be determined as Good, Fair, or Bad.

This is why your situation `*IF *VALUE Application_Health_Status.Application_Status *NE Running` fires: **“Unknown” is not equal to “Running”**, so the condition is true and the alert is generated.

To resolve this, you need to start baselining for the application. By default, baselining is enabled with the **WasAppDiscovered** situation; if that situation is not enabled, you should enable it and assign it to the ITCAM App Server managing system list [S4]. You can also run the **Take Action → Start_Baselining** on the application, specifying the Period, Update_Interval, and Run_Clean values [S4]. Once baselining has completed, the **Unknown** values should change to **Good, Fair, or Bad** depending on the threshold values [S4].
```
**`top-48` answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

#### `TRAIN_Q042` — Gold `['swg21664629.txt']`
- **Gate `P` (`24 -> 48`):** `0.7115` (`False`) -> `0.0959` (`True`)
- **Abstained E2E (`24 -> 48`):** `False` -> `True` | **Token F1:** `0.4615` -> `0.1231` (`-0.3384`)
- **Provisional Judge (`24 -> 48`):** corr `0.8695` -> `0.2988` (`-0.5707`), faith `0.9288` -> `0.8737`, comp `0.77` -> `0.2565`, cite_sup `0.9682` -> `0.9528`
- **Reference answer:** `Create/update the store.puma_default.user.fbadefault.filter custom property for the WP PumaStoreService Resource Environment Provider via the Integrated Solutions Console to an attribute that exists for all Portal users in the backend user registry (for example, "cn").`
**`top-24` answer:**
```text
The likely reason is that the authenticated non-admin user does not have the attribute defined in the backend user registry that matches the `store.puma_default.user.fbadefault.filter` property in the WP PumaStoreService Resource Environment Provider. This missing attribute causes the JCR logon to fail with `User id can not be null`, which is the exception shown in the portal logs [S6].
```
**`top-48` answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

## 5. Paired Per-Question Table (All 60 `dev60` Questions)

| Question | Label | `P(24->48)` | `Abst(24->48)` | `TokF1(24->48)` | `dCorr` | `dFaith` | `dComp` | `dCiteSup` | `CitP(24->48)` | Notes |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `DEV_Q008` | ans | 0.772->0.658 | 0->0 | 0.131->0.109 | -0.031 | -0.034 | -0.019 | -0.013 | 0.5->0.5 |  |
| `DEV_Q030` | ans | 0.925->0.903 | 0->0 | 0.292->0.296 | +0.029 | +0.005 | +0.005 | -0.046 | 0.3333->0.3333 |  |
| `DEV_Q067` | ans | 0.202->0.266 | 1->1 | 0.092->0.092 | +0.046 | +0.017 | +0.128 | +0.011 | — |  |
| `DEV_Q076` | unans | 0.405->0.410 | 0->0 | — | +0.000 | +0.000 | +0.000 | +0.000 | — | INFRA_ERR:gen24=complete,gen48=infra_error |
| `DEV_Q088` | ans | 0.243->0.236 | 1->1 | 0.131->0.131 | +0.015 | +0.108 | +0.171 | -0.005 | — |  |
| `DEV_Q106` | ans | 0.830->0.869 | 0->0 | 0.231->0.213 | +0.032 | -0.005 | +0.024 | -0.011 | 0.3333->0.25 |  |
| `DEV_Q107` | unans | 0.059->0.086 | 1->1 | — | -0.014 | -0.004 | +0.008 | -0.002 | — |  |
| `DEV_Q141` | ans | 0.282->0.327 | 1->1 | 0.070->0.070 | +0.072 | -0.038 | -0.051 | -0.042 | — |  |
| `DEV_Q147` | unans | 0.656->0.588 | 0->0 | — | +0.076 | +0.086 | +0.031 | +0.059 | — |  |
| `DEV_Q149` | ans | 0.100->0.546 | 1->0 | 0.075->0.170 | +0.446 | -0.119 | +0.012 | -0.041 | None->0.25 | RECOVERED |
| `DEV_Q153` | ans | 0.476->0.404 | 0->0 | 0.284->0.392 | +0.007 | -0.012 | -0.018 | -0.003 | 1.0->1.0 |  |
| `DEV_Q159` | unans | 0.047->0.061 | 1->1 | — | -0.008 | -0.009 | -0.006 | -0.005 | — |  |
| `DEV_Q178` | unans | 0.123->0.198 | 1->1 | — | -0.007 | +0.001 | +0.001 | -0.007 | — |  |
| `DEV_Q189` | unans | 0.849->0.836 | 0->0 | — | -0.010 | +0.078 | -0.006 | +0.171 | — | DISPUTED_DUP |
| `DEV_Q209` | ans | 0.582->0.493 | 0->0 | 0.506->0.541 | -0.021 | +0.033 | -0.027 | +0.079 | 0.2->0.25 |  |
| `DEV_Q258` | ans | 0.538->0.085 | 0->1 | 0.138->0.146 | -0.343 | +0.034 | -0.507 | +0.044 | 1.0->None | LOST_PACKED |
| `DEV_Q291` | ans | 0.800->0.869 | 0->0 | 0.298->0.278 | +0.024 | +0.013 | -0.047 | +0.027 | 0.3333->0.5 |  |
| `DEV_Q292` | ans | 0.688->0.675 | 0->0 | 0.423->0.430 | -0.001 | -0.020 | -0.000 | -0.025 | 0.3333->0.3333 |  |
| `DEV_Q293` | unans | 0.266->0.267 | 1->1 | — | -0.006 | -0.007 | -0.003 | +0.001 | — |  |
| `TRAIN_Q001` | ans | 0.866->0.877 | 0->0 | 0.310->0.368 | +0.037 | +0.047 | +0.038 | +0.040 | 0.3333->0.3333 |  |
| `TRAIN_Q002` | unans | 0.135->0.159 | 1->1 | — | +0.015 | -0.008 | +0.005 | +0.010 | — |  |
| `TRAIN_Q017` | ans | 0.098->0.094 | 1->1 | 0.000->0.000 | -0.317 | +0.006 | +0.089 | +0.006 | — | RECOVERED |
| `TRAIN_Q022` | unans | 0.533->0.718 | 0->0 | — | -0.087 | +0.090 | +0.018 | +0.072 | — | DISPUTED_DUP |
| `TRAIN_Q033` | ans | 0.702->0.699 | 0->0 | 0.231->0.302 | -0.032 | +0.025 | +0.003 | +0.002 | 0.0->0.0 |  |
| `TRAIN_Q035` | unans | 0.471->0.243 | 0->1 | — | +0.848 | +0.116 | +0.121 | +0.076 | — |  |
| `TRAIN_Q042` | ans | 0.712->0.096 | 0->1 | 0.462->0.123 | -0.571 | -0.055 | -0.513 | -0.015 | 1.0->None | LOST_PACKED |
| `TRAIN_Q060` | ans | 0.949->0.977 | 0->0 | 0.313->0.231 | -0.006 | -0.013 | -0.001 | -0.000 | 1.0->0.5 |  |
| `TRAIN_Q064` | ans | 0.235->0.401 | 1->0 | 0.000->0.110 | +0.691 | -0.058 | +0.482 | -0.013 | None->0.5 |  |
| `TRAIN_Q068` | ans | 0.926->0.908 | 0->0 | 0.380->0.460 | -0.011 | -0.005 | -0.020 | -0.007 | 0.25->0.3333 |  |
| `TRAIN_Q075` | ans | 0.770->0.739 | 0->0 | 0.364->0.393 | +0.025 | +0.023 | +0.015 | -0.008 | 1.0->1.0 |  |
| `TRAIN_Q076` | ans | 0.828->0.734 | 0->0 | 0.478->0.430 | +0.021 | -0.014 | +0.017 | +0.016 | 1.0->1.0 |  |
| `TRAIN_Q078` | unans | 0.466->0.622 | 0->0 | — | -0.030 | +0.033 | +0.026 | -0.046 | — |  |
| `TRAIN_Q121` | ans | 0.353->0.122 | 1->1 | 0.207->0.083 | +0.197 | +0.040 | -0.051 | +0.084 | — |  |
| `TRAIN_Q126` | ans | 0.897->0.916 | 0->0 | 0.301->0.309 | -0.000 | -0.004 | +0.003 | -0.019 | 1.0->1.0 |  |
| `TRAIN_Q199` | ans | 0.240->0.412 | 1->0 | 0.106->0.227 | +0.309 | -0.185 | -0.264 | -0.105 | None->0.25 | RECOVERED |
| `TRAIN_Q205` | ans | 0.909->0.916 | 0->0 | 0.354->0.283 | +0.024 | -0.005 | +0.002 | +0.024 | 0.3333->0.3333 |  |
| `TRAIN_Q238` | unans | 0.940->0.872 | 0->0 | — | -0.001 | +0.035 | -0.095 | +0.124 | — | DISPUTED_DUP |
| `TRAIN_Q249` | unans | 0.956->0.914 | 0->0 | — | -0.032 | -0.018 | +0.037 | -0.007 | — |  |
| `TRAIN_Q282` | unans | 0.937->0.947 | 0->0 | — | -0.081 | -0.014 | -0.006 | +0.006 | — |  |
| `TRAIN_Q290` | unans | 0.443->0.712 | 0->0 | — | -0.216 | -0.011 | -0.017 | -0.012 | — |  |
| `TRAIN_Q302` | ans | 0.877->0.906 | 0->0 | 0.245->0.228 | -0.001 | -0.029 | -0.018 | -0.054 | 1.0->0.3333 |  |
| `TRAIN_Q315` | unans | 0.368->0.323 | 0->1 | — | +0.831 | +0.139 | +0.172 | +0.065 | — |  |
| `TRAIN_Q328` | ans | 0.168->0.133 | 1->1 | 0.139->0.139 | -0.050 | +0.016 | -0.218 | +0.016 | — |  |
| `TRAIN_Q352` | ans | 0.057->0.054 | 1->1 | 0.206->0.206 | -0.329 | -0.035 | -0.176 | -0.014 | — |  |
| `TRAIN_Q357` | ans | 0.824->0.892 | 0->0 | 0.667->0.659 | +0.018 | +0.061 | -0.019 | -0.005 | 0.5->1.0 |  |
| `TRAIN_Q369` | ans | 0.709->0.819 | 0->0 | 0.396->0.487 | +0.013 | +0.054 | +0.146 | +0.260 | 0.5->0.5 |  |
| `TRAIN_Q405` | unans | 0.683->0.621 | 0->0 | — | +0.006 | -0.099 | -0.010 | -0.105 | — |  |
| `TRAIN_Q420` | unans | 0.245->0.405 | 1->0 | — | -0.700 | -0.170 | +0.005 | -0.032 | — |  |
| `TRAIN_Q448` | ans | 0.658->0.559 | 0->0 | 0.339->0.289 | -0.128 | -0.102 | -0.147 | -0.011 | 0.5->0.25 |  |
| `TRAIN_Q451` | ans | 0.682->0.670 | 0->0 | 0.115->0.072 | +0.004 | +0.004 | -0.076 | -0.007 | 0.5->0.3333 |  |
| `TRAIN_Q452` | ans | 0.852->0.878 | 0->0 | 0.436->0.456 | -0.023 | -0.028 | -0.014 | -0.012 | 0.25->0.1667 |  |
| `TRAIN_Q473` | ans | 0.166->0.096 | 1->1 | 0.056->0.056 | -0.015 | -0.006 | -0.119 | -0.019 | — |  |
| `TRAIN_Q478` | ans | 0.074->0.112 | 1->1 | 0.073->0.073 | -0.001 | +0.067 | -0.059 | -0.026 | — |  |
| `TRAIN_Q488` | ans | 0.594->0.672 | 1->1 | 0.113->0.196 | +0.084 | +0.013 | +0.327 | +0.019 | — |  |
| `TRAIN_Q508` | unans | 0.186->0.076 | 1->1 | — | +0.027 | -0.002 | +0.009 | +0.004 | — |  |
| `TRAIN_Q538` | ans | 0.786->0.944 | 0->0 | 0.210->0.255 | +0.022 | +0.038 | +0.247 | -0.038 | 0.0->0.0 |  |
| `TRAIN_Q551` | unans | 0.119->0.121 | 1->1 | — | -0.015 | -0.001 | +0.013 | -0.004 | — | DISPUTED_DUP |
| `TRAIN_Q554` | ans | 0.399->0.383 | 0->0 | 0.154->0.186 | +0.020 | +0.018 | +0.042 | -0.024 | 0.3333->0.2 |  |
| `TRAIN_Q562` | ans | 0.311->0.288 | 1->1 | 0.000->0.000 | +0.076 | -0.014 | +0.064 | -0.007 | — |  |
| `TRAIN_Q576` | ans | 0.102->0.105 | 1->1 | 0.028->0.028 | -0.041 | -0.026 | -0.078 | -0.005 | — |  |
