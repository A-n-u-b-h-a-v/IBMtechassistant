# Phase 16 Blinded Changed-Response Review Packet (`dev60`)

**Instructions for independent human reviewer:**
- Includes **every** `dev60` question whose emitted response changed between the two policies (randomly swapped **Answer A** vs **Answer B** per row).
- No policy names, benchmark labels, reference answers, gate classifications, or automated judge scores are included.
- Key stored separately in restricted `reports/evaluation/.review_keys/`.
- **Total changed response pairs:** `19`
- Rate preference (`A_better | B_better | tie_both_good | tie_both_bad | tie_unclear`) and check explicitly whether either answer introduces **unsupported technical claims** not grounded in standard evidence.

---

## `P16_01`

**Question:**
```text
How to change the maximum string length for properties in FileNet Administration Console for Content Engine (ACCE)

I am trying to change the maximum string length in ACCE like we do in FileNet Enterprise Manager, but in the more Tab, I am not seeing the option. In this case, how can I change it? 
```

**Answer A:**
```text
In ACCE, the **maximum string length** is a property of the **Property Definition**, not of the class itself. The option is not in the “More” tab because you must open the Property Definition in its own tab to see and edit all its attributes.

**Steps to change the maximum string length in ACCE:**

1. Launch ACCE and expand the object store.
2. Expand **Data Design** → **Classes**, then click the document class that contains the property.
3. On the **Properties** tab, open the **Property Definitions** drop‑down and select the property definition you want to modify.  
   ACCE will open that property definition in a **new Properties tab** listing all its properties, including the maximum string length. [S1][S2][S3]
4. Modify the **Maximum String Length** value as required.
5. Go back to the **Class Definition** tab and click **Save**. [S1]

**Important considerations:**

- If the property is **inherited from a parent class**, you cannot change it in the child class. You must make the change in the class where the property is **defined**, then propagate the change to the inheriting classes. [S5]
- If you receive an **ORA‑29885** error when saving, an Oracle database index exists on the column corresponding to that property. Remove the index (via database tools or, if available, the Set/Remove index option in FileNet Enterprise Manager), change the maximum string length, and then rebuild the index. [S7]
```

**Answer B:**
```text
To modify a property definition in ACCE, the general workflow is to open the object store, navigate to the class, click the **Properties** tab, and use the **Property Definitions** drop-down to select the property. This opens the property definition in a separate tab where you can modify its attributes, then return to the Class Definition tab and click **Save** [S1][S2]. The same workflow is used to change specific fields such as "Is Value Required" [S3] and "Property Default String" [S6].

However, the provided excerpts do **not** explicitly mention the "Maximum String Length" field or a "More" tab, so they do not directly confirm how to change the maximum string length in ACCE. If the property is inherited from a parent class, changes must be made in the class where it is defined [S5]. If an Oracle index exists on the column, it may cause an error when modifying string length [S7] (though this is described for FEM, not ACCE). [S4] shows an error when changing max string length in ACCE, but no resolution is provided.

**Limitations / Missing Information:**
- The excerpts do not provide a direct step-by-step for changing the maximum string length in ACCE.
- The "More" tab mentioned by the user is not addressed in any excerpt.
- The location of the "Maximum String Length" field on the property definition tab is not confirmed.
- The applicability of [S5] (inheritance) and [S7] (Oracle index) to ACCE is not confirmed, as both are described in the context of FEM.
- No resolution is provided for the error shown in [S4].
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_02`

**Question:**
```text
BPM installation packages and deployment options

What is the difference between "Advanced" and "AdvancedOnly" options for BPM deployment environment? What is the difference between "BPM Advanced" and "BPM Advanced - Process Server" installation images?
```

**Answer A:**
```text
**Partial Answer**

**1. “Advanced” vs. “AdvancedOnly” deployment environment options**

The provided excerpts do **not** define or compare these two deployment environment options. The only relevant evidence is [S2], which refers to an **“Advanced-Only Process Server”** deployment environment type. It states that, for this type, the `bootstrapProcessServerData` utility is **not appropriate** and should be skipped during deferred database configuration; running it produces a `NullPointerException` (`WASX7357I`) [S2]. A fix (APAR JR48195) was made so that no message is shown in Advanced-only cases [S2]. No excerpt explains what the “Advanced” option is or how it differs from “AdvancedOnly.”

**2. “BPM Advanced” vs. “BPM Advanced - Process Server” installation images**

- The **Process Server** images explicitly state: *“You cannot create a Process Center profile with this image. If you want to create a Process Center profile, see Download IBM Business Process Manager Advanced…”* [S1][S3][S4]. This indicates the **Process Server** image is not intended for creating a Process Center profile, whereas the **Advanced** image is the one to use for that purpose [S1][S3][S4].
- Both the **Advanced** image and the **Process Server** image include IBM WebSphere Application Server Network Deployment V8.5.0 Fix Pack 2 [S4][S5].
- The **Advanced** image excerpt also lists optional **Worklight Enterprise Edition** components [S5], which are not listed in the **Process Server** image excerpt [S4]. However, this is based on optional software listings and may not be exhaustive.

**Limitations / Missing Information:**

- No excerpt defines or compares the “Advanced” and “AdvancedOnly” deployment environment options; only “Advanced-Only Process Server” is mentioned [S2].
- No excerpt provides a full feature/component comparison between the “BPM Advanced” and “BPM Advanced - Process Server” installation images. The only explicit difference documented is the Process Center profile restriction [S1][S3][S4].
- The excerpts are from different versions (7.5.1 and 8.5) and platforms; cross-version applicability is not confirmed.
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_03`

**Question:**
```text
Non-admin users cannot access webDAV filestore. What is the likely reason?

A non-admin user trying to access the webDAV filestore is unable to do so and they see the below exception in the portal logs:
Caused by: com.ibm.icm.da.DBAccessException: User id can not be null at com.ibm.icm.da.portable.connection.Logon.logon(Logon.java:159) at com.ibm.icm.da.portable.connection.ConnectionManager.logon(ConnectionManager.java:45) 
```

**Answer A:**
```text
The likely reason is that the authenticated non-admin user does not have the attribute defined in the backend user registry that matches the `store.puma_default.user.fbadefault.filter` property in the WP PumaStoreService Resource Environment Provider. This missing attribute causes the JCR logon to fail with `User id can not be null`, which is the exception shown in the portal logs [S6].
```

