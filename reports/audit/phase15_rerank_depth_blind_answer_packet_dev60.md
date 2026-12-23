# Phase 15 Blinded Answer-Comparison Packet (`dev60`)

**Instructions for independent human reviewer:**
- Two anonymized candidate answers (**Answer A** and **Answer B**) are randomly swapped per question.
- No arm names, benchmark labels, reference answers, gate probabilities, or automated judge scores are included.
- The ID mapping is stored separately under restricted `reports/evaluation/.review_keys/`.
- **Differing answer pairs (priority review):** `43` | **Identical answer pairs (e.g., both deterministic abstention):** `17`
- For each pair, mark `A_better | B_better | tie_both_good | tie_both_bad | tie_unclear` based on factual technical accuracy, completeness, grounding/citations, and appropriate abstention.

---

## Priority Review: Differing Answer Pairs

### `P15_01`

**Question:**
```text
Daylight Saving Time changes effect on CICS TS

How does the Daylight Saving Time (DST) time change affect CICS Transaction Server for z/OS and z/VSE (CICS TS)? I would like to know when DST begins and ends in my country, and if there are any actions that I will need to take for CICS when the time changes. 
```

**Answer A:**
```text
Based on the provided excerpts, I can explain how Daylight Saving Time (DST) changes affect CICS TS and what actions are needed, but **the excerpts do not contain any information about when DST begins and ends in your country** — that specific detail is not covered in the retrieved evidence.

**Effect of DST change on CICS TS**  
After a DST time change, the CICS local time can become out of sync with the system (z/OS) time. CICS does not automatically pick up the system time change at the next midnight boundary unless certain settings are in place. The mismatch occurs because CICS stores its own local time internally and does not issue an MVS Store Clock (STCK) at every time retrieval; only at startup or after a `PERFORM RESET` does the TIMER domain synchronize with the system time [S1].

**Actions you need to take**  
- **Set the CICS SIT parameter `AUTORESETTIME` to `YES` or `IMMEDIATE`** so that CICS automatically issues a `PERFORM RESET` to synchronize its time with the system time.  
  - With `AUTORESETTIME=YES`, CICS automatically issues `PERFORM RESET` at the next local midnight if the time difference exceeds 30 minutes [S1].  
  - With `AUTORESETTIME=IMMEDIATE`, the reset occurs immediately when the time change is detected [S2][S3].  
- **If `AUTORESETTIME` is `NO` (or default), you must manually issue `CEMT PERFORM RESET` (or `EXEC CICS RESETTIME`)** after the time change to synchronize CICS with the system time. CICS will issue message DFHAP1500 to indicate that a manual reset is required [S1].  
- **For CICSPlex SM (CPSM) CMAS and WUI address spaces**, you must also synchronize their time. Failure to do so can cause abend AICG, timeouts, and CMAS hangs. The recommended action is to set `AUTORESETTIME=IMMEDIATE` in the CMAS, or issue `CEMT PERFORM RESET` / `EXEC CICS RESETTIME` in the CMAS, or recycle the CMAS [S2].  
- **Before shutting down a CICS region**, if you have not set `AUTORESETTIME` to `IMMEDIATE` or `YES`, enter `CEMT PERFORM RESET` first to avoid shutdown hangs (e.g., CEMT SHUTDOWN task in ICWAIT, message DFHTM1781) [S3].  
- If CICS is down when the system time changes, the CICS time will be reset automatically when CICS is brought back up [S1].

**Note on z/VSE**  
The provided excerpts specifically discuss CICS TS for z/OS (MVS/z/OS). No information about z/VSE is present, so I cannot confirm whether the same behavior or actions apply to z/VSE.

**Regarding DST start/end dates**  
The excerpts do not provide any DST calendar dates or country-specific information. To find when DST begins and ends in your country, you would need to consult a local time-zone authority or a DST schedule — that information is not in the retrieved evidence.
```

**Answer B:**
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

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_02`

**Question:**
```text
Security Bulletin: Vulnerabilities in OpenSSL affect IBM WebSphere MQ Advanced Message Security (CVE-2016-2177)

I need to understand details regarding Security Bulletin: Vulnerabilities in OpenSSL affect IBM WebSphere MQ Advanced Message Security (CVE-2016-2177). Where can I find this information?

```

**Answer A:**
```text
The information you need is in the IBM Security Bulletin **swg21999724**, titled *"Security Bulletin: Vulnerabilities in OpenSSL affect IBM MQ Advanced Message Security (CVE-2016-2177, CVE-2016-2178)"* [S1]. The bulletin is available at:

**http://www.ibm.com/support/docview.wss?uid=swg21999724** [S2]

A Japanese translation is also available at **swg22000474** [S2].

Key details from the bulletin for **CVE-2016-2177**:

- **Description**: OpenSSL is vulnerable to a denial of service caused by incorrect use of pointer arithmetic for heap-buffer boundary checks. A remote attacker could trigger an integer overflow and crash the application [S1].
- **CVSS Base Score**: 5.9 [S1].
- **Affected products and versions**: IBM MQ V8 (8.0.0.0 through 8.0.0.5) and IBM MQ V9 (9.0.0.0 only) [S1].
- **Remediation**: Apply fixpack 8.0.0.6 for V8, or fixpack 9.0.0.1 for V9 [S1].

The bulletin also covers **CVE-2016-2178** (DSA key recovery via cache-timing attack, CVSS 5.3) [S1].
```

**Answer B:**
```text
The information is available in the IBM Security Bulletin **swg21999724** (English version), titled *"Security Bulletin: Vulnerabilities in OpenSSL affect IBM WebSphere MQ Advanced Message Security (CVE-2016-2177, CVE-2016-2178)"* [S1]. A Japanese translation is also available at **swg22000474** [S2].

Key details for **CVE-2016-2177** from the bulletin [S1]:

- **Description:** OpenSSL is vulnerable to a denial of service caused by incorrect use of pointer arithmetic for heap-buffer boundary checks. A remote attacker could exploit this to trigger an integer overflow and crash the application.
- **CVSS Base Score:** 5.9
- **CVSS Vector:** (CVSS:3.0/AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:N/A:H)
- **Affected products:** IBM MQ V8 (maintenance versions 8.0.0.0 through 8.0.0.5) and IBM MQ V9 (9.0.0.0 only) — specifically the Advanced Message Security component on the IBM i platform.
- **Remediation:** Apply fixpack **8.0.0.6** for IBM MQ V8, or fixpack **9.0.0.1** for IBM MQ V9.

The bulletin also notes that OpenSSL is used by IBM MQ Advanced Message Security **only on the IBM i platform** [S1].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_03`

**Question:**
```text
TEP to TEPS communication issues with different Java versions

Recent Java updates have caused connection problems when logging into the TEPS via the TEP client (Browser or Java Web Start). Is there an updated list of known issues?

```

**Answer A:**
```text
Yes. The **IBM Master list of ITM TEP/Java issues** ([S1]) is the updated, living document for current information specific to the Java version installed for the TEP Client. It identifies recent Java updates — first identified in **Oracle Java 7 update 45 / Java 6 update 65** and **IBM Java 7 SR6 / Java 6 SR15** — as causing connection problems when logging into the TEPS via the TEP Browser or Java Web Start clients ([S1]). The list includes specific entries for IBM Java 6 SR15/SR16, IBM Java 7 SR6/SR7/SR8, Oracle Java 6 update 65/75, and Oracle Java 7 update 51 ([S1]).

For **Oracle Java 7 update 51** specifically, the TEP client may not start after downloading because all JAR files used in applet or Java Web Start deployments must have the `permissions` attribute set in the JAR manifest file. The local fix is to set the JRE security level to **medium or lower**, and permanent fixes are available via PTF/fixpack ([S2][S3]).
```

**Answer B:**
```text
Yes. The authoritative, living master list of known TEP-to-TEPS connection issues caused by Java updates is documented in [S1]. It identifies the first problematic Java levels (Oracle Java 7 update 45 / Java 6 update 65, and IBM Java 7 SR6 / Java 6 SR15) and tracks subsequent IBM and Oracle Java versions, including specific problem documents for each affected release (e.g., IBM Java 6 SR15/SR16, IBM Java 7 SR6/SR7, Oracle Java 6 update 65/75, Oracle Java 7 update 51, and others) [S1]. It also notes that some later versions, such as IBM Java 7 SR8, have no reported problems when running TEP Java Web Start and browser clients [S1]. This document is intended to be updated as new Java-related issues are identified [S1].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_04`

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
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Answer B:**
```text
Based on the provided excerpts, the **“Unknown” value for the ITCAM WAS Application Status attribute** in the Application Health workspace means that **baselining has not started or has not been calculated** for that application [S4]. In other words, no baseline threshold has been established yet, so the health status cannot yet be determined as Good, Fair, or Bad.

This is why your situation `*IF *VALUE Application_Health_Status.Application_Status *NE Running` fires: **“Unknown” is not equal to “Running”**, so the condition is true and the alert is generated.

To resolve this, you need to start baselining for the application. By default, baselining is enabled with the **WasAppDiscovered** situation; if that situation is not enabled, you should enable it and assign it to the ITCAM App Server managing system list [S4]. You can also run the **Take Action → Start_Baselining** on the application, specifying the Period, Update_Interval, and Run_Clean values [S4]. Once baselining has completed, the **Unknown** values should change to **Good, Fair, or Bad** depending on the threshold values [S4].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_06`

**Question:**
```text
Why SSH connections fail after upgrade to v7.5.2 and above?

Why SSH connections fail after upgrade to v7.5.2 and above? The same configuration works on v7.2. 
```

**Answer A:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Answer B:**
```text
After upgrading to DataPower 7.5.2, SSH connections can fail because DataPower changed its default SSH algorithm configuration. In 7.5, DataPower disabled the legacy key exchange algorithms `diffie-hellman-group-exchange-sha1` and `diffie-hellman-group1-sha1`, and disabled MD5-based MAC algorithms by default [S8]. If your SSH client or peer is configured to use one of these older algorithms, the handshake will fail.

To restore compatibility, enable legacy KEX with the `enable-legacy-kex yes` command in the SSH server profile (available in 7.5.2.0) or SSH client profile (available in 7.5.2.7) [S8]. This change was introduced in 7.5.2, which explains why the same configuration worked on 7.2.

Additionally, DataPower changed its SSH version banner to `DataPowerSSH_1.12` and now uses a customized open source SSH implementation [S2], which may affect clients that expect the old banner. If the connection ends with reason code 255, APAR IT18467 documents this behavior after upgrade to 7.5.2, with a fix in 7.5.2.3 [S1]. If you are using DataPower as an outbound SSH/SFTP client, APAR IT24620 also documents occasional I/O errors and handshake failures, fixed in 7.5.2.14 [S4].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_08`

**Question:**
```text
Where can I get Tivoli Monitoring Agent for Sybase Server 620 FP2 (6.2.0-TIV-ITM_SYB-FP0002)?

Where can I get Tivoli Composite Application Manager for Applications 721 FP2: Monitoring Agent for Sybase Server 620 FP2 (6.2.0-TIV-ITM_SYB-FP0002)? I can't find this on Fix Central. 
```

**Answer A:**
```text
The **6.2.0-TIV-ITM_SYB-FP0002** Sybase Server Agent installer is **not available on Fix Central**. Instead, it can be downloaded from **IBM Passport Advantage** using part number **CNN25ML** [S1].
```

**Answer B:**
```text
The Sybase Server Agent 620 FP2 installer (6.2.0-TIV-ITM_SYB-FP0002) is **not** available on Fix Central. Instead, it can be downloaded from **IBM Passport Advantage** using part number **CNN25ML** [S1].

Specifically, the excerpt states:

> "Sybase Server Agent 620 FP2 installer can be downloaded from IBM passport advantage using part number CNN25ML." [S1]

The document also lists the product as "IBM Tivoli Composite Application Manager for Applications 721 FP2: Monitoring Agent for Sybase Server 620 FP2 (6.2.0-TIV-ITM_SYB-FP0002) (CNN25ML)" [S1].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_09`

**Question:**
```text
How can I investigate hangs in MQ or in applications?

Are there any tools to help get to the bottom of hangs? 
```

**Answer A:**
```text
To investigate hangs in MQ or in applications, you can use the following tools and approaches:

