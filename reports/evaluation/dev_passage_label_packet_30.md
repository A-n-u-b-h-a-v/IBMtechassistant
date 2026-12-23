# Bounded 30-Question Dev Passage-Label Review Sheet

- **Split:** `dev` only (zero held-out access).
- **Status:** AI-assisted draft review (labeled from exact packed contexts in `.cache/evaluation/phase9a_consolidation/`; awaiting independent human verification). Do not treat as independent human ground truth without review.
- **Rubric:** Mark each system's packed evidence (`v1_2_fixed` and `v2_doc2`) as `sufficient` | `partial` | `insufficient` | `unanswerable_ok` and record which `[S#]` markers actually contain answer-bearing text.
- **Buckets:** `{'v2_regression': 6, 'doc_hit_low_corr': 2, 'unanswerable': 4, 'control_other': 18}` | **Suites:** `{'techqa_rag_eval_v1.1': 13, 'watsonx_docs_qa_v1.1': 9, 'redbooks_eval_v1': 8}`

---

## PL30_01 — `techqa_rag_eval_v1.1` / `DEV_Q166` (`v2_regression`)

- **Unanswerable ground truth:** `True`
- **Question:** Which version of the WebSphere MQ Resource Adapter is shipped with  WebSphere Application Server?

Which version of WebSphere MQ JCA resource adapter is shipped with WebSphere Application Server ? 
- **Reference doc(s):** `[]` | **Reference page(s):** `[]`
- **Reference answer:** -

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`None`, abstained=`True`, supplied=`7`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts mention that WebSphere Application Server ships a version of the WebSphere MQ JCA resource adapter and that updates are included in WAS fix packs (e.g., [S1], [S6], [S7]), but they do not specify a single definitive version for the resource adapter shipped with WebSphere Application Server. The excerpts reference multiple update ver

**V2 (`v2_doc2`)** — gold_in_ctx=`None`, abstained=`False`, supplied=`8`
> The provided excerpts do not identify a single universal version of the WebSphere MQ JCA resource adapter shipped with all WebSphere Application Server releases. Instead, the adapter version is updated through WAS fix packs and varies by WAS release/fix pack [S4].  Examples from the excerpts:  - WAS 7.0.0.33 and 8.0.0.9 shipped with WMQ RA version 7.0.1.12 [S5]. - WAS 7.0.0.41 and 8.0.0.12 shipped with WMQ RA version 7.0.1.13 [S7]. - WAS later sh

- **Human label:** `v1_2`: [ ] sufficient  [ ] partial  [ ] insufficient  [x] unanswerable_ok | `S#`: `none`
- **Human label:** `v2`: [ ] sufficient  [ ] partial  [ ] insufficient  [x] unanswerable_ok | `S#`: `none`
- **Notes:** Both contexts contain only fix-pack update APARs and general support statements, not a single universal shipped version. V1.2 abstained properly; V2 failed to abstain and answered with fix-pack examples.

---

## PL30_02 — `techqa_rag_eval_v1.1` / `DEV_Q193` (`v2_regression`)

- **Unanswerable ground truth:** `False`
- **Question:** Are there any probes that can connecto the Nokia NSP EPC v17.9 and Nokia NSP RAN v17.3 using JMS/HTTP?

The customer has asked if there are any probes that can connect to their Nokia servers, both of which use a HTTP/JMS interface:

 Nokia NSP EPC v17.9 
 Nokia NSP RAN v17.3 
- **Reference doc(s):** `['swg22005197.txt']` | **Reference page(s):** `[]`
- **Reference answer:** This probe is written to support Nokia Network Functions Manager for Packet release 17.3.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`False`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.  The excerpts discuss IBM probes for Nokia NetAct 3GPP (e.g., `nco_p_nokia_netact_3gpp`) that use CORBA/IIOP interfaces (IOR files, NamingServiceIORRequest, AlarmIRPName, etc.) [S1][S2][S4][S5][S6][S8]. They do not mention Nokia NSP EPC v17.9 or Nokia NSP RAN v17.3, nor do they describe any probe that connects via JMS/HTTP to those specific prod

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`True`, supplied=`7`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.  The excerpts discuss Nokia NetAct 3GPP (CORBA) probes [S1][S2][S5][S6], a probe for Nokia Network Functions Manager for Packet (NFM-P) release 17.3 [S3], and JMS-related items for Alcatel-Lucent 5620 SAM [S4] and NSP NFM-P [S7]. However, none of the excerpts mention **Nokia NSP EPC v17.9** or **Nokia NSP RAN v17.3**, nor do they describe any pr

- **Human label:** `v1_2`: [ ] sufficient  [ ] partial  [x] insufficient  [ ] unanswerable_ok | `S#`: `none`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S3`
- **Notes:** V1.2 misses gold doc `swg22005197.txt` (only NetAct 3GPP CORBA and SAM 5620). V2 retrieves `swg22005197.txt` Abstract in `[S3]` with the verbatim reference answer, though V2 still abstained due to EPC/RAN vs NFM-P naming mismatch.

---

## PL30_03 — `techqa_rag_eval_v1.1` / `DEV_Q206` (`v2_regression`)

- **Unanswerable ground truth:** `False`
- **Question:** Why does nco_confpack -export fail with the message "Tool in menu but not found"?



I tried to export OMNIbus configuration using nco_confpack command and I get the following message:

Tool in menu but not found, menu: AlertsMenu, tool: Close

I've also tried using it with -list command and I get the same error.

Why is this happening?
- **Reference doc(s):** `['swg21672071.txt']` | **Reference page(s):** `[]`
- **Reference answer:** The menu AlertsMenu has a tool in it called CLEAR_LWY, however the tool no longer exists.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.  The excerpts only show the error symptom "Tool in menu but not found" (e.g., [S1][S3]) but do not explain why it occurs during `nco_confpack -export` or `-list`. [S7] mentions that orphaned tool access data from a deleted group can cause `nco_confpack` export to fail, but it does not link this to the specific "Tool in menu but not found" error 

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources document that the error "Tool in menu but not found" can occur when running `nco_confpack -list` or `-export` [S1][S3], but they do not explain the root cause for the specific `AlertsMenu` / `Close` tool combination. No excerpt provides a cause, resolution, or technical explanation for this particular failure.

- **Human label:** `v1_2`: [ ] sufficient  [ ] partial  [x] insufficient  [ ] unanswerable_ok | `S#`: `none`
- **Human label:** `v2`: [ ] sufficient  [ ] partial  [x] insufficient  [ ] unanswerable_ok | `S#`: `none`
- **Notes:** Both systems retrieve `[S1]` Overview and `[S3]` Symptom of `swg21672071.txt` showing the error string, but neither retrieves the Cause chunk explaining that the tool no longer exists.