**Answer B:**
```text
The likely reason is that the authenticated non-admin user does not have the attribute defined in the backend user registry that matches the attribute defined in the `store.puma_default.user.fbadefault.filter` property in the WP PumaStoreService Resource Environment Provider [S6]. This attribute is used by JCR when querying for theme policy information, and when it is missing, the JCR login fails with the `User id can not be null` exception [S6].

**Resolution:** Create/update the `store.puma_default.user.fbadefault.filter` custom property for the WP PumaStoreService Resource Environment Provider via the Integrated Solutions Console to an attribute that exists for all Portal users in the backend user registry (e.g., `"cn"`) [S6].

Additionally, [S1] notes that non-admin users may need explicit access control (manager role) on WebDAV filestore resources. The steps involve exporting nodes, adding the manager role + user, and importing nodes [S1].

**Limitations / Missing Information:**
- The evidence does not explicitly state that the access control issue described in [S1] causes the `User id can not be null` exception. [S1] addresses a different aspect of non-admin WebDAV access (access control for theme resources) and may be a separate consideration.
- The evidence does not provide a direct link between the specific exception in the question (`Logon.java:159`) and the cause described in [S6] (which shows `Logon.java:177`). The line numbers differ, though the exception message is identical.
- The evidence does not specify which exact attribute should be used if the user registry is not LDAP or if the default `"uid"` attribute is not present.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_04`

**Question:**
```text
DB2 Non Reclaimable Storage .

We have tablespaces defined under DB2 9.5 that apparently are not able
to reclaim storage back to the OS. 
Is there a conversion available without reloading the tables?
```

**Answer A:**
```text
No. Tablespaces created in DB2 9.5 are not eligible for the reclaimable storage feature; reclaimable storage is only available for DMS or automatic storage tablespaces created in DB2 9.7 or later [S1]. Upgrading or migrating a DB2 9.5 database to 9.7 does **not** enable reclaimable storage on the existing tablespaces [S1][S5]. Even if you convert existing tablespaces to automatic storage in 9.7, that does **not** enable reclaimable storage — the tablespaces must be recreated in 9.7 or later [S5][S6]. Therefore, there is no in-place conversion without reloading the tables; to use reclaimable storage, you would need to recreate the tablespaces in DB2 9.7 or later and reload the data [S1][S5][S6].
```

**Answer B:**
```text
**No — there is no in-place conversion available for DB2 9.5 tablespaces to enable reclaimable storage without recreating/reloading the tables.**

- Reclaimable storage is **not available** for tablespaces created in DB2 V9.1/V9.5. To use it, the DMS or automatic storage tablespaces must be **created in DB2 Version 9.7 or later** [S1].
- Tablespaces migrated from V9.1/V9.5 to V9.7 **will not be upgraded directly** to use the reclaimable storage feature [S1].
- Even if you convert an existing database to automatic storage in V9.7, that **does not enable reclaimable storage**; the tablespaces **need to be recreated in V9.7 or later** [S5].
- For tablespaces created in an earlier version, you **must first replace the tablespace with a new one created using DB2 V9.7** [S6].

You can verify whether a tablespace is currently enabled for reclaimable storage with:

```sql
SELECT varchar(tbsp_name, 30) AS tbsp_name, tbsp_type, RECLAIMABLE_SPACE_ENABLED
FROM TABLE(MON_GET_TABLESPACE('', -2))
```

A value of `1` means enabled; `0` means not enabled [S1][S4]. For a DB2 9.5-created tablespace, this will return `0`, and the `ALTER TABLESPACE ... LOWER HIGH WATER MARK` / `REDUCE MAX` commands will not be applicable until the tablespace is recreated in V9.7 or later [S1][S6].

### Limitations / Missing Information:
- The provided excerpts do **not** describe any conversion method that avoids reloading/recreating the tables for DB2 9.5 tablespaces. They only state that recreation in V9.7+ is required [S1][S5][S6].
- No specific DB2 9.5 command or fixpack-level workaround is provided in the excerpts.
- The `db2dart /lhwm` suggestions in [S3] may require dropping and recreating objects and repopulating data in some cases, but that is described in the context of DMS tablespaces after DBPurge, not as a general conversion path for reclaimable storage.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_05`

**Question:**
```text
Daylight Saving Time changes effect on CICS TS

How does the Daylight Saving Time (DST) time change affect CICS Transaction Server for z/OS and z/VSE (CICS TS)? I would like to know when DST begins and ends in my country, and if there are any actions that I will need to take for CICS when the time changes. 
```

**Answer A:**
```text
Daylight Saving Time (DST) changes can cause CICS Transaction Server to become out of sync with the system time-of-day. CICS stores its own local time internally and does not automatically synchronize with the MVS system time except at startup or when you issue a `PERFORM RESET` [S1]. If the clocks are changed and you do not enter `CEMT PERFORM RESET` and `AUTORESETTIME` is not set to `IMMEDIATE` or `YES`, CICS regions can hang during shutdown (for example, `CEMT SHUTDOWN` in `ICWAIT` with message `DFHTM1781`) [S2]. CICSPlex SM CMAS address spaces can also hang and produce `AICG` abends and `EYUCS0204W` timeouts [S3].

**When DST begins and ends**  
The provided sources only give US DST dates for 2007: DST begins on the second Sunday in March (11 March 2007) and ends on the first Sunday in November (4 November 2007) [S6]. Starting in 2007, US DST starts three weeks earlier and ends one week later [S5]. The excerpts do not provide DST dates for your specific country, so you will need to check your local DST rules.

**Actions to take for CICS when the time changes**

- If the system time-of-day is changed while CICS is running, immediately enter `CEMT PERFORM RESET` or `EXEC CICS RESETTIME`; do not wait until midnight [S1]. If CICS is down when the time changes, it will be reset automatically at startup [S1].
- Set the CICS SIT parameter `AUTORESETTIME=YES` so CICS automatically issues a `PERFORM RESET` at the next local midnight if the time difference is more than 30 minutes [S1]. Alternatively, set `AUTORESETTIME=IMMEDIATE` to avoid shutdown hangs [S2][S3].
- If `AUTORESETTIME` is `NO` or left at default, CICS will not automatically update the time and will issue message `DFHAP1500`, indicating that a `CEMT PERFORM RESET` is required [S1].
- Before issuing `SHUTDOWN`, enter `CEMT PERFORM RESET` or set `AUTORESETTIME=IMMEDIATE` or `YES` [S2].
- Synchronize the CICSPlex SM CMAS and WUI server address spaces as well. For CMASs, specify `AUTORESETTIME=IMMEDIATE`, or use `CEMT PERFORM RESET` / `EXEC CICS RESETTIME`, or recycle the CMAS [S1][S3].
- For CICSPlex SM definitions using timezone `A`, update the daylight savings indicator to `YES` when local daylight saving time is in effect and `NO` when standard time is in effect. After changing the system time, use `PERFORM RESETTIME` in the CMAS unless `AUTORESETTIME=YES` is set [S4].
- Verify synchronization by checking SYSLOG timestamps or the `DFHIC0801` message [S1].

The provided excerpts focus on z/OS and CICSPlex SM; they do not contain z/VSE-specific guidance.
```

