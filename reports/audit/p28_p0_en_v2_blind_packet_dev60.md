# Phase 28 Blinded Prompt-Optimization Review Packet (`dev60`)

> **Instructions:** Each pair compares two anonymized responses generated on the **exact same packed source excerpts** (included verbatim below). This review covers **all 13 rows previously flagged for unsupported claims in Phase 27 PLUS every row where abstention status changed**. Mark `Winner` (`A` | `B` | `tie_good` | `tie_bad`), `Unsupported A?`, and `Unsupported B?`.

## P28_01

**Question:** Why are replies going to the DLQ with reason 2189 MQRC_CLUSTER_RESOLUTION_ERROR

I have changed my cluster receiver to match the IP address used and now I am seeing replies in my DLQ with 2189 MQRC_CLUSTER_RESOLUTION_ERROR. The reply queue is on a different cluster which this qmgr is a member of. The reply message uses replytoqmgr and queue name. The qmgr should see the replytoqmgr in the cluster and get the message over to the queue, but instead goes to dead letter queue. This queue manager is a repository to one cluster and a member of another. 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The excerpts describe MQRC 2189 (MQRC_CLUSTER_RESOLUTION_ERROR) in two specific scenarios:
- [S1]: A partial repository queue manager is manually defined as a full repository, causing repository updates to be sent to the wrong queue manager.
- [S5]: After a `REFRESH CLUSTER` with indoubt batches and log-space problems, the cluster cache no longer knows about the destination queues, so `MQOPEN` calls fail with 2189.

However, none of the provided excerpts address your specific change to the cluster receiver IP address, nor the resulting routing of reply messages to the DLQ when the reply-to queue manager is in a different cluster. The missing information is a technote or APAR that specifically covers cluster receiver IP changes and 2189 resolution errors for reply-to queue managers.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. Specifically, no excerpt documents a 2189 MQRC_CLUSTER_RESOLUTION_ERROR DLQ scenario caused by changing a CLUSRCVR IP address on a queue manager that is a repository for one cluster and a member of another.

<details><summary>Exact Packed Source Excerpts (SHA-256: `90369739fd13284c…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg21660802.txt, Overview)
Title: IBM 引起WMQ 集群环境解析错误2189（MQRC_CLUSTER_RESOLUTION_ERROR）的解决方法一例 - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

问题（摘要）
 当您试图往WMQ集群队列发送消息时得到报错消息，MQ返回码：MQRC 2189（MQRC_CLUSTER_RESOLUTION_ERROR ）。当您在部分存储库队列管理器使用 DISPLAY QCLUSTER 命令时，会显示集群队列的不完整列表。 

原因
您的完整存储库队列管理器手工定义了指向此部分存储库的队列管理器，MQ在这种情况下会认为手工定义的CLUSSDR通道指向的也是完整存储库队列管理器。这样，存储库的更新就会发往此队列管理器，而如果此队列管理器不是完整存储库队列管理器，你将在此队列管理器的日志看到下面错误信息： 

AMQ9430: 'Unexpected cluster queue manager publication' received in the queue manager error log. 

。



解决问题
解决方法如下 

1. 通过执行下面命令把部分存储库队列管理器定义成完整存储库： 

ALTER QMGR REPOS(<cluster name>) 

2. 参照 MQ信息中心Removing a queue manager from a cluster [http://pic.dhe.ibm.com/infocenter/wmqv7/v7r1/topic/com.ibm.mq.doc/zc15110_.htm] 一章，将队列管理器从集群中移除，把REPOS and REPOSNL 属性置为空。 

3. 参照Adding a queue manager that hosts a queue locally [http://pic.dhe.ibm.com/infocenter/wmqv7/v7r1/topic/com.ibm.mq.doc/qc12240_.htm] 将此队列管理器再加回到集群。

---

[S2] (swg21229905.txt, CAUSE)
Title: IBM WebSphere MQ Clustering - Cluster hints and tips - United States

Text:
cluster cluster cluster Cluster clustering 2085 2189 MQRC_CLUSTER_RESOLUTION_ERROR Workload balancing round robin queue DEFBIND(*NOTFIXED) default bind not fixed MQOO_BIND_NOT_FIXED repository common problems Cluster clustering 2085 2189 MQRC_CLUSTER_RESOLUTION_ERROR Workload balancing round robin queue DEFBIND(*NOTFIXED) default bind not fixed MQOO_BIND_NOT_FIXED repository common problems Cluster clustering 2085 2189 MQRC_CLUSTER_RESOLUTION_ERROR Workload balancing round robin queue DEFBIND(*NOTFIXED) default bind not fixed MQOO_BIND_NOT_FIXED repository common problems Cluster clustering 2085 2189 MQRC_CLUSTER_RESOLUTION_ERROR Workload balancing round robin queue PremiumSupportTips TECHNOTE (FAQ)

QUESTION
 This is a compilation of the most common problems and questions regarding WebSphere MQ Clustering and it is intended for new MQ Cluster users. 

CAUSE
1. You are new to WebSphere MQ Clustering

2. You have questions regarding WebSphere MQ Clustering

3. You are experiencing a WebSphere MQ Cluster problem

ANSWER
This article is intended for new MQ Cluster users and contains the following sections: 

 [/support/docview.wss?uid=swg21229905&amp;aid=1] Clustering hints and tips 
[/support/docview.wss?uid=swg21229905&amp;aid=1] Workload balancing - round robin processing
[/support/docview.wss?uid=swg21229905&amp;aid=1] Collecting documentation
[/support/docview.wss?uid=swg21229905&amp;aid=1] Learning more about this problem / component


Clustering hints and tips 

 * Review the cluster manual. [http://publibfp.boulder.ibm.com/epubs/pdf/csqzah07.pdf]This book describes how to create and use clusters. It explains the concepts, terminology, and benefits of clustering. It shows a number of examples that you can perform to set up and maintain clusters of queue managers. 
 * Stay current on MQ maintenance. 
 * Remember to include the cluster parameter on all of the cluster object definitions (queues, channels, queue manager, and so on). 
 * Verify that your cluster channels connecting to the repository queue manager go to running status when the queue manager starts. Access to the repository queue manager is the key to clustering. 
 * Getting messages from remote cluster queues is not supported within the clustering component. 
   Back to top
   
   




Workload balancing - round robin processing 

An MQ cluster can have more than one definition for the same queue, and can therefore benefit from increased availability and workload balancing in your network. If you are going to use round robin processing to several instances of the same queue on different queue managers, then consider the following:  * Your cluster queue should specify the parameter DEFBIND(*NOTFIXED) and the queue should be opened with the open option MQOO_BIND_NOT_FIXED. 
 * If you have a local instance of the cluster queue, then all messages are routed to that local instance of the cluster queue. You can get around this by disabling the queue for puts in WebSphere MQ V6.0 by using the CLWLUSEQ object attribute. 
 * You will get a fairly even distribution of messages to a given cluster queue only when all relevant cluster channels are running or inactive, and all instances of that cluster queue is enabled for puts. 
 * When you have clusters containing more than one instance of the same queue, WebSphere MQ uses a workload management algorithm to determine the best queue manager to route a message to. The workload management algorithm selects the local queue manager whenever possible, unless in WebSphere MQ V6.0 you modify the CLWLUSEQ attribute. If the workload algorithm routes messages to remote queue manager, then it chooses destinations based on the state of the channel (including any priority you might have assigned to the channel) and the availability of the queue manager and queue. The algorithm uses a round-robin approach to finalize its choice between the suitable queue managers. 


Back to top


 Collecting documentation


Documentation required by the support team. 

 1. Go to the MustGather: Read First document. [http://www-1.ibm.com/support/docview.wss?rs=171&uid=swg21229861] 
 2. Select the operating system where the problem occurs. 
 3. Select the clustering component
    
    Back to top
    
    



Learning more about this problem / component 

How long does cluster information remain in the cluster repository? [http://publibfp.boulder.ibm.com/epubs/html/csqzah06/csqzah0618.htm#Header_129] 

YouTube MQonTV - WebSphere MQ Clustering [http://www.youtube.com/watch?v=BXsfKIWMTK8] 

WebSphere MQ - Graphical Clustering Demo [http://www-1.ibm.com/support/docview.wss?rs=171&uid=swg24006438] 

MQSeries - Design considerations for large Clusters [http://www-1.ibm.com/support/docview.wss?rs=171&uid=swg24006367] 

WebSphere MQ Information Center [http://www.ibm.com/software/integration/wmq/library/] [http://www-1.ibm.com/support/docview.wss?rs=171&context=SSFKSJ&dc=DB520&uid=swg21229905] 

Back to top

RELATED INFORMATION
#WebSphere MQ Library [http://www.ibm.com/software/integration/wmq/library/]
WebSphere MQ Queue Manager Clusters Manual [http://publibfp.boulder.ibm.com/epubs/pdf/csqzah07.pdf]


 

PRODUCT ALIAS/SYNONYM
 WMQ MQ

---

[S3] (swg1PI98289.txt, Overview)
Title: IBM PI98289: MQ: A CLUSTER REPOSITORY LOSES SIGHT OF SOME OTHER QUEUE MANAGERS AFTER A REFRESH CLUSTER IS DONE - United States

Text:
z/os  A FIX IS AVAILABLE
Obtain the fix for this APAR.


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  A REFRESH CLUSTER(clusname) REPOS(NO) command was issued.
   Afterward, some other queue managers in the cluster were
   unreachable from the queue manager where the REFRESH was done.
   Applications received MQRC 2087 when attempting to send reply
   messages back to these queue managers.
   
   The issue occurs when a cluster sender channel is active at the
   time that the refresh is issued but then goes inactive before
   the full repository has republished that cluster-sender record
   in response to the refresh.
   
   Additional Symptom(s) Search Keyword(s):
   MQRC_UNKNOWN_REMOTE_Q_MGR CLUSSDR
   
   
    
   
   

LOCAL FIX
 *  Do another REFRESH CLUSTER command or simply alter the
   description of the CLUSRCVR channel on the target queue manager
   to cause the cluster subscription to be republished.
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: All users of IBM MQ for z/OS Version 9       *
   *                 Release 0 Modification 0                     *
   ****************************************************************
   * PROBLEM DESCRIPTION: A Partial Repository Queue Manager may  *
   *                      incorrectly lose sight of other Qmgrs   *
   *                      in a cluster, after a REFRESH CLUSTER   *
   *                      REPOS(NO) command is issued.            *
   ****************************************************************
   If auto-defined cluster sender channels are running when a
   REFRESH CLUSTER REPOS(NO) command is issued, but the channel
   stops prior to the REFRESH command processing completes, the
   republish of cluster Qmgr records may not be correctly added to
   the local cluster cache by reconcile processing. As a result the
   Qmgr may lose sight of the remote cluster Qmgr until the
   internal subscription for the Qmgr expires or the remote Qmgr's
   cluster receive definition is altered.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Cluster refresh and reconcile processing has been corrected,
   to ensure the republished cluster Qmgr record is added to the
   cluster cache, when a running cluster channel stops prior to
   refresh processing completing.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PI98289
   
   
 * REPORTED COMPONENT NAME
   IBM MQ Z/OS V9
   
   
 * REPORTED COMPONENT ID
   5655MQ900
   
   
 * REPORTED RELEASE
   000
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2018-05-23
   
   
 * CLOSED DATE
   2018-07-06
   
   
 * LAST MODIFIED DATE
   2018-07-25
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
    PI96848 [http://www-01.ibm.com/support/docview.wss?uid=swg1PI96848]
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
    UI57067
   
   

MODULES/MACROS
 *  CMQXRECO CMQXRREF
   
   
    
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   IBM MQ Z/OS V9
   
   
 * FIXED COMPONENT ID
   5655MQ900
   
   

APPLICABLE COMPONENT LEVELS
 * R000 PSY UI57067 [HTTPS://WWW14.SOFTWARE.IBM.COM/WEBAPP/SET2/ORDERMEDIA/SHOPCART?PTFS=UI57067]
   UP18/07/25 I 1000
   
   

FIX IS AVAILABLE
 * SELECT THE PTF APPROPRIATE FOR YOUR COMPONENT LEVEL. YOU WILL BE REQUIRED TO SIGN IN. DISTRIBUTION ON PHYSICAL MEDIA IS NOT AVAILABLE IN ALL COUNTRIES.

---

[S4] (swg1PI96848.txt, Overview)
Title: IBM PI96848: MQ: A CLUSTER REPOSITORY LOSES SIGHT OF SOME OTHER QUEUE MANAGERS AFTER A REFRESH CLUSTER IS DONE - United States

Text:
z/os  A FIX IS AVAILABLE
Obtain the fix for this APAR.


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  A REFRESH CLUSTER(clusname) REPOS(NO) command was issued.
   Afterward, some other queue managers in the cluster were
   unreachable from the queue manager where the REFRESH was done.
   Applications received MQRC 2087 when attempting to send reply
   messages back to these queue managers.
   
   The issue occurs when a cluster sender channel is active at the
   time that the refresh is issued but then goes inactive before
   the full repository has republished that cluster-sender record
   in response to the refresh.
   
   Additional Symptom(s) Search Keyword(s):
   MQRC_UNKNOWN_REMOTE_Q_MGR CLUSSDR
   
   
    
   
   

LOCAL FIX
 *  Do another REFRESH CLUSTER command or simply alter the
   description of the CLUSRCVR channel on the target queue manager
   to cause the cluster subscription to be republished.
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: All users of IBM MQ for z/OS Version 8       *
   *                 Release 0 Modification 0                     *
   ****************************************************************
   * PROBLEM DESCRIPTION: A Partial Repository Queue Manager may  *
   *                      incorrectly lose sight of other Qmgrs   *
   *                      in a cluster, after a REFRESH CLUSTER   *
   *                      REPOS(NO) command is issued.            *
   ****************************************************************
   If auto-defined cluster sender channels are running when a
   REFRESH CLUSTER REPOS(NO) command is issued, but the channel
   stops prior to the REFRESH command processing completes, the
   republish of cluster Qmgr records may not be correctly added to
   the local cluster cache by reconcile processing. As a result the
   Qmgr may lose sight of the remote cluster Qmgr until the
   internal subscription for the Qmgr expires or the remote Qmgr's
   cluster receive definition is altered.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Cluster refresh and reconcile processing has been corrected,
   to ensure the republished cluster Qmgr record is added to the
   cluster cache, when a running cluster channel stops prior to
   refresh processing completing.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PI96848
   
   
 * REPORTED COMPONENT NAME
   IBM MQ Z/OS V8
   
   
 * REPORTED COMPONENT ID
   5655W9700
   
   
 * REPORTED RELEASE
   000
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   YesHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2018-04-17
   
   
 * CLOSED DATE
   2018-06-29
   
   
 * LAST MODIFIED DATE
   2018-07-25
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
    PI98289 [http://www-01.ibm.com/support/docview.wss?uid=swg1PI98289] UI56966
   
   

MODULES/MACROS
 *  CMQXRECO CMQXRREF
   
   
    
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   IBM MQ Z/OS V8
   
   
 * FIXED COMPONENT ID
   5655W9700
   
   

APPLICABLE COMPONENT LEVELS
 * R000 PSY UI56966 [HTTPS://WWW14.SOFTWARE.IBM.COM/WEBAPP/SET2/ORDERMEDIA/SHOPCART?PTFS=UI56966]
   UP18/07/25 I 1000 ¢
   
   

FIX IS AVAILABLE
 * SELECT THE PTF APPROPRIATE FOR YOUR COMPONENT LEVEL. YOU WILL BE REQUIRED TO SIGN IN. DISTRIBUTION ON PHYSICAL MEDIA IS NOT AVAILABLE IN ALL COUNTRIES.

---

[S5] (swg1IT24269.txt, Overview)
Title: IBM IT24269: Queue manager ceases to participate in cluster after REFRESH CLUSTER. rc=2189 and other errors are seen - United States

Text:
 SUBSCRIBE TO THIS APAR
By subscribing, you receive periodic emails alerting you to the status of the APAR, along with a link to the fix after it becomes available. You can track this item individually or track all items by product.

Notify me when this APAR changes.

Notify me when an APAR for this component changes.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  In this scenario there were local logger filesystem availability
   problems.  Because of this, there were 1000s of application
   messages on the SYSTEM.CLUSTER.TRANSMIT.QUEUE, and one or more
   channels held indoubt batches of messages.  At this time the
   administrator ran REFRESH CLUSTER on the local queue manager.
   The indoubt batches of messages became rolled back (probably
   automatically due to log space shortage, though the same effect
   could be seen if using RESOLVE CHANNEL to roll back the batch),
   so the messages appeared on the transmission queue again.
   
   After this the local queue manager's repository manager program
   tried to reallocate messages from the rolled-back indoubt
   batches.  The reallocation routine found that the cluster cache
   no longer knew anything about the queues for which they were
   destined.  The repository manager did not break from its
   reallocation routine to ask the full repositories for details of
   the queues, so it suffered repeated
   MQRC_CLUSTER_RESOLUTION_ERROR errors over a period of many
   minutes, which were visible in the MQ trace file for the
   amqrrmfa process.
   
   Application calls to MQOPEN for queues not known locally will
   fail with 2189 MQRC_CLUSTER_RESOLUTION_ERROR.
   Other symptoms include:
   -- a failure to recognize other queue managers in the
      cluster including the QMGR hosting the cluster Q.
   -- message buildup on the SCCQ and the SCTQ.
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   USERS AFFECTED:
   A system that suffers multiple problems including log space
   shortage, at a time when there are inflight batches and many
   other application messages sitting on the
   SYSTEM.CLUSTER.TRANSMIT.QUEUE.  This problem only occurs if the
   REFRESH CLUSTER command is issued while the queue manager is in
   this situation.
   
   
   Platforms affected:
   MultiPlatform
   
   ****************************************************************
   PROBLEM DESCRIPTION:
   The reallocation routine within the repository manager was
   suffering a MQRC_CLUSTER_RESOLUTION_ERROR condition repeatedly,
   for the same message each time.  There were 1000s of messages on
   the cluster transmission queue, and because of a flaw in the
   logic flow it would re-read the same message 1000s of times,
   with a 1 second sleep between each time.  It did not break from
   this loop to send the query to the full repositories that was
   necessary to relieve this situation.
   
   
    
   
   

PROBLEM CONCLUSION
 *  The correct behaviour for the reallocation routine is to
   schedule a re-run of itself in 60 seconds time, and break from
   its work to allow the repository manager to request information
   from the full repositories.  This is the behaviour that has now
   been coded in the MQ queue manager.
   
   ---------------------------------------------------------------
   The fix is targeted for delivery in the following PTFs:
   
   Version    Maintenance Level
   v8.0       8.0.0.10
   v9.0 LTS   9.0.0.4
   
   The latest available maintenance can be obtained from
   'WebSphere MQ Recommended Fixes'
   http://www-1.ibm.com/support/docview.wss?rs=171&uid=swg27006037 [http://www-1.ibm.com/support/docview.wss?rs=171&uid=swg27006037]
   
   If the maintenance level is not yet available information on
   its planned availability can be found in 'WebSphere MQ
   Planned Maintenance Release Dates'
   http://www-1.ibm.com/support/docview.wss?rs=171&uid=swg27006309 [http://www-1.ibm.com/support/docview.wss?rs=171&uid=swg27006309]
   ---------------------------------------------------------------
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT24269
   
   
 * REPORTED COMPONENT NAME
   IBM MQ BASE MP
   
   
 * REPORTED COMPONENT ID
   5724H7251
   
   
 * REPORTED RELEASE
   800
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   YesHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2018-03-02
   
   
 * CLOSED DATE
   2018-03-19
   
   
 * LAST MODIFIED DATE
   2018-03-19
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
    PI95380
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   IBM MQ BASE MP
   
   
 * FIXED COMPONENT ID
   5724H7251
   
   

APPLICABLE COMPONENT LEVELS
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_02

**Question:** Non-admin users cannot access webDAV filestore. What is the likely reason?

A non-admin user trying to access the webDAV filestore is unable to do so and they see the below exception in the portal logs:
Caused by: com.ibm.icm.da.DBAccessException: User id can not be null at com.ibm.icm.da.portable.connection.Logon.logon(Logon.java:159) at com.ibm.icm.da.portable.connection.ConnectionManager.logon(ConnectionManager.java:45) 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts do not document the specific `DBAccessException: User id can not be null` at `Logon.logon`, nor do they establish a confirmed cause for non-admin WebDAV access failure with that exact error.

**Response B:**
The likely reason is a **mismatched RDN in VMM and Portal PUMA configuration** [S1].  

When security is configured, the property `store.puma_default.user.fbadefault.filter` is not explicitly set in `WP PumaStoreService`. By default it uses `uid`, but for some LDAP types (such as Microsoft Active Directory) the user RDN is `cn`. This mismatch causes the user ID to be resolved as `null` during the ICM logon, producing the `DBAccessException: User id can not be null` error [S1].  

To resolve this, set `store.puma_default.user.fbadefault.filter` to the correct user RDN (for example, `cn`) in `WP PumaStoreService` through the WebSphere Integrated Solutions Console [S1].

<details><summary>Exact Packed Source Excerpts (SHA-256: `83726d6e9f93034a…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg21385627.txt, CAUSE)
Title: IBM JCR LoginException occurs after configuring WebSphere Portal security with federated repositories - United States

