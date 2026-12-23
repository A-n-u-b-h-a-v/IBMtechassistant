# Phase 16B Blinded 19-Pair Review Packet (`P0_en_partial` v1 vs v2, `dev60`)

**Instructions:**
- Targeted development regression packet covering **all 19 partial-routed `dev60` rows** (randomly swapped **Answer A** vs **Answer B** per row).
- **Includes the exact verbatim packed source excerpts** supplied to the writer & judge, so reviewers can check applicability/overgeneralization directly.
- No prompt-version names, benchmark labels, reference answers, or judge scores are included.
- Restricted key stored separately under `reports/evaluation/.review_keys/`.
- For each item, judge: (1) winner (`A_better | B_better | tie_both_good | tie_both_bad | tie_unclear`), (2) unsupported claim / overgeneralization / missing prerequisite in A (`no | yes`), (3) same for B (`no | yes`), and (4) usefulness retained (`yes | partial | no`).

---

## `P16B_01`

### Question
```text
DataPower remote log targets, tracking efficieny

How can I track the efficiency of my log target (remote endpoint)? 
```

### Answer A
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

### Answer B
```text
**Verified from excerpts:**
- The WebGUI **Status > Log Targets** menu can be used to **confirm or count dropped log events** from a log target [S7].
- For NFS log targets, diagnosing load/efficiency involves reviewing the DataPower configuration and **packet-captures for NFS log target traffic**, plus **NFS server resource usage graphs (I/O, network, CPU)** [S1].
- A log target **status provider** exists, but in one APAR it did not capture hold memory from Identical Event Detection, so the reported status memory value was **always too low** in that scenario [S4].

**Conditional guidance / prerequisites:**
- If using a **syslog-ng (TCP)** log target and the remote target is unreachable, tune the syslog-ng configuration, consider using **syslog (UDP)** instead, avoid excessive rate limits/extraneous targets, and consider a **high-availability or load balancer** solution for the remote syslog-ng server [S3].
- If a **syslog-tcp** destination is unavailable, CPU may rise due to excessive connection attempts; a fix adds **tuning parameters to reduce syslog retries** (available in 7.1.0.16, 7.2.0.14, 7.5.0.7, 7.5.1.6, 7.5.2.4, 7.6.0.0) [S5].
- If an **archive mode upload** log target cannot reach its remote target, **disable log targets that cannot reach their configured remote target** to avoid buildup of log files and ramdisk exhaustion [S2].
- If the **NFS server is unreliable**, avoid write operations on NFS volumes; for logging targets, choose a **different log target type** (e.g., log to local hard-disk files with rotation or FTP upload) [S6].

**Limitations / unconfirmed applicability:**
- The excerpts do not provide a dedicated "efficiency" metric, performance counter, or monitoring command for remote log targets; the only direct tracking mechanism identified is the **dropped-event count in Status > Log Targets** [S7].
- The log target status provider may **under-report memory** in certain Identical Event Detection + syslog-tcp scenarios, so status values may not be a reliable efficiency indicator in that case [S4].
- S1 describes a **behavior change in DataPower 7.0+** for NFS log targets (asynchronous API, open/close per write) and recommends reducing the number of NFS log targets/consolidating to the default domain; it is not a general efficiency tracking method [S1].
- The fixes in S2, S5, and S6 are **version-specific** (e.g., S2 fix in 6.0.0.16, 6.0.1.12, 7.0.0.9, 7.1.0.6, 7.2.0.2; S5 fix in 7.1.0.16, 7.2.0.14, 7.5.0.7, 7.5.1.6, 7.5.2.4, 7.6.0.0; S6 reported release 4.0.2, fixed in next major release) and may not apply to your version [S2][S5][S6].
- No excerpt provides a compatibility matrix or exact monitoring tool covering all log target types.
```

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21977295.txt, CAUSE)
Title: IBM NFS log target behaviour changed with DataPower release 7.0 - United States

Text:
DataPower; NFS; logging; log target; performance TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Why may I see increased load on my NFS servers after having upgraded to DataPower release 7.0 or later? 

CAUSE
Prior to release 7.0, a slow NFS server could cause unspecified general delays to other services on a device. A NFS server that dropped off the network could lead to an unplanned restart of the device when too many simultaneous write calls were waiting on a response from the NFS server. The overall impact on DataPower devices from unstable NFS impacted a number of users. 

Prior to release 7.0, a NFS log target created or opened a file on the NFS mount for append under the following conditions:
- When the log target was first created
- When the log target was modified
- When the file hits the configured maximum size

In between those conditions, the log target would keep the file open and write each distinct log message to the end of the file. The DataPower NFS code batched the write operations before the messages were sent to the network. The open/write/close call was all be done by the shared main task. 

In 7.0, the NFS log target was changed to use an asynchronous API to a dedicated NFS task. Each call to the API opens and closes the file before and after each write operation. The calls are no longer done within the shared main task but by the dedicated NFS task. The log target attempts to batch some of the write operations before calling the API.


DIAGNOSING THE PROBLEM
Review your DataPower configuration and packet-captures in regards to NFS log target traffic and also your NFS Server resource usage graphs (e.g. I/O, network, CPU).



RESOLVING THE PROBLEM
If you are affected, IBM Support recommends to reduce the number of NFS log targets on the device. Users can consolidate logging to NFS targets to the default domain as opposed to logging events in each domain individually.

---

[S2] (swg1IT09552.txt, Overview)
Title: IBM IT09552: ARCHIVE MODE LOG TARGET MAY CONSUME TEMPORARY SPACE IF REMOTE SERVER IS DOWN - United States

Text:
  FIXES ARE AVAILABLE
Fix packs for DataPower B2B Appliance version 6.0 [http://www-01.ibm.com/support/docview.wss?uid=swg24034956]
Fix packs for DataPower Integration Appliance version 6.0 [http://www-01.ibm.com/support/docview.wss?uid=swg24034957]
Fix packs for DataPower B2B Appliance version 6.0.1 [http://www-01.ibm.com/support/docview.wss?uid=swg24036409]
Fix packs for DataPower Integration Appliance version 6.0.1 [http://www-01.ibm.com/support/docview.wss?uid=swg24036410]
Fix packs for DataPower B2B Appliance version 7.0 [http://www-01.ibm.com/support/docview.wss?uid=swg24037487]
Fix packs for DataPower Integration Appliance version 7.0 [http://www-01.ibm.com/support/docview.wss?uid=swg24037488]
Fix packs for DataPower Gateway version 7.1 [http://www-01.ibm.com/support/docview.wss?uid=swg24038524]
Fix packs for DataPower Gateway version 7.2 [http://www-01.ibm.com/support/docview.wss?uid=swg24039783]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  If Log Target with Archive Mode Upload cannot reach its remote
   target it will continue to Log files to be sent. Currently the
   Log Target will only mark the oldest file as '.unsent' without
   cycling through any other files, if any. This may cause, over
   time a buildup of Log Files associated with this target until
   the Remote Target is brought back up.
   
   
    
   
   

LOCAL FIX
 *  Disable Log Targets that cannot reach their configured remote
   target. No functionality is lost when disabling the object when
   the remote target is down because the Log Targets cannot upload
   any data.
   
   
    
   
   

PROBLEM SUMMARY
 *  Affected is the use of Log Target with archive mode upload.
   
   The fix will ensure that even if the upload of the file has
   failed the file will be renamed to '.unsent'.
   
   
    
   
   

PROBLEM CONCLUSION
 *  There can be loss of log data if the remote server is down for
   an extended period of time. The fix will prevent the ramdisk
   from becoming full.
   
   The fix is available in 6.0.0.16, 6.0.1.12, 7.0.0.9, 7.1.0.6 and
    7.2.0.2.
   
   For a list of the latest fix packs available, please see:
   http://www-01.ibm.com/support/docview.wss?uid=swg21237631 [http://www-01.ibm.com/support/docview.wss?uid=swg21237631]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT09552
   
   
 * REPORTED COMPONENT NAME
   DATAPOWER
   
   
 * REPORTED COMPONENT ID
   DP1234567
   
   
 * REPORTED RELEASE
   710
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2015-06-18
   
   
 * CLOSED DATE
   2015-08-25
   
   
 * LAST MODIFIED DATE
   2015-09-01
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

MODULES/MACROS
 *  NONE
   0
   
   
    
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   DATAPOWER
   
   
 * FIXED COMPONENT ID
   DP1234567
   
   

APPLICABLE COMPONENT LEVELS
 * R720 PSY
   UP

---

[S3] (swg21502873.txt, CAUSE)
Title: IBM WebSphere DataPower SOA Appliance may consume internal resources if syslog-ng log target is unreachable on Firmware 4.0.2 or earlier - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 If a syslog-ng log target becomes unavailable, the IBM WebSphere DataPower SOA Appliance internal resources may be consumed when running Firmware 4.0.2 or earlier. 

SYMPTOM
If a DataPower appliance is reporting an unexpectedly high level of internal resources is being consumed, has an unexpected restart, or the appliance becomes unresponsive when a remote syslog-ng log target has become unavailable, then this may be the possible cause.


CAUSE
Syslog-ng uses TCP for "more" reliable connections and syslog uses UDP in a "fire-and-forget" manner.


When using syslog-ng, if excessive amounts of log entries are generated, multiple syslog-ng log targets, or a high rate limit is used, then internal resources may be consumed while trying to connect using the TCP protocol when the remote syslog-ng target server is unreachable over the network.


ENVIRONMENT
This may be seen when using an IBM WebSphere DataPower SOA Appliance with a remote syslog-ng server and configuring excessive log targets to the same remote syslog-ng server, a high rate-limit, or excessive number of log messages to be sent. 

If the remote syslog-ng server goes down or becomes unreachable over the network, the DataPower appliance can consume internal resources while trying to send these many log messages using TCP and while waiting to time out.


DIAGNOSING THE PROBLEM
If the DataPower appliance encounters a resource issue when a syslog-ng target is simultaneously unreachable, tune the syslog-ng configuration as appropriate.



RESOLVING THE PROBLEM
There are multiple ways to resolve and work around this issue if encountered. 

 * One of the problem resolutions is to use Firmware 5.0.0 or later. 
 * Consider using the syslog (UDP) log target instead of syslog-ng (TCP). 
 * Be sure to test/tune your environment to use reasonable resources that might get overwhelmed if the syslog-ng server has an outage. Avoid misconfiguration such as excessive rate limits, extraneous log targets, and excessive log messages to be sent. 
 * Consider some sort of high-availability or load balancer solution for the remote syslog-ng to protect against outages.
   


You can find more information about DataPower Support and search for other technotes by using our Support Portal. [http://www.ibm.com/support/entry/portal/Overview/Software/WebSphere/WebSphere_DataPower_SOA_Appliances]

---

[S4] (swg1IT24941.txt, Overview)
Title: IBM IT24941: A LOG TARGET STATUS MEMORY VALUE IS NOT CORRECT, ALWAYS BEING TOO LOW - United States

Text:
 SUBSCRIBE TO THIS APAR
By subscribing, you receive periodic emails alerting you to the status of the APAR, along with a link to the fix after it becomes available. You can track this item individually or track all items by product.

Notify me when this APAR changes.

Notify me when an APAR for this component changes.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  The user observed slowly increasing memory usage but struggled
   to pinpoint which part of configuration or traffic caused this.
   It turned out that having log target Identical Event Detection
   enabled, especially in combination with log target type
   syslog-tcp, did hold memory for a long time, as in this
   specific scenario many unique log records got created and where
   hold even beyond the Identical Event Detection timeout.
   It turned out this part of hold memory is not captured in the
   log target status provider, so customer could not pinpoint this
   specific log target to be the driver.
   
   
    
   
   

LOCAL FIX
 *  Either shortly disable/enable the log target object to reclaim
   hold memory,
   or do not use Identical Event Detection (a preferred practice
   anyway to safe resources on DataPower),
   or more specifically don't use Identical Event Detection if the
   log target type is syslog-tcp.
   
   
    
   
   

PROBLEM SUMMARY
 *  The logging target status might not reflect actual memory used.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Fix is available in 7.5.0.16, 7.5.1.15, 7.5.2.15, 7.6.0.8 and
   7.7.1.1
   For a list of the latest fix packs available, please see:
   http://www-01.ibm.com/support/docview.wss?uid=swg21237631 [http://www-01.ibm.com/support/docview.wss?uid=swg21237631]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT24941
   
   
 * REPORTED COMPONENT NAME
   DATAPOWER
   
   
 * REPORTED COMPONENT ID
   DP1234567
   
   
 * REPORTED RELEASE
   720
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2018-05-03
   
   
 * CLOSED DATE
   2018-07-17
   
   
 * LAST MODIFIED DATE
   2018-07-25
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   DATAPOWER
   
   
 * FIXED COMPONENT ID
   DP1234567
   
   

APPLICABLE COMPONENT LEVELS

---

[S5] (swg1IT19589.txt, Overview)
Title: IBM IT19589: LOG TARGETS WITH UNAVAILABLE SYSLOG-TCP DESTINATIONS MIGHT CAUSE HIGH CPU DUE TO EXCESSIVE TCP CONNECTION ATTEMPTS - United States

Text:
  FIXES ARE AVAILABLE
Fix packs for DataPower Gateway version 7.1 [http://www-01.ibm.com/support/docview.wss?uid=swg24038524]
Fix packs for DataPower Gateway version 7.2 [http://www-01.ibm.com/support/docview.wss?uid=swg24039783]
Fix packs for DataPower Gateway version 7.5 [http://www-01.ibm.com/support/docview.wss?uid=swg24041543]
Fix packs for DataPower Gateway version 7.5.1 [http://www-01.ibm.com/support/docview.wss?uid=swg24042194]
Fix packs for DataPower Gateway version 7.5.2 [http://www-01.ibm.com/support/docview.wss?uid=swg24042699]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  When the destination server for a syslog-tcp log target is
   unavailable, the CPU on the DataPower Gateway might rise
   dramatically due to excessive syslog-tcp connection attempts.
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  Many syslog-tcp targets going to a remote syslog server which
   is down might rise DataPower CPU usage.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Add tuning parameters to sylog-tcp logging targets to allow
   customers to reduce the syslog retries to the syslog server
   Fix is available in
   7.1.0.16, 7.2.0.14, 7.5.0.7, 7.5.1.6, 7.5.2.4 and 7.6.0.0
   For a list of the latest fix packs available, please see:
   http://www-01.ibm.com/support/docview.wss?uid=swg21237631 [http://www-01.ibm.com/support/docview.wss?uid=swg21237631]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT19589
   
   
 * REPORTED COMPONENT NAME
   DATAPOWER
   
   
 * REPORTED COMPONENT ID
   DP1234567
   
   
 * REPORTED RELEASE
   710
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2017-03-07
   
   
 * CLOSED DATE
   2017-03-28
   
   
 * LAST MODIFIED DATE
   2017-11-09
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

MODULES/MACROS
 *  0
   
   
    
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   DATAPOWER
   
   
 * FIXED COMPONENT ID
   DP1234567
   
   

APPLICABLE COMPONENT LEVELS
 * R752 PSY
   UP

---

[S6] (swg1IC81824.txt, Overview)
Title: IBM IC81824: DATAPOWER NFS WRITE OPERATIONS MIGHT NOT REPORT FAILURE WHEN PERFORMED AGAINST AN UNRELIABLE REMOTE NFS SERVER - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS FIXED IF NEXT.
    
   
   

ERROR DESCRIPTION
 *  DataPower write operations over the NFS protocol might not
   report internal write failures when performed against an
   unreliable remote NFS server.
   
   DataPower write operations can be compromised if the NFS server
   crashes, goes down, experiences slow performance or reboots
   while these write operations are in progress.
   
   Under these conditions, the RPC re-transmission sequence will
   end after a timeout, because the NFS Volumes in DataPower are
   soft-mounted.
   
   
    
   
   

LOCAL FIX
 *  Insure that your NFS server and the network connectivity to the
   NFS server are stable.   For situations, where several DataPower
   appliances are using the same unreliable NFS server, you may
   wish to investigate a High Availability NFS server solution.
   
   Until this is fixed, write operations on NFS Volumes (read-only
   volumes are not affected) should be avoided if the NFS Server is
   unreliable. The following alternatives can be chosen for the
   different uses of NFS in the appliance:
   
   - Logging targets: choose a different log target type for
   logging messages; for example, you may log the messages to the
   files in the hard-disk of the appliance and select a best fit
   archiving option, either rotation or upload using FTP (all
   appliance types)
   
   - B2B Gateway Archive Target: It is recommended to use FTP or
   SFTP  to upload the archive files to a remote data store. You
   can also select any other supported protocols; such as,  FTP,
   FTP over SSL, SFTP, HTTP, HTTPS, MQ, MQFTE or RAID.
   
   - NFS Destinations: for destinations used in any of the
   gateways, via Routing URL or stylesheet extensions, such as
   url-open(), you can select any other supported protocol
   available.
   
   
    
   
   

PROBLEM SUMMARY
 *  This will be fixed in the next major release.
   
   
    
   
   

PROBLEM CONCLUSION

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IC81824
   
   
 * REPORTED COMPONENT NAME
   DATAPOWER
   
   
 * REPORTED COMPONENT ID
   DP1234567
   
   
 * REPORTED RELEASE
   402
   
   
 * STATUS
   CLOSED FIN
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2012-03-06
   
   
 * CLOSED DATE
   2012-03-16
   
   
 * LAST MODIFIED DATE
   2012-03-16
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION

APPLICABLE COMPONENT LEVELS
 * R500 PSY
   UP

---

[S7] (swg21269136.txt, CAUSE)
Title: IBM DataPower off-device logging: a configuration example - United States

Text:
datapower; 7993; machine type 7993; logging; off device; off device logging; log target; off-device; syslog; debug log level; debug; log level TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 This technote gives an example of how to enable off-device logging on an IBM® WebSphere® DataPower® appliance. This can be very helpful when a debug log level is needed to help isolate a problem or monitor behavior over a long period of time or can be used in production environment as DataPower only keeps a limited number of log files (the default is 3 files) in the file system in a rotational basis. 

CAUSE
The DataPower device has a finite amount of space to hold larger than average log files or long term logging needs in production environment. 

It should be noted that if used while debugging at load or in a capacity issue, log events may be dropped. There is a prioritization of events within the device and client traffic always comes first. Log events dropped can be confirmed or counted from the Status>Log Targets menu in the WebGUI.


RESOLVING THE PROBLEM
Configure a server daemon to listen and capture the DataPower devices events. First, this example shows how to create the log target sending events to a syslog destination. The other examples listed below will have their own strong points to be considered depending on the problem scenario. 

 

Syslog: 

* The syslog protocol operates over UDP which has no guarantee on packet delivery - a fast fire and forget method. 

To create the new log target, go into the default domain: Objects > Log Targets 

Configure the log target with settings as follows from the WebGUI: 

 1. Name the log target 
 2. Select Target Type of syslog 
 3. Fill in the Local Identifier with a descriptive string that may be used by a remote recipient to identify this specific log target 
 4. Enter the Remote Host Address and the Remote IP Port as in the screen shot wherex.x.x.x is the IP address of the remote syslog server that listens on port 514 
 5. Take all other defaults



[/support/docview.wss?uid=swg21269136&aid=1] [/support/docview.wss?uid=swg21269136&aid=1]  

 

Under the Event Subscriptions tab, you can select all and debug as indicated here: 


[/support/docview.wss?uid=swg21269136&aid=2] [/support/docview.wss?uid=swg21269136&aid=2] 

 * 
 * 6. Generate log events in the DataPower by using some transactions, for example by saving the configuration from the WebGUI or running some test load into a domain.


Syslog-ng, will simply work over the TCP protocol to ensure the packet is delivered to the destination. The same consideration should be applied to a device under high load in that a log event could be dropped if not able to be wrote out to the network within time. 

 

NFS:
All NFS limitations apply from file size and permission settings. This is a more common approach using an NFS static mount to capture a log target and can allow for slightly more reliable messages to be logged. The limiting factor again is the speed of the network and NFS server response time. 

 

File type: 

Using a file type log target with a backup method as seen here:
[/support/docview.wss?uid=swg21269136&aid=3] [/support/docview.wss?uid=swg21269136&aid=3]
This will allow log events to quickly be written to a local file on the device's file system. Once the file reaches its set size a connection to the destination will upload the file from the device. This will upload with a unique time and date stamp on the uploaded file.

This is a useful method to capture sporadic problems. This is also useful for long running transactions that may span more than one file depending on device load.


HTTP service:
Finally a clever method that may be used in some senarios would be an HTTP service on the device.
Using an HTTP service configured in the following way,
[/support/docview.wss?uid=swg21269136&aid=4] [/support/docview.wss?uid=swg21269136&aid=4] 

Once the file type log is created in the logtemp:/// directory, a client browser or wget type client can easily retrieve the file from the device. 

This is very useful when there is no local or accessible remote log storage location to the device, due to firewall or network restrictions. 

This is also removing the limitation of the device dropping the log event should it not be able to write the log event to the network. 

Each of the above methods are very useful and work better in some scenarios than others depending on the network, load, problem, and information needed. This is intended to be a guide to help you decide which method would be best for your scenario.
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_02`

### Question
```text
Daylight Saving Time changes effect on CICS TS

How does the Daylight Saving Time (DST) time change affect CICS Transaction Server for z/OS and z/VSE (CICS TS)? I would like to know when DST begins and ends in my country, and if there are any actions that I will need to take for CICS when the time changes. 
```

### Answer A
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

### Answer B
```text
**Verified from excerpts:**
- After a DST/system time change, CICS time can be off by an hour because CICS local time and MVS system time are not synchronized; CICS only synchronizes the TIMER domain with MVS time at startup or when you enter a `PERFORM RESET` [S1].
- If you change the MVS system time-of-day at any time other than midnight while a CICS region is running, you should immediately enter `CEMT PERFORM RESET` (or `EXEC CICS RESETTIME`) to synchronize CICS time with system time — do not wait until midnight [S1].
- If CICS is down when the system time is changed, CICS time-of-day is reset automatically when CICS is brought back up [S1].
- With SIT parameter `AUTORESETTIME=YES`, CICS automatically issues a `PERFORM RESET` at the next local midnight if the CICS time differs from system time by more than 30 minutes [S1].
- With `AUTORESETTIME=NO` (or default), CICS does not automatically update the time-of-day and issues message `DFHAP1500` to indicate that a `CEMT PERFORM RESET` is required [S1].
- `CEMT PERFORM RESET` issues an MVS store clock (STCK) macro, obtains MVS time, and modifies it by the local time difference, synchronizing CICS LOCAL TIME with MVS SYSTEM TIME [S1].
- The CICSPlex SM (CPSM) CMAS and WUI server address spaces must also be synchronized; failure to do so can cause symptoms such as abend `AICG` or `BATCHREP` timeouts [S1].
- To verify synchronization, compare SYSLOG timestamps of MVS and CICS messages, or check the `DFHIC0801` message created at midnight [S1].
- After a DST change, CICS regions can hang during `CEMT SHUTDOWN` (with `DFHTM1781` and `ICWAIT`) if `CEMT PERFORM RESET` was not entered and `AUTORESETTIME` was not set to `IMMEDIATE` or `YES`; the resolving action is to cancel the hung region, and to avoid the problem enter `CEMT PERFORM RESET` before `SHUTDOWN` or set `AUTORESETTIME=IMMEDIATE` or `YES` [S2].
- For CMASs, set `AUTORESETTIME=IMMEDIATE`, or use `CEMT PERFORM RESET` / `EXEC CICS RESETTIME` in the CMAS, or recycle the CMAS when the runtime processor clock is updated [S3].
- For CPSM RTA definitions, sites using local daylight saving time (LDST) must modify the appropriate CPSM definitions twice a year (daylight savings `YES` when LDST is in effect, `NO` when standard time is in effect); if the `PERIODEF` uses timezone `'A'`, check the daylight savings `Y/N` in the `CMASD` and `CICSSYS` views; if the `PERIODEF` uses a timezone other than `'A'`, the daylight savings indicator has no effect and standard time is used [S4].
- After changing the system time to adjust for LDST, use the `PERFORM RESETTIME` command in the CMAS, unless the CMAS was started with `AUTORESETTIME=YES` [S4].
- For the United States in 2007, DST began the second Sunday in March (11 March) and ended the first Sunday in November (4 November) [S5][S6].

**Conditional guidance / prerequisites:**
- Only enter `CEMT PERFORM RESET` / `EXEC CICS RESETTIME` after confirming that the MVS system time-of-day has actually been changed and that the CICS region is running; if CICS is down, no manual reset is needed because startup resets the time automatically [S1].
- If `AUTORESETTIME=YES` is set, CICS will auto-reset at the next local midnight only if the time difference is greater than 30 minutes; if immediate synchronization is required, still enter `CEMT PERFORM RESET` [S1].
- If `AUTORESETTIME=NO` or default, expect `DFHAP1500` and enter `CEMT PERFORM RESET` [S1].
- Before issuing `CEMT SHUTDOWN` after a DST change, enter `CEMT PERFORM RESET` or ensure `AUTORESETTIME=IMMEDIATE` or `YES`; if a region is already hung (e.g., `ICWAIT` with `DFHTM1781`), cancel the hung region [S2].
- For CMASs, if `AUTORESETTIME=IMMEDIATE` is not set, use `CEMT PERFORM RESET` / `EXEC CICS RESETTIME` in the CMAS or recycle the CMAS after the runtime processor clock is updated [S3].
- For CPSM RTA definitions, the daylight savings indicator check applies only if the `PERIODEF` uses timezone `'A'`; for other timezones, the indicator has no effect [S4].

**Limitations / unconfirmed applicability:**
- The excerpts do not provide DST start/end dates for any specific country other than the United States for 2007 (second Sunday in March, first Sunday in November) [S5][S6]; no information is provided for the user's country or for the current year.
- The excerpts do not provide z/VSE-specific guidance; they focus on CICS TS for z/OS and CICSPlex SM (CPSM) [S1][S2][S3][S4].
- Excerpt [S6] concerns TXSeries (CICS/Encina on UNIX/Windows), not CICS TS for z/OS or z/VSE; it states that DST changes do not affect TXSeries directly and that no DST fixes are needed for TXSeries CICS/Encina [S6], but its applicability to CICS TS z/OS/z/VSE is unconfirmed.
- The excerpts do not provide an exhaustive version/compatibility matrix; product versions mentioned include z/OS 5.1, 4.2, 4.1, 3.2, 3.1 [S4] and release strings in [S1][S2][S3], but no complete list.
- The excerpts do not state that CICS TS "does not support" DST or that no action is needed; they describe required synchronization actions [S1][S2][S3][S4].
```

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21109779.txt, CAUSE)
Title: IBM Time difference between CICS and z/OS after daylight saving time - United States

Text:
DST; daylight saving time ; hour difference ; time different ; switch ; spring forward ; fall back ; fallback springforward IC 0801 DFHIC0801 MSGDFHIC0801 ; not matching ; 5655S9700 R660 660 R600 600 HCI6600 R670 670 R700 700 HCI6700 5655-S97 5655S97 ; 5655Y0400 R680 680 R800 800 HCI6800 R690 690 R900 900 HCI6900 R700 700 R000 000 HCI7000 R710 710 R100 100 HCI7100 5655Y0401 5655-Y04 5655Y04 KIXINFO TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Following the MVS or z/OS time change for daylight saving time, there is a time difference between the z/OS and CICS messages. You expected CICS to pick up the MVS time change at the next midnight boundary. But it did not, the CICS time was still off by an hour. You would like to know why CICS did not to pick up the time correctly. 

CAUSE
The problem you are experiencing is caused by a mismatch between the CICS LOCAL TIME and the MVS SYSTEM TIME. The 'local time' CICS generally obtains and stores at specific times of day (such as midnight) is a time internal to CICS and does not result in the MVS STCK being issued, so the CICS and MVS times are not synchronized at this point.

The only time everything within CICS (especially the TIMER domain) gets synchronized with the MVS time is at startup or when you enter a PERFORM RESET. It is true that CICS obtains the local time and stores it at various times, but the TIMER domain is not one of the places that updates the local time. So, a component, such as MSGUSR, that uses the TIMER domain will be using a different time, (the CICS local time) from the MVS time until you reset the time or recycle the CICS region. 

CICS will not automatically issue the PERFORM RESET if you do not have the system initialization table (SIT) parameter AUTORESETTIME set to YES.

RESOLVING THE PROBLEM
If you change the MVS system time-of-day at any other time than midnight and you have a CICS region running, then you should immediately enter a CEMT PERFORM RESET [https://www.ibm.com/support/knowledgecenter/SSGMCP_5.4.0/reference/transactions/dfha7my.html] (or EXEC CICS RESETTIME) command to synchronize the CICS time-of-day with the system time-of-day. You should not wait until midnight to synchronize the CICS and system time-of-day. If CICS is down when you change the system time-of-day then the CICS time-of-day will be reset automatically when you bring CICS back up. 

If you set the CICS SIT parameter AUTORESETTIME [https://www.ibm.com/support/knowledgecenter/SSGMCP_5.4.0/reference/sit/dfha2_autoresettime.html] to YES, CICS automatically issues a PERFORM RESET command to synchronize the CICS time-of-day with the system time-of-day at the next local midnight. That is, if the CICS time-of-day differs from the system time-of-day by more than 30 minutes. So, if you reset the MVS system time just before midnight then you will not have to enter CEMT PERFORM RESET in your CICS regions. 

If you set the CICS SIT parameter AUTORESETTIME to NO or let it default to NO, CICS does not automatically update the CICS time-of-day. CICS issues message DFHAP1500 [https://www.ibm.com/support/knowledgecenter/SSGMCP_5.4.0/reference/messages/cics-messages/DFHAP/DFHAP1500.html] to indicate that a CEMT PERFORM RESET command is required to synchronize the CICS time-of-day with the system time-of-day. 

When you enter the CEMT PERFORM RESET, CICS issues an MVS store clock (STCK) macro to obtain the MVS time and then modifies this by the local time difference, if any, thus synchronizing the CICS LOCAL TIME with the MVS SYSTEM TIME. Whenever you alter the MVS time, entering the CEMT PERFORM RESET will ensure that all your applications will receive the correct time by telling CICS to obtain the new MVS system time and update its local (internal) time.

The system time-of-day and CICS time-of-day need to be synchronized on your CICSPlex SM (CPSM) CMAS and WUI server address spaces as well. Failure to do so could result in symptoms such as abend AICG [http://www.ibm.com/support/docview.wss?uid=swg21047521] or BATCHREP commands receiving timeout [http://www.ibm.com/support/docview.wss?uid=swg21254132]. 

To verify if CICS is using the correct time, you can look at the SYSLOG. If the time stamps of the MVS messages do not coincide with the time stamps of the CICS messages, then they are out of sync. Another option could be to check the DFHIC0801 [https://www.ibm.com/support/knowledgecenter/SSGMCP_5.4.0/reference/messages/cics-messages/DFHIC/DFHIC0801.html] message created at midnight. You will see a DFHIC0801 message anytime the CICS local date and time is altered, such as: 

 * at midnight when the MVS system time-of-day is reset to zero 
 * at PERFORM RESET or recycle time when CICS local time-of-day and MVS system time-of-day are synchronized

RELATED INFORMATION
 Daylight Saving Time changes effect on CICS TS [https://developer.ibm.com/answers/questions/177632/daylight-saving-time-changes-effect-on-cics-ts/]




PRODUCT ALIAS/SYNONYM
 CICS/TS CICS TS CICS Transaction Server

---

[S2] (swg21379964.txt, CAUSE)
Title: IBM DFHTM1781 and CEMT SHUTDOWN task hangs after a time change - United States

Text:
HANGs ; hung ; WAIT; CESD; ICWAIT CEMT ; DFHTM1781 TIME CHANGE; DAYLIGHT SAVINGS TIME ; DST; SHUTdown ; termination ; 5655M1500 R640 640 R400 400 HCI6400 R650 650 R500 500 HCI6500 5655-M15 5655M15 5655S9700 R660 660 R600 600 HCI6600 5655-S97 5655S97 5655S9700 R670 670 R700 700 HCI6700 5655-S97 5655S97 5655Y0400 R680 680 R800 800 HCI6800 5655-Y04 5655Y04 kixinfo TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 After the daylight saving time (DST) change, some of your CICS regions come down normally while others hang. In the hanging regions, the CEMT shutdown transaction is in an ICWAIT. There are also non-system transactions active, so the shutdown assist program has been invoked (CESD) and the job output contains message DFHTM1781. 

SYMPTOM
The CICS regions that come down normally do not have non-system tasks active.


CAUSE
The clocks have been set forward or back to adjust for Summer and Winter time, but CEMT PERFORM RESET was not entered and AUTORESETTIME was not set to IMMEDIATE or YES in the system initialization table (SIT). Therefore, the CICS time and the operating system time are out of sync.

RESOLVING THE PROBLEM
Cancel the hung region to bring it down.



To avoid this problem in the future, enter [http://publib.boulder.ibm.com/infocenter/cicsts/v3r2/index.jsp?topic=/com.ibm.cics.ts.doc/dfha7/transactions/cemt/dfha7my.html]CEMT PERFORM RESET [http://pic.dhe.ibm.com/infocenter/cicsts/v4r2/topic/com.ibm.cics.ts.systemprogramming.doc/transactions/cemt/dfha7my.html] before entering the SHUTDOWN command or set [http://publib.boulder.ibm.com/infocenter/cicsts/v3r2/topic/com.ibm.cics.ts.doc/dfha2/parameters/dfha2_autoresettime.html]AUTORESETTIME [http://pic.dhe.ibm.com/infocenter/cicsts/v4r2/topic/com.ibm.cics.ts.doc/dfha2/parameters/dfha2_autoresettime.html] in the SIT to IMMEDIATE or YES.


RELATED INFORMATION
#DFHTM1781 [http://pic.dhe.ibm.com/infocenter/cicsts/v4r2/topic/com.ibm.cics.ts.messages.doc/cics_mc/dfhtm/TM1781.html]




PRODUCT ALIAS/SYNONYM
 CICS/TS CICS TS CICS Transaction Server

---

[S3] (swg21047521.txt, CAUSE)
Title: IBM AICG and EYUCS0204W timeouts and CMAS hangs after daylight saving time change - United States

Text:
EYUCL0016I MSGEYUCL0016I AZI2 AZI9 AZI4 ABENDAZI2 ABENDAZI9 ABENDAZI4 XSWI LOCK EYU0CPLK EYU0CPFL EYU0CPRL EYU0CPRT LINKGONE ABENDAICG AICG COSD TERMINATE TERMINATION ; ETR SYSPLEX TIME ; ICE RTA000167294 MSGEYUCS0204W EYUCS0105E UNABLE TO ASSIGN LINKSET MRO RESET XLEV XSWI HANG HUNG WAIT WAITS DST ; daylight savings time change ; day light savings time; day-light savings time ; 5655S9700 R660 660 R600 600 HCI6600 R670 670 R700 700 HCI6700 5655-S97 5655S97 ; 5655Y0400 R680 680 R800 800 HCI6800 R690 690 R900 900 HCI6900 R700 700 R000 000 HCI7000 R710 710 R100 100 HCI7100 5655Y0401 5655-Y04 5655Y04 KIXINFO CPSM CPSMPDDB TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 You continually receive message EYUCS0204W for timeouts between systems after a process or time change. The CICSPlex SM address space (CMAS) might also hang during a subsequent shutdown request. You also receive an abend AICG (abendAIG) in method XSWI. 

CAUSE
The Sysplex external time reference (ETR) was changed to test a time change but the CMAS was not recycled, nor had a CICS PERFORM RESETTIME been issued. This situation resulted in message DFHIC00801 indicating the time change from 24.00.00 to 23.00.00.

Messages in the CMAS EYULOG began showing up with a timestamp of 00:00:00 as a result of retrieving the time from an EXEC CICS ASKTIME command.

The reason for the repeated EYUCS0204W timeouts every 10 minutes is due to a link timeout occurring and the receive link task LNMI being driven with a LOST_CONTACT status. CLMU will invoke CPRL to remove the link locally. CPRL will spawn a LPLK task to obtain the netlock and this LPLK task is in XSWX waiting to be posted to free the netlock. 

At the time of the dump, the spawning LNMI task had already ended and issued no exceptions or error messages. The only way the LNMI task can go away normally without calling CPFL to free the netlock is if CPRL determined that it needed to invoke CPRT as a method mode TRAN as a separate CICS task. Further investigation of the dump indicates that CPRL just past label REML_FIRE_CPRT did cause a new CICS task to run. CPRT issues a 15 interval delay out of XSWI. It can be seen that this task has been suspended for several hours due to the time change and no PERFORM RESETTIME being issued.

The CMAS JESMSGLG shows other tasks receiving abend AICG in method XSWI due to timeout because interval control is no longer functioning properly.

If the time interval had been processed correctly in the spawned LPRT task, CPRT would have eventually invoked CPFL to free the lock. CPFL simply invokes CPLK and the CMASDIR_LBADDR contains the CPLB_CPLK_ECB to be posted to satisfy the waiting CPLK task.

RESOLVING THE PROBLEM
Specify the CICS system initialization table (SIT) parameter AUTORESETTIME=IMMEDIATE [https://www.ibm.com/support/knowledgecenter/SSGMCP_5.4.0/reference/sit/dfha2_autoresettime.html] in your CMASs. Alternatively, do one of the following when the runtime processor clock is updated: 

 * Use the CEMT PERFORM RESET [https://www.ibm.com/support/knowledgecenter/SSGMCP_5.4.0/reference/transactions/dfha7my.html] or EXEC CICS RESETTIME [https://www.ibm.com/support/knowledgecenter/SSGMCP_5.4.0/reference/commands-spi/dfha8_performresettime.html] command in the CMAS
   
 * Recycle the CMAS

RELATED INFORMATION
 Daylight Saving Time changes effect on CICS TS [https://developer.ibm.com/answers/questions/177632/daylight-saving-time-changes-effect-on-cics-ts.html]




PRODUCT ALIAS/SYNONYM
 CICSPlex SM CICSPlexSM CPSM CP/SM

---

[S4] (swg21047584.txt, CAUSE)
Title: IBM RTAACTV RTADEF is pending active - United States

Text:
APACTV STATDEF DAYLGHTSV CSYSDEF 5655M1501 R100 R102 R310 5655-M15 5655M15 HCP3100 JCP3102 5655M1500 R320 R50M JCI650M 5655S9700 R600 R60M 5655-S97 5655S97 JCI660M R700 R70M JCI670M 5655Y0400 R800 R80M 5655-Y04 5655Y04 FMID JCI680M CPSM cpsmpddb TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 You find that the RTAACTV view displays a status of PENDING for a RTADEF associated with a PERIODEF even though the timezone and local time are current. The RTADEF status changes to ACTIVE exactly one hour later. 

CAUSE
Some locations around the world modify their time offset from GMT twice a year. Usually, the first change occurs in March or April, when local standard time (LST) is moved ahead by one hour, creating local daylight savings time (LDST). For locations in time zones Z through M, LDST is one hour farther ahead of GMT. For locations in time zones N through Y, LDST is one hour closer to GMT. In October or November, locations that use LDST usually change back to LST. Time in these locations then reverts to the standard difference from GMT.

For operation of CICSPlex SM, sites in locations that make use of LDST must modify the appropriate CICSPlex SM definition twice a year. This means indicating YES to daylight savings when LDST is in effect, and NO when LST is in effect. When the daylight savings indicator is NO, CICSPlex SM considers an entity in that time zone to be the normal number of hours from GMT. When the daylight savings indicator is YES, CICSPlex SM considers that entity to be one hour further ahead of GMT (than during standard time) for time zones Z through M, and one hour closer to GMT for time zones N through Y.

RESOLVING THE PROBLEM
If the PERIODEF uses timezone ' A ' , check the daylight savings time for Y or N in the CMASD view and the CICSSYS view for the region to ensure it is accurate.

If the PERIODEF uses a timezone other than 'A' , the daylight savings time indicator has no affect whatsoever. The standard time is used. For example, if the PERIODEF specifies timezone 'U' for EST and a start time of 08:00 and daylight savings time is in effect, and the PERIODEF is associated with a RTADEF, and the CLOCKxx member does not specify a timezone offset from GMT, then the RTADEF will not actually start until 09:00 as EST is used, not EDT.

Note: 

After changing the system time to adjust for LDST, you need to use the PERFORM RESETTIME [http://pic.dhe.ibm.com/infocenter/cicsts/v5r1/topic/com.ibm.cics.ts.systemprogramming.doc/commands/dfha8_performresettime.html] command in the CMAS. However, if the CMAS was started using the CICS system initialization table (SIT) parameter AUTORESETTIME=YES, the PERFORM RESETTIME is not required. 

RELATED INFORMATION
#RTA event occurs 1 hour too early [http://www.ibm.com/support/docview.wss?uid=swg21225432]


 


Cross reference information Segment Product Component Platform Version Edition Host Transaction Processing CICS Transaction Server z/OS 5.1, 4.2, 4.1, 3.2, 3.1 
PRODUCT ALIAS/SYNONYM
 CICSPlex SM CICSPlexSM CPSM CP/SM

---

[S5] (nas8N1018965.txt, RESOLVING THE PROBLEM)
Title: IBM Changes to Daylight Saving Time (DST) for 2007 - United States

Text:
DST TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Starting in 2007, Daylight Saving Time (DST) in the United States will start three weeks earlier and will end one week later. Although other countries change DST rules often, this is new for the United States. The change will take effect in March 2007 as part of the “Energy Policy Act of 2005.” 

RESOLVING THE PROBLEM
Starting in 2007, Daylight Saving Time (DST) in the United States will start three weeks earlier and will end one week later. Although other countries change DST rules often, this is new for the United States. The change will take effect in March 2007 as part of the Energy Policy Act of 2005. 

Below is a list of the most recent time zone values for the US time zones:

QN0400AST2.
QN0500EST3.
QN0600CST2.
QN0700MST3.
QN0800PST2.
QN0900AST2.
QN1000HAS2.

There are other shipped time zones (such as QN0600S, QN0700T, and QN0800U) that have the same offset and values as a US time zone; however, the text description is defined for use in another country. 

 


Cross reference information Segment Product Component Platform Version Edition Operating System IBM i 7.1 Operating System IBM i 6.1 
HISTORICAL NUMBER
 426030442

---

[S6] (swg21247794.txt, Overview)
Title: IBM Daylight Saving Time changes for TXSeries - United States

Text:
DST; time zone; timezone; daylight saving; daylight savings; date; time; DST2007 FLASH (ALERT)

ABSTRACT
 Information about how changes to Daylight Saving Time (DST) in 2007 may affect systems and applications, worldwide.
This explaination also applies to Leap events like Leap Seconds. 

CONTENT
A provision of the US Energy Policy Act of 2005 extends DST by four weeks, beginning in 2007. Several countries (Canada, Bermuda) are also implementing the same DST change; other countries are expected to make similar changes.
DST in 2007 begins the second Sunday in March (11 March) and ends the first Sunday in November (4 November). Systems or applications that process dates and times could be affected by this change. If not addressed, time and date calculations could be incorrect. 

 

How do I know if my systems could be affected? [/support/docview.wss?uid=swg21247794&amp;aid=1] Your systems are likely to be affected by this change, even if you are operating outside of the US. Date and time processing functions in systems and applications in countries implementing the new DST rules (U.S., Canada, Bermuda) are affected. Systems and applications in countries not implementing the DST changes could be impacted if they support users, transactions or applications originating in countries which are implementing the new DST rules. For example, scheduling or synchronizing problems may arise where systems make or check date or time stamps relating to transactions in other countries, or there may be difficulty in scheduling meetings.

[/support/docview.wss?uid=swg21247794&amp;aid=1] [/support/docview.wss?uid=swg21247794&amp;aid=1] What will happen if I fail to update my systems? [/support/docview.wss?uid=swg21247794&amp;aid=1] The Daylight Savings Time (DST) changes do not effect the TXSeries software directly. CICS and Encina use the system clock as the time source. The system clock format for UNIX is seconds since January 1, 1970 and for Windows it is seconds since January 1,1600. When time values are used by the software they are kept in the native OS format. Usage of this method eliminates problems with the transactional work performed. 
The area where problems will be seen is in the translation of the system clock time to human understandable format. Calls are made to the operating system routines to convert the system time into a format set by the local time zone and other formatting settings. The formatted time is used in the reports generated by the software. Appropriate software patches or fixes made available by the specific OS vendor are required for the reports to reflect the correct readable time. [/support/docview.wss?uid=swg21247794&amp;aid=1] [/support/docview.wss?uid=swg21247794&amp;aid=1] What do I need to do to protect my systems and applications? [/support/docview.wss?uid=swg21247794&amp;aid=1] Visit the web site of the vendor of the operating system hosting the TXSeries software and follow the recommended actions. [/support/docview.wss?uid=swg21247794&amp;aid=1] [/support/docview.wss?uid=swg21247794&amp;aid=1] DST fixes for TXSeries CICS and Encina [/support/docview.wss?uid=swg21247794&amp;aid=1] None. [/support/docview.wss?uid=swg21247794&amp;aid=1] [/support/docview.wss?uid=swg21247794&amp;aid=1] Where can I get more information? [/support/docview.wss?uid=swg21247794&amp;aid=1] Consolidated information on the impact of DST changes on IBM products is available at the following Web site: Change History 15 Nov 2006 Added external IBM DST link 26 Oct 2006 Initial publish date
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_03`

### Question
```text
Does DB2 DBMS implement NIST FIPS 140-2 validated cryptographic modules to provision digital signatures?



V-58159 - SV-72589r1_rule says "The DBMS must implement NIST FIPS 140-2 validated cryptographic modules to provision digital signatures." 
Does DB2 UDB version 8  implement NIST FIPS 140-2 validated cryptographic modules to provision digital signatures?
```

### Answer A
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The excerpts discuss DB2 UDB Version 8's use of FIPS 140-2 certified encryption modules (IBM Crypto for C, ICC) for data encryption between clients and servers [S1], but they do not address whether DB2 UDB Version 8 implements FIPS 140-2 validated cryptographic modules specifically to provision digital signatures. No excerpt mentions digital signature provisioning in the context of DB2 UDB Version 8. Therefore, the specific requirement in V-58159 (provisioning digital signatures) is not supported by the provided evidence.
```

### Answer B
```text
**Verified from excerpts:**
- DB2 v8.x went out of support in April 2009 [S1].
- As of DB2 UDB Version 8 fixpak 7 (equivalent to DB2 UDB Version 8.2), DB2 is using IBM Crypto for C (ICC) on most platforms [S1].
- DB2 V8 Fixpak 7 through Fixpak 11 uses ICC 1.2.2 on AIX 32-bit and HP-UX PA-RISC 32-bit; ICC 1.2.1 on AIX 64-bit, HP-UX PA-RISC 64-bit, HP-UX IA64, Linux x86/x86-64/IA64, Linux for zSeries, Linux for POWER, Windows x86/IA64, and Solaris SPARC 64-bit; ICC 1.3.9 on Solaris x86-64 (DB2 V8.2 GA) [S1].
- DB2 V8 Fixpak 12 and later uses ICC 1.4.1 on AIX, HP-UX PA-RISC, Linux x86/x86-64, Linux for zSeries, Linux for POWER, Windows x86/x86-64, and Solaris SPARC; ICC 1.3.9 on HP-UX IA64, Linux IA64, and Windows IA64 [S1].
- DB2 uses encryption modules which are FIPS 140-2 certified (stated in the context of a session-ID man-in-the-middle attack discussion) [S1].
- Known problems with ICC 1.2.1/1.2.2 include severe performance hangs, an EGD (Entropy Gathering Daemon) hang bug, and symbol collisions with OpenSSL; DB2 V8 Fixpak 12 and later incorporates ICC 1.3.9 or 1.4.1, which fixes these problems [S1].
- The latest status of ICC conformance with FIPS 140-2 can be obtained from IBM's security standards page [S1].

**Conditional guidance / prerequisites:**
- Customers who need to operate in a FIPS 140-2 compliant environment should take into account the releases of ICC shipped by DB2 on different platforms and the compliance status of those releases with FIPS 140-2 [S1]. The excerpt does not state that every listed ICC version is validated; the specific ICC release/platform must be checked against the FIPS 140-2 validation list.
- If the user is on DB2 V8 Fixpak 7 through Fixpak 11 and encounters the known ICC 1.2.1/1.2.2 problems, upgrading to DB2 V8 Fixpak 12 or later (which incorporates ICC 1.3.9 or 1.4.1) is the indicated remedy [S1].
- Because DB2 v8.x went out of support in April 2009, any FIPS 140-2 compliance claim for DB2 v8 is historical and no longer supported [S1].

**Limitations / unconfirmed applicability:**
- The provided excerpts do not contain any statement that DB2 UDB Version 8 implements NIST FIPS 140-2 validated cryptographic modules specifically to **provision digital signatures**. [S1] addresses encryption modules and ICC versions, but does not mention digital signature provisioning or the V-58159 requirement.
- [S7] states that ClearQuest does not provide digital signature capability as defined by the guidelines, but that is a ClearQuest-specific statement and cannot be generalized to DB2.
- [S4] discusses IBMJCEFIPS 1.8 and SP186-4 digital signature requirements, but that is an IBM Java provider, not DB2 UDB v8.
- [S3], [S5], [S6], and [S8] discuss FIPS 140-2 for SKLM, IBM Spectrum Protect, Guardium Data Encryption, and IBM Security Directory Server respectively, not DB2 UDB v8.
- Therefore, the excerpts do not provide enough evidence to confirm that DB2 UDB Version 8 meets the V-58159 requirement for FIPS 140-2 validated cryptographic modules to provision digital signatures.
```

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21237078.txt, ANSWER)
Title: IBM DB2 UDB Version 8, v10.5 compliance with FIPS 140-2 standard - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 Is DB2 v8, v10.5 compliant to FIPS 140-2 ?. 

ANSWER

Is DB2 v10.5 compliant with FIPS 140-2?

Q: Is DB2 vulnerable to the problem described below?

V-58165 DBMS main in the middle attack [https://www.stigviewer.com/stig/database_security_requirements_guide/2015-06-23/finding/V-58165]

"One class of man-in-the-middle, or session hijacking, attack involves the adversary guessing at valid session identifiers based on patterns in identifiers already known. The preferred technique for thwarting guesses at Session IDs is the generation of unique session identifiers using a FIPS 140-2 approved random number generator. However, it is recognized that available DBMS products do not all implement the preferred technique yet may have other protections against session hijacking. Therefore, other techniques are acceptable, provided they are demonstrated to be effective. "

A: No because DB2 does not use session ids for authentication and thus not vulnerable to the attack described above. DB2 uses encryption modules which are FIPS 140-2 certified.

DB2 v8.x compliancy to FIPS 140-2

DB2 v8.x went out of support in April 2009.

What is ICC?

ICC (IBM Crypto for C) is a set of libraries from Tivoli® for performing encryption. As of DB2® Universal Database™ (DB2 UDB) Version 8 fixpak 7 (equivalent to DB2 UDB Version 8.2), DB2 is using ICC on most platforms.

Customers who need to operate in an environment that is compliant with FIPS 140-2 federal standard should take into account the releases of ICC that are shipped by DB2 on different platforms and the compliance status of those releases with FIPS 140.2.

Following is a list of platforms on which DB2 is using ICC for encryption of data flowing between clients and servers:

DB2 V8 Fixpak 7 through DB2 Fixpak 11: 
ICC Version 1.2.2 on platforms:
AIX 32 bit
HP-UX PA-RISC 32 bit
ICC Version 1.2.1 on platforms: 
AIX 64 bit
HP-UX PA-RISC 64 bit
HP-UX IA64
Linux x86, Linux x86-64, Linux IA64
Linux for zSeries
Linux for POWER
Windows x86 and IA64
Solaris SPARC 64 bit
ICC Version 1.3.9 on platforms:
Solaris x86-64 (DB2 V8.2 GA)

DB2 V8 Fixpak 12 and later: 
ICC Version 1.4.1 on platforms 
AIX
HP-UX PA-RISC
Linux x86 and x86-64
Linux for zSeries
Linux for POWER
Windows x86 and x86-64
Solaris SPARC
ICC Version 1.3.9 on platforms 
HP-UX IA64
Linux IA64
Windows IA64

Summary of known problems encountered in ICC 1.2.1/1.2.2:
There are a number of issues with DB2 and the ICC encryption libraries at levels prior to 1.3.9. The known problems are: 


 1. Severe performance problems where processes seem to hang, or take several minutes to run. 
 2. A bug in ICC code causes it to communicate with the OpenSSL EGD (Entropy Gathering Daemon) which under certain circumstances could hang 
 3. ICC symbols have not been namespaced and DB2 can end up with symbol collisions with OpenSSL code. This can also happen when multiple versions of ICC are used within the same process.


DB2 Version 8 Fixpak 12 and later incorporates IBM Crypto for C (ICC) version 1.3.9 or 1.4.1 cryptographic module which fixes these problems. 

 

Note: The latest status of ICC conformance with FIPS 140-2 standard can be obtained by referring to http://www.ibm.com/security/standards/st_evaluations.shtml [http://www.ibm.com/security/standards/st_evaluations.shtml]

RELATED INFORMATION
 FIPS PUB 140-2 [http://csrc.nist.gov/publications/fips/fips140-2/fips1402.pdf]

---

[S2] (swg21597566.txt, ANSWER)
Title: IBM Configuring Identity Manager for FIPS compliance - United States

.db2.luw.common.doc/doc/c0011215.html] 
 2. Setting up SSL on DB2 9.5 server:http://www.ibm.com/support/knowledgecenter/SSEPGG_9.5.0/com.ibm.db2.luw.admin.sec.doc/doc/t0025241.html [http://www.ibm.com/support/knowledgecenter/SSEPGG_9.5.0/com.ibm.db2.luw.admin.sec.doc/doc/t0025241.html] 
 3. DB2 9.7 support statement:http://www.ibm.com/support/knowledgecenter/SSEPGG_9.7.0/com.ibm.db2.luw.common.doc/doc/c0011215.html [http://www.ibm.com/support/knowledgecenter/SSEPGG_9.7.0/com.ibm.db2.luw.common.doc/doc/c0011215.html] 
 4. Setting up SSL(TLS) on DB2 9.7 server:http://www.ibm.com/support/knowledgecenter/SSEPGG_9.7.0/com.ibm.db2.luw.admin.sec.doc/doc/t0025241.html [http://www.ibm.com/support/knowledgecenter/SSEPGG_9.7.0/com.ibm.db2.luw.admin.sec.doc/doc/t0025241.html] 
 5. Setting up SSL(TLS) on DB2 9.7 driver:http://www.ibm.com/support/knowledgecenter/SSEPGG_9.7.0/com.ibm.db2.luw.apdv.java.doc/src/tpc/imjcc_c0024688.html [http://www.ibm.com/support/knowledgecenter/SSEPGG_9.7.0/com.ibm.db2.luw.apdv.java.doc/src/tpc/imjcc_

---

[S3] (swg22014977.txt, ANSWER)
Title: IBM SKLM encryption code verification - United States

Text:
AES 256-bit f PCI DSS IBMJCEFIPS and IBMJCEPlusFIPS crypto TECHNOTE (FAQ)

QUESTION
 
SKLM uses AES 256-bit for data encryption/decryption to conform to the PCI DSS standards. 
Is a third party used to review IBM's implementation / code of encryption / decryption. Are there any outstanding deficiencies identified by the third party ? 


ANSWER

From SKLM perspective , it uses IBM JAVA to do encryption.

IBM Java has two cryptographic providers, IBMJCEFIPS and IBMJCEPlusFIPS which are FIPS 140-2 approved cryptographic modules which have been reviewed by an external FIPS 140-2 certification lab and certified by an external third party agency via the CMVP process. 
Internal reviews are also done on our crypto code and the resulting product, SKLM, undergoes penetration testing including the cryptography. 
Please refer to the security policies for IBMJCEFIPS and IBMJCEPlusFIPS. 

There are no known deficiencies in the cryptographic code.

---

[S4] (swg1IV86399.txt, Overview)
Title: IBM IV86399: NEW FIPS 140-2 CERTIFIED IBMJCEFIPS PROVIDER VERSION 1.8 AND ITS CO-REQUISITE IBMJSSE2 PROVIDER - United States

Text:
 SUBSCRIBE TO THIS APAR
By subscribing, you receive periodic emails alerting you to the status of the APAR, along with a link to the fix after it becomes available. You can track this item individually or track all items by product.

Notify me when this APAR changes.

Notify me when an APAR for this component changes.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Error Message: Not Applicable
   .
   Stack Trace: Not Applicable
   .
   None
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  The IBM Java Security team announces the availability of
   IBMJCEFIPS Version 1.8 that is currently undergoing the FIPS
   140-2 certification process. The new IBMJCEFIPS was submitted to
   NIST for a full certification on April 1st, 2016 and approval is
   expected in 3 to 6 months from the date of submission.
   IBMJCEFIPS will be certified for Java 8 and vendor affirmed for
   Java 6 and 7. The new IBMJCEFIPS will be available to Java
   Bundlers through Java CR16-03 service streams for Java 6, 7, 8.
   The IBMJCEFIPS provider, version 1.8, will replace the earlier
   version 1.71.
   The version 1.71 was last certified in May 2016 to older SP186-2
   digital standards. It was certified on Java 6 and Vendor
   affirmed for Java 7 and Java 8. Finally it was certified as
   software-only without any hardware acceleration.
   The new IBMJCEFIPS 1.8 is compliant with SP186-4 digital
   signature requirements. It is also certified on hardware
   platforms with crypto-capable processors(Java 8 only), in
   addition to the software-only version. Version 1.8 is fully
   compliant with SP800-38D requirements and contains security
   fixes to vulnerabilities found since the last full
   certification. The newer version also meets the new FIPS random
   number rules and seeding requirements. It contains resolutions
   for multiple APARS. Versions 1.8 and 1.71 cannot coexist, and
   bundling applications must account for the incompatibilities
   between the two versions.
   
   
    
   
   

PROBLEM CONCLUSION
 *  The SP186-4 digital signature standards impose new limits on key
   sizes and algorithms. Applications must change application code
   to use FIPS-approved algorithms and key sizes. Owners of all
   impacted applications must upgrade to the Java CR16_03 service
   releases to obtain the updated IBMJCEFIPS Provider and IBM JSSE
   Provider.
   There are behavioral changes between version 1.71 and version
   1.8. The new IBMJCEFIPS provider could enter an error state
   under certain error conditions and a restart
   of JVM will be needed to recover from the error state.
   APARs resolved with the new FIPS Provider:
   IV82939 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV82939] -- "Signature algorithm mismatch" only on hybrid JVM
   IV82919 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV82919] -- Application fails to start on zOS when using
   IBMJCEFIPS
   IV83173 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV83173] - IBMSecureRandom in IBMJCEFIPS gets hang after some
   time
   The associated RTC PR is 114176
   The associated Austin CMVC defect is 117404
   JVMs affected : Java 6.0, Java 6.1, Java 7.0, java 7.1 and Java
   8.0
   The fix was delivered for Java 6.0 SR16 FP30, Java 6.1 SR8 FP30,
   Java 7.0 SR9 FP50, Java 7.1 SR3 FP50 and Java 8.0 SR3 FP10
   The affected jars are "ibmjsseprovider2.jar" and
   "ibmjcefips.jar".
   The build level of "ibmjsseprovider2.jar" for the affected
   releases is "20160616"
   The build level of "ibmjcefips.jar" for the affected releases is
   "20160324"
   .
   This APAR will be fixed in the following Java Releases:
      8    SR3 FP10  (8.0.3.10)
      7 R1 SR3 FP50  (7.1.3.50)
      6    SR16 FP30 (6.0.16.30)
      7    SR9 FP50  (7.0.9.50)
      6 R1 SR8 FP30  (6.1.8.30)
   .
   Contact your IBM Product's Service Team for these Service
   Refreshes and Fix Packs.
   For those running stand-alone, information about the available
   Service Refreshes and Fix Packs can be found at:
              https://www.ibm.com/developerworks/java/jdk/ [https://www.ibm.com/developerworks/java/jdk/]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV86399
   
   
 * REPORTED COMPONENT NAME
   SECURITY
   
   
 * REPORTED COMPONENT ID
   620700125
   
   
 * REPORTED RELEASE
   270
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2016-06-30
   
   
 * CLOSED DATE
   2016-06-30
   
   
 * LAST MODIFIED DATE
   2016-08-11
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   SECURITY
   
   
 * FIXED COMPONENT ID
   620700125
   
   

APPLICABLE COMPONENT LEVELS
 * R270 PSY
   UP
   
   
 * R260 PSY
   UP
   
   
 * R600 PSY
   UP

---

[S5] (swg22007756.txt, ANSWER)
Title: IBM Encryption compliance with FIPS 140-2 standard - United States

Text:
TSM encryption fips ssl TECHNOTE (FAQ)

QUESTION
 Do IBM Spectrum Protect products meet current FIPS 140-2 requirements? 

ANSWER
IBM Spectrum Protect version 7.1 and 8.1 server and client on Windows, AIX, HP, Sun and Linux utilize cryptographic modules that are compliant with the Federal Information Processing Standard (FIPS) 140-2. IBM Spectrum Protect server and client use GSKIT 8 packages, dependent upon the IBM Spectrum Protect server/client version, which include one of the following certificates, IBM Crypto for C v8.2.2.0 (ICC) or IBM Crypto for C v8.4.1.0 (ICC):

http://csrc.nist.gov/groups/STM/cmvp/documents/140-1/140val-all.htm#1994 [http://csrc.nist.gov/groups/STM/cmvp/documents/140-1/140val-all.htm#1994] http://csrc.nist.gov/groups/STM/cmvp/documents/140-1/140val-all.htm#2420 [http://csrc.nist.gov/groups/STM/cmvp/documents/140-1/140val-all.htm#2420]

FIPS compliant encryption is available in the following IBM Spectrum Protect functions:


 * Passwords used internally by the IBM Spectrum Protect Server on Windows, AIX, HP, SUN and Linux 
 * BA client and API encryption of file or application data before sending to IBM Spectrum Protect server storage. 
 * SSL protected communications between the BA client and Server on Windows and AIX. 
 * SSL protected communications between Servers 
 * Container pool encryption


IBM Spectrum Protect does not use FIPS compliant encryption in the following functions: 
 * Passwords stored by the client. 
 * IBM Spectrum Protect Client/Server authentication protocol outside of SSL configured environments. 
 * 56bit DES client side encryption.


Operations using Java do not use the FIPS certified java modules by default, this includes cloud operations, the Operations Center, and virtual environments. 

Java must be configured to operate in FIPS mode. 
https://www.ibm.com/support/knowledgecenter/en/SSYKE2_8.0.0/com.ibm.java.security.component.80.doc/security-component/fips.html [https://www.ibm.com/support/knowledgecenter/en/SSYKE2_8.0.0/com.ibm.java.security.component.80.doc/security-component/fips.html] 
https://www.ibm.com/support/knowledgecenter/en/SSYKE2_8.0.0/com.ibm.java.security.component.80.doc/security-component/jsse2Docs/runfips.html [https://www.ibm.com/support/knowledgecenter/en/SSYKE2_8.0.0/com.ibm.java.security.component.80.doc/security-component/jsse2Docs/runfips.html] 

https://csrc.nist.gov/projects/cryptographic-module-validation-program/Certificate/1993 [https://csrc.nist.gov/projects/cryptographic-module-validation-program/Certificate/1993] 
https://csrc.nist.gov/projects/cryptographic-module-validation-program/Certificate/2715 [https://csrc.nist.gov/projects/cryptographic-module-validation-program/Certificate/2715] 

Federal Information Processing Standards (FIPS) are standards and guidelines issued by the National Institute of Standards and Technology (NIST) for federal government computer systems. FIPS are developed when there are compelling federal government requirements for standards, such as for security and interoperability, but acceptable industry standards or solutions do not exist. Government agencies and financial institutions use these standards to ensure that the products conform to specified security requirements. For more information on these standards, see the National Institute of Standards and Technology Web site, at this link: http://csrc.nist.gov/publications/fips/ [http://csrc.nist.gov/publications/fips/].

---

[S6] (swg21902879.txt, CAUSE)
Title: IBM FIPS Certification in Guardium Data Encryption - United States

Text:
NIST; ISO-19790:2012 TECHNOTE (FAQ)

QUESTION
 Is Guardium Data Encryption Expert ("GDEE", "GDE", "DEE") certified to FIPS 140-2 ("Federal Information Processing Standard 140, revision 2")? 

CAUSE
Certain industries require FIPS certification. The certification process is long and involves multiple parties so certifications may be often out-of-date with respect to current released software. As a result of the prolonged lag time, vendors may submit a product for certification, receiving an "in process" status and customers may make a determination of compliance based upon the in-process status and a history of certifying previous releases.

ANSWER
The Guardium Data Encryption Expert ("GDEE", "GDE", "DEE") product is composed of a server and an agent that runs locally on each host. Each component handles sensitive cryptographic material ("SCM") subject to the FIPS 140-2 standard.

A list of all validated FIPS modules is available at http://csrc.nist.gov/groups/STM/cmvp/documents/140-1/140val-all.htm [http://csrc.nist.gov/groups/STM/cmvp/documents/140-1/140val-all.htm]

Listed FIPS certificates for Vormetric back to 2012:
2343 (24-Mar-2015) covers the agent version 5.1.3 (Windows, HP-UX, AIX)
2342 (24-Mar-2015) covers the agent version 5.1.3 (linux)
1745 (25-May-2012) covers the hardware DSM, firmware version 4.4.1
1721 (05-Jun-2012) covers agent version 4.4.1 (Windows, linux, HP-UX)

The cryptographic boundary on the Version 4 DSM includes the hardware enclosure, and does not cover the software-only Guardium Data Encryption Product.

The version 5 DSM is listed as in-process (http://csrc.nist.gov/groups/STM/cmvp/inprocess.html [http://csrc.nist.gov/groups/STM/cmvp/inprocess.html]). As with the Version 4 device, the cryptographic boundary covers the entire hardware appliance (excluding the replaceable power supplies and front bezel). The software-only GDE installation is not covered under this certificate application.

---

[S7] (swg21649580.txt, CAUSE)
Title: IBM Rational ClearQuest's support for NIST SP 800-131A guidelines - United States

Text:
NIST; NIST SP800-131a; standards; TLS1.2 TECHNOTE (FAQ)

QUESTION
 What support does Rational ClearQuest provide for organizations wishing to comply with NIST SP 800-131A guidelines? 

CAUSE
 US. Government organizations might be required to support NIST SP 800-131A guidelines http://csrc.nist.gov/publications/nistpubs/800-131A/sp800-131A.pdf [http://csrc.nist.gov/publications/nistpubs/800-131A/sp800-131A.pdf]. These guidelines place certain restrictions on the types of cryptographic algorithms that are used in application deployments.

ANSWER
If your organization must comply with NIST SP 800-131A guidelines, the following ClearQuest deployment configurations can help with compliance. 


 * Deploy ClearQuest version 8.0.1.1 or later. 
 * Configure ClearQuest to use enhanced cryptographic algorithms as recommended by the FIPS 140-2 guidelines. See FIPS 140-2 Approved Data Encryption. [http://pic.dhe.ibm.com/infocenter/cqhelp/v8m0r1/index.jsp?topic=%2Fcom.ibm.rational.clearquest.admin.doc%2Ftopics%2Fc_fips140_2_data_encrypt.htm&resultof%3D%2522%2546%2549%2550%2553%2522%2520%2522%2566%2569%2570%2522%2520] 
 * Host ClearQuest Web Server on an IBM WebSphere® Application Server (WAS) that has been configured to support the NIST SP 800-13A guidelines. See Configuring WAS for SP 800-131 Strict Mode [http://pic.dhe.ibm.com/infocenter/wasinfo/v8r5/index.jsp?topic=%2Fcom.ibm.websphere.nd.doc%2Fae%2Ftsec_config_strictsp300.html] and Configuring WAS for SP 800-131 Transition Mode [http://pic.dhe.ibm.com/infocenter/wasinfo/v8r5/index.jsp?topic=%2Fcom.ibm.websphere.nd.doc%2Fae%2Ftsec_transition_sp300.html] . There is also a Rational ClearCase and ClearQuest technote that explains more about configuring WAS for NIST SP 800-131A. See Configuring TLS 1.2 in IHS and WAS for CCRC and CQ [http://www-01.ibm.com/support/docview.wss?uid=swg21648276]. 
 * ClearQuest LDAP authentication is used for conforming to the FIPS 140-2 guidelines. The connection between ClearQuest and the LDAP server should be configured to use a high level of the TLS protocol as recommended in the SP 800-131 guidelines, and as specified by your organization. See Configuring CQ for TLS1.2 or TLS1.1 [http://www-01.ibm.com/support/docview.wss?uid=swg21646724]. 


The following information can help you determine whether your ClearQuest deployment conforms to the NIST SP 800-131A guidelines:  * ClearQuest cryptographic keys adhere to a minimum key strength of 112 bits for FIPS 140-2 conforming deployments. 
 * ClearQuest does not provide digital signature capability as defined by the guidelines. Use of the ClearQuest eSignature package does not conform to the guidelines of a digital signature since it is not using digital certificates. The eSignature package should not be applied. 
 * ClearQuest uses an approved Java random number generator.

---

[S8] (swg21972268.txt, Overview)
Title: IBM GSKit and Java related FIPS 140-2 compliance status with IBM Security Directory Server - United States

Text:
 FLASH (ALERT)

ABSTRACT
 NIST updates to FIPS 140-2 standards affects compliance status of IBM Security Directory Server provided GSKit and Java components. 

CONTENT
FIPS status of IBM Tivoli Directory Server provided GSKit V7 and IBM Java V5 components are impacted by NIST FIPS 140-2 standard updates. 
Both GSKit V7 and IBM Java V5 will lose their FIPS compliance status by the end of 2015.

Reason: According to NIST FIPS 140-2 standard updates, by the end of 2015, the use of "IBMSecureRandom" and "non SP 800-90A compliant Random Number Generators" will result in non-compliance with "FIPS 140-2 random number rules" and "non SP 800-90A" respectively.

The following IBM Tivoli Directory Server Versions are affected:
IBM Tivoli Directory Server (TDS) V6.2, V6.1, V6.0 and V5.2.

Notes:
TDS V6.2, V6.1, V6.0 and V5.2 uses GSKit V7 for Secure Socket Layer (SSL/TLS) TCP/IP connections.
TDS V6.2 and V6.1 uses IBM Java V5 for utilities such as idsxinst, idsxcfg, idsldapdiff and JNDI toolkit.

In order to claim FIPS 140-2 compliance, Users must upgrade to the one of following SDS/TDS versions(at their latest fix levels) which use GSKit V8 and IBM Java V6 (or later)
IBM Security Directory Server (SDS) V6.4, V6.3.1 or TDS V6.3.

Refer to latest recommended fixes [http://www.ibm.com/support/docview.wss?uid=swg27009778] for SDS V6.4, V6.3.1, TDS V6.3 and corresponding GSKit V8 updates which also include security related fixes.
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_04`

### Question
```text
BPM installation packages and deployment options

What is the difference between "Advanced" and "AdvancedOnly" options for BPM deployment environment? What is the difference between "BPM Advanced" and "BPM Advanced - Process Server" installation images?
```

### Answer A
```text
**Verified from excerpts:**
- The **"BPM Advanced - Process Server"** installation image **cannot be used to create a Process Center profile**; to create a Process Center profile, you must use the **"BPM Advanced"** image [S1][S3][S4].
- The two images are distinct downloadable eAssemblies with different part numbers and image descriptions. For AIX 8.5, the Process Server image is **"IBM Business Process Manager Advanced - Process Server Version 8.5 for AIX, 64-bit"** (eAssembly CRMN1ML, image CIL8JML) [S4], while the Advanced image is **"IBM Business Process Manager Advanced Version 8.5 for AIX, 64-bit"** (eAssembly CRMM3ML, image CIL93ML) [S5]. Both include **IBM WebSphere Application Server Network Deployment V8.5.0 Fix Pack 2** [S4][S5].
- The excerpt uses the term **"Advanced-Only Process Server"** deployment environment type [S2]. For that type, the **bootstrapProcessServerData** utility is **not appropriate** and should not be run; running it produces **WASX7357I** and a **java.lang.NullPointerException** [S2].

**Conditional guidance / prerequisites:**
- If you have created an **"Advanced-Only Process Server"** deployment environment and deferred the database configuration (by unchecking the "create tables" option), **skip the bootstrapProcessServerData script** suggested in the Deferred Configuration panel and execute the rest of the steps [S2]. This applies only to Advanced-Only Process Server deployment environments, not to other deployment environment types [S2].
- For IBM BPM V8.5, fix **JR48195** is available; after applying it, **restart the Deployment Manager** [S2].

**Limitations / unconfirmed applicability:**
- The provided excerpts do **not define or compare the "Advanced" deployment environment option**; they only mention **"Advanced-Only Process Server"** [S2]. Therefore, the difference between the "Advanced" and "AdvancedOnly" deployment environment options **cannot be determined from these sources**.
- The image comparison above is based on the AIX 8.5 download documents [S4][S5]; the same Process Center profile distinction is implied for Linux/Windows 7.5.1/8.5 via the notes in [S1][S3], but no explicit comparison table is provided for all platforms and versions.
```

### Answer B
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

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg24034308.txt, Overview)
Title: IBM Download IBM Business Process Manager Advanced - Process Server V8.5 (Linux) - United States

Text:
PAODownloadDocument; Passport advantage; 8.5; Linux DOWNLOADABLE FILES

ABSTRACT
 This document provides the eAssembly part numbers that are required to download IBM Business Process Manager Advanced - Process Server Version 8.5 files from Passport Advantage. 

DOWNLOAD DESCRIPTION
Note: You cannot create a Process Center profile with this image. If you want to create a Process Center profile, see Download IBM Business Process Manager Advanced V8.5 for Linux platforms [http://www.ibm.com/support/docview.wss?uid=swg24034312]. 

IBM Business Process Manager is a comprehensive and consumable business process management platform that provides visibility and management of business processes. It includes tools and a runtime environment for process design, execution, monitoring, and optimization. It is specifically designed to enable process owners and business users to engage directly in the improvement of their business processes.

This document provides the eAssembly part numbers that are required to download the IBM Business Process Manager Advanced - Process Server Version 8.5 product from the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm].


More information
For more information, see the Latest information and critical fixes for Business Process Manager Advanced, Release notes [http://www.ibm.com/support/docview.wss?uid=swg27038756] and Installing IBM Business Process Manager Advanced - Process Server [http://pic.dhe.ibm.com/infocenter/dmndhelp/v8r5m0/index.jsp?topic=/com.ibm.wbpm.imuc.ebpmps.doc/topics/inst_cfg.html] documents.


Space requirements
Refer to the Hardware and software requirements [http://www.ibm.com/support/docview.wss?uid=swg27023005] page for this platform for space requirements. 


Downloading and assembling the product 

 1. Ensure that your workstation has sufficient space to store both the files that you must download from IBM Passport Advantage and the extracted installation image.
    
    
 2. Navigate to the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm] and download all of the parts that you need. The parts are listed by platform in the tabbed sections of this document.

---

[S2] (swg1JR48195.txt, Overview)
Title: IBM JR48195: RUNNING BOOTSTRAPPROCESSSERVERDATA UTILITY IS NOT REQUIRED FOR ADVANCED-ONLY PROCESS SERVER KIND OF DEPLOYMENT ENV TOPOLOGY - United States

Text:
  FIXES ARE AVAILABLE
Version 8.5.0 Fix Pack 1 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24035702]
Version 8.5 Refresh Pack 5 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24037683]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  In Business Process Manager v 8.5 , once the customer
   configures a "Advanced-Only Process Server " IBM BPM Deployment
   Environment Type and creates the ND environment by deferring
   the database configuration (by unchecking the create tables
   option in the db configuration panel) , the customer is
   directed to run the steps outlined in the "Deferred
   Configuration" panel :
   
   Admin console > Servers > Deployment Environments > [DE_Name ]
   > Deferred Configuration [seen under "Additional Properties"
   section in this panel]
   
   For an Advanced-Only Process Server BPM Deployment Environment
   the "Deferrred Configuration" panel suggests the customer to
   run the "bootstrapProcessServerData" script as shown below :
   
   "Run the bootstrapProcessServerData utility from the command
   line. The utility is found in the Deployment manager profile
   directory : BPM_Installation_root/profiles/Dmgr_name/bin. More
   information, please visit IBM Business Process Manager
   Information Center. "
   
   
   And if the customer runs the bootstrapProcessServerData script
   as per the suggestion, the customer will see the following err
   :
   
   
   
   -----------
   
   
   WASX7357I: By request, this scripting client is not connected
   to any
   server process. Certain configuration and application
   operations will
   be available in local mode.
   java.lang.NullPointerException
           at
   com.ibm.bpm.bootstrap.BootstrapProcessServerDataHelper.
   determineClusterMember(BootstrapProcessServerDataHelper.java:828
   )
           at
   com.ibm.bpm.bootstrap.BootstrapProcessServerDataHelper.init
   (BootstrapProcessServerDataHelper.java:135)
           at
   com.ibm.bpm.bootstrap.BootstrapProcessServerDataHelper.
   bootstrapData(BootstrapProcessServerDataHelper.java:213)
           at com.ibm.bpm.bootstrap.BootstrapHelper.execute
   
   
   
   -------
   
   
    
   
   

LOCAL FIX
 *  -----
   For a "Advanced-only Process Server" BPM Development
   environment the user need not run the
   bootstrapProcessServerData script. The user can skip the
   bootstrapProcessServerData script and execute the rest of steps
   suggested in the Admin console > Servers > Deployment
   Environments > [DE_Name ]> Deferred Configuration  panel.
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  IBM BPM V8.5 Advanced-Only Process Server   *
   ****************************************************************
   * PROBLEM DESCRIPTION: The deployment environment type is      *
   *                      not acknowledged; therefore, the        *
   *                      wrong suggestion is given for the       *
   *                      Advanced-Only Process Server            *
   *                      deployment environment, which does      *
   *                      not need to run                         *
   *                      bootstrapProcessServerData utility in   *
   *                      the deferred configuration step         *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   You are asked to run the bootstrapProcessServerData utility
   from the command line after you create an Advanced-Only
   Process Server deployment environment and database
   configuration is delayed; however, the
   bootstrapProcessServerData utility is not appropriate for the
   Advanced-Only Process Server deployment environment to run
   and, therefore, you will get the following error:
   WASX7357I: By request, this scripting client is not connected
   to any server process. Certain configuration and application
   operations will be available in local mode.
   java.lang.NullPointerException
   at
   com.ibm.bpm.bootstrap.BootstrapProcessServerDataHelper.
   determineClusterMember(BootstrapProcessServerDataHelper.java:828
   )
   at
   com.ibm.bpm.bootstrap.BootstrapProcessServerDataHelper.init
   (BootstrapProcessServerDataHelper.java:135)
   at
   com.ibm.bpm.bootstrap.BootstrapProcessServerDataHelper.
   bootstrapData(BootstrapProcessServerDataHelper.java:213)
   at com.ibm.bpm.bootstrap.BootstrapHelper.execute
   
   
    
   
   

PROBLEM CONCLUSION
 *  A fix for IBM BPM V8.5 is available so that no message is
   shown in Advanced-only cases.
   
   On Fix Central (http://www.ibm.com/support/fixcentral), search
   for JR48195:
   
   1. Select the product group, product, installed version, and
   platform, and click Continue.
   2. Select APAR or SPR, enter JR48195, and click Continue.
   
   When downloading fix packages, ensure that you also download
   the readme file for each fix. Review each readme file for
   additional installation instructions and information about the
   fix.
   
   After you apply the fix, restart the Deployment Manager.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR48195
   
   
 * REPORTED COMPONENT NAME
   BPM ADVANCED
   
   
 * REPORTED COMPONENT ID
   5725C9400
   
   
 * REPORTED RELEASE
   850
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2013-10-23
   
   
 * CLOSED DATE
   2014-01-16
   
   
 * LAST MODIFIED DATE
   2014-01-16
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   BPM ADVANCED
   
   
 * FIXED COMPONENT ID
   5725C9400
   
   

APPLICABLE COMPONENT LEVELS
 * R800 PSY
   UP

---

[S3] (swg24030603.txt, Overview)
Title: IBM Download IBM Business Process Manager Advanced - Process Server 7.5.1 (Windows) - United States

Text:
PAODownloadDocument; Passport advantage; 7.5.1; Windows DOWNLOADABLE FILES

ABSTRACT
 This document provides the eAssembly part numbers that are required to download IBM Business Process Manager Advanced - Process Server Version 7.5.1 files from Passport Advantage 

DOWNLOAD DESCRIPTION
Note: You cannot create a Process Center profile with this image. If you want to create a Process Center profile, see Download IBM Business Process Manager Advanced V7.5.1 for Windows platforms [http://www.ibm.com/support/docview.wss?uid=swg24030600]. 

IBM Business Process Manager is a comprehensive and consumable business process management platform that provides visibility and management of business processes. It includes tools and a runtime environment, for process design, execution, monitoring, and optimization. It is specifically designed to enable process owners and business users to engage directly in the improvement of their business processes.

This document provides the eAssembly part numbers that are required to download the IBM Business Process Manager Advanced - Process Server Version 7.5.1 product from the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm].


More information
See the Latest information and critical fixes for Business Process Manager Advanced, Release notes [http://www.ibm.com/support/search.wss?q=ibpma751relnotes] and Installing IBM Business Process Manager Advanced - Process Server [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5m1/topic/com.ibm.wbpm.imuc.ebpmps.doc/topics/tins_bpm_full_psvr.html]. 


Space requirements
Refer to the Hardware and software requirements [http://www.ibm.com/support/docview.wss?uid=swg27023005] page for this platform for space requirements. 


Downloading and assembling the product 

 1. Ensure that your workstation has sufficient space to store both the files you must download from IBM Passport Advantage and the extracted installation image.
    
    
 2. Navigate to the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm] and download all of the parts that you need. The parts are listed by platform in the tabbed sections of this document. 
    (

---

[S4] (swg24034309.txt, Overview)
Title: IBM Download IBM Business Process Manager Advanced - Process Server 8.5 (AIX) - United States

Text:
PAODownloadDocument; passport advantage; 8.5; AIX DOWNLOADABLE FILES

ABSTRACT
 This document provides the eAssembly part numbers that are required to download IBM Business Process Manager Advanced - Process Server Version 8.5 files from Passport Advantage. 

DOWNLOAD DESCRIPTION
Note: You cannot create a Process Center profile with this image. If you want to create a Process Center profile, see Download IBM Business Process Manager Advanced 8.5 for AIX platforms [http://www.ibm.com/support/docview.wss?uid=swg24034313]. 

IBM Business Process Manager is a comprehensive and consumable business process management platform that provides visibility and management of business processes. It includes tools and a runtime environment, for process design, execution, monitoring, and optimization. It is specifically designed to enable process owners and business users to engage directly in the improvement of their business processes.

This document provides the eAssembly part numbers that are required to download the IBM Business Process Manager Advanced - Process Server Version 8.5 product from the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm].


More information
For more information, see the Latest information and critical fixes for Business Process Manager Advanced, Release notes [http://www.ibm.com/support/docview.wss?uid=swg27038756] and Installing IBM Business Process Manager Advanced - Process Server [http://pic.dhe.ibm.com/infocenter/dmndhelp/v8r5m0/index.jsp?topic=/com.ibm.wbpm.imuc.ebpmps.doc/topics/inst_cfg.html] document.


Space requirements
Refer to the Hardware and software requirements [http://www.ibm.com/support/docview.wss?uid=swg27023005] page for this platform for space requirements. 

Downloading and assembling the product 

 1. Ensure that your workstation has sufficient space to store both the files that you must download from IBM Passport Advantage and the extracted installation image.
    
    
 2. Navigate to the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm] and download all of the parts that you need. The parts are listed by platform in the tabbed sections of this document. 
    (For information about how to access Passport Advantage, see the Passport Advantage Quick reference guide in the Learn more section on the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm].) 
    
    
 3. Download all of the required parts for the product installation image from IBM Passport Advantage to a temporary directory.
    
    
 4. Extract the downloaded files to one directory. 
    
    
 5. Open the Quick Start Guide, which is located in the Quick Start image, to access documentation to help with product installation.




TAB NAVIGATION
 * AIX [http://www.ibm.com/support/docview.wss?uid=swg24034309]- selected tab,
 * Linux [http://www.ibm.com/support/docview.wss?uid=swg24034308]
 * Solaris [http://www.ibm.com/support/docview.wss?uid=swg24034306]
 * Windows [http://www.ibm.com/support/docview.wss?uid=swg24034307]




Supported platforms 

For supported platforms, including required version levels, refer to the Hardware and software requirements [http://www.ibm.com/support/docview.wss?uid=swg27023005]. 


Downloadable parts 

To install IBM Business Process Manager Advanced - Process Server on an AIX platform, download the images that are listed in the tables in the following sections. 

Required and optional software is labeled in the tables. Your need for parts depends on your usage and configuration choices. You can find components that you might want to use in your topology, but which run on another platform, on the tabbed page that corresponds to that platform.



Required software 
eAssembly Image Description CRMN1ML

[/support/docview.wss?uid=swg24034309&amp;aid=1] CIL8HML IBM Business Process Manager Advanced - Process Server Version 8.5 Quick Start Guide CIL8IML
CIL8JML IBM Business Process Manager Advanced - Process Server Version 8.5 for AIX, 64-bit

Make sure that you download all of the images and extract them to the same location. Includes: 

 * IBM Business Process Manager Advanced - Process Server Version 8.5 
 * IBM WebSphere Application Server Network Deployment V8.5.0 Fix Pack 2


Optional software 
IBM WebSphere Application Server Network Deployment V8.5 supplements 
Use the following supplemental software if you are using a separate HTTP server or need to do load balancing.  

eAssembly Image Description CRMN5ML CI6X0ML
CI6X1ML
CI6X2ML IBM WebSphere Application Server V8.5 Supplements for Multiplatform, Multilingual 
Make sure that you download all of the images and extract them to the same location. 
IBM DMZ Secure Proxy Server



eAssembly Image Description CRMN5ML

CI6Y7ML
CI6Y8ML IBM DMZ Secure Proxy Server V8.5, Multiplatform, Multilingual 
IBM Edge Components


eAssembly Image Description CRMN5ML
CI8KEML IBM Edge Components V8.0 Load Balancer for IPv4 and IPv6. Multiplatform, Multilingual 

IBM Tivoli software


eAssembly Image Description CRMN1ML CZZ86ML IBM Tivoli Access Manager for e-business V6.1.1 for AIX CZK73ML IBM Tivoli Directory Server V6.3 Client-Server with entitlement (compressed file) for AIX 


IBM DB2 Enterprise Server Edition V 10.1 
Use the following supplemental software if you do not already have a database to use with Business Process Manager and you want to use IBM DB2. 

eAssembly Image Description CRMN1ML
CI71NML IBM DB2 V10.1 Enterprise Server Edition Restricted Use Quick Start Guide and Activation for Linux, UNIX and Windows Multilingual CI6W9ML IBM DB2 Enterprise Server Edition 10.1 for AIX English 
Accessing and installing recommended fixes for IBM Business Process Manager V8.5 
For information about accessing and installing interim fixes for IBM Business Process Manager, see Required interim fixes for IBM Business Process Management products [http://www.ibm.com/support/docview.wss?uid=swg24035108].

---

[S5] (swg24034313.txt, Overview)
Title: IBM Download IBM Business Process Manager Advanced Version 8.5 (AIX) - United States

Text:
PAODownloadDocument; passport advantage; 8.5; AIX DOWNLOADABLE FILES

ABSTRACT
 This document provides the eAssembly part numbers that are required to download IBM Business Process Manager Advanced Version 8.5 files from the Passport Advantage website. 

DOWNLOAD DESCRIPTION
 

IBM Business Process Manager is a comprehensive and consumable business process management platform that provides visibility and management of business processes. It includes tools and a runtime environment for process design, execution, monitoring, and optimization. It is specifically designed to enable process owners and business users to engage directly in the improvement of their business processes.

This document provides the eAssembly part numbers that are required to download the IBM Business Process Manager Advanced Version 8.5 product from the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm].


More information
For more information, see the Latest information and critical fixes for Business Process Manager Advanced, Release notes [http://www.ibm.com/support/docview.wss?uid=swg27038756] and Installing IBM Business Process Manager Advanced [http://pic.dhe.ibm.com/infocenter/dmndhelp/v8r5m0/index.jsp?topic=/com.ibm.wbpm.imuc.ebpm.doc/topics/inst_cfg.html] documents. 


Space requirements
Refer to the Hardware and software requirements [http://www.ibm.com/support/docview.wss?uid=swg27023005] page for this platform for space requirements. 



Downloading and assembling the product 

 1. Ensure that your workstation has sufficient space to store both the files you must download from IBM Passport Advantage and the extracted installation image.
    
    
 2. Navigate to the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm] and download all of the parts that you need. The parts are listed by platform in the tabbed sections of this document. 
    (For information about how to access Passport Advantage, see the Passport Advantage Quick reference guide in the Learn more section on the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm].) 
    
    
 3. Download all of the required parts for the product installation image from IBM Passport Advantage to a temporary directory.
    
    
 4. Extract the downloaded files to one directory. 
    
    
 5. Open the Quick Start Guide, which is located in the Quick Start image, to access documentation to help with product installation.




TAB NAVIGATION
 * AIX [http://www.ibm.com/support/docview.wss?uid=swg24034313]- selected tab,
 * Linux [http://www.ibm.com/support/docview.wss?uid=swg24034312]
 * Solaris [http://www.ibm.com/support/docview.wss?uid=swg24034311]
 * Windows [http://www.ibm.com/support/docview.wss?uid=swg24034310]



Supported platforms 

For supported platforms, including required version levels, refer to the Hardware and software requirements [http://www.ibm.com/support/docview.wss?uid=swg27023005].


Downloadable parts 

To install IBM Business Process Manager Advanced on an AIX platform, download the images that are listed within the tables in the following sections. 

Required and optional software is labeled in the tables. Your need for parts depends on your usage and configuration choices. You can find components that you might want to use in your topology, but which run on another platform, on the tabbed page that corresponds to that platform.



Required software 
eAssembly Image Description CRMM3ML

[/support/docview.wss?uid=swg24034313&amp;aid=1] CIL91ML IBM Business Process Manager Advanced Version 8.5 Quick Start Guide CIL92ML
CIL93ML IBM Business Process Manager Advanced Version 8.5 for AIX, 64-bit

Make sure that you download all of the images and extract them to the same location. Includes: 

 * IBM Business Process Manager Advanced Version 8.5 
 * IBM WebSphere Application Server Network Deployment V8.5.0 Fix Pack 2


Optional software 
IBM WebSphere Application Server Network Deployment V8.5 supplements 
Use the following supplemental software if you are using a separate HTTP server or need to do load balancing.  

eAssembly Image Description CRMM7ML
CI6X0ML
CI6X1ML
CI6X2ML IBM WebSphere Application Server V8.5 Supplements for Multiplatform, Multilingual
Make sure that you download all of the images and extract them to the same location. 


IBM DMZ Secure Proxy Server 

eAssembly Image Description CRMM7ML
CI6Y7ML
CI6Y8ML IBM DMZ Secure Proxy Server, Multiplatform, Multilingual 


IBM Edge Components 
eAssembly Image Description CRMM7ML CI8KEML IBM Edge Components: Load Balancer for IPv4 and IPv6, Multiplatform, Multilingual 


IBM Tivoli software 
eAssembly Image Description CRMM3ML CZZ86ML IBM Tivoli Access Manager for e-business V6.1.1 for AIX CZK73ML IBM Tivoli Directory Server V6.3 Client-Server with entitlement for AIX 

IBM DB2 Enterprise Server Edition V10.1 
Use the following supplemental software if you do not already have a database to use with IBM Business Process Manager and want to use IBM DB2. 



eAssembly Image Description CRMM3ML CI6W9ML IBM DB2 Enterprise Server Edition 10.1 for AIX English CI71NML IBM DB2 V10.1 Enterprise Server Edition Restricted Use Quick Start Guide and Activation for Linux, UNIX and Windows Multilingual 


IBM Worklight 

eAssembly Image Description CRMM3ML CIGX3EN Quick Start Guide for Worklight Enterprise Edition V5.0.6 for Multiplatforms English Only CIGX4EN IBM Worklight Enterprise Edition V5.0.6 zip of Installation Manager Repository for IBM Worklight Studio Multiplatforms English Only CIGX5EN IBM Worklight Enterprise Edition V5.0.6 zip of Installation Manager Repository for IBM Worklight Server Multiplatforms English Only 
Accessing and installing recommended fixes for IBM Business Process Manager V8.5 
For information about accessing and installing interim fixes for IBM Business Process Manager, see Required interim fixes for IBM Business Process Management products [http://www.ibm.com/support/docview.wss?uid=swg24035108].
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_05`

### Question
```text
Does Portal 6.1.x support Oracle 11g?



We are running Portal Server v6.1.0.6 and I need to know what the newest version of Oracle that is supported with the WPS 6.1.0.6?

Specifically, What version of Oracle 11g is?
```

### Answer A
```text
**Verified from excerpts:**
- Portal V6.1.0.5 and V6.1.5.2 support **Oracle 11gR2 V11.2.0.1** (including RAC) and **Oracle 11gR1 V11.1.0.7** (including RAC) [S1].
- Portal 6.1.0.6 includes fixes for Oracle 11g helper class setup (APAR PM12028 and PM21697), confirming that Oracle 11g is supported in 6.1.0.6 [S2][S3].
- The supported JDBC driver for Oracle 11g is **"Oracle 9i or 10g or 11g JDBC Driver Thin (type 4)"** [S1].

**Conditional guidance / prerequisites:**
- The exact Oracle 11g version for Portal 6.1.0.6 is **not explicitly listed** in the excerpts. The version list in [S1] is for 6.1.0.5/6.1.5.2. Since 6.1.0.6 is a later fix pack, it is reasonable to expect the same Oracle versions (11.1.0.7 and 11.2.0.1) are supported, but this is not directly confirmed for 6.1.0.6.
- If using Oracle 11g with Portal 6.1.0.6, ensure the **Oracle 11g data store helper class** is set correctly. APAR PM12028 and PM21697 describe issues where the helper class was set to Oracle 9i instead of 11g; the fix is included in 6.1.0.6 [S2][S3]. If you are on a version before the fix, you may need to manually set the helper class.

**Limitations / unconfirmed applicability:**
- The excerpts do not provide an explicit Oracle 11g version list for Portal 6.1.0.6. The only version list is for 6.1.0.5/6.1.5.2 [S1].
- [S4] is about WebSphere Application Server, not Portal, and its certification levels (Oracle 11g certification added in WAS 6.1.0.17) may not directly apply to Portal 6.1.0.6.
- [S5] is for Portal 7.0.0.2, not 6.1.0.6.
- [S6][S7][S8] are for WebSphere Partner Gateway 6.2, not Portal.
```

### Answer B
```text
Yes, Portal 6.1.x supports Oracle 11g. For Portal 6.1.0.5, the supported Oracle 11g versions are **11gR1 11.1.0.7** and **11gR2 11.2.0.1** (including RAC) [S1]. For Portal 6.1.0.6, the provided excerpts confirm that Oracle 11g is used (APARs PM12028 and PM21697 address Oracle 11g helper class issues for 6.1.0.6) [S2][S3], but the exact Oracle 11g version is not specified in the excerpts.

**Limitations / Missing Information:**
- The exact Oracle 11g version for WPS 6.1.0.6 is not directly stated in the provided excerpts. [S1] is for Portal 6.1.0.5 and 6.1.5.2, not 6.1.0.6.
- [S4] is about WebSphere Application Server certification, not Portal, and indicates that WAS 6.1.0.17 is needed for Oracle 11g certification. However, the WAS version used by Portal 6.1.0.6 is not provided, so we cannot confirm whether that certification threshold applies.
- Therefore, we can confirm that Oracle 11g is supported with Portal 6.1.0.6, but the specific Oracle 11g version (e.g., 11.1.0.7 vs. 11.2.0.1) cannot be determined from the available evidence.
```

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg27019359.txt, ABSTRACT)
Title: IBM WebSphere Portal V6.1.0.5 and V6.1.5.2 hardware and software requirements - AIX - United States

Patch 4, 10.2.0.4 and 10.2.0.5 (patchset 8202632) (including RAC) (Supports Automatic Storage Management (ASM) Feature) 
    * Oracle 11gR2 V11.2.0.1 (including RAC) 
    * Oracle 11gR1 V11.1.0.7 (including RAC)
      
   
   
 * Microsoft SQL Server (Microsoft product site) [http://www.microsoft.com]  * Enterprise Edition 2008 SP1 [http://www.microsoft.com] 
    * Enterprise Edition 2005 SP3
   
   

[/support/docview.wss?uid=swg27019359&amp;aid=1] [/support/docview.wss?uid=swg27019359&amp;aid=1] [/support/docview.wss?uid=swg27019359&amp;aid=1] Java Database Connectivity (JDBC) Drivers [/support/docview.wss?uid=swg27019359&amp;aid=1]  * DataDirect Connect JDBC 4.0 (type 4) (DataDirect Connect JDBC product site [http://www.datadirect.com/products/jdbc/index.ssp]) 
 * DB2 Driver for JDBC and SQLJ 3.1 (type 2/4) 
 * JCC JDBC driver level 3.58.90 or above to connect to DB2 for z/OS Note: Use the JDBC drivers provided with DB2 LUW V9.7 FP2 when the Portal is not also running on z/OS 
 * Derby embedded JDBC Driver 
 * Microsoft SQL Server JDBC Driver 1.2 or 2.0 (Microsoft SQL Server JDBC Driver site [http://msdn.microsoft.com/en-us/data/aa937724.aspx]) 
 * Oracle 9i or 10g or 11g JDBC Driver Thin (type 4) (Oracle JDBC product site [http://www.oracle.com/technology/software/tech/java/sqlj_jdbc/index.html])

[/support/docview.wss?uid=swg27019359&amp;aid=1] [/support/docview.wss?uid

---

[S2] (swg1PM21697.txt, Overview)
Title: IBM PM21697: ORACLE HELPER CLASSES FOR 9I, 10G, AND 11G ARE NOT SET CORRECTLY. SUPERCEDES PM12028. - United States

Text:
  FIXES ARE AVAILABLE
6.1.0.5 Download: WebSphere Portal and WCM V6.1.0 fix pack 5 [http://www-01.ibm.com/support/docview.wss?uid=swg24027475]
Fixes integrated in WebSphere Portal V7.0 Combined Cumulative Fix [http://www-01.ibm.com/support/docview.wss?uid=swg24027254]
Recommended Updates for WebSphere Portal and IBM Web Content Manager V7.0 [http://www-01.ibm.com/support/docview.wss?uid=swg24027857]
6.1.0.6 Download: WebSphere Portal and WCM V6.1.0 fix pack 6 [http://www-01.ibm.com/support/docview.wss?uid=swg24030970]
7.0.0.2 Download: WebSphere Portal and WCM V7.0 fix pack 2 [http://www-01.ibm.com/support/docview.wss?uid=swg24031676]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS FIXED IF NEXT.
    
   
   

ERROR DESCRIPTION
 *  PM12028 [http://www-01.ibm.com/support/docview.wss?uid=swg1PM12028] added changes to the code to set the 11g Oracle Helper
   class in the JDBC Provider if the 11g driver was used.  This
   inadvertantly breaks the 9i helper class if 9i driver is used
   (10g was not affected).
   
   This fix corrects the problem so that 9i, 10g, and 11g helper
   classes are all set correctly.
   
   
    
   
   

LOCAL FIX
 *  Manually update the helper class in the JDBC provider to reflect
   the correct version.
   
   
    
   
   

PROBLEM SUMMARY
 *  Oracle Helper classes in the JDBC providers are not set up
   correctly by database-transfer and connect-database scripts.
   
   
    
   
   

PROBLEM CONCLUSION

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PM21697
   
   
 * REPORTED COMPONENT NAME
   WEBSPHERE PORTA
   
   
 * REPORTED COMPONENT ID
   5724E7600
   
   
 * REPORTED RELEASE
   610
   
   
 * STATUS
   CLOSED FIN
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2010-09-01
   
   
 * CLOSED DATE
   2011-04-04
   
   
 * LAST MODIFIED DATE
   2011-04-04
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION

APPLICABLE COMPONENT LEVELS
 * R610 PSY
   UP

---

[S3] (swg1PM12028.txt, Overview)
Title: IBM PM12028: DATABASE-TRANSFER DOES NOT SET UP ORACLE 11G HELPER CLASS CORRECTLY - United States

Text:
  FIXES ARE AVAILABLE
6.1.0.4 Download: WebSphere Portal and WCM V6.1.0 fix pack 4 & 6.1.5 fix pack 1 [http://www-01.ibm.com/support/docview.wss?uid=swg24026394]
6.1.0.5 Download: WebSphere Portal and WCM V6.1.0 fix pack 5 [http://www-01.ibm.com/support/docview.wss?uid=swg24027475]
6.1.0.6 Download: WebSphere Portal and WCM V6.1.0 fix pack 6 [http://www-01.ibm.com/support/docview.wss?uid=swg24030970]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  After configuring Portal with Oracle 11g, the Helper Class
   defined for in each of the WebSphere Appliction Server data
   sources is set for Oracle 9i.  It should be Oracle 11g.
   
   
    
   
   

LOCAL FIX
 *  Manually set the Helper Class after completing database-transfer
   
   
    
   
   

PROBLEM SUMMARY
 *  Database-transfer to Oracle 11g does not set up the Oracle 11g
   helper class for the datasources
   
   
    
   
   

PROBLEM CONCLUSION
 *  Updated scripts to set the Oracle 11g Helper classes for
   database-transfer and connect-database if Oracle 11g is being
   used.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PM12028
   
   
 * REPORTED COMPONENT NAME
   PORTAL EXPRESS
   
   
 * REPORTED COMPONENT ID
   5724E7799
   
   
 * REPORTED RELEASE
   61A
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2010-04-12
   
   
 * CLOSED DATE
   2010-04-21
   
   
 * LAST MODIFIED DATE
   2010-04-21
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   PORTAL EXPRESS
   
   
 * FIXED COMPONENT ID
   5724E7799
   
   

APPLICABLE COMPONENT LEVELS
 * R61A PSY
   UP
   
   
 * R61B PSY
   UP
   
   
 * R61C PSY
   UP

---

[S4] (swg21298347.txt, ANSWER)
Title: IBM WebSphere Application Server certification for Oracle11g - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 Is there detailed support and certification for Oracle11g on IBM® WebSphere® Application Server V6.1? 

ANSWER
Oracle11g certification was added to IBM® WebSphere® Application Server beginning with version 6.1.0.17. Prior to version 6.1.0.17, Oracle 11g was supported under the "Other configurations" section of our support statement. However, a minimum of WebSphere Application Server V6.1.0.11 is required as it fixes an Oracle 11g issue (PK47930).
In this context, the term Supported indicates that customers may open PMRs and obtain assistance from IBM support, the term Certified indicates supported and additionally that all WebSphere Application Server test suites were run against Oracle 11g and that Oracle 11g will be listed in the WebSphere Application Server supported software web page.

Note:


 * When configuring a datasource for connection to an Oracle 11g database in WebSphere Application Server version V6.1.0.17 and greater, the datasource data store helper class name must be set to Oracle 11g data store helper (classname Oracle11gDataStoreHelper).

 * When configuring a datasource for connection to an Oracle 11g database in a WebSphere Application Server version prior to V6.1.0.17, the datasource data store helper class name must be set to Oracle 10g data store helper (classname Oracle10gDataStoreHelper).

 * Oracle 11g patch #6406402 is required to resolve connection matching issues when TypeMap is used.

 * Oracle patch #6651027 is required to resolve an internal Oracle error (ora-0600) which is thrown when stressing the Oracle system.

 * Either of the following two JDBC drivers may be used to connect IBM WebSphere Application Server version V6.1.0.17 to an Oracle 11g database.  1. ojdbc5.jar which is an 11g driver. 
    2. ojdbc14.jar which is a 10g driver
   
   



Cross reference information Segment Product Component Platform Version Edition Application Servers WebSphere Application Server for z/OS DB Connections/Connection Pooling z/OS 6.1

---

[S5] (swg27020885.txt, ABSTRACT)
Title: IBM WebSphere Portal V7.0.0.2 hardware and software requirements - United States

10.2.0.4 and future fix packs All Applicable Solaris OS See Note #3 Oracle Database 11g Enterprise Edition Release 1 11.1.0.6 and future fix packs All Applicable Solaris OS See Note #3 Oracle Database 11g Enterprise Edition Release 1 11.1.0.7 and future fix packs All Applicable Solaris OS See Note #3 Oracle Database 11g Enterprise Edition Release 2 11.2.0.2 and future fix packs All Applicable Solaris OS See Note #3 Oracle Database 11g Standard Edition Release 1 11.1.0.6 and future fix packs All Applicable Solaris OS See Note #3 Oracle Database 11g Standard Edition Release 1 11.1.0.7 and future fix packs All Applicable Solaris OS See Note #3 Oracle Database 11g Standard Edition Release 2 11.2.0.2 and future fix packs All Applicable Solaris OS See Note #3 Identity Management IBM z/OS.e Security Server 1.6 and future fix packs All Applicable Solaris OS IBM z/OS.e Security Server 1.7 and future fix packs All Applicable Solaris OS IBM z/OS Security Server 1.6 and future fix packs All Applicable Solaris OS IBM z/OS Security Server 1.7 and future fix packs All Applicable Solaris OS Lotus Domino 8.0 and future fix packs (overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/support/domino/support.html] All Applicable Solaris OS Lotus Domino 8.0.1 and future fix packs (overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/support/domino/support.html] All Applicable Solaris OS Lotus Domino 8.0.2 and future fix packs (overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/support/domino/support.html] All Applicable Solaris OS Lotus Domino 8.5 and future fix packs (overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/support

---

[S6] (swg27014193.txt, ABSTRACT)
Title: IBM WebSphere Partner Gateway, Version 6.2, detailed system requirements - Linux on POWER - United States

Thin 10g R2 Type 4
      
   
   
 * Oracle 11g Enterprise Edition Release 1 - 11.1.0.6 (Oracle Database product website [http://www.oracle.com/database/index.html])

 * 
 *  Thin 11g R1 Type 4 
 * Oracle 11g Enterprise Edition Release 1 -11.1.0.7 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 11g R1 Type 4
   
   
   Note: This is supported for 6.2 FixPack 1 and not for 6.2.


Note: Support for Oracle databases does not include support for the Oracle Exadata platform. Supported Web servers [/support/docview.wss?uid=swg27014193&amp;aid=3] See WebSphere Application Server 6.1 detailed system requirements [http://www-1.ibm.com/support/docview.wss?rs=180&uid=swg27007651]for a list of supported Web Servers. Supported Web browsers [/support/docview.wss?uid=swg27014193&amp;aid=3] See WebSphere Application Server 6.1 detailed system requirements [http://www-1.ibm.com/support/docview.wss?rs=180&uid=swg27007651]for a list of supported Web Browsers. 
Note: 

 * 

Java [/support/docview.wss?uid=swg27014193&amp;aid=3]  * IBM 32-bit SDK for Linux on iSeries and pSeries , Java 2 Technology Edition, V5.0 SR8 
 * IBM 64-bit SDK for Linux on iSeries and pSeries , Java 2 Technology Edition, V5.0 SR8 


Note: 
Installation of SR8 [http://www-01.ibm.com/support/docview.wss?rs=180&uid=swg24020073] is mandatory before installing WebSphere Partner Gateway.

Supported LDAP servers (required only to support optional functions) [/support/docview.wss?uid=swg27014193&amp;aid=3] See WebSphere Application Server 6.1 detailed system requirements [http://www-1

---

[S7] (swg27014192.txt, ABSTRACT)
Title: IBM WebSphere Partner Gateway, Version 6.2, detailed system requirements - AIX - United States

&uid=swg27007053]) 
 * IBM DB2 Workgroup Server Edition 9.5 with Fix Pack 2, Fix Pack 4, Fix Pack 4a, Fix Pack 5 (DB2 Universal Database product website [http://www.ibm.com/support/docview.wss?rs=71&uid=swg27007053]) 


 * Oracle 9i Enterprise Edition Release 2 - 9.2.0.8 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R1 Type 4
   
   
 * Oracle 10g Enterprise Edition Release 1 - 10.1.0.5 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R1 Type 4
   
   

 * Oracle 10g Enterprise Edition Release 2 - 10.2.0.4 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R2 Type 4
      
   
   
 * Oracle 10g Enterprise Edition Release 2 - 10.2.0.5 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R2 Type 4
   
   
 * Oracle 11g Enterprise Edition Release 1 - 11.1.0.6 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 11g R1 Type 4
   
   
 * Oracle 11g Enterprise Edition Release 1 -11.1.0.7 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 11g R1 Type 4
   
   
   Note: This is supported for 6.2 FixPack 1 and not for 6.2.


Note: Support for Oracle databases does not include support for the Oracle Exadata platform. Supported Web servers [/support/docview.wss?uid=swg27014192&amp;aid=3] See WebSphere Application Server 6.1 detailed system requirements [http://www-1.ibm.com/support/docview.wss?rs=180&uid=swg27007651]for a list of

---

[S8] (swg27014199.txt, ABSTRACT)
Title: IBM WebSphere Partner Gateway, Version 6.2, detailed system requirements - Windows - United States

&uid=swg27007053]) 
 * IBM DB2 Workgroup Server Edition 9.5 with Fix Pack 2, Fix Pack 4, Fix Pack 4a, Fix Pack 5 (DB2 Universal Database product website [http://www.ibm.com/support/docview.wss?rs=71&uid=swg27007053]) 
 * Oracle 9i Enterprise Edition Release 2 - 9.2.0.8 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R1 Type 4
   
   
 * Oracle 10g Enterprise Edition Release 1 - 10.1.0.5 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R1 Type 4
   
   

 * Oracle 10g Enterprise Edition Release 2 - 10.2.0.4 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R2 Type 4 
   
   
 * Oracle 10g Enterprise Edition Release 2 - 10.2.0.5 (Oracle Database product website [http://www.oracle.com/database/index.html])  * 
    * 
    *  Thin 10g R2 Type 4 
   
   
 * Oracle 11g Enterprise Edition Release 1 - 11.1.0.6 (Oracle Database product website [http://www.oracle.com/database/index.html])


 * 
 *  Thin 11g R1 Type 4 
 * Oracle 11g Enterprise Edition Release 1 -11.1.0.7 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 11g R1 Type 4
   
   
   Note: This is supported for 6.2 FixPack 1 and not for 6.2.


Note: Support for Oracle databases does not include support for the Oracle Exadata platform. Supported Web servers [/support/docview.wss?uid=swg27014199&amp;aid=3] See WebSphere Application Server 6.1 detailed system requirements [http://www-1.ibm.com/support/docview.wss?rs=180&uid=swg27007651]for a list of supported Web Servers. Supported Web
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_06`

### Question
```text
How to change the maximum string length for properties in FileNet Administration Console for Content Engine (ACCE)

I am trying to change the maximum string length in ACCE like we do in FileNet Enterprise Manager, but in the more Tab, I am not seeing the option. In this case, how can I change it? 
```

### Answer A
```text
**Verified from excerpts:**
- In ACCE, property definitions are **not** modified via a "More" tab. Instead, open the Class Definition, click the **Properties** tab, open the **Property Definitions** drop-down, and select the property you want to modify. ACCE opens that property definition in a **separate new tab** listing all its properties [S1][S2][S3].
- On that new tab, you can "modify the property definition as required" [S1] — this is where the maximum string length setting is accessible, since the tab lists "all the properties" of the property definition [S2].
- There is **no Save button** on the property definition tab itself. After making changes, switch back to the calling tab (which will display an asterisk `*`) and press **Save** [S6]. Then select the Document tab (now marked `Document *`) and click **Save** again, followed by **Close** [S6].

**Conditional guidance / prerequisites:**
- **If the property is inherited from a parent class**, changes to the maximum string length must be made in the class where the property is **defined**, not in the class that inherits it. Verify this by checking the Property Definitions tab: if the "Inherited Properties" checkbox is not selected and the property is no longer visible, it was not defined in that class. Make the change in the defining class, then propagate to inheriting classes [S5].
- **If you receive an Oracle ORA-29885 error** when attempting to change the maximum string length, an Oracle database index is defined on the column corresponding to the property template. Remove that index via database tools (or via the Set/Remove index option in FileNet Enterprise Manager), then change the maximum string length, and rebuild the index [S7].

**Limitations / unconfirmed applicability:**
- The provided excerpts do **not** explicitly name the exact field label "Maximum String Length" in the ACCE property definition tab; they only state that the tab lists "all the properties" [S2] and that you can "modify the property definition as required" [S1]. The exact field name is therefore unconfirmed from these sources.
- The excerpts do **not** mention a "More" tab at all. The user's reference to a "More" tab is not addressed, so we cannot confirm whether the option is supposed to appear there or whether its absence is expected behavior.
- The troubleshooting steps in [S5] and [S7] are described in the context of **FileNet Enterprise Manager (FEM)**, not ACCE. Their direct applicability to ACCE is not explicitly confirmed in the excerpts.
- The E_CONSTRAINT_VIOLATED error shown in [S4] is a symptom of a failed maximum string length change in ACCE, but the excerpts do not provide a specific resolution for that error in ACCE.
```

### Answer B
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

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21696083.txt, ANSWER)
Title: IBM How to overwrite property definition properties in a class via IBM Administration Console for Content Platform Engine (ACCE)? - United States

Text:
ACCE; CE; Property; FEM TECHNOTE (FAQ)

QUESTION
 With IBM FileNet Enterprise Manager (FEM), we can follow the steps below to overwrite the property definition in a document class

1. Launch FEM
2. Expand the object store and document class tree. Right click on the document class and select "Properties"
3. Go to "Properties Definitions" tab, highlight the property definition and click "Edit"
4. Make the modification and click OK
5. Click OK again to save the change

How to perform the same operation with FileNet Content Engine - ACCE? 

ANSWER
Follow the below steps to update the property definition properties on ACCE: 




 1. Launch ACCE 
 2. Expand the object stores folder and click the object store to open the Object store tab 
 3. Expand the Data Design folder and Classes folder. Click the document class to open Document Class tab 
 4. From Properties tab, open Property Definitions drop down and select the property definition you want to modify 
 5. ACCE will open that property definition in a new Properties tab 
 6. Modify the property definition as required 
 7. Go back to the Class Definition tab and click Save

---

[S2] (swg21680952.txt, ANSWER)
Title: IBM The Property Definition window in Administrative Console for Content Engine (ACCE) does not show the same properties as in FileNet Enterprise Manager (FEM). - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 The Property Definition window ((from Document Class > Property Definitions tab > [property link])) in Administrative Console for Content Engine (ACCE) does not show the same properties as in FileNet Enterprise Manager (FEM). How do I view the properties of a Property Definition in ACCE? 

ANSWER
Property Definition properties can be viewed as follows:
1. Using ACCE, open the Class Definition
2. Click Properties tab
3. Open Property Definitions drop down and select property to modify.
4. ACCE will open the property in separate tab listing all the properties.

---

[S3] (swg21699480.txt, ANSWER)
Title: IBM How can the "Is Value Required field"  be changed on a property in ACCE - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 How can the "Is Value Required" field be changed on a property that is part of a class in FileNet Content Engine Administration Console for Content Platform Engine (ACCE) changed. 

ANSWER
 

 1. Access ACCE
    
    
 2. Click on the Class where the property resides
    
    
 3. Click on the Properties Tab
    
    
 4. In the Property Name Column go to Property Definitions
    
    
 5. Click the drop down arrow and scroll and choose the Property where the value needs to be changed
    
    
 6. This will then change to the Properties of the Property value chosen in #5
    
    
 7. In the Property Name column find Is Value Required
    
    
 8. Change the Value from either True or False

---

[S4] (swg22013486.txt, SYMPTOM)
Title: IBM E_CONSTRAINT_VIOLATED - Cannot change property max string length in ACCE - United States

DBStatementList.getNextResult(DBStatementList.java:601)\n at com.filenet.engine.dbpersist.DBStatementAlter.process(DBStatementAlter.java:997)\n at com.filenet.engine.dbpersist.DBStatementAlter.process(DBStatementAlter.java:941)\n at com.filenet.engine.persist.PropertyDefinitionPersister.resizeColumn(PropertyDefinitionPersister.java:2508)\n at com.filenet.engine.persist.PropertyDefinitionPersister.updateColumn(PropertyDefinitionPersister.java:2609)\n at com.filenet.engine.persist.PropertyDefinitionPersister.preExecuteChange(PropertyDefinitionPersister.java:185)\n at com.filenet.engine.persist.DependentPersister.applyChanges(DependentPersister.java:331)\n at com.filenet.engine.persist.DependentPersister.preChangeDependentList(DependentPersister.java:124)\n at com.filenet.engine.persist.ClassDefinitionPersister.preExecuteChange(ClassDefinitionPersister.java:481)\n at com.filenet.engine.persist.IndependentPersister.executeChangeWork(IndependentPersister.java:499)\n at com.filenet.engine.persist.IndependentPersister.executeChange(IndependentPersister.java:333)\n at com.filenet.engine.persist.SubscribablePersister.executeChange(SubscribablePersister.java:177)\n at com.filenet.engine.jca.impl.RequestBrokerImpl.executeChanges(RequestBrokerImpl.java:1487)\n at com.filenet.engine.jca.impl.RequestBrokerImpl.executeChanges(RequestBrokerImpl.java:1345)\n at com.filenet.engine.ejb.EngineCoreBean._executeChanges(EngineCoreBean.java:619)\n at com.filenet.engine.

---

[S5] (swg21385716.txt, CAUSE)
Title: IBM Error when changing the maximum string length of a document class property using IBM FileNet Enterprise Manager - United States

Text:
document class; maximum string length; content engine; ce; filenet enterprise manager; fem TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Administrators get a FileNet Content Engine Administration Error Message using IBM FileNet Enterprise Manager when changing the maximum string length of a document class property and are unable to change the property.

Error Message: 
An automation operation threw a dispatch exception, code=0. The operation violates a contraint of the implementation. 

SYMPTOM
Error Message: 

An automation operation threw a dispatch exception, code=0. The operation violates a constraint of the implementation. 

 * Document class property's Maximum String Length cannot be changed. 
 * Document class property is a string data type


CAUSE
The Document Class Property was inherited from a parent Document Class. Changes to the property must be done in the Document Class where it is defined and not in Document Classes that inherit the property.

DIAGNOSING THE PROBLEM
Check the Property Definitions tab of the Document Class where the change is being attempted. If the Inherited Properties checkbox is not selected and the property is no longer visible, it was not defined in this class.



RESOLVING THE PROBLEM
Make the desired changes in the Document Class where the property is defined and then propagate the change to the classes that inherit the property.

---

[S6] (swg21694202.txt, CAUSE)
Title: IBM Changing the default value for an IBM FileNet Content Engine - Property Definition using ACCE - United States

Text:
acce; property definition TECHNOTE (FAQ)

QUESTION
 Using ACCE, how do I change a default value for a Property Definition? 

CAUSE
With the release of IBM FileNet Content Platform Engine version 5.2.1, FileNet Enterprise Manager is deprecated and is replaced with ACCE.

ANSWER
Via ACCE, select the document class that the Property Definition is assigned to: 

 1. Select "Properties" 
 2. Locate the "Property Definitions" drop down and select the respective property definition to be updated. (A new tab will open) [/support/docview.wss?uid=swg21694202&aid=1] [/support/docview.wss?uid=swg21694202&aid=1] 
 3. On the new tab, scroll down and locate "Property Default String" 
 4. Update the default value 
 5. There is no "save" button on this screen. Switch back to the calling tab that will display an "*" and press "save" 
 6. After updating the "Property Default String", select the Document tab now marked as "Document *" [/support/docview.wss?uid=swg21694202&aid=2] [/support/docview.wss?uid=swg21694202&aid=2] 
 7. Select "Save" to save the updated "Property Default String" followed by "Close" to close the Document class and Property Template tabs [/support/docview.wss?uid=swg21694202&aid=3] [/support/docview.wss?uid=swg21694202&aid=3]

---

[S7] (swg21461800.txt, RESOLVING THE PROBLEM)
Title: IBM Modifying property definition string length results in Oracle ORA-29885 error - United States

Text:
ORA-29885; Maximum String Length TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 FileNet Content Engine modifying property definition string length results in Oracle ORA-29885 error. 

SYMPTOM
When attempting to modify a property definition's maximum string length value in FileNet Enterprise Manager may result in an error message: 

An error occurred accessing the database. Error code: 29,885, Message: 'ORA-29885:domain index is defined on the column to be modified.


RESOLVING THE PROBLEM
An Oracle database index is defined on the column which corresponds to the property template that is being modified in FileNet Enterprise Manager. Remove the index via database tools or if the Set/Remove index option is available, via FileNet Enterprise Manager. The Maximum String Length may then be changed and the database index may be rebuilt.

---

[S8] (swg21997129.txt, ANSWER)
Title: IBM How to define ICM properties as "long string" - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 According to Knowledge Center below, properties as "long string" can be defined to make allocation size to less size. How do you define them concretely ?

Adding and reusing properties
https://www.ibm.com/support/knowledgecenter/en/SSCTJ4_5.2.1/com.ibm.casemgmt.help.doc/acmsdh02.htm [https://www.ibm.com/support/knowledgecenter/en/SSCTJ4_5.2.1/com.ibm.casemgmt.help.doc/acmsdh02.htm]

Minimize database row sizes
http://www.ibm.com/support/knowledgecenter/en/SSNW2F_5.2.1/com.ibm.p8.ce.admin.tasks.doc/objectstores/os_minimize_db_row_size.htm [http://www.ibm.com/support/knowledgecenter/en/SSNW2F_5.2.1/com.ibm.p8.ce.admin.tasks.doc/objectstores/os_minimize_db_row_size.htm]

"Consider the data type used for a string property because it can affect the row size. A string property with a large allocation size takes far less space in the row if it is created as a long string data type; however, long strings have functional limitations. Using an integer for representing values takes less space compared to a string. For more information about the differences between short and long string data types, see "Short or long custom string properties" in Selected property descriptions." 

ANSWER
Case Manager Builder does not allow for the creation of Long String properties as a part of the solution, but we do support re-using long string properties. 
The steps are as follows:

1. Start the New Property Template wizard uing ACCE.
2. Specify "String" data type for the property.
3. Set check on "Set other attributes" check box on "Single or Multi-Value?" panel.
4. Set check on "Use long-string table column" check box on "Additional Property Template Attributes" panel.

As re-using properties are not included the solution package when exported and included, IBM FileNet Deployment Manager (FDM) must be used to migrate the long string properties (like any externally defined reused property).
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_07`

### Question
```text
What is the meaning of value "unknown" for ITCAM WAS Application Status attribute?

I am getting alerts from a situation containing the following statement in its formula

*IF *VALUE Application_Health_Status.Application_Status *NE Running

I've found out this happens because the application status for one application is "Unknown" in the Application Health workspace.

Why was the application status"Unknown", what does it mean? 
```

### Answer A
```text
**Verified from excerpts:**
- In the ITCAM Application Health workspace, a status of **"Unknown"** means **baselining has not started or has not been calculated** [S4].
- Once baselining is complete, the **Unknown** values in Application Health should change to **Good**, **Fair**, or **Bad** depending on threshold values [S4].
- By default, baselining is enabled with the **WasAppDiscovered** situation; if that situation is not enabled, it should be enabled and assigned to the ITCAM App Server managing system list [S4].
- To start baselining: in TEPS, select **Application Health** → **Workspace** → **Application Registry**; if the baselining columns are blank, baselining has not started. Then select **Application Health** → **Workspace** → **Application Health status**; if you see **Unknown**, baselining has not started or not been calculated. Highlight the application, select the yellow chain link, select **Application Configuration Details**, select **All**, right-click → **Take Action** → **Select** → **Start_Baselining**, and set **Period** (2 days), **Update_Interval** (every 2 hours), and **Run_Clean** = 1. Hit OK twice; you should get a **Command completed successfully** message [S4].
- If you get a **Baselining_Already_Active** message, do another **Take Action** → **Stop_Baselining** first if you want to run baselining again [S4].
- Before starting baselining, ensure there is typical or normal load on the server so the baseline threshold values are set correctly [S4].

**Conditional guidance / prerequisites:**
- If the **WasAppDiscovered** situation is not enabled, enable it and assign it to the ITCAM App Server managing system list before starting baselining [S4].
- If applications are not discovered/enabled for monitoring, check the **Application Registry** workspace to see if the application status is set to **Enabled**; if not, associate the **WasAppDiscovered** situation with the **Application Health** navigator item, or run the **Set_Application_Monitoring** take action and change **Mon_Status** from 0 to 1 [S6]. (This is conditional on the application not being enabled for monitoring, which is not confirmed from your description.)

**Limitations / unconfirmed applicability:**
- The excerpts do not provide an exhaustive list of causes for the ITCAM **Application_Health_Status.Application_Status = Unknown** value. The only excerpt that directly defines **Unknown** in the Application Health status is [S4], and it is documented for ITCAM for Web Resources (J2EE TEMA) 6.1/6.2 Advanced; applicability to your exact ITCAM version/agent is unconfirmed.
- [S1], [S2], and [S5] describe **unknown** application status in the WebSphere Application Server Administrative Console (e.g., an erroneous file in the clusters directory [S1], an Administrative Agent scenario [S2], and a status-job APAR [S5]), not the ITCAM Application Health status attribute. They are not directly linked to the ITCAM **Application_Health_Status.Application_Status** value in the provided excerpts.
- [S3] describes ITCAM application monitoring status being reset to **DISCOVERED**/**UNDEPLOYED** after TEMA synchronization before the Data Collector initializes, not **Unknown** [S3].
- [S6] addresses a blank **Application Health Summary** workspace and applications not discovered/enabled, not the **Unknown** status [S6].
- No excerpt provides a complete compatibility matrix or version-specific fix for your exact setup.
```

### Answer B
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

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21264828.txt, CAUSE)
Title: IBM Application Status in the Administrative Console is unknown - United States

Text:
WASADM; cluster; application; status; console; adminconsole; appstatus; unknown TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Even though the Enterprise Applications are running properly, the Administrative Console reports the Applications' status as unknown. The Application Servers and NodeAgents status do report correctly, the issue is only with applications. 

SYMPTOM
After following the Administrative Console Mustgather [http://www-1.ibm.com/support/docview.wss?rs=180&uid=swg21199337], the Dmgr trace shows the following: 

[6/21/07 9:04:10:221 EDT] 00002fff AbstractStatu 3 Cluster Target - MyCluster
[6/21/07 9:04:10:221 EDT] 00002fff AbstractStatu 3 Failed to load cluster context while determining application status: java.lang.NullPointerException
at com.ibm.ws.management.status.AbstractStatusReport.getAppState(AbstractStatusReport.java:266)
at com.ibm.ws.management.status.AbstractStatusReport.getAppState(AbstractStatusReport.java:239)
at com.ibm.ws.management.status.AbstractStatusReport.generateAppState(AbstractStatusReport.java:184)
at com.ibm.ws.management.status.AbstractStatusReport.generate(AbstractStatusReport.java:172)
at com.ibm.ws.management.status.DeploymentManagerStatusCache._sendReport(DeploymentManagerStatusCache.java:354)
at com.ibm.ws.management.status.DeploymentManagerStatusCache._sendReport(DeploymentManagerStatusCache.java:334)
at com.ibm.ws.management.status.AbstractStatusCache$StatusCacheRefreshThread.run(AbstractStatusCache.java:1454)

[6/21/07 9:04:10:223 EDT] 00002fff AbstractStatu 3 Server Target Count: 0
[6/21/07 9:04:10:223 EDT] 00002fff AbstractStatu 3 Application Started Count: 0
[6/21/07 9:04:10:223 EDT] 00002fff AbstractStatu 3 Application Stopped Count: 0
[6/21/07 9:04:10:224 EDT] 00002fff AbstractStatu < getAppState - ExecutionState.UNAVAILABLE Exit


CAUSE
The problem is being caused by an erroneous file in the install_root/config/cells/[cellName]/clusters/ directory. This could be a .jar file, .xml file, .log file, etc...

There should be no files under the clusters directory, except a directory whose name is the cluster name.


RESOLVING THE PROBLEM
Remove the extra file from the configuration. Then synchronize the changes and restart all the servers (Dmgr, NodeAgent, and Application Servers).

---

[S2] (swg1PM61524.txt, PROBLEM SUMMARY)
Title: IBM PM61524: AFTER USING ADMINISTRATIVE AGENT TO CREATE NEW BASE SERVER AND INSTALL AN APPLICATION, THE APPLICATION STATUS IS UNKNOWN - United States

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of WebSphere Application Server   *
   *                  versions 7 and 8 who make use of the        *
   *                  Administrative Agent.                       *
   ****************************************************************
   * PROBLEM DESCRIPTION: Application status is reported as       *
   *                      unknown if the application is           *
   *                      installed to a new server that is       *
   *                      created after the node is registered    *
   *                      to an Administrative Agent.             *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   Application status is reported as unknown if the application
   is installed to a new server that is created after the node is
   registered to an Administrative Agent. When the Administrative
   Agent is restarted it will show the correct status.

PROBLEM CONCLUSION
 *  Code is changed to properly support Administrative Agent.
   The fix for this APAR is currently targeted for inclusion in
   fix packs 7.0.0.25, 8.0.0.4 and 8.5.0.1. Please refer to the
   recommended updates page for delivery information:
   http://www.ibm.com/support/docview.wss?rs=180&uid=swg27004980 [http://www.ibm.com/support/docview.wss?rs=180&uid=swg27004980]

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PM61524
   
   
 * REPORTED COMPONENT NAME
   WEBSPHERE APP S
   
   
 * REPORTED COMPONENT ID
   5724J0800
   
   
 * REPORTED RELEASE
   700
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2012-03-29
   
   
 * CLOSED DATE
   2012-05-09
   
   
 * LAST MODIFIED DATE
   2012-05-09
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   WEBSPHERE APP S
   
   
 * FIXED COMPONENT ID
   5724J0800
   
   

APPLICABLE COMPONENT LEVELS
 * R700 PSY
   UP
   
   
 * R800 PSY
   UP
   
   
 * R850 PSY
   UP

---

[S3] (swg1PM80532.txt, Overview)
Title: IBM PM80532: APPLICATION MONITORING STATUS RESET TO DISCOVERED IF TEMA SYNCHRONIZATION TAKES PLACE BEFORE DATA COLLECTOR INITIALISES - United States

Text:
  FIXES ARE AVAILABLE
7.1.0.3-TIV-ITCAMAD-IF0005: ITCAM for Application Diagnostics V7.1 FP3 IF5 [http://www-01.ibm.com/support/docview.wss?uid=swg24033938]
7.1.0.3-TIV-ITCAMAD-IF0004: ITCAM for Application Diagnostics V7.1 FP3 IF6 [http://www-01.ibm.com/support/docview.wss?uid=swg24034668]
7.1.0.3-TIV-ITCAMAD-IF0008: ITCAM for Application Diagnostics V7.1 FP3 IF8 [http://www-01.ibm.com/support/docview.wss?uid=swg24037994]
7.1.0-TIV-ITCAMAD-FP0004: ITCAM for Application Diagnostics V7.1 Fix Pack 4 [http://www-01.ibm.com/support/docview.wss?uid=swg24041705]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Problem Abstract:
   Application monitoring status reset to DISCOVERED if TEMA
   synchronization takes place before Data Collector has
   initialised
   
   ---------------------------------
   Users Affected:
   All users of ITCAM for WebSphere agent.
   
   ---------------------------------
   Problem Description:
   After a period of running the status of applications which had
   monitoring enabled is reset to DISCOVERED. If the
   WASAppDiscovered situation is not running this can lead to a
   period of time when the application is not being monitored (The
   WASAppDiscovered situation is disabled in this case as the
   customer does not wish to enable monitoring for all
   applications)
   
   Current scenario of recreating:
   1. start the KYN TEMA and disable the WasAppDiscovered situation
   2. Generate conditions where the CPU usage is as close to 100%
   utilization as possible
   3. start WAS (or restart WAS)
   
   After WAS restarts the DC will reconnect to the TEMA agent. On
   connection the TEMA synchronizes the application list and
   status' with the DC.
   Sometimes the DC initialization does not finish before TEMA
   synchronization request, and the list of applications is not
   complete, or even empty, which causes the application status to
   then be reset to UNDEPLOYED.
   After the DC initialization is complete, the status is moved to
   DISCOVERED.
   
   (When the status changes to UNDEPLOYED this may not be visible
   due to the timing when samples are taken)
   
   ---------------------------------
   Keyword/Symptom: INCORROUT
   
   ---------------------------------
   Component ID: 5724Y92WD
   
   ---------------------------------
   Severity: 2
   
   ---------------------------------
   Local Fix/Workaround:
   N/A
   
   ---------------------------------
   Approvals:
   
   L2: Oneil Richardson
   L3: Arkadiusz Biegun
   ---------------------------------
   
   
    
   
   

LOCAL FIX
 *  N/A
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: Users of ITCAM for WebSphere 7.1
   ****************************************************************
   * PROBLEM DESCRIPTION: WebSpere server restart may cause
   * reset of monitoring application status to DISCOVERED.
   ****************************************************************
   * RECOMMENDATION: Update KYN agent to version 7.1.0.3 IF5
   * or newer.
   ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  Some conditions, like high CPU or disk busy might cause, that
   DC connects to TEMA before it is fully initialized, and then
   during application info synchronization, application are
   wrongly "discovered" again".
   
   The fix for this APAR is contained in the following maintenance
   packages:
           | interim fix | 7.1.0.3-TIV-ITCAMAD-IF0005
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PM80532
   
   
 * REPORTED COMPONENT NAME
   TCAM AD WAS TEM
   
   
 * REPORTED COMPONENT ID
   5724Y92WD
   
   
 * REPORTED RELEASE
   710
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2013-01-14
   
   
 * CLOSED DATE
   2013-02-01
   
   
 * LAST MODIFIED DATE
   2013-02-01
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   TCAM AD WAS TEM
   
   
 * FIXED COMPONENT ID
   5724Y92WD
   
   

APPLICABLE COMPONENT LEVELS
 * R710 PSY
   UP

---

[S4] (swg21653905.txt, ANSWER)
Title: IBM How to enable Baselining in your monitored application. - United States

Text:
tema enable baselining Unknown application health status CAMADALL CAMADINST TECHNOTE (FAQ)

THIS DOCUMENT APPLIES ONLY TO THE FOLLOWING LANGUAGE VERSION(S):
 US English 

QUESTION
 Steps to enable Baselining in your monitored application. 

ANSWER
The health of the monitored application is calculated against an internally stored baseline threshold. The baselining of the application is a process that uses a pre-defined mathematical and statistical method to automatically calculate a threshold based on response time information typically collected over a period of time (few days to few weeks.) 

By default baselining gets enabled with a situation WasAppDiscoverd. This situation is enabled by default and will discover new applications then run a take action to start the baselining. So if this situation is not enabled then you should enable it and assign to the ITCAM App Server managing system list. 

You want to do baselining with normal or typical load on the server over a period of few days to few weeks, or even few months. The performance of the application under this load is considered good (you will see "Good"" in the Application Health views) and deviation from this performance indicates degrading health ("Bad" or "Fair" in the Application Health views) of the monitored application. 

To start baselining for your application server, please follow these steps: 

(Note 1: in this example, I've used a WebSphere-based application but you can also do the same for any application on your J2EE agent also.) 

(Note 2: Before beginning baselining, make sure you have typical or normal load on the server to set the baselining threshold values.) 

1. Login to your TEPS, select Application Health, right-click on it, go to Workspace and select Application Registry. Look at the panels on the right and observe the baselining columns. If they're blank, your baselining has not been started. 

2. Next select Application Health, right-click on it, go to Workspace and select Application Health status. If you see Unknown, then you know the baselining has not started or not been calculated. 

3. High-lite your application, select the small yellow chain link in the first unnamed column and select Application Configuration Details. See screenshot here: 

[/support/docview.wss?uid=swg21653905&aid=1] [/support/docview.wss?uid=swg21653905&aid=1] 

4. In the bottom panel on the right select the line that says All and high-lite it. Then right-click it, select Take Action and Select. In the pull-down, select Start_Baselining and enter the Period (2 days), Update_Interval (every 2 hours), and Run_Clean set to 1 (clean start.) If you wish, you can change these values to whatever you want. 

See screenshots here:
[/support/docview.wss?uid=swg21653905&aid=2] [/support/docview.wss?uid=swg21653905&aid=2]
[/support/docview.wss?uid=swg21653905&amp;aid=3]
Hit OK twice and you should get a Command completed successfully message. (Note: If you get a Baselining_Already_Active message in the pop-up window, then you should do another Take Action and Stop_Baselining first if you want to do the baselining again.)

Once you have the baselining active, let it run for the period of time with typical load on the server. After the baselining is complete, the Unknown values in the Application Health should now change to Good or Fair or Bad depending on threshold values.

 


Cross reference information Segment Product Component Platform Version Edition Systems and Asset Management Tivoli Composite Application Manager for Web Resources ITCAM for Web Resources (J2EE TEMA) AIX, HP-UX, Linux, Solaris, Windows, Solaris Opteron 6.1, 6.2 Advanced 
PRODUCT ALIAS/SYNONYM
 ITCAM ITCAM4AD ITCAMfAD TEMA ITCAM for Web Resources

---

[S5] (swg1PM41799.txt, Overview)
Title: IBM PM41799: APPLICATION STATUS REPORTED AS UNKNOWN AFTER RUNNING THE STATUS JOB FROM THE JOB MANAGER. - United States

Text:
z/os  FIXES ARE AVAILABLE
7.0.0.21: WebSphere Application Server V7.0 Fix Pack 21 [http://www-01.ibm.com/support/docview.wss?uid=swg24031366]
8.0.0.2: WebSphere Application Server V8.0 Fix Pack 2 [http://www-01.ibm.com/support/docview.wss?uid=swg24031368]
8.0.0.3: WebSphere Application Server V8.0 Fix Pack 3 [http://www-01.ibm.com/support/docview.wss?uid=swg24032315]
7.0.0.23: WebSphere Application Server V7.0 Fix Pack 23 [http://www-01.ibm.com/support/docview.wss?uid=swg24032493]
8.0.0.4: WebSphere Application Server V8.0 Fix Pack 4 [http://www-01.ibm.com/support/docview.wss?uid=swg24033190]
7.0.0.25: WebSphere Application Server V7.0 Fix Pack 25 [http://www-01.ibm.com/support/docview.wss?uid=swg24033267]
8.0.0.5: WebSphere Application Server V8.0 Fix Pack 5 [http://www-01.ibm.com/support/docview.wss?uid=swg24033754]
7.0.0.27: WebSphere Application Server V7.0 Fix Pack 27 [http://www-01.ibm.com/support/docview.wss?uid=swg24033882]
8.0.0.6: WebSphere Application Server V8.0 Fix Pack 6 [http://www-01.ibm.com/support/docview.wss?uid=swg24034673]
7.0.0.29: WebSphere Application Server V7.0 Fix Pack 29 [http://www-01.ibm.com/support/docview.wss?uid=swg24034966]
8.0.0.7: WebSphere Application Server V8.0 Fix Pack 7 [http://www-01.ibm.com/support/docview.wss?uid=swg24035457]
8.0.0.8: WebSphere Application Server V8.0 Fix Pack 8 [http://www-01.ibm.com/support/docview.wss?uid=swg24036729]
7.0.0.31: WebSphere Application Server V7.0 Fix Pack 31 [http://www-01.ibm.com/support/docview.wss?uid=swg24036768]
7.0.0.27: Java SDK 1.6 SR13 FP2 Cumulative Fix for WebSphere Application Server [http://www-01.ibm.com/support/docview.wss?uid=swg24035324]
7.0.0.33: WebSphere Application Server V7.0 Fix Pack 33 [http://www-01.ibm.com/support/docview.wss?uid=swg24037573]
8.0.0.9: WebSphere Application Server V8.0 Fix Pack 9 [http://www-01.ibm.com/support/docview.wss?uid=swg24037574]
7.0.0.35: WebSphere Application Server V7.0 Fix Pack 35 [http://www-01.ibm.com/support/docview.wss?uid=swg24038310]
8.0.0.10: WebSphere Application Server V8.0 Fix Pack 10 [http://www-01.ibm.com/support/docview.wss?uid=swg24039242]
7.0.0.37: WebSphere Application Server V7.0 Fix Pack 37 [http://www-01.ibm.com/support/docview.wss?uid=swg24039338]
8.0.0.11: WebSphere Application Server V8.0 Fix Pack 11 [http://www-01.ibm.com/support/docview.wss?uid=swg24040425]
7.0.0.39: WebSphere Application Server V7.0 Fix Pack 39 [http://www-01.ibm.com/support/docview.wss?uid=swg24041013]
8.0.0.12: WebSphere Application Server V8.0 Fix Pack 12 [http://www-01.ibm.com/support/docview.wss?uid=swg24041590]
7.0.0.41: WebSphere Application Server V7.0 Fix Pack 41 [http://www-01.ibm.com/support/docview.wss?uid=swg24041931]
8.0.0.13: WebSphere Application Server V8.0 Fix Pack 13 [http://www-01.ibm.com/support/docview.wss?uid=swg24042746]
7.0.0.43: WebSphere Application Server V7.0 Fix Pack 43 [http://www-01.ibm.com/support/docview.wss?uid=swg24043400]
8.0.0.14: WebSphere Application Server V8.0 Fix Pack 14 [http://www-01.ibm.com/support/docview.wss?uid=swg24044096]
7.0.0.45: WebSphere Application Server V7.0 Fix Pack 45 [http://www-01.ibm.com/support/docview.wss?uid=swg24044551]
8.0.0.15: WebSphere Application Server V8.0 Fix Pack 15 [http://www-01.ibm.com/support/docview.wss?uid=swg24044734]
Obtain the fix for this APAR.


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.

---

[S6] (swg21668764.txt, ANSWER)
Title: IBM Application Health Summary workspace is blank - United States

Text:
ITCAM; monitoring; apps; CAMADALL; CAMADTEPDATA TECHNOTE (FAQ)

QUESTION
 The WAS Admin Console shows there are applications present and running, but these are not visible in the Application Health Summary ITCAM workspace. 

ANSWER
If the relevant provided out of the box situations are not being used, it is possible that the applications have not yet been discovered and enabled for monitoring.

Check in the Application Configuration workspace (found by right clicking on the Application Health navigator icon and selecting Application Registry) to see if the status of the application is set to "Enabled".

You can try to associate the WasAppDiscovered situation with the Application Health navigator item, e.g. this way:

(1) Right click on Application Health navigator item in the TEP 
(2) Select 'Situations' and then select 'WebSphere App Server' 
(3) Click on the icon to set Situation filter criteria (4 downward pointing arrows icon) 
(4) Tick the box 'Eligible for association' and select OK 
(5) Right click on WasAppDiscovered and select 'Associate' 
(6) Ok the situations box and close

You should be able to see all discovered applications at once in the Application Health Summary view at this point.

Alternatively you can run the Take Action Set_Application_Monitoring on specific applications this way: 

- Access the TEP, select the Navigator item "Application Health". Right click on this navigator item and select workspaces and then the workspace "Application Registry". 
- Right click on the applications that are presented and have a status of disabled or discovered in the view then select "take action". 
- Select the take action "Set_Application_Monitoring". All of the values for the take action will be filled in automatically. Change the value Mon_Status from 0 to 1 to enable Application monitoring.
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_08`

### Question
```text
How to start PC DMgr as a Windows service?

 hi all. I just installed BPM 8.5.0.1 Process Center on a Windows 2008 R2 cloud server. The default BPM85 typical installation installs ProcessCenter Quickstart web page for starting the Dmgr and NodeMgr servers using the installation admin user . However, logout stops the services started by and attached to the admin user. I need to have this ProcessCenter (and Deployment Env Process SErvers) BPM85 DMgr / Node/ WASND started as a managed Windows managed service. I didn't see a Service Definition page to select run as Windows service. Can I possibly run BPMConfig -start dmgrprofile as a Windows service or is a profile update to my dmgr (hope not) needed to do this? 
```

### Answer A
```text
**Verified from excerpts:**
- The `WASService` command can be used to add a Windows service for a deployment manager. [S1] shows: `WASService -add "Deployment Manager" -servername "dmgr" -profilePath "..." -wasHome "..." -logFile "..." -logRoot "..." -restart true -startType automatic`. [S2] shows similar syntax for node agent and application server. [S3] shows `wasservice -add icmrm -serverName server_name -profilePath "profile_root"` and supports `-startType automatic | manual | disabled`.
- The `wasservicehelper.bat` script provides an interactive way to create the service. [S5] shows the menu options and prompts.
- In an ND environment, only the nodeagent and deployment manager servers should be started as a Windows service. [S5] hint.
- During profile creation, there is a "Windows service definition" step where you can select startup type, and you can choose not to create a service at profile creation time and optionally create it later with the desired startup type. [S6]

**Conditional guidance / prerequisites:**
- Run the command from the WebSphere bin directory. [S1] says browse to `C:/IBM\WebSphere\AppServer\bin`; [S3] says `cd app_server_root\bin`; [S5] says `cd <WebSphere_install_dir>\AppServer\bin`.
- You need to know the profile path, wasHome, server name, logRoot, and logFile. [S1][S2][S3]
- If WebSphere security is enabled, you must provide `-stopArgs` with username and password, and use `-encodeParams`. [S1] shows `-stopArgs "-username stgwadmin -password sametime" -encodeParams`. [S5] shows when security is enabled, a userid and password are required to stop the service.
- Use `-startType automatic` to have the service start when the OS starts. [S1][S3]
- For the deployment manager, the server name is typically "dmgr". [S1] uses `-servername "dmgr"`.

**Limitations / unconfirmed applicability:**
- The excerpts do not mention BPM 8.5.0.1 or BPMConfig. Therefore, we cannot confirm whether `BPMConfig -start dmgrprofile` can be run as a Windows service. The excerpts are about WebSphere Application Server, not BPM specifically.
- The excerpts do not mention the "Service Definition page" that the user did not see. [S6] mentions a "Windows service definition" step during profile creation in WAS 6.0/6.1, but not BPM 8.5.0.1.
- The excerpts do not provide evidence that a profile update is needed. They show that you can create a service after profile creation using WASService, so a profile update may not be needed, but this is not explicitly stated for BPM.
- The excerpts cover WAS versions 6, 6.1, 7, 8, and 9, but not BPM 8.5.0.1. The exact version compatibility is unconfirmed.
```

### Answer B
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

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21267202.txt, ANSWER)
Title: IBM Configuring the Sametime Gateway to run as a Windows Service - United States

to Automatic so they would come up when the OS is restarted. 





Setting up the clustered Gateway as a service 



You can use the instructions for each component listed above on each individual box that has the specific component installed. For example if a box has only deployment manager then you would 

1). From the command Prompt Browse to Websphere installation directory C:/IBM\WebSphere\AppServer\bin

2). Create the Service for the Deployment Manager by issuing this command

WASService -add "Deployment Manager" -servername "dmgr" -profilePath "C:\IBM\WebSphere\AppServer\profiles\RTCGW_Profile" -wasHome "C:\IBM\WebSphere\AppServer" -logFile "C:\IBM\WebSphere\AppServer\profiles\RTCGW_Profile\logs\DM_startServer.log" -logRoot "C:\IBM\WebSphere\AppServer\profiles\RTCGW_Profile\logs\dmgr" -restart true -startType automatic

3) Update the Deployment Manager

WASService -add "Deployment Manager" -servername "dmgr" -profilePath "C:\IBM\WebSphere\AppServer\profiles\RTCGW_Profile" -logRoot "C:\IBM\WebSphere\AppServer\profiles\logs\dmgr" -stopArgs "-username stgwadmin -password sametime" -encodeParams







Removing the Gateway services 





To remove the service, run the following command: WASService -remove "service_name" 

Example:
WASService -remove "SametimeGateway"

---

[S2] (swg21314060.txt, ANSWER)
Title: IBM Create Windows Service for Node Agent and Maximo Server in WebSphere - United States

Text:
wasservice; service; waservice; install; TPAEWEBSPHERE TECHNOTE (FAQ)

QUESTION
 Creating a Windows Service for the Node Agent and/or Maximo Application Server in WebSphere. The example in Maximo Asset Management Installation Guide has the incorrect syntax. 

ANSWER
The WebSphere Node Agent and the Maximo Server(s) Application Server(s) created in the WebSphere Administration Console can be created as Windows services. This allows the Node Agent and Maximo Server(s) to start when the machine is rebooted without having to manually start the Node agent and to go into the WebSphere Administration Console to start the Maximo Server(s) once the machine has rebooted. 

In Chapter 4 of the Maximo Asset Management Installation Guide there is a section titled - "Configuring the WebSphere node agent to run as a Windows service". Step 8 of the section explains the parameters passed to create the service and Step 9 has an example with the incorrect syntax. Here are the correct parameters and default paths and example. 


Run the WASService command with the following parameters:

- serverName - name of the node agent, for example, nodeAgent

- profilePath - the profile directory of the server, for example, 
<D:>\ IBM\WebSphere\AppServer\profiles\ctgAppSrv01

- wasHome - home folder for WebSphere, for example, 
<D:>\IBM\WebSphere\AppServer

- logRoot - folder location of node agent log file, for example, 
<D:>\IBM\WebSphere\AppServer\profiles\ctgAppSrv01\logs\nodeagent

- logFile - log file name for node agent (startServer.log) 

- restart - restarts the existing service automatically if the service fails when set to true

Enter the WASService command using the following syntax:

WASService -add NodeAgent -serverName nodeagent -profilePath "C:\IBM\WebSphere\AppServer\profiles\ctgAppSrv01" -wasHome "C:\IBM\WebSphere\AppServer" -logRoot "C:\IBM\WebSphere\AppServer\profiles\ctgAppSrv01\logs\nodeagent" -logFile "C:\IBM\WebSphere\AppServer\profiles\ctgAppSrv01\logs\nodeagent\startServer.log" -restart true



In Chapter 4 of the Maximo Asset Management Installation Guide there is a section titled - "Configuring the WebSphere Application Server to run as a Windows service". Step 8 of the section explains the parameters passed to create the service and Step 9 has an example with the incorrect syntax. Here are the correct parameters and default paths and example.
Run the WASService command with the following parameters:

- serverName - name of Maximo application server, for example, MXServer

- profilePath - the profile directory of the server, for example, 
<D:>\ IBM\WebSphere\AppServer\profiles\ctgAppSrv01

- wasHome - home folder for WebSphere, for example, 
<D:>\IBM\WebSphere\AppServer

- logRoot - folder location of MXServer log file, for example, 
<D:>\IBM\WebSphere\AppServer\profiles\ctgAppSrv01\logs\MXServer

- logFile - log file name for MXServer (startServer.log) 

- restart - restarts the existing service automatically if the service fails when set to true

Enter the WASService command using the following syntax:

WASService -add MXServer -serverName MXServer -profilePath "C:\IBM\WebSphere\AppServer\profiles\ctgAppSrv01" -wasHome "C:\IBM\WebSphere\AppServer" -logRoot "C:\IBM\WebSphere\AppServer\profiles\ctgAppSrv01\logs\MXServer" -logFile "C:\IBM\WebSphere\AppServer\profiles\ctgAppSrv01\logs\MXServer\startServer.log" -restart true

 



Cross reference information Segment Product Component Platform Version Edition Systems and Asset Management Tivoli Asset Management for IT All Systems and Asset Management Maximo Asset Management Essentials All

---

[S3] (swg21232521.txt, ANSWER)
Title: IBM Creating a Windows service for DB2 Content Manager resource manager in WebSphere Application Server Version 6 - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 The IBM® DB2® Content Manager server installation deploys resource manager Web application. The default is to install that web application into its own WebSphere® Application Server, named icmrm by default. That server can be started by running [app_server_root]\bin\startServer [server_name]. This note describes how to install that WebSphere Application Server as a Windows® service when using WebSphere Application Server V6. 

ANSWER
An alternative to starting a WebSphere Application Server with "[app_server_root]\bin\startServer" is to add a Windows service.
WebSphere installation documentation describes defining a service when using WAS V5. For V6, the -profilePath option must be specified.


 1. cd app_server_root\bin 
 2. wasservice -add icmrm -serverName server_name -profilePath "profile_root"
    where  * server_name is the application server's name. The DB2 Content Manager server installation defaults the server name to icmrm. 
     * profile_root is the fully-qualified path of the profile in which the server was installed. The DB2 Content Manager server installation defaults to the default profile, in which case the profile_root is app_server_root\profiles\default
    
    
 3. Verify that the service is in Control Panel --> Services as "IBM WebSphere Application Server V6 - icmrm" 
 4. You can modify the startup type either in Services, or specify 
    '-startType automatic | manual | disabled' on the above wasservice command.


Uninstalling DB2 Content Manager will not uninstall the service. You can remove the service definition with:  1. cd app_server_root\bin 
 2. WASService.exe -remove icmrm


Example of adding icmrm server in the default profile as a service 

C:\Program Files\IBM\WebSphere\AppServer\bin>wasservice -add icmrm -serverName icmrm -profilePath "c:\Program Files\IBM\WebSphere\AppServer\profiles\default" 
Adding Service: icmrm 
Config Root: c:\Program Files\IBM\WebSphere\AppServer\profiles\default\config 
Server Name: icmrm 
Profile Path: c:\Program Files\IBM\WebSphere\AppServer\profiles\default 
Was Home: C:\Program Files\IBM\WebSphere\AppServer\ 
Start Args: 
Restart: 1 
IBM WebSphere Application Server V6 - icmrm service successfully added. 

For more information on WebSphere Application Server services in Windows

---

[S4] (swg21618376.txt, CAUSE)
Title: IBM WebSphere v8.0 server profile created as a Windows service could not be started or published to in RAD and how to remove the service? - United States

Text:
server; start; publish. console; windows service.WASservice.exe; WASService; remove; service name; service; dash; space TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 An IBM WebSphere Application Server (WAS) v8.0.0.x server profile created to be run as a Microsoft Windows service could not be started on Windows 7 32-bit in IBM Rational Application Developer (RAD) v8.x. Both are installed in C:\Program Files using an administrator group ID. Security was not enabled on the server.

SYMPTOM
Could not start the WAS v8 server profile or publish an EAR/application to it in Rational Application Developer. 

In another related user scenario, when running trying to run an application in a WAS server (and start the server) using Run on Server the following error occurred: 

... failed while trying to start windows service associated with server. Problem is executing was service. exc: starting service:machine name node 01 service failed to start. Return code =-1.

CAUSE
RAD was not started using "Run As Administrator" and the WAS server profile was created to be run as a Windows service.

ENVIRONMENT
Windows v7 Professional 32-bit or 64-bit

DIAGNOSING THE PROBLEM

1. Is RAD on Windows 7 (or Vista) installed under C:\Program Files or C:\Program Files (x86)?
2. Is the WebSphere server profile listed in Windows under 
Windows Start > Control Panel > Administrative Tools > Services?

RESOLVING THE PROBLEM
This is a two part problem. However, the major issue is that the WAS server profile was created to be run as a Windows service. 

 *  In the case of Windows 7 (or Vista), with both RAD and WAS installed in the C:\Program Files directory, you must start RAD using Run As Administrator, especially in order to run WAS in IBM Rational Software Architect (RSA) or RAD. 
   
   Note: In Windows 7 you can set up an application to be Run As Administrator by default.
   Right-click on the RAD icon on the desktop (or under Start > Programs)
   > Properties : Compatibility tab .
   There is a checkbox you can check to "Run As Administrator". 
   
   After restarting RAD using Run As Administrator, it is now possible to start/stop the server in RAD but the console view does not show anything and publishing to the server is not successful.
   This leads to the primary issue next.
   Primary issue: You should never create an WAS server profile as a service as it can lead to problems in RAD Server Tools and is not supported in RAD v6+ for any WAS v6+ server.
   
   For example, this RAD document 1263551: Creating a new WebSphere Application Server v6.1 profile [http://www-01.ibm.com/support/docview.wss?uid=swg21263551] stresses to use the Advanced profile creation option and to uncheck the "Run the application as a Windows service" checkbox when creating a profile. It also applies to any WAS 6x/7x/8x server profile created for use in any RAD v7x/8x. In RAD v8x use the Advanced creation selection in the WAS Profile Management Tool (PMT) under:
   Windows > Preferences > Server > WebSphere Application Server 
   
   If you have created a WAS server profile as a Windows service, there is a WAS command to undo this. In the Windows command prompt: 
   
   > [WAS_HOME]\bin\WASService.exe -remove [WAS_SERVICE_NAME] 
   
   For any WAS v6x/7x installed as part of RAD:
   [WAS_HOME] == [RAD install dir]\SDP\runtimes\base_v<n>
   Any WAS v8x server provided with RAD is installed as a standalone server, in a location apart from RAD.
   
   [WAS_SERVICE_NAME] 
   
   The Windows service name

---

[S5] (swg21691800.txt, CAUSE)
Title: IBM TDWC v9.x WebSphere service not created during install on Windows - United States

Text:
DWC; TDWC; TWS; Windows Service. Windows TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 By default, a Windows service is not created for the JazzSM (DWC) profile during the installation of Tivoli Dynamic Workload Console (TDWC) v9.x. 

SYMPTOM
The Tivoli Dynamic Workload Console (TDWC) is not available after logging off a Windows system or after a reboot. 


CAUSE
This is the default behavior. The Windows service is not created during the installation. 

ENVIRONMENT
This happens only on Windows systems. 

RESOLVING THE PROBLEM
You can use a built-in WebSphere utility to create the service. 

From a command line, cd into <WebSphere_install_dir>\AppServer\bin and run the wasservicehelper.bat script. 

This will open an interactive command shell. Follow the prompts to create the service. 

The following is provided only as an example: 





C:\Program Files\ibm\WebSphere\AppServer\bin>wasservicehelper.bat

-------------------
Menu Options :
-------------------

1 Add new or update existing WebSphere service (minimum parameters required)
2 Add new or update existing WebSphere service (all parameters)
3 Remove WebSphere service
4 Status of WebSphere service
5 Tracing WASServices

Select number next to the options
(default 1)[q to Quit]: 1

-------------------
Profile :
-------------------

1 JazzSMProfile
2 TWSProfile

Select number next to the profile [q to Quit]: 1 (Select the JazzSMProfile)

File C:\Program Files\IBM\JazzSM\profile\bin\setupcmdLine.bat IS found
Cell in setupCmdline: JazzSMNode01Cell

Node in setupCmdline: JazzSMNode01
-------------------
Servers :
-------------------

1 server1

Hint: If the application server is running in an ND environment then only the nodeagent and deployment manager servers should be started as a Windows service.

Warning: In an ND environment, starting the application server as a service may fail under certain conditions where its nodeagent is running.
Select number next to server [q to Quit]: 1

server1
-------------------
Service Name :
-------------------
Type in a Service Name (e.g hostnameNode01)
[q to Quit]:<service name> (I used JazzSM

-------------------
Restart Policy :
-------------------

1 Automatic: Restarts this service if it fails
2 Manual: Restart manually if service fails

Select number next to restart policy
(default 1)[q to Quit]:2

-------------------
Start Type :
-------------------

1 Automatic: Starts this service when the operating system starts or when the service is called for the first time.
2 Manual: Requires the service to be started manually using Windows services panel.

Select number next to start type
(Default 1)[q to Quit]:1

-------------------
*** WebSphere Security ***
-------------------
Hint: Userid needs to be a member of an administrative role with authority to stop a server such as Admin or Operator roles
NOTE: When WebSphere Security is enabled a userid and password is required in order to be able to stop the service

Is WebSphere SECURITY enabled?
(default N)[Y/N][q to Quit]: y
Username : jazzsm

Password: ********
Please re-enter password for verification: ********

Execute :

wasservice.exe -add "JazzSM" -serverName "server1" -profilePath "C:\Program Files\IBM\JazzSM\profile" -encodeParams -stopArgs "-username jazzsm -password ******
**" -startType automatic -restart false

Execute command now?
(default=Yes) [Y/N][q to Quit]:y 

Once these steps are complete you should have a new service for created for the JazzSM profile.

---

[S6] (swg1PK56676.txt, Overview)
Title: IBM PK56676: THE VERSION 6.1 DOCUMENTATION ON THE PROFILE CREATION BEHAVIOR FOR STARTING UP AS A WINDOWS SERVICE NEEDS TO BE CLARIFIED - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  The Information Center for WebSphere Application Server
   Version 6.1 needs to be clarified as it relates to starting
   a profile as a Microsoft Windows service.
   
   During the creation of profile in 6.0.X the user will get a
   option at the "Windows service definition" step to select
   startup type with "Manual, Automatic or Disabled"
   
   In WebSphere Application Server V6.1, the default
   value for the Windows Service is automatic. This information
   is explained in the "Default values for the Windows Service"
   section of the following topics:
   -"Creating an application server profile"
   (tpro_instancessaappserv)
   -"Creating a deployment manager profile" (tpro_instancesdmgr)
   -"Creating a cell profile" (tpro_instancescell)
   
   
    
   
   

LOCAL FIX
 *  Change the startup type to "manual" in the Windows Services
   panel.
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: This APAR affects users who are creating a   *
   *                 cell profile, a deployment manager           *
   *                 profile, or an application server profile    *
   *                 using the Profile Management tool, and       *
   *                 wanting to run the resulting process as a    *
   *                 Microsoft Windows service. This APAR         *
   *                 applies to WebSphere Application Server      *
   *                 Version 6.1.                                 *
   ****************************************************************
   * PROBLEM DESCRIPTION: The documentation does not provide      *
   *                      information on changing the default     *
   *                      startup type for the Windows service    *
   *                      from automatic to another value.        *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   The documentation for "Creating a deployment manager profile",
   "Creating a cell profile", and "Creating an application server
   profile" in the section on the Windows service defaults says
   "The startup type is automatic. The values for the startup
   type are those values that the Windows operating system
   imposes." However, the documentation does not tell the user
   how to change the startup type.
   
   
    
   
   

PROBLEM CONCLUSION
 *  The following information has been appended to "Creating a
   deployment manager profile", "Creating a cell profile", and
   "Creating an application server profile" topics:
   "If you want a startup type other than automatic, you can
   either select another available option from the drop down list
   or change the startup type after you create the profile. You
   can also remove the created service after profile creation,
   and add it later with the desired startup type. You can choose
   not to create a service at profile creation time and
   optionally create it later with the desired startup type."
   
   Date that the information will be available externally to
   customers:
   Periodically, we update the documentation in our information
   centers. Thus, the changes might have been made before you
   read this text. To access the latest on-line documentation,
   complete the following steps:
   1. Go to the product library page at the following Web site:
   http://www.ibm.com/software/webservers/appserv/library [http://www.ibm.com/software/webservers/appserv/library]
   2. Locate the appropriate version and product.
   3. Under "Documentation - Information center format", click
   the appropriate link. In most cases, the WebSphere Application
   Server documentation is available in both an online version
   and in an IBM Eclipse Help System version. For more
   information on the IBM Eclipse Help system, see the following
   Web site: http://www.alphaworks.ibm.com/tech/iehs [http://www.alphaworks.ibm.com/tech/iehs]
   
   If you install the IBM Eclipse Help System, you must also
   install the appropriate help system plug-in for the WebSphere
   Application Server documentation in its eclipse/plugins
   directory. The plug-in is available from our product library
   page.
   
   The modified documentation will be available in the March 2008
   update to the information centers.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PK56676
   
   
 * REPORTED COMPONENT NAME
   WEBSPH APP SERV
   
   
 * REPORTED COMPONENT ID
   5724J0800
   
   
 * REPORTED RELEASE
   61W
   
   
 * STATUS
   CLOSED DOC
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2007-11-16
   
   
 * CLOSED DATE
   2007-11-28
   
   
 * LAST MODIFIED DATE
   2007-11-28
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION

APPLICABLE COMPONENT LEVELS
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_09`

### Question
```text
Non-admin users cannot access webDAV filestore. What is the likely reason?

A non-admin user trying to access the webDAV filestore is unable to do so and they see the below exception in the portal logs:
Caused by: com.ibm.icm.da.DBAccessException: User id can not be null at com.ibm.icm.da.portable.connection.Logon.logon(Logon.java:159) at com.ibm.icm.da.portable.connection.ConnectionManager.logon(ConnectionManager.java:45) 
```

### Answer A
```text
The likely reason is that the authenticated non-admin user does not have the attribute defined in the backend user registry that matches the attribute defined in the `store.puma_default.user.fbadefault.filter` property in the WP PumaStoreService Resource Environment Provider [S6]. This attribute is used by JCR when querying for theme policy information, and when it is missing, the JCR login fails with the `User id can not be null` exception [S6].

**Resolution:** Create/update the `store.puma_default.user.fbadefault.filter` custom property for the WP PumaStoreService Resource Environment Provider via the Integrated Solutions Console to an attribute that exists for all Portal users in the backend user registry (e.g., `"cn"`) [S6].

Additionally, [S1] notes that non-admin users may need explicit access control (manager role) on WebDAV filestore resources. The steps involve exporting nodes, adding the manager role + user, and importing nodes [S1].

**Limitations / Missing Information:**
- The evidence does not explicitly state that the access control issue described in [S1] causes the `User id can not be null` exception. [S1] addresses a different aspect of non-admin WebDAV access (access control for theme resources) and may be a separate consideration.
- The evidence does not provide a direct link between the specific exception in the question (`Logon.java:159`) and the cause described in [S6] (which shows `Logon.java:177`). The line numbers differ, though the exception message is identical.
- The evidence does not specify which exact attribute should be used if the user registry is not LDAP or if the default `"uid"` attribute is not present.
```

### Answer B
```text
**Verified from excerpts**
- The `User id can not be null` exception (WSP0005E) is caused by the authenticated user not having the attribute defined in the backend user registry that matches the attribute defined in the `store.puma_default.user.fbadefault.filter` property in the WP PumaStoreService Resource Environment Provider [S6]. This attribute is used by JCR when querying for theme policy information [S6].
- If the property is not defined, the default and active value is `uid` [S6]. Verify the attribute defined for the value, and check the LDIF export for the user to confirm the attribute is defined [S6].
- Resolution: create/update the `store.puma_default.user.fbadefault.filter` custom property for the WP PumaStoreService Resource Environment Provider via the Integrated Solutions Console to an attribute that exists for all Portal users in the backend user registry (for example, `cn`) [S6].

**Conditional guidance / prerequisites**
- Before applying the resolution, confirm the property value and that the user's registry entry actually contains that attribute (e.g., via LDIF export if the backend user registry is LDAP) [S6]. Only if the attribute is missing/incorrect should you update the property [S6].
- If the issue is specifically that non-admin users cannot update/modify existing files in webDAV (rather than the null user id exception), S1 provides access-control steps: export nodes with `ConfigEngine.bat export-nodes -DWasPassword=wpsadmin -DPortalAdminPwd=wpsadmin -Dquery="/filestore/fs-type1/themes" -Dwp.content.repository.output.dir="c:\temp\jcr"`, add the manager role + user in the `<icm:access>` block, then import with `ConfigEngine.bat import-nodes ...` [S1]. This is conditional on the access-control scenario, not the null user id exception.

**Limitations / unconfirmed applicability**
- S6 describes the null user id error in the context of JCR login when accessing Portal pages after user authentication, not explicitly for webDAV filestore access [S6]. The excerpts do not contain a direct statement that this cause applies specifically to webDAV filestore.
- S1 is about assigning access control for non-admin users to update/modify existing theme resources in webDAV, not about the `User id can not be null` exception [S1].
- The other excerpts (S2, S3, S4, S5, S7, S8) address different DB2, object store, database permission, ClassCastException, LDAP access, and schema issues and do not support this question.
- No product/version/OS compatibility matrix is provided in the excerpts for the webDAV filestore scenario; S6 does not state a specific Portal version.
```

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg1PI30765.txt, Overview)
Title: IBM PI30765: PORTAL KNOWLEDGE CENTER IS MISSING INSTRUCTIONS FOR ASSIGNING ACCESS CONTROL TO THEME RESOURCES LOCATED IN WEBDAV - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  AFFECTED URL:
   http://www-01.ibm.com/support/knowledgecenter/SSHRKX_8.5.0/mp/ad
   min-system/mash_webdav_store.dita?lang=en [http://www-01.ibm.com/support/knowledgecenter/SSHRKX_8.5.0/mp/admin-system/mash_webdav_store.dita?lang=en]
   .
   TEXT READS:
   N/A
   .
   TEXT SHOULD READ:
   Additional instructions should be added to configure access
   control so non-admin users are allowed to update/modify
   existing files:
   1) ConfigEngine.bat export-nodes -DWasPassword=wpsadmin
   -DPortalAdminPwd=wpsadmin -Dquery="/filestore/fs-type1/themes"
   -Dwp.content.repository.output.dir="c:\temp\jcr"
   2) Change by adding the manager role + user:
   <icm:node>
   <icm:access>
     <icm:wps>
      <icm:owner>
       <icm:principal
   icm:name="uid=wpsadmin,o=defaultwimfilebasedrealm"
   icm:type="USER" />
      </icm:owner>
    <icm:role
   icm:actions="actionset:Manager,actions:Traverse,View,Edit,Add_Ch
   ild,Delete,Join,">
       <icm:principal
   icm:name="uid=testuser,o=defaultwimfilebasedrealm"
   icm:type="USER" />
      </icm:role>
     </icm:wps>
   </icm:access>
   </icm:node>
   3) ConfigEngine.bat import-nodes -DWasPassword=wpsadmin
   -DPortalAdminPwd=wpsadmin
   -Dwp.content.repository.input.dir="c:\temp\jcr"
   
   
    
   
   

LOCAL FIX
 *  Refer to the above.
   
   
    
   
   

PROBLEM SUMMARY
 *  This is planned to be changed in the product documentation.
   
   
    
   
   

PROBLEM CONCLUSION
 *  This is planned to be changed in the product documentation.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PI30765
   
   
 * REPORTED COMPONENT NAME
   WEBSPHERE PORTA
   
   
 * REPORTED COMPONENT ID
   5724E7600
   
   
 * REPORTED RELEASE
   850
   
   
 * STATUS
   CLOSED DOC
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2014-12-03
   
   
 * CLOSED DATE
   2015-01-29
   
   
 * LAST MODIFIED DATE
   2015-01-29
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION

APPLICABLE COMPONENT LEVELS

---

[S2] (swg21698162.txt, CAUSE)
Title: IBM Portal upgrade fails with RT7508E: Unable to initialize RepositoryFactory due to exception of type: java.lang.NullPointerException with message: null - United States

ws.rsadapter.jdbc.WSJdbcDatabaseMetaData.getColumns(WSJdbcDatabaseMetaData.java:501)
at com.ibm.icm.da.portable.connection.Logon.checkEditionSupport(Logon.java:110)
at com.ibm.icm.da.portable.connection.Logon.logon(Logon.java:198)
at com.ibm.icm.da.portable.connection.ConnectionManager.logon(ConnectionManager.java:56)
at com.ibm.icm.ci.Ticket.<init>(Ticket.java:89)
at com.ibm.icm.ci.Datastore.login(Datastore.java:141)
at com.ibm.icm.jcr.TicketImpl.getTicket(TicketImpl.java:291)
at com.ibm.icm.jcr.RepositoryImpl.login(RepositoryImpl.java:598)
at com.ibm.icm.jcr.RepositoryImpl.getRepository(RepositoryImpl.java:466)

CAUSE
This can be caused by maintenance applied to the DB2 software that was not properly bound to the DB2 instance.

RESOLVING THE PROBLEM
Try these steps to resolve the startup failure. 


1. Stop the Portal server(s).
2. Open a DB2 command prompt and connect to the JCR database. For example,
db2 connect to JCRDB

3. Execute this command to correct the issue:
db2 bind db2schema.bnd blocking all grant public sqlerror continue

4. Restart the DB2 instance.
5. Restart the Portal server(s).


If the Portal server startup is clean, proceed with the documentation for applying the Portal upgrade.

---

[S3] (swg1PJ33201.txt, Overview)
Title: IBM PJ33201: WEBDAV USERS SEE OBJECT STORES TO WHICH THEY HAVE NO ACCESS RIGH TS - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  When a user logs into WebDav using Windows explorer they are
   able to view Object Stores they have no access rights to (the
   same users are unable to see the object stores when using
   Workplace).  Also when the object stores which the user has no
   rights to is opened it shows all the objects stores in the p8
   domain.
   
   
    
   
   

LOCAL FIX
 *  P8AE-4.0.1-000 clients can apply Test Fix P8AE-4.0.1-1008.
   
   
    
   
   

PROBLEM SUMMARY
 *  WEBDAV onlyWhen a user logs into WebDav using Windows explorer t
   able to view Object Stores they have no access rights to (the
   same users are unable to see the object stores when using
   Workplace).  Also when the object stores which the user has no
   rights to is opened it shows all the objects stores in the p8
   domain.P8AE-4.0.1-004
   
   
    
   
   

PROBLEM CONCLUSION
 *  P8AE-4.0.1-004
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PJ33201
   
   
 * REPORTED COMPONENT NAME
   APPLICATION ENG
   
   
 * REPORTED COMPONENT ID
   5724R7610
   
   
 * REPORTED RELEASE
   400
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2008-03-18
   
   
 * CLOSED DATE
   2008-07-24
   
   
 * LAST MODIFIED DATE
   2008-07-24
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   APPLICATION ENG
   
   
 * FIXED COMPONENT ID
   5724R7610
   
   

APPLICABLE COMPONENT LEVELS
 * R401 PSY
   UP

---

[S4] (swg21672698.txt, CAUSE)
Title: IBM Error "RT0002E: Error while calling a function createItems of PLS data manager" in Portal runtime logs after enabling WCM and trying to create a new library. - United States

Text:
database permissions TECHNOTE (TROUBLESHOOTING)

PROBLEM
During runtime after installing and enabling WCM this error occurred while trying to create a new library.

Caused by: com.ibm.icm.ci.data.CDMContentException: RT0002E: Error while calling a function createItems of PLS data manager
at com.ibm.icm.ci.data.impl.ContentExceptionMap.getMappedException(ContentExceptionMap.java:76)
at com.ibm.icm.ci.data.impl.dautils.PCreateNodeImpl.persistAddedContents(PCreateNodeImpl.java:202)
at com.ibm.icm.ci.data.impl.ContentService.add(ContentService.java:471)
at com.ibm.icm.ci.data.impl.ContentService.addChildContents(ContentService.java:440)
at com.ibm.icm.jcr.NodeImpl.save(NodeImpl.java:2538)


SYMPTOM
You this in the SystemOut.log during runtime...

[5/6/14 14:38:08:909 PDT] 00000117 LibraryServic E RT0002E: Error while calling a function createItems of PLS data manager
javax.jcr.RepositoryException: RT0002E: Error while calling a function createItems of PLS data manager
at com.ibm.icm.jcr.NodeImpl.save(NodeImpl.java:2778)
at com.ibm.icm.jcr.NodeImpl.save(NodeImpl.java:2429)

....

Caused by: com.ibm.icm.ci.data.CDMContentException: RT0002E: Error while calling a function createItems of PLS data manager
at com.ibm.icm.ci.data.impl.ContentExceptionMap.getMappedException(ContentExceptionMap.java:76)
at com.ibm.icm.ci.data.impl.dautils.PCreateNodeImpl.persistAddedContents(PCreateNodeImpl.java:202)
at com.ibm.icm.ci.data.impl.ContentService.add(ContentService.java:471)
at com.ibm.icm.ci.data.impl.ContentService.addChildContents(ContentService.java:440)
at com.ibm.icm.jcr.NodeImpl.save(NodeImpl.java:2538)

....

Caused by: com.ibm.icm.da.DBAccessException: [ErrorCode:7015] During an SQL operation in the library server, an unexpected error. 
at com.ibm.icm.da.portable.data.WideTableData.setOracleXMLAsCLOB(WideTableData.java:1789)
at com.ibm.icm.da.portable.data.WideTableData.changeItems(WideTableData.java:1641)
at com.ibm.icm.da.portable.data.WideTableData.createItems(WideTableData.java:169)
at com.ibm.icm.da.portable.data.DataManager.createWideItems(DataManager.java:1112)
at com.ibm.icm.ci.data.impl.dautils.PCreateNodeImpl.persistAddedContents(PCreateNodeImpl.java:195)


CAUSE
Insufficient database permissions

ENVIRONMENT
Portal 8.0.0.1
AIX

RESOLVING THE PROBLEM
Ensure the database users that Portal users have the following database permissions...

http://www-10.lotus.com/ldd/portalwiki.nsf/xpDocViewer.xsp?lookupName=IBM+WebSphere+Portal+8+Product+Documentation#action=openDocument&res_title=AIX_standalone_Granting_privileges_to_Oracle_or_Oracle_RAC_database_users_wp8&content=pdcontent [http://www-10.lotus.com/ldd/portalwiki.nsf/xpDocViewer.xsp?lookupName=IBM+WebSphere+Portal+8+Product+Documentation#action=openDocument&res_title=AIX_standalone_Granting_privileges_to_Oracle_or_Oracle_RAC_database_users_wp8&content=pdcontent]

---

[S5] (swg1PK47872.txt, Overview)
Title: IBM PK47872: UPDATE MULTIPLE REFERENCE REFERENCE PROPERTIES IN A DWS CAUSES CLASSCASTEXCEPTION - United States

Text:
 
APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  WCM data import could cause a ClassCastException in the PLS
   layer of the JCR.  The ClassCastException would be generated
   from the ProcessAction class.
   
   The stack may include:
   Caused by: com.ibm.icm.da.DBAccessException: [B
     at com.ibm.icm.da.portable.data.ProcessAction.processJCRRI
               (ProcessAction.java:1799)
     at com.ibm.icm.da.portable.data.ProcessAction.processUpdate
               Actions(ProcessAction.java:1124)
      . . .
    Caused by: java.lang.ClassCastException: [B
     at com.ibm.icm.da.portable.data.ProcessAction.processJCRRI
               (ProcessAction.java:1661)
   In one environment this was encountered while creating /
   saving draft
   When attempting to create drafts the customer will see:
     Could not save            object in repository.
        javax.jcr.RepositoryException
   and the above snippet of the stack will follow.
   ..
   ..
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ClassCastException was being thrown by
   the ProcessAction class in the PLS layer of the JCR causing
   WCM data import to fail
   
   
    
   
   

PROBLEM CONCLUSION
 *  Multiple Reference property handling
   was modified to prevent the ClassCastException from
   occuring
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PK47872
   
   
 * REPORTED COMPONENT NAME
   WRKPLC WEB CON
   
   
 * REPORTED COMPONENT ID
   5724I2900
   
   
 * REPORTED RELEASE
   601
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2007-06-26
   
   
 * CLOSED DATE
   2007-06-26
   
   
 * LAST MODIFIED DATE
   2007-07-13
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

MODULES/MACROS
 *  PLS
   
   
    
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   WRKPLC WEB CON
   
   
 * FIXED COMPONENT ID
   5724I2900
   
   

APPLICABLE COMPONENT LEVELS
 * R601 PSN
   UP

---

[S6] (swg21664629.txt, CAUSE)
Title: IBM Policy (EJQAB0067E) and JCR Login (WSP0005E) exceptions in System*.logs - United States

Text:
EJQAB0067E; WSP0005E; LoginException; policy; theme; attribute; JCR TECHNOTE (TROUBLESHOOTING)

PROBLEM
Policy (EJQAB0067E) and JCR Login (WSP0005E) exceptions occur in the System* logs when accessing Portal pages after user authentication.

SYMPTOM
SystemOut.log shows:

[datestamp] 00000241 PolicyService E com.ibm.wps.policy.services.PolicyService getPolicy Exception calling storage api: com.ibm.portal.WpsException: EJQAB0067E: An error occurred while getting the policy root. 
[datestamp] 00000241 PolicyManager E com.ibm.wps.policy.services.PolicyManagerServerSideImpl getPVSByPath throwing exception. PVS type not found for theme/SingleTopNav

SystemErr.log shows:

[datestamp] 00000241 SystemErr R javax.jcr.LoginException: WSP0005E: Error calling IConnectionManager.logon() for reason: User id can not be null.: WSP0005E: Error calling IConnectionManager.logon() for reason: User id can not be null.
....
[datestamp] 00000241 SystemErr R Caused by: com.ibm.icm.da.DBAccessException: User id can not be null
[datestamp] 00000241 SystemErr R at com.ibm.icm.da.portable.connection.Logon.logon(Logon.java:177)


CAUSE
Authenticated user does not have the attribute defined in the backend user registry which matches the attribute defined in the store.puma_default.user.fbadefault.filter property in WP PumaStoreService Resource Environment Provider. Such attribute is used by JCR when querying for theme policy information.

DIAGNOSING THE PROBLEM
Collect the following: 

 * LDIF export of a sample user that hits this problem (if the backend user registry is LDAP)  * If you cannot determine a specific user causing the error, you can use the following tracestring to confirm:
   
   *=info:com.ibm.wps.policy.services.*=finest:com.ibm.wps.policy.commands.*=finest
   
   Then look for the following line in trace.log: com.ibm.wps.policy.services.PolicyService PolicyService() ENTRY userid contructor: {DN of user} 
   
   
 * Resources.xml - can be found under  * <wp_profile>/config/cells/<cellname>/clusters/<clustername>/ for cluster 
    * <wp_profile>/config/cells/<cellname>/nodes/<nodename>/servers/<portalservername>/ for standalone
   
   

Locate the WP PumaStoreService Resource Environment Provider in resources.xml and confirm if there is a defined property name for store.puma_default.user.fbadefault.filter. If not, then the default and active value for such property is "uid". If it does exist, then verify the attribute defined for the value. Then check the LDIF export for the user to confirm if such attribute is defined. 
RESOLVING THE PROBLEM
Create/update the store.puma_default.user.fbadefault.filter custom property for the WP PumaStoreService Resource Environment Provider via the Integrated Solutions Console to an attribute that exists for all Portal users in the backend user registry (for example, "cn").

RELATED INFORMATION
#Puma Store Service [http://www-10.lotus.com/ldd/portalwiki.nsf/dx/Puma_Store_Service_wp8]
Setting service configuration properties [http://www-10.lotus.com/ldd/portalwiki.nsf/dx/Setting_service_configuration_properties_wp8?OpenDocument&sa=true]

---

[S7] (swg21318176.txt, CAUSE)
Title: IBM 'Insufficient Access Rights' error occurs after configuring Lotus Domino as the user registry - United States

Text:
SECJ0270E; CWWIM4520E; secondary address book; directory assistance; insufficient access rights; error code 50 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 After enabling security on WebSphere® Portal to use Lotus® Domino® LDAP as the user registry, the following exceptions may occur during startup of the Portal server or during login of a user:

[9/4/08 13:25:59:751 EDT] 0000000a ContextManage E SECJ0270E: Failed to get actual credentials. The exception is javax.naming.NoPermissionException: [LDAP: error code 50 - Insufficient Access Rights]; remaining name ''
at com.sun.jndi.ldap.LdapCtx.mapErrorCode(LdapCtx.java:3008)
. . . .
at com.ibm.ws.security.registry.ldap.LdapRegistryImpl.search(LdapRegistryImpl.java:2002)
at com.ibm.ws.security.registry.ldap.LdapRegistryImpl.
getAllGroupMembersByGroupObject(LdapRegistryImpl.java:859). . .

or

[9/5/08 8:09:18:961 EDT] 000001c3 exception E com.ibm.ws.wim.adapter.ldap.LdapConnection search(String, String, Object[], SearchControls) 
com.ibm.websphere.wim.exception.WIMSystemException: CWWIM4520E The 'javax.naming.NoPermissionException: [LDAP: error code 50 - Insufficient Access Rights]; remaining name '/'; resolved object com.sun.jndi.ldap.LdapCtx@fb30fb3' naming exception occurred during processing.
at com.ibm.ws.wim.adapter.ldap.LdapConnection.search(LdapConnection.java:2447)
. . . .
at com.ibm.ws.wim.adapter.ldap.LdapAdapter.getGroupsByMember(LdapAdapter.java:1713)

SYMPTOM
No pages can be displayed or even if the user can get to the login page, the login fails.

CAUSE
No access to secondary address book which is exposed in Domino LDAP via Directory Assistance.

ENVIRONMENT
WebSphere Portal 6.1 configured successfully with Lotus Domino 8.0.1 using the wp-modify-ldap-security task (BUILD SUCCESSFUL). However, this issue could also occur after using the federated tasks to initially configure WebSphere Portal against Lotus Domino as the user registry.

---

[S8] (swg1PK74589.txt, ERROR DESCRIPTION)
Title: IBM PK74589: SCHEMA NAME  JCR   IS HARDCODED AND CANNOT BE CHANGED IF DB     TRANSFER - United States

config.IcmzosTables.main(IcmzosTables.java:198)
         [java] (ErrCode=-104, SqlState=42601)
         [java]    at com.ibm.db2.jcc.c.ig.a(ig.java:1965)
         [java]    at com.ibm.db2.jcc.c.ig.a(ig.java:524)
         [java]    at
   com.ibm.db2.jcc.c.ig.executeQuery(ig.java:508)
         [java]    at
   com.ibm.icm.da.portable.common.sql.PStatement.executeQuery(PStat
   ement.ja
   va:96)
         [java]    at
   com.ibm.icm.da.portable.connection.Logon.getSysControl(Logon.jav
   a:73)
         [java]    at
   com.ibm.icm.da.portable.connection.Logon.logon(Logon.java:143)
         [java]    at
   com.ibm.icm.da.portable.connection.ConnectionManager.logon(Conne
   ctionMan
   ager.java:48)
         [java]    at
   com.ibm.wps.config.IcmzosTables.obtainConnection(IcmzosTables.ja
   va:488)
         [java]    at
   com.ibm.wps.config.IcmzosTables.discoverDatabaseName(IcmzosTable
   s.java:3
   97)
         [java]    at
   com.ibm.wps.config.IcmzosTables.main(IcmzosTables.java:185)
   1     [java] ERROR: Unable to obtain DB connection.
         [java] Setting database autocommit to:true
         [java] ERROR processing SQL!  Mission aborted.

LOCAL FIX
 *  ************************************
   Following the execution of database-transfer-part-one, there are
   a
   series of files generated for me here on my system:
   
   PELP13:PORTAL1:/wasconfig/wpcell/wpwpna/Portal/jcr/config/dynami
   c
   Which translates to <PORTAL_HOME>/jcr/config/dynamic
   
   In this directory there is only one file that concerns us
   (icmjcrmvs.ddl) and it is this file which should be first backed
   up to
   /tmp on the system you're working on.  Edit this file on your
   local
   machine by ftp'ing it down and then ftp'ing it back up as you'll
   need to
   replace thousands of references of the variable %JCRSCHEMA% and
   you will
   want to use a find/replace tool   ---  This variable reference
   must be
   replaced to the schema entered during the initial parts of the
   configuration process (the desired final schema).  In my case it
   is WPJCRSCH

PROBLEM SUMMARY
 *  Problem Summary: Error in performing DB Transfer using
   non-default prefix JCR
   
   Detail: Non Default JCR error with zOS platforms

PROBLEM CONCLUSION
 *  A fix is available from Fix Central:
   http://www.ibm.com/eserver/support/fixes/fixcentral/swg/quickord
   er?apar=PK74589&productid=WebSphere%20Portal&brandid=5 [http://www.ibm.com/eserver/support/fixes/fixcentral/swg/quickorder?apar=PK74589&productid=WebSphere%20Portal&brandid=5]
    You may need to type or paste the complete address into your
    Web browser.

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PK74589
   
   
 * REPORTED COMPONENT NAME
   WEBSPHERE PORTA
   
   
 * REPORTED COMPONENT ID
   5724E7600
   
   
 * REPORTED RELEASE
   60H
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2008-10-28
   
   
 * CLOSED DATE
   2008-12-11
   
   
 * LAST MODIFIED DATE
   2008-12-11
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:

MODULES/MACROS
 *  JCR
   
   
    
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   WEBSPHERE PORTA
   
   
 * FIXED COMPONENT ID
   5724E7600
   
   

APPLICABLE COMPONENT LEVELS
 * R60G PSY
   UP
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_10`

### Question
```text
Support of RHEL 5.8 and Liberty 8.5.5.11 with JAVA 8.0

We are running RHEL 5.8 and 5.11 with Liberty 8.5.5.11 and want to run JAVA 8.0 . Is it Supported ? 
```

### Answer A
```text
Based on the provided evidence, the combination of RHEL 5.8/5.11 with Liberty 8.5.5.11 and Java 8.0 is **not supported**.

- The IBM WebSphere SDK Java Technology Edition 8.0 minimum supported Linux operating systems are **RedHat Enterprise Linux 6** and **RedHat Enterprise Linux 7** (along with SLES 11.1 SP1, SLES 12, Ubuntu 12.04/14.04/16.04 LTS) [S1]. RHEL 5.x is **not listed**, so it is below the minimum supported OS level for Java 8.0 [S1].
- Liberty 8.5.5.11 itself does support Java 8.0 (Liberty added support in fix pack 5) [S1], and the SDK is available as an option on new installations in 8.5.5.11 and later [S1]. However, the OS minimums still apply, so running Java 8.0 on RHEL 5.8 or 5.11 is not supported.

**Limitations / Missing Information:**
- The excerpts do not explicitly state that RHEL 5.x is unsupported; they only list the minimum supported OS levels, which exclude RHEL 5.x. The conclusion is inferred from the absence of RHEL 5.x in that list.
- The excerpts do not provide any specific statement about RHEL 5.8 or 5.11, nor do they offer any workaround or alternative for running Java 8.0 on RHEL 5.x.
- The excerpts do not address whether RHEL 5.11 might be treated differently from RHEL 5.8, but both are below the listed minimum.
```

### Answer B
```text
**Verified from excerpts:**
- The minimum supported Linux operating system levels for IBM WebSphere SDK Java Technology Edition 8.0 are **RedHat Enterprise Linux 6** and **RedHat Enterprise Linux 7**; RHEL 5.x is not listed [S1].
- Liberty added support for the Java 8 SDK in fix pack 5, and in WebSphere Application Server 8.5.5.11 and later the SDK is available as an option on new installations [S1].
- Java 8.0 support in WebSphere Application Server starts with WAS 8.5.5.9 [S3][S4].

**Conditional guidance / prerequisites:**
- To use Java 8.0 with Liberty 8.5.5.11, the operating system must be at least **RedHat Enterprise Linux 6** (or RHEL 7) per the minimum supported OS list [S1]. RHEL 5.8 and 5.11 are below this minimum, so the OS would need to be upgraded before Java 8.0 can be considered supported.

**Limitations / unconfirmed applicability:**
- The excerpts do not contain a specific compatibility statement for RHEL 5.8 or 5.11 with Java 8.0; the only OS evidence is the minimum supported OS list [S1].
- The Java 8 SDK i-fixes in [S2] and [S5] are for Liberty archive versions 8.5.5.5–8.5.5.9 and 16.0.0.2+, not 8.5.5.11, so they do not directly address your version.
- No evidence in the provided excerpts supports running Java 8.0 on RHEL 5.8/5.11 with Liberty 8.5.5.11.
```

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg27045339.txt, Overview)
Title: IBM WebSphere SDK Java Technology Edition 8.0 Minimum Supported Operating Systems - United States

Text:
 RELEASE NOTES

ABSTRACT
 IBM WebSphere SDK Java Technology Edition 8.0 Minimum Supported Operating Systems 

CONTENT
WebSphere Application Server 8.5.5 announced IBM WebSphere SDK Java Technology Edition 8.0 as an option for Java. 




 * Liberty added support in fix pack 5 
 * WebSphere Application Server traditional added support for installing this SDK as an extension in 8.5.5.9  * In 8.5.5.11 and later, this SDK is available as an option on new installations. 
    * In 8.5.5.14 and later, it is planned that this SDK will be required for all new installations and all updates (fixpacks).
   
   

The following are the minimum supported OS levels for IBM WebSphere SDK Java Technology Edition 8.0 in WebSphere Application Server. Action Required:

 * 
 * 
 * .0
 * 


Operating System minimums: 

 * AIX
 *  AIX 6.1 TL7 
   AIX 7.1 TL3 
 * HP-UX IA64
 *  HP-UX 11i v3 (11.31) 
 * IBM i
 *  IBM i V7R1 
 * Linux
 *  RedHat Enterprise Linux 6 
   RedHat Enterprise Linux 7 
   SLES 11.1 (SP1) 
   SLES 12 
   Ubuntu 12.04 LTS 
   Ubuntu 14.04 LTS 
   Ubuntu 16.04 LTS 
 * Windows
 *  Windows 7 service pack 1 
   Windows 8 (not Metro) 
   Windows Server 2012 
   Windows Server 2016 
 * Solaris 
 *  Solaris 11 
 * z/OS
 *  z/OS 1.13 
   z/OS 2.1 
   z/OS 2.2 



Component specific notes:  * WebSphere Application Server installations between 8.5.5.11 and 8.5.5.14 require an explicit user selection to determine the default IBM WebSphere SDK Java Technology Edition on new installations. 
 * IBM HTTP Server and the Webserver Plug-in between 8.5.5.11 and 8.5.5.14 defaults to IBM WebSphere SDK Java Technology Edition 8.0. No explicit selection is required. These components do not use Java at runtime.

---

[S2] (swg24043626.txt, Overview)
Title: IBM PI80731: Ship Java 8 SR4 FP5 for Liberty archive V855X and 16.0.0.2+ - United States

Text:
 DOWNLOADABLE FILES

ABSTRACT
 Ship Java 8 SR4 FP5 for Liberty archive V855X and 16.0.0.2+ 

DOWNLOAD DESCRIPTION
ERROR DESCRIPTION: 


Ship Java 8 SR4 FP5 for Liberty archive V855X and 16.0.0.2+

LOCAL FIX: 
None.

PROBLEM SUMMARY: 
Ship Java 8 SR4 FP5 for Liberty archive V855X and 16.0.0.2+

USERS AFFECTED: 

 * Liberty archive Java 8 users 
 * Liberty archive versions 8.5.5.5 - 8.5.5.9 
 * Liberty archive versions 16.0.0.2 and later


PROBLEM DESCRIPTION: 
Ship Java 8 SR4 FP5 for Liberty archive V855X and 16.0.0.2+ 

RECOMMENDATION: 
Apply this i-fix to your SDK to upgrade your SDK 8 to SDK8 SR4 FP5. 

Instructions for updating the SDK when using Liberty archive format 
http://www.ibm.com/support/knowledgecenter/SSAW57_8.5.5/com.ibm.websphere.wlp.nd.multiplatform.doc/ae/twlp_inst_java_zip.html [http://www.ibm.com/support/knowledgecenter/SSAW57_8.5.5/com.ibm.websphere.wlp.nd.multiplatform.doc/ae/twlp_inst_java_zip.html] 

PROBLEM CONCLUSION: 
Applying this apar will upgrade your SDK 8 to SDK8 SR4 FP5 (Oracle 1.8.0_u131 ). 

The fixes in this Java SDK are found here: 
https://www.ibm.com/developerworks/java/jdk/fixes/8/#SR4FP5 [https://www.ibm.com/developerworks/java/jdk/fixes/8/#SR4FP5] DOWNLOAD PACKAGE




Download RELEASE DATE LANGUAGE SIZE(Bytes) Download Options 
What is Fix Central(FC)? [https://www.ibm.com/support/fixcentral/help?page=swfaqs] Linux 32-bit i/p Series Java SDK 5 May 2017 English 139042875 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-LinuxPPC32-IFPI80731&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Linux 64-bit i/p Series Java SDK 5 May 2017 English 152224550 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-LinuxPPC64-IFPI80731&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Linux 64-bit Little Endian (LE) i/p Series Java SD 5 May 2017 English 155084405 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-LinuxPPC64LE-IFPI80731&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Linux 32-bit x86 AMD/Intel Java SDK 5 May 2017 English 135927341 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-LinuxX32-IFPI80731&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Linux 64-bit x86 AMD/Intel Java SDK 5 May 2017 English 147955617 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-LinuxX64-IFPI80731&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Win 32-bit x86 AMD/Intel Java SDK 5 May 2017 English 163587894 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-WinX32-IFPI80731&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Win 64-bit x86 AMD/Intel Java SDK 5 May 2017 English 189279226 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-WinX64-IFPI80731&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] 
 [/support/docview.wss?uid=swg24043626&aid=1]Problems (APARS) fixed [/support/docview.wss?uid=swg24043626&aid=2]Problems (APARS) fixed
PI80731

---

[S3] (swg21978707.txt, ANSWER)
Title: IBM Java 8 roadmap for Tivoli Integrated Portal (TIP) and JazzSM/DASH - United States

Text:
TIPL2; DASHL2; java 8; jazzsm TECHNOTE (FAQ)

QUESTION
 What is the plan for support of Java 8 on the server side of Tivoli Integrated Portal (TIP) and JazzSM Dashboard Application Services Hub (DASH)? 

ANSWER
Our Websphere Support team indicates that support for Java 8 in WAS starts with WAS 8.5.5.9 which is due to be available for download in the middle of March 2016. DASH has no restriction on updating WAS 8.5.5 fix packs, and no concern with the Java update from 7 to 8 when applying the WAS fix pack. 

Support of Java 8 on WAS (or eWAS) 7 is not on the roadmap, so there is no TIP release which will support Java 8.

---

[S4] (swg21986151.txt, Overview)
Title: IBM Cúram Social Program Management WebSphere 8.5.5 and Java Version Support - United States

Text:
websphere; java; WAS; java8; supported NEWS

ABSTRACT
 IBM Cúram Social Program Management WebSphere 8.5.5 and Java Version Support 

CONTENT
IBM WebSphere Application Server 8.5.5.9 introduced support for Java 8.0 (see here [http://www-01.ibm.com/support/docview.wss?uid=swg27005002#WebSphere%208.5.5%20Java%208.0]). This version of Java is available for that WebSphere fix pack as an optional download.

This combination of WebSphere fix pack version and Java version is not supported by the IBM Cúram product pre version 7.0.0.0. IBM Cúram introduced support for Java 8 in Cúram Social Program Management V7.0.0.0.

Customers on a pre V7.0.0.0 Cúram version which supports using WebSphere 8.5.5 are advised not to use the combination of WebSphere fix pack and Java version 8. Customers should instead use the default Java version (6.0) or Java 7.0 (optional download) with that WebSphere fix pack.

---

[S5] (swg24042961.txt, Overview)
Title: IBM PI71252: SHIP JAVA 8 SR3 FP20 FOR WAS LIBERTY ARCHIVE V855X - United States

Text:
 DOWNLOADABLE FILES

ABSTRACT
 SHIP JAVA 8 SR3 FP20 FOR WAS LIBERTY ARCHIVE V855X 

DOWNLOAD DESCRIPTION
ERROR DESCRIPTION: 


Ship Java 8 SR3 for WAS Liberty Archive V855X 

LOCAL FIX: 
None.

PROBLEM SUMMARY: 
Ship Java 8 SR3 FP20 for WAS Liberty Archive V855X 

USERS AFFECTED:
IBM WebSphere Application Server Liberty with Java 8 archive users. 

 * IBM WebSphere Liberty archive versions 8.5.5.5 - 8.5.5.9 
 * Liberty archive version 16.0.0.2 and later


PROBLEM DESCRIPTION: 
Ship Java 8 SR3 FP20 for WAS Liberty Archive V855X 

RECOMMENDATION: 
Apply this i-fix to your SDK to upgrade your SDK 8 to SDK8 SR3 FP20. 

Instructions for updating the SDK when using Liberty archive format 
http://www.ibm.com/support/knowledgecenter/SSAW57_8.5.5/com.ibm.websphere.wlp.nd.multiplatform.doc/ae/twlp_inst_java_zip.html [http://www.ibm.com/support/knowledgecenter/SSAW57_8.5.5/com.ibm.websphere.wlp.nd.multiplatform.doc/ae/twlp_inst_java_zip.html] 

PROBLEM CONCLUSION: 
Applying this apar will upgrade your SDK 8 to SDK8 SR3 FP20 (Oracle 1.8.0_u111 ). 

The fixes in this Java SDK are found here: 
https://www.ibm.com/developerworks/java/jdk/fixes/8/#SR3FP20 [https://www.ibm.com/developerworks/java/jdk/fixes/8/#SR3FP20] 
DOWNLOAD PACKAGE





Download RELEASE DATE LANGUAGE SIZE(Bytes) Download Options 
What is Fix Central(FC)? [https://www.ibm.com/support/fixcentral/help?page=swfaqs] Linux 32-bit i/p Series Java SDK 28 Oct 2016 English 139037978 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-LinuxPPC32-IFPI71252&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Linux 64-bit i/p Series Java SDK 28 Oct 2016 English 152192363 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-LinuxPPC64-IFPI71252&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Linux 64-bit Little Endian (LE) i/p Series Java SD 28 Oct 2016 English 155054862 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-LinuxPPC64LE-IFPI71252&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Linux 32-bit x86 AMD/Intel Java SDK 28 Oct 2016 English 135960396 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-LinuxX32-IFPI71252&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Linux 64-bit x86 AMD/Intel Java SDK 28 Oct 2016 English 147930478 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-LinuxX64-IFPI71252&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Win 32-bit x86 AMD/Intel Java SDK 28 Oct 2016 English 163946839 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-WinX32-IFPI71252&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] Win 64-bit x86 AMD/Intel Java SDK 28 Oct 2016 English 189127191 FC [http://www.ibm.com/support/fixcentral/quickorder?fixids=8.0.0.0-WS-WASJavaSDK8-WinX64-IFPI71252&product=ibm%2FWebSphere%2FWebSphere%20Application%20Server&source=dbluesearch] [ ] 
 [/support/docview.wss?uid=swg24042961&aid=1]Problems (APARS) fixed [/support/docview.wss?uid=swg24042961&aid=2]Problems (APARS) fixed
PI71252

---

[S6] (swg1PI40224.txt, Overview)
Title: IBM PI40224: Java 8 VM no longer supports MaxPermSize - United States

Text:
  FIXES ARE AVAILABLE
8.5.5.6: WebSphere Application Server V8.5.5 Fix Pack 6 [http://www-01.ibm.com/support/docview.wss?uid=swg24040035]
8.5.5.7: WebSphere Application Server V8.5.5 Fix Pack 7 [http://www-01.ibm.com/support/docview.wss?uid=swg24040533]
8.5.5.8: WebSphere Application Server V8.5.5 Fix Pack 8 [http://www-01.ibm.com/support/docview.wss?uid=swg24041178]
8.5.5.9: WebSphere Application Server V8.5.5 Fix Pack 9 [http://www-01.ibm.com/support/docview.wss?uid=swg24041819]
8.5.5.10: WebSphere Application Server V8.5.5 Fix Pack 10 [http://www-01.ibm.com/support/docview.wss?uid=swg24042150]
8.5.5.11: WebSphere Application Server V8.5.5 Fix Pack 11 [http://www-01.ibm.com/support/docview.wss?uid=swg24043005]
8.5.5.12: WebSphere Application Server V8.5.5 Fix Pack 12 [http://www-01.ibm.com/support/docview.wss?uid=swg24043844]
8.5.5.13: WebSphere Application Server V8.5.5 Fix Pack 13 [http://www-01.ibm.com/support/docview.wss?uid=swg24044479]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  When starting Liberty profile with a Java 8 VM, this error
   comes up:
   
   Java HotSpot(TM) 64-Bit Server VM warning: ignoring option
   MaxPermSize=256m; support was removed in 8.0
   
   This is because the server command script sets -XMaxPermSize
   which is not supported when the JVM version is 8.0 or
   greater.
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of IBM WebSphere Application      *
   *                  Server Liberty Profile using Java 8 or      *
   *                  greater.                                    *
   ****************************************************************
   * PROBLEM DESCRIPTION: Java 8 VM no longer supports            *
   *                      MaxPermSize                             *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   When starting Liberty profile with a Java 8 VM this error
   appears:
   
   Java HotSpot(TM) 64-Bit Server VM warning: ignoring option
   MaxPermSize=256m; support was removed in 8.0
   
   This is because the server command script sets -XMaxPermSize
   which is not supported when the JVM version is 8.0 or greater.
   
   
    
   
   

PROBLEM CONCLUSION
 *  The code has been modified so that when a server is created
   using a Java 8 VM, the server automatically creates a server.env
   file that contains WLP_SKIP_MAXPERMSIZE=true.  This will prevent
   the error.
   
   The fix for this APAR is currently targeted for inclusion in fix
   pack 8.5.5.6.  Please refer to the Recommended Updates page for
   delivery information:
   http://www.ibm.com/support/docview.wss?rs=180&uid=swg27004980 [http://www.ibm.com/support/docview.wss?rs=180&uid=swg27004980]
   
   
    
   
   

TEMPORARY FIX
 *  You can manually create the server.env file with the following
   value:  WLP_SKIP_MAXPERMSIZE=true.
   
   
    
   
   

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PI40224
   
   
 * REPORTED COMPONENT NAME
   WAS LIBERTY COR
   
   
 * REPORTED COMPONENT ID
   5725L2900
   
   
 * REPORTED RELEASE
   855
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2015-05-01
   
   
 * CLOSED DATE
   2015-05-07
   
   
 * LAST MODIFIED DATE
   2015-08-13
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   WAS LIBERTY COR
   
   
 * FIXED COMPONENT ID
   5725L2900
   
   

APPLICABLE COMPONENT LEVELS
 * R855 PSY
   UP
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_11`

### Question
```text
Rules view statistics shows no statistics



We converted the single RulesMgrSvr in a cluster and added a second RulesMgrSvr member on another node.

The rules console on the first node works fine.

On the second member view statistics fails, no statistics or error messages are shown
```

### Answer A
```text
**Verified from excerpts:**
- In a Rule Execution Server cluster, only a single Rule Execution Server management console is necessary to manage all eXecution Units (XUs), and it is recommended to deploy the console on a single server in the cluster [S2].
- When more than one management console is deployed in a cluster, there is no synchronization between these consoles; RuleApps deployed from one console are not visible to the other console(s), and unpredictable results occur if updates are published through a console that is out of sync [S2].
- In an active/passive configuration, execution statistics could be incorrect on the passive Rule Execution Server console(s) [S2].
- To re-synchronize the consoles, you must manually click the "Update RuleApps" icon of each console, which forces a read from the persistence layer [S2].
- Load balancing mode with active/active configuration is not supported [S2].
- Deploying more than one RES Console within the same administrative cell can cause `java.lang.IllegalStateException` when RES components interact with the RES Console management stack, because the management API scope is the Cell and components expect exactly one RES Console [S1].
- Certain use cases are supported for more than one RES console, most notably active/passive failover [S1].

**Conditional guidance / prerequisites:**
- If the second RulesMgrSvr member is intended as a passive failover console, the statistics shown on that passive console may be incorrect [S2]. To attempt to correct this, log on to the passive console and click the "Update RuleApps" icon to force a read from the persistence layer [S2]. This is conditional on the console being out of sync.
- If the user is using the `IlrManagementSession` API, interceptors, RSM, or DVS, those may fail with `java.lang.IllegalStateException` when more than one console is deployed; the only option is to deploy a single RES Console per cell [S1]. This is conditional on using those features.
- To avoid the issue entirely, the recommendation is to deploy a single RES Console per cell [S1][S2]. This is a configuration change that should be considered.

**Limitations / unconfirmed applicability:**
- The excerpts do not explicitly mention "Rules view statistics" or "RulesMgrSvr" by name. The user's terminology is not defined in the provided sources, so we cannot confirm that the "RulesMgrSvr" server is a Rule Execution Server management console instance.
- The excerpts do not specify whether the user's cluster is configured as active/passive or active/active. S2 states that active/active load balancing is not supported, but the user's mode is unconfirmed.
- The excerpts do not provide a specific error code or message for the "no statistics" symptom; S1 mentions `IllegalStateException`, but the user reports no error messages.
- S8 pertains to Sterling B2B Integrator, a different product, and does not address Rule Execution Server statistics.
- The excerpts do not confirm that the second member is a separate RES Console instance; it could be a second member of the same application server cluster hosting the same console, but this is not stated.
```

### Answer B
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

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21449103.txt, CAUSE)
Title: IBM Limitations when deploying more than one Rule Execution Server console - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 It is possible to deploy several Rule Execution Server (RES) Console in the same cluster, however there are some administrative interactions from RES components to RES console that may not work due to the presence of more than one RES management stack within the same administrative scope. 

SYMPTOM
When a RES component makes an attempt to interact with a RES Console management stack (through a JMX invocation) the following exception may occur if more than one RES Console is deployed within an administrative cell: 

...
java.lang.IllegalStateException 
at ilog.rules.res.mbean.util.IlrSingleMBeanInvocationHandler.invoke(Unknown Source)
...

Note: a similar exception can be seen when no RES Console is found so the first thing to verify is that a RES Console is completely deployed and that it passes the diagnostic properly before considering the issue in this present note.


CAUSE
The scope of the management API (JMX) is typically that of the Cell (WebSphere), Domain (Weblogic) or Partition(JBoss). RES components that interact directly with the RES Console management stack normally expect to find exactly one RES Console within the this management scope : an error can arise from not finding a RES Console management stack, as well as finding more than one.


RESOLVING THE PROBLEM
Certain use cases are supported that involve deploying more than one RES console in a cluster, most notably for situations where a active/passive fail over is needed, see the following document for more information: Clustering Rule Execution Server (RES) management console [http://www.ibm.com/support/docview.wss?uid=swg21426014] 


However there is a number of limitations that one can face when several RES consoles are deployed within the same administrative cell, such as : 

 1. The use of the API ilog.rules.session.IlrManagementSession (reference [http://publib.boulder.ibm.com/infocenter/brjrules/v7r1/index.jsp?topic=/com.ibm.websphere.ilog.jrules.doc/html/api/html/ilog/rules/res/session/IlrManagementSession.html]) may fail with a java.lang.IllegalStateException as per the symptom above. In this situation, the only option is to deploy a single RES Console per cell. 
 2. With JRules 6.x deploying RSM in a cell where more than one RES console is deployed can lead to java.lang.IllegalStateException as per the symptom above when attempting to add an SSP through the RSM console. 
 3. With JRules 7.x DVS scenario suite executions initiated from Rule Studio to be run on a remote Java EE server in a cell where more than one RES console is deployed may fail with java.lang.IllegalStateException as per the symptom above. 
 4. The use of interceptors (i.e. IlrSessionInterceptor implementations) may fail with a java.lang.IllegalStateException or an error message such as ilog.rules.res.session.interceptor.IlrSessionInterceptorException: Unable to find RuleApp /myruleapp/myruleset for use by the interceptor. In this situation, the only option is to deploy a single RES Console per cell.


For situations 2. and 3. note that DVS and RSM are normally deployed in a non-production environment since they support the testing process of the rules prior to their deployment to production. So in practice it is not necessary to deploy multiple RES console instances for fail over purpose when in a testing environment. The recommendation is then to set up RES console and SSP in a testing cell that is separate from the production cell. In this testing cell, only one instance of RES console should be installed. RELATED INFORMATION
#Setting up multipe XUs in one cell [http://www-01.ibm.com/support/docview.wss?uid=swg21400807]


 


Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Operational Decision Manager Platform Independent 8.5, 8.0.1, 8.0, 7.5 Enterprise

---

[S2] (swg21426014.txt, ANSWER)
Title: IBM Clustering Rule Execution Server management console - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 Can we deploy more than one Rule Execution Server management console in a cluster? 

ANSWER
In a Rule Execution Server cluster, only a single Rule Execution Server management console is necessary to manage all eXecution Units (XUs) on each server and it is recommended to deploy the console on a single server in the cluster. 
You can refer to the following documentation on how to deploy the single console:
WebSphere ILOG JRules V7.X.Y: Java EE add-ons [http://publib.boulder.ibm.com/infocenter/brjrules/v7r1/index.jsp?topic=/com.ibm.websphere.ilog.jrules.install.doc/Content/Business_Rules/Documentation/_pubskel/JRules_Application_Servers/ps_Installing_JRules_IC.html] > Installing on <your application server> > Installing Rule Execution Server > Rule Execution Server deployment on cluster environments

If you need to have failover for the management console, note that with more than one management consoles deployed in a cluster, there will be no synchronization between these consoles. RuleApps deployed from one console will not be visible to the other console(s), and you will get unpredictable results if updates are published through a Rule Execution Server console that is out of sync. In order to re-synchronize the consoles, you will need to manually click "Update RuleApps" icon of each console, which forces a read from the persistence layer. 

In an active/passive configuration, execution statistics could be incorrect on the passive Rule Execution Server console(s). When the active Rule Execution Server console is down, system administrator will need to log on to the passive Rule Execution Server console and update the RuleApps. Then Rule Team Server (RTS) users or Rule Studio users can deploy rulesets by pointing to the back up Rule Execution Server console instance. 

Note that we do not support load balancing mode with active/active configuration.

You can refer to this technote [http://www-01.ibm.com/support/docview.wss?uid=swg21449103]for limitations when deploying more than one Rule Execution Server console.

RELATED INFORMATION
#Clustering Rule Team Server [http://www.ibm.com/support/docview.wss?rs=0&uid=swg21400812]
Clustering Decision Validation Services [http://www.ibm.com/support/docview.wss?rs=0&uid=swg21425487]
Clustering a transparent decision service [http://www.ibm.com/support/docview.wss?rs=0&uid=swg21473114]





Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Operational Decision Manager Platform Independent 7.5 Enterprise

---

[S3] (swg21458245.txt, CAUSE)
Title: IBM XU notification in a cluster over multiple cells - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When Rule Execution Server is used in a clustered environment with multiple cells, the XU notification of ruleset update managed by Rule Execution Server Console is limited to the scope of XUs in the same cell of the Rule Execution Server Console. 

SYMPTOM
A common scenario is: 

The cluster contains servers from cell A and cell B, each cell contains servers with XUs deployed and one Rule Execution Server console. 

Both Rule Execution Server Console are referencing the same Rule Execution Server database. 

 

When Cell A has a new ruleset deployed, Cell A RES notify the XUs within Cell A, but the XUs in Cell B are not to be notified. 

The servers in Cell B will pick up the new ruleset after a restart. 

This means there is a chance the rule execution in Cell B and Cell A will not use the same version of the ruleset consistently.


CAUSE
The scope of Rule Execution Server console is limited to the cell level: instance in Cell A will not be aware of the XUs in Cell B.


RESOLVING THE PROBLEM
Each Rule Execution Server Console must use a dedicated database. 

A hot deployment process to deploy a new RuleApp to each Rule Execution Server Console needs to be designed. 

Then Rule Execution Server console in each cell will take care of the notification for each XU within the same cell.

RELATED INFORMATION
 Clustering JRules [http://www.ibm.com/support/docview.wss?uid=swg21587817]





Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Operational Decision Manager Platform Independent 8.5, 8.0, 7.5

---

[S4] (swg21443038.txt, CAUSE)
Title: IBM Warnings in diagnostics before first execution in a Rule Execution Server XU cluster - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 Why does the XU Lookup and XU MBean steps in the diagnostics fail with warning? 

CAUSE
The XU is not available in the server containing the Rule Execution Server console.

ANSWER
Typically in a clustered environment the XU(s) and Rule Execution Server console may be installed on separate servers. The diagnostic process looks for a XU in the same server as the Rule Execution Server console. The warning messages below under "XU Lookup" are expected and indicate that such a local XU is not found. Subsequently the steps "Rule Session Execution" and "Rule Session Second Execution" are grayed because they can only be executed when a local XU is available. 

[/support/docview.wss?uid=swg21443038&aid=1] [/support/docview.wss?uid=swg21443038&aid=1] 

In the screenshot above, the warning under "XU MBean" indicates that no "XU MBean" was found in the cluster at this point. This can happen for example with Rule Execution Server on WebSphere Application Server because the XU(s) and their associated MBean are only created upon first use by an application. Subsequently the steps "MBean Execution" and "MBean Second Execution" are grayed out because they can only be executed when a XU MBean is available. 

 

Once a XU MBean has been found in the cluster (either because it was initialized by the application server at startup, or because a ruleset execution initiated by an application triggered the initialization of the XU) the diagnostic result below is expected. 


[/support/docview.wss?uid=swg21443038&aid=2] [/support/docview.wss?uid=swg21443038&aid=2] 

 

The warning under "XU Lookup" still indicates that there is no XU on the local server hosting the management console. The "Rule Session Execution" and the "Rule Session Second Execution" tabs also remain greyed out as execution in the local XU is not possible.

 


Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Operational Decision Manager Platform Independent 7.5 Enterprise

---

[S5] (swg21470178.txt, ANSWER)
Title: IBM Collecting Data: reporting a problem with ILOG JRules Rule Execution Server - United States

Text:
Collecting Data; Collecting Data; Collecting Data; MustGather; MustGather; MustGather; MustGatherDocument TECHNOTE (FAQ)

QUESTION
 Collecting data for problems with ILOG JRules Rule Execution Server component. Collecting this MustGather information before calling IBM support will help you understand the problem and save time analyzing the data. 

ANSWER
You can use the Rule Execution Server Console to monitor execution traces from Decision Warehouse, test ruleset execution in Diagnostics, manage ruleapps, rulesets, and transparent decision services, and retrieve server information. 

If you have not already contacted support, proceed with Collecting Data: Read first for all ILOG Business Rule Management Systems Components [http://www.ibm.com/support/docview.wss?uid=swg21423343]. Otherwise collect the following ILOG Rule Execution Server data:


Collecting Rule Execution Server specific information


 1. Version and Patch information for  1. RES (About menu in RES Console) 
     2. The Application Server or Web Server RES is installed on. 
     3. The JDK used. 
     4. The browser used. 
     5. The database driver used for the datasource.
    
    
 2. Topology of RES  1. The server(s) on which RES Console is deployed. 
     2. The server(s) on which XUs are deployed. 
     3. The server(s) on which the application invoking rules is deployed. 
     4. The use of cluster, multiple nodes topology of cells or domains. 
     5. The type of rule session used.
    
    
 3. The settings used by the XU  1. Pool settings from the Application Server . 
     2. ra.xml file if edited.
    
    
 4. Log files  1. RES console log, if the problem is related to deployment or RuleApp management. 
     2. XU logs if the problem is related to the rule execution. 
     3. All Application Server or Web Server log files.
        
    
    
 5. Follow instructions to send diagnostic data to IBM support [http://www.ibm.com/support/docview.wss?rs=180&uid=swg21153852].
    
    

What to do next 
Once you have collected the preceding information, you can simply submit the diagnostic data to IBM support. 


For a listing of all technotes, downloads, and educational materials specific to the Rule Execution Server component, search the WebSphere ILOG JRule Support [http://www-947.ibm.com/support/entry/portal/Overview/Software/WebSphere/WebSphere_ILOG_JRules] site .

---

[S6] (swg21621350.txt, CAUSE)
Title: IBM getTotalRulesFired() always returns 0 - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Using the method IlrExecutionTrace.getTotalRulesFired() in my application to find the number of rules executed always returns 0 even some rules are being fired.


SYMPTOM
The result of getTotalRulesFired() remains null even when some rules are executed.


CAUSE
The method getTotalRulesFired uses the information stored in the trace in order to return the number of rules executed. If the trace is not activated, the count is not being recorded.

RESOLVING THE PROBLEM
To solve this issue, you need to make sure that that trace is being activated. 


use IlrSessionRequest.setTraceEnabled(true) 


When running in Sequential mode, this means you also need to add the following setting on the RuleSet side the following property:
ruleset.sequential.trace.enabled=true


RELATED INFORMATION
#Retrieving the ruleset execution trace [http://pic.dhe.ibm.com/infocenter/dmanager/v8r0/index.jsp?topic=%2Fcom.ibm.wodm.dserver.rules.res.managing%2Ftopics%2Ftsk_res_config_getting_trace.html]

---

[S7] (swg21584856.txt, DIAGNOSING THE PROBLEM)
Title: IBM Rule Execution Server diagnostics failure - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When running the diagnostics in the Rule Execution Server console, the test "Rule Session Second Execution" fails with a "java.lang.IllegalStateException: Not all XUs have been updated with the new ruleset" error.

SYMPTOM
When you run the diagnostics in the Rule Execution Server console, the test "Rule Session Second Execution" fails with the following error: 

java.lang.IllegalStateException: Not all XUs have been updated with the new ruleset.
at ilog.rules.res.console.diagnostic.IlrConsoleDiagnostic.testRuleSessionSecondExecution(IlrConsoleDiagnostic.java:395)
at ilog.rules.res.console.diagnostic.IlrConsoleDiagnostic.execute(IlrConsoleDiagnostic.java:120)
at ilog.rules.res.console.jsf.bean.DiagnosticBean.execute(DiagnosticBean.java:56)
at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:39)
at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:25)
at java.lang.reflect.Method.invoke(Method.java:597)
at org.apache.myfaces.el.MethodBindingImpl.invoke(MethodBindingImpl.java:132)
at org.apache.myfaces.application.ActionListenerImpl.processAction(ActionListenerImpl.java:61)
at javax.faces.component.UICommand.broadcast(UICommand.java:109)
at javax.faces.component.UIViewRoot._broadcastForPhase(UIViewRoot.java:97)
at javax.faces.component.UIViewRoot.processApplication(UIViewRoot.java:171)
at org.apache.myfaces.lifecycle.InvokeApplicationExecutor.execute(InvokeApplicationExecutor.java:32)
at org.apache.myfaces.lifecycle.LifecycleImpl.executePhase(LifecycleImpl.java:95)
at org.apache.myfaces.lifecycle.LifecycleImpl.execute(LifecycleImpl.java:70)
at javax.faces.webapp.FacesServlet.service(FacesServlet.java:139)
...

DIAGNOSING THE PROBLEM
Review the application server logs for more information on what causes the error.

---

[S8] (swg1IC93972.txt, Overview)
Title: IBM IC93972: PERFORMANCE STATS PAGE ONLY AFFECTS 1 NODE AND THE VERBIAGE ON THAT PAGE IS NOT CLEAR - United States

Text:
  DIRECT LINK TO FIX
patch_SI_5020500 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FOther+software%2FSterling+B2B+Integrator&fixids=5.2.5-OtherSoftware-B2Bi-All&source=SAR]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  While using the Operations -> Performance -> Statistics
   During Performance Testing we soon after realized that the
   "Enable Performance Statistics" On/Off
   selection is NODE SPECIFIC and is NOT cluster aware.
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  Users Affected:
   All
   
   Problem Description:
   While using the Operations -> Performance -> Statistics during
   Performance Testing with onsite IBM Performance Engineering
   personnel,
   we soon after realized that the "Enable Performance Statistics"
   On/Off
   selection is NODE SPECIFIC and is NOT cluster aware.
   
   Platforms Affected:
   All
   
   
    
   
   

PROBLEM CONCLUSION
 *  Added warning verbiage to existing warning message displayed
   when performance statistic gathering is enabled as well as a
   note at the bottom of performance statistic reports.
   
   Delivered In:
   5020402, 5020500
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IC93972
   
   
 * REPORTED COMPONENT NAME
   STR B2B INTEGRA
   
   
 * REPORTED COMPONENT ID
   5725D0600
   
   
 * REPORTED RELEASE
   524
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2013-07-08
   
   
 * CLOSED DATE
   2013-07-09
   
   
 * LAST MODIFIED DATE
   2014-11-18
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   STR B2B INTEGRA
   
   
 * FIXED COMPONENT ID
   5725D0600
   
   

APPLICABLE COMPONENT LEVELS
 * R524 PSY
   UP
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_12`

### Question
```text
Can CMS certificates be created with a keysize greater than 1024?

We are trying to determine if a keysize can be greater than 1024. Any insight would be appreciated. 
```

### Answer A
```text
**Verified from excerpts:**
- The IBM HTTP Server 6.1 Key Management application for IBM Rational ClearCase (used for the CM Server) only offers **512-bit** and **1024-bit** key options when setting up SSL [S1].
- The underlying IBM Global Security Kit (GSKit) version **7.0.4.11** does support generation of **2048-bit** keys [S1].
- The reason the 2048-bit option is not shown is that the **Java version** used by the IHS 6.1 Key Management application is **too old** and does not display that a 2048-bit key is possible [S1].

**Conditional guidance / prerequisites:**
- The excerpt states that the Java version in the IHS installation area is **older** than the WebSphere Application Server version, and this version difference is where the problem exists [S1]. Therefore, if you need a 2048-bit key, you would need to use a Key Management application that runs on a **newer Java version** (e.g., the IHS 7.0.3.28 installed with IBM WebSphere Application Server) [S1]. However, the excerpt does **not** explicitly confirm that this newer version will actually display the 2048-bit option — it only identifies the old Java as the cause.

**Limitations / unconfirmed applicability:**
- The provided excerpts do **not** contain a direct statement that CMS certificates can be created with a keysize greater than 1024. The only relevant evidence ([S1]) is specific to the IHS 6.1 Key Management application for IBM Rational ClearCase, and it shows that this particular tool only offers 512/1024 options.
- The other excerpts ([S2]–[S6]) concern different products (Sterling B2B Integrator, CICS TS, Internet Explorer browser certificate requests, and Java on z/OS) and do **not** address CMS certificate creation.
- The excerpt does not confirm that simply using a newer Java version will enable 2048-bit key creation; it only explains why the option is missing. Therefore, we cannot state categorically that CMS certificates **can** be created with >1024-bit keys based on this evidence.
```

### Answer B
```text
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The question asks whether CMS certificates can be created with a keysize greater than 1024. The supplied excerpts discuss SSL key generation in IBM HTTP Server/Key Management for ClearCase/CM Server [S1], certificate key length reading in Sterling B2B Integrator [S2], CICS SSL private key length limitations [S3][S5], Internet Explorer browser certificate key size options [S4], and z/OS Java cryptographic key length changes [S6]. None of these excerpts mention "CMS certificates" or provide any guidance on creating CMS certificates with keysizes greater than 1024. The specific product/context for "CMS" is not identified in the evidence, and no relevant technical details are provided.
```

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21421977.txt, CAUSE)
Title: IBM Cannot create 2048-bit SSL key within IBM Key Management tool for IBM Configuration Management server - United States

Text:
1421977; CC; CQ; cmserver; CM Server; SSL; 2048 bit key; the IBM HTTP Server; Key Management; IBM Key Management; SSL certificate; 2048-bit; change management server; clearcase; clearquest; RATLC01310499 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 There are no options to create a 2048-bit SSL key with IBM HTTP Server 6.1 Key Management application for IBM Rational ClearCase.

SYMPTOM
You try to setup 2048-bit SSL for IBM Rational Change Management (CM) Server authentication. However, the only options are 512 bit and 1024 bit, when you run the IBM HTTP Server 6.1 Key Management application.

IBM Global Security Kit (GSKit) version 7.0.4.11, which you use for key generation, supports the generation of 2048-bit keys. Version 7.0.4.11 is installed with ClearCase and ClearQuest CM Server. Therefore, you expect that this option is available in the IBM HTTP Server (IHS) version 6.1 Key Management application.

CAUSE
The Java version that the IHS version 6.1 Key Management application is using is too old and does not show that a 2048-bit key is possible. 

There are two versions of the Key Management utility that are installed with ClearCase and ClearQuest CM Server. 

 

 * IHS version 7.0.3.22
   
   
 * IHS version 7.0.3.28, installed with IBM WebSphere Application Server.


The version number difference does not matter, however, the Java version that the files select are relevant .The Java version in the IHS installation area is older than the Websphere Application Server version. This version difference is where the problem exists. 

The IBM HTTP Server does not use Java at runtime. The Java version installed with the IBM HTTP Server is used for the following purposes.



 * a - To install and un-install the IBM HTTP Server. 
   
   
 * b - For the JAVA_HOME for the IBM Key Management Tool. 
   
   For example, the ikeyman GUI and gsk7cmd commands from the Global Security Toolkit to manage keyfiles on a non GUI environment.

---

[S2] (swg1IC93894.txt, Overview)
Title: IBM IC93894: Certificate key length greater than 1024 bites not correctly read when using SOA Outbound Security service - United States

Text:
 SUBSCRIBE TO THIS APAR
By subscribing, you receive periodic emails alerting you to the status of the APAR, along with a link to the fix after it becomes available. You can track this item individually or track all items by product.

Notify me when this APAR changes.

Notify me when an APAR for this component changes.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  The certificate extension for SubjectKeyIdentifier is not
   correctly read from the certificate if the certificate key
   length is greater than 1024 bites.
   
   Simulation Steps
   To reproduce this bug:
   - import the certificate(s) into the trusted store
   - import the BPML
   - update the ENCRYPTION_CERTIFICATE parameter* to use one of
   these certificates
   - find the base64 encoded Subject Key Identifier value in the
   service  (example
   X509SubjectKeyIdentifier">ncOh1UEPEHr6JFG25VMhQlDOkiw=</wsse:Key
   Identifier>) and decode it by using an online tool such as
   http://tomeko.net/online_tools/base64.php [http://tomeko.net/online_tools/base64.php]
   - compare this decoded value to that in the actual certificate.
   You will see that the certificate with 1024 bits is correct but
   2048 and 4096 are not correct.
   
   
    
   
   

LOCAL FIX
 *  STRRTC 375742
   JdH/JdH
   Circumvention:
   None
   
   
    
   
   

PROBLEM SUMMARY
 *  Users Affected:
   All
   
   Problem Description:
   The X509 certificate extension is not read correctly from the
   certificate in Sterling B2B Integrator if the certificate
   key length is greater than 1024 bits.
   
   Platforms Affected:
   All
   
   
    
   
   

PROBLEM CONCLUSION
 *  Resoltuion Summary:
   A code fix has been provided.
   
   Delivered In:
   5020500_2
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IC93894
   
   
 * REPORTED COMPONENT NAME
   STR B2B INTEGRA
   
   
 * REPORTED COMPONENT ID
   5725D0600
   
   
 * REPORTED RELEASE
   523
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2013-07-03
   
   
 * CLOSED DATE
   2015-02-13
   
   
 * LAST MODIFIED DATE
   2015-02-24
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   STR B2B INTEGRA
   
   
 * FIXED COMPONENT ID
   5725D0600
   
   

APPLICABLE COMPONENT LEVELS
 * R525 PSY
   UP

---

[S3] (swg1PK89833.txt, Overview)
Title: IBM PK89833: WHEN USING SSL WITH CICS IF THE DEFAULT CERTIFICATE USED HAS A  PRIVATE KEY LENGTH OF GREATER THAN 1024 CICS ABENDS DFHXS0002. - United States

Text:
z/os  A FIX IS AVAILABLE
Obtain the fix for this APAR.


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  If a CICS region is configured to use SSL and the default
   certificate in the keyring used by the CICS region has a private
   key length greater than 1024 then CICS display message
   
   DFHXS0002  xxxxxxxxx A severe error (code X'0109') has occurred
   in module DFHXSDM.
   
   and then abend U1800.
   
   
    
   
   

LOCAL FIX
 *  Create the default certificate to be used by the CICS/SSL
   connection to have a private key length of 1024 or less.
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: All CICS users.                              *
   ****************************************************************
   * PROBLEM DESCRIPTION: DFHXS0002  A severe error               *
   *                      (code X'0109') has occurred in module   *
   *                      DFHXSDM.                                *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   A keyring was created where the default certificate had a
   private key size greater than 1024 bytes, this was then
   specified as the KEYRING parameter in the CICS System
   Initialisation Table (the SIT). During CICS initialisation
   msgDFHXS0002 was issued and CICS abended with U1800.
   This is because DFHXSIS does not supply a large enough
   buffer on the IRRSDL00 call to RACF which is used to obtain
   the certificate and the private key.
   The same problem will occur if a TCPIPSERVICE or a
   CORBASERVER is defined specifying a certificate with a private
   key greater than 1024 bytes in length. In that case DFHXSCT
   does not supply a large enough buffer. When the resource is
   installed, this results in msgDFHXS0002 being issued.
   
   Additional keywords: msgDFHXS0002 XS0002 U1800 SSL 0109
   GET-PARMS-FAILED 0B08 IRRSDL00_ERROR INQUIRE_CERTIFICATE
   
   
    
   
   

PROBLEM CONCLUSION
 *  DFHXSIS and DFHXSCT have been changed to pass a buffer of
   length 4096 on the IRRSDL00 call.
   
   
    
   
   

TEMPORARY FIX
 *  *********
               * HIPER *
               *********
   FIX AVAILABLE BY PTF ONLY
   
   
    
   
   

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PK89833
   
   
 * REPORTED COMPONENT NAME
   CICS TS Z/OS V4
   
   
 * REPORTED COMPONENT ID
   5655S9700
   
   
 * REPORTED RELEASE
   600
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   YesHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2009-06-25
   
   
 * CLOSED DATE
   2009-07-27
   
   
 * LAST MODIFIED DATE
   2009-08-03
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
    PK87785 [http://www-01.ibm.com/support/docview.wss?uid=swg1PK87785]
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
    UK48716
   
   

MODULES/MACROS
 *  DESXSCT  DESXSIS  DFHXSCT  DFHXSIS
   
   
    
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   CICS TS Z/OS V4
   
   
 * FIXED COMPONENT ID
   5655S9700
   
   

APPLICABLE COMPONENT LEVELS
 * R600 PSY UK48716 [HTTPS://WWW14.SOFTWARE.IBM.COM/WEBAPP/SET2/ORDERMEDIA/SHOPCART?PTFS=UK48716]
   UP09/07/29 P F907
   
   

FIX IS AVAILABLE
 * SELECT THE PTF APPROPRIATE FOR YOUR COMPONENT LEVEL. YOU WILL BE REQUIRED TO SIGN IN. DISTRIBUTION ON PHYSICAL MEDIA IS NOT AVAILABLE IN ALL COUNTRIES.

---

[S4] (swg1PQ31824.txt, Overview)
Title: IBM PQ31824: INTERNET EXPLORER(IE) BROWSER DOESN'T DISPLAY THE CERTIFICATE KEY SIZE OPTION WHEN USING CASERVLET FOR BROWSER CERT. REQUESTS. - United States

Text:
z/os SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  The webserver CAServlet tool option for creating a browser
   certificate request does not give the security administrator the
   option to specify the key size(1024 or 512).  The option is
   currently available for the Netscape browser.  Depending on the
   level of encryption(US or Export) the customer may want to use
   the strong encryption method.
   
   
    
   
   

LOCAL FIX
 *  The browser creates the certificate request and not the
   webserver.  The Microsoft Internet Explorer browser determines
   the level of encryption by the user's browser level.  If the
   customer is using the IE export version the browser defaults to
   512-bit.  If the customer is IE US security the browser defaults
   to 1024-bit.  The customer will need to ensure users have the
   correct level of IE installed before the certificate request
   is created.
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: Those using the CA utility (CAServlet).      *
   ****************************************************************
   * PROBLEM DESCRIPTION: When using the CA utility and an        *
   *                      Internet Explorer browser you do not    *
   *                      get the option to choose a different    *
   *                      key size when requesting a browser      *
   *                      certificate.                            *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   When using the CA utility to create a certificate from an
   Internet Explorer browser the user does not have the option to
   choose the key size.  Internet Explorer does not allow the user
   to select the size key he/she would want to use even if it
   is less then what the browser can manage.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Internet Explorer Browsers only create keys the same size as the
   browsers they are requested from, so a browser with 128 bit
   encryption ability will only allow a 1024 bit key to be built
   and a browser with 56 bit encryption will only allow a 512 bit
   key to be built.  This is an Internet Explorer limitation.
   
   Changes need to made to the Certificate Authority utility
   appendix in the Planning, Installing, and Using books for
   releases 5.1 and 5.2, and Chapter 4 How do I act as a
   certificate authority and issue my own certificates in the
   Webmaster's Guide for release 5.0.  In the section that
   explains how to Request a Browser Certificate the following
   needs to be added:
   Note: Internet Explorer Browsers only create keys the same size
   as the browsers they are requested from, so a browser with 128
   bit encryption would receive a 1024 bit key, a browser with
   56 bit encryption would receive a 512 bit key from the CA
   utility.
   Internet Explorer does not allow the user to select the size
   key he/she would want to use even if it is less then what
   the browser can manage.
   
   For V5.2 IBM HTTP Server:
   The update needs to be added to the Planning, Installing, and
   Using book.
   Updates for this book are available on the Web site at URL:
   http://www.ibm.com/software/webservers/httpservers/doc52.html [http://www.ibm.com/software/webservers/httpservers/doc52.html]
   
   For V5.1 IBM HTTP Server:
   The update needs to be added to the Planning, Installing, and
   Using book.
   Updates for this book are available on the Web site at URL:
   http://www.ibm.com/software/webservers/httpservers/doc51.html [http://www.ibm.com/software/webservers/httpservers/doc51.html]
   
   For V5.0 Lotus Domino Go Webserver:
   The update needs to be added to the Webmaster's Guide.
   Updates for this book are available on the Web site at URL:
   http://www.ibm.com/software/webservers/dgw/doc50.htm [http://www.ibm.com/software/webservers/dgw/doc50.htm]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PQ31824
   
   
 * REPORTED COMPONENT NAME
   DGW/WAS OS/390
   
   
 * REPORTED COMPONENT ID
   5697D4300
   
   
 * REPORTED RELEASE
   501
   
   
 * STATUS
   CLOSED DOC
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   1999-10-17
   
   
 * CLOSED DATE
   2000-06-26
   
   
 * LAST MODIFIED DATE
   2000-06-26
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

Publications Referenced SC31869002 SC31869001 SC31869100 FIX INFORMATION

APPLICABLE COMPONENT LEVELS

---

[S5] (swg1PK87785.txt, Overview)
Title: IBM PK87785: WHEN USING SSL WITH CICS IF THE DEFAULT CERTIFICATE USED HAS A PRIVATE KEY LENGTH OF GREATER THAN 1024 CICS ABENDS DFHXS0002. - United States

Text:
z/os  A FIX IS AVAILABLE
Obtain the fix for this APAR.


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  If a CICS region is configured to use SSL and the default
   certificate in the keyring used by the CICS region has a private
   key length greater than 1024 then CICS display message
   
   DFHXS0002  xxxxxxxxx A severe error (code X'0109') has occurred
   in module DFHXSDM.
   
   and then abend U1800.
   
   
    
   
   

LOCAL FIX
 *  Create the default certificate to be used by the CICS/SSL
   connection to have a private key length of 1024 or less.
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: All CICS users.                              *
   ****************************************************************
   * PROBLEM DESCRIPTION: DFHXS0002  A severe error               *
   *                      (code X'0109') has occurred in module   *
   *                      DFHXSDM.                                *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   A keyring was created where the default certificate had a
   private key size greater than 1024 bytes, this was then
   specified as the KEYRING parameter in the CICS System
   Initialisation Table (the SIT). During CICS initialisation
   msgDFHXS0002 was issued and CICS abended with U1800.
   This is because DFHXSIS does not supply a large enough
   buffer on the IRRSDL00 call to RACF which is used to obtain
   the certificate and the private key.
   The same problem will occur if a TCPIPSERVICE or a
   CORBASERVER is defined specifying a certificate with a private
   key greater than 1024 bytes in length. In CICS TS 3.1 the
   IRRSDL00 calls are made in DFHXSEJ for TCPIPSERVICE and
   DFHXSCT for CORBASERVER. In CICS TS 3.2 both resource types
   are processed by DFHXSCT. In all cases, supplying a buffer that
   is not large enough results in msgDFHXS0002 being issued.
   
   Additional keywords: msgDFHXS0002 XS0002 U1800 SSL 0109
   GET-PARMS-FAILED 0908 0B08 IRRSDL00_ERROR INQUIRE_CERTIFICATE
   INQUIRE_DISTINGUISHED_NAME
   
   
    
   
   

PROBLEM CONCLUSION
 *  DFHXSIS and DFHXSCT have been changed to pass a buffer of
   length 4096 on the IRRSDL00 call for CICS TS 3.1 and
   CICS TS 3.2.
   DFHXSEJ has also been changed to pass a buffer of length
   4096 on the IRRSDL00 call for CICS TS 3.1.
   
   
    
   
   

TEMPORARY FIX
 *              *********
               * HIPER *
               *********
   FIX AVAILABLE BY PTF ONLY
   
   
    
   
   

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PK87785
   
   
 * REPORTED COMPONENT NAME
   CICSTS V3 Z/OS
   
   
 * REPORTED COMPONENT ID
   5655M1500
   
   
 * REPORTED RELEASE
   400
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   YesHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2009-06-02
   
   
 * CLOSED DATE
   2009-07-27
   
   
 * LAST MODIFIED DATE
   2009-08-03
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
    PK89833 [http://www-01.ibm.com/support/docview.wss?uid=swg1PK89833] UK48704 UK48713
   
   

MODULES/MACROS
 *     DESXSCT  DESXSEJ  DESXSIS  DFHXSCT  DFHXSEJ
   DFHXSIS
   
   
    
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   CICSTS V3 Z/OS
   
   
 * FIXED COMPONENT ID
   5655M1500
   
   

APPLICABLE COMPONENT LEVELS
 * R400 PSY UK48704 [HTTPS://WWW14.SOFTWARE.IBM.COM/WEBAPP/SET2/ORDERMEDIA/SHOPCART?PTFS=UK48704]
   UP09/07/31 P F907
   
   
 * R500 PSY UK48713 [HTTPS://WWW14.SOFTWARE.IBM.COM/WEBAPP/SET2/ORDERMEDIA/SHOPCART?PTFS=UK48713]
   UP09/07/31 P F907
   
   

FIX IS AVAILABLE
 * SELECT THE PTF APPROPRIATE FOR YOUR COMPONENT LEVEL. YOU WILL BE REQUIRED TO SIGN IN. DISTRIBUTION ON PHYSICAL MEDIA IS NOT AVAILABLE IN ALL COUNTRIES.

---

[S6] (swg1PM53982.txt, Overview)
Title: IBM PM53982: NEW FUNCTION IN SUPPORT OF LATEST NIST PUBLISHED RECOMMENDATIONS FOR STRONGER CRYPTOGRAPHIC KEYS - United States

Text:
z/os SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  The National Institute of Standards and Technology (NIST) has
   published a recommendation, "Transitions:  Recommendation for
   Transitioning the Use of Cryptographic Algorithms and Key
   Lengths", NIST special publication 800-131A,
   http://csrc.nist.gov/publications/nistpubs/800-131A/sp800-131A.p [http://csrc.nist.gov/publications/nistpubs/800-131A/sp800-131A.p]
   df, for using stronger cryptographic keys and more robust
   algorithms to protect sensitive information.
   The default encryption key lengths have been increased for
   the Digital Signature Algorithm (DSA)  and the Diffie-Hellman
   Algorithm (DH), to conform to the NIST recommendations.  Support
   for this NIST recommendation has also been implemented in ICSF
   FMID HCR7790 and ICSF FMID HCR7780 with APAR OA36882 [http://www-01.ibm.com/support/docview.wss?uid=isg1OA36882] applied.
   **
   This new function is specific to the z/OS IBMPKCS11Impl provider
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  The z/OS IBMPKCS11Impl provider may throw exceptions due to
   software cryptographic key length changes.  These exceptions
   are caused when software cryptographic provider keys are
   translated to hardware cryptographic provider keys with
   lengths greater than what is supported by installed
   cryptographic services.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Beginning with IBM SDK 6.0 SR10, IBM SDK 6.0.1 SR1, and IBM
   SDK 7.0 SR1, default key lengths have been increased for the
   Digital Signature Algorithm (DSA), and the Diffie-Hellman
   Algorithm (DH), to conform to the NIST 800-131A
   recommendations.  The default key length for DSA and DH
   where changed from 1024 to 2048.
   
   One of the exceptions that may be thrown in such a situation
   is a java.security.InvalidKeyException that includes the
   string "Invalid key spec:  Attribute value is invalid"
   
   ICSF PKCS #11 supported key lengths can be found in "z/OS
   Cryptographic Services ICSF Writing PKCS #11 Applications",
   publication SA23-2231-04.
   http://publibz.boulder.ibm.com/epubs/pdf/csfbaz40.pdf. [http://publibz.boulder.ibm.com/epubs/pdf/csfbaz40.pdf.]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PM53982
   
   
 * REPORTED COMPONENT NAME
   JAVA Z/OS 31
   
   
 * REPORTED COMPONENT ID
   620700105
   
   
 * REPORTED RELEASE
   600
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2011-12-09
   
   
 * CLOSED DATE
   2011-12-14
   
   
 * LAST MODIFIED DATE
   2011-12-14
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   JAVA Z/OS 31
   
   
 * FIXED COMPONENT ID
   620700105
   
   

APPLICABLE COMPONENT LEVELS
 * R600 PSN
   UP
   
   
 * R601 PSN
   UP
   
   
 * R700 PSN
   UP
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_13`

### Question
```text
Why is OCR is putting multiple lines on one line?

I am running an APT application, and multiple detail lines are getting put on a single line within my .TXT file.  Is there something I can do about this? 
```

### Answer A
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

### Answer B
```text
**Verified from excerpts**
- The cause is described for IBM Datacap Taskmaster Capture: when text is not cleanly printed in lines (e.g., font varies or text is vertically offset), `NormalizeCCO` may not be able to determine where to separate lines and can merge all words into a single line [S1].
- The resolution is to add an action prior to `NormalizeCCO` [S1]. The first parameter of that action is the percentage of a line that two words must be vertically offset to be considered separate lines; if not set, the default is 50 [S1]. Lower values are more likely to split words into separate lines, while higher values are more likely to merge words into a single line [S1]. The excerpt gives an example where a 35% offset is used [S1].
- The excerpt’s cross-reference lists Datacap Taskmaster Capture on Windows, versions 9.0.1 and 9.0.0 [S1].

**Conditional guidance / prerequisites**
- This fix applies only if your workflow actually uses `NormalizeCCO` in IBM Datacap Taskmaster Capture [S1]. If your “APT application” is not Datacap Taskmaster Capture, the provided evidence does not support applying this change.
- Before changing the parameter, confirm that the merged-line symptom is caused by `NormalizeCCO`; the excerpt does not provide a diagnostic to rule out other causes.
- The excerpt does not name the action to add (the action name is blank in the provided text), so you will need the exact action name from your Datacap documentation before implementing the workaround.

**Limitations / unconfirmed applicability**
- The excerpt does not mention an “APT application” or a `.TXT` file specifically; it refers to CCO files and recognition results [S1].
- The action name and exact parameter syntax are not provided in the excerpt, so the workaround cannot be fully implemented from this evidence alone.
- The other excerpts do not address this symptom: [S2] concerns `TxtToImage` spacing, [S3] concerns z/OS MLWTO alignment, [S4] concerns a “Word too tall” recognition error, [S5] concerns blank lines in CATIA APT source, [S6] concerns general OCR misreading, [S7] concerns tab-delimited `.txt` line breaks, and [S8] concerns Maximo Anywhere single-line descriptions.
```

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21701910.txt, CAUSE)
Title: IBM NormalizeCCO merging lines with IBM Datacap Taskmaster Capture - United States

Text:
normalizecco; merge lines; recognition TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 After running NormalizeCCO, words on separate lines are merged into a single line of text when using IBM Datacap Taskmaster Capture. 

SYMPTOM
In the following image, Word 1 and Word 2 are on separate lines, but after NormalizeCCO is run may show in a single line as Word Word 1 2. 

[/support/docview.wss?uid=swg21701910&amp;aid=1]


CAUSE
When text is not cleanly printed in lines, such as when the font varies or the text is vertically offset, Datacap may not always be able to locate text when loading field values. The NormalizeCCO goes through the CCO file, and cleans up all the entries so they appear in regular lines. For most images this improves ultimate recognition results, but for some complex images, NormalizeCCO cannot determine where to separate the lines and merges all words into a single line.


RESOLVING THE PROBLEM
Add the following action prior to NormalizeCCO. 

 * 
 * 

The first parameter is the percentage of a line that two words must be offset to be considered as separate lines. If the value is not set, the default is 50. In the example, if two words are vertically offset by more than 35% of the height of the words, then they are considered to be on separate lines. Lower values are more likely to split words into separate lines. Higher values are more likely to merge words into a single line. 


Cross reference information Segment Product Component Platform Version Edition Enterprise Content Management Datacap Not Applicable Windows 9.0.1, 9.0.0

---

[S2] (swg1IO21745.txt, Overview)
Title: IBM IO21745: CONVERT ACTION TXTTOIMAGE DOES NOT PRESERVE SPACE FORMATTING - United States

Text:
 SUBSCRIBE TO THIS APAR
By subscribing, you receive periodic emails alerting you to the status of the APAR, along with a link to the fix after it becomes available. You can track this item individually or track all items by product.

Notify me when this APAR changes.

Notify me when an APAR for this component changes.



 DIRECT LINK TO FIX
IBM Datacap Taskmaster Capture 8.1 Fix Pack 3 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FInformation+Management%2FDatacap+Taskmaster+Capture&fixids=8.1.0.3-Datacap-Taskmaster-WIN-FP003&source=SAR]


APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  TxtToImage can lose formatting / spacing during conversion from
   text files, where the output images' text may appear off-center
   and dissimilar to the source file equivalent due to a non-fixed
   width font being specified.
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * windows user                                                 *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * See Error Description                                        *
   ****************************************************************
   * RECOMMENDATION:                                              *
   * apply fix pack 3                                             *
   ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  apply fix pack 3
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IO21745
   
   
 * REPORTED COMPONENT NAME
   DATACAP TASKMST
   
   
 * REPORTED COMPONENT ID
   5725C1500
   
   
 * REPORTED RELEASE
   810
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2014-07-16
   
   
 * CLOSED DATE
   2015-05-04
   
   
 * LAST MODIFIED DATE
   2015-05-04
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   DATACAP TASKMST
   
   
 * FIXED COMPONENT ID
   5725C1500
   
   

APPLICABLE COMPONENT LEVELS
 * R810 PSY
   UP

---

[S3] (swg1OA27576.txt, Overview)
Title: IBM OA27576: MLWTO MESSAGES FROM DESCRIPTOR CODE 3-10 AND 12 SHOW THE SECOND AND SUBSEQUENT LINES TO BE OUT OF ALIGNMENT - United States

Text:
z/os  A FIX IS AVAILABLE
Obtain the fix for this APAR.


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  MLWTO from desc code 3-10, 12 show lines out of alignment.
   Here is the original MLWTO as appears in the syslog:
   +USR000I THIS IS THE FIRST LINE!
            THIS IS THE SECOND LINE!
            THIS IS THE THIRD LINE!
   And this is how the messags shows in the netlog:
    USR000I THIS IS THE FIRST LINE!
             THIS IS THE SECOND LINE!
             THIS IS THE THIRD LINE!
   
   
    
   
   

LOCAL FIX
 *  none at this time
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: All users of Tivoli NetView for z/OS V5R3.   *
   ****************************************************************
   * PROBLEM DESCRIPTION: Lines of a multi-line write to operator *
   *                      (multiline WTO, MLWTO) message from an  *
   *                      unauthorized program are not aligned    *
   *                      properly.                               *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   When a multi-line write to operator (multiline WTO, MLWTO) is
   issued from an unauthorized program, NetView strips off the plus
   sign ("+") added by MVS from the first line when it receives the
   message. However, MVS also adds an extra blank to each of the
   following lines, but NetView does not remove those also. This
   causes the lines to not be aligned as they were issued.
   The fix for APAR OA19629 [http://www-01.ibm.com/support/docview.wss?uid=swg1OA19629] was incorporated into V5R3 incorrectly.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Module DSIMSGSC is being changed to reset the IFRAUPLS flag if
   the first line of a multiline message does not start with a plus
   sign. Subsequently, the testing of IFRAUPLS for every line
   (including the first one) is enough to indicate whether the
   first character should be stripped off.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   OA27576
   
   
 * REPORTED COMPONENT NAME
   NETVIEW FOR Z/O
   
   
 * REPORTED COMPONENT ID
   5697ENV00
   
   
 * REPORTED RELEASE
   53B
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2009-01-09
   
   
 * CLOSED DATE
   2009-02-13
   
   
 * LAST MODIFIED DATE
   2009-04-01
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
    UA45896
   
   

MODULES/MACROS
 *  DSIMSGSC
   
   
    
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   NETVIEW FOR Z/O
   
   
 * FIXED COMPONENT ID
   5697ENV00
   
   

APPLICABLE COMPONENT LEVELS
 * R53B PSY UA45896 [HTTPS://WWW14.SOFTWARE.IBM.COM/WEBAPP/SET2/ORDERMEDIA/SHOPCART?PTFS=UA45896]
   UP09/03/11 P F903
   
   

FIX IS AVAILABLE
 * SELECT THE PTF APPROPRIATE FOR YOUR COMPONENT LEVEL. YOU WILL BE REQUIRED TO SIGN IN. DISTRIBUTION ON PHYSICAL MEDIA IS NOT AVAILABLE IN ALL COUNTRIES.

---

[S4] (swg21620875.txt, CAUSE)
Title: IBM Recognition gives Word too tall error with IBM Datacap Taskmaster Capture - United States

Text:
recognition OCR OCR_A OCR_S TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When performing recognition on an image, recognition fails. The RRS log entry shows:

Word too tall, removed. 

CAUSE
This error can occur when the height of the word in pixels exceeds the configured limit. It can also occur when the recognition engine cannot identify the boundaries of the word.

RESOLVING THE PROBLEM
Do one of the following as appropriate for the situation. 

 * Verify that the newest recognition engine is being used. Currently this is done using the RecognizePageOCR_S action from the ocr_sr library. 
 * Increase the height limit for the action using SetMaxCharacterHeightTMM(x) where x represents the height in pixels. Default depends on the DPI, but for 300 DPI is 64. 
 * Reduce the height of the word in pixels. This may be done either by making the word smaller, or by reducing the number of pixels per inch for the tiff.

---

[S5] (swg1HD54454.txt, Overview)
Title: IBM HD54454: NCG / TWO BLANK LINES ARE OUTPUTTED IN APT SOURCE - United States

Text:
AIX SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PERMANENT RESTRICTION.
    
   
   

ERROR DESCRIPTION
 *  NCG / TWO BLANK LINES ARE OUTPUTTED IN APT
   SOURCE
   .
   SCENARIO
   .
   1. Start CATIA
   2. File / Open CATProcess
   3. Click " Generate NC Output Interactively " (see
   ppt) Execute
   2 blank lines are outputted in APT source
   Remark: On CATIA V4 (CATNC utility), there is no
   blank line.
   On Postprocessor, if there is unnecessary character
   or blank in APT, operation cannot be done
   successfully.
   .
   PROBLEM
   .
   Two empty lines are generated at the end of APT
   file
   .
   EXPECTED RESULT
   .
   No blank lines should be generated in APT file
   .
   .
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  NCG / TWO BLANK LINES ARE OUTPUTTED IN APT SOURCE
   NCG / TWO BLANK LINES ARE OUTPUTTED IN APT
   SOURCE
   .
   SCENARIO
   .
   1. Start CATIA
   2. File / Open CATProcess
   3. Click " Generate NC Output Interactively " (see
   ppt) Execute
   2 blank lines are outputted in APT source
   Remark: On CATIA V4 (CATNC utility), there is no
   blank line.
   On Postprocessor, if there is unnecessary character
   or blank in APT, operation cannot be done
   successfully.
   .
   PROBLEM
   .
   Two empty lines are generated at the end of APT
   file
   .
   EXPECTED RESULT
   .
   No blank lines should be generated in APT file
   .
   .
   
   
    
   
   

PROBLEM CONCLUSION
 *  THIS PROBLEM IS PERMANENT RESTRICTION IN
   CATIA
   .
   Incident Diagnosis :
   TWO BLANK LINES ARE OUTPUTTED IN APT
   SOURCE
   .
   Restriction Explanation :
   The amount of code change to implement this is
   huge and too dangerous to implement as it has an
   impact on the architecture. Also, this has an impact
   on the current APT structure which is used by other
   users.
   .
   By-Pass :
   remove the lines manually
   .
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   HD54454
   
   
 * REPORTED COMPONENT NAME
   CATIA V5 NT>XP
   
   
 * REPORTED COMPONENT ID
   569151000
   
   
 * REPORTED RELEASE
   516
   
   
 * STATUS
   CLOSED PRS
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2006-07-03
   
   
 * CLOSED DATE
   2006-07-19
   
   
 * LAST MODIFIED DATE
   2006-07-19
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION

APPLICABLE COMPONENT LEVELS

---

[S6] (swg21131298.txt, RESOLVING THE PROBLEM)
Title: IBM Why the OCR is still misreading the text? - United States

Text:
OCR; text; robot; image; region; 1131298 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Why the OCR is still misreading the text? 

RESOLVING THE PROBLEM
QUESTION: 

Why is the OCR (Optical Character Recognition) misreading the text?

ANSWER:

Unfortunately, there is nothing more that can be done if the below recommendations are followed.
Enhancements have been entered in our system to improve this functionality in the future releases.
27629 Enhancement - Modify baseline of region OCR verification 
26506 Enhancement: Improvement for the OCR feature of the Image Comparator 
10167 Better OCR 

For information about OCR Tips, open the online Help and search the index for OCR.


From the online help:


OCR Tips

The following tips will help you create OCR regions that test well. For
information on creating OCR regions, see Creating OCR Regions.


· To get the best results from an OCR operation - place the region
rectangle border so that the left side is close to the first character of
the text to be recognized. If there's a lot of space there, it doesn't
operate as well, and sometimes the tool may fail to recognize the text. If
you get an OCR error, use the Zoom commands to zoom in on the area, and move
the left border closer to the first character. 

· Fit all the borders of the region as tightly as possible around the
text. 

· When you create an OCR region, it is automatically "read." Check the
Mask/OCR List to make sure all the text appears that you want to be tested,
and that no extra text is present. Resize or move the region if necessary.
To eliminate extraneous marks, you may need to make it smaller. To include
all the text you want tested, you may need to make it larger. See Moving and
Resizing OCR Regions.

· If your region contains white or light colored text, use the Light
text option in the OCR Region dialog box. This box automatically opens when
you create an OCR region.

· If your region contains text on a gray or dark colored background,
use the Gray background option in the OCR Region dialog box. This box
automatically opens when you create an OCR region.

· If the OCR region border accidentally includes some part of a
graphic or icon, it may fail to recognize the text within the region. Resize
the region so that you don't include part of a graphic.

· Smaller fonts are harder to recognize. Larger fonts test better.
Also, bold fonts are easier to recognize.

· If you have a colored font on a colored background, play with the
option settings in the OCR Region dialog box to see what works best. The
image is converted to black and white before sending it to be recognized.
You can check the OCR<number>.BMP in the Windows temp directory to see what
was actually produced and to use as a guide in these cases. The number in
this file name corresponds to the number listed in the Mask/OCR List. See
the note below.

· Unless you're depending on and making decisions in script based on
the recognized text, it's not necessarily important that all letters of a
text string are recognized correctly. It's only important that it be done
the same way during recording and playback, so that the results are
accurate. If you notice any characters not being picked up, it may not be
malfunctioning, but may just have a limitation. Chances are it will work
accurately even if every character is not recognized. 

· When the OCR engine cannot recognize a character based on its
surroundings, it will insert a '
~' character. Some characters in 8 point MS Sans Serif (default Windows
font) are harder to read than others - those with a blocky shape are easier
than those with angles. This is due to the DPI resolution at which they're
captured versus what is provided to the recognition engine. The characters
appear more jagged at the higher DPI if they have curves.

· We recommend 150 DPI for the best operation of OCR. This is the
default setting found in the Options dialog box.

 

HISTORICAL NUMBER
 145395049

---

[S7] (swg21478025.txt, RESOLVING THE PROBLEM)
Title: IBM Importing tab-delimited .txt file breaking lines in the middle - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I have a tab-delimited .txt file saved from Excel 2007 and it looks fine in NotePad -- one line per record -- but when I import it into Statistics via the Text Import Wizard some records are broken into 2 and 3 lines. Viewing the same .txt file in a non-Microsoft text editor such as Programmers File Editor displays the same "breaks" in the lines as those created in Statistics.

The "breaks" seem to be where I inserted a line break in a particular cell in Excel using <alt>-Enter. 

RESOLVING THE PROBLEM
If you open that .txt file in a Hexadecimal File Editor, you can see that the <alt>-Enter action is creating a 0A character -- a Line Feed. Microsoft applications only fully break lines when they encounter a Carriage Return/Line Feed -- which would be 0D 0A. And that's why NotePad or WordPad displays the file as you might expect it to look -- as it does in Excel.

But most, if not all, non-Microsoft applications will break a line on a plain Line Feed because that's all non-Windows platforms such as Unix use to designate a line break -- they do not use Carriage Return Line Feed. 

This behavior isn't new to Statistics v17 -- v15, for example, behaved the same way

RELATED INFORMATION
 Need more help? Our Statistics forum is Live! [https://developer.ibm.com/answers/topics/statistics.html?smartspace=predictive-analytics]


 

HISTORICAL NUMBER
 83256

---

[S8] (swg22008456.txt, ANSWER)
Title: IBM Why is the Description entered over multiple lines saved/shown as a single line? - United States

Text:
ANYWHERE; MULTIPLE LINES; RICH TEXT TECHNOTE (FAQ)

QUESTION
 Why is the Description entered over multiple lines in the Maximo Anywhere app saved/shown as a single line? 

ANSWER
Steps to replicate: 
1. Go to the Service Requests app on the mobile device.

2. Create a new Request record.
Summary : Test
Enter multiple lines in the Description field.
For example :
TESTLINE1
TESTLINE2
TESTLINE3

Click on the 'Create' button. New SR 1208 will then be created.

Open 1208 SR. In the Service Request Details, you can see the description correctly with 
multiple lines entered.


3. Go to the Service Request application in Maximo Desktop.
Open the Service Request #1208.
If you look at the Details field, you will notice the Description data is displayed with one line.

TESTLINE1 TESTLINE2 TESTLINE3


4. Please create an SR in the Service Requests application in Maximo Desktop.
SR : 1211
Enter multiple lines for the Detail field like :
TEST1
TEST2
TEST3

Save the SR record.

5. Go to the Service Requests app on the mobile device.
Open 1211
Description is shown as 
<div>TEST1</div><div>TEST2</div><div>TEST3</div><!--RICH TEST -->



Why is the Description entered over multiple lines in the Maximo Anywhere app saved/shown as a single line?
According to our Maximo Development team's confirmation, this is a limitation in Maximo Anywhere. 

Please submit a Request for Enhancement. Your request will be assessed by the product architects in terms of relevance for future releases. [http://www.ibm.com/developerworks/rfe/?BRAND_ID=90]
[http://www.ibm.com/developerworks/rfe/?BRAND_ID=90]
http://www.ibm.com/developerworks/rfe/?BRAND_ID=90 [http://www.ibm.com/developerworks/rfe/?BRAND_ID=90]
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_14`

### Question
```text
CQWEB  can\'t retrieve repository dropdown list options in RedHat Linux, how to deal with it ?

I setup a cq demo env in redhat linux with oracle database, CQ 7.1.2, LRKS 8.1.3,  Linux CQ client can login CQ as the following picture 1, but CQWEB login page can't retrieve the repository dropdown list options as the following picture 2.  I used cqreg to register CQ database:

cqreg add_dbset -v ORACLE -s 192.168.0.84 -d ESBDB -u cqadmin -p cqadmin -dbset CQ_DEMO_ORACLE -co LOB_TYPE=CLOB -force

What's matter for this happen? 
```

### Answer A
```text
**Verified from excerpts:**
- The empty repository dropdown list on the ClearQuest Web login page can be caused by: (1) no connections defined on the ClearQuest Web server, (2) ClearQuest Web not configured correctly, or (3) corruption with browser cookies and cache [S2].
- The database set connection may not be properly configured on the server, or there may be an incorrect deployment of the CM Server [S6].
- The `cqreg add_dbset` command is a valid way to define a connection on Unix/Linux [S2][S3][S5]. The command syntax you used (`cqreg add_dbset -v ORACLE -s ... -d ... -u ... -p ... -dbset ... -co "LOB_TYPE=CLOB"`) matches the documented Oracle example [S5].
- The `CQ_DATABASES` environment variable determines where the database registry is located; if not set, it should point to `/opt/rational/clearquest/CQDB_rgys/cqdb_registry/` [S5].
- For ClearQuest Web 7.1.2.x, the `CqServerConn.properties` file is located at `<install directory>/RationalSDLC/common/CM/profiles/cmprofile/installedApps/dfltCell/TeamEAR.ear/cqweb.war/WEB-INF/classes`, where `<install directory>` is `/opt/ibm` on Unix [S2]. The `TEAM_SERVER_URL` and `TEAM_SERVER_SOAP_PORT` parameters in that file must match the WebSphere Application Server settings (`WC_defaulthost` and `SOAP_CONNECTOR_ADDRESS`) [S2].
- Check `SystemErr.log` for `ConnectorException ADMC0016E: The system cannot create a SOAP connector to connect to host localhost at port 12880` [S2].
- Check `SystemOut.log` (on Unix/Linux: `/opt/rational/common/CM/logs/server1/`) for errors such as `CRVSV0202E`, `CRVSV0205E`, `CRVSV0898E`, or `NMSV0610I` [S6].
- Clear the browser cookies and cache (temporary internet files) to force a re-download of files [S2].

**Conditional guidance / prerequisites:**
- If the `cqreg add_dbset` command produced the error "Default DB path is not set" or "/opt/rational/clearquest/CQDB_rgys/cqdb_registry/7.0.0 does not exist. Use cqreg initialize first", then run `cqreg initialize` (as root if necessary) before re-running `add_dbset`, and ensure `CQ_DATABASES` is set to the desired registry path [S8].
- If the connection works with the ClearQuest client on the CQ Web server, then the issue is likely CQ Web configuration or browser cache; if the connection does not work with the client, use `cqreg` on Unix to define a valid connection [S2].
- If the `TEAM_SERVER_URL` and `TEAM_SERVER_SOAP_PORT` values in `CqServerConn.properties` do not match the WebSphere Application Server settings, update them accordingly [S2].
- Restart the Web services on the machine to force a refresh of the available connections list [S1]. (Note: the specific service names for 7.1.2 are not given in the excerpt.)
- If `SystemOut.log` shows `NMSV0610I` or `CRVSV0202E`/`CRVSV0205E`/`CRVSV0898E`, this indicates an incorrect CM Server deployment or RPC server issues; verify the CM Server configuration [S6].

**Limitations / unconfirmed applicability:**
- [S1] is Windows-specific (registry key `HKEY_USERS\.DEFAULT\Software\Rational Software\ClearQuest\<version>\Core\Databases`, Windows administrator, Maintenance Tool) and does not directly apply to a RedHat Linux environment [S1].
- [S4] is specific to Microsoft SQL Server and a non-default port (1433); it does not apply to your Oracle database setup [S4].
- [S7] is specific to ClearQuest 2003.06 patches 7-18 and a JRE/Data Direct ODBC issue; it does not apply to ClearQuest 7.1.2 [S7].
- The excerpts do not provide a specific fix for the exact combination of RedHat Linux, Oracle, CQ 7.1.2, and LRKS 8.1.3; they provide general troubleshooting steps. The LRKS 8.1.3 version is not mentioned in any excerpt.
- The exact service names to restart for ClearQuest Web 7.1.2 on Linux are not specified in the provided excerpts.
```

### Answer B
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

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21376001.txt, RESOLVING THE PROBLEM)
Title: IBM Repository connections missing in ClearQuest Web login screen - United States

Text:
1376001; CQ; ClearQuest; CQ Web; Maintenance Tool; connection; repository; dbset; db set; login; list; missing; add; create; service; request manager; registry server TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 This technote explains how to resolve a problem with IBM Rational ClearQuest Web Java, where a newly added repository connection does not appear in the login screen. 

SYMPTOM
You create a new schema repository and database, or make a connection to an existing one, on the ClearQuest Web server. The server processes should recycle the list of available connections every 10 minutes. However, after time, you still do not see the repository in the list on the ClearQuest Web login screen.

RESOLVING THE PROBLEM
These steps might help in resolving this issue. 

 * Restart the Web services on the machine to force a refresh. Specifically, these services control the database connections, depending on product version.  * 2003.06.13 through 2003.06.16: Rational ClearQuest Request Manager 
    * 7.0.x: IBM Rational ClearQuest Registry Server
   
   

 * Check this registry key: HKEY_USERS\.DEFAULT\Software\Rational Software\ClearQuest\<version>\Core\Databases 
   
   ... where version is either 2003.06.00 or 7.0.0. See if there is a key for the newly added databases. If not, login as a Windows administrator to remove and re-add the repository in the Maintenance Tool of the Web server. 
   
    
   
   
 * Check the previously mentioned ClearQuest Web services to see if they are running as Local System. If so, try changing it to run as a domain or computer user. Then login to the Web server as that same user, and add your connections to the Maintenance Tool.
   






Cross Reference information Segment Product Component Platform Version Edition Software Development Rational ClearQuest Maintenance tool

---

[S2] (swg21416533.txt, CAUSE)
Title: IBM ClearQuest Web 7.1.x client shows an empty database repository list at login - United States

Text:
1416533; CQ; CQWEB; ClearQuest Web; CQ Web; login; repository; connection; database; list; empty; com.ibm.websphere.management.exception.ConnectorException; ADMC0016E; The system cannot create a SOAP connector to connect to host localhost at port 12880 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When starting the IBM Rational ClearQuest Web 7.1 client, the login page shows an empty database repository list. No databases are available to be selected. 

CAUSE
 

There are multiple possible causes:


 1. No connections have been defined on ClearQuest Web server.
    
 2. ClearQuest Web is not configured correctly.
    
 3. There is corruption with the cookies and cache stored by the browser.

DIAGNOSING THE PROBLEM
 

 

 * Start the ClearQuest client on the ClearQuest Web server. Verify whether you can connect to the intended database.
   
 * Check the SystemErr.log file and see whether this error exists:
   com.ibm.websphere.management.exception.ConnectorException: ADMC0016E: The system cannot create a SOAP connector to connect to host localhost at port 12880.
   
 * Clear the cookies and cache (temporary internet files) for the browser to force a re-download of the files.


RESOLVING THE PROBLEM
 

 * If the connection is not working with the client on the ClearQuest Web server, use ClearQuest Maintenance Tool on Windows to define a valid connection or use cqreg command on Unix to do so.


 * Resolving this problem on custom CM Server configurations
   
   If you use Change Management Server (CM Server) on an stand-alone WebSphere Application Server [https://publib.boulder.ibm.com/infocenter/cchelp/v7r1m0/topic/com.ibm.rational.clearcase.cc_admin.doc/topics/cm_server/c_cmsvr_use_w_full_was.htm] or change the default port of CM Server [https://publib.boulder.ibm.com/infocenter/cqhelp/v7r1m0/topic/com.ibm.rational.clearquest.webadmin.doc/topics/cm_server/t_change_def_cmserver_servlet_engine_ports.htm], check the parameters TEAM_SERVER_URL and TEAM_SERVER_SOAP_PORT in the CqServerConn.properties file. These values must be the same as the WC_defaulthost and SOAP_CONNECTOR_ADDRESS settings on the WebSphere Application Server.
   
   You can check the port numbers in WebSphere Application Server Administration Console by going to Application servers > server1 > Ports. 
   
   The location for the CqServerConn.properties file is:
   
   7.1.0.x:
   <install directory>\RationalSDLC\common\CM\profiles\cmprofile\installedApps\<Server Name>CMProfileNode01Cell\RationalClearQuestWeb.ear\CQWebModule.war\WEB-INF\classes 
   
   7.1.1.x:
   <install directory>\RationalSDLC\common\CM\profiles\cmprofile\installedApps\dfltCell\RationalClearQuestWeb.ear\CQWebModule.war\WEB-INF\classes 
   
   7.1.2.x:
   <install directory>\RationalSDLC\common\CM\profiles\cmprofile\installedApps\dfltCell\TeamEAR.ear\cqweb.war\WEB-INF\classes 
   
   Where <install directory> is by default C:\Program Files\IBM on Windows and /opt/ibm on Unix.






Cross Reference information Segment Product Component Platform Version Edition Software Development Rational ClearQuest CM Server

---

[S3] (swg21146640.txt, ANSWER)
Title: IBM Connecting to a new schema repository from ClearQuest UNIX - United States

Text:
1146640; CQ; ClearQuest; cqreg; new; schema repository; connection; db set; dbset; add; connect; schema repo; cq_reg; unix; solaris; linux; hp-ux; aix TECHNOTE (FAQ)

QUESTION
How can you create a new connection to a database set in IBM Rational ClearQuest for UNIX or Linux based platforms?

ANSWER
You can set up a new connection to a ClearQuest schema repository with any of these methods: 

 1. ClearQuest 7.x uses the Eclipse RCP Client, which allows for the creation and managing of database connections with a GUI interface. Access this through the File > Database > Manage Connection menu option. 
 2. In ClearQuest 2003 versions, with the ClearQuest UNIX client login window you will see a box in the right hand side with an ellipse "..." on it. When you click on that, you will see a menu with "Add Dbset" on it. You can proceed from there giving the vendor connection details. 
 3. You can use the command line utility cqreg add_dbset. You can find more information and examples of this command in technote 1320850 [http://www.ibm.com/support/docview.wss?uid=swg21320850].

---

[S4] (swg21272838.txt, CAUSE)
Title: IBM Schema repository drop-down list box is blank on CQ Web login page - United States

Text:
CQ; Schema repository; drop-down; list box; blank; CQWeb; login; page; 1272838 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 This technote explains how to resolve an issue that might occur when using the IBM® Rational® ClearQuest® Web with Microsoft® SQL Server. 



SYMPTOM
The schema repo drop down box is empty when using the ClearQuest Web Client. An error message could also occur: 

 * 
 * Unable to login to SQL Server database using the following connection information ... 
   General network error. Check your network documentation.
   ConnectOpen(PreLoginHandshake())


Some ClearQuest clients can connect to a SQL Server back-end database, but others can not. 
CAUSE
This error can occur if the SQL Server database is using a different port from the default port 1433.


RESOLVING THE PROBLEM
This issue can be resolved by updating the connection and/or connection string in the ClearQuest Maintenance Tool. Explicitly specifying the port number in the connection string can resolve this problem. 

See the SQL Server connection information [http://publib.boulder.ibm.com/infocenter/cqhelp/v7r0m1/topic/com.ibm.rational.clearquest.install_upgrade.doc/upgrade/r_before_after_sql_server.htm?resultof=%22%70%6f%72%74%22%20] topic in the ClearQuest Information Center for details on configuring ClearQuest connections to Microsoft SQL Server

---

[S5] (swg21320850.txt, ANSWER)
Title: IBM Managing connections with the cqreg command line utility - United States

Text:
1320850; CQ; ClearQuest; cqreg; unix; solaris; hp-ux; aix; linux; connection; db set; dbset; command line; Command Line Tools; add_dbset; drop_dbset; show; initialize; registry; cqdb_registry TECHNOTE (FAQ)

QUESTION
 How can you manage connections using command line when using IBM Rational ClearQuest on Linux or UNIX based platforms? 

ANSWER
Database connections can be managed with the command line utility cqreg, which is stored in the <INSTALLDIR>ClearQuest/bin directory. The command has the following structure: 

 * 
 * 
 * Usage: cqreg [initialize | register | unregister | refresh | show | add_dbset | drop_dbset] <options>
   Options include: [-help] [-effort_only] [-force] [-verbose] [-errors] [-home <cq_home>] [-version <cq_version>] [-cq_databases <cq_databases>] 
 * 


You only need to run these commands on a system-level basis. It does not need to be run per operating system user basis. Type " man cqreg" at the UNIX command prompt to access the on-line help for the cqreg command. Database parameters such as -d must be provided. Here are some more common uses of the cqreg utility:  * cqreg show: View all connections. 
 * cqreg initialize: Creates necessary file structures. There should be the following directory structure for ClearQuest UNIX installations: 
   
   /opt/rational/clearquest/.Databases
   /opt/rational/clearquest/CQDB_rgys/cqdb_registry/
   
   
   If you cannot find .Databases, you may have to create it manually. Create a file called .Databases with the one line below and then rerun initialize:
   
   /opt/rational/clearquest/CQDB_rgys/cqdb_registry/
   
   
   All connections will be updated in the file with the connection names following this structure: 
   
   /opt/rational/clearquest/CQDB_rgys/cqdb_registry/<version>/ <connection name>.
   
   
   

 * cqreg drop_dbset: Drops a dbset (connection). If you need to update connections, you drop and add the dbset. 

 * 
 * 
 * 
   cqreg drop_dbset -dbset <dbset>
   

 * 
 * 
 * 
   dropping dbset "7.0.0"
 * 
 * default database path is not set
 * 
 * default version is 7.0.0 
 * 
 * opendir failed to open 7.0.0 
 * 
 * no such file or directory. 
 * 
 * cqreg has finished with errors
   

 * 

 * cqreg add_dbset: 

 * 
 * 
 * 
 * 
 * 
 * 
   cqreg add_dbset -v ORACLE -s serverHost -d serverSID -u OracleUser -p OraclePass -dbset DesiredConnectionName -co "LOB_TYPE=CLOB"
   
 * 
 * 
 * 
 * 
 * 
   cqreg add_dbset -v SQL_SERVER -s serverHost -d databaseName -u sqlServerUser -p sqlServerPass -dbset DesiredConnectionName -co ""
   
 * 
 * 
 * 
 * 
 * 
   cqreg add_dbset -v DB2 -s serverHost -d databaseName -u DB2ServerUser -p DB2ServerPass -dbset DesiredConnectionName -co ""
   
 * 
 * 
 * 
 * 
 * 
   10:27:25 --- Default DB path is
 * 
 * /opt/rational/clearquest/CQDB_rgys/cqdb_registry/
 * 
 * 10:27:25 --- Default version is 2003.06.00
 * 
 * 10:27:25 --- Add database set 2003.06.00
 * 
 * 10:27:35 --- Master db registry needs to be created
 * 
 * 10:27:35 +++ Master db registry was created successfully
 * 
 * 10:27:35 --- Db registry SAMPL needs to be created
 * 
 * 10:27:35 +++ Db registry SAMPL was created successfully
 * 
 * 10:27:35 --- Db registry TestDB needs to be created
 * 
 * 10:27:35 +++ Db registry TestDB was created successfully
 * 
 * 10:27:35 +++ Database set 2003.06.00 successfully added
 * 
 * 10:27:35 ::: [cqreg has finished]
   


About the default database path: 
When ClearQuest tries to connect to a database, it will first look if the CQ_DATABASES variable has been set, and if set, it will use this variable to determine where the database is registered. With the setenv command, you can set a user or system variable. (This is under the cshell. If using bash, use the env command and then export the env variable with the export command.) If the default database path has not been set, you can set it by entering the variable CQ_DATABASES. This should point to:  * 
 * 
   /opt/rational/clearquest/CQDB_rgys/cqdb_registry/
   



Note: Starting with 7.0, ClearQuest uses the Eclipse RCP Client which allows for the creation and managing of database connections with a GUI interface. Access this through the menu option File > Database > Manage Connection. 

The ClearQuest Information Centers [http://www.ibm.com/support/docview.wss?uid=swg27010159] have additional information about the utility. See the cqreg [http://publib.boulder.ibm.com/infocenter/cqhelp/v7r1m2/index.jsp?topic=%2Fcom.ibm.rational.clearquest.cli.doc%2Ftopics%2Fr_cqreg.htm] topic.

---

[S6] (swg21373108.txt, DIAGNOSING THE PROBLEM)
Title: IBM Resource not found error, when trying to connect to ClearQuest Web - United States

Text:
1373108; CQ; CQ Web; CQWEB; 7.1; connect; login; repository; connection; CRVAP0237E; Resource; cq.dbset:; not found; db set; XalanMessages_1_10.dll; cqcoreutil.dll; cqexcpmsglib.dll; olch2du8.dll; drive; cqrpc cannot be run; Entry point not found; The procedure entry point XalanMessages_1_10_dat could not be located in the dynamic link library XalanMessages_1_10.dll; CRVSV0202E; Unable to start server: null; CRVSV0205E; Unable to start server: cqrpc.exe; RPC server unexpectedly terminated with exit code 128; CRVSV0898E; Unable to obtain an RPC server for a connection after one or more attempts (see previous log entries for possible reasons why). Server is probably too busy and cannot process additional requests at this time; RATLC02488515; PM40005 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 This technote explains how to resolve a Resource error that can occur when trying to connect to IBM Rational ClearQuest Web 7.1.x.

SYMPTOM
When accessing ClearQuest Web, the Repository field does not populate. After trying to connect, you receive the following error: 

 * 
 * CRVAP0237E Resource 'cq.dbset:<connection_name>' : not found.
 * 
 * 



[/support/docview.wss?uid=swg21373108&amp;aid=1] CAUSE
There are several causes of this problem. 

 1. On Microsoft Windows platforms, the program .dll files might not have been copied correctly. This might happen during the installation of ClearQuest server components. 1 
 2. This problem can occur when the database set connection is not properly configured on the server. 2 
 3. On UNIX/Linux and Windows platforms, this problem occurs with an incorrect deployment of the CM Server. 3

DIAGNOSING THE PROBLEM
 

To verify Cause 1, try manually starting the cqrpc.exe process from the command line. It is located in this directory by default: 

 * 
 * <drive>:\Program Files\IBM\RationalSDLC\common\CM\bin



You will receive this error message:  * cqrpc cannot be run. Entry point not found.
   The procedure entry point XalanMessages_1_10_dat could not be located in the dynamic link library XalanMessages_1_10.dll
   


The .dll file might be different than indicated in this example. Make note if what file is referenced here. 

Additionally, you can check the SystemOut.log file under <drive>:\Program Files\IBM\RationalSDLC\common\CM\profiles\cmprofile\logs\server1 for this output:  * 
 * 
 * CRVSV0202E Unable to start server: null: CRVSV0205E Unable to start server: cqrpc.exe: RPC server unexpectedly terminated with exit code 128
 * 
   
   CRVSV0898E Unable to obtain an RPC server for a connection after one or more attempts (see previous log entries for possible reasons why). Server is probably too busy and cannot process additional requests at this time.



Additionally, registering the XalanMessages_1_10.dll throws the following error :  * 
 * 
 * Regsvr32 "<drive>:\Program Files\IBM\RationalSDLC\common\XalanMessages_1_10.dll"
   XalanMessages_1_10.dll was loaded but the DllRegisterServer entry point was not found. The file cannot be registered.
 * 
   
   

To verify Cause 3, check for the following error in the SystemOut.log stack trace: 

NMSV0610I: A NamingException is being thrown from a javax.naming.context implementation. Details follow:context implementation: com.ibm.ws.naming.java.java..../CqRpc: First component in name CqRpc not found. [Root exception is org.omg.CosNaming.NamingContextPackage.NotFound: IDL:...

...Caused by: javax.naming.NameNotFoundException: Context: dfltcell/nodes/dfltNode/servers/server1, name: eis/com/ibm/rational/stp/server/oncrpc/CqRpc: First component in name CqRpc not found 

SystemOut.log is located in the following directory by default: Windows: 
<drive>:\Program Files\IBM\RationalSDLC\common\CM\profiles\cmprofile\logs\server1
UNIX/Linux: 
/opt/rational/common/CM/logs/server1/

---

[S7] (swg21196655.txt, CAUSE)
Title: IBM ClearQuest Server on Linux dumps core - United States

Text:
CQ; ClearQuest; Linux; core; dump; JRE; data direct; rwp; RATLC00737129; RATLC00728499; RATLC00726709 ; novell; suse; red hat; RHEL; sels; REDHAT; JAVA; 1260113; 1196655; hang; hung; crash TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 This technote provides information on a known issue with the Java™ Runtime Environment (JRE) that is shipped as part of the IBM® Rational® ClearQuest® Linux® installation and is known to cause issues with the Data Direct ODBC drivers, which can lead to a core dump when trying to start the request manager. 

SYMPTOM
The JRE shipped with the Rational ClearQuest for the Linux installation is known to cause issues with the Data Direct ODBC drivers. This issue can result in the Request Manager not starting correctly and you seeing a blank screen when you log in. This also can cause a core dump, when you try to start the ClearQuest Request Manager.

CAUSE
The Data Direct ODBC drivers have been reported to have issues with the 1.3.1_02 version of the Java Runtime Environment (JRE) shipped with the ClearQuest 2003.06 patches 7 through 18 for the Linux operating system. This is not an issue on the other supported UNIX® operating systems.

RESOLVING THE PROBLEM
The Release notes for the 2003.06.15 release of ClearQuest state the following instructions for installation of the Sun JRE 1.4.2, which does not have issue with the Data Direct ODBC drivers:


Note: This defect also effects both Redhat and SUSE Linux.



RATLC00728499; ClearQuest Server on Red Hat Linux dumps core when used with Data Direct libraries When using Data Direct libraries with ClearQuest Server on Red Hat Linux, the ClearQuest Server application dumps core.

RATLC00488144; Incorrect JRE shipped with RWP The JRE shipped with the product is missing a core library.

To resolve this issue, an alternative Java Runtime Environment (JRE) must be used in order for ClearQuest Web to function properly. 

Sun JRE 1.4.2 ( which can be obtained at http://java.sun.com/j2se/1.4.2/download.html [http://java.sun.com/j2se/1.4.2/download.html], click the "Download J2SE JRE" link ) should be used in place of the JRE shipped with this version of ClearQuest. 

 1. To obtain and install the Sun JRE:Download Sun JRE 1.4.2 from http://java.sun.com/j2se/1.4.2/download.html [http://java.sun.com/j2se/1.4.2/download.html]. Click on Download J2SE JRE.
    
    
 2. Run the following commands:
    
    /opt/rational/clearquest/cqweb/cqserver_shutdown
    /opt/rational/common/rwp/rhat_x86/bin/rwp_shutdown
    
    
    The ClearQuest Server, when started from the installation process, populates /tmp with many files. It is important to shut down cqserver after installation to avoid running out of disk space.
    
    
 3. Remove all javacore* files from /tmp.
    
    
 4. As root, rename/jre in/opt/rational/common/java/ to/jre.old.
    
    
 5. Create a soft link from your Sun JRE install area to /opt/rational/common/java: 
    ln -s sun_java_install_dir/jre /opt/rational/common/java
    
    
 6. Run the following commands:
    
    /opt/rational/clearquest/cqweb/cqserver_startup
    /opt/rational/common/rwp/rhat_x86/bin/rwp_startup
    






RELATED INFORMATION
#Supported Java for CQ [http://www.ibm.com/support/docview.wss?uid=swg21246317]






Cross Reference information Segment Product Component Platform Version Edition Software Development Rational Common Components Rational Web Platform Linux 2003.06.00

---

[S8] (swg21320206.txt, CAUSE)
Title: IBM ERROR: Default DB path is not set, when adding database set on RHEL 5 - United States

Text:
1320206; ClearQuest; Command Line Tools; CQ; cqreg; add_dbset; initialize; CQ_DATABASES; CQDB_rgys; registry; db set; db_set; Default DB path is not set; Use cqreg initialize first; linux; RHEL; RHEL5 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 This technote explains why the error, "Default DB path is not set", occurs when adding a connection with IBM® Rational® ClearQuest® on RedHat Enterprise Linux® (RHEL) 5. 

SYMPTOM
When running the command cqreg add_dbset, this error occurs:

"Default DB path is not set"
"Default version is 7.0.0"
/opt/rational/clearquest/CQDB_rgys/cqdb_registry/7.0.0 does not exist. Use cqreg initialize first. 

CAUSE
Normally, at the end of a ClearQuest installation on UNIX® based platforms, the cqreg initialize command runs automatically. The command creates the registry structure for database sets. During the installation, the command did not run successfully.

DIAGNOSING THE PROBLEM
Verify that the CQDB_rgys directory exists, as defined in the installation options. The following is the default registry location: 


/opt/rational/clearquest/CQDB_rgys/cqdb_registry/

If not present, then the cqreg initialize command was not successful.


RESOLVING THE PROBLEM
Run cqreg initialize. The add_dbset command will run successfully afterwards. However, should the same error persist, make sure the command is run as the root user. 



Also make sure that the CQ_DATABASES environment variable is set to the desired registry path. If it is not, set the variable accordingly, then run the previously mentioned commands again.
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_15`

### Question
```text
DB2 Non Reclaimable Storage .

We have tablespaces defined under DB2 9.5 that apparently are not able
to reclaim storage back to the OS. 
Is there a conversion available without reloading the tables?
```

### Answer A
```text
**Verified from excerpts:**
- Reclaimable storage is **not available** for tablespaces created in DB2 V9.1/V9.5; tablespaces migrated from V9.1/V9.5 to V9.7 will **not** be upgraded directly to use the reclaimable storage feature [S1].
- To use reclaimable storage, the DMS or automatic storage tablespace must be **created in DB2 V9.7 or later** [S1]. For tablespaces created in an earlier version, you must first **replace the tablespace with a new one created using DB2 V9.7** [S6].
- Even if you convert an existing DMS tablespace to automatic storage in V9.7, this **does not enable reclaimable storage**; the tablespaces still need to be **recreated in V9.7 or later** [S5].
- You can check whether a tablespace is enabled for reclaimable storage with:
  `db2 "SELECT varchar(tbsp_name, 30) as tbsp_name, tbsp_type, RECLAIMABLE_SPACE_ENABLED FROM TABLE(MON_GET_TABLESPACE('',-2))"`
  A value of `1` means enabled, `0` means not enabled [S1][S4].
- For tablespaces that **are** reclaimable-storage enabled, the documented reclaim sequence is:
  `REORG TABLE <table name> LONGLOBDATA` → `ALTER TABLESPACE <tablespace name> LOWER HIGH WATER MARK` → `ALTER TABLESPACE <tablespace name> REDUCE MAX` [S2].

**Conditional guidance / prerequisites:**
- If you upgrade the database to **DB2 V9.7 or later**, you can enable automatic storage on an existing DMS tablespace without reloading, using:
  `ALTER DATABASE ADD STORAGE ON '<path>'` followed by `ALTER TABLESPACE <tbsp> MANAGED BY AUTOMATIC STORAGE` [S5].
  **Prerequisite:** This is only possible after upgrading to V9.7+; it is **not possible** while still on DB2 V9.5 [S5]. This conversion does **not** enable reclaimable storage [S5].
- For reclaimable-storage-enabled tablespaces, the sequence in [S2] is important; include `LONGLOBDATA` in the REORG if the table has LONG and/or LOB data [S2].
- For non-reclaimable DMS tablespaces, `db2dart <dbname> /lhwm /tsi <tablespaceID> /np 0 /rptn <filename>` can be run **offline** to lower the high water mark and suggest actions; it may suggest REORG, or in some cases dropping/recreating objects and repopulating data [S3].
- For MDC tables in V9.7+, check `RECLAIMABLE_SPACE` in `SYSIBMADM.ADMINTABINFO` and use `REORG ... RECLAIM EXTENTS ONLY` to reclaim extents [S7].

**Limitations / unconfirmed applicability:**
- There is **no conversion available without reloading** for reclaimable storage on DB2 V9.5 tablespaces. The excerpts explicitly state that tablespaces created in V9.1/V9.5 must be **recreated in V9.7 or later** to use reclaimable storage [S1][S5][S6], which implies reloading the table data.
- The automatic-storage conversion shown in [S5] is only for V9.7+ and does **not** enable reclaimable storage; it is not a substitute for recreating the tablespace.
- The excerpts do not provide a direct in-place conversion command for reclaimable storage on V9.5 tablespaces; only recreation is documented.
- The `db2dart /lhwm` suggestions in [S3] may require dropping and recreating objects and repopulating data; this is not a guaranteed no-reload path.
```

### Answer B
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

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21438047.txt, DIAGNOSING THE PROBLEM)
Title: IBM SQL1763N error with Reason Code 11 while running "Alter Tablespace" command to reclaim unused storage space against DMS or automatic storage tablespaces. - United States

Text:
SQL1763N; Alter Tablespace; reclaimable storage; DMS; Automatic storage table spaces; MON_GET_TABLESPACE; RECLAIMABLE_SPACE_ENABLED; SMS; DB2 Version 9.7; lower high water mark TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Receiving SQL1763N error with Reason Code 11 while running "Alter Tablespace" command to reclaim unused storage space against DMS or automatic storage tablespaces. 

SYMPTOM
Following reasons apply: 

 * If the DMS or automatic storage tablespaces are not created in DB2 Version 9.7 or later, as the "Reclaimable Storage" is not available in tablespaces created in earlier versions(V9.1/V9.5) of the DB2 product. 
 * Trying to alter a SMS tablespace as this feature is not supported on SMS tablespaces. 


Example testcase on a TEMPSPACE1 SMS tablespace. 

 * 
 * 
 * DB21034E The command was processed as an SQL statement because it was not a valid Command Line Processor command. During SQL processing it returned: SQL1763N Invalid ALTER TABLESPACE statement for table space "TEMPSPACE1" due to reason "11" SQLSTATE=429BC 
 * 
   


DIAGNOSING THE PROBLEM
MON_GET_TABLESPACE table function and RECLAIMABLE_SPACE_ENABLED monitor element can be used to identify whether the tablespace is enabled for reclaimable storage or not. Example: 
db2 "SELECT varchar(tbsp_name, 30) as tbsp_name, tbsp_type, RECLAIMABLE_SPACE_ENABLED FROM TABLE(MON_GET_TABLESPACE('',-2))" 

 

Snippet of the output: 

 

TBSP_NAME TBSP_TYPE RECLAIMABLE_SPACE_ENABLED
----------------- ----------- -------------------------
SYSCATSPACE DMS 1
TEMPSPACE1 SMS 0
USERSPACE1 DMS 1 

If the RECLAIMABLE_SPACE_ENABLED monitor element returns a value of 1, then the tablespace is enabled for reclaimable storage. Otherwise, it returns a value of 0.



RESOLVING THE PROBLEM
To use the reclaimable storage feature, make sure to create the DMS or automatic storage tablespaces in DB2 Version 9.7 or later. Example testcase on SYSCATSPACE DMS tablespace which has reclaimable storage enabled. 

 

 * 
 * 
 * 
 * 
 * 


Note: 
Tablespaces migrated from DB2 V9.1/V9.5 to V9.7 won't get upgraded directly to use the reclaimable storage feature. RELATED INFORMATION
 Reclaimable storage [http://publib.boulder.ibm.com/infocenter/db2luw/v9r7/index.jsp?topic=/com.ibm.db2.luw.admin.dbobj.doc/doc/c0055392.html]

---

[S2] (swg21993613.txt, ANSWER)
Title: IBM STEPS TO RECLAIM ALL AVAILABLE SPACE FROM A RECLAIMABLE STORAGE DMS AUTOMATIC STORAGE TABLESPACE - United States

Text:
alter; tablespace; reclaim; reduce; max; reorg; reclaimable; storage; DMS TECHNOTE (FAQ)

QUESTION
 How to reclaim all available space from a reclaimable storage DMS automatic storage tablespace? 

ANSWER
1) First make sure you are dealing with reclaimable storage. Execute the following to list out which tablespaces have reclaimable storage enabled:
db2 "SELECT varchar(tbsp_name, 30) as tbsp_name, tbsp_type, RECLAIMABLE_SPACE_ENABLED FROM TABLE(MON_GET_TABLESPACE('',-2))"

2) For all tablespaces with reclaimable storage enabled, run the following to reclaim as much space as you can for the table and tablespace(s) in question:

db2 -v "CONNECT TO <database_name>"
db2 -v "REORG TABLE <table name> LONGLOBDATA"
db2 -v "ALTER TABLESPACE <tablespace name> LOWER HIGH WATER MARK"
db2 -v "ALTER TABLESPACE <tablespace name> REDUCE MAX"

The sequence of these steps is important. Adding "LONGLOBDATA" to your REORG command is also important if you have LONG and/or LOB data.

Once these steps are completed successfully, make sure to allow some time for DB2 to release the space back to disk. You will notice DB2 releases space back to itself right away (via "db2pd -d <database name> -tablespace" command). DB2 however needs some time to give the space back to disk.

RELATED INFORMATION
 REORG INDEXES/TABLE command [http://www.ibm.com/support/knowledgecenter/SSEPGG_11.1.0/com.ibm.db2.luw.admin.cmd.doc/doc/r0001966.html]
ALTER TABLESPACE statement [http://www.ibm.com/support/knowledgecenter/SSEPGG_11.1.0/com.ibm.db2.luw.sql.ref.doc/doc/r0000890.html]
db2pd [http://www.ibm.com/support/knowledgecenter/SSEPGG_11.1.0/com.ibm.db2.luw.admin.cmd.doc/doc/r0011729.html]

---

[S3] (swg21497792.txt, ANSWER)
Title: IBM DBPurge may not reclaim DB Space for tables in a DMS tablespace - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 How to reclaim DB space for tables in DMS tablespace after running DBPurge utility 

ANSWER
The DBPurge utility provided with ITIM 4.6, 5.0, and 5.1 is used to remove transaction records from the ITIM database which completed before a specified date. Keeping the IBM® Tivoli® Identity Manager Server database a manageable size is a good maintenance practice.
If you use DBPurge utility to delete or remove transactions, or do this task manually and are dealing with DMS tablespaces, then there are some manual maintenance tasks involved in reclaiming the free space, after DBPurge has been used. It may be necessary to take other actions to reclaim the space by lowering the High Watermark. 

To determine if you are using SMS or DMS tablespaces you can use the 'db2 list tablespaces' command. 

Example: 
db2 list tablespaces

Tablespaces for Current Database

Tablespace ID = 0
Name = SYSCATSPACE
Type = Database managed space
Contents = All permanent data. Regular table space.
State = 0x0000
Detailed explanation:
Normal
...

To determine which tables exist in which tablespace, you can query the syscat.tables system catalog table for the 'tbspaceid' associated to each table.

For example, to determin which tablespace the "TAB1" table is in you could run:

$ db2 "select TABLEID, TBSPACEID, substr (TBSPACE,1,15), substr (TABNAME,1,15), substr (TABSCHEMA,1,15) from syscat.tables where TABNAME='TAB1'"

TABLEID TBSPACEID 3 4 5
------- --------- ------- ----- -------
4 4 TBS8K TAB1 DB2WLM

1 record(s) selected.

Once this has been confirmed, you can use the db2dart tool, to help you lower the high water mark, to reclaim as much space as possible. 

You can run the following command when the database is offline: 

db2dart <dbname> /lhwm /tsi <tablespaceID> /np 0 /rptn <filename> 

This above command will indicate that you want to lower the high water mark as much as possible, with the "/np 0" option. The /lhwm option will offer suggestions on what to do to reclaim free space. 

Often, it suggests that you run REORG on the tables, but sometimes it may also ask you to simply drop and recreate some objects within the tablespace. In some cases, if the tablespace has some internal structures in the "free pages" that is effectively holding up the high water mark, the only option to remove it complete would be to drop and recreate the tables, and repopulate the data. The suggestions on how to lower the high water mark can be found in the output file, specified by <filename> in the above db2dart command.

Note that you may need to do this for multiple tablespaces, depending on what is returned from the query. You should probably prioritize (i.e. do this for tablespaces that have the most free space to be reclaimed). 

Most importantly, you should run these db2dart commands while the database is offline. Also note that the /lhwm suggestions may ask you to perform tasks (e.g. offline reorg) that require you to schedule outage or maintenance windows, so please plan accordingly.

---

[S4] (swg21686958.txt, ANSWER)
Title: IBM How do I know if a tablespace is enabled for reclaimable storage or not ? - United States

Text:
reclaimable storage; mon_get_tablespace TECHNOTE (FAQ)

QUESTION
 How do I know if a tablespace is enabled for reclaimable storage or not ? 

ANSWER
To know if a tablespace is enabled for reclaimable storage or not, connect to the database and run:
db2 "select substr(TBSP_NAME,1,20) TBSP_NAME,RECLAIMABLE_SPACE_ENABLED from table(mon_get_tablespace('',-1))" 

A value of 1 indicates that the tablespace is enabled for reclaimable storage and a value of 0 indicates that the tablespace is not enabled for reclaimable storage. 

Eg:

$ db2 connect to sample

Database Connection Information

Database server = DB2/LINUXX8664 10.1.4
SQL authorization ID = DB2INST1
Local database alias = SAMPLE

$ db2 "select substr(TBSP_NAME,1,20) TBSP_NAME,RECLAIMABLE_SPACE_ENABLED from table(mon_get_tablespace('',-1))"

TBSP_NAME RECLAIMABLE_SPACE_ENABLED
-------------------- -------------------------
SYSCATSPACE 1
TEMPSPACE1 0
USERSPACE1 1
IBMDB2SAMPLEREL 1
IBMDB2SAMPLEXML 1
SYSTOOLSPACE 1

6 record(s) selected.




RELATED INFORMATION
 Reclaimable storage [http://www-01.ibm.com/support/knowledgecenter/SSEPGG_9.7.0/com.ibm.db2.luw.admin.dbobj.doc/doc/c0055392.html?lang=en]
MON_GET_TABLESPACE table function [http://www-01.ibm.com/support/knowledgecenter/SSEPGG_9.7.0/com.ibm.db2.luw.sql.rtn.doc/doc/r0053943.html?cp=SSEPGG_9.7.0%2F3-6-1-3-9-30&lang=en]

---

[S5] (swg21407883.txt, ANSWER)
Title: IBM How to convert a DB2 LUW database that was not enabled for AUTOMATIC STORAGE tablespaces, so that existing tablespaces can use AUTOMATIC STORAGE - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 Is it possible to convert a database that was not enabled for the "AUTOMATIC STORAGE" feature to use it for existing tablespaces?


ANSWER
It is not possible to convert an existing database to use automatic storage if you are using DB2 V8.2, V9.1 or V9.5. This is documented in the DB2 Version 9.1 Information center entry for Automatic storage restrictions [http://publib.boulder.ibm.com/infocenter/db2luw/v9/index.jsp?topic=/com.ibm.db2.udb.admin.doc/doc/r0024251.htm]. This restriction is also documented in the DB2 Version 9.5 Information Center entry for Automatic storage restrictions [http://publib.boulder.ibm.com/infocenter/db2luw/v9r5/index.jsp?topic=/com.ibm.db2.luw.admin.dbobj.doc/doc/r0024251.html]. 


However, it IS possible to do this in DB2 V9.7 AND it is also possible upgrade a database from a previous version of DB2 V9.7, and then enable existing containers to use AUTOMATIC STORAGE. The following is an example of how this can be done. 

 

Example:
This example is based off a DB2 V9.1 backup image, where the database was NOT enabled for AUTOMATIC STORAGE, and has a normal DMS tablespace, called 'TBSDMS'.

$ db2 list tablespaces (Output Truncated)
Tablespaces for Current Database
Tablespace ID = 3
Name = TBSDMS
Type = Database managed space
Contents = All permanent data Large tablespace
State = 0x0000
Detailed explanation:
Normal 

After taking an offline backup of the DB2 V9.1 database, you can restore it under DB2 V9.7. It may be necessary to use the redirect option to redefine the location for the DMS tablespace containers, as was the case in this example. 


$ db2 -tvf restore.ddl (Output Truncated)

RESTORE DATABASE TEST FROM '/home/db2v91' TAKEN AT 20091014104542 INTO TEST REDIRECT WITHOUT ROLLING FORWARD
...
RESTORE DATABASE TEST CONTINUE
SQL2555I The database was restored and then successfully upgraded to the current DB2 release where you issued the RESTORE DATABASE command.

After connecting to the database, you can see from a db2pd -tablespaces output, that the 'TBSDMS' tablespace is NOT enabled for automatic storage.

$ db2 connect to test

$ db2pd -db test -tablespaces (Output Truncated)
Tablespace Autoresize Statistics:
Address Id AS AR InitSize IncSize IIP MaxSize LastResize
0xA6D494F0 3 No No 0 0 No 0 None 

After the database has been successfully upgraded to DB2 V9.7, you can alter the database to enable it to make use of AUTOMATIC STORAGE.

$ db2 "alter database add storage on '/home/db2v97'"
DB20000I The SQL command completed successfully.

Once you have defined an AUTOMATIC STORAGE path and the database has been enabled to use AUTOMATIC STORAGE, you can alter an existing (DMS) tablespace to use AUTOMATIC STORAGE.

$ db2 "alter tablespace tbsdms MANAGED BY AUTOMATIC STORAGE"
DB20000I The SQL command completed successfully.

You can then verify the change with a new db2pd -tablespaces output:

$ db2pd -db test -tablespaces (Output Truncated)

Tablespace Autoresize Statistics:
Address Id AS AR InitSize IncSize IIP MaxSize LastResize
0xA70A94F0 3 Yes Yes 786432 -1 No None None 

The indictor shows that tablespace 3 is now using automatic storage for the DB2 V9.7 database. 

***NOTE: While the tablespaces are now able to use AUTOMATIC storage, this does not enable them for RECLAIMABLE storage. If you wish to use RECLAIMABLE storage, the tablespaces will need to be recreated in V9.7 or later.

---

[S6] (swg21442682.txt, CAUSE)
Title: IBM How to reclaim space after dropping Indexes or Rows from a DB2 Table? - United States

Text:
reclaim space; reclaim; reorg; drop; drop rows; drop index; reorgchk; dms; dms pages; pages; sms; sms pages TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Why dropping indexes or rows from DMS table spaces does reclaim the correspondent DMS pages?

SYMPTOM
Users may notice that dropping indexes or rows (registers) from DB2 tables that are created under DMS table spaces will not reclaim the correspondent DMS pages after the dropping operation.

CAUSE
After many changes to table data, logically sequential data may be on non-sequential physical data pages so that the database manager must perform additional read operations to access data. Additional read operations are also required if a significant number of rows have been deleted. 

Dropping rows or indexes from tables has different effects depending on which type of table spaces you have created (SMS or DMS). Details on this are described below:

SMS table spaces behavior
When users drop rows or indexes from a table that was created in a System Managed Space (SMS) table space, they will notice that the correspondent pages will be immediately reclaimed at the file system level. This is because the SMS table space's storage model consists of many files (representing table objects) stored in the file system space (directories). The database administrator decides the location of the files, the database manager controls their names, and the file system is responsible for managing them. By controlling the amount of data written to each file, the database manager distributes the data evenly across the table space containers.

As you drop table's rows or indexes from a table in a SMS table space, a file will be actually erased and the pages will be immediately reclaimed at the file system level.

DMS table spaces behavior
On the other hand Database Managed Space (DMS) table spaces' storage model consists of a limited number of devices (raw device, for example) or files managed by the database manager. The database administrator decides which devices and files to use, and manages the space on those devices and files. The table space is essentially an implementation of a special purpose file system designed to best meet the needs of the database manager. 

Considering the container is either a file or a raw device, when you drop rows or indexes from a table in this kind of table space, the correspondent DMS pages within the file/raw device are immediately made available for reuse, but only to the objects that have been created under that DMS table space, not at the file system level. However, you may notice that the "Used Pages" and/or "High Water Mark" for the table space has not lowered. This can be expected if DB2 is unable to free up an entire extent..

If you are running DB2 9.7, the Reclaimable storage feature was added to help you consolidate in-use extents below the high water mark and return unused extents in your table space to the system for reuse.

All nontemporary automatic storage and DMS table spaces created in DB2 Version 9.7 and later provide the capability for consolidating extents below the high water mark. For table spaces created in an earlier version, you must first replace the table space with a new one created using DB2 V9.7.

Using the ALTER TABLESPACE command with the REDUCE option will help with this. Here is what it does:

For non-automatic storage table spaces, specifies that existing containers are to be reduced in size. The size specified is the size by which the existing container is decreased. If the all-containers-clause is specified, all containers in the table space will decrease by this size. If the reduction in size will result in a table space size that is smaller then the current high water mark, an attempt will be made to reduce the high water mark before attempting to reduce the containers. For non-automatic storage table spaces, the REDUCE clause must be followed by a database-container-clause or an all-containers-clause.

For automatic storage table spaces, specifies that the current high water mark is to be reduced, if possible, and that the size of the table space is to be reduced to the new high water mark. For automatic storage table spaces, the REDUCE clause must not be followed by a database-container-clause, an all-containers-clause, or an on-db-partitions-clause.

You can reduce automatic storage table spaces in a number of ways:

Container reduction only
With this option, no extents are moved. The database manager attempts to reduce the size of the containers by first freeing extents for which deletes are pending. (It is possible that some "pending delete" extents cannot be freed for recoverability reasons, so some of these extents may remain.) If the high water mark was among those extents freed, then the high water mark is lowered, otherwise no change to the high water mark takes place. Next, the containers are re-sized such that total amount of space in the table space is equal to or slightly greater than the high water mark. This operation is performed using the ALTER TABLESPACE with the REDUCE clause by itself. 

Lower high water mark only
With this option, the maximum number of extents are moved to lower the high water mark, however, no container resizing operations are performed. This operation is performed using the ALTER TABLESPACE with the LOWER HIGH WATER MARK clause by itself. 

Lower high water mark and reduce containers by a specific amount
With this option, you can specify an absolute amount in kilo-, mega-, or gigabytes by which to reduce the table space. Or you can specify a relative amount to reduce by entering a percentage. Either way, the database manager first attempts to reduce space by the requested amount without moving extents. That is, it attempts to reduce the table space by reducing the container size only, as described in Container reduction only, by freeing delete pending extents, and attempting to lower the high water mark. If this approach does not yield a sufficient reduction, the database manager then begins moving used extents lower in the table space to lower the high water mark. After extent movement has completed, the containers are resized such that total amount of space in the table space is equal to or slightly greater than the high water mark. If the table space cannot be reduced by the requested amount because there are not enough extents that can be moved, the high water mark is lowered as much as possible. This operation is performed using the ALTER TABLESPACE with a REDUCE clause that includes a specified amount by which to reduce the size the table space.

Lower high water mark and reduce containers the maximum amount possible
In this case, the database manager moves as many extents as possible to reduce the size of the table space and its containers. This operation is performed using the ALTER TABLESPACE with the REDUCE MAX clause. 

Please check details on these commands usage by checking the Related URL section of this Technote.

---

[S7] (swg21698347.txt, CAUSE)
Title: IBM Determining the amount of extent space that can be reclaimed from an MDC table. - United States

Text:
MDC extent space; reclaim extents from MDC; RECLAIM EXTENT ONLY option; ADMINTABINFO TECHNOTE (FAQ)

QUESTION
 What is the recommended method to determine the amount of space that can be reclaimed from an MDC using the RECLAIM EXTENT ONLY option of the REORG command? 

CAUSE
Data within MDCs is organized into blocks that are each equal to an extent of pages. When all data is deleted from the blocks they are marked as free but the extents are not immediately returned to the tablespace for reuse. The extents must be reclaimed from the MDC. This is done through the REORG command using the RECLAIM EXTENTS ONLY clause.

ANSWER
For versions 9.7 and above, the ADMINTABINFO administrative view contains a column called RECLAIMABLE_SPACE. To determine the amount of space that can be reclaimed, we only need to query this column for the appropriate MDC.

For example:
Our MDC table is called TESTMDC. 

To check the reclaimable space, we execute:
$ db2 "select RECLAIMABLE_SPACE from SYSIBMADM.ADMINTABINFO where TABNAME= 'TESTMDC'"

We get an output of:

/home/db2inst1
$ db2 "select RECLAIMABLE_SPACE from SYSIBMADM.ADMINTABINFO where TABNAME= 'TESTMDC'"

RECLAIMABLE_SPACE
--------------------
58240

1 record(s) selected.


This tells us that there are 58240 kb of space that can be reclaimed in the REORG operation and returned to the tablespace for use.

Please note that for versions 9.7 and 9.8, this information can be queried similarly from the ADMIN_GET_TAB_INFO_V97 table function; however, this table function was deprecated and may not be available in later releases.

RELATED INFORMATION
 Multidimensional clustering extent management [http://www-01.ibm.com/support/knowledgecenter/SSEPGG_9.7.0/com.ibm.db2.luw.admin.partition.doc/doc/c0054692.html]
Use RECLAIM with REORG to free up space in DB2 (version [http://www.ibm.com/developerworks/data/library/techarticle/dm-1102reclaimdb2reorg/]
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_16`

### Question
```text
ncp_poller failed with Out-of-memory in ITNM 3.9 FP4+IF1. What went wrong?.



ncp_poller is failed with out-fo-memory even if we have ITNM 3.9 FP4+IF1 latest FP

2016-04-11T03:02:09: Fatal: F-RIV-002-014: [31869t] CRivError.cc(386) Out-of-memory - This process has run out of memory or exceeded the operating system memory limit for a 32 bit application - You must take action to reduce the amount of data this application is having to process new handler called

How to resolve this issue?.

```

### Answer A
```text
**Verified from excerpts:**
- The ncp_poller Out-of-memory error is a known issue (APAR IV43870) where the poller buffers poll data in an in-memory queue when it cannot store data to the database (due to database connection problems or when collection rates exceed storage rates). This queue grows until the poller runs out of memory [S1].
- The fix for this APAR is included in ITNM 3.9 Fix Pack 4 and Fix Pack 5. With this fix, the poller offloads poll data to a flat file if it cannot keep up with writing data to the database [S1].
- The available memory for ncp_poller is platform-dependent: Linux & Solaris 4GB per process, zLinux 2GB, AIX 3.25GB, Windows 2GB [S2]. The error "exceeded the operating system memory limit for a 32 bit application" indicates the process hit this limit [S2].
- ncp_poller is a Root Cause Analysis component in ITNM [S5].

**Conditional guidance / prerequisites:**
- If the issue is due to collection rate exceeding storage rate, the local fix is to maintain the database connection and/or reduce the rate of storing poll data [S1]. (Prerequisite: this applies only if the FP4 fix is not effective or the issue persists.)
- To diagnose high memory usage of ncp_poller, collect the following data: audit memory usage (e.g., `ps -p [pid] -o vsz=,cpu= >> /tmp/ps.out` on Unix, or Perfmon Private Bytes on Windows), statistics on the number of monitors configured (using `ncp_oql -domain <domain> -service SnmpPoller "" -query "select * from monitors.current;"` and similar queries for profiling.policy, profiling.icmp, profiling.snmp, profiling.engine), and configuration/log files [S3]. Also, restart the poller with `-messagelevel debug` and `-debug 4`, or use `kill -USR1|2` to increase log/trace levels [S3].
- If the user is on SUSE Linux and has MALLOC_ARENA_MAX set in the ncp_common script, remove the two lines relating to MALLOC_ARENA_MAX from $NCHOME/precision/bin/ncp_common and restart ITNM [S4]. (Prerequisite: only if the user is on SUSE and has MALLOC_ARENA_MAX set, and the issue is related to ITNM startup failure.)

**Limitations / unconfirmed applicability:**
- The user reports ITNM 3.9 FP4+IF1, which includes the fix for APAR IV43870 [S1]. The excerpts do not explain why the OOM still occurs despite the fix being applied. The known cause in [S1] may not be the cause in the user's case, or the fix may not be sufficient for the user's specific load/database conditions.
- [S4] is about ITNM failing to start on SUSE Linux after applying IF1, not about ncp_poller OOM. It is not directly applicable to the user's OOM symptom unless the user is on SUSE and has MALLOC_ARENA_MAX set, which is unconfirmed.
- The excerpts do not provide a specific resolution for ncp_poller OOM when the FP4 fix is already applied. The only guidance is to collect diagnostic data [S3] and possibly maintain db connection/reduce storage rate [S1], but the effectiveness for the user's case is unconfirmed.
```

### Answer B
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

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg1IV43870.txt, Overview)
Title: IBM IV43870: NCP_POLLER STOPS POLLING AND LOGS OUT-OF-MEMORY WHEN COLLECTION RATE EXCEEDS STORAGE RATE - United States

Text:
  FIXES ARE AVAILABLE
IBM Tivoli Network Manager IP 3.9.0 Fix Pack 4, 3.9.0-TIV-ITNMIP-FP0004 [http://www-01.ibm.com/support/docview.wss?uid=swg24034724]
IBM Tivoli Network Manager IP Edition 3.9.0 Fix Pack 5, 3.9.0-TIV-ITNMIP-FP0005 [http://www-01.ibm.com/support/docview.wss?uid=swg24037809]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Env:  ITNM 3.9 FP3
   
   ncp_poller stops polling and logs Out-of-memory when collection
   rate exceeds storage rate
   The poller buffers data in memory when it is unable to store
   due to database connection or collection rates exceed storage
   rates.  The buffer increases until memory is exhausted.
   
   
    
   
   

LOCAL FIX
 *  Maintain db connection and/or reduce rate of storing of poll
   data
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * users of ITNM that collect Snmp poll data and store it to a  *
   * database                                                     *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * during prolong database outages, or excessive polling load,  *
   * the Poller would continue to collect poll data and store in  *
   * an in memory queue.  This queue would continue to grow until *
   * poller ran out of memory.                                    *
   ****************************************************************
   * RECOMMENDATION:                                              *
   * | fix pack | 3.9.0-ITNMIP-FP0004                             *
   ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  With this fix the poller will off load poll data to a flat file
   if it is unable keep up with writing the data to a database
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV43870
   
   
 * REPORTED COMPONENT NAME
   TIV NETWK MGR I
   
   
 * REPORTED COMPONENT ID
   5724S4500
   
   
 * REPORTED RELEASE
   390
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2013-06-06
   
   
 * CLOSED DATE
   2014-01-16
   
   
 * LAST MODIFIED DATE
   2014-01-16
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   TIV NETWK MGR I
   
   
 * FIXED COMPONENT ID
   5724S4500
   
   

APPLICABLE COMPONENT LEVELS
 * R390 PSN
   UP
   
   
 * R390 PSY
   UP
   
   
 * R401 PSN
   UP
   
   
 * R401 PSY
   UP
   
   
 * R410 PSN
   UP
   
   
 * R410 PSY
   UP

---

[S2] (swg21643325.txt, ANSWER)
Title: IBM Available memory for backend ITNM processes - United States

Text:
ncp process memory TECHNOTE (FAQ)

QUESTION
 What is the available memory for ITNM core processes (e.g. ncp_disco, ncp_poller etc) on each platform? 

ANSWER
The available memory for ITNM Core processes varies based on the operating system: 

1) On Linux & Solaris - its 4gb per process (gb=Gigabyte) 

2) On zLinux - 2gb (as zLinux is 31bit Operating System) 

3) On AIX - 3.25gb (the OS reserves some of the pointer memory range) 

3) Windows 32/64bit - 2gb

---

[S3] (swg21647331.txt, DIAGNOSING THE PROBLEM)
Title: IBM High memory ncp_poller usage what to collect. - United States

Text:
MustGatherDocument; diagnostics; pd-psi TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Diagnostic data to categorize memory usage of the Poller process. 

SYMPTOM
Poller is using memory at a rate that is a cause for concern.


DIAGNOSING THE PROBLEM
This document lists information required by Support in order to assist in diagnosing problems related to memory usage by the Network Manager Poller process (ncp_poller). 

These are the questions that Support will attempt to assess;


 * What are the characteristics of the memory increase? 
 * What is the current load on the Poller? 
 * Is there any unexpected behaviour with regards to memory usage?


In order to answer those question this is the data Support will initially require; 
 * Audit memory usage of the Poller process. 
 * Statistics on the number of monitors configured. 
 * Configuration and log files.



Audit memory usage of the Poller process. 

On Unix one method is to write a shell script that periodically records the memory usage, for example; 

while true; do ps -p [pid] -o vsz=,cpu= >> /tmp/ps.out; sleep 300; done 

Replace [pid] with the process ID of the ncp_poller process. 

In the above, the size of the poller in virtual memory and the cpu is appended to a file called /tmp/ps.out every 5 minutes. 
No header information is written so it is easy to graph the results. 

On Windows, use the Perfmon tool to record Private Bytes for the ncp_poller process. 

Screen shots on creating a new Data collector set for Private Bytes used by the ncp_poller process in Windows Perfmon.exe 
[/support/docview.wss?uid=swg21647331&aid=1] [/support/docview.wss?uid=swg21647331&aid=1] [/support/docview.wss?uid=swg21647331&aid=2] [/support/docview.wss?uid=swg21647331&aid=2] 

The most valuable data to capture is that represents the nature of the problem. 
If the problem is a gradual or rapid increase, then we need a representative sample of that memory increase. The more data you can collect the more representative it will be. Hours or days of data are more useful than seconds or minutes. 

If the problem is spiking or persistently high memory usage then try to capture periods that demonstrate this behaviour. 

Even more valuable is capturing this data from the start up of the poller process so we can see how memory behaves from initialization onwards. 


Is there any unexpected behaviour with regards to memory usage? 

Ideally, restart the Poller with -messagelevel debug and -debug 4. You can edit the CtrlServices.<domain>.cfg file and alter the command line properties for the ncp_poller process if you plan to restart, but bear in mind that this change must be reverted once the data is collected and the poller restarted. 

If you cannot restart the Poller, use the kill -USR1|2 method to increase poller log and trace to '4' and 'debug' respectively. See Related Information on how to use the kill signals. 

Ensure that the memory usage and debug poll data are captured in parallel so that the data can be used for comparison. Avoid sending log files from one session and memory usage information from a different session. 


Statistics on the number of monitors configured. 
To assist Support in assessing the load the Poller is under, please capture the following output 

ncp_oql -domain <domain> -service SnmpPoller "" -query "select * from monitors.current;" 
Note that the result set from this command is likely to be large so please redirect it to a file. 

ncp_oql -domain <domain> -service SnmpPoller -query "select * from profiling.policy;" 
ncp_oql -domain <domain> -service SnmpPoller -query "select * from profiling.icmp;" 
ncp_oql -domain <domain> -service SnmpPoller -query "select * from profiling.snmp;" 
ncp_oql -domain <domain> -service SnmpPoller -query "select * from profiling.engine;" 

Replace <domain> with your ITNM domain name in each case of the above. 

Once you have the memory audit, the oql data, the logs and trace files, please compress them along with the following: 

$NCHOME/var/precision/Store.Cache.kernel.activeModel.<domain> 
$NCHOME/var/precision/MonitorPolicies.<domain>.xml 
$NCHOME/etc/precision/* 

The above can be used to attempt to replicate the memory usage. 

Send the entire archive, compressed, to IBM. See the Related Information section on how to send data to IBM. 
RELATED INFORMATION
 Increasing Polller debug level without restart [http://publib.boulder.ibm.com/infocenter/tivihelp/v8r1/topic/com.ibm.networkmanagerip.doc_3.9/itnm/ip/wip/admin/task/nmip_adm_chngloglevrunpr.html]
Submitting information to Support [http://www-01.ibm.com/support/docview.wss?uid=swg21153852]

---

[S4] (swg1IV75424.txt, Overview)
Title: IBM IV75424: MALLOC_ARENA_MAX SHOULD NOT BE SET ON SUSE LINUX SYSTEMS. ITNM MAY FAIL TO START. - United States

Text:
  DIRECT LINKS TO FIXES
4.1.1-TIV-ITNMIP-Linux-FP0002 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Network+Manager+IP+Edition&fixids=4.1.1-TIV-ITNMIP-Linux-FP0002&source=SAR]
4.1.1_README_NLS_FP0002 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Network+Manager+IP+Edition&fixids=4.1.1_README_NLS_FP0002&source=SAR]
4.1.1_README_FP0002 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Network+Manager+IP+Edition&fixids=4.1.1_README_FP0002&source=SAR]
3.9.0-TIV-ITNMIP-Solaris-FP0005 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Network+Manager+IP+Edition&fixids=3.9.0-TIV-ITNMIP-Solaris-FP0005&source=SAR]
3.9.0_INSTALL_NLS_FP0005 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Network+Manager+IP+Edition&fixids=3.9.0_INSTALL_NLS_FP0005&source=SAR]
3.9.0_INSTALL_FP0005 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Network+Manager+IP+Edition&fixids=3.9.0_INSTALL_FP0005&source=SAR]
3.9.0-TIV-ITNMIP-Windows-FP0005 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Network+Manager+IP+Edition&fixids=3.9.0-TIV-ITNMIP-Windows-FP0005&source=SAR]
3.9.0-TIV-ITNMIP-zLinux-FP0005 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Network+Manager+IP+Edition&fixids=3.9.0-TIV-ITNMIP-zLinux-FP0005&source=SAR]
3.9.0-TIV-ITNMIP-Linux-FP0005 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Network+Manager+IP+Edition&fixids=3.9.0-TIV-ITNMIP-Linux-FP0005&source=SAR]
3.9.0-TIV-ITNMIP-AIX-FP0005 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Network+Manager+IP+Edition&fixids=3.9.0-TIV-ITNMIP-AIX-FP0005&source=SAR]
IBM Tivoli Network Manager IP Edition 3.9.0 Fix Pack 5, 3.9.0-TIV-ITNMIP-FP0005 [http://www-01.ibm.com/support/docview.wss?uid=swg24037809]
IBM Tivoli Network Manager IP Edition 4.1.1 Fix Pack 2, 4.1.1-TIV-ITNMIP-FP0002 [http://www-01.ibm.com/support/docview.wss?uid=swg24041066]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.

ERROR DESCRIPTION
 *  3.9 fp4+if1
   
   After applying
   3.9.0.4-TIV-ITNMIP-IF0001-CORE.Linux.V39.116.tar
   on a certain SUSE 10 SP4 machine we noticed that ITNM would no
   longer start.
   It would time out when requesting the status of the processes
   with the following error:
   
   Network Manager:
   
     Domain:  SOME_DOMAIN
   
         ncp_ctrl               RUNNING  PID=26512 SOME_DOMAIN
   
   GenericRPC::OnTimeOut() - Request Timed Out - reply subject was
   INBOX/ncp_perl_27803_SOME_DOMAIN1
   
         Request to ncp_ctrl timed out
   
   The problem was a change that was made to the ncp_common script
   which included the following changes
   
   # Ticket 28803 - On Redhat 6 malloc uses lots of virtual memory
   MALLOC_ARENA_MAX=1
   export MALLOC_ARENA_MAX

LOCAL FIX
 *  Stop all processes and make sure they are all stopped.
   
   Edit the ncp_common script under
   $NCHOME/precision/bin
   and remove the two lines relating to MALLOC_ARENA_MAX
   
   Restart ITNM

---

[S5] (swg21627511.txt, DIAGNOSING THE PROBLEM)
Title: IBM MustGather Core components - United States

Text:
diagnostic; data; capture TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Diagnostic data to supply with a Service Request for any ITNM Core component. 

SYMPTOM
If you have a problem or question relating to any ITNM Core components, please review this advice on what information to supply when you raise a Service Request.


DIAGNOSING THE PROBLEM
Here is a description of Core components for IBM Tivoli Network Manager (ITNM). They are located under $NCHOME and generally starting with ncp_ 

 * Discovery: process names, ncp_disco, ncp_agent, ncp_d_helpserv, ncp_dh*, ncp_df*, stitcher files (*.stch), agent files (*.agnt) 
 * Model: process names, ncp_model, ncp_store, ncp_class, Active Object Class files (*.aoc) 
 * Root Cause Analysis: process names, ncp_poller, ncp_g_event (3.9) ncp_ncogate (3.8), nco_p_ncpmonitor, Gateway stitcher files (*.stch ITNM 3.9), ncp_f_amos (ITNM 3.8) 
 * Miscellaneous: process names, ncp_ctrl, ncp_config, ncp_trapmux, ncp_crypt, ncp_mib, ncp_oql, ncp_perl, scripts (*.pl, *.sh), ncp_virtualdomain


If your problem relates to none of the above, please click on the link for "Read First: MustGather for ITNM" in the Related Information section below to determine which ITNM components are relevant to your issue. 
RESOLVING THE PROBLEM
Information to Supply 

When opening a Service Request or contacting Support for the first time, it is important that you provide a full and detailed explanation of the problem and the components affected. 

IBM recommends you use the The IBM Support Assistant (ISA) for ITNM for collecting required information, see the related information section below for links to the ISA home page.

Alternatively, run the First Fault Data Capture (FFDC) script to capture relevant information. See the Related Information section below for links to the use of the FFDC scripts.

Advice on how to collect the information by hand follows the list in the section titled Manually collecting data

Whether using the ISA, FFDC scripts or manually collecting data please always include the following general information. 

1) Details of the environment 

 * Production or test/development 
 * New deployment or existing system, i.e. has the system just been deployed and not fully operational or has it been in place for some time? 
 * New or long standing issue, has the problem just started happening or has it always been a problem since deployment. If it has just started happening were any changes made recently to the system? 
 * Single server or distributed? Please describe the placement of the components of the product across devices and networks. Are there firewalls in between the servers?


2) Version details  * Full version details of the operating system(s) involved. 
 * Full details of the IBM software versions and any third party software involved. This aids us in looking for known issues.


3) Full description of the problem/issue or questions including  * Any steps required to replicate the problem. 
 * All diagnostic work carried out to date. 
 * Any debug data collected such as trace or debug log files. 
 * All configuration data. 



Manually collecting data 
NCHOME conventionally refers to the installation directory for IBM/Netcool. The default path on 
UNIX is /opt/IBM/tivoli/netcool 
and on 
Windows is C:\IBM\tivoli\netcool. 


Operating System version  * AIX: oslevel or lslpp -h bos.rte 
 * Solaris: uname -a 
 * Linux: cat /etc/release 
 * Windows: winver


ITNM version and build  * Change to the installation directory for ITNM and source the environment:

cd NCHOME 
source env.sh (Unix) 
or in Windows cmd run env.bat 
Retrieve the build version for ITNM: 
ncp_ctrl -version 
See Also: listIU.sh in the Related Information section below. 

Log files 
$NCHOME/log/precision 
For advice on increase debug and trace logging see "Core component log file management" in the Related Information section below. 

Configuration files 
NCHOME/etc/precision 
NCHOME/precision/disco 
NCHOME/precision/eventGateway (version 3.9) 
NCHOME/precision/amos (version 3.8) 
NCHOME/precision/aoc 

Binary cache files 
NCHOME/var/precision 

Core dump files; these are generated when a process exits unexpectedly. ITNM stores these in a central location unless system variable override that default behaviour. 

NCHOME/precision/PD/core 

If your issue is related to the unexpected exit of a process and core dump files, please search the Knowledge base for "Network Manager" MustGather core file. 

Make a compressed zip or tar archive of the above. Click on the link in the Related Information section below for "Submitting Information to Support" for instructions on how to supply the archive to us. Ensure that your description of the versions and problem are also submitted. RELATED INFORMATION
 listIU.sh [http://www.ibm.com/support/docview.wss?uid=swg21503824]
IBM Support Assistant [http://publib.boulder.ibm.com/infocenter/tivihelp/v8r1/topic/com.ibm.networkmanagerip.doc_3.9/itnm/ip/wip/install/concept/nmip_ins_ibmsupportassistant.html]
FFDC 3.9 [http://publib.boulder.ibm.com/infocenter/tivihelp/v8r1/topic/com.ibm.networkmanagerip.doc_3.9/itnm/ip/wip/admin/reference/nmee_adm_ffdcscript.html]
FFDC 3.8 [http://publib.boulder.ibm.com/infocenter/tivihelp/v8r1/topic/com.ibm.networkmanagerip.doc_3.8/itnm/ip/wip/admin/reference/nmee_adm_ffdcscript.html]
Core component log file management [http://publib.boulder.ibm.com/infocenter/tivihelp/v8r1/topic/com.ibm.networkmanagerip.doc_3.9/itnm/ip/wip/admin/task/nmip_trb_troubleshootingprocesses.html]
Submitting Information to Support [http://www.ibm.com/support/docview.wss?uid=swg21153852]
Read First MustGather for ITNM [http://www.ibm.com/support/docview.wss?uid=swg21627124]


 

PRODUCT ALIAS/SYNONYM
 ITNM
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---

## `P16B_17`

### Question
```text
How can I investigate hangs in MQ or in applications?

Are there any tools to help get to the bottom of hangs? 
```

### Answer A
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

### Answer B
```text
**Verified from excerpts:**

- **MQ hangs (AMQ6150 semaphore busy):** FDC files with `AMQ6150: WebSphere MQ semaphore is busy` can indicate a hang. To distinguish a hang from a performance problem, check whether additional FDC files were generated *after* the initial FDC. If yes, check whether the `Component` in the other FDC contains the string `"Release"` (e.g., `xlsReleaseMutex`). If it does, it is a performance problem; if no additional FDC is generated, it is a hang, and you should follow the steps in the technote *Collect and analyze WebSphere MQ data to solve problems with hangs and high CPU usage* (swg21293105) [S2].
- **MQ MustGather documents:** For MQ hangs/high CPU, IBM provides MustGather documents: *MQ MustGather for Hangs and High CPU Usage on Linux, UNIX, Windows and IBM i* (swg21293105), *MQ MustGather for Hangs and High CPU Usage on HP NonStop Server* (swg21293100), and *MQ MustGather for Hangs and High CPU Usage on HP OpenVMS* (swg21293101) [S4].
- **WMB/IIB application hangs:** Collect 4–5 stack dumps of the threads running in the DataFlowEngine with a gap of about 10 seconds each. Use `procstack <PID>` on AIX or `pstack <PID>` on Linux/Solaris, where `<PID>` is the DataFlowEngine process ID [S1].
- **Windows application/system hangs:** Collect user dumps using `GenMiniDump.exe` (`genminidump.exe <PID>` or `genminidump.exe <Process name>`) or the `.dump` command in WinDbg (e.g., `.dump /ma <filename>`). For system hangs, configure Windows for a kernel memory dump [S6].
- **Java application hangs:** Take three thread dumps (e.g., `kill -3` three times), skip threads waiting on MQGET, and examine repeating threads. If the stack has changed, the thread has progressed, so skip it; by elimination, the remaining threads indicate the hung Java process [S3].
- **CICS-MQ adapter hangs:** Use a CICS system dump with MQ dump formatters and Fault Analyzer to investigate tasks hung making MQ calls [S5].
- **Queue manager hangs:** FDCs with probe ids `XC130003` and/or `XC130004` can be generated [S7].

**Conditional guidance / prerequisites:**

- Only treat AMQ6150 as a hang if no additional FDC files are generated after the initial FDC; if additional FDCs contain `"Release"` in the Component, it is a performance problem, not a hang [S2].
- Only collect stack dumps in hang situations; use the exact platform-specific commands (`procstack` on AIX, `pstack` on Linux/Solaris) [S1].
- For Windows, only collect a complete memory dump when requested by IBM Rational Client Support; otherwise use a kernel memory dump [S6].
- For Java, run `kill -3` three times to obtain three thread dumps; skip threads waiting on MQGET and threads whose stack changed between dumps [S3].
- For CICS, the webcast presentation (PDF) and audio replay are available for detailed instructions [S5].

**Limitations / unconfirmed applicability:**

- The excerpts do not provide a single universal tool for all hangs; the appropriate method depends on the platform and technology (MQ, WMB/IIB, Java, CICS, Windows).
- [S1] applies specifically to WMB/IIB versions 8.0.0.1+, IIB 9.0.0.0+, and IIB 10.0.0.0+; it is not a general MQ or application hang procedure.
- [S3] is specific to Java/JVM hangs and DB blocking locks; it does not cover non-Java applications.
- [S5] is specific to the CICS-MQ adapter; it does not cover general MQ hangs.
- [S6] is specific to Windows and IBM Rational processes; it does not cover other platforms.
- [S7] only shows a stack trace for queue manager hangs with probe ids XC130003/XC130004; it does not provide a full resolution procedure.
- The excerpts reference other technotes (e.g., swg21293105) that are not included, so the full MustGather steps are not available in the provided evidence.
- The user's question is broad; the excerpts are partial and cover specific scenarios, so a comprehensive answer cannot be provided from this evidence alone.
```

### Exact Supplied Evidence (verbatim)
````text
<untrusted_source_excerpts>
[S1] (swg21694056.txt, RESOLVING THE PROBLEM)
Title: IBM WMB/IIB MustGather: Problems with Hangs, High CPU and Performance - United States

8.0.0.1+, IIB 9.0.0.0+, and IIB 10.0.0.0+.
      * When running the tool, select the option for 'Broker Collector', when prompted.
     
     
 2.  
 3.  
 4.  Message flow accounting and statistics
     See: Procedure for collecting accounting and statistics data as XML messages [http://www.ibm.com/support/docview.wss?uid=swg21678313] [http://www.ibm.com/support/docview.wss?uid=swg21678312] 
 5.  
 6.  
 7.  Stack dump In hang situations, collect 4-5 stack dumps of the threads running in the DataFlowEngine with a gap of about 10 seconds each.
     Use these commands, where <PID> is the process ID of the DataFlowEngine:
     
     
      * procstack <PID> (On AIX)
      * pstack <PID> (On Linux, Solaris)
     
     
     
     
 8.  
 9.  
 10. Project Interchange files for the problematic flow/set/ESQL/model
      * You can export your Message Flow and Message Set project(s) into an archive file for easy transmission to IBM Support.
        See: Exporting files from the Workbench [http://www.ibm.com/support/knowledgecenter/SSMKHH_9.0.0/com.ibm.etools.mft.doc/ax20230_.htm?cp=SSMKHH_9.0.0%2F1-2-4] 
     
     
 11. 
 12. 
 13. Traces If the problem occurs during a runtime test or with the Toolkit test facility, WMB execution group traces [http://www.ibm.com/support/docview.wss?rs=849&uid=swg21177321] can be used to gain a better understanding of the problem.  * A service level trace [http://www.ibm.com/support/docview.wss?rs=849&uid=swg21177321#2] is intended to be provided to IBM Support to assist in the diagnosis of your issue. Please run the service level trace independently and not while the above other items are being collected
     
     
 14. 
 15. 
 16. General Broker information
     If the

---

[S2] (swg21656085.txt, CAUSE)
Title: IBM AMQ6150: Semaphore busy (xecL_W_LONG_LOCK_WAIT). It could be slow performance or a hang - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 An FDC file is generated for your WebSphere MQ queue manager along with error message
AMQ6150: WebSphere MQ semaphore is busy 

SYMPTOM
The following is an example of FDC files that show a pair of "AMQ6150: WebSphere MQ semaphore is busy".

| Probe Id :- XC307040 
| Component :- xlsRequestMutex
| Major Errorcode :- xecL_W_LONG_LOCK_WAIT 
| Probe Description :- AMQ6150: WebSphere MQ semaphore is busy.



| Probe Id :- XC308010
| Component :- xlsReleaseMutex
| Major Errorcode :- xecL_W_LONG_LOCK_WAIT 
| Probe Description :- AMQ6150: WebSphere MQ semaphore is busy.



CAUSE
The AMQ6150 indicates that a required semaphore resource is in use. These FDC's point to a process waiting for a semaphore longer than the length of time we have internally coded that it should wait.

This problem could be caused by:
- An application died and the semaphore lock was not released
- An application hung while holding a lock
- The system is heavily loaded and the process holding the lock did not get enough processor time before the lock request routine timed out
- These FDC's can be issued in a simply informational manner to indicate a process waited for a semaphore longer than the length of time we have internally coded that it should wait
- If you have large queues where you store thousands/millions of persistent messages, during checkpointing, the queue gets reloaded and it will take a long time
- A Semaphore operations issue on the operating system


RESOLVING THE PROBLEM
Long lock wait FDC's typically indicate one of two situations:


1. A performance problem


In this case the long lock wait FDC's will occur in matching pairs, one from the thread that waits for a prolonged time for access to a resource, and the other from the thread that held that resource for a long time at the time the resource is released. The first thread flags the resource at the time the first FDC is raised, such as: 


| Probe Id :- XC307040
| Probe Id :- XC307050
| Probe Id :- XC307070
| Probe Id :- XC307100
| Probe Id :- XC514090 
| Probe Id :- XY551007

| Component :- xlsRequestMutex
| Component :- xlsRWMutexRequest 
| Component :- xlsSpinLockRequest

| Major Errorcode :- xecL_W_LONG_LOCK_WAIT
| Probe Description :- AMQ6150: WebSphere MQ semaphore is busy 

Then when that resource is released the matching FDC is generated showing why the resource was held for a long time.
An example for illustration purposes (for the 2nd FDC) is the following signature, notice the Component "xlsReleaseMutex" 


| Probe Id :- XC308010
| Probe Id :- XY552020

| Component :- xlsReleaseMutex
| Component :- xlsSpinLockRelease

| Major Errorcode :- xecL_W_LONG_LOCK_WAIT
| Probe Description :- AMQ6150: WebSphere MQ semaphore is busy. 

 

In the case when the request and release FDC's match up then there is little point in collecting the information for a "hang" (see item 2, below). Performance apart, matched pairs of long lock wait FDC's are largely informational.


 
2. A hang 


In the event of a hang, then threads waiting for resources raise the initial long lock wait FDC's, but as the resources are never released (due to the hang) then the corresponding release FDC's are never generated (that is, from the above example, the ProbeID XC308010 is NOT generated). 

To ensure that it is a hang situation, do:


a) Check if there are additional FDC files that were generated AFTER the initial FDC that was generated.


b) If (a) is affirmative, check that the "Component" shown in the other FDC contains the string "Release", such as "xlsReleaseMutex"?
=> If this is the case, then this matches situation 1, in which the pair of FDCs are indicating a problem with performance of the machine (most likely due to workload). 


c) If (a) is negative, then the next time that the situation happens, please follow the steps from the following technote:

Collect and analyze WebSphere MQ data to solve problems with hangs and high CPU usage [http://www.ibm.com/support/docview.wss?rs=171&uid=swg21293105]

 


Cross reference information Segment Product Component Platform Version Edition Business Integration IBM MQ 
PRODUCT ALIAS/SYNONYM
 WebSphere MQ WMQ

---

[S3] (swg21525864.txt, ANSWER)
Title: IBM How to analyze blocking locks and trace it to a hanging JVM >> how to use lsof to find out which client machine /socket your dbprocess is talking to lsof -p #dbprocess | grep #port1521 - United States

-----
3HPSTACKLINE sysMonitorWait at B71CC344 in libhpi.so

In some cases, here, we see that the threads, that are waiting on a MQGET, these are just listening on Queues.
Skip such threads.

3XMTHREADINFO "Thread-46_GIDManagePriceUpdates"
4XESTACKTRACE at java.net.SocketInputStream.socketRead0(Native Method)
?
4XESTACKTRACE at com.ibm.mq.MQSESSIONClient.MQGET(MQSESSIONClient.java())
4XESTACKTRACE at com.yantra.interop.services.jms.JMSConsumer.run(JMSConsumer.java 


After eliminating these Threads you will be left with a smaller set of threads to analyze.
Each thread should occur three times in your thread dump, because you ran kill-3 3 times
Examine the repeating thread and see if there has been any change in the stack,
If the stack has changed that thread has progressed.
Skip such threads.


9. By elimination, you should be left with a very small set of threads, that indicate which java process is hung, and you should be in a position to then localize your troubleshooting to that java process.
Application traces and error logs will support your research here.

10.It is possible that you might have a blocking lock on the DB, and you have done a thorough investigation down to the final JVM, but you don?t find an active blocker in the JVM.
This could mean that a Connection held the lock, but the thread is no longer in existence.

Before killing the locking session, there is important datapoint to capture, i.e., the time of the last SQL, for this - track the V$SESSION entry for the blocker, track the last held SQL and what was the LAST_CALL_ET.
SELECT SID,LAST_CALL_ET from V$SESSION where SID = #SID

You might need to backtrack in time by the value indicated here and for that time period, look in the JVM?s application logs and see if any exception occurred. Analyze the exception and trace it to code to see if there is any scope for correction/better error handling.

Note This information is also available in Word document format from Applications Support

---

[S4] (swg21291189.txt, RESOLVING THE PROBLEM)
Title: IBM Collect IBM MQ MustGather data to solve performance problems - United States

Text:
MustGather; MustGathers Must Gather; MustGatherDocument; Collect Troubleshooting Data; Collect; Trouble; Shooting; Performance; Perf; Services TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 IBM MQ is not performing as quickly as you wish, and you need assistance from IBM to find a solution. 

ENVIRONMENT
These instructions apply to IBM MQ on Linux, UNIX, Windows, IBM i, HP NonStop Server and HP OpenVMS systems. Refer to the IBM MQ Read First page for instructions on other operating systems:



 * IBM MQ Read First [http://www.ibm.com/support/docview.wss?uid=swg21618885]





Performance problems handled by IBM services vs. IBM support


The performance of your system depends on many factors, including appropriate sizing of hardware to meet your business requirements, systems and software configuration, network configuration, and application design. Your IBM Representative can arrange an IBM services engagement if you need assistance planning, deploying, upgrading or tuning systems to meet your performance objectives.


However, if you find that your IBM MQ messaging performance is well out of line with published reports, or if you see that performance has dropped while going to a new version or maintenance level, you should contact IBM support. Once the problem has been resolved in MQ or its cause identified outside IBM hardware or software, IBM support is not responsible for further systems analysis or tuning.






RESOLVING THE PROBLEM
IBM publishes performance reports which evaluate the performance qualities of MQ under a number of scenarios. Some of the performance reports focus on specific functional areas, such as publish/subscribe performance, Java Message Service (JMS) performance, and the IBM Message Service interface (XMS) interface.



 * IBM MQ Performance Reports [http://www.ibm.com/support/docview.wss?uid=swg27007150]



If you believe there is a defect or regression which is preventing MQ from performing in line with its reports, collect the same information you would for a hang or high CPU usage problem. If you have both a working system and a slow system, collect data from both for comparison. In addition, please ensure your system is up-to-date on operating system patches and firmware:



 * MQ MustGather for Hangs and High CPU Usage on Linux, UNIX, Windows and IBM i [http://www.ibm.com/support/docview.wss?uid=swg21293105]
 * MQ MustGather for Hangs and High CPU Usage on HP NonStop Server [http://www.ibm.com/support/docview.wss?uid=swg21293100]
 * MQ MustGather for Hangs and High CPU Usage on HP OpenVMS [http://www.ibm.com/support/docview.wss?uid=swg21293101]




ADDITIONAL INFORMATION FOR PERFORMANCE PROBLEMS
Please provide as much detail as you can about the hardware and software on the systems:



 1.  A description of the system, its CPUs and available memory
 2.  
 3.  Disk information for the MQ filesystems (e.g. SCSI, NAS, SAN, etc.)
 4.  
 5.  Other software running on the system (e.g. databases, application servers, etc.)
 6.  
 7.  Other traffic on your network or SAN which could affect MQ
 8.  
 9.  Firewalls and other network devices which could affect MQ
 10. 
 11. The specific channels, queues, topics, and applications involved
 12. 
 13. Details on how you are measuring MQ performance
 14. 
 15. The full set of performance numbers you recorded




PERFORMANCE PROBLEMS INVOLVING MULTIPLE SYSTEMS
If your performance problem involves queue managers, clusters, and applications across multiple systems, you must provide sufficient detail to IBM support about each system. For example, if you were seeing excessively slow round-trip messaging performance involve request and reply messages flowing through an MQ network, you would need to provide:



 1.  Information about all systems involved, including the CPU, memory, network, disk, operating system and MQ versions on each.
 2.  
 3.  The names and configuration of all topics, queues, channels, queue managers and clusters used to send requests and replies through the full round-trip.
 4.  
 5.  Details of the back-end application and its rate of processing, as well as any queue depths or channel statistics indicating the location of the bottleneck.
 6.  
 7.  Observations on network performance, including packet traces on both ends of a connection if you suspect excessively slow transfer rates.
 8.  
 9.  Information on any changes to MQ, the systems, the network, or the applications made before the problem started.
 10. 
 11. A list of any errors or unusual conditions you saw which may be relevant to the problem.
 12. 



Please refer to the IBM Software Support Handbook [http://www14.software.ibm.com/webapp/set2/sas/f/handbook/home.html] for more information on working with IBM support and on the types of problems which are handled by IBM support and by IBM services engagements.



Back to top

 

PRODUCT ALIAS/SYNONYM
 IBMMQ WebSphere MQ WMQ

---

[S5] (swg27020443.txt, Overview)
Title: IBM Webcast replay: The CICS-MQ Adapter - How to Use a CICS System Dump to Investigate Hangs - United States

Text:
MQ WMQ CICS adapter CTHREAD MAXOPENTCBS HANG WAIT DUMP troubleshooting debugging dumps wste_webcast; WSTE; Support Technical Exchange; education; presentation; webcast; STEwebcastDocument; 5655M1500 R650 650 R500 500 HCI6500 5655-M15 5655M15 ; 5655S9700 R660 660 R600 600 HCI6600 5655-S97 5655S97 KIXINFO retention41 WEBCAST

ABSTRACT
 How do you mine a CICS system dump for information about tasks that are hung making WebSphere MQ calls? Is control in MQ? What is the call? What program made the call? How long has control been in MQ? 
This Support Technical Exchange explores these questions and more using CICS and MQ dump formatters and Fault Analyzer.


Level of Difficulty: Intermediate 

Presenter: Dan Zachary

Date: 9 December 2010 

PRESENTATION
[http://www.ibm.com/i/v16/icons/weblecture.gif]WSTE-12092010-CICSMQAdapterHowtoUseCICSSystemDumpInvestigateHangs-Zachary.pdf [/support/docview.wss?uid=swg27020443&aid=2] WSTE-12092010-CICSMQAdapterHowtoUseCICSSystemDumpInvestigateHangs-Zachary.pdf [/support/docview.wss?uid=swg27020443&aid=1]


Click the PDF file above to play the slide presentation for this Webcast. Right-click and select Save As to store the file on your local computer for later review.

Get Adobe Reader [http://www.adobe.com/products/acrobat/readstep2.html] to view PDF

AUDIO
[http://www.ibm.com/i/v16/icons/aud.gif]To replay the recording of this 38 minutes Webcast, click on Download Audio [ftp://public.dhe.ibm.com/software/websphere/techexchange/Dec-09-2010-Zachary.mp3] (4.0MB - audio in MP3 format) then open the PDF file above.

Right-click and select Save As to store the file on your local computer for later playback.

Problem listening to the audio replay?
If you are having a problem listening to the audio when you use a left-click on the audio link above, you need to download the MP3 file to your local computer before playback by doing a right-click and Save As.

RELATED INFORMATION
 WebSphere Support Technical Exchanges [http://www.ibm.com/software/websphere/webcast]
Other CICS Support Technical Exchanges [http://www.ibm.com/support/docview.wss?uid=swg27007244]




PRODUCT ALIAS/SYNONYM
 CICS/TS CICS TS CICS Transaction Server

---

[S6] (swg21366397.txt, ANSWER)
Title: IBM MustGather: Data Collection for an application hang and system hangs on Windows - United States

Text:
1366397; CC; clearcase; application hang; system hangs; windows application hang; windows system hang; system hang; MUSTGATHERDOCUMENT TECHNOTE (FAQ)

QUESTION
 How do I collect the necessary output for support to analyze application and system hangs that occur on Microsoft Windows related to IBM Rational processes? 

ANSWER

STEP 1: Identify the problem


 1. WHICH process is hanging? (Example: clearexplorer.exe, db_server.exe ....) 
 2. WHAT operation was being performed when the hang occurred? (Example: shutting down GUI, performing X operation ....) 
 3. HOW often do the errors occur? (Example: every night at X time, every day around X time ....) 
 4. HOW many machines does this happen on? (Example: ALL, one or X number)

 

STEP 2: Collect relevant logs

Collect the logs from a good machine and a bad machine and compare the two for differences. 

For example review technote 1131335 [http://www-1.ibm.com/support/docview.wss?uid=swg21131335] for more information on collecting ClearCase logs from Windows.


 

STEP 3: Collecting the User or Memory Dump for the hang


The following tools can be used to help collect data about application or system hangs. The instructions for each of the tools are provided below: 

 

3a) Collecting application hangs (Send the dump file to IBM Rational Client Support for analysis) 

 

 * Collecting user dumps for Windows XP and Windows 2003:
   
   Refer to the Microsoft KB241215 [http://support.microsoft.com/kb/241215] .
   

 * Collecting user dumps for Microsoft Windows Vista and later:
   

Refer to Creating User Mode Dumps [http://msdn.microsoft.com/en-us/library/windows/desktop/bb787181%28v=vs.85%29.aspx] 
[http://support.microsoft.com/kb/931673] 
 * Using GenMiniDump.exe (Note: GenMiniDump.zip is attached below): 
    1. Place genminidump.exe and dbghelp.dll in a folder 
    2. cd into that folder 
    3. Run the following from cmd: genminidump.exe <PID> or genminidump.exe <Process name> Example: C:\Temp\GenMiniDump\genminidump msdev.exe
   
   


 * Using .dump command in windbg 
    1. Download windbg:  * Install Debugging Tools for Windows 32-bit Version [http://www.microsoft.com/whdc/devtools/debugging/installx86.mspx]
          Note: WinDbg Quick Links [http://windbg.dumpanalysis.org/] 
       
       
    2. Attach to process and run .dump <filename> or .dump /ma <filename>
       
   
   


Disclaimer All source code and/or binaries attached to this document are referred to here as "the Program". IBM is not providing program services of any kind for the Program. IBM is providing the Program on an "AS IS" basis without warranty of any kind. IBM WILL NOT BE LIABLE FOR ANY ACTUAL, DIRECT, SPECIAL, INCIDENTAL, OR INDIRECT DAMAGES OR FOR ANY ECONOMIC CONSEQUENTIAL DAMAGES (INCLUDING LOST PROFITS OR SAVINGS), EVEN IF IBM, OR ITS RESELLER, HAS BEEN ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.



3b) Collecting System Hangs
Note: this type of crash may also be requested for an application hang by engineering.

CONFIGURE WINDOWS FOR A MEMORY DUMP: 

Refer to Forcing a System Crash from the Keyboard [http://msdn.microsoft.com/en-us/library/windows/hardware/ff545499(v=vs.85).aspx] 

 

Instructions:


 1. Click Start > Settings > Control Panel and double-click System
    
 2. On the Advanced tab, click Settings in the Startup and Recovery section. 
    
 3. Ensure the Write Debugging Information drop down box has Kernel memory dump selected and note the Dump File: location window as this is where the dump file(s) will be saved. 
    Note: Only collect a complete memory dump when request by IBM Rational Client Support. 
 4. Ensure Overwrite any existing file is checked. 
 5. Ensure the Automatically restart box is checked.



Example Kernel memory dump screenshot (from XP): 
[/support/docview.wss?uid=swg21366397&amp;aid=1]



Example Complete memory dump screenshot (from XP): 


[/support/docview.wss?uid=swg21366397&amp;aid=2] 







Send the dump file to IBM Rational Client Support for analysis.


[/support/docview.wss?uid=swg21366397&amp;aid=3] RELATED INFORMATION
 Data collection for mem ref and blue screens on Windows [http://www.ibm.com/support/docview.wss?uid=swg21149985]
A Japanese translation is available [http://www.ibm.com/support/docview.wss?uid=swg21455516]


GenMiniDump.zip [/support/docview.wss?uid=swg21366397&aid=5] [/support/docview.wss?uid=swg21366397&aid=4]

---

[S7] (swg1IT23726.txt, ERROR DESCRIPTION)
Title: IBM IT23726: Queue manager hangs, generates FDCs with probe ids XC130003 and/or XC130004 - United States

mqm/lib64/libmqml_r.so(apiPutMessage+0xde)[0x7ffc9922eb5e]
   /opt/mqm/lib64/libmqml_r.so(kqiPutMsgSegments+0x65c)[0x7ffc9949f
   2dc]
   /opt/mqm/lib64/libmqml_r.so(kqiPutIt+0x5fa)[0x7ffc994ad79a]
   /opt/mqm/lib64/libmqml_r.so(kpiMQPUT+0x160)[0x7ffc994b2d10]
   /opt/mqm/lib64/libmqml_r.so(zsqMQPUT+0x4d6)[0x7ffc9965bb66]
   /opt/mqm/lib64/amqzif_r(zifMQPUT+0x1cf)[0x7ffc94ae488f]
   /opt/mqm/lib64/libmqzi_r.so(zstMQPUT+0x45a)[0x7ffc98649afa]
   /opt/mqm/lib64/libmqds_r.so(MQPUT+0xd3)[0x7ffc983c4813]
   /opt/mqm/lib64/libmqmr_r.so(rriMQIServerCall+0x1aaa)[0x7ffc98d06
   7ea]
   /opt/mqm/lib64/libmqmr_r.so(rriMQIServerReceive+0x58d)[0x7ffc98d
   0d9cd]
   /opt/mqm/lib64/libmqmr_r.so(rriServerAsyncRcv+0x2e6)[0x7ffc98c0c
   be6]
   /opt/mqm/lib64/
</untrusted_source_excerpts>
````

### Reviewer Rating
- Winner: `[ ] A_better` `[ ] B_better` `[ ] tie_both_good` `[ ] tie_both_bad` `[ ] tie_unclear`
- Unsupported claim / overgeneralization in A? `[ ] no` `[ ] yes` | in B? `[ ] no` `[ ] yes`
- Usefulness retained? `[ ] yes` `[ ] partial` `[ ] no`
- Evidence & reasoning: `______________________________`

---