**Answer B:**
```text
**Grounded Answer (partial):**

Daylight Saving Time (DST) changes can cause CICS Transaction Server for z/OS to become out of sync with the system time-of-day. CICS obtains and stores local time internally at specific times (such as midnight), but this does not synchronize with the MVS system time; the TIMER domain is not updated. The only times CICS synchronizes with MVS are at startup or when you enter a `PERFORM RESET`. [S1]

**Actions to take when the system time changes:**

- If you change the MVS system time-of-day at any time other than midnight and a CICS region is running, immediately enter `CEMT PERFORM RESET` (or `EXEC CICS RESETTIME`) to synchronize the CICS time-of-day with the system time-of-day. Do not wait until midnight. If CICS is down when the system time changes, it will be reset automatically when CICS is brought back up. [S1]
- Alternatively, set the CICS SIT parameter `AUTORESETTIME` to `YES`. Then CICS automatically issues a `PERFORM RESET` at the next local midnight if the CICS time-of-day differs from the system time-of-day by more than 30 minutes. If `AUTORESETTIME` is `NO` or left at its default, CICS does not automatically update; it issues message `DFHAP1500` indicating that a `CEMT PERFORM RESET` is required. [S1]
- For CICSPlex SM (CPSM), the CMAS and WUI server address spaces also need to be synchronized. Failure to do so can cause abend `AICG` or `BATCHREP` timeouts. [S1] In the CMAS, specify `AUTORESETTIME=IMMEDIATE` in the SIT, or use `CEMT PERFORM RESET` / `EXEC CICS RESETTIME` in the CMAS, or recycle the CMAS. [S3]
- If a DST change occurs and `CEMT PERFORM RESET` was not entered and `AUTORESETTIME` was not set to `IMMEDIATE` or `YES`, CICS regions can hang during shutdown (message `DFHTM1781`, task in `ICWAIT`). To avoid this, enter `CEMT PERFORM RESET` before the `SHUTDOWN` command, or set `AUTORESETTIME=IMMEDIATE` or `YES` in the SIT. [S2]
- For CPSM definitions: Sites in locations using local daylight savings time (LDST) must modify the appropriate CICSPlex SM definition twice a year, indicating `YES` to daylight savings when LDST is in effect and `NO` when standard time (LST) is in effect. If the `PERIODEF` uses timezone `'A'`, check the daylight savings time indicator in the `CMASD` and `CICSSYS` views. If the `PERIODEF` uses a timezone other than `'A'`, the daylight savings time indicator has no effect. After changing the system time for LDST, use `PERFORM RESETTIME` in the CMAS, unless `AUTORESETTIME=YES`. [S4]

**Regarding when DST begins and ends:** The provided excerpts only contain US-specific DST dates for 2007. [S5][S6] They do not provide a general schedule for other countries or for the user's specific country. Therefore, this part cannot be answered from the provided evidence.

---

**Limitations / Missing Information:**

- The excerpts do not provide information on when DST begins and ends for countries other than the United States, and only for 2007. The user's country is not specified, so no country-specific DST schedule can be given.
- The excerpts focus on CICS TS for z/OS and CICSPlex SM. They do not cover CICS TS for z/VSE specifically.
- Excerpt [S5] is about IBM i and [S6] is about TXSeries (UNIX/Windows), not CICS TS for z/OS; they are not directly applicable to the CICS TS z/OS question, and are used here only to note the US 2007 DST dates.
- The excerpts do not provide a complete list of all possible actions or a comprehensive troubleshooting guide; they address specific symptoms (time mismatch, shutdown hangs, CMAS timeouts) and their resolutions.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_06`

**Question:**
```text
BPM AppTarget startup hangs during startup



During startup of the apptarget, JVM hangs with the following messages

[9/8/14 14:11:01:709 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W - The system has been waiting for the group replication lock to be released for the last 10 minutes. [9/8/14 14:11:32:810 CDT] 00000022 ThreadMonitor W WSVR0605W: Thread "server.startup : 0" (0000001f) has been active for 654582 milliseconds and may be hung. There is/are 1 thread(s) in total in the server that may be hung. at java.lang.Thread.sleep(Native Method) at java.lang.Thread.sleep(Thread.java:896) at com.lombardisoftware.server.core.GroupCore.getAllGroups(GroupCore.java:545) at com.lombardisoftware.server.ejb.security.SecurityCore.listAllGroups(SecurityCore.java:566) at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method) at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:60) at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:37) at java.lang.reflect.Method.invoke(Method.java:611) ... [9/8/14 14:21:02:662 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W - The system has been waiting for the group replication lock to be released for the last 20 minutes. [9/8/14 14:31:03:193 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W -The system has been waiting for the group replication lock to be released for the last 30 minutes. [9/8/14 14:41:03:749 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W -The system has been waiting for the group replication lock to be released for the last 40 minutes.
```

**Answer A:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Answer B:**
```text
**Grounded partial answer**

The symptom you describe — a hung `server.startup` thread in `GroupCore.getAllGroups()` during BPM AppTarget startup — matches a known IBM BPM startup concurrency issue documented in the provided excerpts.

- **Symptom match:** [S1] shows a nearly identical stack trace: `Thread "server.startup : 0"` hung in `com.lombardisoftware.server.core.GroupCore.getAllGroups(GroupCore.java:518)` with `WSVR0605W` [S1]. [S2] describes a related startup concurrency problem where group synchronization fails because of a lock on the EJB cache [S2].

- **Root cause (per [S2]):** Group synchronization launched during server startup requires access to an EJB resource. If the EJB is not yet available, the thread must wait and a lock on the EJB cache is set. If group synchronization starts too early, this lock prevents the server startup thread from updating the EJB cache and completing the load of the EJB. After two minutes, the group synchronization thread stops with a timeout and the lock is released; the server thread finishes startup, but group synchronization fails [S2].

- **Permanent fix:** APAR **JR55293** is available for IBM BPM V8.5.6.0 Cumulative Fix 2. It changes the initialization sequence to run group synchronization only when all resources are available [S2].

- **Local workaround:** After the application server has started, stop and restart the IBM BPM Teamworks application from the administrative console. The application name follows the schema `IBM_BPM_Teamworks_<appTarget>`, where `<appTarget>` is the application cluster name (IBM BPM Advanced/Standard) or the node/server name (IBM BPM Express/Integration Designer) [S2].

**Limitations / Missing Information:**

- The provided excerpts do **not** explicitly mention the `CWLND0004W` "group replication lock" message or the extended wait times (10–40 minutes) shown in your log. [S2] describes a 2-minute timeout, not a 40-minute wait.
- The excerpts do not confirm the exact IBM BPM version or fix pack level for your environment. [S2] provides a fix for IBM BPM V8.5.6.0 Cumulative Fix 2, but your log is dated 2014, which may correspond to an earlier release.
- The excerpts do not provide a specific resolution for the "group replication lock" wait beyond the JR55293 fix and the local restart of the Teamworks application.
- [S1] shows a similar hung thread in `getAllGroups` but does not address the group replication lock specifically.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_07`

**Question:**
```text
Rules view statistics shows no statistics



We converted the single RulesMgrSvr in a cluster and added a second RulesMgrSvr member on another node.

The rules console on the first node works fine.

On the second member view statistics fails, no statistics or error messages are shown
```

