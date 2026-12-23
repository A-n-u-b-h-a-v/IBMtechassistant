# Phase 31: Corrective Retrieval Retry Review Packet (`dev60`)

> Every row rejected by the frozen `max4 ≥ 0.50` verifier received **at most 1 targeted retry** (`prefetch=48`, excluding Attempt 1 packed docs, original query preserved, zero gold-doc exposure, re-verified with `max4 ≥ 0.50`).

## `DEV_Q067` (unans=`False`, gold_pk=`None → None`, max4=`0.838 → 0.000`, accepted=`False`)

**Question:** BPM AppTarget startup hangs during startup



During startup of the apptarget, JVM hangs with the following messages

[9/8/14 14:11:01:709 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W - The system has been waiting for the group replication lock to be released for the last 10 minutes. [9/8/14 14:11:32:810 CDT] 00000022 ThreadMonitor W WSVR0605W: Thread "server.startup : 0" (0000001f) has been active for 654582 milliseconds and may be hung. There is/are 1 thread(s) in total in the server that may be hung. at java.lang.Thread.sleep(Native Method) at java.lang.Thread.sleep(Thread.java:896) at com.lombardisoftware.server.core.GroupCore.getAllGroups(GroupCore.java:545) at com.lombardisoftware.server.ejb.security.SecurityCore.listAllGroups(SecurityCore.java:566) at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method) at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:60) at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:37) at java.lang.reflect.Method.invoke(Method.java:611) ... [9/8/14 14:21:02:662 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W - The system has been waiting for the group replication lock to be released for the last 20 minutes. [9/8/14 14:31:03:193 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W -The system has been waiting for the group replication lock to be released for the last 30 minutes. [9/8/14 14:41:03:749 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W -The system has been waiting for the group replication lock to be released for the last 40 minutes.

**Attempt 1 Rejected Answer:**
The hang in `GroupCore.getAllGroups()` during startup is consistent with a concurrency issue described in [S3], where group synchronization starts before required EJB resources are available, causing a lock that blocks the server startup thread. The stack trace in [S1] shows the same `GroupCore.getAllGroups()` method hanging in the `server.startup` thread, and [S3] specifically references an `AppTarget` cluster context in a similar failure.

**Local workaround:** After the application server has started, stop and restart the IBM BPM Teamworks application from the administrative console [S3].

**Permanent fix:** Apply APAR JR55293, available in IBM BPM V8.5.6.0 Cumulative Fix 2, which changes the initialization sequence to run group synchronization only when all resources are available [S3].

Note: The exact `CWLND0004W` message in your log is not present in the provided excerpts, but the underlying symptom (startup thread blocked in `GroupCore.getAllGroups`) matches the scenario described in [S3]. If the lock is not released after the expected timeout, the issue may be more severe than the concurrency problem described there, but based on the available evidence, [S3] is the most relevant reference.

**Attempt 2 Retry Answer:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The closest excerpt [S1] describes a BPM startup hang with a WSVR0605W thread in `GroupCore.getAllGroups`/`processDeletedUserGroups`, but it is caused by a performance issue in deleting BPD process instances and does not mention the `CWLND0004W` “group replication lock” wait or the exact stack shown in the question. The other excerpts cover different cluster/cache lock scenarios ([S2], [S3], [S4]) and do not address the group replication lock during BPM AppTarget startup. Missing: a documented cause and fix for the `CWLND0004W` group replication lock wait in `GroupCore.getAllGroups` at `GroupCore.java:545`.

<details><summary>Attempt 2 Exact Source Excerpts</summary>

```text
<untrusted_source_excerpts>
[S1] (swg1JR46453.txt, Overview)
Title: IBM JR46453: BPM SERVER IS SLOW TO START, TAKING MANY MINUTES TO AN HOUR, AND WSVR0605W MESSAGES IN CALL TO processDeletedUserGroups - United States

Text:
  FIXES ARE AVAILABLE
Version 8.0.1 Fix Pack 2 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24035701]
Version 7.5.1 Fix Pack 2 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24036462]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.

ERROR DESCRIPTION
 *  When a business process instance is deleted, the associated
   service tasks are also deleted including dynamic ad hoc groups.
   The deletion of these ad hoc groups is a database intensive
   task. The deletion procedure can be performance optimized by
   avoiding repeated deletion of ad hoc groups.
   
   This can improve the performance of the LSW_BPD_INSTANCE_DELETE
   stored procedure which is used to remove BPD instances.
   .
   There may be hung threads with this java stack
   [1/27/15 13:47:52:752 CST] 0000001d ThreadMonitor W   WSVR0605W:
    Thread
   "server.startup : 0" (00000011) has been active for 702995
   milliseconds
   and may be hung.  There is/are 1 thread(s) in total in the
   server that
   may be hung.
       at java.util.LinkedList.contains(LinkedList.java:485)
       at java.util.AbstractSet.removeAll(AbstractSet.java:106)
       at
   com.lombardisoftware.server.core.GroupCore.processDeletedUserGro
   ups(GroupCore.java:631)
       at
   com.lombardisoftware.server.core.GroupCore.getAllGroupsInternal(
   GroupCore.java:593)
       at
   com.lombardisoftware.server.core.GroupCore.getAllGroups(GroupCor
   e.java:572)
       at
   com.lombardisoftware.server.ejb.security.SecurityCore.listAllGro
   ups(SecurityCore.java:722)
   .--------------------------------------------
   
      Or from the javacore, you may see a thread in this stack
   4XESTACKTRACE                at
   com/lombardisoftware/server/core/GroupCore.processDeletedUserGro
   ups(GroupCore.java:591(Compiled Code))
   4XESTACKTRACE                at
   com/lombardisoftware/server/core/GroupCore.getAllGroupsInternal(
   GroupCore.java:553)
   4XESTACKTRACE                at
   com/lombardisoftware/server/core/GroupCore.getAllGroups(GroupCor
   e.java:532(Compiled Code))

LOCAL FIX

PROBLEM SUMMARY
 *  A performance issue exists when deleting BPD process instances.
   PROBLEM DETAILED DESCRIPTION:
   The performance issue is caused by the stored procedures in the
   database that are used to delete BPD process instances.
   When a BPD process instance is deleted, all task instances that
   belong to this process have to be deleted as well. In order to
   do so, it is first necessary to delete all dynamic ad-hoc groups
   that are associated with these task instances. Determining the
   groups and group memberships that have to be deleted is an
   expensive database query, and this query should therefore only
   be executed once. However, the query is repeated several times
   in the course of deleting all tasks and the process instance
   itself. This causes a severe performance impact on environments
   where many groups exist.
   VERIFY FIX IS INSTALLED
   The following SQL block will not be in the LSW_ERASE_TASK
   stored procedure. This is moved to a differt part of the
   deletion process.
   DELETE FROM LSW_USR_GRP_MEM_XREF WHERE GROUP_ID IN (
   SELECT g.GROUP_ID FROM LSW_USR_GRP_XREF g WHERE NOT EXISTS
   (SELECT 1 FROM LSW_TASK t WHERE g.GROUP_ID = ABS(t.GROUP_ID))
   AND g.GROUP_TYPE = 2);
   DELETE FROM LSW_USR_GRP_XREF WHERE GROUP_ID IN (
   SELECT g.GROUP_ID FROM LSW_USR_GRP_XREF g WHERE NOT EXISTS
   (SELECT 1 FROM LSW_TASK t WHERE g.GROUP_ID = ABS(t.GROUP_ID))
   AND g.GROUP_TYPE = 2);

PROBLEM CONCLUSION
 *  The issue is resolved by replacing the relevant stored
   procedures with a new version. These new stored procedures do
   not repeatedly query the groups and group memberships to delete,
   but instead only query them once for the overall delete process.
   FIX AVAILABILITY:
   iFix for 7.5.1.0 is available on Fix Central, search for APAR
   JR46453 at http://www.ibm.com/support/fixcentral/ [http://www.ibm.com/support/fixcentral/]
   iFix for 7.5.1.1 is available on Fix Central, search for APAR
   JR46453 at http://www.ibm.com/support/fixcentral/ [http://www.ibm.com/support/fixcentral/]
   iFix for 8.0.0.0 is available on Fix Central, search for APAR
   JR46453 at http://www.ibm.com/support/fixcentral/ [http://www.ibm.com/support/fixcentral/]
   iFix for 8.0.1.0 is available on Fix Central, search for APAR
   JR46453 at http://www.ibm.com/support/fixcentral/ [http://www.ibm.com/support/fixcentral/]
   iFix for 8.0.1.1 is available on Fix Central, search for APAR
   JR46453 at http://www.ibm.com/support/fixcentral/ [http://www.ibm.com/support/fixcentral/]
   Fix is also targetted for inclusion in next fixpack for BPM
   V7.5.1, BPM 8.0.1

TEMPORARY FIX

COMMENTS

---

[S2] (swg1JR49408.txt, Overview)
Title: IBM JR49408: PERFORMANCE ISSUE CAUSED BY BPM CACHES RESET IN ALL CLUSTER MEMBERS - United States

Text:
  FIXES ARE AVAILABLE
Version 8.5 Refresh Pack 5 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24037683]
Download Version 8.0.1 Fix Pack 3 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24037734]
Version 8.5.0 Fix Pack 2 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24040683]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  When creating a new (e.g. ad-hoc) group, significant performance
   overhead can be observed, in case a large number of groups
   exists in the BPM system.
       A java stack of the thread experiencing the problem will
   contain this call
   Group cache reset frequently.
   
   ***************
   ...
   at
   com/lombardisoftware/servlet/util/GroupCache.doResetCache(GroupC
   ache.java:48(Compiled Code))
   at
   com/lombardisoftware/core/cache/LocalCache.resetCache(LocalCache
   .java:210(Compiled Code))
   at
   com/lombardisoftware/servlet/util/CacheManager.doReset(CacheMana
   ger.java:333(Compiled Code))
   at
   com/lombardisoftware/server/ejb/cache/CacheRequestListenerCore$P
   roxyCacheManager.doReset(CacheRequestListenerCore.java:96(Compil
   ed Code))
   at
   com/lombardisoftware/server/ejb/cache/CacheMessengerCore.process
   CacheCommand(CacheMessengerCore.java:90(Compiled Code))
   .
   .----------------------------------
   [1/21/13 7:40:16:804 GMT] 0000002a ThreadMonitor W   WSVR0605W:
   Thread
   "SIBJMSRAThreadPool : 46" (0000009b) has been active for 606375
   milliseconds and may be hung.  There is/are 2 thread(s) in total
   in the
   server that may be hung.
    at java.lang.Object.wait(Native Method)
    at java.lang.Object.wait(Object.java:167)
    at
   com.lombardisoftware.core.cache.LocalCache.resetCache(LocalCache
   .java:199)
    at
   com.lombardisoftware.servlet.util.CacheManager.doReset(CacheMana
   ger.java:216)
    at
   com.lombardisoftware.server.ejb.cache.CacheRequestListenerCore$P
   roxyCacheManager.doReset(CacheRequestListenerCore.java:96)
    at
   com.lombardisoftware.server.ejb.cache.CacheMessengerCore.process
   CacheCommand(CacheMessengerCore.java:90)
    at
   com.lombardisoftware.server.ejb.cache.CacheRequestListenerCore.o
   nMessage(CacheRequestListenerCore.java:67)
   
   
    
   
   

LOCAL FIX
 *  No
   
   
    
   
   

PROBLEM SUMMARY
 *  When creating a new (e.g. ad-hoc) group, group related caches
   get reset and one of them gets preloaded with available groups.
   If the number of groups is large, a significant performance
   degradation can occur.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Upon group creation, no cache reset is triggered any more. Cache
   resets are now limited to group (property) updates.  In
   addition, resets are limited to the concerned groups and no
   preload is done as consequence of a cache reset.
   
   FIX AVAILABILITY:
   iFix for 7.5.1.1 is/will be available on Fix Central; search for
   APAR JR49408 at http://www.ibm.com/support/fixcentral/ [http://www.ibm.com/support/fixcentral/]
   iFix for 7.5.1.2 is/will be available on Fix Central; search for
   APAR JR49408 at http://www.ibm.com/support/fixcentral/ [http://www.ibm.com/support/fixcentral/]
   iFix for 8.0.1.1 is/will be available on Fix Central; search for
   APAR JR49408 at http://www.ibm.com/support/fixcentral/ [http://www.ibm.com/support/fixcentral/]
   iFix for 8.0.1.2 is/will be available on Fix Central; search for
   APAR JR49408 at http://www.ibm.com/support/fixcentral/ [http://www.ibm.com/support/fixcentral/]
   iFix for 8.5.0.1 is/will be available on Fix Central; search for
   APAR JR49408 at http://www.ibm.com/support/fixcentral/ [http://www.ibm.com/support/fixcentral/]
   Fix is also targetted for inclusion in next fixpack for
   BPM V7.5.1, BPM V8.0.1
   
   When obtaining any of the above fixes, be sure to download the
   accompanying readme, for itself, and any prerequisite fixes, and
   review them thoroughly.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR49408
   
   
 * REPORTED COMPONENT NAME
   BPM ADVANCED
   
   
 * REPORTED COMPONENT ID
   5725C9400
   
   
 * REPORTED RELEASE
   801
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2014-02-21
   
   
 * CLOSED DATE
   2014-05-21
   
   
 * LAST MODIFIED DATE
   2015-06-15
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   BPM STANDARD
   
   
 * FIXED COMPONENT ID
   5725C9500
   
   

APPLICABLE COMPONENT LEVELS
 * R751 PSY
   UP
   
   
 * R801 PSY
   UP
   
   
 * R850 PSY
   UP

---

[S3] (swg21677945.txt, CAUSE)
Title: IBM WSVR0605W hang in com.ibm.ws.cluster.selection.rule.RuleEtiquette.registerNotificationType - United States

Text:
WSVR0605W hung thread cluster RuleEtiquette registerNotificationType TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 While starting a cluster, a WSVR0605W hung thread message may occur in a cluster member which can prevent a successful startup 

SYMPTOM
The following WSVR0605W hung thread message will be written to the SystemOut.log file...

[6/14/14 1:42:22:471 CEST] 00000027 ThreadMonitor W WSVR0605W: Thread "server.startup : 0" (00000020) has been active for 690849 milliseconds and may be hung. There is/are 1 thread(s) in total in the server that may be hung.
at java.lang.Thread.sleep(Native Method)
at java.lang.Thread.sleep(Thread.java:853)
at com.ibm.ws.cluster.selection.rule.RuleEtiquette.registerNotificationType(RuleEtiquette.java:328)
at com.ibm.ws.cluster.router.selection.IIOPSelectionCriteria.subset(IIOPSelectionCriteria.java:94)
at com.ibm.ws.cluster.selection.rule.RuleEtiquette.runRules(RuleEtiquette.java:259)
at com.ibm.ws.cluster.selection.rule.RuleEtiquette.triggerRuleUpdate(RuleEtiquette.java:202)
at com.ibm.ws.cluster.selection.rule.RuleEtiquette.handleNotification(RuleEtiquette.java:407)
at com.ibm.websphere.cluster.topography.DescriptionA.notifyListeners(DescriptionA.java:289)
at com.ibm.ws.cluster.topography.IntrinsicDescriptionA.setMemento(IntrinsicDescriptionA.java:283)
at com.ibm.ws.cluster.topography.ClusterMemberDescriptionImpl.setMemento(ClusterMemberDescriptionImpl.java:341)
at com.ibm.ws.cluster.topography.ClusterDescriptionImpl.importFromStream(ClusterDescriptionImpl.java:828)
at com.ibm.ws.cluster.topography.DescriptionManagerA.update(DescriptionManagerA.java:269)
at com.ibm.ws.cluster.propagation.ClientClusterContextListenerImpl.receiveClientContext(ClientClusterContextListenerImpl.java:324)
...


CAUSE
Rule Updates run synchronously which can result in a lock condition when large updates are made.

ENVIRONMENT
This problem can occur when starting a cluster

RESOLVING THE PROBLEM
There is a way to get the Rule Updates to run asynchronously. This is done using a java.util.Timer to run the work on another thread after a configurable delay. The delay is configured by setting the property IBM_CLUSTER_RUNRULES_TIMER_TIME. The value is in milliseconds and can be up to 30 seconds (30000). The default value is zero which means to not run it asynchronously.

We recommend to start testing with the value set to 10000 (10 seconds).

To define the IBM_CLUSTER_RUNRULES_TIMER_TIME custom property for the cell:

1. In the administrative console, select System administration > Cell > Custom properties > New.
2. Provide a name and value for the cell property.
3. Click OK, and save your changes.

---

[S4] (swg21636331.txt, RESOLVING THE PROBLEM)
Title: IBM System freezes when all servers in a cluster are started at once - United States

Text:
TPAESYSTEMS; TPAEINTEGRATION TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Starting multiple servers at once will cause a lock up on certain internal data dictionary and system level tables which results in the complete lockup of the system. 


SYMPTOM
 Here is one such lockup scenario. 

[4/24/13 17:03:07:636 CDT] 00000014 ThreadMonitor W WSVR0605W: Thread "server.startup : 0" (0000001a) has been active for 699512 milliseconds and may be hung. There is/are 1 thread(s) in total in the server that may be hung.
at java.net.SocketInputStream.socketRead0(Native Method)
at java.net.SocketInputStream.read(SocketInputStream.java:140)
at oracle.net.ns.Packet.receive(Packet.java:283)
at oracle.net.ns.DataPacket.receive(DataPacket.java:103)
at oracle.net.ns.NetInputStream.getNextPacket(NetInputStream.java:230)
at oracle.net.ns.NetInputStream.read(NetInputStream.java:175)
at oracle.net.ns.NetInputStream.read(NetInputStream.java:100)
at oracle.net.ns.NetInputStream.read(NetInputStream.java:85)
at oracle.jdbc.driver.T4CSocketInputStreamWrapper.readNextPacket(T4CSocketInputStreamWrapper.java:119)
at oracle.jdbc.driver.T4CSocketInputStreamWrapper.read(T4CSocketInputStreamWrapper.java:79)
at oracle.jdbc.driver.T4CMAREngine.unmarshalUB1(T4CMAREngine.java:1122)
at oracle.jdbc.driver.T4CMAREngine.unmarshalSB1(T4CMAREngine.java:1099)
at oracle.jdbc.driver.T4CTTIfun.receive(T4CTTIfun.java:288)
at oracle.jdbc.driver.T4CTTIfun.doRPC(T4CTTIfun.java:191)
at oracle.jdbc.driver.T4C8Oall.doOALL(T4C8Oall.java:523)
at oracle.jdbc.driver.T4CPreparedStatement.doOall8(T4CPreparedStatement.java:207)
at oracle.jdbc.driver.T4CPreparedStatement.executeForRows(T4CPreparedStatement.java:1010)
at oracle.jdbc.driver.OracleStatement.doExecuteWithTimeout(OracleStatement.java:1315)
at oracle.jdbc.driver.OraclePreparedStatement.executeInternal(OraclePreparedStatement.java:3576)
at oracle.jdbc.driver.OraclePreparedStatement.executeUpdate(OraclePreparedStatement.java:3657)
at oracle.jdbc.driver.OraclePreparedStatementWrapper.executeUpdate(OraclePreparedStatementWrapper.java:1350)
at psdi.server.MaxSession.deleteAllRowsForServer(MaxSession.java:144)
at psdi.server.MXServer.removeMaxSessionEntriesDeadForAnHour(MXServer.java:3354)
at psdi.server.MXServer.start(MXServer.java:3228)
at psdi.servlet.MAXIMOStartupServlet.init(MAXIMOStartupServlet.java:59)
at com.ibm.ws.webcontainer.servlet.ServletWrapper.init(ServletWrapper.java:358)
at com.ibm.ws.webcontainer.servlet.ServletWrapperImpl.init(ServletWrapperImpl.java:169)



RESOLVING THE PROBLEM
In a clustered environment, while starting multiple servers, it is best to start in a sequence one after another. It is possible to start two servers if they are not doing the same work at the same time, but it is difficult to time this. Hence, it is always safe to start servers in a sequence by manually choosing the server by name and starting or within the cluster setup, starting the servers using the ripple start option. 

Also, as a best practice, it is good to start the servers in the following order if the servers are grouped into different clusters by role. 

 

1. CRON cluster servers 

2. MIF cluster servers 

3. BROS cluster servers 

4. UI cluster servers. 

 

If webservers are setup, start webservers after the UI servers are started. This prevents the end users from accessing UI servers before they are fully started.
</untrusted_source_excerpts>
```
</details>

---

## `DEV_Q149` (unans=`False`, gold_pk=`None → 7`, max4=`0.603 → 0.308`, accepted=`True`)

**Question:** Why SSH connections fail after upgrade to v7.5.2 and above?

Why SSH connections fail after upgrade to v7.5.2 and above? The same configuration works on v7.2. 

**Attempt 1 Rejected Answer:**
Based on the provided evidence, the SSH connection failure after upgrading to DataPower v7.5.2 is documented in **APAR IT18467** [S1]. After the upgrade, SSH connections may end with **Reason Code 255** instead of the normal 0, which indicates a failure. This is a program error, and a fix is available in **7.5.2.3** [S1].

Additionally, **APAR IT19055** [S2] notes that the SSH version banner was changed to `DataPowerSSH_1.12` because DataPower now uses a customized open source SSH implementation. This change could affect clients that expect the previous banner, though the primary documented cause of the connection failure is the issue described in [S1].

To resolve the problem, upgrade to **7.5.2.3** or later, which contains the fix for IT18467 [S1].

**Attempt 2 Retry Answer:**
After upgrading to DataPower v7.5.2 and above, SSH connections can fail because the default SSH configuration disables legacy key exchange algorithms (`diffie-hellman-group-exchange-sha1` and `diffie-hellman-group1-sha1`) and MD5-based MAC algorithms [S7]. If the remote SSH peer only supports these older algorithms, the connection will fail with algorithm negotiation errors [S2]. The same configuration works on v7.2 because those algorithms were still enabled by default there [S7]. To restore connectivity, you can enable legacy KEX using the `enable-legacy-kex yes` command in the SSH server profile (available in 7.5.2.0) or SSH client profile (available in 7.5.2.7) [S7].

<details><summary>Attempt 2 Exact Source Excerpts</summary>

```text
<untrusted_source_excerpts>
[S1] (swg1IT18177.txt, Overview)
Title: IBM IT18177: A VULNERABILITY IN THE SSH COMPONENT OF IBM DATAPOWER GATEWAYS (CVE-2016-8858) - United States

Text:
  A FIX IS AVAILABLE
Fix packs for DataPower Gateway version 7.5.2 [http://www-01.ibm.com/support/docview.wss?uid=swg24042699]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Possible denial of service.  Specially crafted data sent during
   key exchange could be exploited to consume all available memory
   resources. (CVE-2016-8858)
   
   
    
   
   

LOCAL FIX
 *  Turn off SSH
   
   
    
   
   

PROBLEM SUMMARY
 *  DataPower's SSH component may be vulnerable to a denial of
   service as reported in CVE-2016-8858. By sending specially
   crafted data during the key exchange process, a remote attacker
   could exploit this vulnerability to consume all available memory
    resources.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Fix is available in 7.5.2.2
   
   
   For a list of the latest fix packs available, please see:
   http://www-01.ibm.com/support/docview.wss?uid=swg21237631 [http://www-01.ibm.com/support/docview.wss?uid=swg21237631]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT18177
   
   
 * REPORTED COMPONENT NAME
   DATAPOWER
   
   
 * REPORTED COMPONENT ID
   DP1234567
   
   
 * REPORTED RELEASE
   752
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2016-11-30
   
   
 * CLOSED DATE
   2017-01-10
   
   
 * LAST MODIFIED DATE
   2017-01-18
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   DATAPOWER
   
   
 * FIXED COMPONENT ID
   DP1234567
   
   

APPLICABLE COMPONENT LEVELS
 * R752 PSY
   UP

---

[S2] (nas8N1021014.txt, CAUSE)
Title: IBM After Applying PTFs for 5733SC1, SSH/SFTP/SCP Connections to/from IBM i May Fail with Cipher Errors - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Applying PTFs to 5733SC1 (OpenSSH) can cause SSH/SFTP/SCP connections to fail with error messages in regards to not matching ciphers. This will only happen where the partner SSH server or client on the connection is running a very old version of the SSH / OpenSSH code. 

SYMPTOM
Errors on connection with "No matching cipher found", or "No matching MAC algorithm found", or occasionally "No matching kex algorithm found".


CAUSE
The following PTFs, or their supersedes, upgrade OpenSSH on the IBM i from an earlier release to 6.9p1: 

o R610 - SI57920 (1000)
o R710 - SI57762 (5317) 
o R720 - SI57771 (5310)

Important Note: The R710 and R720 PTFs are on a cumulative package; therefore, applying that package will also upgrade OpenSSH.

The previous release of OpenSSH on these releases was 6.6p1. In OpenSSH 6.7 and subsequent releases, changes were made to the default set of ciphers. The release notes at http://www.openssh.com/txt/release-6.7 [http://www.openssh.com/txt/release-6.7] state the following:

Changes since OpenSSH 6.6
=========================

Potentially-incompatible changes

* sshd(8): The default set of ciphers and MACs has been altered to
remove unsafe algorithms. In particular, CBC ciphers and arcfour*
are disabled by default.

The full set of algorithms remains available if configured
explicitly via the Ciphers and MACs sshd_config options.

If the SSH client/SSH server is older and does not yet support the safer ciphers and MACs, and wants to use one of the unsafe ciphers/MACs disabled by default, the connection will fail.

Issues have also been seen with Key Exchange Algorithms (kex) failing on a connection attempt.

NOTE : The upgrade to OpenSSH 6.9p1 was necessary in order to fix several published CVE vulnerabilities in the OpenSSH code and ensure PCI compliance.


ENVIRONMENT
OpenSSH 6.9p1 has the following algorithms available as default. This information is taken from the OpenSSH manual page [http://www.openbsd.org/cgi-bin/man.cgi/OpenBSD-current/man5/sshd_config.5?query=sshd_config&sec=5] for sshd_config: 

 

Ciphers

chacha20-poly1305@openssh.com, 
aes128-ctr,aes192-ctr,aes256-ctr, 
aes128-gcm@openssh.com,aes256-gcm@openssh.com 

 

MACs 

umac-64-etm@openssh.com,umac-128-etm@openssh.com, 
hmac-sha2-256-etm@openssh.com,hmac-sha2-512-etm@openssh.com, 
umac-64@openssh.com,umac-128@openssh.com, 
hmac-sha2-256,hmac-sha2-512 

 

KexAlgorithms 

curve25519-sha256@libssh.org, 
ecdh-sha2-nistp256,ecdh-sha2-nistp384,ecdh-sha2-nistp521, 
diffie-hellman-group-exchange-sha256, 
diffie-hellman-group14-sha1


RESOLVING THE PROBLEM
There are two potential solutions to this issue. From a security viewpoint, Option 1 must be preferred as it uses the secure algorithms and does not introduce back in unsafe algorithms. Unsafe means that security vulnerabilities have been found in the algorithms being used. Option 2 is recommended only as a stop-gap to allow time to upgrade the client or server software, and then you should remove the changes from the configuration file: 

1. Upgrade the SSH client/server to a version where it uses the safe algorithms in the default lists above. Refer to your SSH client/server provider for information on how to do this, and which version you will need. 

2. Modify the appropriate OpenSSH configuration file on the IBM i to add back in the unsafe algorithms required to have the client connect. 

If the IBM i is the SSH Server, modify the sshd_config file 

If the IBM i is the SSH Client, modify the ssh_config file 

The configuration file will be found in the following locations per release: 


V6R1 - /QOpenSys/QIBM/UserData/SC1/OpenSSH/openssh-3.8.1p1/etc/ 
V7R1 - /QOpenSys/QIBM/UserData/SC1/OpenSSH/openssh-4.7p1/etc/ 
V7R2+ - /QOpenSys/QIBM/UserData/SC1/OpenSSH/etc/ 

 

Using WRKLNK, locate the file, and select Option 2 (=Edit) against it. You will need to add in the appropriate keyword, specify the default algorithms that you still need it to use, and then add one or more of the unsafe algorithms (comma separated) to the end of the defaults. 

For example: 
[/support/docview.wss?uid=nas8N1021014&aid=1] [/support/docview.wss?uid=nas8N1021014&aid=1]

Take similar action if you need to add the MACs or KexAlgorithms keywords to the file.

The algorithm you add will still need to be one of the algorithms that the system supports. To get a list of all the supported algorithms, you can run the following from QSH or CALL QP2TERM:

ssh -Q cipher
ssh -Q mac
ssh -Q kex

If you want to create a comma separated list of all the supported algorithms to use with the appropriate keyword, you can run the following from QSH or CALL QP2TERM command line:

ssh -Q cipher | xargs echo | sed 's| |,|g'

Note this example is for ciphers; you should adjust accordingly for MAC or KexAlgorithms.




Cross reference information Segment Product Component Platform Version Edition Operating System IBM i 7.2 Operating System IBM i 7.1 Operating System IBM i 6.1

---

[S3] (swg1IT15721.txt, Overview)
Title: IBM IT15721: APPLIANCE MAY UNEXPECTEDLY RESTART WHEN BACKEND SFTP SERVER DELAYS ITS SSH CONNECTIONS TO THE DEVICE - United States

Text:
  FIXES ARE AVAILABLE
Fix packs for DataPower Service Gateway version 7.0 [http://www-01.ibm.com/support/docview.wss?uid=swg24037486]
Fix packs for DataPower B2B Appliance version 7.0 [http://www-01.ibm.com/support/docview.wss?uid=swg24037487]
Fix packs for DataPower Integration Appliance version 7.0 [http://www-01.ibm.com/support/docview.wss?uid=swg24037488]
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
 *  Appliance may unexpectedly restart when backend SFTP server
   delays  its SSH connections to the device.
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  Affected is SFTP backend connection.
   
   Appliance may experience an
   unexpected restart when it was not receiving a response via SSH
   from a backend server.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Fix is available in 7.0.0.15, 7.1.0.12, 7.2.0.9, 7.5.0.3 and
   7.5.1.2
   
   For a list of the latest fix packs available, please see:
   http://www-01.ibm.com/support/docview.wss?uid=swg21237631 [http://www-01.ibm.com/support/docview.wss?uid=swg21237631]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT15721
   
   
 * REPORTED COMPONENT NAME
   DTAPWR B2B APL
   
   
 * REPORTED COMPONENT ID
   DP905XB62
   
   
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
   2016-06-14
   
   
 * CLOSED DATE
   2016-09-07
   
   
 * LAST MODIFIED DATE
   2016-09-16
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

MODULES/MACROS
 *  None
   0-0
   
   
    
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   DTAPWR B2B APL
   
   
 * FIXED COMPONENT ID
   DP905XB62
   
   

APPLICABLE COMPONENT LEVELS
 * R750 PSY
   UP

---

[S4] (swg21450729.txt, RESOLVING THE PROBLEM)
Title: IBM DataStage Parallel Jobs Fail with errors on ssh_exchange_identification, rsh, or Section Leaders - United States

Text:
maxstartup sshd_config MaxStartups TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 DataStage request additional SSH connection handles but requests fails because of default SSH MaxStartups settings 

SYMPTOM
DataStage job fails or Configuration File check fails with one or more of the following errors: 

 * Message: ssh_exchange_identification: Connection closed by remote host 
 * Message: main_program: rsh issued, no response received 
 * Message: main_program: Unable to contact one or more Section Leaders.
   Probable configuration problem; contact Orchestrate system administrator. 
 * Message: main_program: The section leader on hostname died
   


RESOLVING THE PROBLEM
The operating system administrator should modify the SSH daemon configuration file, sshd_config, to allow more concurrent connections. For example on Linux: 
edit or vi the file: /etc/ssh/sshd_config 

Increase the value of MaxStartups. Make sure it is not commented out. The default is 10. 

#MaxStartups 10 

Uncomment and change to higher value 

MaxStartups 100 

Increase this parameter for additional simultaneous connections to avoid the errors above. DataStage will create one ssh connection per logical node in the configuration file for each job. To compute the estimated value : 

 MaxStartups = ( Number Of logical nodes in configuration file * Number of jobs running at once )

The SSH Daemon needs to be restarted after the configuration file is modified.

---

[S5] (swg1IV33729.txt, Overview)
Title: IBM IV33729: AFTER APPLYING INDIVIDUAL DRIVERS16 DRIVERS, OLDER DRIVERS12 DRIVERS ARE UNABLE TO FORM SSH1 CONNECTIONS WITH DEVICES. - United States

Text:
 SUBSCRIBE TO THIS APAR
By subscribing, you receive periodic emails alerting you to the status of the APAR, along with a link to the fix after it becomes available. You can track this item individually or track all items by product.

Notify me when this APAR changes.

Notify me when an APAR for this component changes.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  After applying individual Drivers16 drivers, older Drivers12
   drivers are unable to form SSH1 connections with devices.
   
   The UOWs fail with:
   
   19) Operation failed
   (com/mindbright/ssh/SSHAuthenticator.verifyKnownHosts(Ljava/secu
   rity/interfaces/RSAPublicKey;)Z)
   
   The following drivers were affected:
   
   cisco_router_37xx_c3745-ik9s-m-12.3-6_v12.03
   cisco_router_107xx_c10700-p-m-120-24.s1_v12.03
   cisco_router_36xx_c3600-ik903s-m-12.2_v12.03
   cisco_switch_65xx_7.4.3_v12.03
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * ITNCM customers using obsolete SmartModel Drivers.           *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * Version 12 Drivers may not properly support SSH              *
   * cisco_router_37xx_c3745-ik9s-m-12.3-6                        *
   * cisco_router_107xx_c10700-p-m-120-24.s1                      *
   * cisco_router_36xx_c3600-ik903s-m-12.2                        *
   * cisco_switch_65xx_7.4.3                                      *
   ****************************************************************
   * RECOMMENDATION:                                              *
   * Upgrade to Drivers 16 or later.                              *
   ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  Provided updated drivers.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV33729
   
   
 * REPORTED COMPONENT NAME
   N/C CONFIG MGR(
   
   
 * REPORTED COMPONENT ID
   5724Z3100
   
   
 * REPORTED RELEASE
   620
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2012-12-19
   
   
 * CLOSED DATE
   2012-12-20
   
   
 * LAST MODIFIED DATE
   2012-12-20
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   N/C CONFIG MGR(
   
   
 * FIXED COMPONENT ID
   5724Z3100
   
   

APPLICABLE COMPONENT LEVELS
 * R620 PSY
   UP
   
   
 * R630 PSY
   UP
   
   
 * R640 PSY
   UP

---

[S6] (swg1IV81310.txt, Overview)
Title: IBM IV81310: DISCOVERY CAN HANG WHEN IS RUN AGAINST TARGETS WITH OPENSSH 6.8 OR NEWER - United States

Text:
 SUBSCRIBE TO THIS APAR
By subscribing, you receive periodic emails alerting you to the status of the APAR, along with a link to the fix after it becomes available. You can track this item individually or track all items by product.

Notify me when this APAR changes.

Notify me when an APAR for this component changes.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Description
   Sometimes discovery hangs when several parallel SSH connections
   are created to the same target running OpenSSH 6.8, or newer.
   The problem is related to the fact that OpenSSH server can send
   MSG_GLOBAL_REQUEST before TADDM client sends MSG_CHANNEL_OPEN.
   The problem does not occur on older OpenSSH versions. It also
   does not occur when SSH connections are created sequentially.
   
   
    
   
   

LOCAL FIX
 *  n/A
   
   
    
   
   

PROBLEM SUMMARY
 *  Description
   Sometimes discovery hangs when several parallel SSH connections
   are created to the same target running OpenSSH 6.8, or newer.
   The problem is related to the fact that OpenSSH server can send
   MSG_GLOBAL_REQUEST before TADDM client sends MSG_CHANNEL_OPEN.
   The problem does not occur on older OpenSSH versions. It also
   does not occur when SSH connections are created sequentially.
   
   
    
   
   

PROBLEM CONCLUSION
 *  The fix for this APAR is contained in the following maintenance
   packages:
   | Fix Pack | 7.3.0-TIV-ITADDM-FP0003
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV81310
   
   
 * REPORTED COMPONENT NAME
   APP DEPENDENCY
   
   
 * REPORTED COMPONENT ID
   5724N5500
   
   
 * REPORTED RELEASE
   730
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2016-02-11
   
   
 * CLOSED DATE
   2016-02-29
   
   
 * LAST MODIFIED DATE
   2016-02-29
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   APP DEPENDENCY
   
   
 * FIXED COMPONENT ID
   5724N5500
   
   

APPLICABLE COMPONENT LEVELS
 * R730 PSY
   UP

---

[S7] (swg21974106.txt, Overview)
Title: IBM Late breaking updates to DataPower 7.5 documentation - United States

Text:
 NEWS

ABSTRACT
 

The version 7.5 documentation for IBM DataPower Gateway is not the latest available information. This document covers late breaking updates that are not in IBM Knowledge Center.

Last updated, October 2017.



CONTENT
The late breaking updates in this document apply to DataPower Gateway version 7.5 documentation. 







To access specific updates, click the appropriate link:  * Upgrade
 * 
 * Installation
 * 
 * GatewayScript
 * 
 * File management
 * 
 * Monitors

To view the change history of this document, see Change history


The corrections in the following sections apply to DataPower Gateway version 7.5 in IBM Knowledge Center.










Upgrade  * 
 *  Disabled diffie-hellman-group-exchange-sha1 and diffie-hellman-group1-sha1 algorithms by default. Disabled MD5-based MAC algorithms. Limited DH-GEX to 4096 bits for Cisco devices. 
 * 
 * 
 * enable-legacy-kex yes
 * 
 *  The enable-legacy-kex command for the SSH server profile in available in 7.5.2.0. The enable-legacy-kex command for the SSH client profile is available in 7.5.2.7. 
 * 
 * 
 *  Default cipher suites  * chacha20-poly1305@openssh.com (CHACHA20-POLY1305_AT_OPENSSH.COM)
    * 
    * aes128-ctr (AES128-CTR)
    * 
    * aes192-ctr (AES192-CTR)
    * 
    * aes256-ctr (AES256-CTR)
    * 
    * aes128-gcm@openssh.com (AES128-GCM_AT_OPENSSH.COM)
    * 
    * aes256-gcm@openssh.com (AES256-GCM_AT_OPENSSH.COM)
    * 
    * arcfour256 (ARCFOUR256)
    * 
    * arcfour128 (ARCFOUR128)
    * 
    * aes128-cbc (AES128-CBC)
    * 
    * 3des-cbc (3DES-CBC)
    * 
    * blowfish-cbc (BLOWFISH-CBC)
    * 
    * cast128-cbc (CAST128-CBC)
    * 
    * aes192-cbc (AES192-CBC)
    * 
    * aes256-cbc (AES256-CBC)
    * 
    * arcfour (ARCFOUR)
    * 
    * rijndael-cbc@lysator.liu.se (RIJNDAEL-CBC_AT_LYSATOR.LIU.SE)
   
   Default KEX algorithms  * curve25519-sha256@libssh.org
    * 
    * ecdh-sha2-nistp256
    * 
    * ecdh-sha2-nistp384
    * 
    * ecdh-sha2-nistp521
    * 
    * diffie-hellman-group-exchange-sha256
    * 
    * diffie-hellman-group14-sha1
   
   Default MAC algorithms  * umac-64-etm@openssh.com
    * 
    * umac-128-etm@openssh.com
    * 
    * hmac-sha2-256-etm@openssh.com
    * 
    * hmac-sha2-512-etm@openssh.com
    * 
    * hmac-sha1-etm@openssh.com
    * 
    * umac-64@openssh.com
    * 
    * umac-128@openssh.com
    * 
    * hmac-sha2-256
    * 
    * hmac-sha2-512
    * 
    * hmac-sha1
   
   
 * 
 * 
 *  The SSH client always initiates the banner exchange. During the SSH2 banner exchange, use CR+LF termination for the banner. The SSH client ignores any message from the SSH server until the banner exchange. 


Back to top










Installation  * 
 * show other-sensors
 * 
 * show sensors-other
 * 


Back to top










GatewayScript  * 
 * clear gatewayscript-cache path
 * 


Back to top










File management  * 
 *  isamwebroot local policyframework 


Back to top










Monitors  * 
 * type
 * 
 * block
 * 
 * shape
 * 
 * type command
 * 


Back to top









Change history 
Last modified: 30 October 2017.  * 30 October 2017: Added information about nonexisting block keyword for Message Filter Action type command. 
 * 19 October 2017: Added information about which directories you can create and remove subdirectories. 
 * 19 July 2016: Added data about the wrong command troubleshooting command in the installation documentation. 
 * 17 June 2016: Added data about the undocumented Global command. 
 * 22 March 2016: Created for 7.5.

Back to top
</untrusted_source_excerpts>
```
</details>

---

## `TRAIN_Q042` (unans=`False`, gold_pk=`None → None`, max4=`0.800 → 0.000`, accepted=`False`)

**Question:** Non-admin users cannot access webDAV filestore. What is the likely reason?

A non-admin user trying to access the webDAV filestore is unable to do so and they see the below exception in the portal logs:
Caused by: com.ibm.icm.da.DBAccessException: User id can not be null at com.ibm.icm.da.portable.connection.Logon.logon(Logon.java:159) at com.ibm.icm.da.portable.connection.ConnectionManager.logon(ConnectionManager.java:45) 

**Attempt 1 Rejected Answer:**
The likely reason is a **mismatched RDN in VMM and Portal PUMA configuration** [S1].  

When security is configured, the property `store.puma_default.user.fbadefault.filter` is not explicitly set in `WP PumaStoreService`. By default it uses `uid`, but for some LDAP types (such as Microsoft Active Directory) the user RDN is `cn`. This mismatch causes the user ID to be resolved as `null` during the ICM logon, producing the `DBAccessException: User id can not be null` error [S1].  

To resolve this, set `store.puma_default.user.fbadefault.filter` to the correct user RDN (for example, `cn`) in `WP PumaStoreService` through the WebSphere Integrated Solutions Console [S1].

**Attempt 2 Retry Answer:**
INSUFFICIENT_EVIDENCE: The provided excerpts do not contain enough information to determine the likely reason for the `DBAccessException: User id can not be null` when a non-admin user accesses the webDAV filestore. The closest excerpt [S2] addresses a webDAV filestore upload failure, but it is caused by insufficient permissions and produces a different error (`Bad Request`), not a null user ID. No excerpt explains the specific `User id can not be null` logon failure.

<details><summary>Attempt 2 Exact Source Excerpts</summary>

```text
<untrusted_source_excerpts>
[S1] (swg1PM39108.txt, Overview)
Title: IBM PM39108: JCR UPDATE FAILS IF PORTAL ADMINISTRATIVE ID UID NAME IS LONGER THAN 32CHARACTERS - United States

Text:
  FIXES ARE AVAILABLE
7.0.0.2 Download: WebSphere Portal and WCM V7.0 fix pack 2 [http://www-01.ibm.com/support/docview.wss?uid=swg24031676]
Fixes integrated in WebSphere Portal 7.0.0.1 & 7.0.0.2 Combined Cumulative Fixes [http://www-01.ibm.com/support/docview.wss?uid=swg24029452]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.

ERROR DESCRIPTION
 *  Update fails with the following exception (in this example,
   Oracle is
   the backend database but this could happen for any database):
   ======================
   Caused by: com.ibm.icm.ci.data.CDMContentException: Error while
   calling
   a function updateItems of PLS data manager.
   at
   com.ibm.icm.ci.data.impl.ContentExceptionMap.getMappedException
   (ContentE
   xceptionMap.java:76)
   at
   com.ibm.icm.ci.data.impl.dautils.PUpdateNodeImpl.persistUpdated
   Contents(
   PUpdateNodeImpl.java:977)
   at
   com.ibm.icm.ci.data.impl.ContentService.update(ContentService.j
   ava:420)
   at
   com.ibm.icm.ci.data.impl.ContentService.updateEvenIfLocked(Cont
   entServic
   e.java:378)
   at com.ibm.icm.jcr.NodeImpl.save(NodeImpl.java:2523)
   ... 38 more
   Caused by: com.ibm.icm.da.DBAccessException: ORA-12899: value
   too large
   for column "ICMADMIN"."ICMUT01013001"."LASTCHANGEDUSERID"
   (actual: 34,
   maximum: 32)
   Thread 1696294171 : n: ORA-12899: value too large for column
   "ICMADMIN"."ICMUT01013001"."LASTCHANGEDUSERID" (actual: 34,
   maximum: 32)
   at
   oracle.jdbc.driver.T4CTTIoer.processError(T4CTTIoer.java:440)
   at
   oracle.jdbc.driver.T4CTTIoer.processError(T4CTTIoer.java:396)
   at oracle.jdbc.driver.T4C8Oall.processError(T4C8Oall.java:837)
   at oracle.jdbc.driver.T4CTTIfun.receive(T4CTTIfun.java:290)
   at oracle.jdbc.driver.T4CTTIfun.doRPC(T4CTTIfun.java:191)
   at oracle.jdbc.driver.T4C8Oall.doOALL(T4C8Oall.java:523)
   ======================
   The LASTCHANGEUSERID column has a max length of 32 characters.

LOCAL FIX
 *  Edit icm.properties and use a Portal Administrative ID that is
   shorter
   than 32 characters for the "jcr.admin.uniquename" property,
   then
   reattempt the update.

PROBLEM SUMMARY
 *  Update fails with the following exception (in this example,
   Oracle is
   the backend database but this could happen for any database):
   ======================
   Caused by: com.ibm.icm.ci.data.CDMContentException: Error while
   calling
   a function updateItems of PLS data manager.
   at
   com.ibm.icm.ci.data.impl.ContentExceptionMap.getMappedException
   (ContentE
   xceptionMap.java:76)
   at
   com.ibm.icm.ci.data.impl.dautils.PUpdateNodeImpl.persistUpdated
   Contents(
   PUpdateNodeImpl.java:977)
   at
   com.ibm.icm.ci.data.impl.ContentService.update(ContentService.j
   ava:420)
   at
   com.ibm.icm.ci.data.impl.ContentService.updateEvenIfLocked(Cont
   entServic
   e.java:378)
   at com.ibm.icm.jcr.NodeImpl.save(NodeImpl.java:2523)
   ... 38 more
   Caused by: com.ibm.icm.da.DBAccessException: ORA-12899: value
   too large
   for column "ICMADMIN"."ICMUT01013001"."LASTCHANGEDUSERID"
   (actual: 34,
   maximum: 32)
   Thread 1696294171 : n: ORA-12899: value too large for column
   "ICMADMIN"."ICMUT01013001"."LASTCHANGEDUSERID" (actual: 34,
   maximum: 32)
   at
   oracle.jdbc.driver.T4CTTIoer.processError(T4CTTIoer.java:440)
   at
   oracle.jdbc.driver.T4CTTIoer.processError(T4CTTIoer.java:396)
   at oracle.jdbc.driver.T4C8Oall.processError(T4C8Oall.java:837)
   at oracle.jdbc.driver.T4CTTIfun.receive(T4CTTIfun.java:290)
   at oracle.jdbc.driver.T4CTTIfun.doRPC(T4CTTIfun.java:191)
   at oracle.jdbc.driver.T4C8Oall.doOALL(T4C8Oall.java:523)
   ======================
   The LASTCHANGEUSERID column has a max length of 32 characters.

---

[S2] (swg21691676.txt, CAUSE)
Title: IBM Error Installing IBM Stewardship Center - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 When I ran the InstallGovernanceApplication.sh install_configure_governance_apps step, the script produced the following error in the update_BPM_LoginCSS step: HostName:Port/mum/mycontenthandler/mm/dav/filestore/login/bspace/login.css null (Bad Request)



I have verified that the username and password are valid, and the user ID I specified had full admin rights on our Process Server. Why am I seeing this and how can I circumvent it? 

CAUSE
The error suggests that the user used by the installer does not have appropriate permission to update the webdav folder. Full Error Stack:
INFO: ssl.disable.url.hostname.verification.CWPKI0027I
Downloaded 1 resource from 
HostName:Port/mum/mycontenthandler/mm/dav/filestore/login/bspace/login.css
Exception in thread "main" Can't upload HostName:Port/mum/mycontenthandler/mm/dav/filestore/login/bspace/login.css null (Bad Request)
at org.apache.webdav.ant.Utils.makeBuildException(Utils.java:410)
at org.apache.webdav.ant.taskdefs.Put.uploadFile(Put.java:352)
at org.apache.webdav.ant.taskdefs.Put.execute(Put.java:167)
at com.ibm.mdm.bpm.integration.WebDavClient.main(WebDavClient.java:43)
BUILD FAILED
/opt/MDM/DataStewardshipAndGovernance/mdmg/install/scripts/build-bpmlogin.xml:38: Java returned: 1
Total time: 1 minute 27 seconds


ANSWER
The user that has permissions to be execute this interaction can be found in the WAS admin console as shown below: Just log in to the console, click on Resources->Resource Environment->Resource Environment Providers, select the Mashups_ConfigService and then select custom Properties. For convenience, then create a filter and search for MashupAdmin*, and you should see something like the following: 

[/support/docview.wss?uid=swg21691676&aid=1] [/support/docview.wss?uid=swg21691676&aid=1]


You will need to restart the server for it to take effect. After this the script should complete successfully.



PRODUCT ALIAS/SYNONYM
 Master Data Management
Reference Data Management
MDM Server
Physical MDM
Hybrid MDM
BPM

---

[S3] (swg21698162.txt, CAUSE)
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

[S4] (swg1PM16278.txt, Overview)
Title: IBM PM16278: USER INFORMATION IS READ INCORRECTLY ON DB2 FOR Z/OS WHEN PADIX=YES - United States

Text:
  FIXES ARE AVAILABLE
6.1.0.5 Download: WebSphere Portal and WCM V6.1.0 fix pack 5 [http://www-01.ibm.com/support/docview.wss?uid=swg24027475]
6.1.0.6 Download: WebSphere Portal and WCM V6.1.0 fix pack 6 [http://www-01.ibm.com/support/docview.wss?uid=swg24030970]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  For performance reasons DB2 for z/OS pads varying-length index
   columns (VARCHAR) with whitespace characters (blanks) if global
   subsystem parameter PADIX is set to YES. This results in user
   IDs read, which show trailing blanks in their IDs. Such IDs do
   not match the expected IDs and thus entitlements are not
   associated correctly.
   Since resources stored in the database domain "jcr" are
   identified by string values, such objects can be affected. An
   example of such an error can be this message:
   
   [6/10/10 15:40:30:256 CEST] 00000012 StorageApi E
   com.ibm.wps.policy.commands.StorageApi getPolicyRoot
   EJQAB0067E:
   An error occurred while getting the policy root.
   com.ibm.portal.WpsException:
   EJQAB0067E: An error occurred while getting the policy root.
   
   [...]
   Caused by: com.ibm.icm.jcr.access.AccessDeniedException: The
   requested
   operation violates one or more access constraints.
   [...]
   
   When tracing is enabled, the object ID of the corresponding
   resource is displayed:
   
   [ExtIDImpl '6QReDe3BP4MIH6M1E03Q8C6JC4JS47P9EC6J56PHPAJGPCOPDC6J
   
   161JP02G0401802G0401802G0401802G0401802G0401802G0401802G0'
   [cebe46804bf229999ff19f5af87ff0af
   / ICM_CONTENT, Domain: [Domain: jcr]]
   
   Usually there should be only one (1) blank before the slash
   character (/).
   
   
    
   
   

LOCAL FIX
 *  n/a
   
   
    
   
   

PROBLEM SUMMARY
 *  For performance reasons DB2 for z/OS pads varying-length
   index columns (VARCHAR) with whitespace characters (blanks) if
   global subsystem parameter PADIX is set to YES. This results in
   user IDs read, which show trailing blanks in their IDs. Such IDs
   do not match the expected IDs and thus entitlements are not
   associated correctly.
   
   Since resources stored in the database domain "jcr" are
   identified by string values, such objects can be affected. An
   example of such an error can be this message:
   
      [6/10/10 15:40:30:256 CEST] 00000012 StorageApi E
   com.ibm.wps.policy.commands.StorageApi getPolicyRoot EJQAB0067E:
   An error occurred while getting the policy root.
      com.ibm.portal.WpsException:
         EJQAB0067E: An error occurred while getting the policy
   root.
         [...]
      Caused by: com.ibm.icm.jcr.access.AccessDeniedException: The
   requested
         operation violates one or more access constraints.
         [...]
   
   When tracing is enabled, the object ID of the corresponding
   resource is displayed:
   
      [ExtIDImpl
   '6QReDe3BP4MIH6M1E03Q8C6JC4JS47P9EC6J56PHPAJGPCOPDC6J161JP02G040
   1802G0401802G0401802G0401802G0401802G0401802G0'
   [cebe46804bf229999ff19f5af87ff0af
   / ICM_CONTENT, Domain: [Domain: jcr]]
   
      Usually there should be only one (1) blank before the slash
   character (/).
   
   
    
   
   

PROBLEM CONCLUSION
 *  Modify indexes on varying-length columns (VARCHAR) to explicitly
   prohibit padding with blank characters by specifying clause NOT
   PADDED.
   
   
   Failing Module(s):
      Database
   
   Affected Users:
      All users
   
   Version Information:
       Portal Version(s): 6.1.0.1
        Pre-Requisite(s): PK88425 [http://www-01.ibm.com/support/docview.wss?uid=swg1PK88425]
         Co-Requisite(s): ---
   
   PM16278 is also part of Cumulative Fix 06 for Portal
   6.1.0.3/6.1.5.0.
   
   The fix is available from Fix Central:
   
   http://www.ibm.com/eserver/support/fixes/fixcentral/swgquickorde
   r?apar=PM14900&productid=WebSphere%20Portal&brandid=5 [http://www.ibm.com/eserver/support/fixes/fixcentral/swgquickorder?apar=PM14900&productid=WebSphere%20Portal&brandid=5]
   
   You may need to type or paste the complete address into your Web
   browser.
   
   Thanks and regards.
   
   Platform Specific:
      This fix applies to all platforms.
   
   A fix is available from Fix Central:
   
   http://www.ibm.com/eserver/support/fixes/fixcentral/swgquickorde
   r?apar=PM16278&productid=WebSphere%20Portal&brandid=5 [http://www.ibm.com/eserver/support/fixes/fixcentral/swgquickorder?apar=PM16278&productid=WebSphere%20Portal&brandid=5]
   
   You may need to type or paste the complete address into your Web
   browser.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PM16278
   
   
 * REPORTED COMPONENT NAME
   WEBSPHERE PORTA
   
   
 * REPORTED COMPONENT ID
   5724E7600
   
   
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
   2010-06-10
   
   
 * CLOSED DATE
   2010-07-20
   
   
 * LAST MODIFIED DATE
   2010-07-20
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   WEBSPHERE PORTA
   
   
 * FIXED COMPONENT ID
   5724E7600
   
   

APPLICABLE COMPONENT LEVELS
 * R61A PSY
   UP
   
   
 * R61C PSY
   UP

---

[S5] (swg1PK74589.txt, ERROR DESCRIPTION)
Title: IBM PK74589: SCHEMA NAME  JCR   IS HARDCODED AND CANNOT BE CHANGED IF DB     TRANSFER - United States

CREATEUSERID CHAR(32) NOT
   NULL,LASTCHANGEDTS TIMESTAMP NOT NULL,LASTCHANGEDUSERID CHAR(32)
   NOT
   NULL, PRIMARY KEY (COMPKEY), UNIQUE (COMPONENTID,VERSIONID)) IN
   .ICMLFQ32
         [java]    at
   com.ibm.db2.jcc.c.ig.executeQuery(ig.java:508)
         [java]    at
   com.ibm.icm.da.portable.common.sql.PStatement.executeQuery(PStat
   ement.ja
   va:96)
         [java]    at
   com.ibm.icm.da.portable.connection.Logon.getSysControl(Logon.jav
   a:73)
         [java] Error during statement execution!
         [java]    at
   com.ibm.icm.da.portable.connection.Logon.logon(Logon.java:143)
         [java] com.ibm.db2.jcc.c.SqlException: DB2 SQL error:
   SQLCODE:
   -104, SQLSTATE: 42601, SQLERRMC: .;DATABASE <IDENTIFIER>
         [java]    at
   com.ibm.icm.da.portable.connection.ConnectionManager.logon(Conne
   ctionMan
   ager.java:48)
         [java]    at com.ibm.db2.jcc.c.ig.e(ig.java:1685)
         [java]    at com.ibm.db2.jcc.c.ig.b(ig.java:1212)
         [java]    at com.ibm.db2.jcc.b.kb.i(kb.java:225)
         [java]    at
   com.ibm.wps.config.IcmzosTables.obtainConnection(IcmzosTables.ja
   va:488)
         [java]    at
   com.ibm.wps.config.IcmzosTables.discoverDatabaseName(IcmzosTable
   s.java:3
   97)
         [java]    at com.ibm.db2.jcc.b.kb.b(kb.java:50)
         [java]    at com.ibm.db2.jcc.b.w.b(w.java:36)
         [java]    at com.ibm.db2.jcc.b

---

[S6] (swg21685285.txt, RESOLVING THE PROBLEM)
Title: IBM Commands taking a long time - United States

Text:
CWWIM2008E TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 SystemOut.log file reported the following:
CWWIM2008E The principal 'AnonymousUser' is not authorized to perform the operation 'GET PersonAccount' on 'uid=OMERS\XXXXXXX,o=twaLocalOS' 0000003b exception E
com.ibm.websphere.wim.security.authz.AccessException 

RESOLVING THE PROBLEM
Problem solved by removing LocalOS from the repository and configuring for LDAP. Fresh install uses LocalOS. The system was a member of an Active Directory domain and the user was a domain user. WebSphere uses older APIs with the localOS setting.

---

[S7] (swg1PK47872.txt, Overview)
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
</untrusted_source_excerpts>
```
</details>

---

## `TRAIN_Q121` (unans=`False`, gold_pk=`5 → None`, max4=`0.693 → 0.000`, accepted=`False`)

**Question:** ncp_poller failed with Out-of-memory in ITNM 3.9 FP4+IF1. What went wrong?.



ncp_poller is failed with out-fo-memory even if we have ITNM 3.9 FP4+IF1 latest FP

2016-04-11T03:02:09: Fatal: F-RIV-002-014: [31869t] CRivError.cc(386) Out-of-memory - This process has run out of memory or exceeded the operating system memory limit for a 32 bit application - You must take action to reduce the amount of data this application is having to process new handler called

How to resolve this issue?.


**Attempt 1 Rejected Answer:**
The `ncp_poller` out-of-memory (OOM) failure is caused by the poller buffering poll data in an in-memory queue when it cannot store that data to the database fast enough. This occurs during prolonged database outages or when the collection rate exceeds the storage rate. The buffer grows until the process exhausts the operating system memory limit for a 32‑bit application, producing the fatal `F-RIV-002-014` error [S1].

The memory limit itself depends on the platform: 4 GB per process on Linux and Solaris, 2 GB on zLinux, 3.25 GB on AIX, and 2 GB on Windows 32/64‑bit [S2]. The error message explicitly states the process has “exceeded the operating system memory limit for a 32 bit application,” which matches these limits.

Even though you are on ITNM 3.9 FP4+IF1, which includes the fix from APAR IV43870 (FP0004) that offloads poll data to a flat file when the poller cannot keep up with database writes [S1], the OOM can still occur if:
- The flat file itself cannot keep up with the incoming data volume,
- The database connection remains unavailable or too slow,
- The collection rate is still excessively high, or
- The process is running on a platform with a lower memory ceiling (e.g., Windows 2 GB) [S2].

To resolve the issue, take the following actions based on the provided evidence:

1. **Maintain the database connection and reduce the rate of storing poll data** – this is the local fix recommended in APAR IV43870 [S1].
2. **Reduce the volume of data and spread monitoring between agents** – if the `KNP_POLL_DATA_COLLECTION` table is not being cleared, configure the Tivoli Enterprise Monitoring Agent (TEMA) to migrate 1000 rows at a time, stop/start `ncp_poller` and the TEMA, and verify the history file is being updated [S4].
3. **Distribute polling across multiple pollers** – register an additional poller and create a new agent instance against it, then define a subset of policies to use the new poller [S4].
4. **Collect diagnostic data** to categorize the memory usage – audit the poller’s memory usage over time, capture statistics on the number of monitors configured, and gather configuration/log files. Use `ncp_oql` queries against the `SnmpPoller` service to assess the load [S3].

If you need to increase the poller’s throughput, note that the default thread pool is 100 threads, and you can raise it by uncommenting and modifying `BatchExtraThreads` in `$NCHOME/etc/precision/NcPollerSchema.cfg` [S5]. However, this is not a direct fix for the OOM; it may increase memory consumption and should be considered only after addressing the storage bottleneck.

**Attempt 2 Retry Answer:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts describe a known ncp_poller memory growth issue caused by database disconnection, fixed in FP4 [S1], and a RedHat6 malloc-related out-of-memory issue for the discovery process [S4], but neither specifically addresses ncp_poller failing with out-of-memory on ITNM 3.9 FP4+IF1. Missing: a documented APAR/technote for ncp_poller OOM on FP4+IF1, or confirmation of the OS/platform and whether the RedHat6 MALLOC_ARENA_MAX workaround applies to ncp_poller.

<details><summary>Attempt 2 Exact Source Excerpts</summary>

```text
<untrusted_source_excerpts>
[S1] (swg1IV50786.txt, Overview)
Title: IBM IV50786: NCP_POLLER STOPS WORKING AFTER NCIM RESTARTS - United States

Text:
  FIXES ARE AVAILABLE
IBM Tivoli Network Manager IP 3.9.0 Fix Pack 4, 3.9.0-TIV-ITNMIP-FP0004 [http://www-01.ibm.com/support/docview.wss?uid=swg24034724]
IBM Tivoli Network Manager IP Edition 3.9.0 Fix Pack 5, 3.9.0-TIV-ITNMIP-FP0005 [http://www-01.ibm.com/support/docview.wss?uid=swg24037809]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  ITNM 3.9 FP3 on AIX with NCIM on mysql 5.1
   ncp_poller memory consumption is increasing indefinately until
   it stops working.
   This can be seen in the ncp_poller debug logs from the memory
   usage messages:
   
   Debug: D-MOM-001-051: [1t] Generating heartbeat: memory usage:
   110731264 bytes
   Debug: D-MOM-001-051: [1t] Generating heartbeat: memory usage:
   110735360 bytes
   Debug: D-MOM-001-051: [1t] Generating heartbeat: memory usage:
   110739456 bytes
   Debug: D-MOM-001-051: [1t] Generating heartbeat: memory usage:
   110743552 bytes
   
   
    
   
   

LOCAL FIX
 *  N/A
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * ITNM users that perform heavy polling                        *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * When database was disconnected the Poller would not always   *
   * reconnect                                                    *
   ****************************************************************
   * RECOMMENDATION:                                              *
   * | fix pack | 3.9.0-ITNMIP-FP0004                             *
   ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  poller was changed to reconnect upon database outage
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV50786
   
   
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
   2013-10-16
   
   
 * CLOSED DATE
   2013-11-21
   
   
 * LAST MODIFIED DATE
   2013-11-21
   
   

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

---

[S2] (swg21573002.txt, CAUSE)
Title: IBM Polling not working - United States

Text:
CNcpOracleSth.cc line 381: (Error 3135) ORA-03135: connection lost contact; ncpolldata; ncp_poller TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Poll policies take a long time to update in GUI when enabling them and sometimes they don't become enabled. Other times they become enabled after some time but then there is no polling of discovered devices. 

SYMPTOM
The following errors can be seen in the ncp_model.log with debug 4 enabled: 

2011-11-01T17:38:56: Warning: W-RIV-002-206: [3954944912t] CPollDataPruner.cc(444) A database 'execute' operation has failed : CNcpOracleSth.cc line 381: (Error 3135) ORA-03135: connection lost contact
Process ID: 18463
Session ID: 139 Serial number: 43722
( statement: ' SELECT COUNT(POLLTIME) AS ROW_COUNT FROM pollData' )
2011-11-01T18:38:56: Warning: W-DB-001-014: [3954944912t] Disconnection state '3114' detected
2011-11-01T18:38:56: Warning: W-DB-001-002: [3954944912t] DB connection to 'ncpolldata' lost
2011-11-01T18:38:56: Information: I-DB-001-003: [3954944912t] Successfully reconnected to DB 'ncpolldata'
2011-11-01T19:54:22: Warning: W-RIV-002-206: [3954944912t] CPollDataPruner.cc(444) A database 'execute' operation has failed : CNcpOracleSth.cc line 381: (Error 3135) ORA-03135: connection lost contact

&

2011-11-15T20:14:44: Information: I-DB-001-003: [3952151440t] 
Successfully reconnected to DB 'ncim' 
2011-11-15T20:14:44: Warning: W-RIV-002-128: [3952151440t] 
CSqlTableCopier.cc(104) Cannot synchronise record - insert failed. 
Record is { 
ENTITYID=32753, 
ACCESSIPADDRESS='10.111.128.35' 
} 
2011-11-15T20:14:44: Warning: W-RIV-002-206: [3952151440t] 
CPollDataMgr.cc(787) A database 'execute' operation has failed : 
CNcpOracleSth.cc line 381: (Error 2291) ORA-02291: integrity constraint 


CAUSE
Firewall between ITNM and Oracle is set to kill any idle connections every 15 mins. Ncp_poller gets disconnected from ncpolldata db and then reconnects but is not able to fully recover so there is essentially no connection to ncpolldata.


ENVIRONMENT
ITNM 3.9 and NCIM on remote Oracle server. 

APAR IZ89825 which is supposed to be included in FP1 seemed to be the key issue here as this appeared to be issue with ncp_poller not reconnecting. However, the changes in IZ89825 were backported to 3.9 GA version and we can actually see ncp_poller reconnecting to ncpolldata.


RESOLVING THE PROBLEM
Turn on sqlnet.expire_time parameter to set a time interval, in minutes, to determine how often a probe should be sent verifying that client/server connections are active. 


To set up this feature you can simply edit a sqlnet.ora file. You can do so by following these steps:

Set ORACLE_HOME to 
/opt/IBM/tivoli/netcool/platform/linux2x86/oracleInstantClient11.1 

then create a directory structure: 

mkdir -p $ORACLE_HOME/network/admin 

In there place the file sqlnet.ora with the following contents: 

SQLNET.EXPIRE_TIME = 10 

(the expire time setting will need to be less than the firewall setting)

---

[S3] (swg1IV19812.txt, Overview)
Title: IBM IV19812: IN 3.9 FP1, SOME STITCHERS ARE CAUSING DISCO TO RUN OUT OF AVAILABLE MEMORY - United States

Text:
  FIXES ARE AVAILABLE
IBM Tivoli Network Manager IP 3.9.0 Fix Pack 3, 3.9.0-TIV-ITNMIP-FP0003 [http://www-01.ibm.com/support/docview.wss?uid=swg24033501]
IBM Tivoli Network Manager IP 3.9.0 Fix Pack 4, 3.9.0-TIV-ITNMIP-FP0004 [http://www-01.ibm.com/support/docview.wss?uid=swg24034724]
IBM Tivoli Network Manager IP Edition 3.9.0 Fix Pack 5, 3.9.0-TIV-ITNMIP-FP0005 [http://www-01.ibm.com/support/docview.wss?uid=swg24037809]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  This APAR is created as AE/MDV APAR with "MDVPARTL" class
   The memory leak fix made in 3.9 FP1 APAR  IV11558 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV11558] was not
   complete fix.
   
   .| MDVPARTL 3.9.0-TIV-ITNMIP-FP0001 |
   
   After installing FixPack 1 for ITNM 3.9, disco memory usage
   increased to the point that the process cored. The number of
   entities is below our suggested limitation of 250k. The greater
   part of the memory usage is occurring in the stitching phase.
   
   
    
   
   

LOCAL FIX
 *  N/A
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * ITNM 3.9 Release                                             *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * SOME STITCHERS ARE CAUSING DISCO TO RUN OUT OF               *
   * AVAILABLE MEMORY                                             *
   ****************************************************************
   * RECOMMENDATION:                                              *
   * fix pack | 3.9.0-ITNMIP-FP0002                               *
   ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  Added a switch to stitcher so that  you can select between
   faster operation with more memory use or slower with minimal
   memory use.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV19812
   
   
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
   2012-04-17
   
   
 * CLOSED DATE
   2012-05-22
   
   
 * LAST MODIFIED DATE
   2012-05-22
   
   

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

---

[S4] (swg21681223.txt, CAUSE)
Title: IBM Increased memory usage of Discovery process running on RedHat6 - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Discovery process using more memory when running on RedHat6.x Operating System and eventually fails with Out-Of-Memory error - how to fix it? 

SYMPTOM
$NCHOME/log/precision/ncp_disco.DOMAIN.log & trace file contains following: 

2014-07-25T13:14:33: Fatal: F-RIV-002-014: [17628016t] CRivHashStore.cc(729) Out-of-memory - This process has run out of memory or exceeded the operating system memory limit for a 32 bit application - You must take action to reduce the amount of data this application is having to process


CAUSE
RedHat6 new feature of dynamic memory allocation(malloc)



RESOLVING THE PROBLEM
Disable Red Hat 6.x OS new dynamic memory allocation behavior for ITNM. 


If you look at the release notes for Red Hat 6 - it says:

https://access.redhat.com/documentation/en-US/Red_Hat_Enterprise_Linux/6/html-single/6.0_Release_Notes/ [https://access.redhat.com/documentation/en-US/Red_Hat_Enterprise_Linux/6/html-single/6.0_Release_Notes/]

An enhanced dynamic memory allocation (malloc) behavior enabling higher scalability across many sockets and cores. This is achieved by assigning threads their own memory pools and by avoiding locking in some situations. The amount of additional memory used for the memory pools (if any) can be controlled using the environment variables MALLOC_ARENA_TEST and MALLOC_ARENA_MAX. MALLOC_ARENA_TEST specifies that a test for the number of cores is performed once the number of memory pools reaches this value. MALLOC_ARENA_MAX sets the maximum number of memory pools used, regardless of the number of cores.

So what can mean for a highly multi threaded application like ITNM is that, each thread is given its own memory pool instead of sharing just one as would have happened in earlier releases of Red Hat. By setting an environment variable MALLOC_ARENA_MAX variable to 1, we default back to the original behavior of having a single memory pool shared by all threads.

Its best to define the variable under $NCHOME/precision/bin/ncp_common which gets called by every binary of ITNM. You can add below line at the bottom of ncp_common and restart ITNM to be effective:
MALLOC_ARENA_MAX=1 ; export MALLOC_ARENA_MAX

 

PRODUCT ALIAS/SYNONYM
 RedHat6
Discovery Out-of-Memory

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

---

[S6] (swg1IV24247.txt, Overview)
Title: IBM IV24247: OUT OF MEMORY FATAL ERROR WHEN RUNNING DISCO - United States

Text:
  FIXES ARE AVAILABLE
IBM Tivoli Network Manager IP 3.9.0 Fix Pack 3, 3.9.0-TIV-ITNMIP-FP0003 [http://www-01.ibm.com/support/docview.wss?uid=swg24033501]
IBM Tivoli Network Manager IP 3.9.0 Fix Pack 4, 3.9.0-TIV-ITNMIP-FP0004 [http://www-01.ibm.com/support/docview.wss?uid=swg24034724]
IBM Tivoli Network Manager IP Edition 3.9.0 Fix Pack 5, 3.9.0-TIV-ITNMIP-FP0005 [http://www-01.ibm.com/support/docview.wss?uid=swg24037809]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Seeing out of memory Fatal error below. Discovery has never
   completed before on this server.
   
   Out-of-memory - This process has run out of
   memory or exceeded the operating system memory limit for a 32
   bit application - You must take action to reduce the amount of
   data this application is having to process new handler called
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * All ITNM 3.9 Users.                                          *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * The issue was that due to a discovery configuration error (  *
   * invalid NAT gateway ) the discovery was doing a full         *
   * discovery every 90 seconds. This resulted in a lot of        *
   * disco.profilingData entries which summarize each of those    *
   * discoveries. The table used to store the profilingData (     *
   * disco.profilingData ) was leaking memory every time data was *
   * retrieved from it. Unfortunately when the discovery status   *
   * GUI is activated it requests all the data from this table    *
   * every 20 seconds.The problem can be easily seen by starting  *
   * up a discovery process with multiple profilingData entries   *
   ****************************************************************
   * RECOMMENDATION:                                              *
   * | fix pack | 3.9.0-ITNMIP-FP0002                             *
   ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  Fix the memory leak  in the stitcher and GUI.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV24247
   
   
 * REPORTED COMPONENT NAME
   NC/PREC DISCOVY
   
   
 * REPORTED COMPONENT ID
   5724O52DS
   
   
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
   2012-07-03
   
   
 * CLOSED DATE
   2012-07-18
   
   
 * LAST MODIFIED DATE
   2012-07-18
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   NC/PREC DISCOVY
   
   
 * FIXED COMPONENT ID
   5724O52DS
   
   

APPLICABLE COMPONENT LEVELS
 * R390 PSN
   UP
   
   
 * R390 PSY
   UP
</untrusted_source_excerpts>
```
</details>

---

## `TRAIN_Q473` (unans=`False`, gold_pk=`2 → None`, max4=`0.529 → 0.000`, accepted=`False`)

**Question:** Why Summarization and pruning are failing with SQL Error Code = -4220 on AIX_LPAR table?

Summarization and pruning are failing with SQL Error Code = -4220 on AIX_LPAR table.  What's the fix?


**Attempt 1 Rejected Answer:**
SQL Error Code **-4220** is a JCC driver error that occurs when the driver tries to convert character data from the database code page (e.g., UTF-8) to Java characters and encounters a byte sequence that is not valid in that code page. The underlying exception is typically `java.nio.charset.MalformedInputException` or `java.io.CharConversionException` [S1][S2][S4]. This is commonly seen after moving to JRE 1.8+, because Java 8’s NIO decoder is stricter and rejects byte sequences that were previously accepted [S1][S3][S4].

In the summarization/pruning context, the agent queries character columns in the `AIX_LPAR` table. If any of those columns contain invalid UTF-8 data — for example, data inserted via raw byte values or via IMPORT/LOAD without the correct `codepage=x` modifier — the JCC driver throws **-4220** [S2].

**Fix / workaround:**

1. **Identify the invalid bytes** using the `HEX` function, e.g.:
   ```sql
   SELECT HEX(col1) FROM AIX_LPAR
   ```
   [S2][S4]

2. **Correct the invalid data** by updating it with a valid UTF-8 character string [S2].

3. If the invalid data cannot be fixed immediately, set the JCC configuration property:
   ```
   db2.jcc.charsetDecoderEncoder=3
   ```
   This makes the driver return the Unicode REPLACEMENT CHARACTER (U+FFFD) instead of throwing the exception [S2][S3][S4]. This property is supported in JCC driver versions from DB2 LUW 9.5 FP8 / 9.7 FP5 and all DB2 10.1+ releases [S2].

4. For **IBM JDK 8**, you can also set:
   ```
   db2.jcc.alternateUTF8Encoding=1
   ```
   to use the `UTF8J` encoding and avoid the `MalformedInputException`. Note that this works only with IBM JDK, not Oracle JDK [S1].

**Attempt 2 Retry Answer:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. Specifically, no excerpt addresses SQL Error Code = -4220 in the context of Summarization and Pruning on the AIX_LPAR table. The only -4220 reference ([S5]) concerns CLOB data retrieval with the DB2 JCC driver, not Summarization and Pruning on AIX_LPAR. No fix for this specific error/table combination is provided.

<details><summary>Attempt 2 Exact Source Excerpts</summary>

```text
<untrusted_source_excerpts>
[S1] (swg1IV75908.txt, Overview)
Title: IBM IV75908: THE SUMMARIZATION AND PRUNING AGENT FAILS IN SUMMARIZING HISTORICAL DATA FOR THE UNIX OS AGENT "UNIX MEMORY" ATTRIBUTE GR - United States

Text:
  FIXES ARE AVAILABLE
IBM Tivoli Monitoring: Unix(R) OS Agent 6.3.0.5-TIV-ITM_UNIX-IF0002 [http://www-01.ibm.com/support/docview.wss?uid=swg24041168]
IBM Tivoli Monitoring 6.3.0 Fix Pack 6 (6.3.0-TIV-ITM-FP0006) [http://www-01.ibm.com/support/docview.wss?uid=swg24040390]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  The Summarization and Pruning agent fails in adding new columns
   to the
    summarized historical tables for the Unix Memory group. This
   occurs
    because the existing tables are defined in the 4K DB2
   tablespace and
    the addition of memory attributes to the 6.30 FP5 UNIX OS agent
   makes
    these tables exceed such limit.
   
   Affected Platforms / Versions:
    This issue affects only the 6.30 FP5 version.
   
   Diagnostics:
    The following error messages show up in the Summarization and
   Pruning
    RAS1 log at the default tracing level:
   
     == 16092 t=work2 SQL IN ERROR :
        statement name     : Unix_Memory_H.Alt1
        SQL                : ALTER TABLE "ITMUSER"."Unix_Memory_H"
   ADD
                             "AVG_MR" DECIMAL (31, 2)
        template SQL       :
     == 16093 t=work2 SQLException occured. SQL State = 54010 , SQL
   Error
                                  Code = -670
     == 16094 t=work2 com.ibm.db2.jcc.am.SqlException: The
   statement failed
        because the row size of the resulting table would have
   exceeded the
        row size limit. Limit: "4005". Table space: "USERSPACE1"..
        SQLCODE=-670,
   
   Initial Impact:
    Medium, cannot retrieve data from summarized historical Unix
   Memory
    tables after the upgrade to 6.30 FP5
   
   Additional Keywords:
    UNIXMEM,IV67315 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV67315]
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  Missing summarized historical data for the "Unix Memory"
   attribute group after upgrade to 6.30 FP5
   
   
   After the upgrade to 6.30 FP5 the Summarization and Pruning
   Agent starts failing to add new rows to the hourly, daily,
   weekly, monthly, quarterly and yearly summarized tables for the
   "Unix Memory" attribute group in a DB2 Data Warehouse.  This is
   because of new columns added to these tables' definitions that
   make their size cross the DB2 legacy 4Kb limit.
   
   
    
   
   

PROBLEM CONCLUSION
 *  New DB2 sql scripts are provided as part of the UNIX OS Agent
   support files on the Tivoli Enterprise Portal Server to move
   these tables into the 8Kb tablespace.
   
   
   Install Actions:
   There are a set of new SQL scripts named kux_63migr_Memory_*.sql
   which will be located on the portal sever.  These files need
   to be copied to the Warehouse server and run using the steps
   documented in the Procedure section for the "System"
   summarized tables in the Appendix A "Upgrading your warehouse
   for primary key and tablespace changes" of the UNIX OS Agent
   Reference Guide.
   
   If the files are not found on the portal server, they can be
   obtained via the technote:
   http://www.ibm.com/support/docview.wss?uid=swg21964406 [http://www.ibm.com/support/docview.wss?uid=swg21964406]
   
   
   
   The fix for this APAR will be contained in the following
   maintenance packages:
   
   | FixPack    | 6.3.0-TIV-ITM-FP0006
   | InterimFix | 6.3.0.5-TIV-ITM_UNIX-IF0002
   | InterimFix | 6.3.0.5-TIV-ITM_UNIX-IF0003
   | InterimFix | 6.3.0.5-TIV-ITM_UNIX-IF0004
   | InterimFix | 6.3.0.5-TIV-ITM_UNIX-IF0005
   | InterimFix | 6.3.0.5-TIV-ITM_UNIX-IF0006
   | InterimFix | 6.3.0.5-TIV-ITM_UNIX-IF0007
   
   
    
   
   

TEMPORARY FIX
 *  Download and run the required DB2 sql scripts
   from the following technote:
   http://www.ibm.com/support/docview.wss?uid=swg21964406 [http://www.ibm.com/support/docview.wss?uid=swg21964406]
   
   
    
   
   

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV75908
   
   
 * REPORTED COMPONENT NAME
   ITM AGENT UNIX
   
   
 * REPORTED COMPONENT ID
   5724C040U
   
   
 * REPORTED RELEASE
   630
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2015-08-12
   
   
 * CLOSED DATE
   2015-09-29
   
   
 * LAST MODIFIED DATE
   2017-04-19
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   ITM AGENT UNIX
   
   
 * FIXED COMPONENT ID
   5724C040U
   
   

APPLICABLE COMPONENT LEVELS
 * R630 PSY
   UP
   
   
 * R610 PSN
   UP
   
   
 * R620 PSN
   UP
   
   
 * R621 PSN
   UP
   
   
 * R622 PSN
   UP
   
   
 * R623 PSN
   UP

---

[S2] (swg1IV71251.txt, Overview)
Title: IBM IV71251: MISSING INFO IN READMES OF INTERIM FIXES AND FIXPACKS CONTAINING APAR IV51784 - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  READMEs of interim fixes and fixpacks containing UNIX OS agent
   APAR IV51784 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV51784] do not warn about the need of running the DB2
   tablespace upgrade SQL scripts. This is necessary because of a
   set of new attributes introduced by this APAR into the System
   attribute group that make the warehouse tables for this group
   cross the 4k tablespace boundary.
   
   
   Affected Platforms / Versions:
   This issue affects UNIX OS Agent 6.22 FP9 IF6 and IF7, 6.23 FP5
   and 6.30 FP3
   
   Diagnostics: Errors in Summarization & Pruning agent like this
   one:
   
     SQL                : ALTER TABLE "ITMUSER"."System_H" ADD
   "LAT_System_Software_Version" VARCHAR (96)
     template SQL       :
   == 11154 t=work2 SQLException occured. SQL State = 54010 , SQL
   Error Code = -670
   == 11155 t=work2 com.ibm.db2.jcc.am.SqlException: The row
   length of the table exceeded a limit of "4005" bytes. (Table
   space "USERSPACE1".).
   
   Initial Impact:
   High, summarized System tables in the warehouse are empty
   
   Additional Keywords: UNIXOS
   
   
    
   
   

LOCAL FIX
 *  Run the kux_61migr_System_NN.sql scripts as described in:
   "Appendix A. Upgrading for warehouse summarization" of the UNIX
   OS Agent User's Guide.
   
   
    
   
   

PROBLEM SUMMARY
 *  Problem Description: Missing information related to warehouse
    upgrade SQL scripts in APAR IV51784 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV51784]
   
   Problem/Problem Summary:
    There is the need of running the DB2 tablespace upgrade SQL
    scripts before applying APAR IV51784 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV51784]. This is necessary
    because of a set of new attributes introduced by this APAR
    into the KUX System attribute group that make the summarized
    warehouse tables for this group cross the 4k tablespace
    boundary. This is not documented in the APAR text, nor in the
    Interim Fixes that contain it.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Document type: Technote
   Document locations:
       http://www-01.ibm.com/support/docview.wss?uid=swg24037446 [http://www-01.ibm.com/support/docview.wss?uid=swg24037446]
       http://www-01.ibm.com/support/docview.wss?uid=swg24038004 [http://www-01.ibm.com/support/docview.wss?uid=swg24038004]
       http://www-01.ibm.com/support/docview.wss?uid=swg1IV51784 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV51784]
   Document names: IBM(R) Tivoli(R) Monitoring: UNIX(R) OS Agent
                                    6.2.2.9-TIV-ITM_UNIX-IF0006
                   IBM(R) Tivoli(R) Monitoring: UNIX(R) OS Agent
                                    6.2.2.9-TIV-ITM_UNIX-IF0007
                   IV51784 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV51784]: RFE 36694 MODIFY ZOMBIE PROCESSES
                                      CALCULATION METHOD
   Chapter: n/a
   Page number(s): n/a
   Detail of the change: information added to the "Known problems
          and workarounds" sections of technotes "UNIX OS agent
          6.2.2 FP9 IF6" and "UNIX OS agent 6.2.2 FP9 IF7",
          as well as to the comments of APAR IV51784 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV51784]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV71251
   
   
 * REPORTED COMPONENT NAME
   ITM AGENT UNIX
   
   
 * REPORTED COMPONENT ID
   5724C040U
   
   
 * REPORTED RELEASE
   622
   
   
 * STATUS
   CLOSED DOC
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2015-03-20
   
   
 * CLOSED DATE
   2015-03-27
   
   
 * LAST MODIFIED DATE
   2015-03-27
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION

APPLICABLE COMPONENT LEVELS

---

[S3] (swg21594809.txt, CAUSE)
Title: IBM Summarization & Pruning agent error message regarding MIN_TSIHP - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 When sy agent runs, can see following error in the sy log:
MIN_TSIHP is not valid in the context where it is used SQLCODE=-206,
SQLSTATE=42703, DRIVER=3.53.70. 

CAUSE
Summarization hourly table kpx_cpu_summary_h for the px agent incorrectly has column names
MIN_Time_Spent_in_Hypervisor_Pct
MAX_Time_Spent_in_Hypervisor_Pct
SUM_Time_Spent_in_Hypervisor_Pct
AVG_Time_Spent_in_Hypervisor_Pct

instead of 

MIN_TSIHP
MAX_TSIHP
SUM_TSIHP
AVG_TSIHP

so it fails when it tries to build 
kpx_cpu_summary_hv
which is based kpx_cpu_summary_h and refers to MIN_TSIHP


ANSWER
Drop the table then run warehouse schema script 

tdwschema.sh -rspfile tdwnewschema.rsp
with 
tdwnewschema.rsp containing 
KSY_PRODUCT_SELECT = installed

this then created file 
tdw_schema_table.sql
which had the correct SQL statements needed to recreate
kpx_cpu_summary_h
correctly 
eg. 

-- TABLE NAME : KPX_CPU_SUMMARY_H
-- TABLE CODE : KPX08CPUSU_H
CREATE TABLE "ITMUSER"."KPX_CPU_SUMMARY_H" (
"SAMPLES" INTEGER NOT NULL ,
....
"AVG_Hypervisor_Calls" DECIMAL (31, 2) ,
"MIN_TSIHP" DECIMAL (31, 2) ,
"MAX_TSIHP" DECIMAL (31, 2) ,
"SUM_TSIHP" DECIMAL (31, 2) ,
"AVG_TSIHP" DECIMAL (31, 2) ,
"MIN_Donating_LPARs" INTEGER ,
....

This CREATE TABLE section was put into a text file (eg. 
KpxCpuSummaryH.sql

and the following DB2 statements were used to recreate table 
kpx_cpu_summary_h

db2 connect to warehous user itmuser
db2 -f KpxCpuSummaryH.sql -o -t -z KpxCpuSummaryH.sql.log

After doing this, confirmed with 
db2 describe table kpx_cpu_summary_h

that the short name version of TSIHP were listed now instead of the long ones.

Waited 24 hours for sy agent to run again, and confirmed no more errors were logged. 

Note: if you continue to get similar errors for other table names (eg. daily, monthly, yearly, etc), just 
repeat the above process for those tables as well. 

 

HISTORICAL NUMBER
 68127
077
649 

PRODUCT ALIAS/SYNONYM
 MIN_TSIHP valid context "SQLCODE=-206" SQLSTATE 42703 S&P summarization pruning

---

[S4] (swg21573673.txt, CAUSE)
Title: IBM Summarization and Pruning Error - Non atomic batch failure - United States

Text:
ITCAMfAD; KYN; KYJ; KHT; summarization; ITM; S&P TECHNOTE (TROUBLESHOOTING)

THIS DOCUMENT APPLIES ONLY TO THE FOLLOWING LANGUAGE VERSION(S):
 US English

PROBLEM(ABSTRACT)
 After upgrade or migration ITCAM for Web Resources or ITCAM for J2EE or ITCAM for Application Diagnostics, or ITCAM for Web Servers (agents KYN, KYJ, KHT) ITM Summarization and Pruning Agent fails.

SYMPTOM
No data is summarized.

CAUSE
Summarization and Pruning agent discovers changes of agent attributes and modifies Warehouse summarization tables if needed. When the parameter *AGTIM is changed to Y, the internal column WRITETIME is no longer used by Summarization and Pruning agent. Unfortunately, the column WRITETIME is marked as Not Null, what causes SQL error each time the agent adds a new row to affected table.

DIAGNOSING THE PROBLEM
In TEP, In the node "Summarization and Prunning Agent", subnode Statistics, table Errors, an errors, like below may be found:


== 1668 t=work4 com.ibm.db2.jcc.c.ri: [ibm][db2][jcc][102][10040] Non-atomic batch failure. The batch was submitted, but at least one exception occurred on an individual member of the batch.
Use getNextException() to retrieve the exceptions for specific batched elements.
at com.ibm.db2.jcc.c.p.a(p.java:433)
at com.ibm.db2.jcc.c.lh.a(lh.java:2823)
at com.ibm.db2.jcc.c.lh.b(lh.java:2654)
at com.ibm.db2.jcc.c.lh.executeBatch(lh.java:1498)
at com.tivoli.twh.ksy.agg.BatchManager.executeBatch(BatchManager.java:406)
at com.tivoli.twh.ksy.agg.BatchManager.commit(BatchManager.java:518)
at com.tivoli.twh.ksy.agg.BatchManager.checkCommit(BatchManager.java:620)
at com.tivoli.twh.ksy.agg.RawTable.aggregateData(RawTable.java:2372)
at com.tivoli.twh.ksy.agg.Originnode.aggregateDataForNode(Originnode.java:188)
at com.tivoli.twh.ksy.agg.RawTable.createAggregatesAndPrune(RawTable.java:3330)
at com.tivoli.twh.ksy.agg.Worker.run(Worker.java:99)


 

Log files for Summarization and Pruning Agent (agent sy) contains exceptions like:

== 299953 t=work4 com.ibm.db2.jcc.c.SqlException: Error for batch element #107: Assignment of a NULL value to a NOT NULL column "TBSPACEID=3, TABLEID=372, COLNO=6" is not allowed.
at com.ibm.db2.jcc.b.db.a(db.java:450)
at com.ibm.db2.jcc.b.db.a(db.java:68)
at com.ibm.db2.jcc.b.t.a(t.java:59)
at com.ibm.db2.jcc.b.tb.a(tb.java:207)
at com.ibm.db2.jcc.c.lh.a(lh.java:1848)
at com.ibm.db2.jcc.c.lh.b(lh.java:2984)
at com.ibm.db2.jcc.c.lh.a(lh.java:2765)
at com.ibm.db2.jcc.c.lh.b(lh.java:2654)
at com.ibm.db2.jcc.c.lh.executeBatch(lh.java:1498)
at com.tivoli.twh.ksy.agg.BatchManager.executeBatch(BatchManager.java:406)
at com.tivoli.twh.ksy.agg.BatchManager.commit(BatchManager.java:518)
at com.tivoli.twh.ksy.agg.BatchManager.checkCommit(BatchManager.java:620)
at com.tivoli.twh.ksy.agg.RawTable.aggregateData(RawTable.java:2372)
at com.tivoli.twh.ksy.agg.Originnode.aggregateDataForNode(Originnode.java:188)
at com.tivoli.twh.ksy.agg.RawTable.createAggregatesAndPrune(RawTable.java:3330)
at com.tivoli.twh.ksy.agg.Worker.run(Worker.java:99)

or, for Oracle database:

== 1208400 t=work1 java.sql.BatchUpdateException: ORA-01400: cannot insert NULL into ("ITMUSER"."RRT_Application_Status_H"."WRITETIME")

---

[S5] (swg1IT06738.txt, Overview)
Title: IBM IT06738: RESULTSET.GETCLOB() RETURNS ERRORCODE -4220 IF LENGTH OF CLOB DATA IS MORE THAN 1MB, PROGRESSIVE STREAMING ENABLED. - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PERMANENT RESTRICTION.
    
   
   

ERROR DESCRIPTION
 *  Applications using DB2 JCC Driver & non IBM JRE/JDK  like Oracle
   JRE and trying to retrieve CLOB data from the Query ResultSet
   gets SqlDataException, if the CLOB data length is more than 1MB
   and Progressive Streaming is enabled or registry variable
   DB2_RESTRICT_DDF set to FALSE.
   
   Applications would receive the following exception.
   
   com.ibm.db2.jcc.am.SqlDataException:
   [jcc][10275][12043][4.15.82] Unsupported ccsid, encoding, or
   locale: "GBK". ERRORCODE=-4220, SQLSTATE=22021
           at com.ibm.db2.jcc.am.fd.a(fd.java:688)
           at com.ibm.db2.jcc.am.fd.a(fd.java:60)
           at com.ibm.db2.jcc.am.fd.a(fd.java:103)
           at com.ibm.db2.jcc.am.oe.<init>(oe.java:104)
           at com.ibm.db2.jcc.t4.c.b(c.java:1752)
           at com.ibm.db2.jcc.am.jc.a(jc.java:995)
           at com.ibm.db2.jcc.am.jc.U(jc.java:2103)
           at
   com.ibm.db2.jcc.am.ResultSet.getClob(ResultSet.java:1357)
           at
   com.ibm.db2.jcc.am.ResultSet.getClob(ResultSet.java:1746)
           at test.jdbc.Test1.getClob(Test1.java:44)
           at test.jdbc.Test1.main(Test1.java:55)
   
   
    
   
   

LOCAL FIX
 *  1) set "db2set DB2_RESTRICT_DDF=TRUE"  registry variable on
   server
   or
   2) Use IBM JRE/JDK  to execute java application
   
   
    
   
   

PROBLEM SUMMARY
 *  This is currently a limitation
   
   
    
   
   

PROBLEM CONCLUSION
 *  See LOCAL FIX
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT06738
   
   
 * REPORTED COMPONENT NAME
   DB2 DATA SRVR D
   
   
 * REPORTED COMPONENT ID
   DB2DSDRVR
   
   
 * REPORTED RELEASE
   A50
   
   
 * STATUS
   CLOSED PRS
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2015-01-28
   
   
 * CLOSED DATE
   2017-05-25
   
   
 * LAST MODIFIED DATE
   2017-05-25
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION

APPLICABLE COMPONENT LEVELS

---

[S6] (swg21968531.txt, CAUSE)
Title: IBM Missing summarized data in the "Error Log" data warehouse tables after the upgrade to ITCAM Agent for WebSphere Messaging Version 730 - United States

Text:
Error Log 5724K3500 5724K3500TR TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 The Summarization and Pruning agent fails to write data into the DB2 data warehouse hourly, daily, weekly, monthly, quarterly and yearly summarized tables of the Error Log attribute group.

CAUSE
New attributes added to Error Log tables caused the size of the summarized warehouse tables for this group to cross the 4K DB2 tablespace boundary. As a consequence, the Summarization and Pruning agent fails in adding the new columns to the table definitions. Look for this error in the Summarization and Pruning RAS1 logs:

statement name : Error_Log_H.Alt1
SQL : ALTER TABLE "DBTDWD"."Error_Log_H" ADD
"LAT_Program_Name" VARCHAR (48)
template SQL :
== 1397704 t=work5 SQLException occured. SQL State = 54010 , SQL Error
Code = -670
== 1397705 t=work5 com.ibm.db2.jcc.am.SqlException: The statement
failed because the row size of the resulting table would have exceeded
the row size limit. Row size limit: "4005". Table space name:
"USERSPACE1". Resulting row size: "4036".. SQLCODE=-670,
SQLSTATE=54010, DRIVER=3.67.26

If this occurs, no new rows are written into the hourly, daily, weekly, monthly, quarterly and yearly summary "Error Log" tables. The detail Error log historical table is not affected.
</untrusted_source_excerpts>
```
</details>

---

## `TRAIN_Q562` (unans=`False`, gold_pk=`1 → None`, max4=`0.566 → 0.000`, accepted=`False`)

**Question:** Does Portal 6.1.x support Oracle 11g?



We are running Portal Server v6.1.0.6 and I need to know what the newest version of Oracle that is supported with the WPS 6.1.0.6?

Specifically, What version of Oracle 11g is?

**Attempt 1 Rejected Answer:**
Based on the provided excerpts:

- **Portal 6.1.x does support Oracle 11g.** For Portal V6.1.0.5 and V6.1.5.2, the supported Oracle 11g versions are **Oracle 11gR1 V11.1.0.7** and **Oracle 11gR2 V11.2.0.1** (including RAC) [S1]. The JDBC driver can be an Oracle 9i/10g/11g thin driver [S1].

- For **Portal 6.1.0.6** specifically, the excerpts confirm that Oracle 11g is used and that fixes for Oracle 11g helper classes are included in 6.1.0.6 [S2][S3]. However, the provided excerpts do **not** include the Portal V6.1.0.6 hardware/software requirements document that would list the exact supported Oracle 11g versions. [S6] refers to such a document, but it is not provided.

Therefore, I can confirm that Portal 6.1.x supports Oracle 11g, and for 6.1.0.5/6.1.5.2 the newest listed Oracle 11g version is **11.2.0.1**. However, **INSUFFICIENT_EVIDENCE** to determine the newest Oracle 11g version specifically supported by Portal 6.1.0.6; the missing piece is the Portal V6.1.0.6 hardware/software requirements document.

**Attempt 2 Retry Answer:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The excerpts do not include a WebSphere Portal 6.1.x (or specifically 6.1.0.6) system requirements document that lists supported Oracle database versions. [S1] references Oracle 11g versions but is for IBM Lotus Quickr V8.5, not Portal 6.1.x. [S2] mentions Portal 6.1.0.6 but only in the context of a security fix, with no database support details. The remaining excerpts ([S3]–[S8]) pertain to other IBM products (ITCAM, Partner Gateway, Message Broker, MCSF) and do not address Portal 6.1.x Oracle support.

What is missing: a detailed system requirements page for WebSphere Portal 6.1.0.6 that explicitly lists supported Oracle 11g releases (e.g., 11.1.0.7 or 11.2.0.1) and any required patches.

<details><summary>Attempt 2 Exact Source Excerpts</summary>

```text
<untrusted_source_excerpts>
[S1] (swg27018937.txt, ABSTRACT)
Title: IBM Lotus Quickr V8.5 for WebSphere Portal system requirements - Linux - United States

/data/db2/linux-unix-windows/edition-enterprise.html] (support) [http://www.ibm.com/software/data/db2/support/db2_9/] DB2 Enterprise Server Edition 9.7 FixPack 3a Oracle Database 10g Enterprise Edition Release 2 10.2.0.4 Oracle Database 11g Enterprise Edition Release 1 11.1.0.7 (including RAC) Oracle 11g Database Enterprise Edition Release 2 11.2.0.1 (with patch 9) 5 HTTP Proxy Support Apache Server 2.2.10 Lotus Domino 8.5(overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/support/domino/support.html] Domino Enterprise Server 8.0.x IBM HTTP Server 6.1(overview) [http://www.ibm.com/software/webservers/httpservers/] (support) [http://www.ibm.com/software/webservers/httpservers/support/] Microsoft Internet Information Services 7.0 Sun Java System Web Server 6.1 SP10 LDAP Servers Lotus Domino 8.0.2(overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/support/domino/support.html] Lotus Domino 8.5(overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/support/domino/support.html] Tivoli Directory Server 6.1(overview) [http://www.ibm.com/software/tivoli/products/directory-server/] (support) [http://www.ibm.com/software/sysmgmt/products/support/IBMDirectoryServer.html] Tivoli Directory Server 6.2(overview) [http://www.ibm.com/software/tivoli/products/directory-server/] (support) [http://www.ibm.com/software/sysmgmt/products/support/

---

[S2] (swg21883995.txt, SUMMARY)
Title: IBM Security Bulletin: Fix available for security vulnerabilities in Oracle Outside In Technology affecting IBM WebSphere Portal - United States

/support/fixes/fixcentral/swg/quickorder?productid=WebSphere%20Portal&brandid=5&apar=PI39234]
(Cumulative fixes for WebSphere Portal 6.1.5.3: http://www-01.ibm.com/support/docview.wss?uid=swg24023835 [http://www-01.ibm.com/support/docview.wss?uid=swg24023835])

For 6.1.0.0 through 6.1.0.6
▪ Upgrade to Fix Pack 6.1.0.6 with Cumulative Fix 27 (CF27) and then apply Interim Fix PI39234 [http://www.ibm.com/eserver/support/fixes/fixcentral/swg/quickorder?productid=WebSphere%20Portal&brandid=5&apar=PI39234]
(Cumulative fixes for WebSphere Portal 6.1.0.6: http://www-01.ibm.com/support/docview.wss?uid=swg24023835 [http://www-01.ibm.com/support/docview.wss?uid=swg24023835])

WORKAROUNDS AND MITIGATIONS
As a workaround until the fix has been applied, you can disable the conversion of documents by removing the convertor entries in the file convertors.xml. 


Please follow the steps below to implement the workaround:


 1. Stop the Portal Server. 
 2. Find convertors.xml  * for Portal version 6.1 check:
       <portal_server>/shared/app or<portal_server>lwo/preq.odc/shared/app 
     * for Portal version 7 and 8 check:
       <portal_server_root>/wp_profile/PortalServer/dcs
    
    
 3. Backup this file to restore it after the fix has been applied. 
 4. Remove all <input> and <output> entries inside all <convertor> tags in the convertors.xml file as shown in the following example.
    
    Find all sections like this:
    <convertor>
    <input>application/vnd.openxmlformats-officedocument.wordprocessingml.document

---

[S3] (swg24033537.txt, Overview)
Title: IBM 6.1.0.6-TIV-ITCAMfJ2EE_MP-IF0002: ITCAM for J2EE 6.1, FP 6 Interim Fix 2 - United States

Text:
ITCAM 6.1 FP6 IF2; 6.1.0.6.2; 6.10.6.2; J2EE; DC; WebLogic; JBoss; NetWeaver; WAS CE; Tomcat; Oracle AS; SJS AS DOWNLOADABLE FILES

ABSTRACT
 IBM Tivoli Composite Application Manager for J2EE V6.1, Data Collector FP 6 Interim Fix 2 

DOWNLOAD DESCRIPTION
 

This is Interim Fix 0002 for Fixpack 6, and includes fixes for:
1. PM66356 AppServer (DC) shutdown is very slow
2. PM69597 NetWeaver throws "Caller Guest not authorized, only role administrators is allowed to access JMX" exception during DC configuration.
3. PM69505 Unable to discover running WebLogic servers instances during DC configuration.

Please refer to README for more details

PREREQUISITES
See prerequisite section in Fix Pack README

INSTALLATION INSTRUCTIONS
See the Fix Pack README for the installation instructions.

URL LANGUAGE SIZE(Bytes) README [ftp://public.dhe.ibm.com/software/tivoli_support/patches/patches_6.1.0.6/6.1.0.6-TIV-ITCAMfJ2EE_MP-IF0002/6.1.0.6-TIV-ITCAMfJ2EE_MP-IF0002.README] English 5669 
DOWNLOAD PACKAGE





Download RELEASE DATE LANGUAGE SIZE(Bytes) Download Options 
What is DD? [http://www6.software.ibm.com/dldirector/doc/DDfaq_en.html] 6.1.0.6-TIV-ITCAMfJ2EE_MP-IF0002.tar 2012-12-13 English 36904960 FTP [ftp://public.dhe.ibm.com/software/tivoli_support/patches/patches_6.1.0.6/6.1.0.6-TIV-ITCAMfJ2EE_MP-IF0002/6.1.0.6-TIV-ITCAMfJ2EE_MP-IF0002.tar] DD 
PRODUCT ALIAS/SYNONYM
 ITCAMfJ2EE 

 [/support/docview.wss?uid=swg24033537&aid=1]Problems (APARS) fixed [/support/docview.wss?uid=swg24033537&aid=2]Problems (APARS) fixed
PM66356, PM69597, PM69505

---

[S4] (swg27014195.txt, ABSTRACT)
Title: IBM WebSphere Partner Gateway, Version 6.2, detailed system requirements - Linux on x86 - United States

2 - 10.2.0.5 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R2 Type 4
      
   
   
 * Oracle 11g Enterprise Edition Release 1 - 11.1.0.6 (Oracle Database product website [http://www.oracle.com/database/index.html])

 * 
 *  Thin 11g R1 Type 4 
 * Oracle 11g Enterprise Edition Release 1 -11.1.0.7 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 11g R1 Type 4
   
   
   Note: This is supported for 6.2 FixPack 1 and not for 6.2.


Note: Support for Oracle databases does not include support for the Oracle Exadata platform. Supported Web servers [/support/docview.wss?uid=swg27014195&amp;aid=3] See WebSphere Application Server 6.1 detailed system requirements [http://www-1.ibm.com/support/docview.wss?rs=180&uid=swg27007651]for a list of supported Web Servers. Supported Web browsers [/support/docview.wss?uid=swg27014195&amp;aid=3] See WebSphere Application Server 6.1 detailed system requirements [http://www-1.ibm.com/support/docview.wss?rs=180&uid=swg27007651]for a list of supported Web Browsers. 
Note: 

 * 

Java [/support/docview.wss?uid=swg27014195&amp;aid=3]  * IBM 32-bit SDK for Linux on x86, Java 2 Technology Edition, V5.0 SR8 
 * IBM 64-bit SDK for Linux on x86, Java 2 Technology Edition, V5.0 SR8 


Note: 
Installation of SR8 [http://www-01.ibm.com/support/docview.wss?rs=180&uid=swg24020073] is mandatory before installing WebSphere Partner Gateway.

Supported LDAP servers (required only to support optional functions) [/support/docview.wss?uid=

---

[S5] (swg27010520.txt, ABSTRACT)
Title: IBM System Requirements for WebSphere Message Broker V6.1 Solaris x86-64 platform - United States

*1278337161694*/]




Change History 
 * 9 October 2007: Initial release date November. 
 * 20 November 2007: Added note 12. 
 * 3 December 2007: Added Supported Adapters section and note 13. 
 * 10 December 2007: Added which should at least include the patch 119964-08 to the Operating Section. 
 * 15 February, 2008: Removed Note: Oracle Database Server requires the Oracle Runtime Client. 
 * 7 March 2008: Added Automatic Client Reroute for DB2 is supported. 
 * 11 March 2008: Added virtualization note. 
 * 29 May 2008: New format released (WebSphere Message Broker 6.1.0.2 information is also included). 
 * 1 July 2008: Replaced note 2 in Databases section. 
 * 23 September 2008: Added Solaris Zones support information. 
 * 27 November 2008: General update in support of the WebSphere Message Broker 6.1.0.3 release. 
 * 19 December 2008: Removed Oracle 11g Release 1. 
 * 4 April 2009: Added 'XA' support for DB2 9.5. 
 * 11th June 2009: Added support for Oracle RAC in XA environment. 
 * 20th January 2010: Added support for IBM WebSphere MQ for Solaris x86-64, V7.0.1. 
 * 7th April 2010: Added support for IBM DB2 9.7. 
 * 29th September 2010: Added support for Oracle 11g Release 2. 
 * 12th March 2012: Oracle RAC support clarification added. 
 * 8th May 2012: Added support for WSRR 7.5

RELATED INFORMATION
 WebSphere Broker detailed system requirements [http://www.ibm.com/support/docview.wss?uid=swg27006551]




PRODUCT ALIAS/SYNONYM
 WMB WEB WMB with RFE

---

[S6] (swg27014202.txt, ABSTRACT)
Title: IBM WebSphere Partner Gateway, Version 6.2, detailed system requirements - Solaris - United States

10g R1 Type 4
   
   
 * Oracle 10g Enterprise Edition Release 1 - 10.1.0.5 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R1 Type 4
   
   

 * Oracle 10g Enterprise Edition Release 2 - 10.2.0.4 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    * Thin 10g R2 Type 4
      
   
   
 * Oracle 10g Enterprise Edition Release 2 - 10.2.0.5 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    * Thin 10g R2 Type 4
   
   

 * Oracle 11g Enterprise Edition Release 1 - 11.1.0.6 (Oracle Database product website [http://www.oracle.com/database/index.html])

 * 
 *  Thin 11g R1 Type 4 
 * Oracle 11g Enterprise Edition Release 1 -11.1.0.7 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 11g R1 Type 4
   
   
   Note: This is supported for 6.2 FixPack 1 and not for 6.2.


Note: Support for Oracle databases does not include support for the Oracle Exadata platform. Supported Web servers [/support/docview.wss?uid=swg27014202&amp;aid=3] See WebSphere Application Server 6.1 detailed system requirements [http://www-1.ibm.com/support/docview.wss?rs=180&uid=swg27007651]for a list of supported Web Servers. Supported Web browsers [/support/docview.wss?uid=swg27014202&amp;aid=3] See WebSphere Application Server 6.1 detailed system requirements [http://www-1.ibm.com/support/docview.wss?rs=180&uid=swg27007651]for a list of supported Web Browsers. 
Note: 

 * 

Java [/support/docview.wss?uid=swg27014202&amp;aid=3]  * IBM 32-bit SDK for

---

[S7] (swg27014193.txt, ABSTRACT)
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

[S8] (swg21559152.txt, RESOLVING THE PROBLEM)
Title: IBM What is the supported Oracle 11g Release (R1 or R2) in MCSF 8.5 and 9.0? - United States

Text:
3rd party Communication;Installation;Operating Environment; STERLINGNFX TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 What is the supported Oracle 11g Release (R1 or R2) in MCSF 8.5 and 9.0? 

SYMPTOM


Sterling MCSF 8.5 and 9.0 related Oracle (certified) stacks details.


RESOLVING THE PROBLEM


 * 
 * 8.5 and 9.0 are certified for both Oracle 10g; and Oracle 11g, Release 1, specifically 11.1.0.7. With either version, the configuration can be a single node, or a 2-node RAC.
 * 
 * 8.5 and 9.0- are not currently certified for Oracle 11g Release 2, and is not certified for a 3-node RAC.

Note: The installation of MCSF 8.5 and 9.0 are known to have difficulty when an Oracle 2-node RAC configuration is provided for the database connectivity details up front. The recommended work-around is to provide only a single node connector during installation, and then reconfigure to a 2-node after installation is completed.



HISTORICAL NUMBER
 NFX8353 

PRODUCT ALIAS/SYNONYM
 

Function Area


Database


Severity


Critical


Type


NewFunctionality
</untrusted_source_excerpts>
```
</details>

---

## `TRAIN_Q576` (unans=`False`, gold_pk=`1 → None`, max4=`0.645 → 0.000`, accepted=`False`)

**Question:** JD Edwards Adapter supported in BPM 8.5.6?



Hi experts, I have a question about the support for the JD Edwards Adapter in BPM 8.5.6, because the Infocenter for BPM 8.5.6 doesn't have a detailed explanation for this adapter unlike infocenter for BPM 8.5.5, I just wondering which is the most current version of JD Edwards supported in this Adapter ?

**Attempt 1 Rejected Answer:**
Yes, the JD Edwards Adapter is supported in BPM 8.5.6. The system requirements for IBM WebSphere Adapter for JD Edwards, Version 7.5, list **IBM Business Process Manager Advanced 7.5 and future releases, mod levels and fix packs** as a supported application server [S1]. Since BPM 8.5.6 is a future release of BPM Advanced 7.5, the adapter is supported.

However, the provided excerpts do **not** contain enough information to determine the most current JD Edwards version supported by this adapter in BPM 8.5.6. The only JD Edwards version information available is for the **V7.0** adapter, which supports **JD Edwards EnterpriseOne Tools 8.97 and 8.98** [S4]. That does not apply to the V7.5 adapter referenced for BPM 8.5.6 [S1]. Therefore, the specific JD Edwards version supported in BPM 8.5.6 is not established by the provided sources.

**Attempt 2 Retry Answer:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts cover WebSphere Adapters V7.5 [S3], V6.2 [S6], and a Message Broker v7 APAR [S1], but none specify JD Edwards adapter support or the most current supported JD Edwards version for BPM 8.5.6. The BPM 8.5.6 announcement [S2] does not mention the JD Edwards adapter or its supported versions.

<details><summary>Attempt 2 Exact Source Excerpts</summary>

```text
<untrusted_source_excerpts>
[S1] (swg1IC74252.txt, Overview)
Title: IBM IC74252: ENABLE SUPPORT FOR ASSUREDONCEDELIVERY ON JDEDWARDS INPUT NODE - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  This APAR enables support for the AssuredOnceDelivery property
   on the JDEdwards Input node.
   
   The JDEdwards event store is used to support assured once
   delivery of real-time events. It is a persistent cache where
   events are saved until the message flow can process them. In the
   event of a broker crash the stored event will be re-delivered to
   the message flow.
   
   Previously a customer trying to use AssuredOnceDelivery would
   see a BIP3411E error message:
   
   BIP3411E: An attempt to set the property ''AssuredOnceDelivery''
   on adapter component ''AssuredDeliveryMSApp.IBM WebSphere
   Adapter for JD Edwards EnterpriseOne'' failed because the
   property is not supported.
   
   
    
   
   

LOCAL FIX
 *  N/A
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   USERS AFFECTED:
   All users of WebSphere Message Broker v7 who want to use the
   JDEdwards Input node and AssuredOnceDelivery.
   
   Platforms Affected:
   All Platforms
   ****************************************************************
   PROBLEM SUMMARY:
   This APAR enables support for the AssuredOnceDelivery property
   on the JDEdwards Input node.
   
   The JDEdwards event store is used to support assured once
   delivery of real-time events. It is a persistent cache where
   events are saved until the message flow can process them. In the
   event of a broker crash the stored event will be re-delivered to
   the message flow.
   
   Previously a customer trying to use AssuredOnceDelivery would
   see a BIP3411E error message:
   
   BIP3411E: An attempt to set the property ''AssuredOnceDelivery''
   on adapter component ''AssuredDeliveryMSApp.IBM WebSphere
   Adapter for JD Edwards EnterpriseOne'' failed because the
   property is not supported.
   
   
    
   
   

PROBLEM CONCLUSION
 *  WebSphere Message Broker has been modified to enable the
   AssuredOnceDelivery option on the JDEdwards Input node.
   
   ---------------------------------------------------------------
   The fix is targeted for delivery in the following PTFs:
   
   V7.0 - Maintenance Level 7.0.0.3
   
   The latest available maintenance can be obtained from
   'WebSphere Message Broker Recommended Fixes'
   http://www.ibm.com/support/docview.wss?rs=849&uid=swg27006041 [http://www.ibm.com/support/docview.wss?rs=849&uid=swg27006041]
   
   If the maintenance level is not yet available, information on
   its planned availability can be found in 'WebSphere Message
   Broker Planned Maintenance Release Dates'
   http://www-1.ibm.com/support/docview.wss?rs=849&uid=swg27006308 [http://www-1.ibm.com/support/docview.wss?rs=849&uid=swg27006308]
   ---------------------------------------------------------------
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IC74252
   
   
 * REPORTED COMPONENT NAME
   WEB MESSAGE BRO
   
   
 * REPORTED COMPONENT ID
   5724J0510
   
   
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
   2011-02-02
   
   
 * CLOSED DATE
   2011-07-26
   
   
 * LAST MODIFIED DATE
   2011-07-26
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   WEB MESSAGE BRO
   
   
 * FIXED COMPONENT ID
   5724J0510
   
   

APPLICABLE COMPONENT LEVELS
 * R700 PSY
   UP

---

[S2] (swg21696908.txt, Overview)
Title: IBM Announcement: IBM Business Process Manager (BPM), IBM Integration Designer, IBM Process Designer, and IBM Business Monitor Version 8.5.6 products - United States

Text:
Announce; IBM Business Process Manager; IBM Integration Designer; IBM Process Designer; 8.5.6; IBM Business Monitor NEWS

ABSTRACT
 This document provides information about the upcoming release of the IBM Business Process Manager, IBM Integration Designer, IBM Process Designer, and IBM Business Monitor Version 8.5.6 products. 

CONTENT
IBM Business Process Manager (IBM BPM) V8.5.6 is an update to the comprehensive and consumable IBM BPM platform that provides visibility and management of your business processes. 


IBM Business Monitor V8.5.6 is an update to the comprehensive, operational intelligence solution that offers visibility into real-time, end-to-end business operations, transactions, and processes to help optimize processes and increase efficiency.


Information is available on the following topics in this document:


 * IBM Business Process Manager including IBM Process Designer and IBM Integration Designer
 * IBM Business Monitor
 * Detailed hardware and software requirements
 * Announcement letter and release date



IBM BUSINESS PROCESS MANAGER INCLUDING IBM PROCESS DESIGNER AND IBM INTEGRATION DESIGNER

This product version includes the following enhancements:  * Improved IBM Enterprise Content Management (ECM) integrations that enable up-sell scenarios for both ECM and IBM BPM product teams. 
 * Improved BPM/ECM interoperability that allows you to use an external ECM to store case-related content. 
 * New APIs that provide the ability to link cases to obtain a 360 degree view of a case. 
 * An IBM PureApplication System pattern configuration that is optimized to help accelerate the setup and management of complex, highly available, business process environments. The pattern configuration was previously delivered under the separate IBM BPM Pattern program. Starting with this release, the pattern configuration is available for download to customers entitled for this edition. 
 * A new federation infrastructure that provides a single API to access task data from multiple BPM run-times, multiple IBM BPM versions, and includes both Business Process Management Notation (BPMN) and Business Process Executable Language (BPEL) tasks. 
 * Support for the IBM MobileFirst™ (Worklight) Integrated Development Environment (IDE) plug-in that can make it easier to build mobile applications that access IBM BPM. 
   
   Back to top
   
   
   

IBM BUSINESS MONITOR

This product version includes the following enhancements:  * Powerful, new visualizations of data that are based on IBM Cognos Business Intelligence V10.2.2. 
 * An updated pattern configuration of IBM Business Monitor optimized to run on PureApplication Systems. 
 * Support for the IBM BPM V8.5.6 operating environment, which includes an additional operating system, Ubuntu 14.04. 
 * A pattern configuration of IBM Business Monitor that is optimized to run on the PureApplication System. 
   Back to top
   
   
   


DETAILED HARDWARE AND SOFTWARE REQUIREMENTS

For information on the supported hardware and software for the release, see the following documents:  * Detailed hardware and software requirements for IBM Business Process Manager Standard [http://www.ibm.com/support/docview.wss?uid=swg27023007] 
 * Detailed hardware and software requirements for IBM Business Process Manager Express [http://www.ibm.com/support/docview.wss?uid=swg27023008] 
 * Detailed hardware and software requirements for IBM Business Process Manager Advanced [http://www.ibm.com/support/docview.wss?uid=swg27023005] 
 * Detailed hardware and software requirements for IBM Process Designer [http://www.ibm.com/support/docview.wss?uid=swg27023009] 
 * Detailed hardware and software requirements for IBM Integration Designer [http://www.ibm.com/support/docview.wss?uid=swg27022441] 
 * Detailed hardware and software requirements for IBM Business Monitor [http://www.ibm.com/support/docview.wss?uid=swg27008414]
   Back to top
   
   
   


ANNOUNCEMENT LETTER AND RELEASE DATE
Refer to the IBM Business Process Manager and IBM Business Monitor V8.5.6 Announcement Letter [http://www.ibm.com/common/ssi/ShowDoc.wss?docURL=/common/ssi/rep_ca/6/897/ENUS215-016/index.html&lang=en&request_locale=en]for additional information.

These products are planned for electronic delivery on 13 March 2015.

Back to top

 



Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Business Process Manager Standard Documentation AIX, Linux, Linux zSeries, Solaris, Windows 8.5.6 Business Integration IBM Business Process Manager Express Documentation Linux, Windows 8.5.6 Business Integration IBM Integration Designer Documentation Windows, Linux 8.5.6 Business Integration IBM Process Designer Documentation Windows 8.5.6 Business Integration IBM Business Monitor Documentation AIX, Linux, Solaris, Windows 8.5.6 
PRODUCT ALIAS/SYNONYM
 BPM
IID
IPD

---

[S3] (swg21501274.txt, Overview)
Title: IBM WebSphere Adapters V7.5 is available - United States

Text:
 NEWS

ABSTRACT
 IBM WebSphere Adapters V7.5 is packaged with IBM Integration Designer V7.5. IBM Integration Designer V7.5 is available as either a separate download and also available with IBM Business Process Manager Advanced V7.5. 

CONTENT

What's new in this release
Here are the links to the individual adapter's What's New section. 

 * WebSphere Adapter for Email [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.email.doc/doc/cbp_ema_newinthisrelease.html] 
 * WebSphere Adapter for Enterprise Content Management [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.ecm.doc/doc/cbp_ecm_newinthisrelease.html] 
 * WebSphere Adapter for Flat Files [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.ff.doc/doc/cbp_ffa_newinthisrelease.html] 
 * WebSphere Adapter for FTP [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.ftp.doc/doc/cbp_ftp_newinthisrelease.html] 
 * WebSphere Adapter for IBM i [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.iseries.doc/doc/cbp_isa_newinthisrelease1.html] 
 * WebSphere Adapter for JDBC [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.jdbc.doc/doc/cbp_jdb_newinthisrelease.html] 
 * WebSphere Adapter for JD Edwards EnterpriseOne [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.jde.doc/doc/cbp_jde_newinthisrelease.html] 
 * WebSphere Adapter for Lotus Domino [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.domino.doc/doc/cbp_domn_newinthisrelease.html] 
 * WebSphere Adapter for Oracle E-Business Suite [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.oracleebiz.doc/doc/cbp_ore_newinthisrelease.html] 
 * WebSphere Adapter for PeopleSoft Enterprise [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.peoplesoft.doc/doc/cbp_peo_newinthisrelease.html] 
 * WebSphere Adapter for SAP Software [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.sap.doc/doc/cbp_sap_newinthisrelease.html] 
 * WebSphere Adapter for Siebel Business Applications [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.siebel.doc/doc/cbp_sba_newinthisrelease.html]



Known limitations 
When any inbound adapter, say JDBC inbound adapter joins global transaction (e.g. JDBC inbound -> Mediation flow (mapper) or BPEL process -> JDBC outbound), and 'Interaction style' is set to sync mode, there is a likelihood that if the adapter is restarted multiple times, some events which are being processed may get lost. These events are removed from event table, but are not received by the downstream component. 


In z/OS environment, the Adapter for Flat File returns true for an Exists operation even though the directory under which files are kept does not have read permission. This issue occurs when the underlying WebSphere Application Server for WebSphere Process Server or WebSphere Enterprise Service Bus has been installed at the Super ID (UID=0) level and configured to use Super User ID for its runtime operations. Since the Adapter runs on the underlying WebSphere Application Server environment, it will use the Super ID at runtime. As Super User ID can access any folder irrespective of permission, the adapter will return the value as true. 

Download 
Download WebSphere Adapter V7.5 with IBM Integration Designer V7.5 [http://www-01.ibm.com/support/docview.wss?rs=695&uid=swg27021457]. 

Additional information 

The WebSphere Adapters Support [http://www-947.ibm.com/support/entry/portal/Overview/Software/WebSphere/WebSphere_Adapters_Family] page is your portal to support information. 

View WebSphere Adapters documentation in the WebSphere Integration Developer Information Center [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/index.jsp?topic=/com.ibm.wsadapters.jca.doc/welcome_wsa.html] to find details about configuring and using adapters: WebSphere Adapters Version 7.5. 

Detailed system requirements [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27006249] describe the minimum product levels you need installed before opening a problem report with the WebSphere Adapters support team.

---

[S4] (swg21174499.txt, RESOLVING THE PROBLEM)
Title: IBM Creating custom business functions in JD Edwards to enable event notifications for the JD Edwards adapter - United States

Text:
JDE; JD Edward; JD Edwards; OneWorld; One World; Event; Create Event; Business Function; BF; EXE; exe. TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 To enable event notification in OneWorld, custom business components must be created. The Related URL section provides links to documents that provide step by step instructions for creating and deploying event custom business components. 


RESOLVING THE PROBLEM
These components are required by the adapter for polling from the application. IBM® also provides some sample EXE and C source files for event creation. Sample files are shipped with the adapter. If you decide to use the samples, work with your JDE specialist to customize the sample EXE files to suit your JDE implementation. 

See the Related URL section for links to step by step instructions for creating and deploying custom business functions in a customer's OneWorld environment.


RELATED INFORMATION
#Document for Creating Components [ftp://public.dhe.ibm.com/software/ts/cw/adapters/AdapterForOneWorld/IBM_Event_Package.doc]
Document for Building and Deployment of components [ftp://public.dhe.ibm.com/software/ts/cw/adapters/AdapterForOneWorld/Packging_and_Deployment.doc]

---

[S5] (swg27010397.txt, ABSTRACT)
Title: IBM Recommended fixes for WebSphere Adapters - United States

Pack [http://www-1.ibm.com/support/docview.wss?uid=swg24005527] Email 5.5.1 23 Dec 2005 Download Fix Pack [http://www.ibm.com/support/docview.wss?uid=swg24011332] Email 5.5.1 [/support/docview.wss?uid=swg27010397&amp;aid=1] Download Fix Pack 
(Only for HP-UX v2 IA64 and v3 IA64) eMatrix 2.2.1 23 Jul 2004 No Fix Pack Available Exchange 2.0.1 15 Apr 2005 Download Fix Pack [http://www-1.ibm.com/support/docview.wss?uid=swg24007044] HTTP 1.3.0 04 Oct 2005 No Fix Pack available. iSeries 2.1.2 16 Jan 2007 Download Fix Pack [http://www-1.ibm.com/support/docview.wss?uid=swg24014697] JDBC 2.6.9 31 Mar 2008 Download Fix Pack [http://www-1.ibm.com/support/docview.wss?uid=swg24003706] JD Edwards OneWorld 2.0.4 6 Oct 2006 Download Fix Pack [http://www.ibm.com/support/docview.wss?uid=swg24013710] JMS 2.8.2 04 Apr 2008 Download Fix Pack [http://www-1.ibm.com/support/docview.wss?uid=swg24018661] Lotus Domino 1.3.1 10 Jun 2006 Download Fix Pack [http://www-1.ibm.com/support/docview.wss?uid=swg24013735] MQ Series 2.8.2 30 Mar 2006 Download Fix Pack [http://www.ibm.com/support/docview.wss?uid=swg24011989] MQWorkflow 2.8.1 27 Sep 2007 Download Fix Pack [http://www-1.ibm.com/support/docview.wss?uid=

---

[S6] (swg27027169.txt, Overview)
Title: IBM Supported software for IBM WebSphere Adapters version 6.2 - United States

Text:
DSREntry; SystemRequirementsDocument; prereq; coreq; installation prerequisites; DSRdoc; WebSphere Adapters; adapters; Flat Files; SAP; Siebel; PeopleSoft; JDBC; CORBA; e-Mail; EJB; HTTP; iSeries; JMS; Portal Infranet; WebSphere Business Integration Message Broker; WebSphere MQ; WebSphere MQ Workflow; version 6.0; wasapv60rnote; wasblv60rnote; wajdbcv60rnote; wapsftv60rnote; waffv60rnote; wbihttpv13rnote; wbiejbv12rnote; wbimqwfv28rnote; wbijmsv28rnote; wbiisrsv21rnote; wbicorbav13rnote; wbiportalv44rnote; wbiemalv55rnote; wbimbv28rnote; wbimqv28rnote DETAILED SYSTEM REQUIREMENTS

ABSTRACT
 Hardware and software requirements are provided for IBM WebSphere JCA Adapters version 6.2 

CONTENT
Note: For any information on WebSphere Business Integration Adapters, please refer to the following link 

 Supported Software and Hardware requirements for WebSphere Business Integration Adapters (Compatibility Matrix) [http://www.ibm.com/support/docview.wss?uid=swg21252626].


HARDWARE / SOFTWARE REQUIREMENTS FOR VERSION 6.2
VERSION 6.2 IBM WEBSPHERE ADAPTERS
Software requirements Adapter for Email, Version 6.2 [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27013376] Adapter for Flat Files, Version 6.2 [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27013381] Adapter for FTP, Version 6.2 [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27013382] Adapter for IBM i, Version 6.2 [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27013387] Adapter for JD Edwards EnterpriseOne, Version 6.2 [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27013383] Adapter for JDBC, Version 6.2 [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27013377] Adapter for Oracle E-Business Suite, Version 6.2 [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27010775] Adapter for PeopleSoft Enterprise, Version 6.2 [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27013380] Adapter for SAP Software, Version 6.2 [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27013384] Adapter for Siebel Business Applications, Version 6.2 [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27013547] Hardware requirements IBM WebSphere Adapters, Version 6.2 [http://www.ibm.com/support/docview.wss?rs=695&uid=swg27013389] Note: Use the recommended patch levels of WebSphere Process Server and WebSphere Enterprise Service Bus as indicated on these sites: WebSphere Process Server System Requirements [http://www.ibm.com/support/docview.wss?rs=2307&context=SSQH9M&uid=swg27006205] WebSphere Enterprise Service Bus System Requirements [http://www.ibm.com/support/docview.wss?rs=2346&uid=swg27006912] 



ORIGINAL PUBLICATION DATE
 2012/5/30
</untrusted_source_excerpts>
```
</details>

---