Text:
LoginException; jcr; DB2; Content; Manger; RepositoryFactory; rdn TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 In a standalone or clustered Portal 6.1, or 7.0 system, after security is configured, standalone LDAP or Federated Repositories, JCR/ICM related errors/exceptions may be found in the SystemOut.log for the primary and secondary nodes, even after the ConfigEngine task, "wp-change-portal-admin-user", was successfully run. Also the main Portal components work fine. 

SYMPTOM
Error messages observed in SystemOut.log: 

[datetime] 00000024 ServletWrappe E Deregister the mbean because of uncaught init() exception thrown by servlet InitServlet: javax.servlet.ServletException: Unable to initialize RepositoryFactory due to exception of type: javax.jcr.LoginException with message: Unable to establish session with DB2 Content Manger Runtime Edition for User: com.ibm.icm.jcr.service.member.WPSUserImpl@5280528[null, cn=wpsadmin,cn=users,ou=example,o=acme.com 

...
Caused by: javax.jcr.LoginException: Unable to establish session with DB2 Content Manger Runtime Edition for User: com.ibm.icm.jcr.service.member.WPSUserImpl@5280528[null, cn=wpsadmin,cn=users,ou=example,o=acme.com

Despite the error message, the system doesn't contain any components from the "DB2 Content Manager".


CAUSE
Mismatched RDN in VMM and Portal PUMA configuration


RESOLVING THE PROBLEM
When the security is configured, the property "store.puma_default.user.fbadefault.filter" is not explicitly set in "WP PumaStoreService". When this property is not set, the default value would be uid. For some LDAP types, such as Microsoft Active Directory, the RDN of the users is "cn". This mismatch had caused the exceptions in the log files. 


To resolve this issue, it was suggested to add "store.puma_default.user.fbadefault.filter" to "WP PumaStoreService" through WebSphere Integrated Solutions Console (aka the admin console) and set the value to RDN "cn". After that, the exceptions disappeared.

Technical note:
If there are multiple repositories are set, each of which has its own RDN, then you need to set "store.puma_default.user.fbadefault.filter" to the user RDN of the main LDAP to which you are going to create users. 

 


Cross reference information Segment Product Component Platform Version Edition Organizational Productivity- Portals & Collaboration WebSphere Portal End of Support Products AIX, HP-UX, IBM i, Linux, Solaris, Windows, z/OS 7.0, 6.1

---

[S2] (swg1PM09199.txt, Overview)
Title: IBM PM09199: CHANGING THE DEFAULT SECURITY SETUP FOR WEBDAV FILE STORE - United States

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
 *  Currently, by default, all authenticated users can perform write
   operations on specific folders of the WebDAV file store (public
   and user owned folders), as described here:
                   http://publib.boulder.ibm [http://publib.boulder.ibm]
   .com/infocenter/wpdoc/v6r1/topic/com.ibm.wp.ent
   .doc_v615/admin/mash_webdav_store.html
   This fix will change that default so that only admin users can
   perform write operations to those folders.
   In order to enable access for all authenticated users again,
   please add the following custom property through WAS admin
   console
   resource environment provider 'WP ConfigService':
     filestore.writeaccess.allowed= true
   Please restart portal server after this change.
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  Currently, by default, all authenticated users can perform write
   operations on specific folders of the WebDAV file store (public
   and user owned folders), as described here:
   
   
   http://publib.boulder.ibm.com/infocenter/wpdoc/v6r1/topic/com.ib
   m.wp.ent.doc_v615/admin/mash_webdav_store.html [http://publib.boulder.ibm.com/infocenter/wpdoc/v6r1/topic/com.ibm.wp.ent.doc_v615/admin/mash_webdav_store.html]
   
   This fix will change that default so that only admin users
   can perform write operations to those folders.
   In order to enable access for all authenticated users again,
   please add the following custom property through WAS admin
   console resource environment provider 'WP ConfigService':
   
         filestore.writeaccess.allowed=true
   
   Please restart portal server after this change.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Block write access for none admin users unless configured.
   
   Failing Module(s):
      Web Services
   
   Affected Users:
      All users
   
   Version Information:
      Portal Version(s): 6.1.5
       Pre-Requisite(s): ---
        Co-Requisite(s): ---
   
   Manuel Steps:
      None
   
   Platform Specific:
      This fix applies to all platforms.
   
   PM09199 is part of Cumulative Fix 03 for Portal 6150.
   
   The Cumulative Fix is available from Fix Central:
   
   http://www.ibm.com/eserver/support/fixes/fixcentral/swgquickorde
   r?apar=PM09984&productid=WebSphere%20Portal&brandid=5 [http://www.ibm.com/eserver/support/fixes/fixcentral/swgquickorder?apar=PM09984&productid=WebSphere%20Portal&brandid=5]
   
   You may need to type or paste the complete address into your Web
   browser.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PM09199
   
   
 * REPORTED COMPONENT NAME
   WEBSPHERE PORTA
   
   
 * REPORTED COMPONENT ID
   5724E7600
   
   
 * REPORTED RELEASE
   61C
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2010-03-08
   
   
 * CLOSED DATE
   2010-04-08
   
   
 * LAST MODIFIED DATE
   2010-04-08
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   WEBSPHERE PORTA
   
   
 * FIXED COMPONENT ID
   5724E7600
   
   

APPLICABLE COMPONENT LEVELS
 * R615 PSY
   UP

---

[S3] (swg21700348.txt, CAUSE)
Title: IBM WebSphere Portal site is accessible, however no content is displayed. - United States

Text:
icm.properties; IConnectionManager.logon() TECHNOTE (TROUBLESHOOTING)

PROBLEM
The portal site is loading but it is blank , with no content. We have
tailed the logs and whenever the site loads it throws jdbc and ORA
errors.

SYMPTOM
the website does not display any WCM content.


CAUSE
there is a permissions issue for JCR during startup of the JavaContentRepository (JCR) and WCM applications

ENVIRONMENT
WebSphere Portal Server 8.0.0


DIAGNOSING THE PROBLEM
We can see the error occurring for
JavaContentRepository (JCR) and WCM applications on startup:
.....
[3/11/15 14:52:24:491 EDT] 00000015 Datastore$Dat I RT0013I:
Initialized DataStore Environment
[3/11/15 14:52:24:655 EDT] 00000015 InitServlet E INI8504E:One or
more initialization step failed. Please check the server log for
details.
javax.jcr.RepositoryException:
RT7508E: Unable to initialize RepositoryFactory due to exception of
type: com.ibm.icm.ci.CDMException with message: WSP0005E: Error calling
IConnectionManager.logon() for reason: ORA-00903: invalid table name
Thread 652682986 : rorException: ORA-00903: invalid table name

at oracle.jdbc.driver.T4CTTIoer.processError(T4CTTIoer.java:445)
at oracle.jdbc.driver.T4CTTIoer.processError(T4CTTIoer.java:396)
at oracle.jdbc.driver.T4C8Oall.processError(T4C8Oall.java:879)
....
Caused by: com.ibm.icm.ci.CDMException: WSP0005E: Error calling
IConnectionManager.logon() for reason: ORA-00903: invalid table name
Thread 652682986 : rorException: ORA-00903: invalid table name

at oracle.jdbc.driver.T4CTTIoer.processError(T4CTTIoer.java:445)
at oracle.jdbc.driver.T4CTTIoer.processError(T4CTTIoer.java:396)
at oracle.jdbc.driver.T4C8Oall.processError(T4C8Oall.java:879)
....

looking at the icm.properties the following parameters:

jcr.database.name=
jcr.database.userid=
jcr.database.password=
jcr.database.schema=

have no values assigned.



RESOLVING THE PROBLEM
Update the following parameters in icm.properties:

jcr.database.name=
jcr.database.userid=
jcr.database.password=
jcr.database.schema=

save the changes, and restart WebSphere_Portal.

---

[S4] (swg21213142.txt, CAUSE)
Title: IBM Why do I get error ICM7172 when a user with AllPrivs privilege set attempts to log on to DB2 Content Manager? - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 When a user with AllPrivs attempts to log on to DB2® Content Manager, the application throws error ICM7172: The password provided is invalid for this user ID, or it is NULL. (STATE) : [LS RC = 7172, LS reasonCode = 9 

CAUSE
This error will occur when a DB2 Content Manager administrator attempts to log on to DB2 Content Manager using a shared connection ID (ICMCONCT is the default connection ID). 

DB2 Content Manager requires an administrator to connect to a DB2 database using his own user ID and to have DB2 administrative privileges. An administrator is allowed to perform data modeling operations, such as creating an item type, or subset, and these will result in new objects (like tables or views) in the database. 

DB2 Content Manager identifies an administrator as a user that has privilege SystemSuperDomainAdmin (privilege code 200) in his password is the operating system password. That is, the password for this user is not managed by DB2 Content Manager. 

The following system defined privilege sets contain privilege SystemSuperDomainAdmin: 

 * AllPrivs 
 * SysAdminCM 
 * SysAdminSuper 
 * SysAdminEIP


How do I see which connection ID is being used to log on to DB2 Content Manager? Use one of the following methods to set the library server trace level to 15: 

 * Check all trace levels boxes in system administration client. (View the Logs and Trace page in the library server configuration window.) 
 * Use a DB2 command window for DB2 databases, or sqlplus for Oracle, connect to the library server database with an administrator ID, and run the following command:
   update icmstsyscontrol set tracelevel=15


Repeat the failing scenario and look at the library server log for these entries: 
ICMPLSLG ICMLOGON 00763 07/19 18:29:40.159 GMT ;19182940543875 ? LG_USER4 Input 
UserID <LG_USER4> 
DB2UserID <ICMCONCT> 
Language < > 
Application <ICM Connector> 

UserID: is the user ID used at the logon screen 
DB2UserID: this is the user ID being used to connect to the database. 
When an administrator logs on, both values for UserID and DB2UserID will be the same. 

Additionally, the library server log will contain these error entries: 

ICMPLSLG ICMLOGON 01161 07/19 18:29:41.040 GMT ;19182940543875 ? LG_USER4 CM Administrator cannot logon to CM using a shared Connection UserID 
ICMPLSLG ICMLOGON 01162 07/19 18:29:41.040 GMT ;19182940543875 ? LG_USER4 Exit rc=7172 reason=9 extrc=0 extreason=9 


ANSWER
Refer to the links below on how to setup an administrator user ID in DB2 Content Manager.





Cross reference information Segment Product Component Platform Version Edition Enterprise Content Management Content Manager for z/OS Library Server OS/390 8.2, 8.3 All Editions Enterprise Content Management Content Manager for iSeries Other AS400 All Editions

---

[S5] (swg1PI30765.txt, Overview)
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

[S6] (swg21672698.txt, CAUSE)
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

[S7] (swg21608902.txt, CAUSE)
Title: IBM The Deploy Case Manager Client task in IBM Case Manager Administrator Client can fail to create folders and files under the Business Space WebDAV filestore - United States

Text:
cmac; case manager; case manager administration client; icm 5.1; icm 5.0; deploy case manager client; webDav; could not create files; could not create folders; directory missing; files missing; folder missing; folders missing; deploy case client failed; depoly case client TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When users try to login to IBM Case Manager Client, the login page does not have the IBM Case Manager logo and trademark information. After successfully logging in to IBM Case Manager Client, the user does not see the IBM Case Manager information in the banner. 

SYMPTOM
Some files and folders are missing from the WebDAV filestore.


CAUSE
The user who launched the IBM Case Manager administration client did not have read, write and execute permissions to the folders and files under the <ICM_HOME> and <WAS_HOME> directories. 

Where:
<ICM_HOME> represents the IBM Case Manager installation directory
<WAS_HOME> represents the WebSphere® Application Server installation directory

and the user or group's full access permissions means read, write, and execute permissions


RESOLVING THE PROBLEM
Ensure that the user that runs the IBM Case Manager administration client has read, write, and execute permissions to the folders and files under the <ICM_HOME> and <WAS_HOME> directories. 


For example, in environments with Windows operating systems, right click on the administration client program or its shortcut and select the "Run as Administrator" option to launch it. Then execute the administration client tasks to make sure that this user has full access permissions to the relevant directory structure.

In environments with non-Windows operating systems, make sure that the AIX, Linux, or Solaris user you use to launch the administration client, or the group that this user belongs to, has full access permissions to the folder and files of the relevant directories.

Where:
<ICM_HOME> represents the IBM Case Manager installation directory
<WAS_HOME> represents the WebSphere® Application Server installation directory

and the user or group full access permissions means read, write, and execute permissions



PRODUCT ALIAS/SYNONYM
 Advanced Case Management
Case Manager
IBM Case Manager
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_03

**Question:** Need support info for ITCAM and WAS 8.5.5.x monitoring

What ITCAM for AD/WAS versions and maintenance levels support monitoring of WAS 8.5.5.x?


**Response A:**
Based on the provided excerpts, the following ITCAM for WAS version and maintenance level supports monitoring of WebSphere Application Server 8.5.5.x:

- **ITCAM for WebSphere Application Server v7.2 with maintenance level 7.2.0.0-TIV-ITCAMAD_WS-IF0005** (based on Data Collector 7.2.0.0.10) is recommended for monitoring a mixed set of WAS instances, including versions 7.x, 8.x, and 8.5.x [S1]. Since 8.5.5.x is a subset of 8.5.x, this maintenance level supports monitoring of WAS 8.5.5.x.
- The base v7.2 GA version is not recommended; the best practice is to install the latest maintenance (IF0005) directly [S1].
- ITCAM for WAS is available only as a download for WAS V8.5, not as part of the WAS product [S2].

No specific ITCAM for Application Diagnostics (AD) version or maintenance level is identified in the provided excerpts as supporting WAS 8.5.5.x.

**Response B:**
Based on the provided evidence, the following ITCAM for AD/WAS versions and maintenance levels support monitoring of WAS 8.5.5.x:

- **ITCAM for WAS Agent v7.2** (based on Data Collector version 7.2.0.0.1) supports monitoring a mixed set of WebSphere Application Server instances, including versions 7.x, 8.x, and 8.5.x [S1].
- The recommended maintenance level for this agent is **7.2.0.0-TIV-ITCAMAD_WS-IF0005** (based on Data Collector 7.2.0.0.10), which should be installed from Fix Central rather than configuring the GA version first [S1].
- ITCAM for WebSphere Application Server is available only as a download (not bundled with the WAS V8.5 product) and is composed of a data collector that runs within the same JVM as the application server [S2].

The other excerpts ([S3], [S4], [S5]) do not provide version-support information for WAS 8.5.5.x monitoring. [S3] and [S4] concern ITCAM for AD 7.1-specific bugs (WAS XD RMI connection and application status reset), and [S5] concerns a trace string optimization issue with WAS fix pack listings—none of these establish ITCAM version support for WAS 8.5.5.x.

<details><summary>Exact Packed Source Excerpts (SHA-256: `6489cc3cd7dd1821…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg21968507.txt, ANSWER)
Title: IBM Installing a WebSphere Monitoring agent v7.2 - United States

Text:
CAMADALL CAMADWASDC maintenance upgrade interim fix TECHNOTE (FAQ)

QUESTION
 You want the latest maintenance of this agent, in order to monitor a mixed set of WebSphere Application Server instances, versions 7.x, 8.x and 8.5.x

Do you need to (first) configure the GA version of the Data Collector on each of the WAS instances? Is there any best practice to follow? 

ANSWER
No, you don't need to configure the base version v7.2. And, this is not the recommended approach. 

If you plan to go for the latest maintenance, the best practice is to proceed as follows: 

 1. Download from Passport Advantage website the ITCAM Agent 7.2 for WAS, that is based on Data Collector version 7.2.0.0.1 
 2. Install this agent by using the standard “install.sh” script (UNIX) or Setup executable (for Windows). Do not configure any Data Collector yet (you can exit the installer when it asks if you want to configure one or more application servers) 
 3. At this point, if you go to the ITCAM filesystem you should NOT find any ITCAM runtime sub-directory created yet, i.e./opt/IBM/ITM/dchome/7.2.0.0.1/runtime/... 
 4. From Fix Central website download all the needed maintenance files, for example for this agent you may want to take directly this one: 7.2.0.0-TIV-ITCAMAD_WS-IF0005 (it is based on Data Collector 7.2.0.0.10) 
 5. Install the maintenance as in step 2, but this time you can proceed to configure one or more WAS instances as needed.


The above is the suggested procedure in order to minimize any potential issue when trying to configure a WebSphere instance. An earlier version of the agent (such as v7.2 GA) could not fully support a specific setup, both at configuration time (limitation in the ITCAM configurator) and at runtime (limitation in the ITCAM Data Collector). Of course, a newer maintenance version will come with a newer ITCAM configurator and Data Collector. 

NOTE: The above steps assume that you have installed or updated all the needed Application Support files on the TEMS and TEPS servers of your ITM environment.

---

[S2] (swg21593178.txt, RESOLVING THE PROBLEM)
Title: IBM ITCAM for WebSphere Application Server support for WebSphere Application Server V8.5 is only available as a download - United States

Text:
WASV85RNotes WASV855RNotes TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 The IBM Tivoli Composite Application Manager (ITCAM) for WebSphere Application Server is an optional component that provides response time and CPU usage statistics for WebSphere Application Server applications. This component is only available as a download, and it is not available as part of the WebSphere Application Server V8.5 product. 



RESOLVING THE PROBLEM
Obtain the ITCAM for WebSphere Application Server component from the following website:
https://www.ibm.com/software/brandcatalog/ismlibrary/ [https://www.ibm.com/software/brandcatalog/ismlibrary/]


The ITCAM for WebSphere Application Server component is composed of a data collector. Configure the data collector to a WebSphere Application Server instance. The data collector then runs within the same JVM as the application server and captures information about the running applications. When you configure the data collector, a new Performance Monitoring Infrastructure (PMI) module is created in the application server. The data that ITCAM for WebSphere Application Server provides augments the data provided by the application server through the existing PMI statistics.

RELATED INFORMATION
 WebSphere Application Server [http://www14.software.ibm.com/webapp/wsbroker/redirect?version=phil&product=was-nd-mp&topic=relnotes]

---

[S3] (swg1PM72517.txt, Overview)
Title: IBM PM72517: AGENT CAN'T CONNECT TO WAS XD MONITORING ON AIX 6.1 AND WAS 8. - United States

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
 *  After configurig connection for WAS XD monitoring, agent
   can't connect to DMGR. The following error code can
   be seen in the logs:
   
   SEVERE: security.JSAS1480I
   
   
    
   
   

LOCAL FIX
 *  Edit file <ITM_HOME>/<PLATFORM>/yn/config/kynwb.properties
   by adding following properties at the end of the file:
   -Dcom.ibm.CORBA.ConfigURL=file:<WAS_PROFILES_HOME>/Dmgr01/
   properties/sas.client.props
   -Dcom.ibm.SSL.ConfigURL=file:<WAS_PROFILES_HOME>/Dmgr01/
   properties/ssl.client.props
   
   for example:
   -Dcom.ibm.CORBA.ConfigURL=file:/opt/IBM/WebSphere/AppServer/
   profiles/Dmgr01/properties/sas.client.props
   -Dcom.ibm.SSL.ConfigURL=file:/opt/IBM/WebSphere/AppServer/
   profiles/Dmgr01/properties/ssl.client.props
   
   
    
   
   

PROBLEM SUMMARY
 *  ***************************************************************
   * USERS AFFECTED: ITCAM for Application Diagnostics 7.1 users
   * who try to configure monitoring of WebSphere Extended
   * Deployment using RMI connection.
   ***************************************************************
   * PROBLEM DESCRIPTION:
   * Agent can not connect to DMGR after configurig connection for
   * WAS XD monitoring. The following error code can be seen in
   * the logs:
   * SEVERE: security.JSAS1480I
   ***************************************************************
   * RECOMMENDATION: Use ITCAM for AD 7.1.0.5 interim fix 5
   * (7.1.0.3-TIV-ITCAMfAD-IF0005) or newer to resolve this issue.
   ***************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  The fix for this APAR provides loading of
   <WAS_HOME>/java/jre/lib/ext/iwsorbutil.jar file which contains
   neccessary classes for handling RMI connections.
   
   The fix for this APAR is contained in the following maintenance
   packages:
   
     | interim fix | 7.1.0.3-TIV-ITCAMAD-IF0005
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PM72517
   
   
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
   2012-09-10
   
   
 * CLOSED DATE
   2012-11-29
   
   
 * LAST MODIFIED DATE
   2012-11-29
   
   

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

[S4] (swg1PM80532.txt, Overview)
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

[S5] (swg1PM88643.txt, Overview)
Title: IBM PM88643: TRACE STRING OPTIMIZATION ISSUE. - United States

Text:
  FIXES ARE AVAILABLE
8.0.0.8: WebSphere Application Server V8.0 Fix Pack 8 [http://www-01.ibm.com/support/docview.wss?uid=swg24036729]
7.0.0.31: WebSphere Application Server V7.0 Fix Pack 31 [http://www-01.ibm.com/support/docview.wss?uid=swg24036768]
8.5.5.2: WebSphere Application Server V8.5.5 Fix Pack 2 [http://www-01.ibm.com/support/docview.wss?uid=swg24037250]
7.0.0.33: WebSphere Application Server V7.0 Fix Pack 33 [http://www-01.ibm.com/support/docview.wss?uid=swg24037573]
8.0.0.9: WebSphere Application Server V8.0 Fix Pack 9 [http://www-01.ibm.com/support/docview.wss?uid=swg24037574]
8.5.5.3: WebSphere Application Server V8.5.5 Fix Pack 3 [http://www-01.ibm.com/support/docview.wss?uid=swg24038133]
7.0.0.35: WebSphere Application Server V7.0 Fix Pack 35 [http://www-01.ibm.com/support/docview.wss?uid=swg24038310]
8.5.5.4: WebSphere Application Server V8.5.5 Fix Pack 4 [http://www-01.ibm.com/support/docview.wss?uid=swg24038539]
8.0.0.10: WebSphere Application Server V8.0 Fix Pack 10 [http://www-01.ibm.com/support/docview.wss?uid=swg24039242]
7.0.0.37: WebSphere Application Server V7.0 Fix Pack 37 [http://www-01.ibm.com/support/docview.wss?uid=swg24039338]
8.5.5.5: WebSphere Application Server V8.5.5 Fix Pack 5 [http://www-01.ibm.com/support/docview.wss?uid=swg24039425]
8.5.5.6: WebSphere Application Server V8.5.5 Fix Pack 6 [http://www-01.ibm.com/support/docview.wss?uid=swg24040035]
8.0.0.11: WebSphere Application Server V8.0 Fix Pack 11 [http://www-01.ibm.com/support/docview.wss?uid=swg24040425]
8.5.5.7: WebSphere Application Server V8.5.5 Fix Pack 7 [http://www-01.ibm.com/support/docview.wss?uid=swg24040533]
7.0.0.39: WebSphere Application Server V7.0 Fix Pack 39 [http://www-01.ibm.com/support/docview.wss?uid=swg24041013]
8.5.5.8: WebSphere Application Server V8.5.5 Fix Pack 8 [http://www-01.ibm.com/support/docview.wss?uid=swg24041178]
8.0.0.12: WebSphere Application Server V8.0 Fix Pack 12 [http://www-01.ibm.com/support/docview.wss?uid=swg24041590]
8.5.5.9: WebSphere Application Server V8.5.5 Fix Pack 9 [http://www-01.ibm.com/support/docview.wss?uid=swg24041819]
7.0.0.41: WebSphere Application Server V7.0 Fix Pack 41 [http://www-01.ibm.com/support/docview.wss?uid=swg24041931]
8.5.5.10: WebSphere Application Server V8.5.5 Fix Pack 10 [http://www-01.ibm.com/support/docview.wss?uid=swg24042150]
8.5.5.11: WebSphere Application Server V8.5.5 Fix Pack 11 [http://www-01.ibm.com/support/docview.wss?uid=swg24043005]
8.0.0.13: WebSphere Application Server V8.0 Fix Pack 13 [http://www-01.ibm.com/support/docview.wss?uid=swg24042746]
7.0.0.43: WebSphere Application Server V7.0 Fix Pack 43 [http://www-01.ibm.com/support/docview.wss?uid=swg24043400]
8.5.5.12: WebSphere Application Server V8.5.5 Fix Pack 12 [http://www-01.ibm.com/support/docview.wss?uid=swg24043844]
8.0.0.14: WebSphere Application Server V8.0 Fix Pack 14 [http://www-01.ibm.com/support/docview.wss?uid=swg24044096]
8.5.5.13: WebSphere Application Server V8.5.5 Fix Pack 13 [http://www-01.ibm.com/support/docview.wss?uid=swg24044479]
7.0.0.45: WebSphere Application Server V7.0 Fix Pack 45 [http://www-01.ibm.com/support/docview.wss?uid=swg24044551]
8.0.0.15: WebSphere Application Server V8.0 Fix Pack 15 [http://www-01.ibm.com/support/docview.wss?uid=swg24044734]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_04

**Question:** Why SSH connections fail after upgrade to v7.5.2 and above?

Why SSH connections fail after upgrade to v7.5.2 and above? The same configuration works on v7.2. 

**Response A:**
The failure is caused by changes to the default SSH algorithm set in DataPower 7.5.2. In 7.5.2, DataPower disabled the legacy key exchange algorithms `diffie-hellman-group-exchange-sha1` and `diffie-hellman-group1-sha1` by default, and also disabled MD5-based MAC algorithms [S8]. If the SSH peer (client or server) only supports these older algorithms, the connection will fail because no common algorithm can be negotiated. The same configuration works on v7.2 because v7.2 still had these algorithms enabled by default.

To restore compatibility, you can enable legacy KEX with the `enable-legacy-kex yes` command in the SSH server profile (available in 7.5.2.0) or SSH client profile (available in 7.5.2.7) [S8]. Additionally, there is a known issue where SSH connections may end with reason code 255 after upgrade to 7.5.2, fixed in 7.5.2.3 [S1].

**Response B:**
Based on the provided evidence, the SSH connection failures after upgrading to v7.5.2 and above are most likely caused by one of the following documented issues:

1. **APAR IT18467** – DataPower may terminate an SSH session with reason code 255 instead of 0 after upgrading to 7.5.2. This is a known program error, and a fix is available in fix pack **7.5.2.3** [S1]. This directly matches the symptom of SSH connections failing after the upgrade.

2. **Changed default SSH algorithms** – In DataPower 7.5.2, the default KEX algorithms no longer include `diffie-hellman-group-exchange-sha1` and `diffie-hellman-group1-sha1`, and MD5-based MAC algorithms are disabled by default [S8]. If your SSH peer (client or server) is older and only supports these legacy algorithms, the connection will fail. The `enable-legacy-kex` command can be used to re-enable legacy KEX algorithms – for the SSH server profile it is available in 7.5.2.0, and for the SSH client profile in 7.5.2.7 [S8]. This explains why the same configuration works on v7.2 (which likely used the older default algorithm set) but fails on v7.5.2+.

To resolve the issue, apply fix pack **7.5.2.3** or later (which includes the IT18467 fix) [S1], and if the failure is due to algorithm negotiation, enable `enable-legacy-kex` on the appropriate SSH profile as described in [S8].

<details><summary>Exact Packed Source Excerpts (SHA-256: `3b19dd34daf05bf0…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg1IT18467.txt, Overview)
Title: IBM IT18467: DATAPOWER FIRMWARE IS ENDING SSH CONNECTION WITH REASON CODE 255 - United States

Text:
  A FIX IS AVAILABLE
Fix packs for DataPower Gateway version 7.5.2 [http://www-01.ibm.com/support/docview.wss?uid=swg24042699]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  The user observed that after upgrade to DataPower 7.5.2 the SSH
   connection ended with Reason Code 255 instead of 0.
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  DataPower might issue a return code of 255 when exiting an SSH
   session.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Fix is available in 7.5.2.3
   
   
   For a list of the latest fix packs available, please see:
   http://www-01.ibm.com/support/docview.wss?uid=swg21237631 [http://www-01.ibm.com/support/docview.wss?uid=swg21237631]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT18467
   
   
 * REPORTED COMPONENT NAME
   DATAPOWER
   
   
 * REPORTED COMPONENT ID
   DP1234567
   
   
 * REPORTED RELEASE
   750
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2016-12-19
   
   
 * CLOSED DATE
   2017-03-17
   
   
 * LAST MODIFIED DATE
   2017-03-21
   
   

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

[S2] (swg1IT19055.txt, Overview)
Title: IBM IT19055: DATAPOWER SSH VERSION BANNER HAS BEEN CHANGED - United States

Text:
  A FIX IS AVAILABLE
Fix packs for DataPower Gateway version 7.5.2 [http://www-01.ibm.com/support/docview.wss?uid=swg24042699]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  The version banner presented by IBM DataPower Gateways when
   acting as an SSH client or server has been changed to
   'DataPowerSSH_1.12'.
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  DataPower now uses a customized open source derivative for SSH
   implementation.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Fix is available in 7.5.2.3
   
   
   For a list of the latest fix packs available, please see:
   http://www-01.ibm.com/support/docview.wss?uid=swg21237631 [http://www-01.ibm.com/support/docview.wss?uid=swg21237631]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT19055
   
   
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
   2017-02-01
   
   
 * CLOSED DATE
   2017-03-17
   
   
 * LAST MODIFIED DATE
   2017-03-21
   
   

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

[S3] (swg1IT17833.txt, Overview)
Title: IBM IT17833: REUSE OF SSH PERSISTENT CONNECTIONS WHEN TIMEOUT OCCURS MAY CAUSE UNEXPECTED RELOAD. - United States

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
 *  If DataPower is managing connections over SSH and using
   persistent connections in the same respect, if a timeout occurs
   around the reuse it may cause an unexpected reload.  This is
   more likely to happen with a SFTP Poller FSH having a delay
   between polls equal to the persistent connection idle timeout.
   
   
    
   
   

LOCAL FIX
 *  Disable persistent connections in the SSH Client Profile object
   attached to the SFTP Front Side Poller.
   
   
    
   
   

PROBLEM SUMMARY
 *  Affected is the use of the SFTP Poller Front Side Handler and
   the SSH Client Profile.
   
   Prior to the fix in certain timing situations, DataPower might
   restart.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Fix is available in 7.0.0.17, 7.1.0.14, 7.2.0.11, 7.5.0.5,
   7.5.1.4 and 7.5.2.2
   
   For a list of the latest fix packs available, please see:
   http://www-01.ibm.com/support/docview.wss?uid=swg21237631 [http://www-01.ibm.com/support/docview.wss?uid=swg21237631]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT17833
   
   
 * REPORTED COMPONENT NAME
   DATAPOWER
   
   
 * REPORTED COMPONENT ID
   DP1234567
   
   
 * REPORTED RELEASE
   700
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2016-11-07
   
   
 * CLOSED DATE
   2017-01-05
   
   
 * LAST MODIFIED DATE
   2017-01-18
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

MODULES/MACROS
 *  0-0
   
   
    
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   DATAPOWER
   
   
 * FIXED COMPONENT ID
   DP1234567
   
   

APPLICABLE COMPONENT LEVELS
 * R752 PSY
   UP

---

[S4] (swg1IT15721.txt, Overview)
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

[S5] (nas8N1021014.txt, CAUSE)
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

[S6] (swg1IT21445.txt, Overview)
Title: IBM IT21445: SSH SUBSYSTEM MIGHT CAUSE SSHD TASK TO RESTART - United States

Text:
  FIXES ARE AVAILABLE
Fix packs for DataPower Gateway version 7.1 [http://www-01.ibm.com/support/docview.wss?uid=swg24038524]
Fix packs for DataPower Gateway version 7.2 [http://www-01.ibm.com/support/docview.wss?uid=swg24039783]
Fix packs for DataPower Gateway version 7.5 [http://www-01.ibm.com/support/docview.wss?uid=swg24041543]
Fix packs for DataPower Gateway version 7.5.1 [http://www-01.ibm.com/support/docview.wss?uid=swg24042194]
Fix packs for DataPower Gateway version 7.5.2 [http://www-01.ibm.com/support/docview.wss?uid=swg24042699]
Fix packs for DataPower Gateway version 7.6 [http://www-01.ibm.com/support/docview.wss?uid=swg24043675]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Issuing an SSH command without an interactive shell (e.g. $ ssh
   <dpbox> "make me a sandwich") will hang the SSH connection for 5
    minutes.
   
   
    
   
   

LOCAL FIX
 *  Use interactive sessions
   
   
    
   
   

PROBLEM SUMMARY
 *  Affected is use of a SSH command.
   
   Issuing an SSH command without
   an interactive shell (e.g. $ ssh datapower-IP "hang in there").
   
   
    
   
   

PROBLEM CONCLUSION
 *  Fix is available in 7.1.0.20, 7.2.0.17, 7.5.0.11, 7.5.1.10,
   7.5.2.10 and 7.6.0.3
   For a list of the latest fix packs available, please see:
   http://www-01.ibm.com/support/docview.wss?uid=swg21237631 [http://www-01.ibm.com/support/docview.wss?uid=swg21237631]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT21445
   
   
 * REPORTED COMPONENT NAME
   DATAPOWER
   
   
 * REPORTED COMPONENT ID
   DP1234567
   
   
 * REPORTED RELEASE
   750
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2017-07-19
   
   
 * CLOSED DATE
   2017-09-29
   
   
 * LAST MODIFIED DATE
   2017-10-13
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   DATAPOWER
   
   
 * FIXED COMPONENT ID
   DP1234567
   
   

APPLICABLE COMPONENT LEVELS
 * R710 PSY
   UP
   
   
 * R720 PSY
   UP
   
   
 * R750 PSY
   UP
   
   
 * R751 PSY
   UP
   
   
 * R752 PSY
   UP
   
   
 * R760 PSY
   UP

---

[S7] (swg21571507.txt, RESOLVING THE PROBLEM)
Title: IBM Reducing SSH vulnerability - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 How do I limit Open Secure Shell (SSH) vulnerability? 

SYMPTOM
During a security scan, OpenSSH may be flagged as a vulnerability. This article describes how to alleviate the potential vulnerability. 


RESOLVING THE PROBLEM
SSH currently supports protocol versions 1 and 2. The security scan vulnerabilty refers to the SSH protocol version 1.

The default configuration of OpenSSH supports both protocol 1 and 2. To reduce the vulnerability, reconfigure OpenSSH software to restrict connections to be SSH Version 2 or above. No software upgrade should be required.

Recommendation: Ensure that you have access to the Netezza host console in case you inadvertently get locked out of using SSH.


1. Log in as the root user.
2. Open the /etc/ssh/ssh_config file for editing.
3. Uncomment the line that reads # Protocol 2,1
4. Modify that same line to read 'Protocol 2' instead of 'Protocol 2,1'
5. Save your changes.
6. Restart the ssh service by running the following command:
service sshd restart



HISTORICAL NUMBER
 NZ864174

---

[S8] (swg21974106.txt, Overview)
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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_05

**Question:** ncp_poller failed with Out-of-memory in ITNM 3.9 FP4+IF1. What went wrong?.



ncp_poller is failed with out-fo-memory even if we have ITNM 3.9 FP4+IF1 latest FP

2016-04-11T03:02:09: Fatal: F-RIV-002-014: [31869t] CRivError.cc(386) Out-of-memory - This process has run out of memory or exceeded the operating system memory limit for a 32 bit application - You must take action to reduce the amount of data this application is having to process new handler called

How to resolve this issue?.


**Response A:**
The out-of-memory (OOM) failure in `ncp_poller` is a known issue in ITNM. Based on the provided evidence:

- **What went wrong:** The poller buffers poll data in an in-memory queue when it cannot store data to the database fast enough (e.g., during a database outage or when the collection rate exceeds the storage rate). This queue grows until the process exhausts available memory [S1]. The error message you see ("exceeded the operating system memory limit for a 32 bit application") indicates the process hit the OS-imposed memory ceiling for a 32-bit process—typically 4 GB on Linux/Solaris, 2 GB on Windows, or 3.25 GB on AIX [S2].

- **Relevant fix:** This exact scenario is documented as APAR **IV43870**, which was fixed in ITNM 3.9.0 Fix Pack 4 (FP4) by making the poller offload poll data to a flat file when it cannot keep up with database writes [S1]. Since you are on FP4+IF1, that fix is already included.

- **If OOM still occurs despite FP4+IF1:** The most likely remaining cause is that the process is still hitting the 32-bit OS memory limit (e.g., 4 GB on Linux/Solaris) [S2]. To resolve, you should:
  - Maintain the database connection and/or reduce the rate of storing poll data (e.g., by lowering polling frequency or reducing the number of monitors) [S1].
  - Reduce the overall polling load to keep the in-memory buffer from growing [S1].

- **For further diagnosis:** Collect the data described in [S3]—audit the poller's memory usage over time, capture the number of configured monitors via `ncp_oql` queries, and gather configuration/log files. This will help determine whether the memory growth is gradual (storage rate issue) or spiking (load issue) [S3].

In summary, the root cause is the poller's in-memory buffering when storage cannot keep up, and the resolution is to ensure the database connection is stable and to reduce the rate of poll data storage, while verifying the process is not exceeding the 32-bit OS memory limit [S1][S2].

**Response B:**
The `ncp_poller` out-of-memory failure is a known issue covered by APAR IV43870. The root cause is that the poller buffers poll data in memory when it is unable to store that data to the database — for example, during a database connection problem or when the collection rate exceeds the storage rate. The in-memory buffer grows until memory is exhausted, producing the fatal `Out-of-memory` error [S1].

The fix for this specific problem is included in ITNM 3.9.0 Fix Pack 4 (`3.9.0-TIV-ITNMIP-FP0004`) and later. With that fix, the poller offloads poll data to a flat file when it cannot keep up with writing data to the database [S1]. Since you are on FP4+IF1, this fix should be present. If the OOM still occurs, verify that the fix is actually applied and consider the local fix: maintain the database connection and/or reduce the rate of storing poll data [S1].

Also note that the error message mentions exceeding the operating system memory limit for a 32-bit application. The available memory for ITNM core processes varies by platform: Linux/Solaris 4 GB per process, zLinux 2 GB, AIX 3.25 GB, and Windows 32/64-bit 2 GB [S2]. If the poller is running on a platform with a lower limit, it can exhaust memory even with the FP4 fix.

To diagnose further, collect a memory usage audit of the poller process, statistics on the number of monitors configured, and the relevant configuration and log files, as described in the diagnostic guidance [S3]. Also include the standard MustGather data for ITNM core components, since `ncp_poller` is a core component [S5].

<details><summary>Exact Packed Source Excerpts (SHA-256: `1417b5f6c50d428a…`)</summary>

```text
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

[S4] (swg1IV75424.txt, PROBLEM SUMMARY)
Title: IBM IV75424: MALLOC_ARENA_MAX SHOULD NOT BE SET ON SUSE LINUX SYSTEMS. ITNM MAY FAIL TO START. - United States

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * SuSE Linux users.                                            *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * After applying                                               *
   * 3.9.0.4-TIV-ITNMIP-IF0001-CORE.Linux.V39.116.tar             *
   * on a certain SUSE 10 SP4 machine we noticed that ITNM would  *
   * no                                                           *
   * longer start.                                                *
   * It would time out when requesting the status of the          *
   * processes                                                    *
   * with the following error:                                    *
   *                                                              *
   * Network Manager:                                             *
   *                                                              *
   *   Domain:  SOME_DOMAIN                                       *
   *                                                              *
   *       ncp_ctrl               RUNNING  PID=26512 SOME_DOMAIN  *
   *                                                              *
   * GenericRPC::OnTimeOut() - Request Timed Out - reply subject  *
   * was                                                          *
   * INBOX/ncp_perl_27803_SOME_DOMAIN1                            *
   *                                                              *
   *       Request to ncp_ctrl timed out                          *
   ****************************************************************
   * RECOMMENDATION:                                              *
   * The following fixpacks will contain the fix:                 *
   * | fix pack | 3.9.0-ITNMIP-FP0005                             *
   * | fix pack | 4.1.0-ITNMIP-FP0001                             *
   * | fix pack | 4.1.1-ITNMIP-FP0002                             *
   ****************************************************************

PROBLEM CONCLUSION
 *  In ncp_common, we should set MALLOC_ARENA_MAX=1 only if not on
   SuSE.
   
               # IV75424 - Set only if not on SuSE
               if [ ! -f /etc/SuSE-release ]; then
                   MALLOC_ARENA_MAX=1
                   export MALLOC_ARENA_MAX
               fi

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV75424
   
   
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
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2015-07-23
   
   
 * CLOSED DATE
   2015-09-25
   
   
 * LAST MODIFIED DATE
   2015-09-25
   
   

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
   
   
 * R410 PSN
   UP
   
   
 * R410 PSY
   UP
   
   
 * R411 PSN
   UP
   
   
 * R411 PSY
   UP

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

[S6] (swg1IV19812.txt, Overview)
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
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_06

**Question:** Daylight Saving Time changes effect on CICS TS

How does the Daylight Saving Time (DST) time change affect CICS Transaction Server for z/OS and z/VSE (CICS TS)? I would like to know when DST begins and ends in my country, and if there are any actions that I will need to take for CICS when the time changes. 

**Response A:**
The provided excerpts describe the effects of Daylight Saving Time (DST) changes on CICS Transaction Server for z/OS and z/VSE, and the actions you should take. However, **they do not contain any information about when DST begins and ends in your country** — that part of your question cannot be answered from these sources.

---

## How DST changes affect CICS TS

When the z/OS system clock is changed for DST (spring forward or fall back), a mismatch can occur between the **CICS LOCAL TIME** and the **MVS SYSTEM TIME**. CICS stores its own local time internally and does not automatically re-synchronize with the system clock unless you take action [S1].

If the clocks are not synchronized, you may experience:

- **Time difference between CICS and z/OS messages** — CICS messages remain off by an hour until a `PERFORM RESET` or region recycle [S1].
- **`EXEC CICS START` commands with an explicit future `TIME` parameter starting immediately** — this occurs after the clock is moved back, because parts of CICS still think the time is one hour ahead [S2].
- **Abend `AICG` and `EYUCS0204W` timeouts, and CMAS hangs** in CICSPlex SM, caused by interval control no longer functioning properly after a time change [S3].
- **`DFHTM1781` and `CEMT SHUTDOWN` task hangs** — CICS regions may hang during shutdown if the time change was not handled [S4].
- **End-of-day statistics running at 01:00 instead of midnight** after a spring-forward change, when `AUTORESETTIME=YES` is set [S5].

---

## Actions you need to take

1. **Immediately after the system time change**, enter:
   - `CEMT PERFORM RESET`, or
   - `EXEC CICS RESETTIME`
   
   in every running CICS region to synchronize CICS time-of-day with the system time-of-day [S1][S2]. Do **not** wait until midnight [S1].

2. **Set the SIT parameter `AUTORESETTIME`** to:
   - `YES` — CICS automatically issues a `PERFORM RESET` at the next local midnight if the time difference exceeds 30 minutes [S1][S5].
   - `IMMEDIATE` — recommended for CICSPlex SM CMASs to avoid timeouts and hangs [S3][S4].
   
   If left at `NO` (the default), CICS will issue message `DFHAP1500` indicating that a `CEMT PERFORM RESET` is required [S1].

3. **For CICSPlex SM**, synchronize the **CMAS and WUI server address spaces** as well — either by issuing `CEMT PERFORM RESET` / `EXEC CICS RESETTIME` in the CMAS, or by recycling the CMAS [S1][S3].

4. **Verify synchronization** by checking the SYSLOG — if the timestamps of MVS messages and CICS messages do not coincide, they are out of sync. You can also check for message `DFHIC0801`, which is issued whenever the CICS local date/time is altered (e.g., at midnight reset, or at `PERFORM RESET`) [S1].

5. **Note**: If you set clocks back, end-of-day statistics may be written twice [S5]. Also, if a region is already hung due to a time change, you may need to cancel it [S4].

---

## When DST begins and ends in your country

The provided excerpts do **not** contain any information about DST start/end dates for any country. To determine the DST transition dates for your location, you will need to consult an external source (e.g., your national time authority or a timezone database). The actions above should be taken at each DST transition, whenever the z/OS system clock is changed.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain information about when Daylight Saving Time begins and ends in any specific country. The excerpts only discuss the effects of DST changes on CICS and the actions to take, but do not provide DST transition dates for any country.

However, regarding the actions you will need to take for CICS when the time changes, the provided sources contain the following guidance:

**Synchronize CICS time with the system time:**
- Enter `CEMT PERFORM RESET` (or `EXEC CICS RESETTIME`) to synchronize the CICS time-of-day with the system time-of-day [S1][S2][S3][S4]. This should be done as quickly as possible following the system clock time change [S2].
- If CICS is down when you change the system time-of-day, the CICS time-of-day will be reset automatically when you bring CICS back up [S1].

**Set the AUTORESETTIME SIT parameter:**
- Set `AUTORESETTIME=YES` so CICS automatically issues a PERFORM RESET at the next local midnight if the CICS time-of-day differs from the system time-of-day by more than 30 minutes [S1][S5].
- Set `AUTORESETTIME=IMMEDIATE` so CICS automatically issues a PERFORM RESET immediately when the time change occurs [S3][S4].
- If `AUTORESETTIME` is set to NO (or left at default), CICS does not automatically update the CICS time-of-day and issues message DFHAP1500 indicating that a `CEMT PERFORM RESET` is required [S1].

**For CICSPlex SM (CPSM):**
- The system time-of-day and CICS time-of-day need to be synchronized on the CPSM CMAS and WUI server address spaces as well [S1].
- Specify `AUTORESETTIME=IMMEDIATE` in your CMASs, or use `CEMT PERFORM RESET` / `EXEC CICS RESETTIME` in the CMAS, or recycle the CMAS [S3].

**Before SHUTDOWN:**
- Enter `CEMT PERFORM RESET` before entering the SHUTDOWN command to avoid hangs [S4].

**Verification:**
- Check the SYSLOG for time stamps; if MVS message time stamps do not coincide with CICS message time stamps, they are out of sync [S1].
- Look for message DFHIC0801, which is created at midnight when the CICS local date and time is altered [S1].

**Known issues after DST changes:**
- `EXEC CICS START` commands with an explicit `TIME` parameter in the future may start immediately after the clock is moved back [S2].
- Statistics end-of-day time may be incorrectly set at one hour past midnight after a DST change [S5].
- CMAS hangs and abend AICG can occur [S3].
- CEMT SHUTDOWN task hangs can occur [S4].

<details><summary>Exact Packed Source Excerpts (SHA-256: `e09fc42d68b91a88…`)</summary>

```text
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

[S2] (swg1PM52109.txt, Overview)
Title: IBM PM52109: EXEC CICS START COMMANDS WHICH SPECIFY AND EXPLICIT TIME IN THE FUTURE START IMMEDIATELY, AFTER Z/OS SYSTEM CLOCK IS MOVED BACK. - United States

Text:
z/os  A FIX IS AVAILABLE
Obtain the fix for this APAR.


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.

ERROR DESCRIPTION
 *  Immediately following the setting backward by 1 hour of the
   z/OS system clock (in support of a change from Daylight Saving
   Time to Standard Time) EXEC CICS START commands that specify
   an explicit time (using the TIME parameter) that is less than
   1 hour into the future beyond EIBTIME, will start immediately.
   .
   Here is a trace entry that shows this happening:
   .
   START TRANSID('FIC2' AT X'800523E0') TIME(32500 AT X'298417D8')
   TASK-62996 TCB-QR /008F81A0 RET-80082436 TIME-04:24:10
   4-0000  0032410C 0111310F E3D9D5F1 0062996C
     0010  00000000 00000000 0000000E 06000000
   .
   The above trace entry shows pieces of an AP E160 trace entry
   that is produced when Trace Component EI is set to level 1-2.
   It shows an EXEC CICS START command.   Data Area 4 traces the
   EIB.  The 1st word of that, 0032410C, is EIBTIME. This EIBTIME
   is 03:24:10. The TIME-04:24:10 in the 2nd line shows that at
   least part of CICS considers the time to be 04:24:10.  And the
   TIME(32500) on the 1st line shows that the EXEC CICS START
   command is specifying a time of 03:25:00.
   .
   At time of this START command z/OS considered the local time
   to be 03:24:10 .  But parts of CICS, since no EXEC CICS or
   CEMT PERFORM RESET has been done following the setting backwards
   of the system clock, think the local time is 04:24:10.  So
   while the TIME parameter of 03:25:00 is in the future with
   respect to EIBTIME and, therefore, the application program, it
   is in the past with respect to part of CICS.  That is why the
   START is actioned immediately.
   .
   Prior to some recent CICS APARs, in this interval between a
   setting backwards by 1 hour of the system clock, and an EXEC
   CICS or CEMT PERFORM RESET, EIBTIME would not contain the
   changed z/OS local time.  Instead it would continue to be set
   by CICS as if the system clock change had not happened.  So
   in the example above prior to the recent CICS APARs, even though
   the changed z/OS local time is 03:24:10, the trace entry time
   would be 4:24:10 and EIBTIME would be 4:24:10 and therefore the
   TIME specified on the START would be 4:25:00.
   .
   CICS/TS 3.2 APAR PK48346 [http://www-01.ibm.com/support/docview.wss?uid=swg1PK48346] changed CICS so that EIBTIME is
   updated with the up-to-the-second correct z/OS local time
   following an EXEC CICS ASKTIME.
   .
   CICS/TS 3.2 APAR PM26742 [http://www-01.ibm.com/support/docview.wss?uid=swg1PM26742] and CICS/TS 4.1 APAR PM26726 [http://www-01.ibm.com/support/docview.wss?uid=swg1PM26726] changed
   CICS so that EIBTIME is updated with the up-to-the-second
   correct z/OS local time from the beginning of the task, without
   an EXEC CICS ASKTIME having to be issued.
   .
   Let's say that at local time 2AM, the z/OS system clock is
   changed backwards so that the new local time is 1AM.  Without
   PM26742 [http://www-01.ibm.com/support/docview.wss?uid=swg1PM26742] or PM26726 [http://www-01.ibm.com/support/docview.wss?uid=swg1PM26726] applied, at 1:59:59 (prior to the change)
   a new task's EIBTIME would be setup as 01:59:59.  And then
   2 seconds later (after the change and the new local time is
   01:00:01), a new task's EIBTIME would be setup as 02:00:01.
   .
   But with either of those APARs applied, at 1:59:59 (prior to the
   change) a new task's EIBTIME would be setup as 01:59:59.  And
   then 2 seconds later (after the change and the new local time
   is 01:00:01), a new task's EIBTIME would be setup as 01:00:01.

LOCAL FIX
 *  Do CEMT PERFORM RESET as quickly as possible following the
   z/os sytem clock time change.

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

[S4] (swg21379964.txt, CAUSE)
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

[S5] (swg1PK94759.txt, Overview)
Title: IBM PK94759: AFTER CHANGE TO DAYLIGHT SAVINGS, STATISTICS END-OF-DAY TIME IS INCORRECTLY SET AT ONE HOUR PAST MIDNIGHT. - United States

Text:
z/os  A FIX IS AVAILABLE
Obtain the fix for this APAR.


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  After change to daylight savings, Statistics End-of-Day Time is
   incorrectly set at one hour past midnight.
   
   
    
   
   

LOCAL FIX
 *  n/a
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: All CICS users.                              *
   ****************************************************************
   * PROBLEM DESCRIPTION: After moving the system clock forward   *
   *                      1 hour for daylight saving time, CICS   *
   *                      end-of-day (EOD) statistics ran at      *
   *                      01:00 instead of midnight.              *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   SIT parameter AUTORESETTIME=YES was specified.  This causes
   DFHAPTIM to issue a PERFORM RESET to synchronize the CICS date
   and time-of-day with the system date and time-of-day at the next
   local midnight if they differ by more than 30 minutes.  This
   worked correctly but now CICS end-of-day statistics ran at 01:00
   (one am, 1 o'clock) instead of midnight.
   
   The end-of-day statistics collection is controlled by a periodic
   timer event which runs at midnight.  This runs, is temporarily
   marked as expired and then reset to run 24 hours later.
   However, DFHTISR does not reset the expiry time in an expired
   timer request element (TRE).
   
   Additional keywords: TRE_EXPIRY_TIME
   
   
    
   
   

PROBLEM CONCLUSION
 *  Procedure RESET_LOCAL_TIME in DFHTISR has been changed to reset
   the expiry time of an expired periodic alarm call timer request
   element.
   
   Procedure CLEANUP in DFHTISR has been changed so that 24 hours
   is no longer added to the expiry time of an expired periodic
   alarm call timer request element if the expiry time has already
   been reset in procedure RESET_LOCAL_TIME.
   
   The CICS Transaction Server for z/OS Version 4 Release 1 CICS
   Supplementary Data Areas manual, GC34-7015-00, will be updated
   as follows:
   
   Add flag TRE_RESET_PERFORMED to the TIMER_REQUEST_ELEMENT
   definition at offset (49) as follows:
   
    (49)   UNSIGNED        1     TRE_FLAGS         various flags
            1...  ....           TRE_EXPIRED       Expired, and
                                                   notify in
                                                   progress
            .1..  ....           TRE_CANCELLED     Is it cancelled?
            ..1.  ....           TRE_ORIGIN_       expiry of 1st
                                 INTERVAL_EXPIRED  interval
            ...1  ....           TRE_RESET_        local times
                                 TIME_PROCESSED    adjusted?
            ....  1...           TRE_RESET_        RESET while
                                 PERFORMED         EXPIRED
            ....  .1..           *                 unused
            ....  ..1.           *                 unused
            ....  ...1           *                 unused
   
   The CICS Transaction Server for z/OS Version 4 Release 1 CICS
   System Definition Guide, SC34-6999-00, will be updated as
   follows:
   
   A note will be added to the description of the YES value of
   system initialization parameter AUTORESETTIME in section "The
   system initialization parameter descriptions":
   
   "YES  CICS issues a PERFORM RESET command to synchronize the
         CICS time-of-day with the system time-of-day.
   
         Note: Setting clocks back may result in end-of-day
         statistics to be written twice."
   
   
    
   
   

TEMPORARY FIX
 *  FIX AVAILABLE BY PTF ONLY
   
   
    
   
   

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PK94759
   
   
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
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2009-08-26
   
   
 * CLOSED DATE
   2009-09-30
   
   
 * LAST MODIFIED DATE
   2009-11-04
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
    PK86581 [http://www-01.ibm.com/support/docview.wss?uid=swg1PK86581]
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
    UK50669
   
   

MODULES/MACROS
 *  DFHTIA   DFHTIAD  DFHTISR
   
   
    
   
   

Publications Referenced GC34701500 SC34699900 FIX INFORMATION
 * FIXED COMPONENT NAME
   CICS TS Z/OS V4
   
   
 * FIXED COMPONENT ID
   5655S9700
   
   

APPLICABLE COMPONENT LEVELS
 * R600 PSY UK50669 [HTTPS://WWW14.SOFTWARE.IBM.COM/WEBAPP/SET2/ORDERMEDIA/SHOPCART?PTFS=UK50669]
   UP09/10/07 P F910
   
   

FIX IS AVAILABLE
 * SELECT THE PTF APPROPRIATE FOR YOUR COMPONENT LEVEL. YOU WILL BE REQUIRED TO SIGN IN. DISTRIBUTION ON PHYSICAL MEDIA IS NOT AVAILABLE IN ALL COUNTRIES.
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_07

**Question:** BPM AppTarget startup hangs during startup



During startup of the apptarget, JVM hangs with the following messages

[9/8/14 14:11:01:709 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W - The system has been waiting for the group replication lock to be released for the last 10 minutes. [9/8/14 14:11:32:810 CDT] 00000022 ThreadMonitor W WSVR0605W: Thread "server.startup : 0" (0000001f) has been active for 654582 milliseconds and may be hung. There is/are 1 thread(s) in total in the server that may be hung. at java.lang.Thread.sleep(Native Method) at java.lang.Thread.sleep(Thread.java:896) at com.lombardisoftware.server.core.GroupCore.getAllGroups(GroupCore.java:545) at com.lombardisoftware.server.ejb.security.SecurityCore.listAllGroups(SecurityCore.java:566) at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method) at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:60) at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:37) at java.lang.reflect.Method.invoke(Method.java:611) ... [9/8/14 14:21:02:662 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W - The system has been waiting for the group replication lock to be released for the last 20 minutes. [9/8/14 14:31:03:193 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W -The system has been waiting for the group replication lock to be released for the last 30 minutes. [9/8/14 14:41:03:749 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W -The system has been waiting for the group replication lock to be released for the last 40 minutes.

**Response A:**
The hang in `GroupCore.getAllGroups()` during startup is consistent with a concurrency issue described in [S3], where group synchronization starts before required EJB resources are available, causing a lock that blocks the server startup thread. The stack trace in [S1] shows the same `GroupCore.getAllGroups()` method hanging in the `server.startup` thread, and [S3] specifically references an `AppTarget` cluster context in a similar failure.

**Local workaround:** After the application server has started, stop and restart the IBM BPM Teamworks application from the administrative console [S3].

**Permanent fix:** Apply APAR JR55293, available in IBM BPM V8.5.6.0 Cumulative Fix 2, which changes the initialization sequence to run group synchronization only when all resources are available [S3].

Note: The exact `CWLND0004W` message in your log is not present in the provided excerpts, but the underlying symptom (startup thread blocked in `GroupCore.getAllGroups`) matches the scenario described in [S3]. If the lock is not released after the expected timeout, the issue may be more severe than the concurrency problem described there, but based on the available evidence, [S3] is the most relevant reference.

**Response B:**
Based on the provided evidence, the startup hang you are experiencing is a **related/possible scenario**, not a confirmed root cause, because no excerpt exactly matches your specific symptom (waiting for the group replication lock, CWLND0004W, with `getAllGroups` at `GroupCore.java:545`).

**Most relevant source: [S1]**

[S1] describes a hung thread during IBM BPM server startup with a nearly identical stack trace:

- Thread `"server.startup : 0"` reported as potentially hung (WSVR0605W) [S1]
- Stack trace shows `com.lombardisoftware.server.core.GroupCore.getAllGroups` → `com.lombardisoftware.server.ejb.security.SecurityCore.listAllGroups` [S1]

However, [S1] mentions a **transaction timeout** as the accompanying symptom, not the `CWLND0004W` "waiting for group replication lock" message you see, and the line numbers differ (`GroupCore.java:518` in [S1] vs `GroupCore.java:545` in your log). Therefore, this is a **related scenario**, not a confirmed match for your exact error.

**Related concurrency issue: [S3]**

[S3] (APAR JR55293) describes concurrency issues during server startup that prevent group synchronization from starting. The problem summary states:

> "The group synchronization launched while the server started requires access to a EJB resource. If the EJB is not available, the thread must wait and a lock on the EJB cache is set. If the group synchronization is started too early, this lock prevents the server startup thread from updating the EJB cache and completing the load of the EJB." [S3]

This is conceptually similar to your situation (a lock preventing startup), but the stack trace in [S3] shows `ExternalGroupSynchronizer:run`, not `getAllGroups`, so it is **related but not a confirmed match**.

**Other related APARs:**

- [S4] (JR54084) describes transaction timeouts during startup caused by initialization steps requiring EJB resources that are not yet available. The stack trace shows `CommonServicesDelegate`, not `getAllGroups` — related but not a match.
- [S5] (JR53918) describes threads hanging during group synchronization when there are more than 50,000 group definitions. The stack trace shows `processDeletedUserGroups`, not `getAllGroups` — related but not a match.

**Recommended actions from the evidence:**

1. **Local workaround (from [S3]):** After the application server has started, stop and restart the IBM BPM Teamworks application from the administrative console. The application name follows the naming schema `IBM_BPM_Teamworks_<appTarget>` [S3].

2. **Permanent fix (from [S3]):** APAR JR55293 is fixed in IBM BPM V8.5.6.0 Cumulative Fix 2, which changes the initialization sequence to run group synchronization only when all resources are available [S3].

3. **Alternative local fix (from [S4]):** Restart the server [S4].

4. **If you have a large number of groups (>50,000):** APAR JR53918 provides a fix for IBM BPM V7.5.1.2 that ensures large group definitions are processed efficiently [S5].

**Important caveat:** The fix in [S3] (JR55293) applies to IBM BPM V8.5.6.0 CF2 and later. The fix in [S5] (JR53918) applies to IBM BPM V7.5.1.2. The fix in [S4] (JR54084) applies to V8.5 Refresh Pack 7. Since your environment/version is not specified in the question, verify which fix pack level you are on before applying any of these fixes.

<details><summary>Exact Packed Source Excerpts (SHA-256: `99b98fd27573b184…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg21682300.txt, Overview)
Title: IBM A hung thread occurs when starting the IBM Business Process Manager (BPM) server - United States

Text:
startup; start; hang; hung; getAllGroups; transaction timeout; timeout; WSVR0605Wl; 99999; LSW_USR TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When you start IBM Business Process Manager server, you see a hung thread and a transaction timeout in log file.

SYMPTOM
You may see the following messages in SystemOut.log file: 

[8/20/14 10:23:15:213 EDT] 00000003 ThreadMonitor W WSVR0605W: Thread "server.startup : 0" (00000017) has been active for 692993 milliseconds and may be hung. There is/are 1 thread(s) in total in the server that may be hung.
at java.lang.Thread.sleep(Native Method)
at java.lang.Thread.sleep(Thread.java:853)
at com.lombardisoftware.server.core.GroupCore.getAllGroups(GroupCore.java:518)
at com.lombardisoftware.server.ejb.security.SecurityCore.listAllGroups(SecurityCore.java:564)
at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:60)
at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:37)
at java.lang.reflect.Method.invoke(Method.java:611)
at org.springframework.aop.support.AopUtils.invokeJoinpointUsingReflection(AopUtils.java:310)
at org.springframework.aop.framework.ReflectiveMethodInvocation.invokeJoinpoint(ReflectiveMethodInvocation.java:182)
at org.springframework.aop.framework.ReflectiveMethodInvocation.proceed(ReflectiveMethodInvocation.java:149)
at com.lombardisoftware.utility.spring.TransactionInterceptor$1.call(TransactionInterceptor.java:52)
at com.lombardisoftware.utility.spring.ProgrammaticTransactionSupport$1.doInTransaction(ProgrammaticTransactionSupport.java:317)
at org.springframework.transaction.jta.WebSphereUowTransactionManager$UOWActionAdapter.run(

---

[S2] (swg21619620.txt, CAUSE)
Title: IBM A SqlIntegrityConstraintViolationException occurs during the group replication process for IBM Business Process Manager (BPM) - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When IBM Business Process Manager (BPM) is configured to use LDAP and LDAP has duplicate groups, a SqlIntegrityConstraintViolationException gets thrown during group replication process. Additionally, upon server startup, LDAP groups are not visible from WebSphere Application Server Administrative Console or Process Admin Console. 

SYMPTOM
Group replication is a process of synchronizing external security repositories with the Business Process Manager database. This process is kicked off at following times: 

 * Automatically during server start up. 
 * Internally when system components request with a Java™ Message Service (JMS) cache reset message. 
 * Manually when an administrator logs on to Process Admin Console and clicks theGroup Cache reset button.



With the previously described problem, the error messages are similar to the following text:
Caused by: com.lombardisoftware.client.delegate.BusinessDelegateException: PreparedStatementCallback; SQL [insert into LSW_USR_GRP_XREF (GROUP_ID,GROUP_NAME,DISPLAY_NAME,GROUP_TYPE,DESCRIPTION,GROUP_STATE,PARENT_GROUP_ID) values (?,?,?,?,?,?,?)]; Error for batch element #41: DB2 SQL Error: SQLCODE=-803, SQLSTATE=23505, SQLERRMC=2;DB2BPM.LSW_USR_GRP_XREF, DRIVER=3.61.65; nested exception is com.ibm.db2.jcc.am.SqlIntegrityConstraintViolationException: Error for batch element #41: DB2 SQL Error: SQLCODE=-803, SQLSTATE=23505, SQLERRMC=2;DB2BPM.LSW_USR_GRP_XREF, DRIVER=3.61.65

The stack trace is similar to the following text:
Caused by: com.ibm.db2.jcc.am.SqlIntegrityConstraintViolationException: Error for batch element #41: DB2 SQL Error: SQLCODE=-803, SQLSTATE=23505, SQLERRMC=2;DB2BPM.LSW_USR_GRP_XREF, DRIVER=3.61.65
at com.ibm.db2.jcc.am.ed.a(ed.java:672)
at com.ibm.db2.jcc.am.ed.a(ed.java:60)
at com.ibm.db2.jcc.am.ed.a(ed.java:127)
at com.ibm.db2.jcc.t4.cb.a(cb.java:480)
at com.ibm.db2.jcc.t4.cb.a(cb.java:69)
at com.ibm.db2.jcc.t4.q.a(q.java:57)


CAUSE
IBM Business Process Manager does not support duplicate groups across federated repositories. For example, consider the following scenarios that are not supported by IBM Business Process Manager: 

 * Group 'SALES' in a LDAP tree or branch and another group 'SALES' in the same LDAP sub-tree or sub-branch. 
 * Group 'SALES' in a LDAP tree or branch and another group 'SALES ' (note the trailing space) in the same LDAP sub-tree or sub-branch. 
 * Group 'SALES' in federated repository A (for example, Active Directory) and another group 'SALES' in federated repository B (for example, Tivoli). 
 * Group 'SALES' in federated repository A (for example, Active Directory) and another group 'SALES ' (note the trailing space) in federated repository B (for example, Tivoli).

RESOLVING THE PROBLEM
To resolve this issue, complete the following steps: 

 1. Stop the IBM Business Process Manager server.
    
    
 2. Make sure that you are using a user ID with the required permissions to update the database.
    
    
 3. Back up the BPMDB database.
    
    
 4. Apply APAR JR44698 [http://www-933.ibm.com/support/fixcentral/swg/selectFix?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Advanced&fixids=7.5.1.1-WS-BPM-IFJR44698&source=dbluesearch&function=fixId&parent=ibm/WebSphere]. This APAR logs all of the duplicate group names that are found across federated repositories. It is recommended that duplicate groups be either deleted or renamed.
    
    
 5. In your database, run the following query (after appropriate modifications to the schema name) to identify and delete all security groups that have trailing spaces in their names: 
    DELETE FROM BPMADMIN.LSW_USR_GRP_XREF WHERE GROUP_ID IN (SELECT GROUP_ID FROM BPMADMIN.LSW_USR_GRP_XREF WHERE GROUP_TYPE=0 AND GROUP_NAME LIKE '% ');
    
    
 6. Commit the changes into the database.
    
    
 7. Start the IBM Business Process Manager server and you should see that the SqlIntegrityConstraintViolationException exception is not thrown. 
    
    
 8. After the server starts, confirm that LDAP groups are visible using the WebSphere Application Server Administrative Console and the Process Admin Console.



[/support/docview.wss?uid=swg21619620&amp;aid=1]  


Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Business Process Manager Standard Security AIX, Linux, Linux zSeries, Solaris, Windows 8.0.1, 8.0, 7.5.1.1 Business Integration IBM Business Process Manager Express Security Linux, Linux zSeries, Windows 8.0.1, 8.0, 7.5.1.1

---

[S3] (swg1JR55293.txt, Overview)
Title: IBM JR55293: CONCURRENCY ISSUES OCCUR WHILE THE SERVER STARTS, PREVENTING GROUP SYNCHRONIZATION FROM STARTING - United States

Text:
  DIRECT LINKS TO FIXES
bpm.8570.cf2016.06.delta.repository.2of2 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=bpm.8570.cf2016.06.delta.repository.2of2&source=SAR]
bpm.8570.cf2016.06.delta.repository.1of2 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=bpm.8570.cf2016.06.delta.repository.1of2&source=SAR]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  When you start an IBM Business Process Manager (BPM) application
   cluster or stand-alone server, the IBM BPM related applications
   start, which involves certain initialization steps. In rare
   cases, these operations might lock each other and cause group
   synchronization to fail. In the SystemOut.log file of the
   server, you find stack traces similar to the following stack
   traces:
   [09/02/16 06:26:05:208 CET] 000000f1 GroupCore     E
   com.lombardisoftware.server.core.GroupCore
   ExternalGroupSynchronizer:run
   synchronization of external group fails with:
   
   com.lombardisoftware.core.TeamWorksException: Problems during
   replication of Groups, resetting Group Info cache
   at com.lombardisoftware.server.core.GroupCore.
     getAllGroupsInternal(GroupCore.java:1498)
   
   Caused by:
   com.lombardisoftware.client.delegate.BusinessDelegateException:
   Some object reference in the name "ejb/PersistenceServices"
   relative to the context "cell/clusters/PRD001.AppTarget" is
   invalid.
   
   Some possible causes include a context binding in the name which
   refers to a destroyed context, or an object binding which
   contains an invalid EJBHome reference.
   
   
    
   
   

LOCAL FIX
 *  After your application server has started, you can stop and
   restart the IBM BPM Teamworks application from the
   administrative console.
   
   Note: The application name depends on your node and server name
   and follows the naming schema
   
   IBM_BPM_Teamworks_<appTarget>
   
   where <appTarget> either is the application cluster name (IBM
   BPM Advanced or IBM BPM Standard) or the node name and server
   name of the stand-alone server (IBM BPM Express or IBM
   Integration Designer).
   
   
    
   
   

PROBLEM SUMMARY
 *  The group synchronization launched while the server started
   requires access to a EJB resource. If the EJB is not available,
   the thread must wait and a lock on the EJB cache is set. If the
   group synchronization is started too early, this lock prevents
   the server startup thread from updating the EJB cache and
   completing the load of the EJB. After two minutes, the group
   synchronization thread stops with a timeout and the lock is
   released. The server thread finishes the start up procedure, but
   the group synchronization fails.
   
   
    
   
   

PROBLEM CONCLUSION
 *  A fix is available for IBM BPM V8.5.6.0 Cumulative Fix 2 that
   changes the initialization  sequence to run the group
   synchronization only when all resources are available.
   
   On Fix Central (http://www.ibm.com/support/fixcentral), search
   for JR55293:
   
   1. Select IBM Business Process Manager with your edition from
     the product selector, the installed version to the fix pack
     level, and your platform, and then click Continue.
   
   2. Select APAR or SPR, enter JR55293 , and click Continue.
   
   When you download fix packages, ensure that you also download
   the readme file for each fix. Review each readme file for
   additional installation instructions and information about the
   fix.
   
   
    
   
   

TEMPORARY FIX
 *  Not applicable
   
   
    
   
   

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR55293
   
   
 * REPORTED COMPONENT NAME
   BPM STANDARD
   
   
 * REPORTED COMPONENT ID
   5725C9500
   
   
 * REPORTED RELEASE
   856
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2016-02-17
   
   
 * CLOSED DATE
   2016-04-07
   
   
 * LAST MODIFIED DATE
   2016-04-07
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   BPM STANDARD
   
   
 * FIXED COMPONENT ID
   5725C9500
   
   

APPLICABLE COMPONENT LEVELS
 * R856 PSY
   UP

---

[S4] (swg1JR54084.txt, Overview)
Title: IBM JR54084: TRANSACTION TIMES OUT WHEN THE SERVER STARTS - United States

Text:
  A FIX IS AVAILABLE
Version 8.5 Refresh Pack 7 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24041575]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  When you start an IBM Business Process Manager (BPM) application
   cluster or stand-alone server, the IBM BPM related applications
   start, which involves certain initialization steps. In rare
   cases, these operations might lock each other and cause the
   transactions to time out. In the SystemOut.log file of the
   server, you find Java stack traces similar to the following
   stack traces:
   
   [11.4.2015 20:27:07:454 CEST] 00000056 TimeoutManage I
   WTRN0006W:Transaction
   IBM_BPM_Teamworks_PRODSingleCluster#twcore-ejb.jar#SchedulerInit
   ializer0000014CA9BA657A0000000126E77D1C356F0AA994C65FBEDCC555713
   5ABD14D8FB50C450000014CA9BA657A0000000126E77D1C356F0AA994C65FBED
   CC5557135ABD14D8FB50C4500000001 has timed out after 120 seconds.
   [11.4.2015 20:27:07:455 CEST] 00000056 TimeoutManage I
   WTRN0124I: When the timeout occurred the thread with which the
   transaction is, or was most recently, associated was
   Thread[server.startup : 2,5,main]. The stack trace of this
   thread when the timeout occurred was:
   com.ibm.ejs.container.EJSWrapperCommon.pinOnce(EJSWrapperCommon.
   java:1331)
   com.ibm.ejs.container.WrapperManager.preInvoke(WrapperManager.ja
   va:259)
   com.ibm.ejs.container.EJSContainer.preInvokeForStatelessSessionC
   reate(EJSContainer.java:3949)
   com.ibm.ejs.container.EJSContainer.preInvoke(EJSContainer.java:2
   955)
   com.lombardisoftware.server.ejb.commonservices.EJSRemoteStateles
   sCommonServicesHome_3a1d8f9d.create(Unknown Source)
   com.lombardisoftware.server.ejb.commonservices._CommonServicesHo
   me_Stub.create(_CommonServicesHome_Stub.java:238)
   com.lombardisoftware.client.delegate.CommonServicesDelegateDefau
   lt.getStub(CommonServicesDelegateDefault.java:99)
   com.lombardisoftware.client.delegate.CommonServicesDelegateDefau
   lt$6.run(CommonServicesDelegateDefault.java:256)
   
   Consequently, several IBM BPM operations fail.
   
   
    
   
   

LOCAL FIX
 *  Restart the server.
   
   
    
   
   

PROBLEM SUMMARY
 *  Certain initialization steps that occur when the server starts
   require access to EJB resources. These resources become
   available when the EJB module they are contained in has started.
   When the initialization steps started, all resources had not
   started. As a result, two resources waited on each other,
   causing the timeout.
   
   
    
   
   

PROBLEM CONCLUSION
 *  A fix that changes the initialization steps to run when all
   resources are guaranteed to be available is included in an IBM
   Business Process Manager (BPM) V8.5 cumulative maintenance
   vehicle. For more information, see "Product maintenance
   strategy for IBM Business Process Manager V8.5.6.0 and later" at
   http://www.ibm.com/support/docview.wss?uid=swg21964995. [http://www.ibm.com/support/docview.wss?uid=swg21964995.]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR54084
   
   
 * REPORTED COMPONENT NAME
   BPM STANDARD
   
   
 * REPORTED COMPONENT ID
   5725C9500
   
   
 * REPORTED RELEASE
   856
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2015-08-17
   
   
 * CLOSED DATE
   2016-08-12
   
   
 * LAST MODIFIED DATE
   2016-08-12
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   BPM STANDARD
   
   
 * FIXED COMPONENT ID
   5725C9500
   
   

APPLICABLE COMPONENT LEVELS
 * R856 PSY
   UP
   
   
 * R857 PSY
   UP

---

[S5] (swg1JR53918.txt, Overview)
Title: IBM JR53918: THREADS HANG IN GROUPCORE.PROCESSDELETEUSERGROUPS WHILE THE SERVER STARTS - United States

Text:
  DIRECT LINKS TO FIXES
7.5.1.2-WS-BPM-IFJR53918 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=7.5.1.2-WS-BPM-IFJR53918&source=SAR]
Version 8.5 Refresh Pack 7 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24041575]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  You might experience threads hanging while the server starts as
   the server tries to synchronize a large number of user group
   definitions (more than 50 thousand entries) and the number of
   retrieved groups is greater than the number of groups already
   available in the database.
   
   You might see hanging threads with the following stack trace:
   
   Thread "server.startup : 0" (00000011) has been active for
   702995 milliseconds and may be hung. There is/are 1 thread(s)
   in total in the server that may be hung.
    at java.util.LinkedList.contains(LinkedList.java:485)
    at java.util.AbstractSet.removeAll(AbstractSet.java:106)
    at com.lombardisoftware.server.core.GroupCore.
     processDeletedUserGroups(GroupCore.java:631)
    at com.lombardisoftware.server.core.GroupCore.
     getAllGroupsInternal(GroupCore.java:593)
    at com.lombardisoftware.server.core.GroupCore.
     getAllGroups(GroupCore.java:572)
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  While the server starts, IBM BPM synchronizes all group
   definitions between the applied user registry and the IBM BPM
   database. Before these updates take effect in the database, IBM
   BPM updates the set of groups already available in the database
   by removing entries from the set of groups retrieved from the
   applied user registry. Because a Java core function is used that
   performs very slowly, Java threads might hang if the number of
   retrieved groups is greater than the number of groups already
   available in the database and both the number of already
   available groups and the retrieved groups is very large, such as
   more than 50 thousand entries.
   
   
    
   
   

PROBLEM CONCLUSION
 *  A fix is available for IBM BPM V7.5.1.2 that ensures even large
   existing group definitions are processed efficiently by using a
   different group-removal procedure. This procedure ensures the
   processing time is linear depending on the number of group
   entities.
   
   On Fix Central (http://www.ibm.com/support/fixcentral), search
   for JR53918:
   
   1. Select IBM Business Process Manager with your edition from
     the product selector, the installed version to the fix pack
     level, and your platform, and then click Continue.
   
   2. Select APAR or SPR, enter JR53918, and click Continue.
   
   When you download fix packages, ensure that you also download
   the readme file for each fix. Review each readme file for
   additional installation instructions and information about the
   fix.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR53918
   
   
 * REPORTED COMPONENT NAME
   BPM STANDARD
   
   
 * REPORTED COMPONENT ID
   5725C9500
   
   
 * REPORTED RELEASE
   751
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2015-07-23
   
   
 * CLOSED DATE
   2015-09-17
   
   
 * LAST MODIFIED DATE
   2015-09-17
   
   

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
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_08

**Question:** How to Create an Application with the the Websphere Adapter for Flat File using Hex05 delimeter?

How to Create an Application with the the Websphere Adapter for Flat File using Hex05 delimeter? 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The excerpts mention that the WebSphere Adapter for Flat Files only supports `text/xml` content type and that custom data bindings are required for other content types such as Delimited, FixedWidth, or NameValue [S1]. They also discuss delimiter issues for the ASCII file separator character (hex `1C`) [S2] and file content encoding problems [S3], but none of the provided sources describe how to create an application using a `Hex05` delimiter.

Missing: specific configuration steps or documentation for using a `Hex05` delimiter with the WebSphere Adapter for Flat File.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts discuss various Flat File adapter issues (custom data bindings, delimiter recognition for hex 1C, file encoding, retrieve failures, etc.) but none provide instructions for creating an application with a Hex05 delimiter.

<details><summary>Exact Packed Source Excerpts (SHA-256: `3d90f7b13ab46870…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg21269631.txt, RESOLVING THE PROBLEM)
Title: IBM WebSphere Adapter for FlatFiles V6.0.2 requires custom data bindings for content types other than text/xml - United States

Text:
waffv602mote TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 The only content type supported by IBM WebSphere Adapter for FlatFiles is text/xml. For other content types, for example Delimited, FixedWidth, or NameValue, you must provide custom data bindings. 

RESOLVING THE PROBLEM
Use the information on creating a custom data binding provided in Making the business object name optional for FixedWidth DataBindings in inbound and outbound scenarios of the Adapter for Flat Files. [http://www.ibm.com/support/docview.wss?uid=swg21256263] The SampleDataBindings.zip file in the document contains the source files for Fixed Width data bindings that you can use to create your own data bindings.

RELATED INFORMATION
 Technote 1256263 [http://www.ibm.com/support/docview.wss?uid=swg21256263]

---

[S2] (swg21194736.txt, RESOLVING THE PROBLEM)
Title: IBM <FS> delimiter is not recognized - United States

Text:
MQIINFO ASCII file separator character (ASCII 28; hex 1C) not recognized <FS>. TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 You define a IBM Integration Bus (IIB) or WebSphere Message Broker (WMB) message set with TDS wire format. Data Element Separation is set to All Elements Delimited. The Delimiter needs to be the ASCII file separator character (ASCII 28, hex 1C). The Help file says that the mnemonic is <FS>. Your messages do not parse correctly, and the file separator character is not recognized as delimiter. 

RESOLVING THE PROBLEM
Ensure that your input bitstream has the correct codepoints for the file separator character. This must be consistent with the CodedCharSetId. 

 * If you have one header, then CodedCharSetId is derived from MQMD.CodedCharSetId 
 * If you have more than one header, then the CodedCharSetId is derived from the last header, not the MQMD.CodedCharSetId value.
   

Additional information 
When an input bitstream is parsed by the MRM, internal conversions will occur from the CodedCharSetId of the message body to Unicode, and then the separation process will occur. Therefore you need to ensure that your input bitstream has the correct codepoints for the file separator character, which is consistent with the CodedCharSetId. 

For example, if the MQMD.CodedCharSetId is codepage 819 or 500, then the file separator is x'1c', and this would be converted to x'001c' in Unicode. However, if you specify an MQMD.CodedCharSetId of 437 for the input messages, then x'1c' is NOT the file separator character for this codepage. X'1c' is the Delete character in codepage 437 and x'1A' is actually the file separator character and this would be converted to x'001c' in Unicode. 

Throughout this technote, reference to the MQMD.CodedCharSetId has been made. It should be noted that, the message body codepage is actually represented by the CodedCharSetId of the last header in the input message. So if you did have other headers, then it would be the CodedCharSetId of this last header, not the MQMD.CodedCharSetId value.  


Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Integration Bus Application Development 9.0 All Editions 
HISTORICAL NUMBER
 71868 999 000 

PRODUCT ALIAS/SYNONYM
 WMB MB WebSphere Message Broker IBM Integration Bus IIB IBMIB MQ Integrator WBIMB WBI-MB MQSI WMQI

---

[S3] (swg21383864.txt, CAUSE)
Title: IBM Debugging tips for File content encoding while using Websphere Adapter for Flat File - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 This technote outlines the correct process for configuring File content encoding to avoid file content encoding issues while using Websphere Adapter for Flat File. 

SYMPTOM
File content encoding issues are in the form of exceptions and can be observed in the trace.log file.


CAUSE
File content encoding issues can occur primarily due to the wrong file content encoding configuration settings.

DIAGNOSING THE PROBLEM
Following are the File content encoding exceptions that are displayed in the trace.log file: 

1.) Caused by: commonj.connector.runtime.DataHandlerException: java.io.IOException: Invalid byte 2 of 3-byte UTF-8 sequence.
at com.ibm.wbiserver.datahandler.xml.XMLDataHandler.transformInputStreamToDataObject(XMLDataHandler.java:372)
at com.ibm.wbiserver.datahandler.xml.XMLDataHandler.transform(XMLDataHandler.java:81)
at com.ibm.j2ca.extension.emd.runtime.ChildDataHandlerDataBindingInvoker.transformToDataObject(ChildDataHandlerDataBindingInvoker.java:101)
at com.ibm.j2ca.extension.emd.runtime.EmbeddedNameFunctionSelector.generateEISFunctionName(EmbeddedNameFunctionSelector.java:98)
... 22 more
Caused by: java.io.IOException: Invalid byte 2 of 3-byte UTF-8 sequence.
at com.ibm.ws.bo.service.BOXMLSerializerImpl.load(BOXMLSerializerImpl.java:310)
at com.ibm.ws.bo.service.BOXMLSerializerImpl.readXMLDocumentWithOptions(BOXMLSerializerImpl.java:536)
at com.ibm.wbiserver.datahandler.xml.XMLDataHandler.transformInputStreamToDataObject(XMLDataHandler.java:363)
... 25 more

2.) Caused by: java.lang.RuntimeException: An invalid XML character (Unicode: 0x3) was 
found in the element content:PK 
at org.eclipse.emf.ecore.xmi.impl.XMLSaveImpl$Escape.convertText(XMLSaveImpl.java:3101)
at org.eclipse.emf.ecore.xmi.impl.XMLSaveImpl.getDatatypeValue(XMLSaveImpl.java:2758)
at com.ibm.ws.bo.bomodel.util.BOXMLSaveImpl.getTrueType(BOXMLSaveImpl.java:550)



RESOLVING THE PROBLEM
If similar issues are encountered as shown in the above trace.log, the issue is most 

 likely caused by the wrong file content encoding configuration settings while 
using Websphere Adapter for FlatFile. 


Change the file content encoding configuration settings to include the following:

1.) java.io.IOException: Invalid byte 2 of 3-byte UTF-8 sequence: This exception error is 
thrown when the event file contains special characters (For eg: Affrétement) and the event file is 
not created with the UTF-8 encoding, a simple text file that is created .
The following two options will help to resolve this issue:

a.) The event file having the special character should be created using the UTF-8 encoding.
OR
b.) We suggest to use the File content encoding as iso-8859-1.


2.) Caused by: java.lang.RuntimeException: An invalid XML character (Unicode: 0x3):
This exception error is thrown when the event file that is processed is of binary form and the 
file content encoding is configured as UTF-8. To resolve the issue, we suggest to configure 
the File content encoding as BINARY instead of UTF-8 to process the binary
files.

---

[S4] (swg21422095.txt, RESOLVING THE PROBLEM)
Title: IBM Retrieve operation fails with fixed width data handler and delimited data handler for WebSphere Adapter for FTP V6.1 and WebSphere Adapter for FlatFile V6.1 - United States

Text:
Fixed width data handler; Delimited data handler; FTP adapter v6.1; Flat File adapter v6.1; retrieve; retrieve operation; data transformation TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When trying to retrieve a file with data transformation using a delimited data handler, or a fixed width data handler for FTP Adapter or FlatFile adapter, the operation fails and Adapter throws a data binding exception. 

SYMPTOM
The Adapter throws a data binding exception when the retrieve operation with a data transformation is performed using a delimited data handler or a fixed width data handler.


RESOLVING THE PROBLEM
This is a known limitation with WebSphere Adapter for FTP V6.1 and with WebSphere Adapter for Flat File V6.1.

---

[S5] (swg21425708.txt, RESOLVING THE PROBLEM)
Title: IBM WebSphere Flat File Adapter processes failing async mediation event after server re-start - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 How to get the fix for WebSphere Flat File Adapter for failing asynchronous mediation event after server re-start. 

SYMPTOM
When WebSphere Flat File Adapter is configured for assured once delivery and events are being processed asynchronously, a failing event will be processed and archived successfully after server re-start. 

This is a known issue and a fix has been created to address it.


RESOLVING THE PROBLEM
Contact IBM WebSphere Flat File Adapter support to get the fix.

---

[S6] (swg27024018.txt, Overview)
Title: IBM Collection of WebSphere Adapter for Flat File Technotes - United States

Text:
 PRODUCT DOCUMENTATION

ABSTRACT
 This technical document is an index of the available WebSphere Adapter for Flat File technical notes, technical documentation and important flash messages. 

CONTENT
 

 1.  WebSphere Adapter for FlatFiles Version 6.0.2.2 Fail to Process Events [http://www-01.ibm.com/support/docview.wss?uid=swg21448638] 
     
     
 2.  Java API lastModified() method of java.io.File class limitation on UNIX [http://www-01.ibm.com/support/docview.wss?uid=swg21446506]
     
     
 3.  IBM WebSphere Adapter for Flat Files Version 7 not Moving files from Staging Directory to Output Directory [http://www-01.ibm.com/support/docview.wss?uid=swg21568541]
     
     
 4.  WebSphere Adapter for FlatFile throws NullPointerException during multi-threaded outbound append operations [http://www-01.ibm.com/support/docview.wss?uid=swg21512555]
     
     
 5.  FlatFile Adapter archiving with .null extension instead of .success or .fail [http://www-01.ibm.com/support/docview.wss?uid=swg21504645]
     
     
 6.  FlatFile adapter fails to process event file with unique constraint violation errors [http://www-01.ibm.com/support/docview.wss?uid=swg21449530]
     
     
 7.  Flat File adapter fails to process BOs in file after poll quantity [http://www-01.ibm.com/support/docview.wss?uid=swg21447414]
     
     
 8.  anyType datatype does not map to UnstructuredContent datatype when migrating from version 6.0.2 to 6.1 [http://www-01.ibm.com/support/docview.wss?uid=swg21446830]
     
     
 9.  Flat File adapter does not accurately sort by timestamp with timestamps are within the one second of one another [http://www-01.ibm.com/support/docview.wss?uid=swg21446607

---

[S7] (swg1JR48424.txt, Overview)
Title: IBM JR48424: FLAT FILE ADAPTER DOES NOT PROCESS ZERO LENGTH FILE - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  WebSphere Adapter for Flat Files 7.5.0.3 with WESB 7.5.1.1 on
   AIX 6.1.  For the inbound scenario, the Flat File adapter EIS
   binding export failed to process zero length file.  The zero
   length file remains in the event directory and blocks other
   files.  Have to move this zero length file out of the event
   directory to allow other files to be processed.
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  The FlatFile Adapter does not process the other files if there
   is any zero file length files present in the event directory.The
   files remains in the event directory.
   
   
    
   
   

PROBLEM CONCLUSION
 *  The issue is occuring because the BO content of the file is
   empty and it does not properly handled.So when splitting enabled
   the adapter throws an exception and stops polling.We have added
   a check and process for null empty files.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR48424
   
   
 * REPORTED COMPONENT NAME
   WEBS ADPT FLAT
   
   
 * REPORTED COMPONENT ID
   5724L7800
   
   
 * REPORTED RELEASE
   750
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2013-11-07
   
   
 * CLOSED DATE
   2013-11-21
   
   
 * LAST MODIFIED DATE
   2013-11-21
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   WEBS ADPT FLAT
   
   
 * FIXED COMPONENT ID
   5724L7800
   
   

APPLICABLE COMPONENT LEVELS
 * R750 PSY
   UP

---

[S8] (swg21288720.txt, CAUSE)
Title: IBM Common schemas for Adapter for Flat Files and Adapter for FTP conflict when service descriptions for the adapters are generated in the same module - United States

Text:
waffv61mote; common schemas TECHNOTE (FAQ)

QUESTION
 Can WebSphere Adapter for Flat Files and Adapter for FTP service descriptions exist in the same module? 

CAUSE
The common schemas in both Flat Files and FTP have the same name. 

ANSWER
The outbound service descriptions for Adapter for Flat Files and Adapter for FTP cannot be generated in the same module if both service descriptions use the same folder to store the generated schema files. 

Both Adapter for FTP and Adapter for Flat Files have schemas with the same name but with different namespaces and elements. The following list of response types have file names common to both adapters: 

 * CreateResponse.xsd 
 * AppendResponse.xsd 
 * OverwriteResponse.xsd 
 * ListResponse.xsd 
 * ExistsResponse.xsd 
 * RetrieveResponseWrapper.xsd


If the response types have business graphs, then response business graph files are also generated for the listed schema files. When you create the outbound service descriptions for the two adapters in the same module, the common schema files generated for the first adapter are replaced with those generated for the second adapter. To avoid this, either generate outbound service descriptions for the two adapters in separate modules, or create the schemas in different folders within the same module.
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_09

**Question:** Does Portal 6.1.x support Oracle 11g?



We are running Portal Server v6.1.0.6 and I need to know what the newest version of Oracle that is supported with the WPS 6.1.0.6?

Specifically, What version of Oracle 11g is?

**Response A:**
Yes, Portal 6.1.x supports Oracle 11g. This is confirmed by APARs PM12028 and PM21697, which address Oracle 11g helper class issues and provide fixes for Portal 6.1.0.6 [S2][S4]. For example, PM12028 states that after configuring Portal with Oracle 11g, the helper class was incorrectly set to Oracle 9i, and the fix was included in 6.1.0.6 [S2]. PM21697 further corrects Oracle helper class handling for 9i, 10g, and 11g, with fixes available for 6.1.0.6 [S4].

However, the provided excerpts do **not** explicitly list the specific Oracle 11g version supported for Portal 6.1.0.6. The only detailed Oracle 11g version information appears in [S1], which covers **Portal V6.1.0.5 and V6.1.5.2** (not 6.1.0.6) and lists:
- Oracle 11gR2 V11.2.0.1 (including RAC)
- Oracle 11gR1 V11.1.0.7 (including RAC)

Since [S1] does not apply to 6.1.0.6, and [S2]/[S4] confirm Oracle 11g support for 6.1.0.6 without specifying the version, the exact Oracle 11g version for 6.1.0.6 cannot be determined from the provided evidence. If you need the precise version for 6.1.0.6, additional documentation (e.g., the hardware/software requirements for Portal 6.1.0.6) would be required.

**Response B:**
Based on the provided excerpts, **Portal 6.1.x does support Oracle 11g**. For Portal V6.1.0.5 and V6.1.5.2, the supported Oracle 11g versions are **Oracle 11gR2 V11.2.0.1** and **Oracle 11gR1 V11.1.0.7** [S1]. For Portal 6.1.0.6 specifically, APARs **PM12028** and **PM21697** confirm that Oracle 11g is supported, as they address Oracle 11g helper class issues in 6.1.0.6 [S2][S4].

However, the provided excerpts do **not** specify the exact Oracle 11g version for Portal 6.1.0.6. The version information in [S1] applies to Portal V6.1.0.5 and V6.1.5.2, not to 6.1.0.6. Therefore, the specific Oracle 11g version supported with WPS 6.1.0.6 cannot be determined from the provided evidence.

<details><summary>Exact Packed Source Excerpts (SHA-256: `ba5a2f8909a4d3c3…`)</summary>

```text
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

[S2] (swg1PM12028.txt, Overview)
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

[S3] (swg21298347.txt, ANSWER)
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

[S4] (swg1PM21697.txt, Overview)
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

[S5] (swg27020885.txt, ABSTRACT)
Title: IBM WebSphere Portal V7.0.0.2 hardware and software requirements - United States

0.5 and future fix packs All Applicable Linux OS See Note #3 Oracle Database 10g Enterprise Edition Release 2 10.2.0.4 and future fix packs All Applicable Linux OS See Note #3 Oracle Database 10g Standard Edition Release 1 10.1.0.5 and future fix packs All Applicable Linux OS See Note #3 Oracle Database 10g Standard Edition Release 2 10.2.0.4 and future fix packs All Applicable Linux OS See Note #3 Oracle Database 11g Enterprise Edition Release 1 11.1.0.6 and future fix packs All Applicable Linux OS See Note #3 Oracle Database 11g Enterprise Edition Release 1 11.1.0.7 and future fix packs All Applicable Linux OS See Note #3 Oracle Database 11g Enterprise Edition Release 2 11.2.0.2 and future fix packs All Applicable Linux OS See Note #3 Oracle Database 11g Standard Edition Release 1 11.1.0.6 and future fix packs All Applicable Linux OS See Note #3 Oracle Database 11g Standard Edition Release 1 11.1.0.7 and future fix packs All Applicable Linux OS See Note #3 Oracle Database 11g Standard Edition Release 2 11.2.0.2 and future fix packs All Applicable Linux OS See Note #3 Identity Management IBM z/OS.e Security Server 1.6 and future fix packs All Applicable Linux OS IBM z/OS.e Security Server 1.7 and future fix packs All Applicable Linux OS IBM z/OS Security Server 1.6 and future fix packs All Applicable Linux OS IBM z/OS Security Server 1.7 and future fix packs All Applicable Linux OS Lotus Domino 8.0 and future fix packs (overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/support/domino/support.html] All Applicable Linux OS Lotus Domino 8.0.1 and future fix packs (overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/support/domino/support.html] All Applicable Linux OS Lotus Domino 8.0.2 and future fix packs (overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/

---

[S6] (swg21650091.txt, ANSWER)
Title: IBM Support for Oracle Exadata in P8 system - United States

Text:
oracle exadata TECHNOTE (FAQ)

QUESTION
 Does IBM ECM FileNet P8 (P8) system support Oracle Exadata? 

ANSWER
Yes, it is supported from P8 5.0 onwards.

From November 2012 onwards, IBM removed the restriction on Oracle's Exadata platform, which is another piece of hardware that is supported by Oracle 11g and Oracle RAC. IBM supports both Oracle 11g and Oracle RAC, and generally does not place any restrictions on what hardware is allowed to run on those databases, so if Oracle supports it, IBM supports it also.

---

[S7] (swg27014193.txt, ABSTRACT)
Title: IBM WebSphere Partner Gateway, Version 6.2, detailed system requirements - Linux on POWER - United States

?rs=71&uid=swg27007053]) 
 * IBM DB2 Workgroup Server Edition 9.1 with Fix Pack 5, Fix Pack 7 (DB2 Universal Database product website [http://www.ibm.com/support/docview.wss?rs=71&uid=swg27007053]) 
 * IBM DB2 Workgroup Server Edition 9.5 with Fix Pack 2, Fix Pack 4, Fix Pack 4a, Fix Pack 5 (DB2 Universal Database product website [http://www.ibm.com/support/docview.wss?rs=71&uid=swg27007053]) 
 * Oracle 9i Enterprise Edition Release 2 - 9.2.0.8 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R1 Type 4
   
   
 * Oracle 10g Enterprise Edition Release 1 - 10.1.0.5 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R1 Type 4
   
   

 * Oracle 10g Enterprise Edition Release 2 - 10.2.0.4 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R2 Type 4
   
   
 * Oracle 10g Enterprise Edition Release 2 - 10.2.0.5 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 10g R2 Type 4
      
   
   
 * Oracle 11g Enterprise Edition Release 1 - 11.1.0.6 (Oracle Database product website [http://www.oracle.com/database/index.html])

 * 
 *  Thin 11g R1 Type 4 
 * Oracle 11g Enterprise Edition Release 1 -11.1.0.7 (Oracle Database product website [http://www.oracle.com/database/index.html]) Supported JDBC drivers: 
   
    *  Thin 11g R1 Type 4
   
   
   Note: This is supported for 6.2 FixPack 1 and not for 6.2.


Note: Support for Oracle databases does not include support for the Oracle Exadata platform. Supported Web servers [/support/docview.wss?uid=

---

[S8] (swg21988891.txt, CAUSE)
Title: IBM What is the correct / best OJDBC JAR file to use with Cognos Controller? - United States

Text:
classes12.jar TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 There are many different types of Oracle JAR file, for example:
- OJDBC14.JAR
- OJDBC5.JAR
- OJDBC6.JAR
- OJDBC7.JAR

What is the best/correct file to use with my Controller system? 

CAUSE
Controller requires a Java Database Connectivity file (also known as a 'JDBC Thin Driver') to connect its several JAVA components with the database server. 

 * Oracle have produced many different versions of their JDBC thin driver. 
 * The number refers to the version of JDK/JRE that they were compiled with/for (strictly speaking, not the version of the file!).  * For example OJDBC14 is compiled with JDK 1.4 
    * Therefore OJDBC14.JAR files are generally older than OJDBC5.JAR files (which were compiled for JDK 5).
   
   


To summarise: Name JRE version Easy location to obtain from Alternative source location ojdbc14.jar 1.4 Legacy (historic) - not supported by Oracle n/a ojdbc5.jar 5 Oracle 11G rel2 client Download from oracle.com ojdbc6.jar 6 Oracle 11G rel2 or 12C client Download from oracle.com ojdbc7.jar 7 Oracle 12C client Download from oracle.com 

In addition, there are different versions of the same file name. For example: Name Source Size Version (date modified) Details ojdbc6.jar Oracle 11G rel2 client 3,692,104 bytes 23/02/2010 21:09 Oracle 11.2.0.1.0 JDBC 4.0 compiled with JDK6 ojdbc6.jar Oracle 12C client 2,111,338 bytes 29/08/2014 05:14 Oracle 12.1.0.2.0 JDBC 4.0 compiled with JDK6 on Thu_Aug_28_19:10:23_PDT_2014 
It is therefore important to obtain/use both the correct file name (filename) and version (date/size). 
ENVIRONMENT
Customer is hosting their Controller databases on an Oracle database server.



DIAGNOSING THE PROBLEM
To find out the exact version of the JAR file (see above inside 'Details' column), run a command similar to the following: java -jar <filename> 

 

Example: 

Imagine a scenario where you have a Controller 10.2.1 application server with: 

 * Controller client installed in default location 
 * Oracle 11G rel2 client installed in default location


The command is:
"C:\Program Files (x86)\IBM\IBM Cognos Controller\Integration\jre\bin\java" -jar "C:\app\Administrator\product\11.2.0\client_1\jdbc\lib\ojdbc6.jar"
[/support/docview.wss?uid=swg21988891&aid=1] [/support/docview.wss?uid=swg21988891&aid=1]


RESOLVING THE PROBLEM
Different versions of Controller support different versions of Oracle 

 * At the time of writing (August 2016), the current latest version of Controller (10.2.1 FP4) supports Oracle 11G R1, Oracle 11G R2 and Oracle 12C R1.


Because of a high amount of compatibility (between different JAR files) it is likely that Controller would work OK with many different OJDBC files. 

However, based on customer feedback, IBM Support recommends the following as a basic guideline: 

================================================= 
If using Oracle 11G R2 as your database server: 
Use the ojdbc5.jar file (which comes from the Oracle 11G Rel2 client), because this is the version that is most tested 'in the field'. 
 * TIP: Assuming you have installed the Oracle 11G rel2 client in the default location, then you can find this (on the Controller application server) here: C:\app\Administrator\product\11.2.0\client_1\jdbc\lib 
 * If any errors/problems arise when using this file, then use ojdbc6.jar (which also comes from the Oracle 11G Rel2 client) instead. 


If using Oracle 12C R1 as your database server: 
Use the ojdbc7.jar file (which comes from the Oracle 12C client). 
================================================= 

In addition, there are updated (patched) versions of the above files, which are downloadable from Oracle.  * For example, see link below.

RELATED INFORMATION
 Third Party (Oracle) - Oracle JDBC FAQ [http://www.oracle.com/technetwork/database/enterprise-edition/jdbc-faq-090281.html#00_01]
Third Party (Oracle) - Oracle Database 11g Release 2 JD [http://www.oracle.com/technetwork/apps-tech/jdbc-112010-090769.html]
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_10

**Question:** CQWEB  can\'t retrieve repository dropdown list options in RedHat Linux, how to deal with it ?

I setup a cq demo env in redhat linux with oracle database, CQ 7.1.2, LRKS 8.1.3,  Linux CQ client can login CQ as the following picture 1, but CQWEB login page can't retrieve the repository dropdown list options as the following picture 2.  I used cqreg to register CQ database:

cqreg add_dbset -v ORACLE -s 192.168.0.84 -d ESBDB -u cqadmin -p cqadmin -dbset CQ_DEMO_ORACLE -co LOB_TYPE=CLOB -force

What's matter for this happen? 

**Response A:**
Based on the provided technotes, the empty repository dropdown on ClearQuest Web 7.1.x can have several causes [S2]. Since your Linux CQ client can connect, the database and `cqreg` registration are likely valid, but the CQ Web/CM Server side is not seeing the connection.

## Likely causes and how to resolve

1. **CQ Web server cannot find the registered connection**  
   On Unix, `cqreg` stores connections under:
   `/opt/rational/clearquest/CQDB_rgys/cqdb_registry/<version>/<connection_name>` [S4].  
   If the `CQ_DATABASES` environment variable is not set to that registry path, ClearQuest may not find the connection [S4][S5].  
   - Run `cqreg initialize` if the registry structure is missing or if you see “Default DB path is not set” [S5].  
   - Make sure `CQ_DATABASES` points to the correct registry path, e.g. `/opt/rational/clearquest/CQDB_rgys/cqdb_registry/` [S4][S5].

2. **CQ Web server may be using a different registry location**  
   On Linux, the CQ Web server registry entry is expected in:
   `/opt/ibm/RationalSDLC/clearquest/CQDB_rgys/cqdb_registry/<version>/<connection_name>` [S6].  
   If the `.database` registry entry file has the wrong `DATABASE` field, correct it manually [S6].

3. **CM Server configuration mismatch**  
   For CQ 7.1.2, check `TEAM_SERVER_URL` and `TEAM_SERVER_SOAP_PORT` in the `CqServerConn.properties` file, located at:
   `<install directory>/RationalSDLC/common/CM/profiles/cmprofile/installedApps/dfltCell/TeamEAR.ear/cqweb.war/WEB-INF/classes`  
   (default Unix install directory is `/opt/ibm`) [S2].  
   These values must match the `WC_defaulthost` and `SOAP_CONNECTOR_ADDRESS` settings on the WebSphere Application Server [S2].

4. **Web services need to be restarted**  
   Restart the CQ Web services on the machine to force a refresh of the available repository connections [S1]. For 7.0.x this is the IBM Rational ClearQuest Registry Server; for your version, restart the relevant CQ Web/CM Server services [S1].

5. **Browser cache/cookies**  
   Clear the browser cookies and cache to force a re-download of the files [S2].

Also check the `SystemErr.log` for:
`com.ibm.websphere.management.exception.ConnectorException: ADMC0016E: The system cannot create a SOAP connector to connect to host localhost at port 12880` [S2].  
If that error appears, the CM Server connection is not configured correctly, and the `CqServerConn.properties` settings in step 3 should be verified [S2].

**Response B:**
The symptom you describe—CQ Web login page shows an empty repository dropdown—matches the documented issue in [S2] for ClearQuest Web 7.1.x. Since your Linux CQ client can log in, the database connection itself is likely valid; the problem is on the CQ Web server side.

Possible causes and checks:

1. **Connection not visible to the CQ Web server**  
   - Start the ClearQuest client on the CQ Web server and verify you can connect to the intended database [S2].  
   - If the connection is not working there, use ClearQuest Maintenance Tool on Windows or `cqreg` on Unix to define a valid connection [S2].  
   - On a Linux-based CQ Web server, the registry entry is expected at `/opt/ibm/RationalSDLC/clearquest/CQDB_rgys/cqdb_registry/<version>/<connection_name>`. If the ClearQuest `.database` registry entry file has the wrong `DATABASE` field, manually correct that file [S6]. This is a strong candidate in your environment because the client works but the Web server does not see the repository.

2. **CQ Web not configured correctly**  
   - Check `TEAM_SERVER_URL` and `TEAM_SERVER_SOAP_PORT` in `CqServerConn.properties`. These must match the `WC_defaulthost` and `SOAP_CONNECTOR_ADDRESS` settings on the WebSphere Application Server [S2].  
   - For 7.1.2.x, the file is located at:  
     `/opt/ibm/RationalSDLC/common/CM/profiles/cmprofile/installedApps/dfltCell/TeamEAR.ear/cqweb.war/WEB-INF/classes` [S2].

3. **Browser cache/cookie corruption**  
   - Clear the cookies and cache (temporary internet files) in the browser to force a re-download of the files [S2].

4. **Stale connection list**  
   - The CQ Web server processes recycle the list of available connections every 10 minutes. Restart the Web services to force a refresh [S1].  
   - Note: the registry-key check in [S1] is Windows-specific (`HKEY_USERS\.DEFAULT\Software\Rational Software\ClearQuest\<version>\Core\Databases`) and does not apply to your Linux environment.

5. **Check server logs**  
   - Check `SystemErr.log` for `com.ibm.websphere.management.exception.ConnectorException: ADMC0016E` [S2].  
   - Check `SystemOut.log` for `CRVSV0202E`, `CRVSV0898E`, or a `NMSV0610I` naming exception, which would indicate an incorrect CM Server deployment [S7].  
   - If you see `java.lang.UnsatisfiedLinkError: Can't find library cqjniproxy (libcqjniproxy.so)`, set the `LD_LIBRARY_PATH` environment variable as documented for Linux/UNIX [S8].

If you received a “Default DB path is not set” error when running `cqreg add_dbset`, run `cqreg initialize` as root and ensure `CQ_DATABASES` points to the correct registry path before re-adding the dbset [S5].

<details><summary>Exact Packed Source Excerpts (SHA-256: `a395b042040cfc98…`)</summary>

```text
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

[S4] (swg21320850.txt, ANSWER)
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

[S5] (swg21320206.txt, CAUSE)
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

---

[S6] (swg21567010.txt, CAUSE)
Title: IBM Failed to retrieve a list of databases for the selected repository error upon ClearQuest Web login - United States

Text:
1567010; CQ; Web; HTTP Server; IHS; Httpd.conf; rational.preserve; 64 bit; Failed to retreive a list of databases; Windows TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 This technote identifies an issue that can occur in IBM Rational ClearQuest (CQ) Web. After installation, login fails with a "Failed to retrieve a list of databases" error. 

SYMPTOM
Post install or upgrade of the ClearQuest Web server components, IBM HTTP Server does not start. The application log indicates an error in the httpd.conf file. After review of the httpd.conf file in a text editor, you can see that the application was looking for the server root directory in 

C:\Rational\IBM\RationalSDLC\... 

It should reflect what was selected during install: C:\Program Files (x86)\...

Once the location references are fixed in httpd.conf file saved, the IBM Http Server starts. Attempt to login to ClearQuest Web, results in error: "Failed to retrieve a list of databases for the selected repository."

CAUSE
 

 * Cause 1: If there were references to different locations than the one you selected for install, it is more than likely that there are multiple rational.preserve folders. Those folders interfering with the installation of the Web components.

 * Cause 2: The Linux-based ClearQuest Web server has a registry entry in the server path /opt/ibm/RationalSDLC/clearquest/CQDB_rgys/cqdb_registry/<version>/<connection_name>. However, the ClearQuest ".database" registry entry file has the wrong entry in the DATABASE field.


DIAGNOSING THE PROBLEM
Web Services are up and running. You can to login using local ClearQuest clients, even on the Web Server itself. You can use PDSQL and ping database server from Web Server.



RESOLVING THE PROBLEM
 

Cause 1 resolution: 

Check for a rational.preserve folder at any root drive where you have previously tried an installation. Also look for \IBM\Rational.preserve\ in the Common Application Data directory. You can find all references to the rational.preserve folder with a Search. 

Steps to Resolve: 

 1. Do a complete uninstall of ClearQuest with IBM Installation Manager. 
 2. Search all the drives for rational.preserve folders. Delete them all. 
 3. Install ClearQuest Web Server Components again.


Cause 2 resolution: 

Manually correct the ".database" file as needed.

---

[S7] (swg21373108.txt, DIAGNOSING THE PROBLEM)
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

[S8] (swg21239017.txt, CAUSE)
Title: IBM ClearQuest Web server process fails to start with an unsatisfied link error - United States

Text:
CQ; ClearQuest; CQ Web; ClearQuest Web; cqweb; CQWJ; LD_LIBRARY_PATH; 1239017; unsatisfied link error; Cannot find libcqjniproxy.so; libcqjniproxy; so; unsatisfied; link error; Can't find library cqjniproxy TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 This technote explains how to resolve an unsatisfied link error. This can occur when starting IBM® Rational® ClearQuest® Web server processes. 

SYMPTOM
Attempting to login to the ClearQuest Web produces a blank page. On the server, you can check the stderr file in the directory: 

<install directory>/rational/clearquest/cqweb/cqserver/logs and found requestmgr-7.

Full text of the log is as follows:

Exception in thread "main" java.lang.UnsatisfiedLinkError: Can't find library cqjniproxy (libcqjniproxy.so) in sun.boot.library.path or java.library.path
sun.boot.library.path=/opt/rational/common/IBMJava2-142/jre/bin
java.library.path=/opt/rational/common/IBMJava2-142/jre/bin:/opt/rational
/common/IBMJava2-142/jre/bin/classic:/opt/rational/common/IBMJava2-142
/jre/bin:/usr/lib
at java.lang.ClassLoader.loadLibrary(ClassLoader.java:2047)
at java.lang.Runtime.loadLibrary0(Runtime.java:824)
at java.lang.System.loadLibrary(System.java:908)
at com.rational.clearquest.cqweb.requestmgr.RmRequestMgr.<init>(Unknown Source)
at com.rational.clearquest.cqweb.requestmgr.RmInitialization.main(Unknown Source)



CAUSE
 

Cause on Linux or UNIX platform server
The LD_LIBRARY_PATH environment variable is not set.

Cause on Windows platform server
PATH environment variable values referencing ClearQuest paths are invalid. This can happen after an upgrade of ClearQuest, or if you have installed Oracle software.


RESOLVING THE PROBLEM
 

Resolving the problem on Linux or UNIX platforms 

To run Rational ClearQuest Server and the Rational ClearQuest Web Application components, you must set the LD_LIBRARY_PATH parameter as documented in the ClearQuest Information Center [http://publib.boulder.ibm.com/infocenter/cqhelp/v7r0m1/index.jsp?topic=/com.ibm.rational.clearquest.install_upgrade.doc/install/t_os_prereq_linux.htm]. 


After the server restarts you should be able to access the ClearQuest Web server and be prompted with a login screen as expected. 

 

Resolving the problem on Windows platforms 

Check the system PATH environment variable. 

Follow these steps: 

 1. Go to Control Panel > System, and click the Advanced tab. 
 2. Click the Environment Variable button. 
 3. Under System Variables select PATH. 
 4. Verify that all Rational paths are correct, separated by a semicolon (;), and are located at the beginning of the variable.


Note: The server may need to be rebooted for System variable changes to take effect.
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_11

**Question:** DB2 Non Reclaimable Storage .

We have tablespaces defined under DB2 9.5 that apparently are not able
to reclaim storage back to the OS. 
Is there a conversion available without reloading the tables?

**Response A:**
Based on the provided sources, there is **no conversion available without reloading the tables** to enable reclaimable storage for tablespaces created in DB2 9.5.

- The reclaimable storage feature is only available for tablespaces **created in DB2 V9.7 or later**. Tablespaces created in V9.5 do not have this feature, and migrating them to V9.7 does **not** enable it [S3].
- Even if you convert existing DMS tablespaces to automatic storage in V9.7, this does **not** enable reclaimable storage. To use reclaimable storage, the tablespaces must be **recreated in V9.7 or later**, which requires reloading the tables [S5].

Therefore, to make your DB2 9.5 tablespaces reclaimable, you would need to recreate them in V9.7 or later and reload the data—there is no in-place conversion.

**Note:** If your tablespace is managed by automatic storage, you may be able to use `ALTER TABLESPACE <tablespace_name> REDUCE` in DB2 9.5 to reclaim space, but this is **not** the reclaimable storage feature [S6].

**Response B:**
No. There is no in-place conversion that enables reclaimable storage for tablespaces created in DB2 9.5 without recreating them.

- [S3] states that reclaimable storage is not available in tablespaces created in V9.1/V9.5, and tablespaces migrated from those versions to V9.7 won’t be upgraded directly to use the reclaimable storage feature.
- [S5] confirms that even after upgrading to V9.7 and enabling automatic storage, existing tablespaces are not enabled for reclaimable storage; to use reclaimable storage, the tablespaces must be recreated in V9.7 or later.

Therefore, you cannot convert existing 9.5 tablespaces to reclaimable storage without reloading/recreating the tables.

As partial mitigation, a REORG can lower the high water mark and free extents in a DMS tablespace [S1], and for automatic storage tablespaces in V9.5+, `ALTER TABLESPACE ... REDUCE` can recover disk space [S6]. However, these do not enable the reclaimable storage feature.

<details><summary>Exact Packed Source Excerpts (SHA-256: `4965279e82502b95…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg21442682.txt, RESOLVING THE PROBLEM)
Title: IBM How to reclaim space after dropping Indexes or Rows from a DB2 Table? - United States

RESOLVING THE PROBLEM
In order to lower the "Used Pages" and/or "High Water Mark" when dropping indexes or rows from a DB2 table that was created in a DMS table space, a REORG operation should be performed. 


Below is an example on how to Reorganize a table named test.employee in order to reclaim DMS space. Table space 'temp1' is being used as the temporary table space during the REORG operation:

db2 "reorg table test.employee use temp1"

By running this command, the pages in the table space will be reorganized and if enough data has been deleted full extents will be freed.

Please check the 'Related URL' section below to obtain additional details on how to use the REORG command. 

Before running the REORG utility, you can use the REORGCHK utility to confirm that your Table needs to be REORG'ed. Details on how to use REORGCHK can be found in the 'Related URL' section below.

RELATED INFORMATION
 Table reorganization [http://publib.boulder.ibm.com/infocenter/db2luw/v9r5/index.jsp?topic=/com.ibm.db2.luw.admin.perf.doc/doc/c0005406.html ]
REORGCHK command [http://publib.boulder.ibm.com/infocenter/db2luw/v9r5/index.jsp?topic=/com.ibm.db2.luw.admin.cmd.doc/doc/r0001971.html ]
REORG INDEXES/TABLE command [http://publib.boulder.ibm.com/infocenter/db2luw/v9r5/index.jsp?topic=/com.ibm.db2.luw.admin.cmd.doc/doc/r0001966.html]
Types of table spaces [http://publib.boulder.ibm.com/infocenter/db2luw/v9r5/index.jsp?topic=/com.ibm.db2.luw.admin.dbobj.doc/doc/c0052372.html]
Comparison of SMS and DMS table spaces [http://publib.boulder.ibm.com/infocenter/db2luw/v9r5/index.jsp?topic=/com.ibm.db2.luw.admin.dbobj.doc/doc/c0004961.html]
Reclaimable storage [http://publib.boulder.ibm.com/infocenter/db2luw/v9r7/index.jsp?topic=%2Fcom.ibm.db2.luw.admin.dbobj.doc%2Fdoc%2Fc0055392.html]
ALTER TABLESPACE statement [http://publib.boulder.ibm.com/infocenter/db2luw/v9r7/index.jsp?topic=%2Fcom.ibm.db2.luw.sql.ref.doc%2Fdoc%2Fr0000890.html]

---

[S2] (swg21686958.txt, ANSWER)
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

[S3] (swg21438047.txt, DIAGNOSING THE PROBLEM)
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

[S4] (swg21993613.txt, ANSWER)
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

[S6] (swg21588881.txt, DIAGNOSING THE PROBLEM)
Title: IBM Reclaiming disk space from DB2 XMeta tablespace after deleting projects - United States

Text:
automatic storage xmeta reduce recover diskspace disk space TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 The DB2 XMeta database has grown over time as more development projects were created. After deleting all the old projects, the tablesize of the XMeta database has not reduced. The disk space occupied by the DB2 XMeta database is still the same. What DB2 commands can be run to reduce the XMeta tablespace on the hard disk? 

SYMPTOM
Deleting projects from the DS Administrator frees space on the XMeta database but this does not translate into a reduction in the XMeta tablespace occupied on the hard disk.


ENVIRONMENT
Xmeta database built on DB2 V9.1

DIAGNOSING THE PROBLEM
Login as the DB2 instance owner (eg db2inst1) and then connect to the XMeta database, 


Run the commands: 

'db2 update monitor switches using bufferpool on lock on sort on statement on table on timestamp on uow on' 

 and 

'db2 get snapshot for all on xmeta > /tmp/xmeta_all_out.txt' 

Check in the output file, xmeta_all_out.txt' if Automatic Storage is enabled. If it is enabled, it will look something like: 

Number of automatic storage paths = 1 

Automatic storage path = /home/db2inst1


RESOLVING THE PROBLEM
With DB2 V9.1, if Automatic Storage is enabled, there is no method to reduce the size of the tablespace already allocated to a database. The database will reuse all free and available space before starting to increase its size. 

The DB2 V9.1 software shipped with the Information Server V8.1 install is set to be created with Automatic Storage so that customers do not require a dedicated DBA to manage the DB2 database. It will expand as required, automatically. 

In DB2 V9.5 and higher, a 'reduce' command was added so that tablespaces could be shrunk with Automatic Storage enabled. Run the command 

 'db2 alter tablespace <tablespace_name> reduce' 

to recover the diskspace. 

Please ensure that all users have exited the tablespace that is being reduced prior to running the command above.

---

[S7] (swg21884067.txt, CAUSE)
Title: IBM Extend dbspace with REClaimstorage=Yes fails with ANR1893E and ANR3137E - United States

Text:
tsm reclaimstorage redistribute dbspace rebalance alter tablespace TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 The EXTEND DBSPCE command logs the ANR3137E message with error code 9994 and the command fails with ANR1893E. 

SYMPTOM
The following messages are logged in the server activity log : 


ANR3137E Unable to reclaim database storage for table space BFBFEXTIDXSPACE. The error code 9994 is returned. 
ANR0985I Process xxx for EXTEND DBSPACE running in the BACKGROUND completed with completion state FAILURE at <timestamp>.
ANR1893E Process xxx for EXTEND DBSPACE completed with a completion state of FAILURE. 

Although the ANR1893E message is logged, the QUERY DBSPACE command shows the database space was extended.


CAUSE
Starting V7.1, by default, the "EXTEND DBSPACE" command will be executed with option REClaimstorage=Yes . With option "REClaimstorage=Yes ", the "EXTEND DBSPACE" will space redistribution with the followings steps :


 1. Add /newdb as the new db container
    db2 ALTER DATABASE TSMDB1 ADD STORAGE ON /newpath 
 2. Rebalance each tablespace
    db2 alter tablespace tablespace_name rebalance 
 3. Reduce and reclaim the free space for each tablespace
    db2 alter tablespace tablespace_name reduce max


The process will return a failure if any of the above steps fails. 
ENVIRONMENT
Tivoli Storage Manger V7



DIAGNOSING THE PROBLEM
Examine the server activity log for errors logged prior to the failure. For example : 


ANR0162W Supplemental database diagnostic information: -1:55041:-258 ([IBM][CLI Driver][DB2/LINUXX8664] SQL0258N Neither container operations nor a REBALANCE can be performed while a rebalance of the table space is pending or in progress. SQLSTATE=55041).
ANR3137E Unable to reclaim database storage for table space BFBFEXTIDXSPACE. The error code 9994 is returned.

The above message indicates that step 3 or "alter tablespace reduce" failed on tablespace BFBFEXTIDXSPACE because the rebalance was in progress.


RESOLVING THE PROBLEM
Obtain the tablespace name from the ANR3137E message and execute the following steps to manually rebalance and reclaim the space. In above example, the affected tablespace is BFBFEXTIDXSPACE. 

 

 1. Login as the instance owner and the run the following command:
    db2 alter tablespace BFBFEXTIDXSPACE rebalance 
 2.  
 3. Check the rebalance process with the following command :
    db2 "select * from SYSIBMADM.TBSP_UTILIZATION " |grep -i progress 
 4.  
 5. After the rebalance finishes, run the following command to reclaim the space:
    db2 alter tablespace BFBFEXTIDXSPACE reduce max 


Notes : 
The redistribution process uses considerable system resources, so ensure that you plan ahead when you want to add space to the database. Review the following guidelines:  * Complete the process when the server is not handling a heavy workload. 
 * The time that is required to redistribute data and reclaim space might vary and is affected by factors such as the file system layout, the ratio of new paths to existing storage paths, server hardware, and concurrent operations. To get a rough estimate, you can try the operation with a small Tivoli Storage Manager database on a lab system. Use your results as a reference to estimate the time that is required for the procedure. 
 * Do not interrupt the redistribution process. If you try to stop it, for example, by halting the process that is completing the work, you must stop and restart the DB2® server. When the server is restarted, it will go into crash recovery mode, which takes several minutes, after which the redistribution process resumes.


If above can't be satisfied, consider turning off the space redistribution process using the "reclaimstorage=NO" parameter and perform a manual redistribution, as needed, using the below document.  * Steps to rebalance Database tablespaces [http://www.ibm.com/support/docview.wss?uid=swg21611157]

---

[S8] (swg21698347.txt, CAUSE)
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
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_12

**Question:** Rules view statistics shows no statistics



We converted the single RulesMgrSvr in a cluster and added a second RulesMgrSvr member on another node.

The rules console on the first node works fine.

On the second member view statistics fails, no statistics or error messages are shown

**Response A:**
Based on the provided excerpts, the issue is most likely caused by having more than one Rule Execution Server (RES) Console in the same cluster. The second `RulesMgrSvr` member you added is effectively a second RES Console, and multiple consoles in the same administrative scope are not synchronized with each other [S2].

Specifically, [S2] states that "with more than one management consoles deployed in a cluster, there will be no synchronization between these consoles. RuleApps deployed from one console will not be visible to the other console(s), and you will get unpredictable results if updates are published through a Rule Execution Server console that is out of sync." It also notes that "In an active/passive configuration, execution statistics could be incorrect on the passive Rule Execution Server console(s)." This matches your symptom: the first node (active) works fine, while the second member (passive) shows no statistics.

**Resolution:**  
To re-synchronize the second console, manually click the **"Update RuleApps"** icon on that console, which forces a read from the persistence layer [S2]. After doing so, the statistics should become visible. Additionally, [S2] recommends deploying only a single RES Console per cluster; if failover is required, use an active/passive configuration (not active/active, which is unsupported) and be aware that statistics on the passive console may remain incorrect until the active console is down and the passive console is updated.

For broader context, [S1] documents that deploying more than one RES Console in the same administrative cell can cause various administrative interactions to fail (e.g., `java.lang.IllegalStateException`), and it recommends a single RES Console per cell for most scenarios. While your symptom is "no statistics" rather than an exception, this limitation is consistent with the root cause described above.

**Response B:**
The issue is caused by deploying more than one Rule Execution Server (RES) management console (RulesMgrSvr) in the same cluster. According to the provided documentation, only a single RES console is necessary and recommended in a cluster [S2]. When multiple consoles are deployed, there is no synchronization between them, and RuleApps deployed from one console will not be visible to the other(s), leading to unpredictable results [S2]. Specifically, **"execution statistics could be incorrect on the passive Rule Execution Server console(s)"** [S2], which matches the symptom of no statistics appearing on the second member.

Additionally, the management API (JMX) expects exactly one RES console within the management scope (e.g., a cell); having more than one can cause errors or unexpected behavior [S1]. The recommended resolution is to deploy a single RES console per cell/cluster [S1][S2]. If failover is required, an active/passive configuration is supported, but the passive console must be manually re-synchronized by clicking "Update RuleApps" when it becomes active [S2].

<details><summary>Exact Packed Source Excerpts (SHA-256: `76554cddf0e2d390…`)</summary>

```text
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

[S6] (swg1IC93972.txt, Overview)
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

---

[S7] (swg1IC98056.txt, Overview)
Title: IBM IC98056: PROBLEMS WITH SELECT STATISTICS FROM WEB CONSOLE - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Select stats critera filter has unusual behavior:
   
   1. The Column drops below the window and you have to arrow down
   to get to the full list.
   2. Format issues with displaying the criteria has Xs over the
   descriptions
   3. The criteria allow multiple critera against the same column,
   even when it doesn't make sense.  For example, two date "is"
   entries, etc.
   4. The interface does not use the full window, is the size
   fixed?
   
   
    
   
   

LOCAL FIX
 *  STRRTC - 399608
   SF / SF
   Circumvention: None
   
   
    
   
   

PROBLEM SUMMARY
 *  Description of issue:  The Web Console Statistics Viewer filter
   did not allow for specification of the Log Date and Log Time
   rules in a combination that would retrieve statistics records in
   a consistent and logical manner. The Log Date and Log Time rules
   are combined to generate the Log Date/Time column used in the
   statistics database table.
   
   
    
   
   

PROBLEM CONCLUSION
 *  Description of fix:  Modified code so that the user can specify
   Log Date and Log Time rules in a consistent and logical manner
   using the guidelines below. (Note that it is possible to specify
   illogical rules that result in fewer/more statistics records
   than desired, unless these guidelines are followed.)
   (1) To view statistics records on a particular date, specify a
   Log Date rule with an "is" condition. (The Log Time option will
   be removed in this situation.)
   (2) To view statistics records before or after a specific date ,
   specify one Log Date rule with either a "before" or an "after"
   condition. Log Time is assumed to be 00:00:00 (midnight).
   (3) To view statistics records before or after a specific date
   and time, specify one Log Date rule and one Log Time rule with
   both rules having the same condition ("before" or "after").
   (4) To view statistics records using a range, specify four
   rules: one Log Date rule and one Log Time rule with both rules
   having an "after" condition", and one Log Date rule and one Log
   Time rule with both rules having a "before" condition.
   
   
    
   
   

TEMPORARY FIX
 *  Description of issue:  The Web Console Statistics Viewer filter
   did not allow for specification of the Log Date and Log Time
   rules in a combination that would retrieve statistics records in
   a consistent and logical manner. The Log Date and Log Time rules
   are combined to generate the Log Date/Time column used in the
   statistics database table.
   
   Description of fix:  Modified code so that the user can specify
   Log Date and Log Time rules in a consistent and logical manner
   using the guidelines below. (Note that it is possible to specify
   illogical rules that result in fewer/more statistics records
   than desired, unless these guidelines are followed.)
   (1) To view statistics records on a particular date, specify a
   Log Date rule with an "is" condition. (The Log Time option will
   be removed in this situation.)
   (2) To view statistics records before or after a specific date ,
   specify one Log Date rule with either a "before" or an "after"
   condition. Log Time is assumed to be 00:00:00 (midnight).
   (3) To view statistics records before or after a specific date
   and time, specify one Log Date rule and one Log Time rule with
   both rules having the same condition ("before" or "after").
   (4) To view statistics records using a range, specify four
   rules: one Log Date rule and one Log Time rule with both rules
   having an "after" condition", and one Log Date rule and one Log
   Time rule with both rules having a "before" condition.
   
   
    
   
   

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IC98056
   
   
 * REPORTED COMPONENT NAME
   STR CONTROL CEN
   
   
 * REPORTED COMPONENT ID
   5725D0200
   
   
 * REPORTED RELEASE
   541
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2013-12-02
   
   
 * CLOSED DATE
   2014-01-17
   
   
 * LAST MODIFIED DATE
   2014-01-17
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   STR CONTROL CEN
   
   
 * FIXED COMPONENT ID
   5725D0200
   
   

APPLICABLE COMPONENT LEVELS
 * R541 PSY
   UP
   
   
 * R542 PSY
   UP

---

[S8] (swg1IV90408.txt, Overview)
Title: IBM IV90408: STATS(TIMES FIRED,TIMES FIRED IN LAST MONTH, LAST FIRED) NOT BEING UPDATED - United States

Text:
  DIRECT LINKS TO FIXES
7.1.0-TIV-NCI-ZLINUX-FP0008 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Netcool+Impact&fixids=7.1.0-TIV-NCI-ZLINUX-FP0008&source=SAR]
7.1.0-TIV-NCI-WINDOWS-FP0008 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Netcool+Impact&fixids=7.1.0-TIV-NCI-WINDOWS-FP0008&source=SAR]
7.1.0-TIV-NCI-SOLARIS-FP0008 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Netcool+Impact&fixids=7.1.0-TIV-NCI-SOLARIS-FP0008&source=SAR]
7.1.0-TIV-NCI-AIX-FP0008 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Netcool+Impact&fixids=7.1.0-TIV-NCI-AIX-FP0008&source=SAR]
7.1.0-TIV-NCI-LINUX-FP0008 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FTivoli%2FTivoli+Netcool+Impact&fixids=7.1.0-TIV-NCI-LINUX-FP0008&source=SAR]
IBM Tivoli Netcool/Impact V7.1.0 Fix Pack 9(7.1.0-TIV-NCI-FP0009) [http://www-01.ibm.com/support/docview.wss?uid=swg24043378]
IBM Tivoli Netcool/Impact V7.1.0 Fix Pack 10(7.1.0-TIV-NCI-FP0010) [http://www-01.ibm.com/support/docview.wss?uid=swg24043588]
IBM Tivoli Netcool/Impact V7.1.0 Fix Pack 11(7.1.0-TIV-NCI-FP0011) [http://www-01.ibm.com/support/docview.wss?uid=swg24043858]
IBM Tivoli Netcool/Impact V7.1.0 Fix Pack 12 (7.1.0-TIV-NCI-FP0012) [http://www-01.ibm.com/support/docview.wss?uid=swg24044312]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  A customer sends some events and a synthetic event was created.
   but the stats(Times Fired,Times Fired in last month, last
   fired) were NOT being updated, ie: 0, 0, N/
   
   The reason for this is:
   There are delays in the statistics sometimes being updated.
   These are due to the time window during which the related event
   groups are open so that events can be correlated.
   
   The stats(Times Fired,etc) are updated only when Group Time to
   Live is expired.
   
   i.e:
   synthetic event is triggered
   action is done
   but the stats are calculated later.
   
   The following query shows:
   
   SELECT GROUPTTL FROM RELATEDEVENTS.RE_GROUPS WHERE GROUPNAME =
   'XXX';
   
   The GROUPTTL, was 82800000  milliseconds,( so 23 hours later.
   this is why the stats were not being seen to be updated)
   
   customer reduced GROUPTTL to 10 seconds  by running the
   following command.
   
   UPDATE RELATEDEVENTS.RE_GROUPS SET GROUPTTL = 10000 WHERE
   GROUPNAME = 'XXX';
   
   when the customer then executed more tests, the stats were then
   being updated.
   
   The reason for this is that the algorithm creates group time-to-
   live time based on the historical occurrences of the events.
   There is no default value for that and no best practices.
   
   As was seen the value could range from 1 minute anywhere 24
   hours.
   
   
    
   
   

LOCAL FIX
 *  To avoid the lag in having the policy 'RE_STARTPROCESSING'
   kicking in, reduce GROUPTTL value to 10 seconds
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  Updated in next Infocentre update.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV90408
   
   
 * REPORTED COMPONENT NAME
   NETCOOL/IMPACT
   
   
 * REPORTED COMPONENT ID
   5724O59IS
   
   
 * REPORTED RELEASE
   710
   
   
 * STATUS
   CLOSED DOC
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2016-11-01
   
   
 * CLOSED DATE
   2016-11-21
   
   
 * LAST MODIFIED DATE
   2016-11-21
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

Publications Referenced SC27860103 FIX INFORMATION

APPLICABLE COMPONENT LEVELS
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

## P28_13

**Question:** How can I investigate hangs in MQ or in applications?

Are there any tools to help get to the bottom of hangs? 

**Response A:**
To investigate hangs in MQ or in applications, you can use the following tools and techniques:

- **MQSTACK tool (i5/OS)**: When the MQ support team needs to see activity during a hang or loop, they may ask you to run the MQSTACK tool. It extracts MQ job information and thread-level stacks for active MQ jobs [S1].

- **CICS system dump / Fault Analyzer**: For hangs involving the CICS-MQ Adapter, you can mine a CICS system dump for tasks hung in MQ calls, using CICS and MQ dump formatters and Fault Analyzer [S2].

- **JVM thread dumps and native stacks**: For application hangs, take successive thread dumps (e.g., `kill -3` on the JVM process) and analyze each thread. Use `lsof` to identify which client machine/socket a database process is talking to [S3]. You can also generate a core file with `gdb` or `kill -11`, then run `jextract`; take native stack snapshots with `stackit.sh` and network activity with `netstat` [S4]. The IBM Thread and Monitor Dump Analyzer for Java Technology is useful for identifying deadlocks, contention, bottlenecks, and summarizing thread states [S4].

- **WMB/IIB stack dumps**: In hang situations, collect 4–5 stack dumps of the threads running in the DataFlowEngine with a gap of about 10 seconds each, using `procstack` (AIX) or `pstack` (Linux, Solaris) [S5].

- **MQ MustGather for hangs and high CPU**: For MQ performance or hang problems, collect the same information you would for a hang or high CPU usage problem, using the MQ MustGather for Hangs and High CPU Usage guides [S6].

- **AMQ6150 semaphore FDC analysis**: If you see `AMQ6150: WebSphere MQ semaphore is busy` FDC files, check whether matching request/release FDC pairs exist. If they match, it is likely a performance problem; if the release FDC is never generated, it indicates a hang, and you should follow the MQ MustGather steps for hangs and high CPU usage [S7].

**Response B:**
To investigate hangs in MQ or in applications, the following tools and techniques are documented in the provided sources:

**For MQ hangs:**
- On **i5/OS**, the **MQSTACK tool** extracts MQ job information and thread-level stacks for active MQ jobs when a hang or loop is suspected. It requires i5/OS V5.1 or higher and WebSphere MQ V5.2 or higher [S1].
- For MQ performance or hang data collection generally, IBM provides **MustGather procedures for hangs and high CPU usage** on Linux, UNIX, Windows, IBM i, HP NonStop Server, and HP OpenVMS; for performance problems, you should collect the same information as for a hang or high CPU usage [S6].
- When you see **AMQ6150 (semaphore busy)** FDC files, you can determine whether the situation is a hang or a performance problem: if matching request/release FDC pairs appear, it is a performance issue; if the release FDC is never generated, it is a hang, and you should collect MQ hang data as described in the referenced technote [S7].

**For application hangs:**
- For **JVM/application hangs**, thread dumps can be used to analyze threads. Threads waiting on an MQGET are just listening on queues and can be skipped [S3].
- For **WebSphere Application Server Community Edition on AIX**, you can generate core files with `gdb` or `kill -11`, then use `jextract`, and take native stack snapshots with `stackit.sh`. The **IBM Thread and Monitor Dump Analyzer for Java Technology** can analyze javacore files to identify deadlocks, contention, and bottlenecks [S4].
- For **WMB/IIB hangs**, collect 4–5 stack dumps of the threads running in the DataFlowEngine with about 10-second gaps, using `procstack` on AIX or `pstack` on Linux/Solaris [S5].
- For **CICS-MQ adapter hangs**, a CICS system dump can be mined using CICS and MQ dump formatters and **Fault Analyzer** to see whether control is in MQ, what the call is, and how long control has been in MQ [S2].

Note that these tools are platform- and product-specific: MQSTACK is for i5/OS [S1], the CICS dump approach is for the CICS-MQ adapter [S2], the gdb/jextract/stackit.sh method is for WAS CE on AIX [S4], and procstack/pstack is for WMB/IIB [S5].

<details><summary>Exact Packed Source Excerpts (SHA-256: `c3b8da787bb8595c…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg21179930.txt, RESOLVING THE PROBLEM)
Title: IBM Directions for using the MQSTACK tool on i5/OS - United States

Text:
MustGather MQSTACK script on OS/400 trouble shooting problem solving diagnosing diagnosis debugging problem determination mqseries Documentation required by WMQ support teams mqminfo mq390l2 mq400l2; MustGatherDocument TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When the WebSphere MQ support team needs to see what activity is happening during a hang or loop, they may ask you to run the MQSTACK tool. This document explains how to use the MQSTACK tool utility.

***NEW*** A DBCS version of the MQSTACK tool has been added. The requirements, tool operation, and outputs are the same as the original tool. The mqstac5v2j.zip file can be found below. It contains the
mqstackj.savf. 


RESOLVING THE PROBLEM
Requirements:
i5/OS V5.1 or higher, and WebSphere MQ V5.2 or higher.


 1. Detach MQSTACKTL5 .zip to your PC and extract the save file. 
 2. Create a save file on your AS400 named MQSTACKTL5 in library QGPL. 
 3. FTP the save file as binary from your PC to the AS400 save file created in step 2. 
 4. Sign on with a profile that has *ALLOBJ and *JOBCTL. 
 5. RSTOBJ OBJ(*ALL) SAVLIB(QGPL) DEV(*SAVF) SAVF(QGPL/MQSTACKTL5). 
 6. Change ownership of all objects: IBMDOCCLV5, IBMDOCCL2, RTVJOBTHR, and RTVMQSTK both *PGM and *MODULE to profile used in step.  * Example: CHGOBJOWN OBJ(QGPL/IBMDOCCLV5) OBJTYPE(*PGM) NEWOWN(USERPROF) 
    
    
 7. Give user QMQM *ALL authority to the RTVMQSTK *PGM and the IBMMQDOCST *FILE(if it exists). 
 8. Call IBMDOCCLV5 to run the tool.


Note: The work files must reside in library QGPL and the user who invokes the utility must have *ALLOBJ and *JOBCTL authority. 

Verify that the utility is working 
CALL IBMDOCCLV5; the utility is working if: 
 * Files QMJOB/ IBMDOC/IBMMQDOC/IBMMQDOCST are created in QGPL and contain data. 
 * IBMDOC contains the equivalent of option 20 from DSPJOB for all QMQM jobs with status ACTIVE. 
 * IBMMQDOCST contains stacks at thread level for each of the active MQ jobs.


If you have a very busy system, such as many jobs running under the user QMQM, then you may want to increase the size of file QGPL/IBMDOC as follows: 

CHGPF FILE(QGPL/IBMMQDOCST) SIZE(*NOMAX) 

The utility does not automatically detect any errors. It simply extracts MQ job information when it is called. mqstacktl5.zip [/support/docview.wss?uid=swg21179930&aid=2] [/support/docview.wss?uid=swg21179930&aid=1]

DBCS only
mqstac5v2j.zip [/support/docview.wss?uid=swg21179930&aid=4]mqstac5v2j.zip [/support/docview.wss?uid=swg21179930&aid=3] 

PRODUCT ALIAS/SYNONYM
 WMQ WebSphere MQ MQSeries

---

[S2] (swg27020443.txt, Overview)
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

[S3] (swg21525864.txt, ANSWER)
Title: IBM How to analyze blocking locks and trace it to a hanging JVM >> how to use lsof to find out which client machine /socket your dbprocess is talking to lsof -p #dbprocess | grep #port1521 - United States

DLOGFILE=/app2/mc60/logs/agents/yfs_PrintWaveServer_mc.yan
root 15805 15748 0 17:22 pts/7 00:00:00 grep 11585

7. Do 3 successive thread dumps kill -3 on the processId for that JVM
kill -3 11585

8. Within a thread dump, each run is demarcated by a string ?2XMFULLTHDDUMP Full thread dump ? 
Within each run analyze each thread
If the thread that says sleep, wait, or polling etc, it indicates a passive `willing to wait? nature.
Skip such threads.
3XMTHREADINFO "Thread-66"
4XESTACKTRACE at java.lang.Thread.sleep
4XESTACKTRACE at com.yantra.interop.services.reprocess.ErrorDispatchConsumer.run 
4XESTACKTRACE at java.lang.Thread.run(Thread.java:568)

If the thread does not have any immediate STACKTRACE, but shows that it is runnable (State:R) and has a NativeStacktrace showing sysMonitorWait, we would recursively analyze it against other MonitorWaits, for now skip such threads.

3XMTHREADINFO "Thread-65_TAX_REMITTANCE" (TID:?, state:R,?)
NULL 
3HPNATIVESTACK Native Stack of "Thread-65_TAX_REMITTANCE" PID 21584
NULL -------------------------
3HPSTACKLINE sysMonitorWait at B71CC344 in libhpi.so

In some cases, here, we see that the threads, that are waiting on a MQGET, these are just listening on Queues.
Skip such threads.

3XMTHREADINFO "Thread-46_GIDManagePriceUpdates"
4XESTACKTRACE at java.net.SocketInputStream.socketRead0(Native Method)
?
4XESTACKTRACE at com.ibm.mq.MQSESSIONClient.MQGET(MQSESSIONClient.java())
4XESTACKTRACE at com.yantra.interop.services.

---

[S4] (swg21393660.txt, RESOLVING THE PROBLEM)
Title: IBM MustGather: WebSphere Application Server Community Edition hang or performance degradation problems on AIX - United States

The "kill -11" command will activate the JVM dump agents which will generate a core file, however, a known limitation of the JVM core file generators is that only the current thread is preserved in the process image. Therefore, the best way to generate the core file is to attach to the process using gdb, from the directory of the java launcher, then to generate the core file using the gdb "generate " command as follows: 
     gdb [java launcher] [PID_of_problem_JVM] 
     Type the below command to the gdb prompt: 
     gdb) generate [requested core file name] 
     If you do not have gdb installed, use the kill command: 
     kill -11 [PID of problem JVM] 
     and then run jextract against the core file 
     jextract [core file]
     
     and collect the core.{date}.{time}.{pid}.dmp.jar output. 
     
 7.  Take a snapshot of the native stack traces using stackit.sh [http://www.ibm.com/support/docview.wss?uid=swg21222460].
     
     
 8.  Take a second snapshot of network activity:
     
     netstat -an netstat_second.out 
     
 9.  Collect the verbose GC output.
     
     
 10. Does the application require connection to a database server? If yes, what is the state of database server and network connectivity to the database server while the problem was experienced? Application server hang could be caused by database lock contention or network failure to the database server.
     
     

Additional information:  * Recent changes to the server before the problem occurred 
 * Brief description of the applications running while problem occurred 
 * Collect general information of the server as discussed here [http://www.ibm.com/support/docview.wss?uid=swg21231419#generalMustGather]


These data files should then be submitted to IBM Support 

If you want to analyze the javacore files yourself, download the IBM Thread and Monitor Dump Analyzer for Java Technology [http://www.alphaworks.ibm.com/tech/jca]. It is useful for identifying deadlocks, contention, bottlenecks, and to summarize the state of threads within WebSphere Application Server Community Edition.

---

[S5] (swg21694056.txt, RESOLVING THE PROBLEM)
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

[S6] (swg21291189.txt, RESOLVING THE PROBLEM)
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

[S7] (swg21656085.txt, CAUSE)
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
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported A? `[ ] Yes [ ] No` | Unsupported B? `[ ] Yes [ ] No` | Reason: ___

---