**Answer A:**
```text
The issue is consistent with the known limitations of deploying more than one Rule Execution Server (RES) management console in the same cluster. According to [S2], only a single RES management console is necessary and recommended to be deployed on a single server in the cluster. When more than one console is deployed, there is no synchronization between them, and **"execution statistics could be incorrect on the passive Rule Execution Server console(s)"** [S2]. Your second member is likely the passive console, which explains why the Rules view statistics shows no statistics.

To resolve, you need to re-synchronize the consoles by manually clicking the **"Update RuleApps"** icon of each console, which forces a read from the persistence layer [S2]. Additionally, when the active console is down, the administrator must log on to the passive console and update the RuleApps [S2]. [S1] also notes that deploying more than one RES console in the same administrative cell can cause administrative interactions to fail, and for certain use cases the only option is to deploy a single RES console per cell [S1].

**Limitations / Missing Information:**
- The excerpts do not provide a specific error message or stack trace for the "Rules view statistics" failure; they only describe the general symptom of incorrect statistics on passive consoles [S2].
- The excerpts do not explicitly mention "RulesMgrSvr" or "Rules view statistics" by name; they refer to the Rule Execution Server console and execution statistics [S2].
- The exact configuration (active/passive vs active/active) is not confirmed. [S2] states that load balancing mode with active/active configuration is not supported, but the user's setup might be active/active, which would require different handling.
- The excerpts do not provide specific steps to enable or configure the statistics view itself; they only mention re-synchronization via "Update RuleApps" [S2].
- If the second member is in a different cell, [S3] notes that each RES console must use a dedicated database and XU notification is limited to cell scope, but this is not confirmed for the user's scenario.
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_08`

**Question:**
```text
Does DB2 DBMS implement NIST FIPS 140-2 validated cryptographic modules to provision digital signatures?



V-58159 - SV-72589r1_rule says "The DBMS must implement NIST FIPS 140-2 validated cryptographic modules to provision digital signatures." 
Does DB2 UDB version 8  implement NIST FIPS 140-2 validated cryptographic modules to provision digital signatures?
```

**Answer A:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The excerpts discuss DB2 UDB Version 8's use of FIPS 140-2 certified encryption modules (IBM Crypto for C, ICC) for data encryption between clients and servers [S1], but they do not address whether DB2 UDB Version 8 implements FIPS 140-2 validated cryptographic modules specifically to provision digital signatures. No excerpt mentions digital signature provisioning in the context of DB2 UDB Version 8. Therefore, the specific requirement in V-58159 (provisioning digital signatures) is not supported by the provided evidence.
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. Specifically, [S1] discusses DB2 UDB Version 8's use of IBM Crypto for C (ICC) libraries and notes that the FIPS 140-2 compliance status of those ICC releases must be checked separately, but it does not confirm that the ICC modules used by DB2 v8 are FIPS 140-2 validated. Furthermore, none of the excerpts address whether DB2 v8 provisions digital signatures using FIPS 140-2 validated cryptographic modules; the topic of digital signatures is not covered in the retrieved evidence.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_09`

**Question:**
```text
Can CMS certificates be created with a keysize greater than 1024?

We are trying to determine if a keysize can be greater than 1024. Any insight would be appreciated. 
```

**Answer A:**
```text
Based on the provided evidence, the IBM HTTP Server 6.1 Key Management application for IBM Configuration Management (CM) Server only offers **512-bit and 1024-bit** key options when creating SSL keys/certificates [S1]. Therefore, you **cannot** create a CMS certificate with a keysize greater than 1024 using that tool.

However, the underlying IBM Global Security Kit (GSKit) version 7.0.4.11 **does support** the generation of 2048-bit keys, but the Key Management tool's Java version is too old to display that option [S1]. So the limitation is in the tool's user interface, not in the underlying cryptographic library.
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The question asks whether CMS certificates can be created with a keysize greater than 1024. The supplied excerpts discuss SSL key generation in IBM HTTP Server/Key Management for ClearCase/CM Server [S1], certificate key length reading in Sterling B2B Integrator [S2], CICS SSL private key length limitations [S3][S5], Internet Explorer browser certificate key size options [S4], and z/OS Java cryptographic key length changes [S6]. None of these excerpts mention "CMS certificates" or provide any guidance on creating CMS certificates with keysizes greater than 1024. The specific product/context for "CMS" is not identified in the evidence, and no relevant technical details are provided.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_10`

**Question:**
```text
What is the meaning of value "unknown" for ITCAM WAS Application Status attribute?

I am getting alerts from a situation containing the following statement in its formula

*IF *VALUE Application_Health_Status.Application_Status *NE Running

I've found out this happens because the application status for one application is "Unknown" in the Application Health workspace.

Why was the application status"Unknown", what does it mean? 
```

**Answer A:**
```text
Based on the provided evidence, the value **"Unknown"** for the ITCAM WAS Application Status attribute (as seen in the Application Health workspace) means that **baselining has not started or not been calculated** for the monitored application [S4]. This is explicitly stated: *"If you see Unknown, then you know the baselining has not started or not been calculated"* [S4].

The reason the status is "Unknown" is that **baselining has not been started or completed**. By default, baselining is enabled via the **WasAppDiscovered** situation, which discovers new applications and then runs a take action to start baselining. If this situation is not enabled or not associated with the ITCAM App Server managing system list, baselining may not start, leaving the status as "Unknown" [S4].

To resolve the "Unknown" status, you can:
- Enable and associate the **WasAppDiscovered** situation with the Application Health navigator item, or
- Manually start baselining by taking the **Start_Baselining** action on the application in the Application Configuration Details workspace [S4].

After baselining completes, the "Unknown" values in the Application Health should change to **"Good"**, **"Fair"**, or **"Bad"** depending on threshold values [S4].

Regarding your situation formula: because the status is **"Unknown"** (not **"Running"**), the condition `*NE Running` evaluates true, which triggers the alert. The underlying issue is the "Unknown" status, which should be resolved by starting baselining as described above.

**Limitations / Missing Information:**
- The provided excerpts only support the **baselining-related** meaning and cause of "Unknown" in ITCAM Application Health status. Other potential causes (e.g., WAS Administrative Console reporting unknown due to erroneous files in the clusters directory [S1], Administrative Agent issues [S2], or TEMA synchronization before Data Collector initialization [S3]) are **not directly linked** to the ITCAM Application Health "Unknown" status in these excerpts.
- The excerpt [S4] is specifically for **ITCAM for Web Resources (J2EE TEMA) versions 6.1 and 6.2**; applicability to other ITCAM versions is not confirmed by the provided evidence.
- The excerpts do not provide a direct explanation of the situation formula behavior or how to suppress the alert beyond resolving the "Unknown" status.
```