**For MQ hangs:**
- **MQSTACK tool** on i5/OS: When the MQ support team needs to see activity during a hang or loop, run the MQSTACK tool. It extracts MQ job information and thread-level stacks for each active MQ job [S1].
- **sigdump** on Linux/UNIX: Use the `sigdump` script to generate diagnostic FDC files from queue manager processes. It works by sending `SIGUSR2` to MQ processes, and is recommended specifically for diagnosing an existing hang [S3].
- **FDC/AMQ6150 analysis**: If you see `AMQ6150: WebSphere MQ semaphore is busy` FDC files, check whether a matching "release" FDC was generated afterward. If the release FDC exists, it indicates a performance problem; if it never appears, it indicates a hang [S5].
- **MustGather data**: For hang or high-CPU problems, collect the standard MQ MustGather data (for Linux, UNIX, Windows, IBM i, HP NonStop, HP OpenVMS) [S7].

**For application hangs:**
- **JVM thread dumps**: For a hanging JVM, use `lsof` to identify the client/socket, then take 3 successive thread dumps with `kill -3` on the process ID. Analyze each thread, skipping passive/waiting threads and threads waiting on `MQGET` [S2].
- **WMB/IIB stack dumps**: In hang situations, collect 4–5 stack dumps of the threads running in the DataFlowEngine with about 10 seconds between each, using `procstack <PID>` on AIX or `pstack <PID>` on Linux/Solaris [S4].
- **CICS system dump**: For CICS tasks hung making MQ calls, use a CICS system dump with dump formatters and Fault Analyzer to determine whether control is in MQ, what the call is, and how long control has been in MQ [S6].
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_10`

**Question:**
```text
INFO: Upload replication check failed with error: getservbyname_r failed (Java::JavaLang::RuntimeException)

Why the data import is failing with "INFO: Upload replication check failed with error: getservbyname_r failed (Java::JavaLang::RuntimeException)" after patching BigFix/ILMT RedHat Linux server ?
```

**Answer A:**
```text
The import failure is caused by a glibc 32-bit library version mismatch introduced by the RedHat Linux server patch. The ILMT 9.2.2 application (TEMA version 9.2.2.0-20151209-1636) expects a specific version of the glibc 32-bit library file; after patching, a newer version is found, and the `getservbyname_r` routine fails, producing the error `INFO: Upload replication check failed with error: getservbyname_r failed (Java::JavaLang::RuntimeException)` [S1][S2]. Re-installing the glibc 32-bit library RPM and rebooting does not resolve the issue in this scenario [S1]. The problem is resolved by upgrading to ILMT 9.2.7, after which the import task works successfully [S1][S2].

Note: A similar `getservbyname_r` error can also occur when the 32-bit glibc library is missing entirely; in that case, ensure `glibc-2.12-1.166.el6.x86_64` and `glibc-2.12-1.166.el6.i686` are installed and restart the ILMT server service [S3]. However, after patching, the root cause is the version mismatch described above, not a missing library [S1].
```

**Answer B:**
```text
The import failure is caused by a glibc library version mismatch after patching the BigFix/ILMT RedHat Linux server. On TEMA version 9.2.2.0-20151209-1636, the ILMT 9.2.2 application expects a specific version of the glibc 32-bit library file, and after patching the RedHat Linux server a newer version is found, so the application no longer works correctly [S1][S2].

Reinstalling the glibc 32-bit rpm package and rebooting the RedHat server does **not** resolve the issue [S1][S2]. The problem is resolved by upgrading to **ILMT 9.2.7**, after which the import task continues to work successfully [S1][S2].

Note: [S3] describes a similar error caused by missing glibc library files, but in the post-patching scenario described in [S1][S2], reinstalling the 32-bit glibc rpm and rebooting does not fix it.
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_11`

**Question:**
```text
Why does WebSphere DataPower spike with a high CPU rate when a WebSphere MQ connection is unavailable?

I have noticed when my MQ backends go down unexpectedly it can result in a high CPU rate on DataPower. And how can I resolve this? 
```

**Answer A:**
```text
The high CPU spike is most commonly caused by the **Retry Attempts** parameter being set to **0** on the DataPower MQ Queue Manager object. With this setting, DataPower retries the MQ connection forever using the **Retry Interval** (default 1 second) and never uses the **Long Retry Interval**, which can drive CPU usage up when the MQ backend is unavailable [S1].

**Resolution:** Change the retry parameters on the **Configure MQ Queue Manager** window to non-zero values, for example:
- **Retry Attempts** – change from 0 to 6
- **Retry Interval** – change from 1 to 10 seconds
- **Long Retry Interval** – change from 1800 to 600 seconds (10 minutes)

With this configuration, DataPower will retry 6 times at 10-second intervals, then fall back to retrying every 10 minutes, reducing CPU load during an MQ outage [S1].

Other possible causes of high CPU when MQ connections fail include:
- **Sharing conversation enabled** – MQ errors (e.g., max channel limit reached) can cause high CPU; the local fix is to disable sharing conversation, and a permanent fix is available in specific firmware versions [S2][S8].
- **Many MQ front-side handlers on a single service** – when the MQ connection breaks, CPU usage can grow and remain high until the service or domain is manually disabled; fixes are available in later firmware versions [S4].

If the issue persists after applying the retry parameter changes, check for these additional scenarios and apply the corresponding fixes or workarounds.
```

**Answer B:**
```text
The high CPU spike is most commonly caused by the default **Retry Attempts = 0** setting on the DataPower MQ Queue Manager object. When the MQ backend becomes unavailable, DataPower retries the connection **forever** using the configured **Retry Interval** (default 1 second), which can drive CPU usage up [S1].

**Resolution:**  
Change the **Retry Attempts** parameter from 0 to a non-zero value (e.g., 6), increase **Retry Interval** (e.g., to 10 seconds), and set **Long Retry Interval** (e.g., to 600 seconds). This way, DataPower retries 6 times at 10-second intervals, then falls back to retrying every 10 minutes instead of continuously [S1].

**Additional causes/fixes to consider:**  
- If **sharing conversation** is enabled, an MQ error (e.g., max channel limit reached) can also cause high CPU. Disabling sharing conversation is a local fix [S2].  
- If a service has **many MQ front-side handlers**, a broken MQ connection can cause CPU usage to grow; a fix is available in specific firmware versions [S4].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_12`

**Question:**
```text
How to connect ICC to P8 using SSL?

In the ICC Configuration Manager, http has been changed to https in the P8 URL. But validating the connection to P8 fails. 
```

**Answer A:**
```text
The validation failure is most likely because the FileNet P8 server certificate has not been imported into the appropriate truststores. Simply changing the URL from `http` to `https` is not sufficient — ICC communicates with P8 through several components, and the P8 certificate must be installed in multiple places [S1].

First, obtain the P8 server certificate by accessing the Content Engine ping page at `https://<ce_server>:<ssl_port>/FileNet/Engine`, then view and copy the certificate to a file [S1]. Do **not** use the MTOM page, as it may not produce the same certificate ICC requires [S1].

Then, depending on which ICC components you use, install the certificate as follows:

- **For ICC Initial Configuration (creating document classes in the P8 object store):**  
  Import the certificate into the ICC JRE keystore using the `keytool` command:
  ```
  "ICCInstallDir\java\jre\bin\keytool.exe" -import -file P8CertificateFile
      -keystore "ICCInstallDir\java\jre\lib\security\cacerts" -alias afup8
  ```
  At the password prompt, enter the JRE keystore password (default is `changeit`), and type `y` when asked to trust the certificate. Then run ICC Initial Configuration and validate the P8 connection [S1].

- **For task route archiving to P8:**  
  Add the P8 certificate into the Windows Trusted Root Certificate Authorities via the Microsoft Management Console [S1].

- **For retrieving, restoring, or searching documents from P8:**  
  Start `ikeyman` from `ICC-install-directory\AFUWeb\ewas`, open a PKCS12 key database, and specify the `trust.p12` file located at `WAShome\profiles\profile name\config\cells\cell name\nodes\node name\trust.p12`. Add the P8 certificate under the **Signer certificates** list, then exit and restart the IBM Content Collector Web Application service [S1].

Additionally, before starting the Configuration Manager, ensure all required SSL certificates are in place: import the P8 server certificate into the Content Collector JRE keystore, into the Content Collector server keystore, and establish a trust relationship between the P8 server and the web application server [S3]. If you are using WCF as the web service transport, also make sure WSE is uninstalled, otherwise ICC will use WSE by default [S3].
```

**Answer B:**
```text
To connect ICC to P8 using SSL, you must install the P8 server certificate into the appropriate ICC trust stores. The validation failure after changing the URL from `http` to `https` is typically caused by the P8 certificate not being trusted by the ICC component you are using [S1][S2].

1. **Obtain the P8 server certificate**  
   Browse to `https://<ce_server>:<ssl_port>/FileNet/Engine`, view the certificate, and copy it to a file. Do **not** use the MTOM page, as it may not produce the same certificate ICC requires [S1].

2. **For ICC Initial Configuration / connection validation**  
   Import the certificate into the ICC JRE `cacerts` keystore:
   ```
   "ICCInstallDir\java\jre\bin\keytool.exe" -import -file P8CertificateFile
      -keystore "ICCInstallDir\java\jre\lib\security\cacerts" -alias afup8
   ```
   Enter the keystore password (default `changeit`), then type `y` to trust the certificate. After this, run ICC Initial Configuration and you should be able to validate the P8 connection using SSL [S1].

3. **For task route archiving to P8**  
   Add the P8 certificate into the Windows Trusted Root Certificate Authorities via the Microsoft Management Console [S1].

4. **For retrieve, restore, or search from P8**  
   Use `ikeyman` from `ICC-install-directory\AFUWeb\ewas`, open the PKCS12 `trust.p12` file (located at `WAShome\profiles\profile name\config\cells\cell name\nodes\node name\trust.p12`, default password `WebAS`), add the P8 certificate under **Signer certificates**, then restart the IBM Content Collector Web Application service [S1].

5. **If you are using WCF/WSE transport**  
   Ensure the SSL certificate is installed, and when editing the P8 connection:
   - Set `<MigrationMode>true</MigrationMode>` in `ICCInstallDir\ctms\ApplicationSettings.xml`.
   - In Configuration Manager, change the connection type from `http` to `https` and change the port number as required (e.g., from `9080` to `9443`).
   - Save, uninstall WSE if you want WCF to be used, then set `<MigrationMode>` back to `false`.
   - Also ensure certificates are imported into the Content Collector JRE keystore, the Content Collector server keystore, and that a trust relationship exists with the web application server [S4].

6. **If the certificate has been updated**  
   Replace the updated certificate in both the ICC server truststore and keystore, then restart the ICC Web Application Service [S2].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_13`

**Question:**
```text
Why is Oracle agent (rz) reporting listeners and services as 'Inactive' even when those are active?

On Unix/Linux, the Extended Oracle agent sends false alert for listener status. All listeners and services in Net Service Connection workspace show as inactive.
```

**Answer A:**
```text
Based on the provided sources, the Extended Oracle agent (rz) can report active listeners/services as **Inactive** for several documented reasons:

1. **Multiple protocol endpoints in `listener.ora`**  
   If a listener has both TCP and IPC endpoints, the agent verifies each one. If the IPC endpoint is inactive (e.g., `TNS-12541: TNS:no listener`), the agent reports that endpoint as Inactive. In older versions (6.20FP1, 6.21), if the **first** address in the listener definition is inactive (e.g., IPC), the agent incorrectly reports **all** addresses in that listener as Inactive (APAR **IZ77124**). This is fixed in `6.2.0.1-TIV-ITM_ORA-IF0009` and `6.2.1-TIV-ITM_ORA-IF0003`. If you do not want to monitor IPC endpoints, add `'Listener Protocol' *EQ 'TCP'` to the situation formula. [S2][S4]

2. **`tnsping` timeout / no timeout in agent code**  
   The agent executes `tnsping` and waits for its output. If `tnsping` returns `ORA-12170: TNS:Connect timeout occurred`, the agent marks the listener as Inactive. There is no defined timeout in the agent code. A workaround is to increase the situation’s **consecutive true sample** (e.g., set to 5) so the situation fires only after multiple consecutive Inactive intervals. [S3]