---

## PL30_04 — `techqa_rag_eval_v1.1` / `TRAIN_Q576` (`v2_regression`)

- **Unanswerable ground truth:** `False`
- **Question:** JD Edwards Adapter supported in BPM 8.5.6?



Hi experts, I have a question about the support for the JD Edwards Adapter in BPM 8.5.6, because the Infocenter for BPM 8.5.6 doesn't have a detailed explanation for this adapter unlike infocenter for BPM 8.5.5, I just wondering which is the most current version of JD Edwards supported in this Adapter ?
- **Reference doc(s):** `['swg27021012.txt']` | **Reference page(s):** `[]`
- **Reference answer:** Supported JD Edwards versions  * EnterpriseOne Tools 8.97, 8.98 ( JD Edwards Adapter Inbound, Outbound operations) 
 * EnterpriseOne Tools 9.1 ( JD Edwards Adapter from Version 7.5.0.2 onwards) 
 * EnterpriseOne Tools 9.1.4 ( JD Edwards Adapter from Version 7.5.0.5_IF06 onwards)

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts describe system requirements for IBM WebSphere Adapter for JD Edwards versions 7.5, 7.0, 6.0.2.3, and 2.0.4, as well as Optim solutions for JD Edwards, but none of them mention BPM 8.5.6 or the adapter's compatibility with that specific BPM version. To answer accurately, we would need documentation that explicitly states whether the

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts describe supported JD Edwards EnterpriseOne versions for the IBM WebSphere Adapter for JD Edwards (e.g., EnterpriseOne Tools 8.97, 8.98, 9.1, and 9.1.4) [S2], but they do not mention BPM 8.5.6 or the specific adapter support in that BPM version. Therefore, we cannot determine the most current JD Edwards version supported in BPM 8.5.

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S2`
- **Notes:** Both retrieve `swg27021012.txt` Abstract (`[S1]` in V1.2, `[S2]` in V2) listing EnterpriseOne Tools 8.97, 8.98, 9.1, and 9.1.4 verbatim; both generators abstained because BPM 8.5.6 is not explicitly named.

---

## PL30_05 — `techqa_rag_eval_v1.1` / `DEV_Q290` (`v2_regression`)

- **Unanswerable ground truth:** `False`
- **Question:** Is using a monitored JBoss server with ITCAM supported in a Windows Service?

Is using a monitored JBoss server with ITCAM supported in a Windows Service? 
- **Reference doc(s):** `['swg21967756.txt']` | **Reference page(s):** `[]`
- **Reference answer:** The JBoss service is not available to run as a Windows service when configured with the ITCAM for J2EE agent/DC because this involves changes to the JBoss native connector files and this is currently not supported.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> No. Using a monitored JBoss Application Server with ITCAM for J2EE is **not supported** when configured as a Windows service. The JBoss service is not available to run as a Windows service when configured with the ITCAM for J2EE agent/DC because this involves changes to the JBoss native connector files, and this is currently not supported. Additionally, there is no option to specify the Service name when configuring the JBoss server during the co

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts mention JBoss server configuration issues ([S3][S5]), running JBoss as a Windows service ([S4]), and Tomcat data collector as a Windows service ([S6][S7]), but none explicitly state whether a monitored JBoss server with ITCAM for J2EE is supported in a Windows service.

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S3`
- **Human label:** `v2`: [ ] sufficient  [ ] partial  [x] insufficient  [ ] unanswerable_ok | `S#`: `none`
- **Notes:** V1.2 retrieves `swg21967756.txt` Answer in `[S3]` verbatim. V2 retrieves only Question (`[S1]`) and Overview (`[S2]`) of `swg21967756.txt`, dropping the Answer chunk.

---

## PL30_06 — `watsonx_docs_qa_v1.1` / `train_19` (`v2_regression`)

- **Unanswerable ground truth:** `False`
- **Question:** What are the different types of classification algorithms that can be used to train a custom classification model?
- **Reference doc(s):** `['9E2277EC0ED75EC2871C8BCCB4B9AF3F78350C9B']` | **Reference page(s):** `[]`
- **Reference answer:** There are three different families of classification algorithms that can be used to train a custom classification model: classic machine learning using SVM (Support Vector Machines), deep learning using CNN (Convolutional Neural Networks), and a transformer-based algorithm using a pre-trained transformer model.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> 根据提供的资料，训练自定义分类模型可以使用以下不同类型的分类算法：  - **经典机器学习（SVM，支持向量机）** [S1] - **深度学习（CNN，卷积神经网络）** [S1] - **基于预训练Transformer的算法**，包括：   - Runtime 23.1：Slate IBM Foundation模型 [S1][S5]   - Runtime 22.x：Google BERT Multilingual模型 [S1]   - 自定义Transformer模型，使用Hugging Face提供的预训练模型（仅Runtime 23.1）[S2] - **Ensemble集成分类器**，它结合了CNN、SVM with TF-IDF和SVM with USE三种算法，通过加权平均进行预测 [S1][S3]  这些算法支持多标签、多类、单标签和二元分类任务 [S1]。

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> 根据提供的证据，可用于训练自定义分类模型的算法主要分为三类算法族，以及一个集成分类器：  - **经典机器学习**：使用支持向量机（SVM）算法 [S1]。 - **深度学习**：使用卷积神经网络（CNN）算法 [S1]。 - **基于Transformer的预训练模型**：Runtime 23.1 使用 Slate IBM Foundation 模型，Runtime 22.x 使用 Google BERT Multilingual 模型 [S1]。 - **集成分类器**：Watson Natural Language Processing 库提供的 Ensemble 分类器，结合不同分类算法并通过多数投票进行预测 [S1]。  此外，[S2] 列出了 AutoAI 默认用于分类模型选择的算法，包括决策树、Extra Trees、梯度提升树、LGBM、逻辑回归、随机森林、Snap 系列（如 SnapSVMClassifier、SnapRandomForestClassifier 等）以

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Notes:** Both retrieve `[S1]` from the gold doc listing all three algorithm families (SVM, CNN, pre-trained transformer) verbatim. (Note: both generators responded in Chinese to an English question.)

---

## PL30_07 — `techqa_rag_eval_v1.1` / `TRAIN_Q019` (`doc_hit_low_corr`)

- **Unanswerable ground truth:** `False`
- **Question:** i cannot enter SPSS statistics trial program