**Answer B:**
```text
Based on the provided excerpts, the **“Unknown” value for the ITCAM WAS Application Status attribute** in the Application Health workspace means that **baselining has not started or has not been calculated** for that application [S4]. In other words, no baseline threshold has been established yet, so the health status cannot yet be determined as Good, Fair, or Bad.

This is why your situation `*IF *VALUE Application_Health_Status.Application_Status *NE Running` fires: **“Unknown” is not equal to “Running”**, so the condition is true and the alert is generated.

To resolve this, you need to start baselining for the application. By default, baselining is enabled with the **WasAppDiscovered** situation; if that situation is not enabled, you should enable it and assign it to the ITCAM App Server managing system list [S4]. You can also run the **Take Action → Start_Baselining** on the application, specifying the Period, Update_Interval, and Run_Clean values [S4]. Once baselining has completed, the **Unknown** values should change to **Good, Fair, or Bad** depending on the threshold values [S4].
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_11`

**Question:**
```text
How can I investigate hangs in MQ or in applications?

Are there any tools to help get to the bottom of hangs? 
```

**Answer A:**
```text
The provided excerpts describe several approaches and tools for investigating hangs in MQ and applications.

**Investigating MQ hangs:**

- FDC files with error **AMQ6150** (semaphore busy) can help distinguish between a performance problem and a hang. If the initial FDC is followed by additional FDCs whose "Component" contains "Release" (e.g., `xlsReleaseMutex`), it indicates a performance problem. If no such release FDC is generated, it is a hang, and you should follow the steps in the technote "Collect and analyze WebSphere MQ data to solve problems with hangs and high CPU usage" (swg21293105) [S2].
- For MQ performance problems, the same MustGather data as for hangs should be collected, referencing the MQ MustGather for Hangs and High CPU Usage on Linux, UNIX, Windows and IBM i (swg21293105), as well as HP NonStop and HP OpenVMS versions [S4].
- For queue manager hangs, FDCs with probe IDs **XC130003** and/or **XC130004** can be generated, and stack traces (e.g., from `libmqml_r.so`) can be analyzed [S7].
- For CICS-MQ adapter hangs, CICS system dumps can be used with MQ dump formatters and Fault Analyzer to investigate tasks hung in MQ calls [S5].

**Investigating application hangs:**

- For Java/JVM hangs, collect thread dumps (e.g., `kill -3` three times), examine repeating threads, eliminate threads waiting on MQGET, and use `lsof` to identify which client machine/socket a database process is talking to. Also, check for blocking locks on the database using `V$SESSION` (e.g., `SELECT SID,LAST_CALL_ET from V$SESSION where SID = #SID`) [S3].
- For Windows application hangs, collect user dumps using `GenMiniDump.exe` or the `.dump` command in `windbg`. For system hangs, configure Windows for a kernel memory dump [S6].
- For WMB/IIB hangs, collect 4–5 stack dumps of the DataFlowEngine threads with a gap of about 10 seconds each, using `procstack <PID>` on AIX or `pstack <PID>` on Linux/Solaris. Traces can also be used [S1].

**Tools mentioned in the excerpts:**

- `procstack`, `pstack` [S1]
- FDC files (AMQ6150, XC130003/XC130004) [S2][S7]
- MQ MustGather for hangs/high CPU [S2][S4]
- CICS system dumps, Fault Analyzer [S5]
- Thread dumps (`kill -3`), `lsof`, `V$SESSION` [S3]
- `GenMiniDump.exe`, `windbg .dump`, Windows memory dump configuration [S6]

**Limitations / Missing Information:**

- The actual MQ MustGather steps for hangs (swg21293105) are referenced but not included in the provided excerpts; the specific commands and data collection details are not available here.
- The excerpts cover specific platforms and products (WMB/IIB, CICS, Rational, Java) and may not cover all MQ or application hang scenarios.
- The excerpts do not provide a single unified procedure for investigating all MQ hangs; they are fragmented across different technotes.
- Some excerpts are about performance problems, not hangs, and the applicability to hangs is indirect (e.g., [S4] says to collect the same info as for a hang).
- The question asks about "MQ or in applications" broadly; the excerpts do not cover all possible application types (e.g., non-Java, non-Windows, non-IIB applications).
- [S7] provides an example of FDC probe IDs and a stack trace for a queue manager hang, but does not include investigation steps or resolution guidance.
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_12`

**Question:**
```text
DataPower remote log targets, tracking efficieny

How can I track the efficiency of my log target (remote endpoint)? 
```

**Answer A:**
```text
**Grounded answer (partial):**

To track the efficiency of a remote log target, the most direct method supported by the provided sources is to monitor dropped log events from the DataPower WebGUI:

- Go to **Status > Log Targets** in the WebGUI. Log events that are dropped (e.g., due to load or capacity issues) can be **confirmed or counted** from this menu [S7]. This is the primary indicator of whether the remote target is keeping up with the event stream.

For NFS-based remote log targets specifically, you can diagnose performance/efficiency by:

- Reviewing your DataPower configuration and **packet-captures** in regard to NFS log target traffic, and also reviewing your **NFS server resource usage graphs** (e.g., I/O, network, CPU) [S1].

For syslog-ng (TCP) remote targets, if the remote server becomes unreachable, internal resources may be consumed; the recommended action is to **tune the syslog-ng configuration** as appropriate [S3]. For syslog-tcp targets, tuning parameters can be added to **reduce the syslog retries** to the syslog server, which helps prevent excessive CPU consumption when the destination is unavailable [S5].

**Caveat:** The log target status provider may not accurately reflect actual memory used (the value can be too low), so do not rely solely on the status memory value to judge efficiency [S4].

---

**Limitations / Missing Information:**

- The provided excerpts do not define a specific "efficiency" metric (e.g., throughput, latency, success rate) for remote log targets. They only support monitoring **dropped event counts** and **resource usage** (CPU, memory, NFS I/O) as indirect indicators.
- No explicit instructions are given on how to interpret the Status > Log Targets counters beyond confirming/counting dropped events [S7].
- No guidance is provided for measuring delivery latency or success rate of the remote endpoint.
- The excerpts are from separate APARs/technotes addressing specific issues (NFS, syslog-ng, syslog-tcp) and may not apply to all remote log target types (e.g., HTTP, FTP, MQ). No general efficiency-tracking procedure for those types is covered.
- The excerpts do not mention any dedicated status field or command for remote log target efficiency; the only status-related reference is the dropped-event counter [S7] and the memory-value caveat [S4].
```

**Answer B:**
```text
To track the efficiency of a remote log target, start with the **Status > Log Targets** menu in the WebGUI, which lets you confirm or count **dropped log events** [S7].  

For **NFS-based log targets**, review your DataPower configuration and packet captures of NFS log target traffic, and monitor the NFS server’s resource usage graphs (I/O, network, CPU) [S1].  

For **syslog-ng / syslog-tcp targets**, monitor CPU and resource consumption—an unreachable destination can cause high CPU due to excessive TCP connection attempts [S5], and you may need to tune the syslog-ng configuration if resource issues occur [S3].  