3. **Open file handle leak of `tnsping` (APAR IV64051)**  
   On Linux/Unix, when `KRZ_ORACLE_HOME` is configured, the agent opens `$ORACLE_HOME/bin/tnsping` every 5 minutes and does not close it. The file handles grow until the OS limit is reached, causing false Inactive listener and Net Service Connection status (Connection Error Code **12545**). Fix: apply `6.3.1.2-TIV-ITM_KRZ-IF0002` or later. [S5]

4. **`TNS_ADMIN` not set (TCPS listeners)**  
   In Extended Oracle agent 6.3.1 FP1/FP2, if `TNS_ADMIN` is not set, the agent uses a self-defined `sqlnet.ora` in its installation directory, which can cause a TCPS listener to be reported Inactive. Resolution: set `TNS_ADMIN` in the agent instance config file (e.g., `rz_<instance>.config`) to the full Oracle TNS admin directory, then restart the agent. [S6]

Note: The provided sources do not directly attribute the symptom of **all** listeners and services in the Net Service Connection workspace showing Inactive to a wrong port configuration; [S1] addresses database status in the Database Connection Workspace, not the Net Service Connection workspace.
```

**Answer B:**
```text

```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_14`

**Question:**
```text
Netcool/Impact (all versions): How is the Exit() action function expected to work with User Defined Functions?

Netcool/Impact (all versions)

Using the Exit() action function within a User Defined Function in a Policy will not exit the Policy process.
```

**Answer A:**
```text
The `Exit()` function in Netcool/Impact Policy Language is designed to exit the **immediate scope**. When called inside a User Defined Function (UDF), it exits only that UDF — the policy process continues after the function call [S1][S2][S3]. It does **not** terminate the policy. This behavior is the same in Impact 5.x and 6.x [S2].

To exit the policy from within a UDF, you must propagate the exit request back to the policy level. For example, set a global variable (e.g., `SetGlobalVar("ExitNow", 1)`) before calling `Exit()` inside the UDF, then immediately after the UDF call test that variable at the policy level and call `Exit()` there [S1][S3]. If the UDF is nested inside another UDF, you must exit each layer until control returns to the policy level before the `Exit()` call can terminate the policy [S1].
```

**Answer B:**
```text
The `Exit()` action function, when called inside a User Defined Function (UDF) in Netcool/Impact, **does not exit the Policy process** — it only exits the UDF itself [S1][S2][S3]. The policy continues executing after the UDF returns [S2].

To exit the policy from within a UDF, you must **propagate the exit request to the policy level**. The documented approach is to set a flag (e.g., a global variable) inside the UDF, then test that flag immediately after the UDF call and invoke `Exit()` at the policy scope [S1][S3]. For example:

```ipl
// Inside the UDF:
SetGlobalVar("ExitNow", 1);
Exit();

// After the UDF call in the policy:
If(GetGlobalVar("ExitNow") == 1)
{
    Log(ID+WP+": Exiting policy...");
    Exit();
}
```

If the UDF is nested within another UDF, you must exit each layer to return to the policy level before `Exit()` will terminate the policy [S1].

This behavior is consistent across Impact 5.x and 6.x [S2], and the same principle applies to the general case described in the tech note [S1].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_16`

**Question:**
```text
How can I export a private key from DataPower Gateway Appliance?



How can I export a private key from DataPower Gateway appliance?


```

**Answer A:**
```text
For HSM-enabled DataPower appliances, you can export a private key using the **crypto-export** command [S1][S2]. However, several conditions must be met:

- The HSMs on the exporting and importing machines must be initialized and in the same key sharing domain (same mode, and same `hsm-domain` parameter for Level 2, or same red PED key for Level 3) [S1].
- The private key must be marked **exportable** at keygen time (controlled by the `exportable` parameter) [S1].
- The HSMs must share internal key-wrapping keys, synchronized using the `hsm-clone-kwk` command before the export/import sequence [S1].

Additionally, exported HSM keys can only be imported into compatible hardware platforms: 9235 appliances with HSM are compatible with each other, and 7198/7199 appliances with HSM are compatible with each other; cross-import between these groups is not supported [S2]. Also, HSM private keys cannot be moved from one domain to another because the key's label attribute is immutable [S2].

For non-HSM appliances, the note is that private keys can be exported immediately at keygen time, but never at a later time [S1].
```

**Answer B:**
```text
To export a private key from a DataPower Gateway Appliance, the method depends on whether the appliance uses a Hardware Security Module (HSM).

**For HSM-enabled appliances:**

- Use the `crypto-export` command to export the private key, and `crypto-import` to import it into another HSM-enabled appliance [S1][S3].
- The following conditions must be met for export to work [S1]:
  - The HSMs must be initialized and be in the same key sharing domain on both the exporting and importing machines.
  - The private key must have been marked **exportable** at keygen time (via the `exportable` option) [S1].
  - For moving keys between different appliances, the HSMs must share internal key-wrapping keys, synchronized using the `hsm-clone-kwk` command [S1].
- Hardware platform compatibility is required: 9235 appliances with HSM are compatible with each other, and 7198/7199 appliances with HSM are compatible with each other, but HSM keys cannot be exported from a 9235 and imported into a 7198/7199 or vice versa [S3].
- Note that the HSM stores only private keys, not certificates [S3].

**For non-HSM appliances:**

- A non-HSM appliance can export keys immediately at keygen time, but **never at a later time** [S1].

If you need to move a private key to another system, the `crypto-export` / `crypto-import` sequence is the supported method for HSM-enabled appliances [S1][S3].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_18`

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
You cannot transfer the SPSS 24 license from your old MacBook to the new one — the license is tied to the original host machine and cannot be reused on a different computer [S1]. The correct approach is to **install SPSS on the new MacBook and license it there using your original authorization code** [S1][S2]. You do **not** need to deactivate or remove the license from the old MacBook; IBM does not require that for compliance [S1].

Here’s how to proceed:

1. **Install SPSS Statistics 24 on the new MacBook** (if you haven’t already). If you downloaded the installer from IBM.com, you can move the `.zip` file from the old machine to the new one, but be sure to extract it before installing [S1].

2. **License it with your authorization code** using the License Authorization Wizard:
   - Go to **Applications** → **IBM** (or **SPSS**) → **SPSS 24** → **License Authorization Wizard** [S2].
   - Click **Next** on the License Status window.
   - Select **“License my product now”** and click **Next**.
   - Enter the 20‑digit authorization code you received in your SPSS order confirmation, then click **Next** [S2].
   - If successful, you’ll see “Successfully processed all codes.” Click **Next**, then **Finish** [S2].

3. **If the wizard won’t let you enter the code** because you see a warning about administrator privileges, fix the file ownership first:
   - Close SPSS and the License Authorization Wizard.
   - Open **Terminal** (Finder → Go → Utilities → Terminal).
   - Type: `cd /Applications/IBM/SPSS/Statistics/` and press Enter.
   - Type: `sudo chown -R root:admin 24` and press Enter (enter your admin password if prompted).
   - Close Terminal, then relaunch the License Authorization Wizard and try licensing again [S8].

4. **If the License Authorization Wizard crashes** (a known issue on macOS 10.11.6 El Capitan), use the `licenseactivator` utility from Terminal instead:
   - Open Terminal.
   - Type: `cd /applications/IBM/SPSS/Statistics/24/SPSSStatistics.app/contents/bin` and press Enter.
   - Type: `sudo ./licenseactivator <your authorization code>` (replace `<your authorization code>` with your actual 20‑digit code) and press Enter [S3].