I've downloaded the 14-days trial of SPSS subscription for 32bit, windows. After opening the program I'm asked to login and after entering my username and password a blank page comes up. And there is no way to proceed from here. I already saw previous answers about SPSS trial Login error, and there is a link(https://ibm.box.com/s/huaafbjzabkyblh47n7g4l0o4gxp4zdy) to download the zip file of 'jxbrowser'. But i cannot enter the link, and the webpage says "probably the address was changed or deleted."

i'm using Windows 7(32bit), and just want to know how can i resolve it.

- **Reference doc(s):** `['swg22001418.txt']` | **Reference page(s):** `[]`
- **Reference answer:** The most likely cause of this issue is installation of the 32bit IBM SPSS Statistics Subscription software on a 64bit machine. To fix the issue, please uninstall the 32bit and download and install the 64bit application from your Products & Services window on IBM.com. If you find that this does not resolve your issue, you have a new issue. Please open a Service Request using the Client Support Portal: http://ibm.biz/IBMClientSuccessPortal

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`True`, supplied=`7`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.  The only directly relevant excerpt [S1] addresses a big white screen after login for IBM SPSS Statistics Subscription, but it attributes the issue to installing the 32-bit subscription on a 64-bit machine and recommends uninstalling the 32-bit version and installing the 64-bit version from your Products & Services window [S1]. Since you are usi

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.  The only relevant excerpt is [S3], which addresses a blank/white screen after login for IBM SPSS Statistics Subscription. However, that solution applies specifically to the case where the **32-bit** subscription software is installed on a **64-bit** machine — the fix is to uninstall the 32-bit version and install the 64-bit version [S3]. Your e

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S3`
- **Notes:** Both retrieve the exact `swg22001418.txt` FAQ Answer (`[S1]` in V1.2, `[S3]` in V2); both generators abstained because the user reported Windows 7 32-bit rather than a 64-bit machine.

---

## PL30_08 — `redbooks_eval_v1` / `RB_Q093` (`unanswerable`)

- **Unanswerable ground truth:** `True`
- **Question:** What PostgreSQL 17 `shared_buffers` percentage is recommended inside the DataPower XB60 active/active load balancer?
- **Reference doc(s):** `[]` | **Reference page(s):** `[]`
- **Reference answer:** INSUFFICIENT_EVIDENCE: None of the five local IBM Redbooks PDFs contain information about this topic.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`None`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts discuss DataPower load balancing, DB2 buffer pools, and WebSphere tuning, but none mention PostgreSQL 17, `shared_buffers`, or any recommended percentage for the DataPower XB60 active/active load balancer.

**V2 (`v2_doc2`)** — gold_in_ctx=`None`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources contain no information about PostgreSQL 17, `shared_buffers` configuration, or any recommended percentage for the DataPower XB60 active/active load balancer. The excerpts discuss DataPower B2B active/active HA, load balancer groups, logging, and DB2/WebSphere tuning, but none address PostgreSQL 17 `shared_buffers` settings.

- **Human label:** `v1_2`: [ ] sufficient  [ ] partial  [ ] insufficient  [x] unanswerable_ok | `S#`: `none`
- **Human label:** `v2`: [ ] sufficient  [ ] partial  [ ] insufficient  [x] unanswerable_ok | `S#`: `none`
- **Notes:** No excerpt mentions PostgreSQL 17 or `shared_buffers`; both systems abstained properly.

---

## PL30_09 — `techqa_rag_eval_v1.1` / `DEV_Q136` (`unanswerable`)

- **Unanswerable ground truth:** `True`
- **Question:** Compose tab appears disabled and project is not editable in Decision Center

I have upgraded my ODM version and a project in Decision Center appears non editable :

the compose tab is disabled
in explore tab there are no new nor edit button
- **Reference doc(s):** `[]` | **Reference page(s):** `[]`
- **Reference answer:** -

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`None`, abstained=`True`, supplied=`6`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts describe various ODM-related defects (e.g., rule rollback issues, toolbar customization inconsistencies, category filtering problems) but none address the specific symptom of a disabled Compose tab or non-editable project in Decision Center after an ODM upgrade. Missing evidence would include documentation or APARs specifically cove

**V2 (`v2_doc2`)** — gold_in_ctx=`None`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.  The user's specific symptoms — the **Compose tab being disabled** and the **Explore tab lacking New/Edit buttons** after an ODM upgrade — are not described in any of the provided excerpts. The only excerpt that touches on Decision Center post-migration behavior is [S3], which addresses a different symptom: the **Decision Center console failing 

- **Human label:** `v1_2`: [ ] sufficient  [ ] partial  [ ] insufficient  [x] unanswerable_ok | `S#`: `none`
- **Human label:** `v2`: [ ] sufficient  [ ] partial  [ ] insufficient  [x] unanswerable_ok | `S#`: `none`
- **Notes:** No excerpt addresses a disabled Compose tab or missing New/Edit buttons in Decision Center after an ODM upgrade; both systems abstained properly.

---

## PL30_10 — `techqa_rag_eval_v1.1` / `DEV_Q118` (`unanswerable`)

- **Unanswerable ground truth:** `True`
- **Question:** db2top abnormally ended with core dump during monitoring SQL statements

I'm using DB2 9.7 FP6. The db2top utility abnormally ended with a core dump during monitorning SQL statements with following stack trace in the trap file. What is the cause of the problem?

 <StackTrace>
 -------Frame------ ------Function + Offset------
 0x0900000010127AEC waddnstr + 0x6C
 0x0900000010134E90 waddstr + 0x10
 0x0900000010135440 vw_printw + 0x40
 </StackTrace>
- **Reference doc(s):** `[]` | **Reference page(s):** `[]`
- **Reference answer:** -

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`None`, abstained=`False`, supplied=`6`
> The cause of the db2top core dump is that an invalid SQL HASH STRING was entered. According to the provided evidence, db2top can dump core when an invalid SQL HASH STRING is entered [S5][S6]. The reproduction steps involve using `db2top -d sample`, then pressing `D`, `L`, and entering a SQL hash string [S5][S6]. The stack trace in your question (involving `waddnstr`, `waddstr`, and `vw_printw`) is consistent with a curses-related crash in db2top,

**V2 (`v2_doc2`)** — gold_in_ctx=`None`, abstained=`True`, supplied=`7`
> INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The stack trace in the question (waddnstr, waddstr, vw_printw) does not match any of the provided excerpts, which describe different db2top crash scenarios (collector mode compression [S1][S2][S3], pressing '.' on welcome page [S4], invalid SQL hash string [S5][S7], and load monitoring under utilities screen [S6]). No excerpt describes a crash i

- **Human label:** `v1_2`: [ ] sufficient  [ ] partial  [ ] insufficient  [x] unanswerable_ok | `S#`: `none`
- **Human label:** `v2`: [ ] sufficient  [ ] partial  [ ] insufficient  [x] unanswerable_ok | `S#`: `none`
- **Notes:** Neither context matches the `waddnstr`/`waddstr`/`vw_printw` stack trace (`[S5]`/`[S6]` in V1.2 and `[S5]`/`[S7]` in V2 are a different invalid SQL hash crash). V2 abstained properly; V1.2 failed to abstain and misattributed the crash.

---

## PL30_11 — `redbooks_eval_v1` / `RB_Q099` (`unanswerable`)

- **Unanswerable ground truth:** `True`
- **Question:** What systemd unit flag in Ubuntu 24.04 automatically restarts `DefaultCoreGroup` without RACF profiles?
- **Reference doc(s):** `[]` | **Reference page(s):** `[]`
- **Reference answer:** INSUFFICIENT_EVIDENCE: None of the five local IBM Redbooks PDFs contain information about this topic.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`None`, abstained=`True`, supplied=`7`
> INSUFFICIENT_EVIDENCE: The provided sources contain no information about systemd unit flags, Ubuntu 24.04, `DefaultCoreGroup`, or RACF profiles. All excerpts are from IBM WebSphere Application Server administration guides and do not address this topic.

**V2 (`v2_doc2`)** — gold_in_ctx=`None`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources contain no information about systemd unit flags, Ubuntu 24.04, or RACF profiles. All excerpts are from IBM Redbooks on WebSphere Application Server V8/V8.5 and discuss core group concepts (e.g., DefaultCoreGroup, high availability manager, coordinator election) but do not address systemd configuration or automatic restart flags.

- **Human label:** `v1_2`: [ ] sufficient  [ ] partial  [ ] insufficient  [x] unanswerable_ok | `S#`: `none`
- **Human label:** `v2`: [ ] sufficient  [ ] partial  [ ] insufficient  [x] unanswerable_ok | `S#`: `none`
- **Notes:** No excerpt mentions Ubuntu 24.04, systemd unit flags, or RACF-free restarts; both systems abstained properly.

---

## PL30_12 — `techqa_rag_eval_v1.1` / `TRAIN_Q033` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** Scheduled reports fail after changing password

Scheduled reports fail after changing password
- **Reference doc(s):** `['swg21591076.txt']` | **Reference page(s):** `[]`
- **Reference answer:** For IBM Cognos Business Intelligence(BI) deployments that do not implement a single sign-on (SSO) solution, stored credentials used for running scheduled activities can be automatically updated. When a user logs into the IBM Cognos BI application with a user name and password, the trusted credential used to run schedules when not logged in will be refreshed as well. This removes the burden from the end user of having to remember to manually refresh their trusted credentials and may eliminate fai

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`False`, abstained=`False`, supplied=`8`
> Scheduled reports fail after a password change because the scheduler stores a copy of the user ID and password used to run the reports. When the password is changed, the stored credentials no longer match, so authentication fails and the scheduled reports cannot run [S4][S6]. This is confirmed by the symptom that non-scheduled reports run successfully during the same session, while previously scheduled reports fail [S2].  To resolve this, the cre

**V2 (`v2_doc2`)** — gold_in_ctx=`False`, abstained=`False`, supplied=`8`
> **Problem:** After a password change, previously scheduled reports fail even though the user can log on successfully and run non-scheduled reports [S1]. This occurs in both single-server and multi-server distributed environments [S4].  **Cause:** The scheduled report fails because the credentials are invalid — for example, an expired or altered user password — so the current credentials no longer match those stored in the ContentStore database [S

- **Human label:** `v1_2`: [ ] sufficient  [x] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S4, S5, S6, S7`
- **Human label:** `v2`: [ ] sufficient  [x] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S7`
- **Notes:** Both miss gold doc `swg21591076.txt` (automatic trusted-credential renewal setting in Cognos Configuration). Both explain the stored-credentials mismatch cause (`[S4]`/`[S6]`/`[S7]` in V1.2; `[S7]` in V2), and V1.2 `[S5]` notes revalidating scheduler credentials.

---

## PL30_13 — `watsonx_docs_qa_v1.1` / `train_36` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** How do you edit, duplicate, insert, or delete a step in Data Refinery?
- **Reference doc(s):** `['0999F59BB8E2E2AB7722D57CDBC051A0984ABE45']` | **Reference page(s):** `[]`
- **Reference answer:** In the Steps pane, click the overflow menu on the step for the operation that you want to change. Select the action (Edit, Duplicate, Insert step before, Insert step after, or Delete). If you select Edit, Data Refinery goes into edit mode and either displays the operation to be edited on the command line or in the Operation pane. Apply the edited operation. If you select Duplicate, the duplicated step is inserted after the selected step. Note: The Duplicate action is not available for the Join o

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> To edit, duplicate, insert, or delete a step in Data Refinery, open the **Steps pane** and click the **overflow menu** on the step you want to change. Then select one of the following actions: **Edit**, **Duplicate**, **Insert step before**, **Insert step after**, or **Delete** [S1].  - If you select **Edit**, Data Refinery enters edit mode and displays the operation on the command line or in the Operation pane. Apply the edited operation to conf

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> In the **Steps pane**, click the **overflow menu** on the step you want to change, then select **Edit**, **Duplicate**, **Insert step before**, **Insert step after**, or **Delete** [S1].  - **Edit**: Data Refinery enters edit mode and shows the operation on the command line or in the Operation pane; apply the edited operation [S1]. - **Duplicate**: The duplicated step is inserted after the selected step [S1]. Note: **Duplicate** is not available 

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Notes:** Both retrieve the exact "Edit, duplicate, insert, or delete a step" section in `[S1]`.

---

## PL30_14 — `watsonx_docs_qa_v1.1` / `train_11` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** What information is needed to create a Watson Query connection?
- **Reference doc(s):** `['D377DA7CF67645F321593FA8B1536BE2F0753333']` | **Reference page(s):** `[]`
- **Reference answer:** To create a Watson Query connection, you need the following information: database name, hostname or IP address of the database, port number, instance ID, credentials information, application name (optional), client accounting information (optional), client hostname (optional), client user (optional), and SSL certificate (if required by the database server).

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> To create a Watson Query connection, you need the following connection details [S2]:  - **Database name** - **Hostname or IP address** of the database - **Port number** - **Instance ID** - **Credentials information** (see below) - **SSL certificate** (if required by the database server)  Optional details include [S2]: - **Application name** - **Client accounting information** - **Client hostname** - **Client user**  For credentials, the required 

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> To create a Watson Query connection, you need the following connection details [S1]:  - Database name - Hostname or IP address of the database - Port number - Instance ID - Credentials information - Application name (optional) - Client accounting information (optional) - Client hostname (optional) - Client user (optional) - SSL certificate (if required by the database server)

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S2`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Notes:** Both retrieve the exact "Create a Watson Query connection" bullet list (`[S2]` in V1.2, `[S1]` in V2).

---

## PL30_15 — `watsonx_docs_qa_v1.1` / `train_38` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** How do you save a Data Refinery flow?
- **Reference doc(s):** `['0999F59BB8E2E2AB7722D57CDBC051A0984ABE45']` | **Reference page(s):** `[]`
- **Reference answer:** To save a Data Refinery flow, click the Save Data Refinery flow icon in the Data Refinery toolbar. The default output of the Data Refinery flow is saved as a data asset with the name source-file-name_shaped.csv. For example, if the source file is mydata.csv, the default name and output for the Data Refinery flow is mydata_csv_shaped. You can edit the name and add an extension by changing the target of the Data Refinery flow.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> To save a Data Refinery flow, click the **Save Data Refinery flow** icon in the Data Refinery toolbar. The flow is saved to the project you are currently working in [S1].

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> To save a Data Refinery flow, click the **Save Data Refinery flow** icon in the Data Refinery toolbar. The flow is saved to the project you are currently working in, allowing you to continue refining the data set later [S2].

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S7`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S2`
- **Notes:** Both retrieve the exact "Save a Data Refinery flow" section including default output naming (`[S1]` in V1.2, `[S2]` in V2); V1.2 also includes changing the target in `[S7]`.

---

## PL30_16 — `techqa_rag_eval_v1.1` / `TRAIN_Q011` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** Load SPSS 25 on a new computer

I purchased SPSS 25 with a 12 month license on Jan 27. I loaded it and used it on my MacBook Pro. I now have a new MacBookPro. I was able to download the program but get a message that says I don't have a license. I do have the activation code. Can you please help me use this product on my new computer? Thanks! 
- **Reference doc(s):** `['swg21966637.txt']` | **Reference page(s):** `[]`
- **Reference answer:** Type (copy/paste) the following command: 
    
    sudo chown -R root:admin 20
    
 2. Press Enter/Return. 
 3. Close Terminal. 
 4. Launch the License Authorization Wizard. 
 5. The warning message should no longer appear. 
 6. License your IBM SPSS Statistics product.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> You can use your existing activation code to license SPSS Statistics 25 on your new MacBook Pro. The process is to license the software on the new machine using that authorization code [S4]. If you receive a message like “You are not allowed to generate any more new licenses,” follow the instructions referenced in [S4] for resolving that issue. If you encounter a warning about administrator privileges when starting the License Authorization Wizar

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> Yes, you can transfer your existing SPSS 25 license to your new MacBook Pro using the activation code you already have. The authorization code can be used on the new machine [S4].  Here are the steps:  1. On your new Mac, open the **Applications** folder. 2. Look for an **IBM** or **SPSS** folder, then open the **SPSS 25** folder. 3. Double-click **License Authorization Wizard** to launch it [S3]. 4. In the wizard, click **Next** on the License S

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S4, S8`
- **Human label:** `v2`: [ ] sufficient  [x] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S3, S4`
- **Notes:** V1.2 retrieves `swg21966637.txt` Resolving The Problem (`[S8]`, including `sudo chown -R root:admin 25` and the 6 licensing steps) plus `[S4]` on reusing the authorization code. V2 retrieves only `swg21966637.txt` Overview (`[S2]`), missing the Mac `sudo chown` resolution while covering general LAW steps (`[S3]`, `[S4]`).

---

## PL30_17 — `watsonx_docs_qa_v1.1` / `train_26` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** What is a time series model?
- **Reference doc(s):** `['F003581774D3028EF53E61A002C20A6D36BA8E00']` | **Reference page(s):** `[]`
- **Reference answer:** A time series model is a model that tracks and predicts data over time.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`False`, abstained=`False`, supplied=`8`
> A time series model is a model that uses historical observations to predict future values [S2]. It can be built and scored in one step [S3]. Common types include exponential smoothing, univariate ARIMA, multivariate ARIMA (transfer function), and an Expert Modeler that automatically identifies the best-fitting model [S3][S4]. Other supported algorithms include BATS, Ensembler, Holt-Winters, Random Forest, Support Vector Machine, and linear regres

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> A time series model is a model built and scored on time series data to produce forecasts, as described in the context of the Streaming Time Series node [S4]. It can be **univariate** (containing only one changing variable, such as a single temperature prediction column) or **multivariate** (containing two or more changing variables, such as forecasting electricity usage for three clients) [S3][S5]. A variety of algorithms are available for buildi

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S2, S4`
- **Human label:** `v2`: [ ] sufficient  [x] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S3, S4, S5, S8`
- **Notes:** V1.2 lacks the gold glossary entry but `[S2]`/`[S4]` define time series forecasting/modeling as using historical observations to predict future values. V2 retrieves only the `univariate`/`multivariate` glossary entries (`[S3]`, `[S5]`) and node/algorithm descriptions (`[S4]`, `[S8]`) without the general definition.

---

## PL30_18 — `redbooks_eval_v1` / `RB_Q058` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** Why do WebSphere HTTP session programmatic invalidation (`HttpSession.invalidate()`) and persistent write frequency both affect database and JVM overhead?
- **Reference doc(s):** `['IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf']` | **Reference page(s):** `[['IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf', 72], ['IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf', 212]]`
- **Reference answer:** Leaving sessions until the 30-minute default expiry consumes WebSphere memory, while writing persistent sessions on `End of servlet service` writes to DB2 after every `HttpServlet.service()` call; releasing sessions early reduces both JVM retention and persistence churn.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> Programmatic invalidation via `HttpSession.invalidate()` releases the session from the servlet engine [S1][S8] and removes it from both the in-memory session cache and the persistent session database [S6]. This reduces JVM memory pressure by freeing memory that would otherwise be consumed by abandoned sessions [S1], and it reduces database overhead by eliminating the need to persist and serialize that session’s data on subsequent writes [S1][S6].

**V2 (`v2_doc2`)** — gold_in_ctx=`False`, abstained=`False`, supplied=`8`
> Programmatic invalidation and persistent write frequency both affect overhead because session data lives in JVM memory and, when persistence is enabled, must be serialized and written to the database.  - **Programmatic invalidation (`HttpSession.invalidate()`)** releases the `HttpSession` object from the WebSphere servlet engine, preventing abandoned sessions from consuming JVM memory in high-volume systems [S1]. This is especially important with

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S5, S8`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S3, S7`
- **Notes:** V1.2 hits both reference pages (`[S8]` p.72, `[S5]` p.212) plus `[S1]` p.224. V2 misses those exact page numbers (`gold_in_ctx=False`) but still supplies full answer-bearing evidence via `[S1]` (p.224, `HttpSession.invalidate()` + 30-min default expiry + JVM/serialization overhead) and `[S3]`/`[S7]` (p.214/p.229, `End of servlet service` DB writes on every HTTP request).

---

## PL30_19 — `redbooks_eval_v1` / `RB_Q061` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** How do WebSphere core groups, HA policies, and core group bridge access points support cell-wide singleton failover?
- **Reference doc(s):** `['IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf', 'IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf']` | **Reference page(s):** `[['IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf', 575], ['IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf', 690], ['IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf', 700]]`
- **Reference answer:** Each core group runs a coordinator and HA policies within its boundary (DefaultCoreGroup by default), singleton failover relies on the High Availability Manager enabled across cluster members, and multi-core-group cells communicate across bridge interfaces in Core Group Access Points.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`7`
> Core groups, HA policies, and core group bridge access points work together to support cell-wide singleton failover as follows:  - **Core groups define the HA domain.** A cell must contain at least one core group, and each core group contains a core group coordinator to manage its HA relationships and a set of HA policies used to manage highly-available components within that core group [S1][S7]. By default, every deployment manager, node agent, 

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`7`
> Core groups, HA policies, and core group bridge access points work together to enable cell-wide singleton failover as follows:  - **Core groups define the HA failover domain.** A core group is an HA domain consisting of processes in the same cell that can establish HA relationships directly. Highly available components can fail over only to another process in the same core group, and replication occurs only between members of the same core group 

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S3, S5, S6, S7`
- **Human label:** `v2`: [ ] sufficient  [x] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S4, S5, S6, S7`
- **Notes:** V1.2 covers core groups/coordinators/HA policies (`[S1]`, `[S7]`), core group bridge access points (`[S1]`, `[S6]`), and singleton failover requiring High Availability Manager enabled on cluster members (`[S3]`, `[S5]`). V2 covers core groups and bridge access points but drops the singleton failover / HA Manager chunks.

---

## PL30_20 — `techqa_rag_eval_v1.1` / `TRAIN_Q569` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** Authorization failed.: The Authorization Code entered is not for this product/version.

If you have multiple Authorization Codes, please check you have entered the correct one. 
- **Reference doc(s):** `['swg21486143.txt']` | **Reference page(s):** `[]`
- **Reference answer:** Please check that your authorization code matches the version and software product you are trying to license. The product and version of the authorization code must match that of the installed product. For assistance with your authorization codes, please visit the Predictive Analytics Community Get Help page https://developer.ibm.com/predictiveanalytics/get-help/ [https://developer.ibm.com/predictiveanalytics/get-help/], for direct links to the License Key Center and information about your Suppo

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> The error indicates that the authorization code you entered does not match the installed product or version [S3]. To correct this:  - **Verify the code matches your product and version.** The product and version of the authorization code must match the installed product exactly [S2][S4]. - **Check for typos.** Common mistakes include entering `1` instead of `f`, or `5` instead of `6`. Note that authorization codes only contain letters between `A`

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> The error means the authorization code you entered does not match the product/version you are trying to license [S1][S2]. Authorization codes are unique 20-character alphanumeric codes specific to both the product and its version [S5]. Common causes include:  - A typo in the code (e.g., mistaking 'f' for '1' or '6' for '5'; codes only contain letters A–F) [S3]. - Using a code for a different product version [S1][S4]. - An expired code [S4][S8].  

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S2, S3`
- **Human label:** `v2`: [ ] sufficient  [x] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S4, S5`
- **Notes:** V1.2 retrieves `swg21486143.txt` Resolving The Problem (`[S2]`) and Cause (`[S3]`) verbatim. V2 retrieves Cause (`[S1]`) and Overview (`[S2]`) of `swg21486143.txt` plus general product/version matching (`[S4]`, `[S5]`), but drops the Resolving The Problem chunk with the support link.

---

## PL30_21 — `techqa_rag_eval_v1.1` / `TRAIN_Q291` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** Help with  IIB H.E. V9 & WMB H.E. V8 for security vulnerabilities in Red Hat Linux

I need to understand details regarding Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux. Where can I find this information? 
- **Reference doc(s):** `['swg22009436.txt']` | **Reference page(s):** `[]`
- **Reference answer:** IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with versions of Red Hat Enterprise Linux (RHEL) Server that are vulnerable to
CVE-2017-12691 CVE-2017-12692 CVE-2017-12693 CVE-2017-12875 CVE-2017-12876 CVE-2017-12877 CVE-2017-13131 CVE-2017-13132 CVE-2017-13133 CVE-2017-13134 CVE-2017-13139 CVE-2017-13140 CVE-2017-13141 CVE-2017-13142 CVE-2017-13143 CVE-2017-13144 CVE-2017-13145 CVE-2017-13146 CVE-2017-13658 CVE-2017-13758 CVE-2017-13768 CVE-

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> The information you need is documented in IBM security advisories (often called "Action required" or "Flash" alerts) for these products. Specifically, the provided excerpts [S1] through [S8] are all instances of the same advisory series titled **"IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States"**.  These advisorie

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`True`, supplied=`8`
> INSUFFICIENT_EVIDENCE: The provided sources contain only the document titles and alert headers ("IIB WMB FLASH (ALERT)") for the IBM security advisory, but do not include the actual body content describing the specific action required, the security vulnerabilities, or the location where the full details can be found. The excerpts [S1]–[S8] are all identical title/overview snippets with no substantive technical information.

- **Human label:** `v1_2`: [ ] sufficient  [ ] partial  [x] insufficient  [ ] unanswerable_ok | `S#`: `none`
- **Human label:** `v2`: [ ] sufficient  [ ] partial  [x] insufficient  [ ] unanswerable_ok | `S#`: `none`
- **Notes:** V1.2 retrieves only the title/Overview of `swg22009436.txt` (`[S8]`) and older advisories for different CVEs (`[S1]`–`[S7]`). V2 retrieves only title-only Flash Alert headers (`[S1]`–`[S8]`) with no CVE list or RHEL 6.2 body; V2 abstained appropriately.

---

## PL30_22 — `watsonx_docs_qa_v1.1` / `train_42` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** What is the purpose of the Feature Selection node?
- **Reference doc(s):** `['9E1CDB994E758D43D9D8CDC5D88E2B5C7E0088D7']` | **Reference page(s):** `[]`
- **Reference answer:** The Feature Selection node is used to identify the most important fields for a given analysis. It consists of three steps: screening, ranking, and selecting. Screening removes unimportant and problematic inputs and records, or cases such as input fields with too many missing values or with too much or too little variation to be useful. Ranking sorts remaining inputs and assigns ranks based on importance. Selecting identifies the subset of features to use in subsequent modelsâfor example, by pr

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> The Feature Selection node is used to identify the fields that are most important in predicting a certain outcome, screening, ranking, and selecting predictors from a potentially large set of inputs [S1][S3]. It performs three steps: screening (removing unimportant or problematic inputs), ranking (sorting remaining inputs by importance), and selecting (identifying the subset of features to use in subsequent models) [S3]. This helps produce quicke

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> The Feature Selection node is used to identify the fields (predictors) that are most important for predicting a given target outcome, by screening, ranking, and selecting the most useful inputs from a potentially large set of fields [S1][S3][S5]. It performs three steps: **screening** (removing unimportant or problematic inputs, such as those with too many missing values or too little variation), **ranking** (sorting remaining inputs by importanc

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S3`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S5`
- **Notes:** Both retrieve the exact Feature Selection node chunk describing purpose and all three steps (screening, ranking, selecting) (`[S3]` in V1.2, `[S5]` in V2) plus the summary in `[S1]`.

---

## PL30_23 — `watsonx_docs_qa_v1.1` / `train_30` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** What is a weight in an AI model?
- **Reference doc(s):** `['F003581774D3028EF53E61A002C20A6D36BA8E00']` | **Reference page(s):** `[]`
- **Reference answer:** A weight is a coefficient for a node that transforms input data within the network's layer. It is a parameter that an AI model learns through training, adjusting its value to reduce errors in the model's predictions.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> A weight in an AI model is a coefficient for a node that transforms input data within the network's layer. It is a parameter that the model learns through training, adjusting its value to reduce errors in the model's predictions [S1].

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> Based on the provided sources, a **weight** in an AI model is a coefficient for a node that transforms input data within the network's layer. It is a parameter that the model learns through training, adjusting its value to reduce errors in the model's predictions [S1]. In a neural network specifically, a weight is a real-valued number between 0.0 and 1.0 that indicates the strength of the connection between two neurons [S5].

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Notes:** Both retrieve the exact glossary definition of `weight` in `[S1]`.

---

## PL30_24 — `redbooks_eval_v1` / `RB_Q077` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** Which operating systems are additionally supported for development by the Liberty profile compared with the base application server?
- **Reference doc(s):** `['IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf']` | **Reference page(s):** `[['IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf', 33]]`
- **Reference answer:** In development environments, the Liberty profile supports the same OSes as base plus Mac OS X and Ubuntu.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> Based on the provided evidence, the Liberty profile additionally supports **Mac OS X** and **Ubuntu** for development compared with the base application server [S2]. This is explicitly stated in the excerpt: "Within the development environment, the Liberty profile supports the same systems as the base application server, plus Mac OS X operating system and Ubuntu" [S2]. Other excerpts mention only Macintosh/Mac OS [S1][S3], but [S2] provides the m

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> Based on the provided evidence, the Liberty profile additionally supports **Mac OS X** and **Ubuntu** for development compared with the base application server [S2]. The Macintosh/Mac OS support is also noted in [S1] and [S4].

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S2`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S2`
- **Notes:** Both retrieve p.33 in `[S2]` explicitly stating Mac OS X and Ubuntu in addition to base platforms.

---

## PL30_25 — `watsonx_docs_qa_v1.1` / `train_22` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** How do I assign roles to enable access to Cloud Object Storage?
- **Reference doc(s):** `['39AD64C9004E83507A968C5C0B1C8EF952B3EACE']` | **Reference page(s):** `[]`
- **Reference answer:** The IBM Cloud account owner or administrator assigns appropriate roles to users to provide access to Cloud Object Storage. Storage delegation must be disabled when using role-based access. Additionally, rather than assigning each individual user a set of roles, you can create an access group. Access groups expedite role assignments by grouping permissions. For instructions on creating access groups, see the IBM Cloud docs: Setting up access groups.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> To assign roles to enable access to Cloud Object Storage, the IBM Cloud account owner or administrator assigns appropriate roles to users [S1]. Storage delegation must be disabled when using role-based access [S1]. You can create an access group to expedite role assignments by grouping permissions [S1].  For controlled access, use IAM roles and access groups. For example, the Cloud Object Storage Manager role provides permissions to create projec

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> To assign roles for Cloud Object Storage access, the IBM Cloud account owner or administrator assigns appropriate roles to users, and **storage delegation must be disabled** when using role-based access [S1][S2]. Instead of assigning roles to each user individually, you can create an **access group** to expedite role assignments [S1].  For controlled access, use **IAM roles and access groups**; for example, the **Cloud Object Storage Manager** ro

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Notes:** Both retrieve the exact "Assign roles to enable access" section in `[S1]`.

---

## PL30_26 — `redbooks_eval_v1` / `RB_Q022` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** According to Table 3-2 in the DataPower guide, what is the difference between `pubcert:` and `sharedcert:` shared directories?
- **Reference doc(s):** `['IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf']` | **Reference page(s):** `[['IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf', 89]]`
- **Reference answer:** `pubcert:` holds common web browser certificates (uploaded from the default domain), while `sharedcert:` stores keys and certificates for application development, both accessible across domains.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> According to Table 3-2, the difference is:  - `pubcert:` contains **certificates that are commonly used by web browsers**. - `sharedcert:` contains **keys and certificates for application development**.  Both directories are accessible from any application domain, and for both you must be in the **default domain** to upload or create the respective files. [S2]

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> According to Table 3-2 [S1], the difference is:  - **`pubcert:`** contains certificates that are commonly used by web browsers. - **`sharedcert:`** contains keys and certificates for application development.  Both directories are accessible from any application domain, and both require you to be in the default domain to upload or create content. The key distinction is that `sharedcert:` holds both **keys and certificates** for development, while 

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S2`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Notes:** Both retrieve p.89 Table 3-2 (`[S2]` in V1.2, `[S1]` in V2) containing both `pubcert:` and `sharedcert:` rows verbatim.

---

## PL30_27 — `watsonx_docs_qa_v1.1` / `train_29` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** What is Watson OpenScale?
- **Reference doc(s):** `['777F72F32FD20E96C4A5F0CCA461FE9A79334E96']` | **Reference page(s):** `[]`
- **Reference answer:** Watson OpenScale is a tool that helps organizations evaluate and monitor the performance of their AI models. It tracks and measures outcomes from AI models, and helps ensure that they remain fair, explainable, and compliant no matter where the models were built or are running. Watson OpenScale also detects and helps correct the drift in accuracy when an AI model is in production.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`False`, abstained=`False`, supplied=`8`
> IBM Watson OpenScale tracks and measures outcomes from your AI models and helps ensure they remain fair, explainable, and compliant wherever your models were built or are running [S1]. It also detects and helps correct drift in accuracy when an AI model is in production [S1]. Watson OpenScale enables responsible, transparent, and explainable AI, allowing you to evaluate machine learning models for dimensions such as fairness, quality, or drift, a

**V2 (`v2_doc2`)** — gold_in_ctx=`False`, abstained=`False`, supplied=`8`
> IBM Watson OpenScale tracks and measures outcomes from your AI models, and helps ensure they remain fair, explainable, and compliant wherever your models were built or are running [S1]. It also detects and helps correct the drift in accuracy when an AI model is in production [S1]. Watson OpenScale enables responsible, transparent, and explainable AI, allowing you to evaluate machine learning models for dimensions such as fairness, quality, or dri

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S2`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S3`
- **Notes:** Although the nominal reference doc ID is absent (`gold_in_ctx=False`), both retrieve the nearly verbatim FAQ definition of Watson OpenScale in `[S1]` plus offering evaluation dimensions (`[S2]` in V1.2, `[S3]` in V2).

---

## PL30_28 — `redbooks_eval_v1` / `RB_Q053` (`doc_hit_low_corr`)

- **Unanswerable ground truth:** `False`
- **Question:** When automating DataPower migrations between development and production, how should domain directories and environmental dependencies be handled together?
- **Reference doc(s):** `['IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf']` | **Reference page(s):** `[['IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf', 89], ['IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf', 238]]`
- **Reference answer:** Domain-specific artifacts in `local:`/`cert:` must be preserved cleanly during migration, `temporary:` data is discarded on restart, shared browser/app certs live in `pubcert:`/`sharedcert:`, and environment-specific endpoints (back-end targets, FSH listeners, MQ/SNMP/Tivoli addresses, private keys) must be parameterized.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`7`
> When automating DataPower migrations, **domain directories and environmental dependencies must be managed as two coordinated layers**: the domain configuration is packaged and versioned as a unit, while environment-specific values are adjusted separately for each target environment.  **Domain directories as deployment packages**   Use the **Export Configuration** function to generate a compressed deployment package and store it in the repository.

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> To automate DataPower migrations, treat the application domain as a versioned deployment package: use the **Export Configuration** function to generate a compressed package and store it in the repository, then import the appropriate package to return the domain to a versioned state [S5]. Keep development, test, integration, and production domains on **separate devices** to facilitate easy migration [S2].  For environmental dependencies, maintain 

- **Human label:** `v1_2`: [ ] sufficient  [x] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1, S2, S4`
- **Human label:** `v2`: [ ] sufficient  [x] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S4, S5, S6`
- **Notes:** Both retrieve p.238 environmental dependencies (`[S4]` in V1.2, `[S6]` in V2) and deployment-package/nonprod-domain guidance, but both miss p.89 domain directory details (`local:`, `cert:`, `temporary:`, `pubcert:`, `sharedcert:`).

---

## PL30_29 — `redbooks_eval_v1` / `RB_Q070` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** In WebSphere Application Server V8.5, what is the deprecation status of the `RMI` deployment manager connection method and what replacement is recommended if RMI-style transport is needed?
- **Reference doc(s):** `['IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf']` | **Reference page(s):** `[['IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf', 115]]`
- **Reference answer:** RMI is deprecated in WebSphere Application Server V8.5; IBM recommends using the default SOAP method or `JSR160RMI` if you want to stick to RMI.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`7`
> In WebSphere Application Server V8.5, the `RMI` deployment manager connection method is **deprecated**. If RMI-style transport is still needed, the recommended replacement is the **JSR160RMI** connection type [S1].

**V2 (`v2_doc2`)** — gold_in_ctx=`True`, abstained=`False`, supplied=`8`
> In WebSphere Application Server V8.5, the `RMI` deployment manager connection method is **deprecated** [S1]. If RMI-style transport is still needed, the recommended replacement is the **JSR160RMI** connection type [S1]. The default SOAP method is preferred when possible [S1].

- **Human label:** `v1_2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Human label:** `v2`: [x] sufficient  [ ] partial  [ ] insufficient  [ ] unanswerable_ok | `S#`: `S1`
- **Notes:** Both retrieve p.115 in `[S1]` stating verbatim that RMI is deprecated in WAS V8.5 and recommending default SOAP or `JSR160RMI`.

---

## PL30_30 — `techqa_rag_eval_v1.1` / `DEV_Q077` (`control_other`)

- **Unanswerable ground truth:** `False`
- **Question:** I need to transfer my SPSS 24 licence to a new computer

I need to transfer my SPSS 24 license to a new machine. I have only used my activation code on one computer so far, and that computer was found to be defective which has led me to get a new computer. I was able to download SPSS 24 Gradpack onto the new computer, but every time I put in the activation code, the program gives me an error message saying that I am not allowed to generate any new licenses.
- **Reference doc(s):** `['swg21592093.txt']` | **Reference page(s):** `[]`
- **Reference answer:** For installation & licensing issues on Student version and Graduate pack, contact your vendor.

**V1.2 (`v1_2_fixed`)** — gold_in_ctx=`False`, abstained=`False`, supplied=`8`
> Based on the provided information, you do **not** need to transfer your SPSS 24 license. A valid Authorized User authorization code can be used to license up to **two** product installations used by the same individual, so you can simply install and license the software on your new computer using the same activation code [S1]. There is no requirement to uninstall the old installation or return the previous license [S1].  To proceed: 1. Install th

**V2 (`v2_doc2`)** — gold_in_ctx=`False`, abstained=`False`, supplied=`8`
> Based on the provided sources, you do **not** need to transfer your SPSS license from the old computer to the new one. A license created for one host machine cannot be used on a different host machine, but you can install and license the product on the new computer using your authorization code [S1]. A valid Authorized User authorization code can be used to license up to two product installations by the same individual [S1].  The error you are se

- **Human label:** `v1_2`: [ ] sufficient  [ ] partial  [x] insufficient  [ ] unanswerable_ok | `S#`: `none`
- **Human label:** `v2`: [ ] sufficient  [ ] partial  [x] insufficient  [ ] unanswerable_ok | `S#`: `none`
- **Notes:** Both miss gold doc `swg21592093.txt` (Student/Gradpack vendor-contact policy); retrieved chunks cover general Authorized User license transfers only.

---