Be aware of limitations when interpreting status:  
- The log target status memory value may be **too low** and not reflect actual memory used [S4].  
- NFS write operations may **not report failures** against an unreliable NFS server [S6].  
- Archive-mode log targets can consume **temporary space** if the remote server is down, so monitor temp space as well [S2].
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_13`

**Question:**
```text
How to start PC DMgr as a Windows service?

 hi all. I just installed BPM 8.5.0.1 Process Center on a Windows 2008 R2 cloud server. The default BPM85 typical installation installs ProcessCenter Quickstart web page for starting the Dmgr and NodeMgr servers using the installation admin user . However, logout stops the services started by and attached to the admin user. I need to have this ProcessCenter (and Deployment Env Process SErvers) BPM85 DMgr / Node/ WASND started as a managed Windows managed service. I didn't see a Service Definition page to select run as Windows service. Can I possibly run BPMConfig -start dmgrprofile as a Windows service or is a profile update to my dmgr (hope not) needed to do this? 
```

**Answer A:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Answer B:**
```text
Based on the provided excerpts, the supported method to start a WebSphere deployment manager (DMgr) as a Windows service is to use the **WASService** command, not BPMConfig.

**Steps to create the DMgr Windows service:**

1. From a command prompt, navigate to the WebSphere bin directory, e.g. `C:\IBM\WebSphere\AppServer\bin` [S1].
2. Run the `WASService` command with the appropriate parameters. For a deployment manager, the syntax is [S1]:

```
WASService -add "Deployment Manager" -servername "dmgr" -profilePath "<profile_path>" -wasHome "<was_home>" -logFile "<log_file>" -logRoot "<log_root>" -restart true -startType automatic
```

- `-profilePath` – the profile directory of the DMgr, e.g. `C:\IBM\WebSphere\AppServer\profiles\Dmgr01` [S1][S2].
- `-wasHome` – the WebSphere home folder, e.g. `C:\IBM\WebSphere\AppServer` [S1][S2].
- `-logFile` – the startServer log file path [S1][S2].
- `-logRoot` – the log root folder for the DMgr [S1][S2].
- `-restart true` – automatically restarts the service if it fails [S1][S2].
- `-startType automatic` – starts the service when the OS starts; you can also use `manual` or `disabled` [S1][S3].

3. Alternatively, you can use the interactive `wasservicehelper.bat` script, which prompts for the profile, server, service name, restart policy, start type, and security credentials [S5]. Note that in an ND environment, only the nodeagent and deployment manager servers should be started as a Windows service [S5].

4. If you did not see a "Windows service definition" page during profile creation, you can create the service later with the desired startup type using the above commands [S6].

5. To remove the service later, run `WASService -remove "service_name"` [S1][S3][S4].

**Limitations / Missing Information:**
- The provided excerpts are generic WebSphere documentation and do not specifically address **BPM 8.5.0.1 Process Center**, **Process Server**, or the **BPMConfig** command.
- There is **no evidence** in the excerpts that `BPMConfig -start dmgrprofile` can be run as a Windows service; the only method described is `WASService`.
- No BPM-specific profile paths, service names, or BPM 8.5.0.1 installation details are provided in the excerpts.
- The excerpts do not confirm whether the `WASService` approach is officially supported for BPM 8.5.0.1 specifically, only for WebSphere Application Server in general.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_14`

**Question:**
```text
Why is OCR is putting multiple lines on one line?

I am running an APT application, and multiple detail lines are getting put on a single line within my .TXT file.  Is there something I can do about this? 
```

**Answer A:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Answer B:**
```text
**Answer (partial, grounded in [S1]):**

The behavior you are seeing — OCR merging multiple detail lines into a single line in your `.TXT` file — is a known issue with the **NormalizeCCO** action in IBM Datacap Taskmaster Capture [S1].

**Cause:**  
When text is not cleanly printed in lines (e.g., font varies or text is vertically offset), NormalizeCCO may not be able to determine where to separate the lines and merges all words into a single line [S1].

**Resolution:**  
Add an action **prior to NormalizeCCO** that controls the line-separation threshold [S1]. The first parameter of this action is the percentage of a line that two words must be vertically offset to be considered separate lines [S1].  
- If the value is not set, the default is **50** [S1].  
- **Lower values** are more likely to split words into separate lines [S1].  
- **Higher values** are more likely to merge words into a single line [S1].  

For example, if two words are vertically offset by more than **35%** of the height of the words, they are considered to be on separate lines [S1].

---

**Limitations / Missing Information:**

- The **specific action name** to add prior to NormalizeCCO is **not provided** in the excerpt [S1] — the text says "Add the following action prior to NormalizeCCO" but the action name itself is omitted/redacted.
- The excerpt [S1] is specific to **IBM Datacap Taskmaster Capture versions 9.0.0 and 9.0.1 on Windows**; applicability to other versions or platforms is unconfirmed.
- The excerpt [S1] does not confirm that this is the exact cause for your specific APT application or `.TXT` output; it is the only provided source that addresses line-merging during OCR processing.
- No other provided excerpts ([S2]–[S8]) address this specific OCR line-merging problem; they cover unrelated issues (text-to-image spacing, MLWTO alignment, "word too tall" errors, blank lines in APT source, general OCR misreading, tab-delimited import line breaks, and Maximo Anywhere rich-text display).
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_15`

**Question:**
```text
Support of RHEL 5.8 and Liberty 8.5.5.11 with JAVA 8.0

We are running RHEL 5.8 and 5.11 with Liberty 8.5.5.11 and want to run JAVA 8.0 . Is it Supported ? 
```

**Answer A:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Answer B:**
```text
Based on the provided evidence, the combination of RHEL 5.8/5.11 with Liberty 8.5.5.11 and Java 8.0 is **not supported**.

- The IBM WebSphere SDK Java Technology Edition 8.0 minimum supported Linux operating systems are **RedHat Enterprise Linux 6** and **RedHat Enterprise Linux 7** (along with SLES 11.1 SP1, SLES 12, Ubuntu 12.04/14.04/16.04 LTS) [S1]. RHEL 5.x is **not listed**, so it is below the minimum supported OS level for Java 8.0 [S1].
- Liberty 8.5.5.11 itself does support Java 8.0 (Liberty added support in fix pack 5) [S1], and the SDK is available as an option on new installations in 8.5.5.11 and later [S1]. However, the OS minimums still apply, so running Java 8.0 on RHEL 5.8 or 5.11 is not supported.

**Limitations / Missing Information:**
- The excerpts do not explicitly state that RHEL 5.x is unsupported; they only list the minimum supported OS levels, which exclude RHEL 5.x. The conclusion is inferred from the absence of RHEL 5.x in that list.
- The excerpts do not provide any specific statement about RHEL 5.8 or 5.11, nor do they offer any workaround or alternative for running Java 8.0 on RHEL 5.x.
- The excerpts do not address whether RHEL 5.11 might be treated differently from RHEL 5.8, but both are below the listed minimum.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_16`

**Question:**
```text
Hey, how can I transfer my spss 24 licence from my old macbook to the new one?