5. **If you get a “You are not allowed to generate any more new licenses” message**, IBM provides specific instructions for that situation — follow the guidance at the link referenced in [S1] (http://www.ibm.com/support/docview.wss?uid=swg21480566).

A valid Authorized User authorization code can be used to license up to **two** installations by the same individual, so using the same code on your new MacBook is permitted even if the old one is still licensed [S1]. If you encounter any other issues, contact IBM SPSS Support or post in the IBM Predictive Analytics Community Licensing Forums [S1].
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

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_19`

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
The maximum string length is a property of the **Property Definition**, not the class’s “more” tab. In ACCE, you need to modify the Property Definition itself, not the class-level settings. [S7]

To access and modify a Property Definition in ACCE:

1. Open the Class Definition (e.g., the document class).  
2. Click the **Properties** tab.  
3. Scroll down and open the **Property Definitions** drop-down menu.  
4. Select the property you want to change. ACCE will open that property in a separate tab listing all its properties. [S1][S2][S3]  
5. On that Property Definition tab, modify the property definition as required — including the maximum string length. [S1][S7]  
6. Go back to the Class Definition tab and click **Save**. [S1]

Note: There are two property definition pages in ACCE — the “Property Definitions” tab next to “Properties” and the drop-down inside the “Properties” tab. The one you need for modifying property attributes (like maximum string length) is the **drop-down in the Properties tab**, not the separate tab. [S2]
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_21`

**Question:**
```text
Cannot start the IBM Content Collector Configuration Store Service

How to resolve when the IBM Content Collector Configuration Store Service cannot be started? 
```

**Answer A:**
```text
To resolve when the **IBM Content Collector Configuration Store Service** cannot be started, the most common documented cause is **database corruption** due to the server running out of disk space, which corrupts the transaction log [S1]. Follow these steps [S1]:

1. Shut down the IBM Content Collector Configuration Store Service if it is running.
2. Back up all files under `C:\ProgramData\IBM\ContentCollector\ConfigurationStore`.
3. Free up disk space on the drive.
4. Delete the following files (but **do not** delete the `logs` folder itself):
   - `C:\ProgramData\IBM\ContentCollector\ConfigurationStore\logs\*`
   - `C:\ProgramData\IBM\ContentCollector\ConfigurationStore\solmsg.out`
   - `C:\ProgramData\IBM\ContentCollector\ConfigurationStore\solerror.out`
5. If restoring a previously backed-up configuration store is required, run `afuConfigStoreTool -backup`; otherwise proceed to the next step.
6. Restart the IBM Content Collector services [S1].

If the configuration store is corrupted and you have a configuration store backup (XML) or are willing to start from scratch, you can **reset the configuration store** [S2]:

- Shut down all IBM Content Collector services.
- Run `start /wait SolidDBInstallHelp.exe uninstall "C:\ProgramData\IBM\ContentCollector\ConfigurationStore"`.
- Rename `C:\ProgramData\IBM\ContentCollector\ConfigurationStore\solid.db` to `solid.db.old`.
- Delete all files under the ConfigurationStore folder, but **keep** `solid.ini` and `solid.lic`.
- Run `start /wait SolidDBInstallHelp.exe install "C:\ProgramData\IBM\ContentCollector\ConfigurationStore"`.
- Start the **IBM Content Collector Configuration Access** service, which will start the Configuration Store and Configuration Store Manager services [S2].

Other possible causes and fixes:

- If the **Configuration Access** service hangs and fails with **Error 1053**, a `listener.dll` conflict may be the cause. Remove `FNSysManApiWrapper.dll` from `<ICC install folder>/ctms` (e.g., `C:\Program Files(x86)\IBM\ContentCollector\ctms`) if IBM FileNet System Manager is not being used [S5].
- If Configuration Manager reports it cannot contact the Configuration Access service, check that `solid.ini` contains a `Connect` value, e.g., `Connect=tcpip <hostname> 3704` [S6].
- In clustered environments, a fix is available in **IBM Content Collector V4.0.1 Fix Pack 2** for Configuration Manager/Task Routing Engine startup issues on a secondary node [S7]. For SolidDB HotStandby errors, delete the log files, move `solid.db` aside, copy `solid.db` from the primary node, and restart services in the correct order [S8].
```

**Answer B:**
```text
The IBM Content Collector Configuration Store Service typically fails to start because the underlying SolidDB transaction log has become corrupted, often after the server ran out of disk space [S1]. To resolve this, follow the steps below.

**Primary resolution (corrupted transaction log)** [S1]:
1. Shut down the IBM Content Collector Configuration Store Service if it is running.
2. Back up all files under `C:\ProgramData\IBM\ContentCollector\ConfigurationStore` (note: `C:\ProgramData` may be hidden; enable "Show hidden files, folders, and drives" in Folder Options).
3. Free up disk space on the drive.
4. Delete the following files (do **not** delete the `logs` folder itself):
   - `C:\ProgramData\IBM\ContentCollector\ConfigurationStore\logs\*`
   - `C:\ProgramData\IBM\ContentCollector\ConfigurationStore\solmsg.out`
   - `C:\ProgramData\IBM\ContentCollector\ConfigurationStore\solerror.out`
5. If you need to restore a previously backed-up configuration store, run `afuConfigStoreTool -backup` to restore the backup; otherwise proceed to step 6.
6. Restart the IBM Content Collector services.

**If a full reset of the configuration store is required** (e.g., no backup exists or you are willing to start from scratch) [S2]:
1. Shut down all IBM Content Collector services.
2. From the `ContentCollector\ctms` directory, run:
   `start /wait SolidDBInstallHelp.exe uninstall "C:\ProgramData\IBM\ContentCollector\ConfigurationStore"`
3. Navigate to `C:\ProgramData\IBM\ContentCollector\ConfigurationStore` (hidden folder).
4. Rename `solid.db` to `solid.db.old`.
5. Delete all files under the `logs` folder (but keep the `logs` folder).
6. Delete other log files in the ConfigurationStore directory, but **do not** delete `solid.ini` or `solid.lic`.
7. From the `ContentCollector\ctms` directory, run:
   `start /wait SolidDBInstallHelp.exe install "C:\ProgramData\IBM\ContentCollector\ConfigurationStore"`
8. Start the **IBM Content Collector Configuration Access** service, which will automatically start the Configuration Store and Configuration Store Manager services.
9. Start Configuration Manager; you will have an empty configuration store. If you previously exported a catalog, you can import it.

**Correct service start order** [S5]:
- Start **IBM Content Collector Configuration Access** first – this automatically starts the Configuration Store and Configuration Store Manager.
- Wait until all three services are in the **Running** state.
- Then start the **IBM Content Collector Web Application** and **IBM Content Collector Task Routing Engine Service**.

**Clustered environment note** [S6]:
If the Configuration Store service fails in a clustered ICC environment with SolidDB HotStandby errors, apply ICC 4.0.1 Fix Pack 2 Interim Fix 1, delete all files in `C:\ProgramData\IBM\ContentCollector\ConfigurationStore\logs` (keep the folder), move `solid.db` aside, copy `solid.db` from the primary node, then start services on the primary and verify with Configuration Manager before starting services on all ICC servers.
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_22`

**Question:**
```text
Help with Security Bulletin: Vulnerabilities in OpenSSL affect WebSphere MQ 5.3 and MQ 8 for HPE NonStop Server (CVE-2017-3735)

I need to understand details regarding Security Bulletin: Vulnerabilities in OpenSSL affect WebSphere MQ 5.3 and MQ 8 for HPE NonStop Server (CVE-2017-3735). Where can I find this information?
```

**Answer A:**
```text
The information you need is contained in the IBM Security Bulletin titled **"IBM Security Bulletin: Vulnerabilities in OpenSSL affect WebSphere MQ 5.3 and MQ 8 for HPE NonStop Server (CVE-2017-3735)"** (IBM document **swg22014367**) [S1].

Key details from that bulletin:

- **Summary**: IBM WebSphere MQ 5.3 and IBM MQ 8 for HPE NonStop have addressed a vulnerability in which OpenSSL could allow a remote attacker to obtain sensitive information, caused by an error while parsing an IPAddressFamily extension in an X.509 certificate [S1].
- **CVEID**: CVE-2017-3735 [S1].
- **Description**: OpenSSL could allow a remote attacker to obtain sensitive information, caused by an error while parsing an IPAddressFamily extension in an X.509 certificate. An attacker could exploit this vulnerability to trigger an out-of-bounds read, resulting in an incorrect text display of the certificate [S1].
- **CVSS Base Score**: 4.3 [S1].
- **CVSS Vector**: (CVSS:3.0/AV:N/AC:L/PR:N/UI:R/S:U/C:L/I:N/A:N) [S1].
- **Affected products and versions**: All versions of WebSphere MQ 5.3 and MQ 8 for HPE NonStop Server [S1].
- **Remediation/Fixes**: For MQ 5.3, fixes are available via Fix Central (link provided in the bulletin). For MQ 8, a fix link is provided in the bulletin. No workarounds or mitigations are listed [S1].
- **Related information**: The bulletin also references the Complete CVSS v3 Guide, the On-line Calculator v3, the IBM Secure Engineering Web Portal, and the IBM Product Security Incident Response Blog [S1].

The bulletin itself is the primary source for all these details, and it is available on the IBM support site under document **swg22014367** [S1].
```

**Answer B:**
```text
The information you need is contained in the IBM Security Bulletin titled **“IBM Security Bulletin: Vulnerabilities in OpenSSL affect WebSphere MQ 5.3 and MQ 8 for HPE NonStop Server (CVE-2017-3735)”** [S1]. The provided excerpt [S1] is the bulletin itself and includes the following key details:

- **Summary:** IBM WebSphere MQ 5.3 and IBM MQ 8 for HPE NonStop addressed a vulnerability in which OpenSSL could allow a remote attacker to obtain sensitive information, caused by an error while parsing an IPAddressFamily extension in an X.509 certificate [S1].
- **CVEID:** CVE-2017-3735 [S1].
- **Vulnerability description:** An attacker could exploit this vulnerability to trigger an out-of-bounds read, resulting in an incorrect text display of the certificate [S1].
- **CVSS scores:** Base Score 4.3; Temporal Score available via the X-Force link; Environmental Score undefined; Vector `(CVSS:3.0/AV:N/AC:L/PR:N/UI:R/S:U/C:L/I:N/A:N)` [S1].
- **Affected products and versions:** All versions of WebSphere MQ 5.3 and MQ 8 for HPE NonStop Server [S1].
- **Remediation/Fixes:** For MQ 5.3, a Fix Central link is provided; for MQ 8, a fix is referenced via the “here” link in the bulletin [S1].
- **Workarounds and mitigations:** None [S1].
- **References:** The bulletin also links to the Complete CVSS v3 Guide, the On-line Calculator v3, the IBM Secure Engineering Web Portal, and the IBM Product Security Incident Response Blog [S1].

The bulletin is identified by the IBM Support document reference **swg22014367** [S1].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_24`

**Question:**
```text
Content Engine System Health Page page doesn't reflect correctly, Fixed Content Advise and Storage Area showing unavailable.

Content Engine System Health Page page doesn't reflect correctly, Fixed Content Advise and Storage Area showing unavailable. 
```

**Answer A:**
```text
The Content Engine Health Page assembles its status information using the **Content Engine Bootstrap user** account. If that user lacks **Full Control** permissions on the Object Store and its associated Storage Areas, the Health Page will display red icons (unavailable) for **Fixed Content Devices** and **Storage Areas**, even though users can still add and access content normally [S1][S2][S3]. The `p8_server_error.log` typically contains `E_ACCESS_DENIED` errors for the bootstrap user in this scenario [S1][S2].

**Resolution:** Verify that the Content Engine Bootstrap User has **Full Control** on the Object Store and all associated Storage Areas.  
- In **ACCE**: open the Object Store → expand **Storage** → **Storage Areas** → open the storage area → check the **Security** tab [S3].  
- In **FEM**: open the Object Store **Properties** → select **All Properties** → choose the Storage Area from the dropdown → open its **Security** tab [S1][S2][S3].  

Grant Full Control if it is missing, and the Health Page should then reflect the correct status.
```

**Answer B:**
```text
The Content Engine Health Page can show Fixed Content Devices and Storage Areas as unavailable (red icons) even when users can add and access content. This is typically caused by the **Content Engine Bootstrap user** lacking **Full Control** permissions on the Object Store and its associated Storage Areas. The Health Page uses the bootstrap user account to assemble status information; without sufficient permissions, it cannot retrieve the required data and reports the components as unavailable [S1][S2][S3].

**Resolution:**  
Verify and grant the Content Engine Bootstrap user **Full Control** on the Object Store and all associated Storage Areas. You can do this via:

- **ACCE:** Open the Object Store → expand **Storage** → **Storage Areas** → open the storage area → **Security** tab → grant Full Control [S3].
- **FEM:** Open the Object Store **Properties** → **Properties** tab → select **All Properties** radio button → select the **Storage Areas** property → choose the storage area from the dropdown → open its **Security** tab → grant Full Control [S1][S2][S3].

If content operations work correctly, the Health Page warning can be ignored, but to correct the display, ensure the bootstrap user has Full Control on the Object Store and Storage Areas [S3].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_25`

**Question:**
```text
DataPower support for SHA-2

Does DataPower support the SHA-256 cryptographic hash function?
```

**Answer A:**
```text
Yes. IBM WebSphere DataPower SOA Appliance can validate a certificate authority’s signature when the CA signs a certificate using SHA-2 (SHA-256), while building the trust chain from the DataPower ValCred [S1]. This support is documented for firmware versions 3.8.1, 3.8, 3.7.3, and 3.7.2 [S1].
```

**Answer B:**
```text
Yes, IBM WebSphere DataPower SOA Appliance supports the SHA-256 cryptographic hash function. Specifically, when a Certificate Authority (CA) signs a certificate using SHA-2 (SHA-256), DataPower can validate the CA's signature on the certificate while building the trust chain from the DataPower ValCred [S1]. Additionally, there is no technical difference between the "SHA256" and "SHA-256" hashing algorithm [S8].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_27`

**Question:**
```text
How to wrap table column text in list tab for a specific table?

I would like to wrap the text of table column into new a line. 
```

**Answer A:**
```text
To wrap table column text in a list tab for a specific table, add the `wraplength` property to the `tablecol` tag in the Application Designer XML for that table. For example:

`<tablecol dataattribute="description" id="results_showlist_tablebody_3" sortable="false" width="200" wraplength="100"/>`

This will wrap the text once it reaches 100 characters into a new line [S1]. The `wraplength` value determines where to break (or truncate) the string; setting it wider allows more text to appear before wrapping/truncating [S2].

Alternatively, you can set the global system property `webclient.wraplength` to a desired length (e.g., 100) in the System Properties application, then save and select Live Refresh [S2]. To turn off wrapping entirely, set `webclient.wrapreadonlycolumns=false` [S2][S3].
```

**Answer B:**
```text
To wrap table column text in a list tab for a specific table, add the `wraplength` property to the `<tablecol>` tag for that column in the Application Designer XML. For example:

```xml
<tablecol dataattribute="description" id="results_showlist_tablebody_3" sortable="false" width="200" wraplength="100"/>
```

This will wrap the text once it reaches 100 characters into a new line [S1]. The `wraplength` value determines where to break (or truncate) the string [S2]. This is a per-column setting, so it applies only to that specific table column.
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_31`

**Question:**
```text
Is ITCAM Data Collector for WebSphere 7.2.0.0.14 available?

Is ITCAM Data Collector for WebSphere 7.2.0.0.14 available? 
```

**Answer A:**
```text
Yes, ITCAM Data Collector for WebSphere 7.2.0.0.14 is available. It can be downloaded from Fix Central as interim fix **7.2.0.0-TIV-ITCAM_DC-IF0014** [S7]. The release date for this version was March 9, 2017 [S4].

However, note that 7.2.0.0.14 had a known packaging issue (a missing JAR, `ppe.wps_5.jar`) that was corrected in interim fix **7.2.0.0-ITM-ITCAM_DC-IF0015** [S2]. Additionally, a migration issue from v7.1.0.3.8 to 7.2.0.0.14 was reported, where generic JVM arguments were overwritten without merging [S3].
```

**Answer B:**
```text
Yes, ITCAM Data Collector for WebSphere 7.2.0.0.14 is available. This version is explicitly referenced in the provided evidence: [S2] describes an APAR affecting "WAS-DC 7.2.0.0.14" and includes a path containing `7.2.0.0.14` [S2], and [S3] discusses a migration to `7.2.0.0.14` [S3]. Additionally, [S2] notes that a fix for this version is provided in interim fix `7.2.0.0-ITM-ITCAM_DC-IF0015` [S2].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_32`

**Question:**
```text
Installed an STAP on a DB Server but it does not show up on my Appliance in S-TAP Control etc



Installed an STAP on a DB Server but it does not show up on my Appliance in S-TAP Control etc

I get the following messages in the logs:-

/tmp/guard_stap.stderr.txt on the DB Server :- "Server wasn't heard from for nn sec during this attempt nnn sec total), closing and re-opening"

and from the Guardium Appliance - via fileserver in the /log/opt-ibm-guardium-log/snif/snif.log "Unauthorized client connecting from ,rejecting"

What is the reason?
```

**Answer A:**
```text
The reason is that the **"S-TAP Approval Needed"** option is checked in the **S-TAP Certification** screen on the Guardium Appliance. When this is enabled, the appliance treats the STAP as unauthorized and rejects its connection, producing the `"Unauthorized client connecting from <ip_addr>, rejecting"` message in `snif.log` and causing the STAP to repeatedly close and re-open its connection (as seen in `guard_stap.stderr.txt`) [S1].

To resolve this, **uncheck the Approval box** in the S-TAP Certification screen; the STAPs should then begin connecting normally [S1].
```

**Answer B:**
```text
The reason is that the **"S-TAP Approval Needed"** option is checked in the **S-TAP Certification** screen on the Guardium Appliance. This causes the appliance to reject the STAP connection as unauthorized, producing the `"Unauthorized client connecting from <ip_addr>, rejecting"` message in `snif.log` and preventing the STAP from appearing in S-TAP Control [S1].

**Fix:** Uncheck the **Approval** box in the S-TAP Certification screen. Once unchecked, the S-TAPs should start connecting and appear in the console [S1].

If the issue persists after unchecking the approval box, you can also verify that the sniffer process is running, that the `sqlguard_ip` and `tap_ip` parameters are set correctly, and that the STAP process is running on the database server, as described in the Unix STAP troubleshooting steps [S2].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_33`

**Question:**
```text
Can we create Match design specification db in xmeta

Could you please let me know if we can create schema for Match design
specification database in xmeta db.
```

**Answer A:**
```text
No, you should not create the Match Designer (Match design specification) database in the XMETA database. The provided documentation explicitly states:

- "You should start from an empty Database; using the default XMETA Database is not recommended because it can become corrupt." [S1]
- "Per the recommendation above in 'Creating the Database' this database should not be your XMETA database. If you used the XMETA DO NOT RUN THIS STEP. When you are done testing you can drop the DB altogether." [S1]

Therefore, the Match Designer database must be a separate, empty database (not the XMETA repository). If you have already used XMETA for this purpose, you should not run the Match Designer update step and should drop the database after testing. [S1]
```

**Answer B:**
```text
No, you should not create the Match Designer database (or its schema) inside the XMETA database. The documentation explicitly states that you should start from an empty database and that using the default XMETA database is not recommended because it can become corrupt. It also warns that if you used XMETA, you should not run the Match Designer update step, and you should drop the database after testing [S1]. Instead, create a separate, empty database for the Match Designer test results [S1].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_34`

**Question:**
```text
Is Java 8 supported for BPM?



I understand that support for Java 6 on WebSphere Application Server is ending April 2018, see: http://www-01.ibm.com/support/docview.wss?uid=swg21999583

Now I can switch to Java 7. But what about Java 8? Does BPM support Java 8?
```

**Answer A:**
```text
Yes, Java 8 is supported for IBM BPM, but only starting with **IBM BPM V8.6**.  

- **IBM BPM V8.6** supports **Java 8** [S1][S2][S5].  
- **IBM BPM V8.5.7.0** and **V8.5.6.0** support **Java 6 or Java 7**, but **not Java 8** [S1].  
- **IBM BPM V8.5.5.0** and **V8.5.0.x** support **Java 6 only** [S1].  

If you are on an earlier version and want Java 8, you must upgrade to **IBM BPM V8.6** [S1][S2].  

**Important caveat:** Even when running on Java 7 or Java 8, Java snippets, Java conditions, and Java expressions in BPEL processes must still use **Java 6 constructs** [S1].
```

**Answer B:**
```text
Yes, Java 8 is supported for IBM Business Process Manager (BPM), but only for **IBM BPM V8.6 and later** [S2][S3].

- **IBM BPM V8.6** supports **Java 8** [S2].
- **IBM BPM V8.5.7.0** and **V8.5.6.0** support **Java 6 or Java 7**, not Java 8 [S2].
- **IBM BPM V8.5.5.0** and **V8.5.0.x** support only **Java 6** [S2].

If you want to use Java 8, you must upgrade to **IBM BPM V8.6** [S2][S3]. Upgrading to BPM 8.6 or later will update you to Java 8 [S3].

Note: Even when running BPM with Java 8, Java snippets, Java conditions, and Java expressions in BPEL processes must still use **Java 6 constructs** [S2].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_35`

**Question:**
```text
For HP-UX how to write verbose gc output to a log file other than the native_stdout?

A customer asked why no gc logs generated even if they use the -Xverbosegc option. So How can I write verbose gc output to a log file other than the native_stdout for HP-UX? 
```

**Answer A:**
```text
On HP-UX, verbose GC output is **not** written to a separate log file by default; it goes to `native_stdout.log` (or `stderr`) [S1][S2][S5]. To write it to a specific file, add the following parameters to the **generic JVM arguments**:

```
-XX:+PrintGCDetails
-XX:+PrintGCDateStamps
-XX:+PrintHeapAtGC
-Xverbosegc:file=/tmp/gc_pid$$.vgc
```

The `-Xverbosegc:file=<filename>` option redirects the verbose GC output to the specified file, and `$$` maps to the PID of the Java process [S1][S2].

To enable log file rotation, also add:

```
-XX:+UseGCLogFileRotation
-XX:NumberOfGCLogFiles=10
-XX:GCLogFileSize=10M
```

[S1]

If you are using WebSphere Application Server, these parameters should be added in the **Generic JVM arguments** field on the JVM settings page [S1][S5].
```

**Answer B:**
```text
On HP-UX, verbose GC output is written to `native_stdout.log` by default [S4]. To redirect it to a different log file, you must add the following parameters to the generic JVM arguments [S1]:

```
-XX:+PrintGCDetails
-XX:+PrintGCDateStamps
-XX:+PrintHeapAtGC
-Xverbosegc:file=/tmp/gc_pid$$.vgc
```

Here, `$$` maps to the PID of the Java process [S1]. For example, `-Xverbosegc:file=yourApp_pid<pid>.vgc` writes the output to a file named `yourApp_pid<pid>.vgc` [S2].

To enable log file rotation, also add [S1]:

```
-XX:+UseGCLogFileRotation
-XX:NumberOfGCLogFiles=10
-XX:GCLogFileSize=10M
```

If no GC logs are generated even when `-Xverbosegc` is used, this is likely because HP-UX requires these additional generic JVM arguments to produce meaningful verbose GC output [S4].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_36`

**Question:**
```text
ncp_poller failed with Out-of-memory in ITNM 3.9 FP4+IF1. What went wrong?.



ncp_poller is failed with out-fo-memory even if we have ITNM 3.9 FP4+IF1 latest FP

2016-04-11T03:02:09: Fatal: F-RIV-002-014: [31869t] CRivError.cc(386) Out-of-memory - This process has run out of memory or exceeded the operating system memory limit for a 32 bit application - You must take action to reduce the amount of data this application is having to process new handler called

How to resolve this issue?.

```

**Answer A:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The root cause of the out-of-memory error is described in [S1]: the ncp_poller buffers poll data in memory when it cannot store it to the database (due to database connection issues or collection rates exceeding storage rates), causing the buffer to grow until memory is exhausted. The fix for this issue is available in ITNM 3.9 Fix Pack 4 and Fix Pack 5, which offloads poll data to a flat file [S1]. However, since you are already on FP4+IF1, the provided excerpts do not explain why the problem persists or provide a specific resolution for a system that already has the fix applied. Additional diagnostic data, as described in [S3], would be needed to determine the cause.
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_37`

**Question:**
```text
Help with Security Bulletin: IIB is affected by Web UI security vulnerability (CVE-2017-1694)

I need to understand details regarding Security Bulletin: IBM Integration Bus is affected by Web UI security vulnerability (CVE-2017-1694). Where can I find this information? 
```

**Answer A:**
```text
The details for **CVE-2017-1694** are documented in the IBM Security Bulletin titled **"IBM Integration Bus is affected by Web UI security vulnerability (CVE-2017-1694)"**, available at:

**http://www-01.ibm.com/support/docview.wss?uid=swg22011695** [S1][S2]

Key details from the bulletin:

- **CVEID:** CVE-2017-1694 [S1]
- **Description:** IBM Integration Bus transmits user credentials in plain text, which can be read by an attacker using man-in-the-middle techniques [S1].
- **CVSS Base Score:** 5.9 [S1]
- **CVSS Vector:** (CVSS:3.0/AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:N/A:N) [S1]
- **Affected products and versions:**
  - IBM Integration Bus V10.0.0.0 – V10.0.0.9 [S1]
  - IBM Integration Bus V9.0.0.0 – V9.0.0.9 [S1]
- **Remediation/Fixes:**
  - For V10.0.0.0–V10.0.0.9: APAR **IT21391**, available in fix pack **10.0.0.10** [S1]
  - For V9.0.0.0–V9.0.0.9: APAR **IT21391**, available in fix pack **9.0.0.10** [S1]
- **Workarounds/Mitigations:** None [S1]
- **Original bulletin published:** 15 December 2017 [S1]

A Japanese translation of the same bulletin is also available at the same URL (referenced in S2).
```

**Answer B:**
```text
The security bulletin for **CVE-2017-1694** is available at the IBM Support document **swg22011695** (English) and **swg22012039** (Japanese) [S1][S2]. The English bulletin is the primary reference and contains the following details:

- **CVEID:** CVE-2017-1694 [S1]
- **Description:** IBM Integration Bus transmits user credentials in plain text, which can be read by an attacker using man-in-the-middle techniques [S1].
- **CVSS Base Score:** 5.9 [S1]
- **CVSS Vector:** (CVSS:3.0/AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:N/A:N) [S1]
- **Affected products and versions:** IBM Integration Bus V10.0.0.0 – V10.0.0.9 and V9.0.0.0 – V9.0.0.9 [S1]
- **Remediation/Fix:** APAR **IT21391**; the fix is included in fix pack **10.0.0.10** for V10.0.0.0–V10.0.0.9 and fix pack **9.0.0.10** for V9.0.0.0–V9.0.0.9 [S1]
- **Workarounds and mitigations:** None [S1]

The Japanese bulletin (S2) confirms the same CVE, affected versions, and remediation, and points to the English document for full details [S2].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_39`

**Question:**
```text
How to start PC DMgr as a Windows service?

 hi all. I just installed BPM 8.5.0.1 Process Center on a Windows 2008 R2 cloud server. The default BPM85 typical installation installs ProcessCenter Quickstart web page for starting the Dmgr and NodeMgr servers using the installation admin user . However, logout stops the services started by and attached to the admin user. I need to have this ProcessCenter (and Deployment Env Process SErvers) BPM85 DMgr / Node/ WASND started as a managed Windows managed service. I didn't see a Service Definition page to select run as Windows service. Can I possibly run BPMConfig -start dmgrprofile as a Windows service or is a profile update to my dmgr (hope not) needed to do this? 
```

**Answer A:**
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

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_40`

**Question:**
```text
DB2 Non Reclaimable Storage .

We have tablespaces defined under DB2 9.5 that apparently are not able
to reclaim storage back to the OS. 
Is there a conversion available without reloading the tables?
```

**Answer A:**
```text
No — for **reclaimable storage**, there is no conversion available without reloading the tables.

- Tablespaces created in DB2 9.5 are **not enabled for reclaimable storage**; reclaimable storage is only available for nontemporary automatic storage and DMS tablespaces **created in DB2 9.7 or later** [S6].
- Tablespaces migrated from DB2 V9.1/V9.5 to V9.7 **will not be upgraded directly** to use the reclaimable storage feature [S3].
- You can upgrade to DB2 9.7 and alter an existing DMS tablespace to use automatic storage, but this **does not enable reclaimable storage** — to use reclaimable storage, the tablespaces must be **recreated in V9.7 or later** [S1], which implies reloading the table data.

You can verify the current state with:

```sql
SELECT varchar(tbsp_name, 30) AS tbsp_name, tbsp_type, RECLAIMABLE_SPACE_ENABLED
FROM TABLE(MON_GET_TABLESPACE('', -2))
```

A value of `0` means reclaimable storage is not enabled [S2][S3].

If the tablespaces are automatic storage tablespaces in DB2 9.5, you may be able to shrink them with `ALTER TABLESPACE ... REDUCE` [S5], but that is not the reclaimable storage feature and does not convert non-reclaimable tablespaces into reclaimable ones.
```

**Answer B:**
```text
No. Tablespaces created in DB2 9.5 are not eligible for the reclaimable storage feature; reclaimable storage is only available for DMS or automatic storage tablespaces created in DB2 9.7 or later [S1]. Upgrading or migrating a DB2 9.5 database to 9.7 does **not** enable reclaimable storage on the existing tablespaces [S1][S5]. Even if you convert existing tablespaces to automatic storage in 9.7, that does **not** enable reclaimable storage — the tablespaces must be recreated in 9.7 or later [S5][S6]. Therefore, there is no in-place conversion without reloading the tables; to use reclaimable storage, you would need to recreate the tablespaces in DB2 9.7 or later and reload the data [S1][S5][S6].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_41`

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
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_44`

**Question:**
```text
Security Bulletin: Incorrect saved channel status enquiry could cause denial of service for IBM MQ (CVE-2017-1236)

I need to understand details regarding Security Bulletin: Incorrect saved channel status enquiry could cause denial of service for IBM MQ (CVE-2017-1236). Where can I find this information?

```

**Answer A:**
```text
The information you need is contained in the IBM Security Bulletin titled **"IBM Security Bulletin: Incorrect saved channel status enquiry could cause denial of service for IBM MQ (CVE-2017-1236)"** (document reference `swg22003510`), as shown in [S1].

Key details from that bulletin:

- **Summary**: IBM MQ could allow an authenticated user to potentially cause a denial of service by issuing an incorrect saved channel status inquiry [S1].
- **CVE ID**: CVE-2017-1236 [S1].
- **CVSS Base Score**: 3.1; **CVSS Vector**: `(CVSS:3.0/AV:N/AC:H/PR:L/UI:N/S:U/C:N/I:N/A:L)` [S1].
- **Affected products and versions**:
  - IBM MQ 9.0.2 Continuous Delivery
  - IBM MQ Appliance 9.0.x Continuous Delivery
  - IBM MQ 9.0 LTS
  - IBM MQ 8.0
  - IBM MQ 8.0 Appliance [S1]
- **Remediation/Fixes**:
  - IBM MQ 9.0.2 CD: Apply IBM MQ 9.0.3 Continuous Delivery release or later.
  - IBM MQ Appliance 9.0.x CD: Apply continuous delivery update 9.0.3 or later.
  - IBM MQ 9.0 LTS: Apply Fix Pack 9.0.0.2.
  - IBM MQ 8.0: Apply Fix Pack 8.0.0.7.
  - IBM MQ Appliance 8.0: Apply Fix Pack 8.0.0.7 [S1].
- **Workarounds/Mitigations**:
  - IBM MQ Appliance: Restart the affected queue manager.
  - IBM MQ 9.0.2 CD, 9.0 LTS, and 8.0: Restart the failed command server on the queue manager [S1].
- **Change history**: Original version published 15 Jun 2017; updated 06 Oct 2017; updated 09 Jan 2018 [S1].

The bulletin also references the IBM X-Force vulnerability page for the temporal score and the IBM Secure Engineering Web Portal for related security bulletins [S1].
```

**Answer B:**
```text
The information you are looking for is contained in the IBM Security Bulletin titled **"IBM Security Bulletin: Incorrect saved channel status enquiry could cause denial of service for IBM MQ (CVE-2017-1236)"** [S1]. This bulletin provides the full technical details, including:

- **Summary**: IBM MQ could allow an authenticated user to potentially cause a denial of service by issuing an incorrect saved channel status inquiry [S1].
- **CVEID**: CVE-2017-1236 [S1].
- **CVSS Base Score**: 3.1, with vector `(CVSS:3.0/AV:N/AC:H/PR:L/UI:N/S:U/C:N/I:N/A:L)` [S1].
- **Affected products and versions**: IBM MQ 9.0.2 Continuous Delivery, IBM MQ Appliance 9.0.x Continuous Delivery, IBM MQ 9.0 LTS, IBM MQ 8.0, and IBM MQ 8.0 Appliance [S1].
- **Remediation/fixes**: Apply IBM MQ 9.0.3 Continuous Delivery or later; for IBM MQ Appliance 9.0.x CD, apply continuous delivery update 9.0.3 or later; for IBM MQ 9.0 LTS, apply Fix Pack 9.0.0.2; for IBM MQ 8.0, apply Fix Pack 8.0.0.7; for IBM MQ Appliance 8.0, apply Fix Pack 8.0.0.7 [S1].
- **Workarounds/mitigations**: Restart the failed command server on the queue manager (for IBM MQ 9.0.2 CD, 9.0 LTS, and 8.0); for IBM MQ Appliance, restart the affected queue manager [S1].
- **Change history**: Originally published 15 Jun 2017, updated 06 Oct 2017 and 09 Jan 2018 [S1].

The bulletin also includes references to the CVSS v3 guide, the IBM Secure Engineering Web Portal, and the IBM Product Security Incident Response Blog [S1].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_45`

**Question:**
```text
Help with Security Bulletin: Multiple Vulnerabilities identified in IBM Java SDK affect WSRR and WSRR Studio



I need to understand details regarding Security Bulletin: Multiple Vulnerabilities identified in IBM® Java SDK affect WebSphere Service Registry and Repository and WebSphere Service Registry and Repository Studio.

This is related to CVEID:
CVE-2018-2633
CVE-2018-2603
CVE-2018-2579
CVE-2018-2602

Where can I find this information?
```

**Answer A:**
```text
The information you need is in the IBM Security Bulletin titled **“Multiple Vulnerabilities identified in IBM® Java SDK affect WebSphere Service Registry and Repository and WebSphere Service Registry and Repository Studio”** [S1].

That bulletin provides:

- **CVE-2018-2633** – Java SE JNDI component; CVSS Base Score 8.3 [S1]
- **CVE-2018-2603** – Java SE Libraries component; CVSS Base Score 5.3 [S1]
- **CVE-2018-2579** – Java SE Libraries component; CVSS Base Score 3.7 [S1]
- **CVE-2018-2602** – Java SE I18n component; CVSS Base Score 4.5 [S1]

It also states that the affected products are **WebSphere Service Registry and Repository V8.5 and V8.0** and **WebSphere Service Registry and Repository Studio V8.5** [S1].

For remediation:

- **WebSphere Service Registry and Repository Studio**: upgrade to **V8.5.6.1_IJ04332** [S1].
- **WebSphere Service Registry and Repository**: the issues are addressed by **WebSphere Application Server**; refer to the related bulletin **“Security Bulletin: Multiple Vulnerabilities in IBM® Java SDK affects WebSphere Application Server January 2018 CPU”** [S1].

Some of the same CVE details also appear in bulletins for other IBM products, such as WebSphere Application Server for IBM Cloud [S4][S5], but the WSRR-specific bulletin is the primary reference for your question.
```

**Answer B:**
```text
The information you need is in **IBM Security Bulletin swg22013955** (published 14 March 2018), titled *"Multiple Vulnerabilities identified in IBM® Java SDK affect WebSphere Service Registry and Repository and WebSphere Service Registry and Repository Studio"* [S1].

Key details from that bulletin:

- **Affected products and versions**: WebSphere Service Registry and Repository V8.5 and V8.0, and WebSphere Service Registry and Repository Studio V8.5 [S1].
- **Vulnerabilities and CVSS base scores** [S1]:
  - **CVE-2018-2633** (Java SE JNDI component) – CVSS Base Score: **8.3**
  - **CVE-2018-2603** (Java SE Libraries component) – CVSS Base Score: **5.3**
  - **CVE-2018-2579** (Java SE Libraries component) – CVSS Base Score: **3.7**
  - **CVE-2018-2602** (Java SE I18n component) – CVSS Base Score: **4.5**
- **Remediation** [S1]:
  - For **WebSphere Service Registry and Repository Studio**: upgrade to **V8.5.6.1_IJ04332**.
  - For **WebSphere Service Registry and Repository**: the issues are addressed by WebSphere Application Server (refer to the January 2018 CPU bulletin for WebSphere Application Server, swg22013818).

The bulletin also provides the CVSS vectors and links to the X-Force vulnerability pages for each CVE [S1].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_47`

**Question:**
```text
Does DataPower support SHA-2?



Is DataPower able to support SHA-2 (SHA256)?
  1
```

**Answer A:**
```text
Yes, DataPower supports SHA-2 (SHA-256).  

- For certificate validation: IBM WebSphere DataPower SOA Appliance can validate a CA’s SHA-256 signature on a certificate while building the trust chain from the DataPower ValCred [S1]. This support is documented for firmware versions 3.7.2, 3.7.3, 3.8, and 3.8.1 [S1].  
- For TLS cipher suites: DataPower supports SHA-256-based ciphers such as `TLS_RSA_WITH_AES_128_CBC_SHA256` and `TLS_RSA_WITH_AES_256_CBC_SHA256` in its Crypto Profile and SSL Client Profile configurations [S3][S4][S6]. These are available for DataPower versions 6.0.0 and later [S4][S6].
```

**Answer B:**
```text
Yes, DataPower supports SHA-2 (SHA-256). Specifically, IBM WebSphere DataPower SOA Appliance can validate a certificate signed by a CA using SHA-256 when building the trust chain from the DataPower ValCred [S1]. Additionally, DataPower supports TLS cipher suites that use SHA-256 for message authentication, such as `TLS_RSA_WITH_AES_128_CBC_SHA256` and `TLS_RSA_WITH_AES_256_CBC_SHA256` [S4][S7].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_51`

**Question:**
```text
Support of RHEL 5.8 and Liberty 8.5.5.11 with JAVA 8.0

We are running RHEL 5.8 and 5.11 with Liberty 8.5.5.11 and want to run JAVA 8.0 . Is it Supported ? 
```

**Answer A:**
```text
No, RHEL 5.8 and 5.11 are **not supported** for Java 8.0 with Liberty 8.5.5.11.

- The minimum supported Red Hat Enterprise Linux level for IBM WebSphere SDK Java Technology Edition 8.0 is **RHEL 6** (RHEL 6 and RHEL 7 are listed; RHEL 5 is not) [S1].
- For RHEL 5 specifically, IBM states: “If you are running with Red Hat EL 5 … do not install 8.5.5.11 or higher. You need to upgrade your operating system before you can install further maintenance” [S2].
- Although Liberty added Java 8 support in fix pack 5 [S1], the operating system must still meet the minimum supported levels. Since RHEL 5 is below the minimum, Java 8.0 is not supported on your environment.

**Action required:** Upgrade the operating system to at least RHEL 6 before using Java 8.0 with Liberty 8.5.5.11 [S1][S2].
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_52`

**Question:**
```text
Scheduled reports fail after changing password

Scheduled reports fail after changing password
```

**Answer A:**
```text
**Cause:**  
When a user's password is changed in the authentication source (e.g., Active Directory or the Cognos namespace), the user's stored/trusted credentials in the Cognos Content Store are not automatically updated. Scheduled reports execute using the credentials of the user who owns the report (or the schedule), so when those stored credentials no longer match the new password, the scheduled reports fail [S1][S2][S6].  

Automatic credential renewal is only performed once per 24-hour period (for performance reasons), so after a password change, the stored credentials may remain invalid until the next automatic renewal cycle [S4].  

**Symptoms/Errors:**  
- `CNC-SEC-3403 User account information invalid or missing in Content Manager` [S2][S8]  
- `CAM-AAA-0146 The namespace '...' is not available` [S2][S8]  
- `CAM-AAA-0036 Unable to authenticate because the credentials are invalid` [S2]  
- `CM-REQ-4159` / `CM-CAM-4005 Unable to authenticate` [S4][S5]  
- `CNC-SDS-0413 There was a problem in executing the task` [S6]  
- `CAM-AAA-0118 The trusted credentials contain an invalid password` [S8]  

**Resolution — Renew the credentials manually:**  
1. Log in to Cognos Connection as the affected user [S2][S6].  
2. Go to **My Area Options → My Preferences** [S1][S2][S4][S6].  
3. On the **Personal** tab, under **Credentials**, click **Renew the credentials** (or **Renew My Credentials**) [S1][S2][S3][S4][S6].  
4. Click **OK** on the confirmation dialog, then **OK** again [S1][S2].  

**Important notes:**  
- For IBM Cognos ReportNet, the **Renew My Credentials** link is under the **General** tab; for Cognos BI, it is under the **Personal** tab [S2].  
- In a TCR (Tivoli Common Reporting) context, the **My Area** button is the icon to the left of the **Launch** menu [S3].  
- The **owner of the schedule** (the user who created or last edited the schedule) must renew their credentials — not necessarily the owner of the report. Also verify that the schedule is not configured to **Run as the owner of the report**; if it is, the report owner's credentials are used instead [S8].  
- If the schedule is set against a user account that is no longer valid, log in as a valid user, set the schedule against that account, and click **Save** to reassign the schedule [S6].
```

**Answer B:**
```text
**Cause:** Scheduled reports use the credentials of the user who owns the report. When that user's password is changed in the authentication source (e.g., the Cognos namespace) but the stored credentials in the Cognos portal are not renewed, the scheduled report fails with authentication errors such as `CM-REQ-4159` / `CM-CAM-4005`, `CNC-SEC-3403`, or `CNC-SDS-0413` [S1][S2][S3][S5].

**Resolution:** The report owner must manually renew their credentials in Cognos Connection:

1. Go to **My Area Options** → **My Preferences** [S1][S2][S3][S4][S5].
2. Click the **Personal** tab [S1][S2][S3][S4][S5].
3. Under **Credentials**, click **Renew My Credentials** (or **Renew the credentials**) [S1][S2][S3][S4][S5].
4. Confirm the renewal dialog and click **OK** [S1][S2][S5].

**Important note:** Automatic credential renewal may only occur once per 24-hour period, so after a password change it is safest to renew credentials manually before any scheduled report runs [S3]. This applies to both single-server and multi-server environments [S3].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_53`

**Question:**
```text
Can CMS certificates be created with a keysize greater than 1024?

We are trying to determine if a keysize can be greater than 1024. Any insight would be appreciated. 
```

**Answer A:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

**Answer B:**
```text
Based on the provided evidence, the IBM HTTP Server 6.1 Key Management application for IBM Configuration Management (CM) Server only offers **512-bit and 1024-bit** key options when creating SSL keys/certificates [S1]. Therefore, you **cannot** create a CMS certificate with a keysize greater than 1024 using that tool.

However, the underlying IBM Global Security Kit (GSKit) version 7.0.4.11 **does support** the generation of 2048-bit keys, but the Key Management tool's Java version is too old to display that option [S1]. So the limitation is in the tool's user interface, not in the underlying cryptographic library.
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_54`

**Question:**
```text
How do I define JMS objects for MQ?

Where and how do I defined JMS objects used by an MQ JMS application? 
```

**Answer A:**
```text
JMS objects for MQ are defined as **JMS administered objects** in a JNDI namespace, which links the JMS application to the physical queues and topics on the queue manager [S3]. The JNDI is typically stored in a `.bindings` file, for example `/var/mqm/JNDI-Directory/.bindings` [S1][S3].

There are several ways to define them:

- **JMSAdmin command-line tool** – In UNIX, run `myJMSAdmin.sh` and use the `InitCtx>` prompt. For example:
  - Define a connection factory: `DEF CF(CF1) QMGR(QM_VER) TRANSPORT(CLIENT) HOSTNAME(veracruz.x.com) PORT(1414)` [S1]
  - Define a queue: `DEF Q(Q1) QMGR(QM_VER) QUEUE(Q1)` [S1]
  - For multi-instance queue managers, use `CONNECTIONNAMELIST` instead of `HOSTNAME` and `PORT` [S1]
  - The tool also supports defining topic objects [S3]

- **MQ Explorer GUI** – On Windows and Linux x86, MQ Explorer can be used to populate the JNDI `.bindings` file in addition to JMSAdmin [S3].

- **WebSphere Application Server admin console** – JMS administered objects such as queue connection factories, activation specifications, and queues can be created under **Resources → JMS Providers → Default messaging** [S2].

- **Programmatically in Java** – You can create JMS objects directly using `MQQueueConnectionFactory` and constants such as `WMQConstants.WMQ_CM_BINDINGS` or `WMQConstants.WMQ_CM_CLIENT` [S6].
```

**Answer B:**
```text
JMS objects for MQ are defined as **JMS administered objects** stored in a **JNDI (Java Naming and Directory Interface) namespace**. The two primary ways to define them are:

**1. Using the JMSAdmin command-line tool (UNIX and Windows)**

- In UNIX, the JNDI is populated into a file named **`.bindings`** (e.g., `/var/mqm/JNDI-Directory/.bindings`) [S1][S3].
- Before running JMSAdmin, you must customize the **`JMSAdmin.config`** file [S3].
- Start the tool (e.g., `myJMSAdmin.sh`), which gives you an `InitCtx>` prompt, then define objects with commands like [S1]:
  - **Connection Factory:** `DEF CF(CF1) QMGR(QM_VER) TRANSPORT(CLIENT) HOSTNAME(veracruz.x.com) PORT(1414)` [S1]
  - **Queue:** `DEF Q(Q1) QMGR(QM_VER) QUEUE(Q1)` [S1]
  - **Topic:** `DEF T(...)` (topics are also definable via JMSAdmin) [S3]
- For multi-instance queue managers, specify `CONNECTIONNAMELIST` instead of `HOSTNAME`/`PORT` [S1].

**2. Using the MQ Explorer GUI (Windows and Linux x86)**

- In addition to JMSAdmin, the **MQ Explorer** tool can be used to populate the JNDI into a `.bindings` file [S3].

**3. Using the WebSphere Application Server Administrative Console**

- JMS administered objects (queue connection factories, activation specifications, queues, topics) can also be created through the **WAS Administrative console** under **Resources → JMS Providers** [S2][S6]. For example, activation specifications are created via **Resources → JMS Providers → Default messaging → Activation Specifications → New** [S2], and topics via **Resources → JMS → Topics → New** [S6].

In all cases, the defined objects are referenced by their **JNDI names** (e.g., `jms/MyAS`, `jms/durableMonitorEventsTopic`) by the JMS application [S2][S6].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_55`

**Question:**
```text
Does DB2 DBMS implement NIST FIPS 140-2 validated cryptographic modules to provision digital signatures?



V-58159 - SV-72589r1_rule says "The DBMS must implement NIST FIPS 140-2 validated cryptographic modules to provision digital signatures." 
Does DB2 UDB version 8  implement NIST FIPS 140-2 validated cryptographic modules to provision digital signatures?
```

**Answer A:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The only relevant excerpt [S1] states that DB2 v8.x uses IBM Crypto for C (ICC) encryption modules that are FIPS 140-2 certified, but it specifically refers to encryption of data flowing between clients and servers, not to the provisioning of digital signatures. There is no explicit evidence in the excerpts that DB2 UDB version 8 implements NIST FIPS 140-2 validated cryptographic modules for digital signatures.
```

**Answer B:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. Specifically, [S1] discusses DB2 UDB Version 8's use of IBM Crypto for C (ICC) libraries and notes that the FIPS 140-2 compliance status of those ICC releases must be checked separately, but it does not confirm that the ICC modules used by DB2 v8 are FIPS 140-2 validated. Furthermore, none of the excerpts address whether DB2 v8 provisions digital signatures using FIPS 140-2 validated cryptographic modules; the topic of digital signatures is not covered in the retrieved evidence.
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_56`

**Question:**
```text
Why is an error seen while running run-svrssl-config?

Following error is seen while running run-svrssl-config ConfigEngine task:
 action-run-pdjrte-config-zos-wp.ac.impl: 
 [validateHost] Validating hostname(s) in the following argument: tam001:7136:1,tam002:7136:2
      [echo] Command to run is: java com.tivoli.pd.jcfg.SvrSslCfg -action config -admin_id sec_master -admin_pwd ****** -appsvr_id myAppSvr -port 7223 -mode remote -policysvr
 tam001:7135:1,tam002:7135:2 -authzsvr tam001:7136:1,tam002:7136:2 -cfg_file /opt/WebSphere/AppServer/tivoli/tam/PdPerm.properties -key_file /opt/WebSphere/AppServer/tivoli/tam/pdperm.ks
      [java] Executing java with empty input string
      [java] Exception in thread "main"
      [java] [
      [java] HPDMG0759W The user name already exists in the registry.
      [java] ]
      [java] at com.tivoli.pd.jutil.ob.a(ob.java:40)
      [java] at com.tivoli.pd.jutil.ob.a(ob.java:66)
```

**Answer A:**
```text
The error **HPDMG0759W "The user name already exists in the registry"** occurs because the **appsvr_id** used in the `SvrSslCfg` command already exists in the Tivoli Access Manager user registry. This appsvr_id is set by the `wp.ac.impl.PDServerName` parameter in `wkplc_comp.properties` [S1].

To resolve, either:
- Use a **unique value** for `wp.ac.impl.PDServerName`, or
- Run the `SvrSslCfg -action unconfig` command manually to remove the existing appsvr_id from the TAM repository before re-running `run-svrssl-config` [S1].

Additionally, note that the `SvrSslCfg` unconfig operation may not fully remove the LDAP user entry, which can cause the same "name already exists" failure when reconfiguring with the same app name [S2].
```

**Answer B:**
```text
The error **HPDMG0759W "The user name already exists in the registry"** occurs because the **appsvr_id** (application server ID) specified in the `SvrSslCfg` command already exists in the Tivoli Access Manager (TAM) user registry. This ID is set via the `wp.ac.impl.PDServerName` parameter in `wkplc_comp.properties` [S1].  

In other words, the `run-svrssl-config` task is trying to create a new application server identity, but a user with that same name is already registered. This typically happens when the task is run more than once with the same `appsvr_id`, or when a previous `unconfig` operation did not fully remove the LDAP user entry [S1][S2].  

To resolve the issue, do one of the following before re-running the task [S1]:  
- Use a **unique value** for `wp.ac.impl.PDServerName` (i.e., a different `appsvr_id`), or  
- Manually run the `SvrSslCfg -action unconfig` command to remove the existing `appsvr_id` from the TAM repository.  

Additionally, avoid copying another application’s `.properties` and `.ks` files, as each application must have its own unique identity in the User Registry [S3].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_57`

**Question:**
```text
export XML results in ASE



Hello everyone, you all know that ASD gives the possibility to export results in XML with File --> Export --> Scan Results as XML (Legacy...) Is there any chance to have the same XML using ASE 9035 ???
```

**Answer A:**
```text
Based on the provided sources, there is no evidence that ASE 9035 can produce the same detailed XML export as AppScan Standard’s “Scan Results as XML (Legacy...)”.

- AppScan Enterprise Console has an “Export to XML” function, but it does **not** have a function to export detailed security issues to XML [S1].
- The detailed “Scan Results as XML” export is available in **AppScan Standard** via `File > Export > Scan Results as XML` [S5].
- If you are trying to publish from AppScan Standard 9.0.3.1 to ASE as XML, that operation failed and was fixed in 9.0.3 Fix Pack 2 [S2].
- If the ASE export dialog appears blank, ensure the Users group has **Read**, **Read & Execute**, and **List Folder Contents** permissions on the instance [S3].

The provided excerpts do not specifically mention ASE 9035, but for AppScan Enterprise Console in general, the same detailed XML export is not available [S1].
```

**Answer B:**
```text
No. Based on the provided evidence, AppScan Enterprise (ASE) does **not** provide a function to export detailed security issues to XML, which is what the ASD "Scan Results as XML (Legacy...)" option produces [S1]. ASE offers an "Export to XML" function and "Export detailed Security issues to PDF," but there is no equivalent to the detailed security issues XML export [S1]. Therefore, you cannot get the same XML output from ASE 9035.

If this capability is needed, the evidence suggests submitting an enhancement request (RFE) to the AppScan management team [S1]. Note that a related fix exists for exporting a Standard 9.0.3.1 scan file to XML/Publish Results to AppScan Enterprise, but that addresses a failure in the ASD-to-ASE publish path, not an ASE-side XML export of detailed issues [S2].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_58`

**Question:**
```text
DataPower remote log targets, tracking efficieny

How can I track the efficiency of my log target (remote endpoint)? 
```

**Answer A:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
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

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_59`

**Question:**
```text
Security Bulletin: Non-configured connections could cause denial of service in IBM WebSphere MQ Internet Pass-Thru (CVE-2017-1118)

I need to understand details regarding Security Bulletin: Non-configured connections could cause denial of service in IBM WebSphere MQ Internet Pass-Thru (CVE-2017-1118). Where can I find this information?

```

**Answer A:**
```text
The security bulletin for **CVE-2017-1118** is available at:

**IBM Security Bulletin: Non-configured connections could cause denial of service in IBM WebSphere MQ Internet Pass-Thru (CVE-2017-1118)**  
Document ID: **swg22006580**  
URL: `http://www.ibm.com/support/docview.wss?uid=swg22006580` [S1][S2]

Key details from the bulletin:

- **Summary**: When using the MQIPT SecurityManager, IP addresses that are not configured in the MQIPT security policy file with the `accept` and `resolve` socket permissions cause MQIPT to stop responding to connection attempts [S1].
- **CVE ID**: CVE-2017-1118 [S1][S2]
- **CVSS Base Score**: 3.7, Vector: `(CVSS:3.0/AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:N/A:L)` [S1][S2]
- **Affected products and versions**: IBM WebSphere MQ Internet Pass-Thru v2.0 and v2.1 on all platforms [S1][S2]
- **Remediation/Fix**: Download and apply the latest version, **IBM WebSphere MQ Internet Pass-Thru 2.1.0.3**, from the MS81: WebSphere MQ Internet Pass-Thru page [S1][S2]. The fix pack **2.1.0.3** (released 19 June 2017) includes APAR **IT8069** — "Updates to MQ Internet Pass-Thru for CVE-2017-1118" [S3].
- **Workarounds/Mitigations**: None known [S1].

A Japanese translation of the same bulletin is also available at `http://www.ibm.com/support/docview.wss?uid=swg22006790` [S2].
```

**Answer B:**
```text
The information you need is in the IBM Security Bulletin **swg22006580** (English) [S1], with a Japanese translation available at **swg22006790** [S2]. The bulletin is also referenced at the URL `http://www.ibm.com/support/docview.wss?uid=swg22006580` [S2].

Key details from the bulletin:

- **Summary**: When using the MQIPT SecurityManager, IP addresses that are not configured in the MQIPT security policy file with the `accept` and `resolve` socket permissions cause MQIPT to stop responding to connection attempts [S1].
- **CVEID**: CVE-2017-1118 [S1].
- **CVSS Base Score**: 3.7; Vector: `(CVSS:3.0/AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:N/A:L)` [S1].
- **Affected products**: IBM WebSphere MQ Internet Pass-Thru v2.0 and v2.1 on all platforms [S1].
- **Remediation**: Download and apply the latest version, **2.1.0.3**, from the MS81: WebSphere MQ Internet Pass-Thru page [S1].
- **Workarounds**: None known [S1].

The bulletin was published on **26 July 2017** [S1].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

### `P15_60`

**Question:**
```text
Help with Security Bulletin: Vulnerability in Diffie-Hellman ciphers affects IBM WebSphere MQ Telemetry (CVE-2015-4000)

I need to understand details regarding Security Bulletin: Vulnerability in Diffie-Hellman ciphers affects IBM WebSphere MQ Telemetry (CVE-2015-4000). Where can I find this information?
```

**Answer A:**
```text
The information is available in the IBM Security Bulletin titled **"Vulnerability in Diffie-Hellman ciphers affects IBM WebSphere MQ Telemetry (CVE-2015-4000)"** [S1]. The bulletin can be accessed at the URL referenced in the related Predictive Customer Intelligence bulletin:  
`http://www-01.ibm.com/support/docview.wss?uid=swg21958984` [S3].

The bulletin itself provides the full details, including:
- **Vulnerability description**: The Logjam attack on TLS connections using Diffie-Hellman (DH) key exchange, with CVSS Base Score 4.3 [S1].
- **Affected products and versions**: IBM WebSphere MQ 7.1.0.6 and earlier, 7.5.0.5 and earlier, and 8.0.0.2 and earlier [S1].
- **Remediation/fixes**: Disabled by default in WebSphere MQ 8.0.0.3 and later, 7.5.0.6 and later, and 7.1.0.7 and later (with interim APAR IT11660) [S1].
- **Workaround/mitigation**: Restrict ciphersuites used by the Java runtime, or configure the Telemetry (MQXR) service to accept only NSA Suite B algorithms by adding `com.ibm.jsse2.suiteB=128` to the `java.properties` file [S1].
```

**Answer B:**
```text
The information you need is in the **IBM Security Bulletin: Vulnerability in Diffie-Hellman ciphers affects IBM WebSphere MQ Telemetry (CVE-2015-4000)**, available at IBM support document **swg21958984** [S1]. This bulletin is also referenced as the relevant source for WebSphere MQ Telemetry in the Predictive Customer Intelligence bulletin [S4].

Key details from the bulletin [S1]:

- **Vulnerability**: The Logjam Attack on TLS connections using the Diffie-Hellman (DH) key exchange protocol affects the IBM WebSphere MQ Telemetry (MQXR) service [S1].
- **CVE ID**: CVE-2015-4000 [S1].
- **Description**: The TLS protocol could allow a remote attacker to obtain sensitive information due to failure to properly convey a DHE_EXPORT ciphersuite choice. An attacker could use man-in-the-middle techniques to force a downgrade to 512-bit export-grade cipher, potentially recovering the session key and modifying traffic [S1].
- **CVSS Base Score**: 4.3; CVSS Vector: (AV:N/AC:M/Au:N/C:P/I:N/A:N) [S1].
- **Affected products and versions**:
  - IBM WebSphere MQ 7.1.0.6 and earlier maintenance
  - IBM WebSphere MQ 7.5.0.5 and earlier maintenance
  - IBM WebSphere MQ 8.0.0.2 and earlier maintenance [S1]
- **Remediation/Fixes**:
  - The affected ciphersuites are disabled completely or disabled for small key sizes in the Telemetry MQXR service by default in IBM WebSphere MQ 8.0.0.3 and later fix packs, and in 7.5.0.6 and later fix packs (interim APAR IT11660), and in 7.1.0.7 and later fix packs (interim APAR IT11660) [S1].
- **Workaround/Mitigation**: Restrict the ciphersuites used by the Java runtime in the Telemetry (MQXR) service. For example, configure the service to only accept NSA Suite B cryptographic algorithms by adding `com.ibm.jsse2.suiteB=128` to the `java.properties` file under `../mqxr/config` in the IBM WebSphere MQ installation [S1].

The bulletin also notes that the vulnerability was reported to IBM by the WeakDH team at https://weakdh.org [S1]. A Japanese translation is available at document swg21959903 [S1][S2].
```

**Reviewer Preference:** `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`  
**Notes:** `______________________________`

---

## Identical Answer Pairs (same text in both arms)

### `P15_05` (identical)
```text
How to Create an Application with the the Websphere Adapter for Flat File using Hex05 delimeter?

How to Create an Application with the the Websphere Adapter for Flat File using Hex05 delimeter? 
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_07` (identical)
```text
CQWEB  can\'t retrieve repository dropdown list options in RedHat Linux, how to deal with it ?

I setup a cq demo env in redhat linux with oracle database, CQ 7.1.2, LRKS 8.1.3,  Linux CQ client can login CQ as the following picture 1, but CQWEB login page can't retrieve the repository dropdown list options as the following picture 2.  I used cqreg to register CQ database:

cqreg add_dbset -v ORAC...
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_15` (identical)
```text
JD Edwards Adapter supported in BPM 8.5.6?



Hi experts, I have a question about the support for the JD Edwards Adapter in BPM 8.5.6, because the Infocenter for BPM 8.5.6 doesn't have a detailed explanation for this adapter unlike infocenter for BPM 8.5.5, I just wondering which is the most current version of JD Edwards supported in this Adapter ?
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_17` (identical)
```text
Does Portal 6.1.x support Oracle 12c?



We are running Portal Server v6.1.0.6 and I need to know what the newest version of Oracle that is supported with the WPS 6.1.0.6?

Specifically, if Oracle 12c is not supported, what version of Oracle 11g is?
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_20` (identical)
```text
Why are replies going to the DLQ with reason 2189 MQRC_CLUSTER_RESOLUTION_ERROR

I have changed my cluster receiver to match the IP address used and now I am seeing replies in my DLQ with 2189 MQRC_CLUSTER_RESOLUTION_ERROR. The reply queue is on a different cluster which this qmgr is a member of. The reply message uses replytoqmgr and queue name. The qmgr should see the replytoqmgr in the cluster ...
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_23` (identical)
```text
BPM installation packages and deployment options

What is the difference between "Advanced" and "AdvancedOnly" options for BPM deployment environment? What is the difference between "BPM Advanced" and "BPM Advanced - Process Server" installation images?
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_26` (identical)
```text
Help with Security Bulletin: IIB is affected by WebAdmin Session Timeout vulnerability (CVE-2017-1693)

I need to understand details regarding Security Bulletin: IBM Integration Bus is affected by WebAdmin Session Timeout vulnerability (CVE-2017-1693). Where can I find this information? 
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_28` (identical)
```text
Rules view statistics shows no statistics



We converted the single RulesMgrSvr in a cluster and added a second RulesMgrSvr member on another node.

The rules console on the first node works fine.

On the second member view statistics fails, no statistics or error messages are shown
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_29` (identical)
```text
BPM AppTarget startup hangs during startup



During startup of the apptarget, JVM hangs with the following messages

[9/8/14 14:11:01:709 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W - The system has been waiting for the group replication lock to be released for the last 10 minutes. [9/8/14 14:11:32:810 CDT] 00000022 ThreadMonitor W WSVR0605W: Thread "s...
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_30` (identical)
```text
Why Summarization and pruning are failing with SQL Error Code = -4220 on AIX_LPAR table?

Summarization and pruning are failing with SQL Error Code = -4220 on AIX_LPAR table.  What's the fix?

```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_38` (identical)
```text
Need support info for ITCAM and WAS 8.5.5.x monitoring

What ITCAM for AD/WAS versions and maintenance levels support monitoring of WAS 8.5.5.x?

```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_42` (identical)
```text
Why am I getting StaleConnectionException on WebSphere side while Oracle is throwing 'OALL8 is in an inconsistent state'?

In the WebSphere Application Server SystemOut.log file we see this message:

ConnectionEve A J2CA0056I: TheConnection Manager received a fatal connection error from the Resource Adapter for resource jdbc/<data source name>. The exception which was received is com.ibm.websphere...
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_43` (identical)
```text
Does Portal 6.1.x support Oracle 11g?



We are running Portal Server v6.1.0.6 and I need to know what the newest version of Oracle that is supported with the WPS 6.1.0.6?

Specifically, What version of Oracle 11g is?
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_46` (identical)
```text
Why the exception "BO Service is not supported or disabled in this profile" when trying to publish from IID to a local Process Server?

When trying to publish a project from IBM Integration Designer (IID) to the local Process Server, it fails with error ADMA5014E in SystemOut.log. The FFDC log is showing exception of BO Service is not supported or disabled in this profile; Trace:

FFDC Exception:j...
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_48` (identical)
```text
How to define shared libraries for ODM ruleApps on WAS traditional?

What is the proper way to define a shared lib for RuleApps without giving up the isolated mode of the XU resource adapter? Is it "works as designed" that isolating of the XU prevents the resource adapter from seeing shared lib classes from other classloaders? 
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_49` (identical)
```text
Why is OCR is putting multiple lines on one line?

I am running an APT application, and multiple detail lines are getting put on a single line within my .TXT file.  Is there something I can do about this? 
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```

### `P15_50` (identical)
```text
BPM v8012 is compatible with oracle 12c or 11.2.0.4?

Does anyone know if BPM v8012 is compatible with Oracle 12c or 11.2.0.4? 
```
**Shared answer:**
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.
```