I made the backup from my laptop to my new one, but SPSS doesnt allow me to start, because of the licence! Also I tried the SPSS Licence wizard on the new macbook, but it is not possible to fill in my licence

I didn't find a option to deactivate the licence on the previous macbook.. how can I solve this problem?

I would be grateful for some help!

Cheers
```

**Answer A:**
```text
Based on the provided excerpts, here is a grounded answer to your question.

**Key point: You cannot transfer the SPSS 24 license from your old MacBook to the new one.**  
A license created for one host machine cannot be used on a different host machine. Copying or backing up the installed software folders/files from one computer to another will **not** result in a working version of the product [S1]. Therefore, you must **install SPSS 24 fresh on the new MacBook** and then license it there using your authorization code [S1].

**You do not need to deactivate the license on the old MacBook.**  
It is not required to remove the license of the previously installed product, nor is it required to transfer or return previously issued licenses [S1]. An Authorized User authorization code can be used to license up to two product installations used by the same individual, so you can simply use your existing authorization code on the new machine [S1].

**If you have your authorization code, use it on the new MacBook.**  
If you receive a "You are not allowed to generate any more new licenses" message, there are instructions for resolving this (referenced but not included in the provided excerpts). If you do not have an authorization code, there are instructions for creating one (also referenced but not included) [S1].

**If the License Authorization Wizard on the new MacBook is not letting you enter your license, try these specific workarounds:**

- **If the wizard crashes before you can enter the authorization code** (a known issue for SPSS 24 on Mac OS X 10.11.6), use the `LicenseActivator` utility from Terminal with administrator rights:
  1. Open Terminal.
  2. Browse to the `/bin` directory of the Statistics 24 installation:
     ```
     cd /applications/IBM/SPSS/Statistics/24/SPSSStatistics.app/contents/bin
     ```
  3. Enter:
     ```
     sudo ./licenseactivator <your 20-digit authorization code>
     ```
     Replace `<your 20-digit authorization code>` with the code you received for licensing [S2].

- **If you get a "You do not have the correct administrator privileges" warning**, run the following in Terminal:
  1. `cd /Applications/IBM/SPSS/Statistics/`
  2. `sudo chown -R root:admin 24`
  3. Close Terminal, then launch the License Authorization Wizard. The warning should no longer appear, and you can license the product [S4].

- **If the licensing process does not complete and a "com.law.panels.main" toolbar appears**, restart the computer, then run the License Authorization Wizard and choose the **'License via Email'** option, following the prompts [S7].

- **If you have a license string (rather than an authorization code)**, you can enter it through the wizard on Mac:
  1. In Applications, open the IBM or SPSS folder, then the SPSS 24 folder.
  2. Double-click **License Authorization Wizard**.
  3. On the License Status window, click **Next**.
  4. On the Product Authorization window, select **License my product now**, then click **Next**.
  5. Enter the license string from your SPSS order confirmation, then click **Next**.
  6. If successful, you should see "Successfully processed all codes." Click **Next**, then **Finish** [S3].

**Limitations / Missing Information:**
- The provided excerpts do not include the actual instructions for resolving the "You are not allowed to generate any more new licenses" message or for creating an authorization code if you do not have one; only links to those instructions are referenced [S1].
- The excerpts do not specify the exact error message you are encountering when trying to fill in the license in the wizard. The workarounds in [S2], [S4], and [S7] apply to specific symptoms (crash, administrator privileges warning, toolbar issue). If your issue is different, you may need to contact IBM SPSS Support [S1].
- The excerpts do not confirm whether your authorization code is still valid for a second installation or whether you have an Authorized User license versus a Site license [S1].
- The excerpts do not provide steps for transferring the installation files themselves; in fact, [S1] states that copying/pasting installed software folders/files will not result in a working version, so a fresh install on the new MacBook is required.
```

**Answer B:**
```text
You don’t need to deactivate or “transfer” the license from the old MacBook. IBM states that it is **not possible, nor required, to transfer a license from one installation to another** — a license created for one host machine cannot be used on a different host machine [S1]. An Authorized User authorization code can be used to license up to two installations used by the same individual, and you are **not required** to uninstall the old product or remove its license [S1].

So on the new MacBook, the correct approach is:

1. **Install SPSS Statistics 24** on the new machine (copying the installed folders/files from the old Mac will not produce a working installation) [S1].
2. **License it with your original 20-digit authorization code** [S1][S2].

If the License Authorization Wizard won’t let you enter the code, try this Terminal workaround for SPSS Statistics 24 on macOS:

- Open **Terminal.app**
- Run:
  ```
  cd /Applications/IBM/SPSS/Statistics/24/SPSSStatistics.app/Contents/bin
  sudo ./licenseactivator <your authorization code>
  ```
  Replace `<your authorization code>` with your 20-digit code [S2].

If you get a warning about **administrator privileges**, run this from `/Applications/IBM/SPSS/Statistics/`:
```
sudo chown -R root:admin 24
```
Then close Terminal and relaunch the License Authorization Wizard [S4].

If the wizard hangs with the `com.law.panels.main` toolbar, restart the Mac and choose the **“License via Email”** option in the wizard [S7].

If you have a **license string** instead of an authorization code, you can enter it through the License Authorization Wizard on Mac: **Applications → IBM/SPSS → SPSS 24 → License Authorization Wizard** [S3].
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_17`

**Question:**
```text
CQWEB  can\'t retrieve repository dropdown list options in RedHat Linux, how to deal with it ?

I setup a cq demo env in redhat linux with oracle database, CQ 7.1.2, LRKS 8.1.3,  Linux CQ client can login CQ as the following picture 1, but CQWEB login page can't retrieve the repository dropdown list options as the following picture 2.  I used cqreg to register CQ database:

cqreg add_dbset -v ORACLE -s 192.168.0.84 -d ESBDB -u cqadmin -p cqadmin -dbset CQ_DEMO_ORACLE -co LOB_TYPE=CLOB -force

What's matter for this happen? 
```

**Answer A:**
```text
Based on the provided excerpts, the empty repository dropdown list on the ClearQuest Web login page can be caused by several factors. The most likely causes for your RedHat Linux / CQ 7.1.2 / Oracle environment are:

- **No connections defined on the CQ Web server, CQ Web not configured correctly, or browser cookies/cache corruption** [S2].
- **The database set connection is not properly configured on the server, or there is an incorrect deployment of the CM Server** [S6].
- **The `cqreg initialize` command may not have run successfully, or the `CQ_DATABASES` environment variable may not be set to the correct registry path**, so the CQ Web server cannot see the registered connection [S8][S5].
- **CM Server configuration mismatch**: the `TEAM_SERVER_URL` and `TEAM_SERVER_SOAP_PORT` parameters in `CqServerConn.properties` must match the WebSphere Application Server settings [S2].

### Recommended diagnostic and resolution steps

1. **Verify the connection from the CQ Web server itself** – Start the ClearQuest client on the CQ Web server and confirm you can connect to the intended database [S2].
2. **Check `SystemErr.log`** for the error `com.ibm.websphere.management.exception.ConnectorException: ADMC0016E: The system cannot create a SOAP connector to connect to host localhost at port 12880` [S2].
3. **Clear browser cookies and cache** to force a re-download of the files [S2].
4. **If the connection is not working with the client on the CQ Web server**, use the `cqreg` command on Unix to define a valid connection [S2].
5. **Run `cqreg initialize`** (as root) to create the registry structure, and ensure the `CQ_DATABASES` environment variable is set to the desired registry path (e.g., `/opt/rational/clearquest/CQDB_rgys/cqdb_registry/`) [S8][S5].
6. **Check the CM Server configuration** – verify that `TEAM_SERVER_URL` and `TEAM_SERVER_SOAP_PORT` in `CqServerConn.properties` match the `WC_defaulthost` and `SOAP_CONNECTOR_ADDRESS` settings on the WebSphere Application Server. For CQ 7.1.2.x, the file is located at:
   `<install directory>\RationalSDLC\common\CM\profiles\cmprofile\installedApps\dfltCell\TeamEAR.ear\cqweb.war\WEB-INF\classes` [S2].
7. **Check `SystemOut.log`** (on UNIX/Linux at `/opt/rational/common/CM/logs/server1/`) for errors such as `CRVSV0202E`, `CRVSV0205E`, `CRVSV0898E`, or `NMSV0610I` / `NameNotFoundException`, which indicate CM Server deployment issues [S6].

### Limitations / Missing Information

- The excerpts do not provide a single definitive cause for this specific Oracle / RedHat Linux / CQ 7.1.2 scenario; they list multiple possible causes and diagnostic steps.
- No Oracle-specific connection issue is described in the excerpts (the only database-specific cause is for SQL Server port mismatch [S4], which is not applicable here).
- The excerpts do not include the actual error messages or log output from your environment, so the exact cause cannot be confirmed.
- The excerpts do not provide specific steps for verifying the `CQ_DATABASES` environment variable on the CQ Web server process, only general guidance [S5][S8].
- The excerpts do not mention LRKS 8.1.3 or its interaction with CQ Web.
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_18`

**Question:**
```text
Does Portal 6.1.x support Oracle 11g?



We are running Portal Server v6.1.0.6 and I need to know what the newest version of Oracle that is supported with the WPS 6.1.0.6?

Specifically, What version of Oracle 11g is?
```

**Answer A:**
```text
Yes, Portal 6.1.x supports Oracle 11g. For Portal 6.1.0.5, the supported Oracle 11g versions are **11gR1 11.1.0.7** and **11gR2 11.2.0.1** (including RAC) [S1]. For Portal 6.1.0.6, the provided excerpts confirm that Oracle 11g is used (APARs PM12028 and PM21697 address Oracle 11g helper class issues for 6.1.0.6) [S2][S3], but the exact Oracle 11g version is not specified in the excerpts.

**Limitations / Missing Information:**
- The exact Oracle 11g version for WPS 6.1.0.6 is not directly stated in the provided excerpts. [S1] is for Portal 6.1.0.5 and 6.1.5.2, not 6.1.0.6.
- [S4] is about WebSphere Application Server certification, not Portal, and indicates that WAS 6.1.0.17 is needed for Oracle 11g certification. However, the WAS version used by Portal 6.1.0.6 is not provided, so we cannot confirm whether that certification threshold applies.
- Therefore, we can confirm that Oracle 11g is supported with Portal 6.1.0.6, but the specific Oracle 11g version (e.g., 11.1.0.7 vs. 11.2.0.1) cannot be determined from the available evidence.
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---

## `P16_19`

**Question:**
```text
ncp_poller failed with Out-of-memory in ITNM 3.9 FP4+IF1. What went wrong?.



ncp_poller is failed with out-fo-memory even if we have ITNM 3.9 FP4+IF1 latest FP

2016-04-11T03:02:09: Fatal: F-RIV-002-014: [31869t] CRivError.cc(386) Out-of-memory - This process has run out of memory or exceeded the operating system memory limit for a 32 bit application - You must take action to reduce the amount of data this application is having to process new handler called

How to resolve this issue?.

```

**Answer A:**
```text
**What went wrong:**  
The `ncp_poller` process buffers poll data in an in-memory queue when it cannot store data to the database fast enough — either because of a database connection problem or because the collection rate exceeds the storage rate. This queue grows until the process exhausts memory, producing the `Out-of-memory` fatal error [S1]. The specific message "exceeded the operating system memory limit for a 32 bit application" indicates the process hit the per-process memory ceiling, which varies by platform: 4 GB on Linux/Solaris, 2 GB on zLinux and Windows, and 3.25 GB on AIX [S2].

**How to resolve:**  
The fix for this exact issue is included in ITNM 3.9.0 Fix Pack 4 (and Fix Pack 5), which makes the poller offload poll data to a flat file when it cannot keep up with writing to the database [S1]. Since you are on FP4+IF1, this fix should already be present. If the OOM still occurs, the local workaround is to maintain the database connection and/or reduce the rate of storing poll data [S1]. For further diagnosis, collect a memory usage audit, monitor statistics, and configuration/log files as described in [S3].

**Limitations / Missing Information:**  
- The provided excerpts do not explain why OOM persists on FP4+IF1 despite the FP4 fix being present. No additional APAR, hotfix, or configuration change is documented for this specific scenario.  
- The excerpts do not describe how to verify that the flat-file offload is active, nor how to check or size the flat file.  
- The `MALLOC_ARENA_MAX` issue in [S4] relates to ITNM failing to start on SUSE Linux, not to `ncp_poller` OOM, and is therefore not directly applicable.  
- The diagnostic steps in [S3] are for collecting data to send to IBM, not for resolving the OOM itself.
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The root cause of the out-of-memory error is described in [S1]: the ncp_poller buffers poll data in memory when it cannot store it to the database (due to database connection issues or collection rates exceeding storage rates), causing the buffer to grow until memory is exhausted. The fix for this issue is available in ITNM 3.9 Fix Pack 4 and Fix Pack 5, which offloads poll data to a flat file [S1]. However, since you are already on FP4+IF1, the provided excerpts do not explain why the problem persists or provide a specific resolution for a system that already has the fix applied. Additional diagnostic data, as described in [S3], would be needed to determine the cause.
```

- Preference: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim in A? `[ ] no` `[ ] yes` | Unsupported claim in B? `[ ] no` `[ ] yes`
- Useful grounded info improved in winner? `[ ] yes` `[ ] no` `[ ] n/a`
- Notes: `______________________________`

---
