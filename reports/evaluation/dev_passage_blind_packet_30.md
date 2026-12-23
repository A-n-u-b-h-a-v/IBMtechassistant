# Blinded development passage review

Two reviewers independently mark whether the supplied text can support the reference answer.
Each reviewer must annotate a separate copy of the packet; do not show one reviewer's
labels or notes to the other before both copies are locked.
For each arm, record the exact `[S#]` source and a short supporting quote. Mark partial
when only part of the answer is supported. Use `unanswerable_ok` only when the benchmark
is unanswerable and abstention is justified by the supplied text. Do not infer sufficiency
from a document or page match. Resolve disagreements before calculating any score.

Enriched 30-question diagnostic sample; do not generalize rates to full dev.

## PL30_01 — techqa_rag_eval_v1.1 / DEV_Q166

**Question:** Which version of the WebSphere MQ Resource Adapter is shipped with  WebSphere Application Server?

Which version of WebSphere MQ JCA resource adapter is shipped with WebSphere Application Server ? 

**Reference answer:** -

**Benchmark unanswerable:** True

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg1PI70191.txt, Overview)
[Context: IBM PI70191: UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 7.1.0.7 + APAR IT15559 - United States > Overview]
PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of IBM WebSphere Application      *
   *                  Server WebSphere MQ JCA Resource Adapter    *
   ****************************************************************
   * PROBLEM DESCRIPTION: The WebSphere MQ JCA Resource Adapter   *
   *                      shipped within WebSphere Application    *
   *                      Server requires updating.               *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   The WebSphere MQ JCA Resource Adapter shipped within WebSphere
   Application Server is used by all applications connecting to
   WebSphere MQ from within the application server.
   WebSphere Application Server now ships a new version of
   WebSphere MQ fix pack 7.1.0.7 that also includes WMQ RA APAR

---

[S2] (swg1PI84053.txt, Overview)
[Context: IBM PI84053: UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 9.0.0.1 - United States > Overview]
SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 9.0.0.1
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of IBM WebSphere Application      *
   *                  Server                                      *
   ****************************************************************
   * PROBLEM DESCRIPTION: The IBM WebSphere MQ JCA Resource       *
   *                      Adapter shipped with IBM WebSphere      *
   *                      Application Server needs updating.      *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   The WebSphere MQ JCA Resource Adapter shipped within WebSphere
   Application Server is used by all applications connecting to
   WebSphere MQ from within the application server. WebSphere
   Application Server now ships a new version of WebSphere MQ fix
   pack 9.0.0.1.

---

[S3] (swg1PI89985.txt, Overview)
[Context: IBM PI89985: UPDATE WMQ RA TO VERSION 7.1.0.9 - United States > Overview]
SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS NEW FUNCTION.
    
   
   

ERROR DESCRIPTION
 *  Update WMQ RA to version 7.1.0.9
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of IBM WebSphere Application      *
   *                  Server                                      *
   ****************************************************************
   * PROBLEM DESCRIPTION: The IBM WebSphere MQ JCA Resource       *
   *                      Adapter shipped with IBM WebSphere      *
   *                      Application Server needs updating.      *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   The WebSphere MQ JCA Resource Adapter shipped within WebSphere
   Application Server is used by all applications connecting to
   WebSphere MQ from within the application server. WebSphere
   Application Server now ships WebSphere MQ fixpack 7.1.0.9

---

[S4] (swg27023129.txt, Abstract)
[Context: IBM WebSphere MQ resource adapter v7.1 and later statement of support - United States]
ABSTRACT
 This document contains the statement of support for the WebSphere MQ resource adapter provided with WebSphere MQ V7.1 and later. 

CONTENT
WebSphere MQ V7.1 and later includes a J2EE Connector Architecture (JCA) V1.5 resource adapter. The resource adapter implements the JCA V1.5 interfaces and can be used in J2EE 1.4 (or later) compliant application servers to access the resources of a WebSphere MQ queue manager. 

Using the resource adapter with WebSphere Application Server Version 7 and Version 8
The WebSphere MQ messaging provider in WebSphere Application Server Version 7 and Version 8 includes a version of the WebSphere MQ resource adapter. The version of the resource adapter supplied with the Application Server should be used in these environment. 

Updates to the WebSphere MQ resource adapter that is installed with the application server are included in WebSphere Application Server Fix Packs.

For more details please see:

Information about using the WebSphere MQ messaging provider for WebSphere Application Server Version 7.0 [http://publib.boulder.ibm.com/infocenter/prodconn/v1r0m0/topic/com.ibm.scenarios.wmqwasusing.doc/topics/swg21316899.htm]

---

[S5] (swg1PI06627.txt, Overview)
[Context: IBM PI06627: UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 7.0.1.12 - United States > Overview]
ERROR DESCRIPTION
 *  Update the IBM WebSphere MQ JCA Resource Adapter shipped with
   IBM WebSphere Application Server Version 7.0.0.33 and 8.0.0.9
   to WebSphere MQ fix pack 7.0.1.12
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of IBM WebSphere Application      *
   *                  Server WebSphere MQ JCA Resource Adapter    *
   ****************************************************************
   * PROBLEM DESCRIPTION: New maintenance is available for the    *
   *                      WebSphere MQ JCA Resource Adapter.      *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   The version of the WebSphere MQ JCA Resource Adapter
   previously shipped with the product was 7.0.1.10. Newer
   maintenance has been made available by WebSphere MQ: 7.0.1.12.

---

[S6] (swg1PI70191.txt, Overview)
[Context: IBM PI70191: UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 7.1.0.7 + APAR IT15559 - United States > Overview]
Application Server is used by all applications connecting to
   WebSphere MQ from within the application server.
   WebSphere Application Server now ships a new version of
   WebSphere MQ fix pack 7.1.0.7 that also includes WMQ RA APAR
   IT15559 [http://www-01.ibm.com/support/docview.wss?uid=swg1IT15559].

---

[S7] (swg1PI50816.txt, Overview)
[Context: IBM PI50816: UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 7.0.1.13 - United States > Overview]
ERROR DESCRIPTION
 *  Update the IBM WebSphere MQ JCA Resource Adapter shipped with
   IBM WebSphere Application Server Version 7.0.0.41 and 8.0.0.12
   to WebSphere MQ fix pack 7.0.1.13
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of IBM WebSphere Application      *
   *                  Server WebSphere MQ JCA Resource Adapter    *
   ****************************************************************
   * PROBLEM DESCRIPTION: New maintenance is available for the    *
   *                      WebSphere MQ JCA Resource Adapter.      *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   The version of the WebSphere MQ JCA Resource Adapter
   previously shipped with the product was 7.0.1.12. Newer
   maintenance has been made available by WebSphere MQ: 7.0.1.13.

---

[S8] (swg1PI74862.txt, Overview)
[Context: IBM PI74862: UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 7.1.0.7 + APARs IT14385 and IT15559 - United States > Overview]
Application Server is used by all applications connecting to
   WebSphere MQ from within the application server. WebSphere
   Application Server now ships a new version of WebSphere MQ fix
   pack 7.1.0.7 that also includes WMQ RA APARs IT14385 and
   IT15559 [http://www-01.ibm.com/support/docview.wss?uid=swg1IT15559].
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (7 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg1PI70191.txt, Overview)
[Context: IBM PI70191: UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 7.1.0.7 + APAR IT15559 - United States > Overview]
PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of IBM WebSphere Application      *
   *                  Server WebSphere MQ JCA Resource Adapter    *
   ****************************************************************
   * PROBLEM DESCRIPTION: The WebSphere MQ JCA Resource Adapter   *
   *                      shipped within WebSphere Application    *
   *                      Server requires updating.               *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   The WebSphere MQ JCA Resource Adapter shipped within WebSphere
   Application Server is used by all applications connecting to
   WebSphere MQ from within the application server.
   WebSphere Application Server now ships a new version of
   WebSphere MQ fix pack 7.1.0.7 that also includes WMQ RA APAR

---

[S2] (swg1PI53190.txt, Overview)
[Context: IBM PI53190: UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 7.1.0.7 - United States > Overview]
LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of IBM WebSphere Application      *
   *                  Server using the MQ Messaging Provider      *
   ****************************************************************
   * PROBLEM DESCRIPTION: The WebSphere MQ JCA Resource Adapter   *
   *                      shipped within WebSphere Application    *
   *                      Server requires updating.               *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   The WebSphere MQ JCA Resource Adapter shipped within WebSphere
   Application Server is used by all applications connecting to
   WebSphere MQ from within the application server.
   WebSphere MQ fix pack 7.1.0.7 includes a number of updates to
   the WebSphere MQ JCA resource adapter that apply to WebSphere
   Application Server users.

---

[S3] (swg1PM41741.txt, Overview)
[Context: IBM PM41741: UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 7.0.1.5 - United States > Overview]
LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of IBM WebSphere Application      *
   *                  Server using the MQ Messaging Provider      *
   ****************************************************************
   * PROBLEM DESCRIPTION: The WebSphere MQ JCA Resource Adapter   *
   *                      shipped within WebSphere Application    *
   *                      Server requires updating.               *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   The WebSphere MQ JCA Resource Adapter shipped within WebSphere
   Application Server is used by all applications connecting to
   WebSphere MQ from within the application server.
   WebSphere MQ fix pack 7.0.1.5 includes a number of updates to
   the WebSphere MQ JCA resource adapter that apply to WebSphere
   Application Server users.

---

[S4] (swg1PM31880.txt, Overview)
[Context: IBM PM31880: UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 7.0.1.4 - United States > Overview]
LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  Users of the WebSphere MQ messaging         *
   *                  provider for WebSphere Application Server v7*
   ****************************************************************
   * PROBLEM DESCRIPTION: The WebSphere MQ JCA Resource Adapter   *
   *                      within WebSphere Application Server     *
   *                      Version 7.0 requires updating           *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   The WebSphere MQ JCA Resource Adapter shipped within WebSphere
   Application Server Version 7.0 is used by all applications
   connecting to WebSphere MQ from within the application server.
   
   WebSphere MQ fix pack 7.0.1.4 includes a number of updates to
   the WebSphere MQ JCA resource adapter that apply to WebSphere
   Application Server users.

---

[S5] (swg21668491.txt, Question)
[Context: IBM Where can I download the  WebSphere MQ resource adapter? - United States]
QUESTION
 Java™ EE application servers require the WebSphere MQ resource adapter, which is supplied as a JCA Resource Archive (RAR) file called wmq.jmsra.rar.

Where can I get it?

---

[S6] (swg1PI84053.txt, Overview)
[Context: IBM PI84053: UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 9.0.0.1 - United States > Overview]
SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  UPDATE IBM WEBSPHERE MQ JCA RESOURCE ADAPTER TO VERSION 9.0.0.1
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of IBM WebSphere Application      *
   *                  Server                                      *
   ****************************************************************
   * PROBLEM DESCRIPTION: The IBM WebSphere MQ JCA Resource       *
   *                      Adapter shipped with IBM WebSphere      *
   *                      Application Server needs updating.      *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   The WebSphere MQ JCA Resource Adapter shipped within WebSphere
   Application Server is used by all applications connecting to
   WebSphere MQ from within the application server. WebSphere
   Application Server now ships a new version of WebSphere MQ fix
   pack 9.0.0.1.

---

[S7] (swg27023129.txt, Abstract)
[Context: IBM WebSphere MQ resource adapter v7.1 and later statement of support - United States]
ABSTRACT
 This document contains the statement of support for the WebSphere MQ resource adapter provided with WebSphere MQ V7.1 and later. 

CONTENT
WebSphere MQ V7.1 and later includes a J2EE Connector Architecture (JCA) V1.5 resource adapter. The resource adapter implements the JCA V1.5 interfaces and can be used in J2EE 1.4 (or later) compliant application servers to access the resources of a WebSphere MQ queue manager. 

Using the resource adapter with WebSphere Application Server Version 7 and Version 8
The WebSphere MQ messaging provider in WebSphere Application Server Version 7 and Version 8 includes a version of the WebSphere MQ resource adapter. The version of the resource adapter supplied with the Application Server should be used in these environment. 

Updates to the WebSphere MQ resource adapter that is installed with the application server are included in WebSphere Application Server Fix Packs.

For more details please see:

Information about using the WebSphere MQ messaging provider for WebSphere Application Server Version 7.0 [http://publib.boulder.ibm.com/infocenter/prodconn/v1r0m0/topic/com.ibm.scenarios.wmqwasusing.doc/topics/swg21316899.htm]
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_02 — techqa_rag_eval_v1.1 / DEV_Q193

**Question:** Are there any probes that can connecto the Nokia NSP EPC v17.9 and Nokia NSP RAN v17.3 using JMS/HTTP?

The customer has asked if there are any probes that can connect to their Nokia servers, both of which use a HTTP/JMS interface:

 Nokia NSP EPC v17.9 
 Nokia NSP RAN v17.3 

**Reference answer:** This probe is written to support Nokia Network Functions Manager for Packet release 17.3.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg1IY92774.txt, Overview)
[Context: IBM IY92774: NokiaNetAct3GPP - Fixed port for communication (firewall) - United States > Overview]
ERROR DESCRIPTION
 *  The customer does not accept that that the probe cannot
   configure/maintain the port and describes the scenario whereby
   the probe/element manager are unable to maintain the port;
   
   "We also tried to force the port to stay the same with the
   ORBLocalPort property, it made its job (in the sense that the
   source port did remain the same)
   but the IORs were different in any case, and, what's more, if
   the probe dies, it fails next connection attempt because the
   port remains opened."
   
   So in this sense theb probe is behaving abnormally with respect
   to the API client standards.
   
   The solution would appear to be to discuss the problem with
   Nokia to see if there is something in the probe/element manager
   that can be done for a forced disconnection of the client.
   
   In the attached
   
   'Nokia FM CORBA Interface
   3GPP Compliant Northbound Interface
   Interface Specification'
   Chapter 9.3
   
   it is stated that:
   
   "When 3GPP Manager subscribes it is supposed to use a fix IOR
   for the SequencePushConsumer object in its attach_push call"
   
   and:
   
   "In the case where the 3GPP Manager is stopped without an
   unsubscribe being performed (i.e. manually killed or died), its
   subscription stays active. But when it is restarted and a new
   subscribe is attempted, the external manager will receive the
   exception ?AlreadySubscribed?."
   
   Instead, from the attached log of the probe we can see that, for
   repeated attempts, all probe IOR numbers are different!
   Therefore, when a "dirty" disconnection happens between the
   probe and IRPAgent, the next attach attempt is performed by the
   probe with a new IOR, while the old one remains in Nokia Netact
   NBIF subscription table indefinitely. No "Already subscribed"
   message will ever be received by the probe this way.
   After many attempts the 3GPP IRPAgent "believes" it has a large

---

[S2] (swg1IY96876.txt, Overview)
[Context: IBM IY96876: Nokia Netact (3GPP) : Probe cannot be used on same server to connect to multiple instances - United States > Overview]
# IBM IY96876: Nokia Netact (3GPP) : Probe cannot be used on same server to connect to multiple instances - United States

SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS FIXED IF NEXT.
    
   
   

ERROR DESCRIPTION
 *  A customer has reported a problem with the latest Nokia NetAct
   probe when used to connect from one server to many element
   managers.
   The probes all seem to collect data from the first element
   manager connected to.
   
   Patch System ID:
       $ProjectRevision: 1.26.1.9 $
   
   On Solaris.
   
   Example properties;
   
   AlarmIrpName                : 'AlarmIRP'
   NamingServiceIORRequest     : 'GET /cgi-bin/get_nbif_ior'
   NetActServerName            :
   'mi11cor2.r11.netact.vodafoneomnitel.it'
   NetActServerPort            : 10115
   NotificationIrpName         : 'NotificationIRP/FMNotifIRP'
   
   Only the host/port changes between probes, referring to
   different element managers.
   
   They configured the probe as follows, after finding problems
   with using the '0' setting for ORBLocalPort.
   
   probe#1 - 10115 -> EMS1
   probe#1 - 33333 <- EMS1
   
   probe#2 - 10115 -> EMS2
   probe#2 - 44444 <- EMS2
   
   probe#3 - 10115 -> EMS2
   probe#3 - 55555 <- EMS2
   
   But the problem remained.
   
   They are using the GET IOR method, could this cause the problem,
   i.e. a temporary file with the IOR in.
   
   
    
   
   

LOCAL FIX
 *  n/a

---

[S3] (swg21679282.txt, Abstract)
[Context: IBM Withdrawal from IBM Passport Advantage download website and End of Support for selected Netcool/OMNIbus Probes - United States]
Probe for Nokia-Siemens NetAct 3GPP V4 (CORBA)
>> Replacement/Updated Version: Probe for Nokia-Siemens NetAct 3GPP V6 (CORBA)

Probe for Motorola OMC-R GSR8 (CORBA)
>> Replacement/Updated Version: Probe for Motorola OMC-R GSR9 (CORBA)

Probe for Nokia-Siemens Switch / Radio / @vantage Commander (Corba) 3GPP V5.5
>> Replacement/Updated Version: Probe for Nokia-Siemens Switch/Radio/@vantage Commander (CORBA) 3GPP V6.3

Probe for CA Spectrum (CORBA)
>> Replacement/Updated Version: Probe for CA Spectrum V9 (CORBA)

Probe for Cisco Transport Manager (CORBA)
>> Replacement/Updated Version: Probe for Cisco Transport Manager 9.0 (CORBA)

Probe for Alcatel-Lucent 9753 WIMAX OMC WR
>> Replacement/Updated Version: Generic Probe for 3GPP (CORBA)

Probe for Huawei T2000 Corba
>> Replacement/Updated Version: Probe for Huawei U2000 (CORBA)

Probe for Generic ODBC
>> Replacement/Updated Version: Probe for JDBC

Probe for Oracle
>> Replacement/Updated Version: Probe for JDBC

Probe for Nokia-Siemens NetAct for Broadband
>> Replacement/Updated Version: Socket Probe

Probe for Nokia-Siemens NetAct NMS2000 (ASCII)
>> Replacement/Updated Version: Socket Probe and extended rules files in Probe Extension package

Probe for Alcatel-Lucent 5620 Network Manager (Corba)
>> Replacement/Updated Version: Probe for Alcatel-Lucent 5620 Logfile

Probe for Alcatel-Lucent 5620 SAM JMS v5, v6, v7, v8, v9
>> Replacement/Updated Version: Probe for Alcatel-Lucent 5620 SAM v10 JMS

---

[S4] (swg21569063.txt, Overview)
[Context: IBM Nokia Netact for Wireless 3GPP v6 probe fails to connect - United States > Overview]
# IBM Nokia Netact for Wireless 3GPP v6 probe fails to connect - United States

Invalid IRPVersion; Nokia Netact for Wireless 3GPP v6; probe TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 How can I configure the Nokia Netact 3GPP probe to connect to the Alarm and Notification IRP?

---

[S5] (swg1IY96876.txt, Overview)
[Context: IBM IY96876: Nokia Netact (3GPP) : Probe cannot be used on same server to connect to multiple instances - United States > Overview]
LOCAL FIX
 *  n/a
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: Users of the probe nco_p_nokia_netact_3gpp   *
   ****************************************************************
   * PROBLEM DESCRIPTION: Current Behaviour : If there are        *
   *                      multiple instances of the probe running *
   *                      on same machine and if each one of them *
   *                      is configured to connect to different   *
   *                      element manager. First probe instance   *
   *                      is getting events from the all the      *
   *                      element managers.                       *
   *                                                              *
   *                                                              *
   *                                                              *
   ****************************************************************
   * RECOMMENDATION:                                              *
   *                                                              *
   ****************************************************************
   Required behaviour: Each instance of the probe should get
   events only from the Element Manager for which it is
   configured.
   
   
    
   
   

PROBLEM CONCLUSION

TEMPORARY FIX

---

[S6] (swg1IZ52452.txt, Overview)
[Context: IBM IZ52452: INCORRECT DOCUMENTATION OF OUR OMNIBUS-3.X-SOLARIS2-PROBE-NCO-P-NOKIA-NETACT-3GPP-V6 PROBE - United States > Overview]
PROBLEM SUMMARY
 *  ****************************************************************
   USERS AFFECTED:
   All users of the Probe for Nokia NetAct
   ****************************************************************
   PROBLEM DESCRIPTION:
   Page 5 of the guide lists three methods for connecting to Nokia
   NetAct version 6.
   
   However, the second method listed (Using Interoperable Object
   Reference (IOR) files) is missing from the guide (although the
   poperties themselves are describe in the Properties and command
   line options topic).
   ****************************************************************
   RECOMMENDATION:
   The guide will be updated with the next release of this probe.
   ****************************************************************

---

[S7] (swg1IV96981.txt, Overview)
[Context: IBM IV96981: ISSUES FOUND DURING 2017 NSP NFM-P 5620 SERVICE AWARE MANAGER CERTIFICATION AGAINST JAVA ALCATEL5620SAMCOLLECTOR - United States > Overview]
LOCAL FIX
 *  NA
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * ITNM discovery with SAM 5620 Java Collector against SAM 5620 *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * JMS support for Java collector is removed                    *
   * Collector now does not support SAM 5620 redundancy feature   *
   ****************************************************************
   * RECOMMENDATION:                                              *
   * 4.2.0-ITNMIP-FP0004                                          *
   ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  Customer should seen changes in the collector config file, where
   there are no more:
       1. primaryHost or secondaryHost (replaced by a single "host"
   parameter)
       2. No more JMS related configurations
   
   New Nokia MPR 9500 support that includes microwave topology
   
   
    
   
   

TEMPORARY FIX

COMMENTS

---

[S8] (swg21569063.txt, Resolving The Problem)
[Context: IBM Nokia Netact for Wireless 3GPP v6 probe fails to connect - United States]
RESOLVING THE PROBLEM
Check the iprId and irpVersion from the Netact server. The probe should be configured to use the irpVersion as the AlarmIRPName and NotificationIRPName properties. 

For example, if the current versions are defined as the following: 

32.111 V6.2 - Alarm IRP 

32.303 V6.1 - Notification IRP 

32.623 V6.3 - Entry Point IRP 

Set the probe properties: 

EntryPointIrpFile : "/opt/netcool/omnibus/probes/solaris2/entrypointior.txt" #full path to IOR file for entry point IRP 

AlarmIRPName : "32.111 V6.2" 

NotificationIRPName: "32.303 V6.1"
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (7 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg1IY96876.txt, Overview)
[Context: IBM IY96876: Nokia Netact (3GPP) : Probe cannot be used on same server to connect to multiple instances - United States > Overview]
# IBM IY96876: Nokia Netact (3GPP) : Probe cannot be used on same server to connect to multiple instances - United States

SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS FIXED IF NEXT.
    
   
   

ERROR DESCRIPTION
 *  A customer has reported a problem with the latest Nokia NetAct
   probe when used to connect from one server to many element
   managers.
   The probes all seem to collect data from the first element
   manager connected to.
   
   Patch System ID:
       $ProjectRevision: 1.26.1.9 $
   
   On Solaris.
   
   Example properties;
   
   AlarmIrpName                : 'AlarmIRP'
   NamingServiceIORRequest     : 'GET /cgi-bin/get_nbif_ior'
   NetActServerName            :
   'mi11cor2.r11.netact.vodafoneomnitel.it'
   NetActServerPort            : 10115
   NotificationIrpName         : 'NotificationIRP/FMNotifIRP'
   
   Only the host/port changes between probes, referring to
   different element managers.
   
   They configured the probe as follows, after finding problems
   with using the '0' setting for ORBLocalPort.
   
   probe#1 - 10115 -> EMS1
   probe#1 - 33333 <- EMS1
   
   probe#2 - 10115 -> EMS2
   probe#2 - 44444 <- EMS2
   
   probe#3 - 10115 -> EMS2
   probe#3 - 55555 <- EMS2
   
   But the problem remained.
   
   They are using the GET IOR method, could this cause the problem,
   i.e. a temporary file with the IOR in.
   
   
    
   
   

LOCAL FIX
 *  n/a

---

[S2] (swg1IZ52452.txt, Overview)
[Context: IBM IZ52452: INCORRECT DOCUMENTATION OF OUR OMNIBUS-3.X-SOLARIS2-PROBE-NCO-P-NOKIA-NETACT-3GPP-V6 PROBE - United States > Overview]
# IBM IZ52452: INCORRECT DOCUMENTATION OF OUR OMNIBUS-3.X-SOLARIS2-PROBE-NCO-P-NOKIA-NETACT-3GPP-V6 PROBE - United States

SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  It was mention in out probes & TSM (Nokia) guide: Probe for
   Nokia NetAct 3GPP (CORBA) doc version 0.0.4297 for 3GPP v6 page
   5 which mention the below
   
   Nokia NetAct 3GPP v6
   For the 3GPP v6 version of Nokia NetAct, the Probe for Nokia
   NetAct 3GPP (CORBA) acts as an Integration Reference Point (IRP)
   Manager and connects to the Nokia NetAct OMCR GSR system using a
   CORBA interface. The AlarmIRPOperation and
   NotificationIRPOperation points form a part of the IRP agent to
   which the probe connects through a CORBA interface.
   The probe uses one of the following methods for this connection:
    Using Entry Point IRP
    Using Interoperable Object Reference (IOR) files
    Using the Naming Service
   
   --- Customer Reported ---
   
   Unable to find the following said method (which was stated in
   our probe guide) in the probe for
   omnibus-3.x-solaris2-probe-nco-p-nokia-netact-3gpp-v6
   
   1) Using Entry Point IRP
   2) Using IOR files
   3) Using Naming Service
   
   In the new probe customer couldn't find the properties for the
   IOR files. In the V4 probe, there are two properties:
   AlarmIrpFile and
   NotificationIrpFile, but there properties are not valid for V6
   anymore, so the question is how to set the IOR properties in V6
   probe?

---

[S3] (swg22005197.txt, Abstract)
[Context: IBM Tivoli Netcool/OMINbus Integrations Release Notice - Probe for Nokia Network Functions Manager for Packet (nco-p-nokia-nfmp-1_0) - United States]
ABSTRACT
 This new probe will be ready for downloading on July 20, 2017. 

CONTENT
 

This probe is written to support Nokia Network Functions Manager for Packet release 17.3.

You can download the package you require from the IBM Passport Advantage website:

www-01.ibm.com/support/knowledgecenter/SSSHTQ/omnibus/probes/nokia_nfmp/wip/concept/nknfmp_intro.html [http://www-01.ibm.com/support/knowledgecenter/SSSHTQ/omnibus/probes/nokia_nfmp/wip/concept/nknfmp_intro.html]

Netcool/OMNIbus V8.1

If you are running Netcool/OMNIbus V8.1, a single package contains versions of the probe for all supported Operating Systems. To obtain this new package, use the Find by part number field to search for part number: CNL6HEN

The Netcool/OMNIbus V8.1 version of this probe supports the following Operating Systems:

AIX, Linux, Solaris and Windows.

Netcool/OMNIbus V7.4.0

If you are running Netcool/OMNIbus V7.4.0, a separate package is supplied for each Operating System. To obtain this new package, use the Find by part number field to search for the part number that corresponds to your Operating System as shown in the table below.

---

[S4] (swg21679282.txt, Abstract)
[Context: IBM Withdrawal from IBM Passport Advantage download website and End of Support for selected Netcool/OMNIbus Probes - United States]
Probe for Nokia-Siemens NetAct 3GPP V4 (CORBA)
>> Replacement/Updated Version: Probe for Nokia-Siemens NetAct 3GPP V6 (CORBA)

Probe for Motorola OMC-R GSR8 (CORBA)
>> Replacement/Updated Version: Probe for Motorola OMC-R GSR9 (CORBA)

Probe for Nokia-Siemens Switch / Radio / @vantage Commander (Corba) 3GPP V5.5
>> Replacement/Updated Version: Probe for Nokia-Siemens Switch/Radio/@vantage Commander (CORBA) 3GPP V6.3

Probe for CA Spectrum (CORBA)
>> Replacement/Updated Version: Probe for CA Spectrum V9 (CORBA)

Probe for Cisco Transport Manager (CORBA)
>> Replacement/Updated Version: Probe for Cisco Transport Manager 9.0 (CORBA)

Probe for Alcatel-Lucent 9753 WIMAX OMC WR
>> Replacement/Updated Version: Generic Probe for 3GPP (CORBA)

Probe for Huawei T2000 Corba
>> Replacement/Updated Version: Probe for Huawei U2000 (CORBA)

Probe for Generic ODBC
>> Replacement/Updated Version: Probe for JDBC

Probe for Oracle
>> Replacement/Updated Version: Probe for JDBC

Probe for Nokia-Siemens NetAct for Broadband
>> Replacement/Updated Version: Socket Probe

Probe for Nokia-Siemens NetAct NMS2000 (ASCII)
>> Replacement/Updated Version: Socket Probe and extended rules files in Probe Extension package

Probe for Alcatel-Lucent 5620 Network Manager (Corba)
>> Replacement/Updated Version: Probe for Alcatel-Lucent 5620 Logfile

Probe for Alcatel-Lucent 5620 SAM JMS v5, v6, v7, v8, v9
>> Replacement/Updated Version: Probe for Alcatel-Lucent 5620 SAM v10 JMS

---

[S5] (swg1IZ64979.txt, Overview)
[Context: IBM IZ64979: MULTIPLE CONNECTIONS FROM THE NOKIA NETACK PROBE TO DE - United States > Overview]
ERROR DESCRIPTION
 *  For every alarm that Customer insert into the object server,
   they have a trigger
   that will take the value of @EventId (made from the CORBA
   NV_ALARM_ID)
   and pass that to a shell script that telnet?s to the probe?s
   command
   port, issues the ?userid_acknowledge_alarm <@EventId> <user>?
   command,
   and then issue a quit aftrer it receives the response.
   
   In the properties file, we have:
   
   Server          : 'PRD_AB_COL_01'
   ServerBackup    : 'PRD_AB_COL_02'
   Mode                            : "master"
   PeerHost                    : '75.154.130.231'
   Peerport                    : 9996
   NetActServerName        :       '154.11.26.28'
   NotificationCategories :        'AlarmIRP'
   AlarmIrpName    :       'rel_6/AlarmIRP'
   NotificationIrpName           :       'rel_6/NotificationIRP'
   InstanceId      :       '11'
   MessageLevel                  :       'debug'
   PropsFile                     :
   '/opt/netcool/omnibus/probes/NSN/nokia_netact_3gpp_v6.props'
   RulesFile                     :
   '/opt/netcool/omnibus/probes/NSN/nokia_netact_3gpp_v6.rules'
   MaxLogFileSize                :       16772160
   MessageLog                    :
   '/opt/netcool/omnibus/probes/NSN/nokia_netact_3gpp_v6.log'
   RawCapture                    :       1
   RawCaptureFile                :
   '/opt/netcool/omnibus/probes/NSN/nokia_netact_3gpp_v6.cap'
   MaxRawFileSize  :       100000
   Resynch                         : 'true'
   OrbLocalPort    :       5001
   AuthUserName :  'probeuser'
   AuthPassword :  'AMFGBBAICDFMCFCF'
   Retry   :       'true'

---

[S6] (swg1IY92774.txt, Overview)
[Context: IBM IY92774: NokiaNetAct3GPP - Fixed port for communication (firewall) - United States > Overview]
ERROR DESCRIPTION
 *  The customer does not accept that that the probe cannot
   configure/maintain the port and describes the scenario whereby
   the probe/element manager are unable to maintain the port;
   
   "We also tried to force the port to stay the same with the
   ORBLocalPort property, it made its job (in the sense that the
   source port did remain the same)
   but the IORs were different in any case, and, what's more, if
   the probe dies, it fails next connection attempt because the
   port remains opened."
   
   So in this sense theb probe is behaving abnormally with respect
   to the API client standards.
   
   The solution would appear to be to discuss the problem with
   Nokia to see if there is something in the probe/element manager
   that can be done for a forced disconnection of the client.
   
   In the attached
   
   'Nokia FM CORBA Interface
   3GPP Compliant Northbound Interface
   Interface Specification'
   Chapter 9.3
   
   it is stated that:
   
   "When 3GPP Manager subscribes it is supposed to use a fix IOR
   for the SequencePushConsumer object in its attach_push call"
   
   and:
   
   "In the case where the 3GPP Manager is stopped without an
   unsubscribe being performed (i.e. manually killed or died), its
   subscription stays active. But when it is restarted and a new
   subscribe is attempted, the external manager will receive the
   exception ?AlreadySubscribed?."
   
   Instead, from the attached log of the probe we can see that, for
   repeated attempts, all probe IOR numbers are different!
   Therefore, when a "dirty" disconnection happens between the
   probe and IRPAgent, the next attach attempt is performed by the
   probe with a new IOR, while the old one remains in Nokia Netact
   NBIF subscription table indefinitely. No "Already subscribed"
   message will ever be received by the probe this way.
   After many attempts the 3GPP IRPAgent "believes" it has a large

---

[S7] (swg1IV96981.txt, Overview)
[Context: IBM IV96981: ISSUES FOUND DURING 2017 NSP NFM-P 5620 SERVICE AWARE MANAGER CERTIFICATION AGAINST JAVA ALCATEL5620SAMCOLLECTOR - United States > Overview]
# IBM IV96981: ISSUES FOUND DURING 2017 NSP NFM-P 5620 SERVICE AWARE MANAGER CERTIFICATION AGAINST JAVA ALCATEL5620SAMCOLLECTOR - United States

SUBSCRIBE TO THIS APAR
By subscribing, you receive periodic emails alerting you to the status of the APAR, along with a link to the fix after it becomes available. You can track this item individually or track all items by product.

Notify me when this APAR changes.

Notify me when an APAR for this component changes.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Details:  This APAR will be the place holder for any issue raise
   during the the certification. This APAR includes:
   
   1. Removal of the Java Alcatel5620SamCollector support for NSP
   NFM-P Java
   Messaging System (JMS). The Java Alcatel5620SAMCollector has
   removed support for these
   features due to concerns raised in the 2016 certification. (JMS
   codes is not removed, but
   commented out in case someone needs to use it)
   2. High Availability (HA) features. This feature rely on the JMS
   in receiving the notification
   of the HA activity. Since JMS feature is removed, HA feature
   also need to be removed
   3. Null pointer exception for MPLS interface (adding checking
   for  terminatedPortPointer & nodeId)
   4. New Nokia MPR 9500 device support
   
   
    
   
   

LOCAL FIX
 *  NA
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_03 — techqa_rag_eval_v1.1 / DEV_Q206

**Question:** Why does nco_confpack -export fail with the message "Tool in menu but not found"?



I tried to export OMNIbus configuration using nco_confpack command and I get the following message:

Tool in menu but not found, menu: AlertsMenu, tool: Close

I've also tried using it with -list command and I get the same error.

Why is this happening?

**Reference answer:** The menu AlertsMenu has a tool in it called CLEAR_LWY, however the tool no longer exists.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21672071.txt, Overview)
[Context: IBM Netcool conf pack command - United States > Overview]
# IBM Netcool conf pack command - United States

tool; menu; not found; confpack TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Migrating to a new version of Omnibus, running nco_confpack:

$OMNIHOME/bin/nco_confpack -list -server NCOMS -user ncadmin -file /tmp/nco_confpack.list 

Received this error: Tool in menu but not found, menu: AlertsMenu, tool: CLEAR_LWY.

---

[S2] (swg21294709.txt, Resolving The Problem)
[Context: IBM nco_confpack fails to import tools when required OSfile exists - United States]
RESOLVING THE PROBLEM
The file can be listed as an exclusion on export. 


When nco_confpack exports packages, it checks the exclusion file $NCHOME/omnibus/etc/exclusions.xml. Any files in the directories excluded in exclusions.xml are not included in the export, and will not be imported. 

$NCHOME/omnibus/etc/exclusions.xml has the following format, note the Solaris platform is listed in this example - 

<Platform Name="SunOS" Type="UNIX">
<Dir Name="/bin"/>
<Dir Name="/etc"/>
<Dir Name="/lib"/>
<Dir Name="/sbin"/>
<Dir Name="/usr"/>
</Platform>

Add the directory that contains the existing file to the appropriate platform section.

For Solaris, assuming the existing file is /directory/filename,
<Platform Name="SunOS" Type="UNIX">
<Dir Name="/bin"/>
<Dir Name="/etc"/>
<Dir Name="/lib"/>
<Dir Name="/sbin"/>
<Dir Name="/usr"/>
<Dir Name="/directory"/>
</Platform>

This change must be made on the server that nco_confpack is used to export configuration information from. The exclusions.xml file is not used on import.

Export the configuration package again, and import the new configuration package.

---

[S3] (swg21672071.txt, Symptom)
[Context: IBM Netcool conf pack command - United States]
SYMPTOM
The command fails and the following error is received: Tool in menu but not found, menu: AlertsMenu, tool: CLEAR_LWY.

---

[S4] (swg1IV45775.txt, Overview)
[Context: IBM IV45775: DOCUMENTATION DOES NOT DEFINE NCO_CONFPACK ON RENAMED TOOLS - United States > Overview]
# IBM IV45775: DOCUMENTATION DOES NOT DEFINE NCO_CONFPACK ON RENAMED TOOLS - United States

SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  The documentation for nco_confpack does not clearly define what
   happens when nco_confpack is used on tools that are renamed.
   
   If a customer have identical object servers (one in prod and one
   in dev) and they rename a tool in the second object server and
   use nco_confpack to export that object server. When they import
   the confpack to the first object server, they will see two
   copies of the tool.  One with the original name and one with the
   new name.  This is causing the customer confusion since the
   documentation does mention using nco_confpack to REPLICATE
   object servers but clearly, it is not replicating but adding to
   an existing object server.
   
   So the documentation should have something to let the customer
   know what nco_confpack will do in such situation.  Maybe a
   warning or caveat.
   
   
    
   
   

LOCAL FIX
 *  Customer currently needs to log back into the production object
   server and removed the OLD tool.

---

[S5] (swg21432060.txt, Cause)
[Context: IBM ObjectServer file definitions in Netcool OMNIbus 7.3 - United States]
CAUSE
According to the product documentation you can use nco_confpack utility to import and export a number of ObjectServer objects, (see Related Information link below for further information). These objects include: 

•Triggers 
•Trigger groups
•Procedures 
•User-defined signals
•Menus
•Tools
•Prompts
•Classes 
•Conversions
•Column visuals
•Colors
•Users
•Groups 
•Roles
•Tables 
•Indexes
•Views
•Restriction filters
•ObjectServer file definitions

But when we run confpack -list from our command like, it does not shows any ObjectServer file definitions (the last item in the above list). It only has the following output:
....
ObjectServer NCOMS Auto AdvCorr_LPC_RC
ObjectServer NCOMS Class AAA Generic(62000) 
ObjectServer NCOMS ColVisual Acknowledged 
ObjectServer NCOMS Color 0
ObjectServer NCOMS ConversionSet Acknowledged 
ObjectServer NCOMS Group Probe
ObjectServer NCOMS Index serial 
ObjectServer NCOMS Menu AlertsMenu
ObjectServer NCOMS Procedure send_email 
ObjectServer NCOMS Role SecurityAdmin 
ObjectServer NCOMS SQLFile trigger_stats_report 
ObjectServer NCOMS Signal stats_reset 
ObjectServer NCOMS Table alerts.status
ObjectServer NCOMS Tool Telnet Tool 
ObjectServer NCOMS User test
ObjectServer NCOMS View master.groups 
....
....

---

[S6] (swg1IV45775.txt, Overview)
[Context: IBM IV45775: DOCUMENTATION DOES NOT DEFINE NCO_CONFPACK ON RENAMED TOOLS - United States > Overview]
LOCAL FIX
 *  Customer currently needs to log back into the production object
   server and removed the OLD tool.
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * All users of Tivoli Netcool/OMNIbus V7.2.1.                  *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * It is unclear in the documentation that nco_confpack is not  *
   * intended to be used for replicating or cloning               *
   * ObjectServers. It is intended only for exporting and         *
   * importing partial configuration data between ObjectServers.  *
   ****************************************************************
   * RECOMMENDATION:                                              *
   * The updated documentation will be published to the           *
   * information center in Q4 2013.                               *
   ****************************************************************

---

[S7] (swg24027482.txt, Abstract)
[Context: IBM Tivoli Netcool/OMNIbus 7.3.0 Fix Pack 4, 7.3.0-TIV-NCOMNIbus-FP0004 - United States]
IZ86656
OMNIbus 7.3 is now supported on AIX 7.1.


IZ84650
The recorded profiling times may be incorrect on a busy system.
The profiling timer was not being suspended when the Object
Server was busy with other tasks. This problem has been
resolved.


IZ86876
When running the 'uninstall' program for a gateway or probe, the
uninstaller would be removed but the gateway or probe would
remain installed. This has been fixed.


IZ83743
Japanese character strings are truncated when displayed in the
bottom portion of the Windows event list. This problem has been
resolved.


IZ81420
When a group is deleted via the Administrator, the tool access
data associated with that group is not removed. This caused
nco_confpack export to fail. The tool access data associated
with the group is now removed. However, if the Administrator is
not used to delete the group - if the group is deleted using the
SQL interface, with 'drop group <group_name>' - the tool access
data will not be removed, and the nco_confpack export will still
fail.


IZ84304
Reduced memory required for storing large multi-column lookup
tables.
Increased performance of lookup tables with large numbers of
entries.


IZ86660
If a tool that required a prompt was launched, it would be
executed when the prompt window is closed with the 'X' or using
Alt+F4. The new and correct behavior will be for the tool
execution to be aborted.


IZ89203
Probes on Windows failed to locate rules files given by relative
paths on the command line. This has now been fixed.


IZ69192
Probes on Windows could create log file pools instead of writing
to a single log file. This has been fixed.

---

[S8] (swg1IZ67229.txt, Overview)
[Context: IBM IZ67229: PREDICTIVE EVENTING JAR FILE (FOR NCO_CONFPACK IMPORT) DOES NOT CONTAIN NEW MENU ITEMS - United States > Overview]
# IBM IZ67229: PREDICTIVE EVENTING JAR FILE (FOR NCO_CONFPACK IMPORT) DOES NOT CONTAIN NEW MENU ITEMS - United States

SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Two tools, "Show Critical Events Threshold" and "Show Prediction
   Confidence", are included in the predictive eventing package but
   the tools do not appear in any menus.
   
   
    
   
   

LOCAL FIX
 *  The following menu items can be created using
   nco_config/Administrator to allow the imported tools to be run.
   
   TAB MENU > Add Item Type: Tools
   TOOL: Show Critical Events Threshold
   TITLE: Show Critical Events Threshold
   
   TAB MENU > Add Item Type: Tools
   TOOL: Show Prediction Confidence
   TITLE: Show Prediction Confidence
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21672071.txt, Overview)
[Context: IBM Netcool conf pack command - United States > Overview]
# IBM Netcool conf pack command - United States

tool; menu; not found; confpack TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Migrating to a new version of Omnibus, running nco_confpack:

$OMNIHOME/bin/nco_confpack -list -server NCOMS -user ncadmin -file /tmp/nco_confpack.list 

Received this error: Tool in menu but not found, menu: AlertsMenu, tool: CLEAR_LWY.

---

[S2] (swg1IZ67229.txt, Overview)
[Context: IBM IZ67229: PREDICTIVE EVENTING JAR FILE (FOR NCO_CONFPACK IMPORT) DOES NOT CONTAIN NEW MENU ITEMS - United States > Overview]
# IBM IZ67229: PREDICTIVE EVENTING JAR FILE (FOR NCO_CONFPACK IMPORT) DOES NOT CONTAIN NEW MENU ITEMS - United States

SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Two tools, "Show Critical Events Threshold" and "Show Prediction
   Confidence", are included in the predictive eventing package but
   the tools do not appear in any menus.
   
   
    
   
   

LOCAL FIX
 *  The following menu items can be created using
   nco_config/Administrator to allow the imported tools to be run.
   
   TAB MENU > Add Item Type: Tools
   TOOL: Show Critical Events Threshold
   TITLE: Show Critical Events Threshold
   
   TAB MENU > Add Item Type: Tools
   TOOL: Show Prediction Confidence
   TITLE: Show Prediction Confidence

---

[S3] (swg21672071.txt, Symptom)
[Context: IBM Netcool conf pack command - United States]
SYMPTOM
The command fails and the following error is received: Tool in menu but not found, menu: AlertsMenu, tool: CLEAR_LWY.

---

[S4] (swg21272551.txt, Question)
[Context: IBM Duplicate menu path when using nco_confpack - United States]
QUESTION
 What causes the error: "Duplicate menu path: MapPageOVMenu" when using nco_confpack to export or import object server data?

---

[S5] (swg1IV45775.txt, Overview)
[Context: IBM IV45775: DOCUMENTATION DOES NOT DEFINE NCO_CONFPACK ON RENAMED TOOLS - United States > Overview]
# IBM IV45775: DOCUMENTATION DOES NOT DEFINE NCO_CONFPACK ON RENAMED TOOLS - United States

SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  The documentation for nco_confpack does not clearly define what
   happens when nco_confpack is used on tools that are renamed.
   
   If a customer have identical object servers (one in prod and one
   in dev) and they rename a tool in the second object server and
   use nco_confpack to export that object server. When they import
   the confpack to the first object server, they will see two
   copies of the tool.  One with the original name and one with the
   new name.  This is causing the customer confusion since the
   documentation does mention using nco_confpack to REPLICATE
   object servers but clearly, it is not replicating but adding to
   an existing object server.
   
   So the documentation should have something to let the customer
   know what nco_confpack will do in such situation.  Maybe a
   warning or caveat.
   
   
    
   
   

LOCAL FIX
 *  Customer currently needs to log back into the production object
   server and removed the OLD tool.

---

[S6] (swg21272551.txt, Cause)
[Context: IBM Duplicate menu path when using nco_confpack - United States]
CAUSE
Due to having 2 menus with the same name in the tools menu.

---

[S7] (swg1IZ67229.txt, Overview)
[Context: IBM IZ67229: PREDICTIVE EVENTING JAR FILE (FOR NCO_CONFPACK IMPORT) DOES NOT CONTAIN NEW MENU ITEMS - United States > Overview]
PROBLEM SUMMARY
 *  ****************************************************************
   USERS AFFECTED:
   sers of nco_confpack
   ****************************************************************
   PROBLEM DESCRIPTION:
   Predictive eventing jar file (for nco_confpack import) does not
   contain new Menu items.
   ****************************************************************
   RECOMMENDATION:
   Apply the maintenance packages listed in the Problem Conclusion.
   ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  Add menu items to jar package.
   The fix for this APAR is contained in the following maintenance
   packages:
        | fix pack | 7.3.0-TIV-NCOMNIbus-FP0001
   
   
    
   
   

TEMPORARY FIX

COMMENTS

---

[S8] (swg1IV45775.txt, Overview)
[Context: IBM IV45775: DOCUMENTATION DOES NOT DEFINE NCO_CONFPACK ON RENAMED TOOLS - United States > Overview]
LOCAL FIX
 *  Customer currently needs to log back into the production object
   server and removed the OLD tool.
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * All users of Tivoli Netcool/OMNIbus V7.2.1.                  *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * It is unclear in the documentation that nco_confpack is not  *
   * intended to be used for replicating or cloning               *
   * ObjectServers. It is intended only for exporting and         *
   * importing partial configuration data between ObjectServers.  *
   ****************************************************************
   * RECOMMENDATION:                                              *
   * The updated documentation will be published to the           *
   * information center in Q4 2013.                               *
   ****************************************************************
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_04 — techqa_rag_eval_v1.1 / TRAIN_Q576

**Question:** JD Edwards Adapter supported in BPM 8.5.6?



Hi experts, I have a question about the support for the JD Edwards Adapter in BPM 8.5.6, because the Infocenter for BPM 8.5.6 doesn't have a detailed explanation for this adapter unlike infocenter for BPM 8.5.5, I just wondering which is the most current version of JD Edwards supported in this Adapter ?

**Reference answer:** Supported JD Edwards versions  * EnterpriseOne Tools 8.97, 8.98 ( JD Edwards Adapter Inbound, Outbound operations) 
 * EnterpriseOne Tools 9.1 ( JD Edwards Adapter from Version 7.5.0.2 onwards) 
 * EnterpriseOne Tools 9.1.4 ( JD Edwards Adapter from Version 7.5.0.5_IF06 onwards)

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg24017854.txt, Overview)
[Context: IBM WebSphere Adapter for JD Edwards EnterpriseOne Fix Pack version 6.0.2.3 - United States > Overview]
# IBM WebSphere Adapter for JD Edwards EnterpriseOne Fix Pack version 6.0.2.3 - United States

JD Edwards EnterpriseOne Adapter Fixpack; 6.0.2.3; WebSphere JD Edwards; JDE; EnterpriseOne DOWNLOADABLE FILES

---

[S2] (swg27021012.txt, Abstract)
[Context: IBM WebSphere Adapter for JD Edwards, Version 7.5 system requirements - United States]
ABSTRACT
 This techdoc lists the system requirements for IBM WebSphere Adapter for JD Edwards, version 7.5. 

CONTENT
The information provided here describes the minimum product levels you need installed before opening a problem report with the WebSphere Adapters support team. Because other products frequently ship fixes, updates, and new releases, it is not possible to test every configuration. In general, you can install and run updates to supported products if those updates are compatible with later versions. This statement does not apply to enterprise information system (EIS) product versions and their dependencies. Specific cases where this statement is not applicable are indicated where relevant. 

Supported JD Edwards versions  * EnterpriseOne Tools 8.97, 8.98 ( JD Edwards Adapter Inbound, Outbound operations) 
 * EnterpriseOne Tools 9.1 ( JD Edwards Adapter from Version 7.5.0.2 onwards) 
 * EnterpriseOne Tools 9.1.4 ( JD Edwards Adapter from Version 7.5.0.5_IF06 onwards)

Note : For v9.1.4,the JDE user login password and security password should be same. Otherwise, there may be a chance of hitting the login issues while using the real time events and XML list query

Note: The adapter is compatible with any version of JD Edwards EnterpriseOne that works with the supported versions of EnterpriseOne Tools.
EnterpriseOne Tools 8.9 SP1, 8.9 SP2, 8.93, 8.94, 8.95, 8.96 are supported only for application design, development, and testing; there is no support for production use. Those versions are deprecated because Oracle does not support them. Supported databases All databases supported by the products listed in the Software requirements section.  

HARDWARE / SOFTWARE REQUIREMENTS
TAB NAVIGATION
 *  AIX - selected tab, 
 *  HP 
 *  IBM i 
 *  Linux 
 *  Solaris 
 *  Windows 

TAB NAVIGATION
 *  AIX

---

[S3] (swg27021012.txt, Overview)
[Context: IBM WebSphere Adapter for JD Edwards, Version 7.5 system requirements - United States > Overview]
# IBM WebSphere Adapter for JD Edwards, Version 7.5 system requirements - United States

DSRDoc; DetailedSystemRequirementsDocument PRODUCT DOCUMENTATION

---

[S4] (swg24013710.txt, Overview)
[Context: IBM Adapter for JD Edwards OneWorld, V2.0.4 Fix Pack - United States > Overview]
# IBM Adapter for JD Edwards OneWorld, V2.0.4 Fix Pack - United States

DOWNLOADABLE FILES

---

[S5] (swg27016754.txt, Overview)
[Context: IBM WebSphere Adapter for JD Edwards EnterpriseOne, V7.0: software requirements - United States > Overview]
# IBM WebSphere Adapter for JD Edwards EnterpriseOne, V7.0: software requirements - United States

PRODUCT DOCUMENTATION

---

[S6] (swg24017854.txt, Abstract)
[Context: IBM WebSphere Adapter for JD Edwards EnterpriseOne Fix Pack version 6.0.2.3 - United States]
ABSTRACT
 WebSphere Adapter for JD Edwards EnterpriseOne version 6.0.2 has been updated. 

DOWNLOAD DESCRIPTION
WebSphere Adapter for JD Edwards EnterpriseOne fix pack version 6.0.2.3 includes the following enhancement and fix.

Enhancement


Internal tracking number 95090: The adapter has been changed to allow a business function to be called multiple times within a JDE transaction. For example, a business function container business object can be created to call three business functions, BeginDoc, EditLine and EndDoc, as a JDE transaction. The adapter now allows for the EditLine business function to be called multiple times. Previously, the adapter allowed each business function to be called only once. 

Fix 

Internal tracking number 88458/APAR JR26315: The adapter only accepted dates in the format "MM/DD/YYYY" for business function business objects and generated a JDEInvalidValueException exception for any other date format. The adapter has been changed to accept only the "YYYY-MM-DD" date format to match what is used for XML List business objects, which is also the common SDO date format.

---

[S7] (swg27024836.txt, Abstract)
[Context: IBM Detailed System Requirements: IBM InfoSphere Optim Data Growth and Application Retirement solutions for JD Edwards 9.1 - United States]
ABSTRACT
 This techdoc summarizes the hardware, platforms, and software supported by the IBM® InfoSphere® Optim™ Data Growth and Application Retirement solutions for JD Edwards v9.1. 

CONTENT


SUPPORTED VERSIONS OF JD EDWARDS ENTERPRISEONE
The solutions for JD Edwards support the following JD Edwards EnterpriseOne versions:

 * JD Edwards EnterpriseOne Xe and ERP 8.0
 * JD Edwards EnterpriseOne 8.10, 8.11, 8.12, 9.0, and 9.1

Version 9.1 of the Optim solutions for JD Edwards are tested and distributed with the IBM InfoSphere Optim Solution v9.1. Detailed hardware and software requirements for the Optim Solution are at: http://www.ibm.com/support/docview.wss?uid=swg27036209 [http://www.ibm.com/support/docview.wss?uid=swg27024294].

Note: Hardware and software requirements for the Optim Solution may list database management systems and character sets that the JD Edwards application does not support. Therefore, only a subset of the Optim information applies to the solutions for JD Edwards EnterpriseOne.

SETUP CONSIDERATIONS FOR ARCHIVING ENTERPRISEONE XE AND 8.0 DATA ON ISERIES
If you are use EnterpriseOne Xe or ERP 8.0, the following steps are required to set up the Optim solution for archiving of JD Edwards EnterpriseOne data on System i:

---

[S8] (swg27041747.txt, Abstract)
[Context: IBM Detailed System Requirements: IBM InfoSphere Optim Data Growth and Application Retirement solutions and Starter Edition for JD Edwards v11.3 - United States]
ABSTRACT
 This document summarizes the hardware, platforms, and software supported by the IBM® InfoSphere® Optim™ Data Growth and Application Retirement solutions for JD Edwards v11.3, and the Starter Edition for JD Edwards Applications. 

CONTENT


SUPPORTED VERSIONS OF JD EDWARDS ENTERPRISEONE
The solutions for JD Edwards support the following JD Edwards EnterpriseOne versions:

 * JD Edwards EnterpriseOne Xe and ERP 8.0
 * JD Edwards EnterpriseOne 8.10, 8.11, 8.12, 9.0, and 9.1

In addition to the JD Edwards software listed here, version 11.3 is tested and distributed with the IBM InfoSphere Optim Data Growth Solution v11.3. Detailed hardware and software requirements for the data growth solution are at http://www.ibm.com/support/docview.wss?uid=swg27041700 [http://www.ibm.com/support/docview.wss?uid=swg27041700] [http://www.ibm.com/support/docview.wss?uid=swg27024294] [http://www.ibm.com/support/docview.wss?uid=swg27041700].

SETUP CONSIDERATIONS FOR ARCHIVING ENTERPRISEONE XE, 8.0, 9.0, AND 9.1 DATA ON ISERIES
If you are using EnterpriseOne Xe or ERP 8.0, 9.0, or 9.1, you must do the following to set up the data growth solution to archive JD Edwards EnterpriseOne data on System i:
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg27021012.txt, Abstract)
[Context: IBM WebSphere Adapter for JD Edwards, Version 7.5 system requirements - United States]
ABSTRACT
 This techdoc lists the system requirements for IBM WebSphere Adapter for JD Edwards, version 7.5. 

CONTENT
The information provided here describes the minimum product levels you need installed before opening a problem report with the WebSphere Adapters support team. Because other products frequently ship fixes, updates, and new releases, it is not possible to test every configuration. In general, you can install and run updates to supported products if those updates are compatible with later versions. This statement does not apply to enterprise information system (EIS) product versions and their dependencies. Specific cases where this statement is not applicable are indicated where relevant. 

Supported JD Edwards versions  * EnterpriseOne Tools 8.97, 8.98 ( JD Edwards Adapter Inbound, Outbound operations) 
 * EnterpriseOne Tools 9.1 ( JD Edwards Adapter from Version 7.5.0.2 onwards) 
 * EnterpriseOne Tools 9.1.4 ( JD Edwards Adapter from Version 7.5.0.5_IF06 onwards)

Note : For v9.1.4,the JDE user login password and security password should be same. Otherwise, there may be a chance of hitting the login issues while using the real time events and XML list query

Note: The adapter is compatible with any version of JD Edwards EnterpriseOne that works with the supported versions of EnterpriseOne Tools.
EnterpriseOne Tools 8.9 SP1, 8.9 SP2, 8.93, 8.94, 8.95, 8.96 are supported only for application design, development, and testing; there is no support for production use. Those versions are deprecated because Oracle does not support them. Supported databases All databases supported by the products listed in the Software requirements section.  

HARDWARE / SOFTWARE REQUIREMENTS
TAB NAVIGATION
 *  AIX - selected tab, 
 *  HP 
 *  IBM i 
 *  Linux 
 *  Solaris 
 *  Windows 

TAB NAVIGATION
 *  AIX

---

[S2] (swg24017854.txt, Prerequisites)
[Context: IBM WebSphere Adapter for JD Edwards EnterpriseOne Fix Pack version 6.0.2.3 - United States]
For more setup information, follow the detailed instructions in the Adapter for JD Edwards EnterpriseOne ReadMe.htm file within the fix pack.

DOWNLOAD PACKAGE





Download RELEASE DATE LANGUAGE SIZE(Bytes) Download Options 
What is DD? [http://www6.software.ibm.com/dldirector/doc/DDfaq_en.html] Adapter for JDE 6.0.2.3 Windows 12/14/2007 English 101370317 FTP [ftp://public.dhe.ibm.com/software/ts/cw/adapters/WSAdapterForJDE/websphereadapterforjde_6.0.2.3_WIN.zip] DD Adapter for JDE 6.0.2.3 Linux 12/14/2007 English 106103148 FTP [ftp://public.dhe.ibm.com/software/ts/cw/adapters/WSAdapterForJDE/websphereadapterforjde_6.0.2.3_LINUX.zip] DD 
 [/support/docview.wss?uid=swg24017854&aid=1]Problems (APARS) fixed [/support/docview.wss?uid=swg24017854&aid=2]Problems (APARS) fixed
JR26315

---

[S3] (swg27024900.txt, Abstract)
[Context: IBM Detailed System Requirements: v9.1 of the IBM InfoSphere Optim Test Data Management Solution for JD Edwards EnterpriseOne and the Starter Edition for JD Edwards Applications - United States]
ABSTRACT
 This document summarizes the hardware, platforms, and software supported by v9.1 of the IBM® Infosphere® Optim™ Test Data Management Solution for JD Edwards EnterpriseOne, and the Test Data Management Solution Starter Edition for JD Edwards Applications. 

CONTENT


The Test Data Management solutions for JD Edwards EnterpriseOne support JD Edwards EnterpriseOne version 8.10 out-of-the-box. Support for other EnterpriseOne versions may be available through a Professional Services agreement with IBM.

Version 9.1 of the Test Data Management solutions for JD Edwards are tested and distributed with the Optim Test Data Management Solution v9.1. Detailed hardware and software requirements are at: http://www.ibm.com/support/docview.wss?uid=swg27036209 [http://www.ibm.com/support/docview.wss?uid=swg27024294].

Note: Hardware and software requirements for the Optim Test Data Management Solution may list database management systems and character sets that the JD Edwards application does not support. Therefore, only a subset of the Optim information applies to the solutions for JD Edwards EnterpriseOne.

]

---

[S4] (swg27016754.txt, Abstract)
[Context: IBM WebSphere Adapter for JD Edwards EnterpriseOne, V7.0: software requirements - United States]
ABSTRACT
 This techdoc lists the software requirements for IBM WebSphere Adapter for JD Edwards EnterpriseOne, version 7.0. 

CONTENT
The information provided here describes the minimum product levels you need installed before opening a problem report with the WebSphere Adapters support team. Because other products frequently ship fixes, updates, and new releases, it is not possible to test every configuration. In general, you can install and run updates to supported products if those updates are compatible with later versions. This statement does not apply to enterprise information system (EIS) product versions and their dependencies. Specific cases where this statement is not applicable are indicated where relevant.





Supported JD Edwards versions [/support/docview.wss?uid=swg27016754&amp;aid=1]  * EnterpriseOne Tools 8.97,8.98


Note: The adapter is compatible with any version of JD Edwards EnterpriseOne that works with the supported versions of EnterpriseOne Tools.
EnterpriseOne Tools 8.9 SP1, 8.9 SP2, 8.93, 8.94, 8.95, 8.96 are supported only for application design, development, and testing; there is no support for production use.Those versions are deprecated because Oracle does not support them. Supported operating systems [/support/docview.wss?uid=swg27016754&amp;aid=1] AIX on POWER  * IBM AIX 5L 5.2 (ML 5200-07) 
 * IBM AIX 5.3 TL7 
 * IBM AIX 6.1 TL1 AIX product site [http://www-03.ibm.com/systems/p/os/aix/index.html]
   
   


HP-UX on PA-RISC  * HP-UX 11i v2 
 * HP-UX 11i v3* HP-UX 11i product site [http://welcome.hp.com/country/us/en/prodserv/software_os.html]

---

[S5] (swg24013710.txt, Prerequisites)
[Context: IBM Adapter for JD Edwards OneWorld, V2.0.4 Fix Pack - United States]
PREREQUISITES
Version 2.0.0 of JD Edwards OneWorld must be installed.

INSTALLATION INSTRUCTIONS
Follow the instructions in the README.htm file of the download.

To install the Fix Pack:
1. Download the file below for the respective platform. (Note that the UNIX installer below holds installers for AIX, HP-UX, Solaris and Linux platforms.) 
2. Unzip the archive to a temporary location.
3. Execute the appropriate setup file for the platform. 
4.(Optional) for CR85852, check out all these business functions from the JDE tool, and copy these c function into {DVEnv} /source/ folder. Check them in, build and deploy them to enterprise server. {DVEnv} refer to JDE development environment installation path.

For more explicit instructions, follow the instructions in the Adapter for JD Edwards OneWorld User Guide.

DOWNLOAD PACKAGE





Download RELEASE DATE LANGUAGE SIZE(Bytes) Download Options WBIA for JD Edwards Unix 10/6/2006 English 410808812 FTP [ftp://public.dhe.ibm.com/software/ts/cw/adapters/AdapterForOneWorld/UNIX/AdapterForJDE_2.0.4_UNIX.tar] WBIA for JD Edwards Windows 10/6/2006 English 117263543 FTP [ ftp://public.dhe.ibm.com/software/ts/cw/adapters/AdapterForOneWorld/WIN/AdapterForJDE_2.0.4_WIN.exe] 
PRODUCT ALIAS/SYNONYM
 WBIA 

 [/support/docview.wss?uid=swg24013710&aid=1]Problems (APARS) fixed [/support/docview.wss?uid=swg24013710&aid=2]Problems (APARS) fixed
JR23529

---

[S6] (swg27024836.txt, Abstract)
[Context: IBM Detailed System Requirements: IBM InfoSphere Optim Data Growth and Application Retirement solutions for JD Edwards 9.1 - United States]
ABSTRACT
 This techdoc summarizes the hardware, platforms, and software supported by the IBM® InfoSphere® Optim™ Data Growth and Application Retirement solutions for JD Edwards v9.1. 

CONTENT


SUPPORTED VERSIONS OF JD EDWARDS ENTERPRISEONE
The solutions for JD Edwards support the following JD Edwards EnterpriseOne versions:

 * JD Edwards EnterpriseOne Xe and ERP 8.0
 * JD Edwards EnterpriseOne 8.10, 8.11, 8.12, 9.0, and 9.1

Version 9.1 of the Optim solutions for JD Edwards are tested and distributed with the IBM InfoSphere Optim Solution v9.1. Detailed hardware and software requirements for the Optim Solution are at: http://www.ibm.com/support/docview.wss?uid=swg27036209 [http://www.ibm.com/support/docview.wss?uid=swg27024294].

Note: Hardware and software requirements for the Optim Solution may list database management systems and character sets that the JD Edwards application does not support. Therefore, only a subset of the Optim information applies to the solutions for JD Edwards EnterpriseOne.

SETUP CONSIDERATIONS FOR ARCHIVING ENTERPRISEONE XE AND 8.0 DATA ON ISERIES
If you are use EnterpriseOne Xe or ERP 8.0, the following steps are required to set up the Optim solution for archiving of JD Edwards EnterpriseOne data on System i:

---

[S7] (swg21405567.txt, Resolving The Problem)
[Context: IBM Detailed System Requirements (DSR) for IBM WebSphere Adapter, version 7.0 - United States]
Adapter for JD Edwards EnterpriseOne, Version 7.0 [http://www-01.ibm.com/support/docview.wss?rs=695&uid=swg27016754] [/support/docview.wss?uid=swg21405567&amp;aid=8] Adapter for JDBC, Version 7.0 [http://www-01.ibm.com/support/docview.wss?rs=695&uid=swg27016752] [/support/docview.wss?uid=swg21405567&amp;aid=9] Adapter for Oracle E-Business Suite, Version 7.0 [http://www-01.ibm.com/support/docview.wss?rs=695&uid=swg27016748] [/support/docview.wss?uid=swg21405567&amp;aid=10] Adapter for PeopleSoft Enterprise, Version 7.0 [http://www-01.ibm.com/support/docview.wss?rs=695&uid=swg27016753] [/support/docview.wss?uid=swg21405567&amp;aid=11] Adapter for SAP Software, Version 7.0 [http://www-01.ibm.com/support/docview.wss?rs=695&uid=swg27016759] [/support/docview.wss?uid=swg21405567&amp;aid=12] Adapter for Siebel Business Applications, Version 7.0

---

[S8] (swg24032834.txt, Prerequisites)
[Context: IBM Optim TDM Solution for JD Edwards Applications v9.1 - United States]
[http://www.ibm.com/i/c.gif] Download for the Optim TDM Solution for JD Edwards EnterpriseOne

Download Description CI965EN.zip 

Download for Optim TDM Solution for JD Edwards Applications v9.1 

TECHNICAL SUPPORT
 http://www.ibm.com/software/data/data-management/optim/support/ [http://www.ibm.com/software/data/data-management/optim/support/]
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_05 — techqa_rag_eval_v1.1 / DEV_Q290

**Question:** Is using a monitored JBoss server with ITCAM supported in a Windows Service?

Is using a monitored JBoss server with ITCAM supported in a Windows Service? 

**Reference answer:** The JBoss service is not available to run as a Windows service when configured with the ITCAM for J2EE agent/DC because this involves changes to the JBoss native connector files and this is currently not supported.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21967756.txt, Question)
[Context: IBM Is using a monitored JBoss Application Server with ITCAM for J2EE supported in a Windows service? - United States]
QUESTION
 Is using a monitored JBoss Application Server with ITCAM for J2EE supported in a Windows service?

---

[S2] (swg21967756.txt, Overview)
[Context: IBM Is using a monitored JBoss Application Server with ITCAM for J2EE supported in a Windows service? - United States > Overview]
# IBM Is using a monitored JBoss Application Server with ITCAM for J2EE supported in a Windows service? - United States

J2EE JBoss server Windows service LA2 fix TECHNOTE (FAQ)

THIS DOCUMENT APPLIES ONLY TO THE FOLLOWING LANGUAGE VERSION(S):
 US English

---

[S3] (swg21967756.txt, Answer)
[Context: IBM Is using a monitored JBoss Application Server with ITCAM for J2EE supported in a Windows service? - United States]
ANSWER
When you configure the JBoss Application Service to run as a Windows service, you will download the JBoss native connectors [http://jbossweb.jboss.org/downloads/jboss-native-2-0-10] and modify the service.bat file. 

The JBoss service is not available to run as a Windows service when configured with the ITCAM for J2EE agent/DC because this involves changes to the JBoss native connector files and this is currently not supported. Additionally, there's no option to specify the Service name when configuring the JBoss server during the configuration steps. 

If you are using JBoss AS 7.1 or JBoss EAP 6.1.0 or 6.2.0 or 6.3.0, then you will need the to use the latest patch first, [https://developer.ibm.com/answers/questions/208313/how-do-i-download-the-new-itcam-for-j2ee-711-la-if.html]then run the standalone.bat (or domain.bat) program from the command-line after successful configuration. 

Note: If you have a Tomcat server, then you will be able to use that server in a Service, the technote is here. [http://www.ibm.com/support/docview.wss?uid=swg21961542]

 

PRODUCT ALIAS/SYNONYM
 ITCAM for J2EE

---

[S4] (swg21966304.txt, Question)
[Context: IBM Monitoring JBOSS AS 6 - United States]
QUESTION
 Is there a way to use ITCAM for J2EE to monitor JBOSS AS 6?

---

[S5] (swg21966304.txt, Answer)
[Context: IBM Monitoring JBOSS AS 6 - United States]
ANSWER
JBOSS AS 6 (not to be confused with JBOSS EAP 6.x family) is not supported by the native data collector (DC) provided by ITCAM for J2EE. You will not be able to successfully configure a JBOSS DC. 

However, you can consider an alternative option in order to get some basic monitoring for JBOSS: Configure DC by selecting J2SE data collector instead of JBOSS. 

In addition, after the standard configuration has been successfully completed, the following manual changes are needed: 

1) For the JMX infrastracture to initialize correctly, please add two JVM options to your JBOSS startup script: 

-Djboss.platform.mbeanserver
-Djavax.management.builder.initial=org.jboss.system.server.jmx.MBeanServerBuilderImpl 

2) For the logging subsystem to initialize as well, please add two more JVM options: 

-Djava.util.logging.manager=org.jboss.logmanager.LogManager
-Dorg.jboss.logging.Logger.pluginClass=org.jboss.logging.logmanager.LoggerPluginImpl 

and make sure to have the "jboss-logmanager.jar" in the JBOSS_CLASSPATH 

3) Finally, always for the logging subsystem, you need to add jboss.boot.server.log.dir property to JAVA_OPTS in run.conf file (the very end of the file). 

 

Here is an example of J2SE ITCAM section (startup script) for a JBOSS6 running on Linux (in bold the additions):

---

[S6] (swg21688744.txt, Answer)
[Context: IBM How to instrument a custom Java application with ITCAM? - United States]
ANSWER
If you are using a Custom java app that doesn't use one of the standard supported J2EE servers like WebSphere, WebLogic, Tomcat, JBoss, etc.. and you want to monitor this custom java application/server, then follow these steps to monitor it. 

1. First find the main class being used in your application. In this example, am using the ThreadExample.jar. If I do jar -xvf ThreadExample.jar, this will extract out the directory and the MANIFEST.MF file. See screenshots here.
[/support/docview.wss?uid=swg21688744&aid=1] [/support/docview.wss?uid=swg21688744&aid=1]
[/support/docview.wss?uid=swg21688744&aid=2] [/support/docview.wss?uid=swg21688744&aid=2]

2. Now look at the MANIFEST.mf file under the META-INF directory. You will see the Main Class being used here:

[/support/docview.wss?uid=swg21688744&aid=3] [/support/docview.wss?uid=swg21688744&aid=3]

3. Now run the ITCAM configuration GUI and you will use the main class specified in the GUI. You will also specify the startup script being used to start the application/server. (Note: If you do not use a startup script, then you will have to modify the original startup script to use the JAVA_OPTS variable as shown in the example here..)

---

[S7] (swg21385138.txt, Overview)
[Context: IBM ITCAM for JBOSS DC uses Web Service listening port at startup - United States > Overview]
# IBM ITCAM for JBOSS DC uses Web Service listening port at startup - United States

ITCAMfJ2EE; JBOSS; Data Collector; firewall; CAMJ2ALL; CAMJ2JBDC TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 During the ITCAM for J2EE for JBOSS Data Collector startup, the Managing Server tries to connect to a port outside the 8200-8399 default range (typically to port 8083). Is this expected?

---

[S8] (swg21968173.txt, Resolving The Problem)
[Context: IBM ITCAM J2EE 7.1.1 JBOSS data collector(DC) to ITCAM Managing Server(MS) connection lost - United States]
RESOLVING THE PROBLEM
There are two ways to resolved this problem.

1. Make sure the jboss-service.xml has the following set,

<mbean code="org.jboss.util.property.jmx.SystemPropertyClassValue" name="jboss.rmi:type=RMIClassLoader">
<attribute name="Property">java.rmi.server.RMIClassLoaderSpi</attribute>
<attribute name="ClassName">com.ibm.tivoli.itcam.jboss.sdc.ItcamJBossRMIClassLoader</attribute>
</mbean>

2. Add the following java property to the JBOSS startup script(run.sh),

-Djava.rmi.server.RMIClassLoaderSpi=com.ibm.tivoli.itcam.jboss.sdc.ItcamJBossRMIClassLoader

After making either of the changes above, restart the JBOSS server/JVM.


 

PRODUCT ALIAS/SYNONYM
 ITCAM J2EE JBOSS 711
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21967756.txt, Question)
[Context: IBM Is using a monitored JBoss Application Server with ITCAM for J2EE supported in a Windows service? - United States]
QUESTION
 Is using a monitored JBoss Application Server with ITCAM for J2EE supported in a Windows service?

---

[S2] (swg21967756.txt, Overview)
[Context: IBM Is using a monitored JBoss Application Server with ITCAM for J2EE supported in a Windows service? - United States > Overview]
# IBM Is using a monitored JBoss Application Server with ITCAM for J2EE supported in a Windows service? - United States

J2EE JBoss server Windows service LA2 fix TECHNOTE (FAQ)

THIS DOCUMENT APPLIES ONLY TO THE FOLLOWING LANGUAGE VERSION(S):
 US English

---

[S3] (swg21423874.txt, Cause)
[Context: IBM ITCAM for J2EE JBOSS V5 DC Configuration. - United States]
CAUSE
The problem was that the DC configuration tool tries to connect to the JBoss server's JNP service on port 1099, using the real hostname. This worked fine with JBoss 4. In JBoss 5, JBoss changed how they bind the JNP port. They now bind it ONLY to locahost, not the real hostname or IP.

---

[S4] (swg21623478.txt, Environment)
[Context: IBM How to run Jboss 6 as a Windows Service for C&DS 5.0? - United States]
ENVIRONMENT
Windows 2003/2008 R2

---

[S5] (swg21423874.txt, Resolving The Problem)
[Context: IBM ITCAM for J2EE JBOSS V5 DC Configuration. - United States]
RESOLVING THE PROBLEM
The problem was that the DC configuration tool tries to connect to the JBoss server's JNP service on port 1099, using the real hostname. This worked fine with JBoss 4. In JBoss 5, JBoss changed how to bind the JNP port. It now binds ONLY to locahost, not the real hostname or IP. Thus when re-running the config and specified localhost port 1099, it worked. 

 

PRODUCT ALIAS/SYNONYM
 ITCAMforJ2EE

---

[S6] (swg21961542.txt, Overview)
[Context: IBM Configuring the Tomcat Data Collector to run as a Windows service - United States > Overview]
# IBM Configuring the Tomcat Data Collector to run as a Windows service - United States

ITCAM; J2EE; Tomcat; Windows; Service; CAMJ2ALL; CAMJ2INST; CAMJ2TCDC TECHNOTE (FAQ)

---

[S7] (swg21961542.txt, Question)
[Context: IBM Configuring the Tomcat Data Collector to run as a Windows service - United States]
QUESTION
 What is the correct procedure to configure the ITCAM for J2EE Data Collector for Tomcat to run as a Windows service?

---

[S8] (swg27036340.txt, Specify the exact Java VM executable to use.)
[Context: IBM Using JBoss EAP 6.0 with IBM SPSS Collaboration and Deployment Services Repository - United States]
# Specify the exact Java VM executable to use.
   #
   JAVA="/usr/jdk1.6.0_23/bin/sparcv9/java"
   
   


RESTRICTIONS AND LIMITATIONS  * SPSS Collaboration and Deployment Services Repository 5.0.0.1 only support standalone JBoss servers. JBoss domains are not supported. 
 * There is no support for using the IBM SPSS Collaboration and Deployment Services Scoring Server functionality with JBoss EAP 6.0. IBM SPSS Collaboration and Deployment Services Repository running on JBoss EAP 6.0 will not communicate with a remotely-deployed Scoring Server and Scoring Server deployment on JBoss EAP 6.0 is not supported. 
 * SPSS Statistics 21 adapter cannot be used with Collaboration and Deployment Services Repository running on JBoss EAP 6.0 application server. 
 * Only SPSS Modeler 15.0.0.1 adapter or above can be used with Collaboration and Deployment Services Repository running on JBoss EAP 6.0 application server.
   


INSTALLING SPSS COLLABORATION AND DEPLOYMENT SERVICES REPOSITORY 5.0.0.1 WITH JBOSS EAP 6.0  1. Perform a regular installation of SPSS Collaboration and Deployment Services Repository 5.0 using IBM Installation Manager, but do not run the configuration utility. 
 2. Apply the 5.0.0.1 fix pack as described in the installation instructions in the Download Document [http://www.ibm.com/support/docview.wss?uid=swg24033614], but do not run the patch command. 
 3. Run the configuration utility (configTool or cliConfigTool) in <repository home>/bin , specifying JBoss EAP 6.0 as the application server. For more information, see the repository installation and configuration guide.

STARTING THE REPOSITORY
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_06 — watsonx_docs_qa_v1.1 / train_19

**Question:** What are the different types of classification algorithms that can be used to train a custom classification model?

**Reference answer:** There are three different families of classification algorithms that can be used to train a custom classification model: classic machine learning using SVM (Support Vector Machines), deep learning using CNN (Convolutional Neural Networks), and a transformer-based algorithm using a pre-trained transformer model.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

````text
<untrusted_source_excerpts>
[S1] (9E2277EC0ED75EC2871C8BCCB4B9AF3F78350C9B, Classifying text with a custom classification model)
# Classifying text with a custom classification model

You can train your own models for text classification using strong classification algorithms from three different families:

- Classic machine learning using SVM (Support Vector Machines)
- Deep learning using CNN (Convolutional Neural Networks)
- A transformer-based algorithm using a pre-trained transformer model: Runtime 23.1: Slate IBM Foundation model Runtime 22.x: Google BERT Multilingual model

The Watson Natural Language Processing library also offers an easy to use Ensemble classifier that combines different classification algorithms and majority voting.

The algorithms support multi-label and multi-class tasks and special cases, like if the document belongs to one class only (single-label task), or binary classification tasks.

Note:

Training classification models is CPU and memory intensive. Depending on the size of your training data, the environment might not be large enough to complete the training. If you run into issues with the notebook kernel during training, create a custom notebook environment with a larger amount of CPU and memory, and use that to run your notebook. Especially for transformer-based algorithms, you should use a GPU-based environment, if it is available to you. See

Creating your own environment template

.

Topic sections:

- Input data format for training
- Input data requirements
- Stopwords
- Training SVM algorithms
- Training the CNN algorithm
- Training the transformer algorithm by using the Slate IBM Foundation model
- Training a custom transformer model by using a model provided by Hugging Face
- Training the multilingual BERT algorithm
- Training an ensemble model
- Training best practices
- Applying the model on new data
- Choosing the right algorithm for your use case

---

[S2] (EBB83F528AC02840EFE18510ED95979D2CDA5641, Algorithms used for classification models)
[Context: AutoAI implementation details > Automatic model selection]
### Algorithms used for classification models

These algorithms are the default algorithms that are used for model selection for classification problems.

Table: Table 1: Default algorithms for classification
| Algorithm | Description |
| --- | --- |
| Decision Tree Classifier | Maps observations about an item (represented in branches) to conclusions about the item's target value (represented in leaves). Supports both binary and multiclass labels, and both continuous and categorical features. |
| Extra Trees Classifier | An averaging algorithm based on randomized decision trees. |
| Gradient Boosted Tree Classifier | Produces a classification prediction model in the form of an ensemble of decision trees. It supports binary labels and both continuous and categorical features. |
| LGBM Classifier | Gradient boosting framework that uses leaf-wise (horizontal) tree-based learning algorithm. |
| Logistic Regression | Analyzes a data set where one or more independent variables that determine one of two outcomes. Only binary logistic regression is supported |
| Random Forest Classifier | Constructs multiple decision trees to produce the label that is a mode of each decision tree. It supports both binary and multiclass labels, and both continuous and categorical features. |
| SnapDecisionTreeClassifier | This algorithm provides a decision tree classifier by using the IBM Snap ML library. |
| SnapLogisticRegression | This algorithm provides regularized logistic regression by using the IBM Snap ML solver. |
| SnapRandomForestClassifier | This algorithm provides a random forest classifier by using the IBM Snap ML library. |
| SnapSVMClassifier | This algorithm provides a regularized support vector machine by using the IBM Snap ML solver. |
| XGBoost Classifier | Accurate sure procedure that can be used for classification problems. XGBoost models are used in various areas, including web search ranking and ecology. |
| SnapBoostingMachineClassifier | Boosting machine for binary and multi-class classification tasks that mix binary decision trees with linear models with random fourier features. |

---

[S3] (9E2277EC0ED75EC2871C8BCCB4B9AF3F78350C9B, Training SVM algorithms)
[Context: Classifying text with a custom classification model]
## Training SVM algorithms

SVM is a support vector machine classifier that can be trained using predictions on any kind of input provided by the embedding or vectorization blocks as feature vectors, for example, by USE (Universal Sentence Encoder) embeddings and TF-IDF vectorizers. It supports multi-class and multi-label text classification and produces confidence scores via Platt Scaling.

For all options that are available for configuring SVM training, enter:

```
help
(watson_nlp.blocks.classification.svm.SVM.train)

---

[S4] (69EAABE17802ED870302F2D2789B3B476DFDD11F, Prediction settings)
[Context: Configuring a classification or regression experiment]
## Prediction settings

Most of the prediction settings are on the main General page. Review or update the following settings.

| Setting | Description |
| --- | --- |
| Prediction type | You can change or override the prediction type. For example, if AutoAI only detects two data classes and configures a binary classification experiment but you know that there are three data classes, you can change the type to multiclass . |
| Positive class | For binary classification experiments optimized for Precision , Average Precision , Recall , or F1 , a positive class is required. Confirm that the Positive Class is correct or the experiment might generate inaccurate results. |
| Optimized metric | Change the metric for optimizing and ranking the model candidate pipelines. |
| Optimized algorithm selection | Choose how AutoAI selects the algorithms to use for generating the model candidate pipelines. You can optimize for the alorithms with the best score, or optimize for the algorithms with the highest score in the shortest run time. |
| Algorithms to include | Select which of the available algorithms to evaluate when the experiment is run. The list of algorithms are based on the selected prediction type. |
| Algorithms to use | AutoAI tests the specified algorithms and use the best performers to create model pipelines. Choose how many of the best algorithms to apply. Each algorithm generates 4-5 pipelines, which means that if you select 3 algorithms to use, your experiment results will include 12 - 15 ranked pipelines. More algorithms increase the runtime for the experiment. |

---

[S5] (1ACF5ED461253F09DB844C2D84C1AE21277BC1E6, Supported Model Types)
[Context: Auto Classifier node (SPSS Modeler) > Auto Classifier node]
## Supported Model Types

Supported model types include Neural Net, C&R Tree, QUEST, CHAID, C5.0, Logistic Regression, Decision List, Bayes Net, Discriminant, Nearest Neighbor, SVM, XGBoost Tree, and XGBoost-AS.

---

[S6] (27091A60BA512E180C699261ECFFDC3A621418A5, Association Rules node)
[Context: Association Rules node (SPSS Modeler)]
At the end of the processing, a table of the best rules is presented. Unlike a decision tree, this set of association rules cannot be used directly to make predictions in the way that a standard model (such as a decision tree or a neural network) can. This is due to the many different possible conclusions for the rules. Another level of transformation is required to transform the association rules into a classification rule set. Hence, the association rules produced by association algorithms are known as unrefined models . Although the user can browse these unrefined models, they cannot be used explicitly as classification models unless the user tells the system to generate a classification model from the unrefined model. This is done from the browser through a Generate menu option.

Two association rule algorithms are supported:

- The Apriori node extracts a set of rules from the data, pulling out the rules with the highest information content. Apriori offers five different methods of selecting rules and uses a sophisticated indexing scheme to process large data sets efficiently. For large problems, Apriori is generally faster to train; it has no arbitrary limit on the number of rules that can be retained, and it can handle rules with up to 32 preconditions. Apriori requires that input and output fields all be categorical but delivers better performance because it is optimized for this type of data.
- The Sequence node discovers association rules in sequential or time-oriented data. A sequence is a list of item sets that tends to occur in a predictable order. For example, a customer who purchases a razor and aftershave lotion may purchase shaving cream the next time he shops. The Sequence node is based on the CARMA association rules algorithm, which uses an efficient two-pass method for finding sequences.

---

[S7] (7BF4B8F1F49406EEC43BE3B7350092F9165B0757, SPSS predictive analytics classification and regression algorithms in notebooks)
# SPSS predictive analytics classification and regression algorithms in notebooks

You can use generalized linear model, linear regression, linear support vector machine, random trees, or CHAID SPSS predictive analytics algorithms in notebooks.

---

[S8] (1ACF5ED461253F09DB844C2D84C1AE21277BC1E6, Auto Classifier node)
[Context: Auto Classifier node (SPSS Modeler)]
# Auto Classifier node

The Auto Classifier node estimates and compares models for either nominal (set) or binary (yes/no) targets, using a number of different methods, enabling you to try out a variety of approaches in a single modeling run. You can select the algorithms to use, and experiment with multiple combinations of options. For example, rather than choose between Radial Basis Function, polynomial, sigmoid, or linear methods for an SVM, you can try them all. The node explores every possible combination of options, ranks each candidate model based on the measure you specify, and saves the best models for use in scoring or further analysis.
</untrusted_source_excerpts>
````

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

````text
<untrusted_source_excerpts>
[S1] (9E2277EC0ED75EC2871C8BCCB4B9AF3F78350C9B, Classifying text with a custom classification model)
# Classifying text with a custom classification model

You can train your own models for text classification using strong classification algorithms from three different families:

- Classic machine learning using SVM (Support Vector Machines)
- Deep learning using CNN (Convolutional Neural Networks)
- A transformer-based algorithm using a pre-trained transformer model: Runtime 23.1: Slate IBM Foundation model Runtime 22.x: Google BERT Multilingual model

The Watson Natural Language Processing library also offers an easy to use Ensemble classifier that combines different classification algorithms and majority voting.

The algorithms support multi-label and multi-class tasks and special cases, like if the document belongs to one class only (single-label task), or binary classification tasks.

Note:

Training classification models is CPU and memory intensive. Depending on the size of your training data, the environment might not be large enough to complete the training. If you run into issues with the notebook kernel during training, create a custom notebook environment with a larger amount of CPU and memory, and use that to run your notebook. Especially for transformer-based algorithms, you should use a GPU-based environment, if it is available to you. See

Creating your own environment template

.

Topic sections:

- Input data format for training
- Input data requirements
- Stopwords
- Training SVM algorithms
- Training the CNN algorithm
- Training the transformer algorithm by using the Slate IBM Foundation model
- Training a custom transformer model by using a model provided by Hugging Face
- Training the multilingual BERT algorithm
- Training an ensemble model
- Training best practices
- Applying the model on new data
- Choosing the right algorithm for your use case

---

[S2] (9E2277EC0ED75EC2871C8BCCB4B9AF3F78350C9B, Training a custom transformer model by using a model provided by Hugging Face)
[Context: Classifying text with a custom classification model]
## Training a custom transformer model by using a model provided by Hugging Face

Note:

This training method is only available in Runtime 23.1.

You can train your custom transformer-based model by using a pretrained model from Hugging Face.

To use a Hugging Face model, specify the model name as the pretrained_model_resource parameter in the train method of watson_nlp.blocks.classification.transformer.Transformer . Go to https://huggingface.co/models to copy the model name.

To get a list of all the options available for configuring a transformer training, type this code:

```
help
(watson_nlp.blocks.classification.transformer.Transformer.train)
```

For information on how to train transformer algorithms, refer to this code example:

```
import
 watson_nlp

from
 watson_nlp.blocks.classification.transformer 
import
 Transformer

from
 watson_core.data_model.streams.resolver 
import
 DataStreamResolver
training_data_file = 
"train_data.json"



# create datastream from training data

data_stream_resolver = DataStreamResolver(target_stream_type=
list
, expected_keys={
'text'
: 
str
, 
'labels'
: 
list
})
train_stream = data_stream_resolver.as_data_stream(training_data_file)


# Specify the name of the Hugging Face model

huggingface_model_name = 
'xml-roberta-base'



# Train model

classification_model = Transformer.train(train_stream, pretrained_model_resource=huggingface_model_name)
```

---

[S3] (9E2277EC0ED75EC2871C8BCCB4B9AF3F78350C9B, Training an ensemble model)
[Context: Classifying text with a custom classification model]
## Training an ensemble model

The Ensemble model is a weighted ensemble of these three algorithms: CNN, SVM with TF-IDF and SVM with USE. It computes the weighted mean of a set of classification predictions using confidence scores. The ensemble model is very easy to use.

---

[S4] (9E2277EC0ED75EC2871C8BCCB4B9AF3F78350C9B, Choosing the right algorithm for your use case)
[Context: Classifying text with a custom classification model]
## Choosing the right algorithm for your use case

You need to choose the model algorithm that best suits your use case.

When choosing between SVM, CNN, and Transformers, consider the following:

- BERT and Transformer-based Slate Choose when high quality is required and higher computing resources are available.
- CNN Choose when decent size data is available Choose if GloVe embedding is available for the required language Choose if you have the option between single label versus multi-label CNN fine tunes embeddings, so it could give better performance for unknown terms or newer domains.
- SVM Choose if an easier and simpler model is required SVM has the fastest training and inference time Choose if your data set size is small

If you select SVM, you need to consider the following when choosing between the various implementations of SVM:

- SVMs train multi-label classifiers.
- The larger the number of classes, the longer the training time.
- TF-IDF: Choose TF-IDF vectorization with SVM if the data set is small, i.e. has a small number of classes, a small number of examples and shorter text size, for example, sentences containing fewer phrases. TF-IDF with SVM can be faster than other algorithms in the classification block. Choose TF-IDF if embeddings for the required language are not available.
- USE: Choose Universal Sentence Encoder (USE) with SVM if the data set has one or more sentences in input text. USE can perform better on data sets where understanding the context of words or sentences is important.

The Ensemble model combines multiple individual (diverse) models together to deliver superior prediction power. Consider the following key data for this model type:

---

[S5] (9E2277EC0ED75EC2871C8BCCB4B9AF3F78350C9B, Training the transformer algorithm by using the IBM Slate model)
[Context: Classifying text with a custom classification model]
## Training the transformer algorithm by using the IBM Slate model

The transformer algorithm using the pretrained Slate IBM Foundation model can be used for multi-class and multi-label text classification on short texts.

The pretrained Slate IBM Foundation model is only available in Runtime 23.1.

For all the options available for configuring Transformer training, enter:

```
help
(watson_nlp.blocks.classification.transformer.Transformer.train)
```

To train Transformer algorithms:

```
import
 watson_nlp

from
 watson_nlp.blocks.classification.transformer 
import
 Transformer

from
 watson_core.data_model.streams.resolver 
import
 DataStreamResolver
training_data_file = 
"train_data.json"



# create datastream from training data

data_stream_resolver = DataStreamResolver(target_stream_type=
list
, expected_keys={
'text'
: 
str
, 
'labels'
: 
list
})
train_stream = data_stream_resolver.as_data_stream(training_data_file)


# Load pre-trained Slate model

pretrained_model_resource = watson_nlp.load(
'pretrained-model_slate.153m.distilled_many_transformer_multilingual_uncased '
)


# Train model

classification_model = Transformer.train(train_stream, pretrained_model_resource)
```

---

[S6] (9E2277EC0ED75EC2871C8BCCB4B9AF3F78350C9B, Training SVM algorithms)
[Context: Classifying text with a custom classification model]
## Training SVM algorithms

SVM is a support vector machine classifier that can be trained using predictions on any kind of input provided by the embedding or vectorization blocks as feature vectors, for example, by USE (Universal Sentence Encoder) embeddings and TF-IDF vectorizers. It supports multi-class and multi-label text classification and produces confidence scores via Platt Scaling.

For all options that are available for configuring SVM training, enter:

```
help
(watson_nlp.blocks.classification.svm.SVM.train)

---

[S7] (97C26F347FD5A13FBC5B24FC567FCF7ADF8CE0C3, Creating your own models)
# Creating your own models

Certain algorithms in Watson Natural Language Processing can be trained with your own data, for example you can create custom models based on your own data for entity extraction, to classify data, to extract sentiments, and to extract target sentiments.

Starting with Runtime 23.1 you can use the new built-in transformer-based IBM foundation model called Slate to create your own models. The Slate model has been trained on a very large data set that was preprocessed to filter hate, bias, and profanity.

To create your own classification, entity extraction model, or sentiment model you can fine-tune the Slate model on your own data. To train the model in reasonable time, it's recommended to use GPU-based environments.

- Detecting entities with a custom dictionary
- Detecting entities with regular expressions
- Detecting entities with a custom transformer model
- Classifying text with a custom classification model
- Extracting sentiment with a custom transformer model
- Extracting targets sentiment with a custom transformer model

---

[S8] (9E2277EC0ED75EC2871C8BCCB4B9AF3F78350C9B, Training best practices)
[Context: Classifying text with a custom classification model]
## Training best practices

There are certain constraints on the quality and quantity of data to ensure that the classifications model training can complete in a reasonable amount of time and also meets various performance criteria. These are listed below. Note that none are hard restrictions. However, the further one deviates from these guidelines, the greater the chance that the model fails to train or the model will not be satisfactory.

- Data quantity The highest number of classes classification model has been tested on is ~1200. The best suited text size for training and testing data for classification is around 3000 code points. However, larger texts can also be processed, but the runtime performance might be slower. Training time will increase based on the number of examples and number of labels. Inference time will increased based on the number of labels.
- Data quality Size of each sample (for example, number of phrases in each training sample) can affect quality. Class separation is important. In other words, classes among the training (and test) data should be semantically distinguishable from each another in order to avoid misclassifications. Since the classifier algorithms in Watson Natural Language Processing rely on word embeddings, training classes that contain text examples with too much semantic overlap may make high-quality classification computationally intractable. While more sophisticated heuristics may exist for assessing the semantic similarity between classes, you should start with a simple "eye test" of a few examples from each class to discern whether or not they seem adequately separated. It is recommended to use balanced data for training. Ideally there should be roughly equal numbers of examples from each class in the training data, otherwise the classifiers may be biased towards classes with larger representation in the training data. It is best to avoid circumstances where some classes in the training data are highly under-represented as compared to other classes.

Limitations and caveats:
</untrusted_source_excerpts>
````

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_07 — techqa_rag_eval_v1.1 / TRAIN_Q019

**Question:** i cannot enter SPSS statistics trial program



I've downloaded the 14-days trial of SPSS subscription for 32bit, windows. After opening the program I'm asked to login and after entering my username and password a blank page comes up. And there is no way to proceed from here. I already saw previous answers about SPSS trial Login error, and there is a link(https://ibm.box.com/s/huaafbjzabkyblh47n7g4l0o4gxp4zdy) to download the zip file of 'jxbrowser'. But i cannot enter the link, and the webpage says "probably the address was changed or deleted."

i'm using Windows 7(32bit), and just want to know how can i resolve it.


**Reference answer:** The most likely cause of this issue is installation of the 32bit IBM SPSS Statistics Subscription software on a 64bit machine. To fix the issue, please uninstall the 32bit and download and install the 64bit application from your Products & Services window on IBM.com. If you find that this does not resolve your issue, you have a new issue. Please open a Service Request using the Client Support Portal: http://ibm.biz/IBMClientSuccessPortal

**Benchmark unanswerable:** False

### Context A (7 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg22001418.txt, Answer)
[Context: IBM FAQ for IBM SPSS Statistics Subscription - United States]
ANSWER
Q. How to I cancel the auto-renewal of my IBM SPSS Statistics Subscription? 
A. Auto-renewal will be available a few days after your subscription starts. Please check back after a few days to change your subscription level. Changes to auto-renewal will take affect at the end of the month long subscription period. 

Q. I have installed the Subscription and when I attempt to login all I get is a big white screen. How do I get my subscription started?
A. The most likely cause of this issue is installation of the 32bit IBM SPSS Statistics Subscription software on a 64bit machine. To fix the issue, please uninstall the 32bit and download and install the 64bit application from your Products & Services window on IBM.com. If you find that this does not resolve your issue, you have a new issue. Please open a Service Request using the Client Support Portal: http://ibm.biz/IBMClientSuccessPortal [http://ibm.biz/IBMClientSuccessPortal].

---

[S2] (swg21479636.txt, Resolving The Problem)
[Context: IBM Error: The Client software could not initialize with SPSS Server at . - United States]
RESOLVING THE PROBLEM
Please verify you do not still have the Statistics Demo or Evaluation version installed simultaneously on your machine along with the full version of Statistics Base. 

If running Statistics on Windows Vista, please do the following to avert the problem: 

1. Right click the SPSS shortcut in the SPSS for Windows Program group or the Statistics shortcut in the SPSSInc Program group and choose "Properties" from the context menu. 
2. Select the "Compatibility" tab. 
3. Within the "Privilege Level" section, check the "Run the program as an administrator" and click OK. 

If the above does not apply, this is the result of either a missing or corrupted file named 'statisticsd.conf' from version 17 or 'spssd.conf' from versions prior to 17. This file is registry.txt for pre-11.5 SPSS versions. This problem can be fixed by either reinstalling Statistics or obtaining a new copy of that file which is attached to this resolution. If you use the attached file on the resolution be sure to choose either the Window_Resolution26567.zip file or the MAC_Resolution26567.zip depending upon whether you are on Windows or MAC. Download the appropriate .zip file to your desktop, unzip it and choose the file in the folder corresponding to the version of Statistics that you are using. Copy the spssd.conf file or the statisticsd.conf file into the Statistics installation directory and replace the existing file in that directory. 

For Mac, please download the file that is specific to your Statistics version.

*On Mac, this file needs to be copied to /Applications/SPSS or to /Applications/SPSSInc.
Open a Command Terminal Window and move statisticsd.conf to it. For example, 
mv /Users/Username/Desktop/statisticsd.conf /Applications/SPSSInc/SPSSStatistics17/SPSSStatistics17.0.app/Contents/Bin

OR

---

[S3] (swg21479763.txt, Resolving The Problem)
[Context: IBM SPSS has been installed but cannot be configured for this user - United States]
RESOLVING THE PROBLEM
Perform the following steps: 

SPSS may be set to run under one of the compatibility modes. 
Locate your SPSS Statistics program icon. (Usually found by selecting Start and Programs/All Programs and locating the SPSS program folder.)
Right-click the SPSS Statistics program menu entry.
Select Properties (menu).
Select Compatibility (tab).
If "Run this program in compatibility mode for" is selected, remove the check-mark in the selection box.
Locate the area labeled 'Privilege Level'.
Locate the dialog check-box locate 'Run this program as an administrator' (if available).
Select (place a check-mark in) 'Run this program as an administrator' (if available).
Select Apply (button).
Select 'Show settings for all users' (button).
If "Run this program in compatibility mode for" is selected, remove the check-mark in the selection box.
Under the area labeled 'Privilege Level', locate 'Run this program as an administrator' (if available).
Select (place a check-mark in) 'Run this program as an administrator' (if available).
Select Apply (button).
Select OK (button).
Select OK (button).
The Properties window should now close.
Start your SPSS program.
If (1) the error persists and (2) your computer uses the Microsoft Windows Vista operating system, please follow the steps below:

1. Log onto the machine as an Administrator.
2. Right click the SPSS directory, select "Properties", and choose the "Security" tab.
3. Click the "Advanced" button and select the "Owner" tab.
4. Choose "Edit". Please select "Continue" when the security alert appears.
5. Double-click the group to which your user account belongs (for example, 'Administrators').
6. Select the Apply button.
7. Select OK.
8. Select OK.
9. The Properties window should now close. 
Start your SPSS Statistics program

---

[S4] (swg21482436.txt, Resolving The Problem)
[Context: IBM SPSS Client error:Failed to create the Java VM. - United States]
RESOLVING THE PROBLEM
This error can come about for many reasons, among them a corrupt or incomplete installation due to insufficient privileges or an interfering or blocking application. 

The following steps will assist you to install the product. 

1. Uninstall SPSS Statistics
2. Go to Start->Run and type "msconfig".
3. On the "General" tab, choose "Diagnostic Startup - load basic devices and services only"
4. Click the "Services" tab.
5. Check "Windows Installer" and click OK.
6. Reboot the machine normally and install SPSS Statistics.
7. Reboot the machine and insure that SPSS Statistics is functioning correctly in this diagnostic mode. 
8. Go to Start->Run and type "msconfig".
9. On the "General" tab, choose "Normal Startup-load all device drivers and services" 
10. Click OK.
11. Reboot the machine and verify SPSS Statistics is now running correctly in your full environment.

If this problem persists, a firewall or anti-virus program might be blocking Statistics. Not running as an administrator, or lack of permissions might also produce this error. Please provide Local Admin rights or at least Full Control permissions in the Statistics installation directory to the user encountering this problem. 

Finally, this error may be coming about from a literal lack of resources. As a Java application, SPSS Statistics will be dependent upon the amount of available, contiguous RAM for the Java heap. Please install enough RAM such that the minimum required amount documented for your version of SPSS Statistics shows as 'free' or 'available' when you launch the product.

---

[S5] (swg21489724.txt, Answer)
[Context: IBM How to change the number of decimals shown in all tables when running means and wants only one decimal and it now shows three decimals - United States]
ANSWER
Download the Python Essentials which includes Python as well as the Python Plug-in for your version of Statistics at IBM Developer Works [http://www.ibm.com/developerworks/mydeveloperworks/wikis/home?lang=en#/wiki/We70df3195ec8_4f95_9773_42e448fa9029/page/Downloads%20for%20IBM%C2%AE%20SPSS%C2%AE%20Statistics].

On this webpage, please use the appropriate link for your version of SPSS Statistics, 18 or 19. Download and save the Python Essentials file and install it.

When you install Python Essentials for Statistics 19.0 or 19.0.0.1 you will automatically get the Modify Tables Extension called SPSSINC MODIFY TABLES. 

For Python Essentials for Statistics 18 only, you will need to download the SPSSINC_MODIFY_TABLES.zip file and install it. Click on the Extension Commands link on the Developer Works site and go to page 2 to find this file. Download and save the file. It is a .zip file, so extract the files contained in the .zip file to the Extensions folder in your Statistics 18 install directory. From a Data Editor Window in Statistics, select Utilities -> Custom Dialogs -> 
Install Custom Dialogs. Select the SPSSINC_Modify_Tables.spd from the Extensions Folder and then Open. If successfully installed, you will receive a message stating that the dialog will appear the next time you start SPSS. 

Close Statistics and restart.

---

[S6] (swg21480534.txt, Answer)
[Context: IBM 2085 37 - Error # 2085. The temporary period for running SPSS for Windows without a license has expired. Specific symptom 37 - United States]
------------------------------------------------------ 

NOTE(1): 
For Windows Vista, Windows 7, & Windows 8 users, you need to launch the Statistics software and the Statistics License Authorization Wizard with Administrator Permissions. Depending on whether you are launching the product or the license wizard. 

For example: 

START-->All Programs-->IBM SPSS Statistics --> Right click on 'IBM SPSS Statistics XX' and select 'Run as administrator' or if grayed out select 'Run' 

START-->All Programs-->IBM SPSS Statistics --> Right click on 'IBM SPSS Statistics XX License Authorization Wizard' and select 'Run as administrator' if grayed out select 'Run' 

 

NOTE(2): 
The START shortcut path may vary depending on the software & version of the software. Here are some various software examples of present and former default START paths: 

IBM SPSS Statistics:
START --> All Programs --> IBM SPSS Statistics --> IBM SPSS Statistics 22
START --> All Programs --> IBM SPSS Statistics --> IBM SPSS Statistics 21
START --> All Programs --> IBM SPSS Statistics --> IBM SPSS Statistics 20
START --> All Programs --> IBM SPSS Statistics --> IBM SPSS Statistics 19
START --> All Programs --> SPSS Inc --> PASW Statistics 18 --> PASW Statistics 18
START --> All Programs --> SPSS Inc --> Statistics 17.0 --> SPSS Statistics 17.0
START --> All Programs --> SPSS Inc --> SPSS 16.0 --> SPSS 16.0

---

[S7] (swg21579668.txt, Answer)
[Context: IBM Error - The method cannot be called because application server security is enabled - United States]
ANSWER
Run the syncnode command from the command line.


Here are the steps: 

1) Stop the Node Agent service. 

2) Open a command prompt and change directory to "WAS_HOME/profiles/profileName/bin/" 

3) Run syncNode.bat <dmgrHost> <dmgrSOAPport> -username <username> -password <password> 

*note* username and password above will be your Websphere login. 

4) Start the Node Agent 

5) Start MXServer in the Websphere console 

NB: You can get the correct hostname and port for the above command from this file: 

<profile_home>/properties/wsadmin.properties 

Example of the syncnode command:
C:\Program Files\IBM\WebSphere\AppServer\profiles\ctgAppSrv01\bin> 
syncNode max8ora.myldapsrv.ibm.com 8879 -username wasadmin -password Maximo09 

You should now see the login dialog box asking for username and Password. Enter your credentials and you will now be able to login.
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21672109.txt, Overview)
[Context: IBM Cannot launch IBM SPSS Statistics 22 in Windows 8 - United States > Overview]
# IBM Cannot launch IBM SPSS Statistics 22 in Windows 8 - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I downloaded SPSS Statistics 22 to my laptop with Windows 8 and I could not get it to open, it kept wanting to install. I tried to download the trial software off of your website and had the same challenge.

---

[S2] (swg21479636.txt, Related Information)
[Context: IBM Error: The Client software could not initialize with SPSS Server at . - United States]
RELATED INFORMATION
 Need more help? Our Statistics forum is Live! [https://developer.ibm.com/answers/topics/statistics.html?smartspace=predictive-analytics]


MAC_Resolution26567.zip [/support/docview.wss?uid=swg21479636&aid=2] - MAC_Resolution26567.zip [/support/docview.wss?uid=swg21479636&aid=1]Windows_Resolution26567.zip [/support/docview.wss?uid=swg21479636&aid=4] - Windows_Resolution26567.zip [/support/docview.wss?uid=swg21479636&aid=3] 

HISTORICAL NUMBER
 26567

---

[S3] (swg22001418.txt, Answer)
[Context: IBM FAQ for IBM SPSS Statistics Subscription - United States]
ANSWER
Q. How to I cancel the auto-renewal of my IBM SPSS Statistics Subscription? 
A. Auto-renewal will be available a few days after your subscription starts. Please check back after a few days to change your subscription level. Changes to auto-renewal will take affect at the end of the month long subscription period. 

Q. I have installed the Subscription and when I attempt to login all I get is a big white screen. How do I get my subscription started?
A. The most likely cause of this issue is installation of the 32bit IBM SPSS Statistics Subscription software on a 64bit machine. To fix the issue, please uninstall the 32bit and download and install the 64bit application from your Products & Services window on IBM.com. If you find that this does not resolve your issue, you have a new issue. Please open a Service Request using the Client Support Portal: http://ibm.biz/IBMClientSuccessPortal [http://ibm.biz/IBMClientSuccessPortal].

---

[S4] (swg21476467.txt, Overview)
[Context: IBM Is there an easy way to insert an SPSS Text item in output via command syntax? - United States > Overview]
# IBM Is there an easy way to insert an SPSS Text item in output via command syntax? - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I'm using SPSS for Windows and I want to be able to add some fairly extensive comments in some output I'm creating, and I want to be able to do it via the command syntax file that creates the output.

I know about the ECHO command, but it doesn't really work for me for several reasons. First, it creates (or adds to) a Log item and not an SPSS Text item. Since I have 'display commands in the log" turned on (from Edit->Options, Viewer), I also keep my Log output items hidden until I need them. When I go to print output, I print all visible output and this way no Log output is printed. So any comments I've added via ECHO are lost as well.

There are several more inconveniences: with PRINTBACK set to ON (which I nearly always have ON), I get two ECHO outputs--one from the "displayed" command syntax, the other from the actual Output. ECHO is also limited to one line of text and I sometimes want to enter a more verbose explanation for the printout.

COMMENT works pretty well for me, but I would like to separate COMMENTS from regular syntax printback in the log items. I found the Insert->Text menu item, and when I saw that it results in a different category of output than Log I was very excited. Now I am just looking for a way to insert that "SPSS Text" category of output directly from syntax.

---

[S5] (swg21481164.txt, Related Information)
[Context: IBM How do I install SPSS 12.0 for Windows (or later) in Windows 2000/XP Safe Mode? - United States]
RELATED INFORMATION
 Need more help? Our Statistics forum is Live! [https://developer.ibm.com/answers/topics/statistics.html?smartspace=predictive-analytics]


56674.zip [/support/docview.wss?uid=swg21481164&aid=2] - 56674.zip [/support/docview.wss?uid=swg21481164&aid=1] 

HISTORICAL NUMBER
 56674

---

[S6] (swg21903724.txt, Question)
[Context: IBM How to license a Trial or Demo version of IBM SPSS Modeler - United States]
QUESTION
 I download the IBM SPSS Modeler 17 trial version. but when I try to open it after setting up, it always show "No License Key Found". 

How do I enable the 14-day trial license?

---

[S7] (swg21672109.txt, Related Information)
[Context: IBM Cannot launch IBM SPSS Statistics 22 in Windows 8 - United States]
RELATED INFORMATION
 Need more help? Our Statistics forum is Live! [https://developer.ibm.com/answers/topics/statistics.html?smartspace=predictive-analytics]

---

[S8] (swg21479736.txt, Overview)
[Context: IBM A method to replace unwanted characters in a string variable with spaces - United States > Overview]
# IBM A method to replace unwanted characters in a string variable with spaces - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I'm using SPSS for Windows and I've imported some data that was collected and entered in a different application. The data in some string variables contains embedded control characters -- carriage returns, for example -- that I need to get rid of. I could do it manually, but would take more time than I have. My problem is that I can't figure out how to automate a search: I don't know how to enter the character so SPSS can search for it.

Is there a way to automate something like this that I'm missing?
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_08 — redbooks_eval_v1 / RB_Q093

**Question:** What PostgreSQL 17 `shared_buffers` percentage is recommended inside the DataPower XB60 active/active load balancer?

**Reference answer:** INSUFFICIENT_EVIDENCE: None of the five local IBM Redbooks PDFs contain information about this topic.

**Benchmark unanswerable:** True

### Context A (8 supplied sources)

````text
<untrusted_source_excerpts>
[S1] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.378)
[Context: Index]
127 FCM_NUM_BUFFERS 127 FCM_NUM_CONNECT 127 FCM_NUM_RQB 127 MAXAGENTS 126 MON_HEAP_SZ 127 database manager configuration parameter INTRA_PARALLEL 133 MAX_COORDAGENTS 101-102, 134 MAX_LOGICAGENTS 100 MAXAGENTS 134 MAXAPPLS 101 MAXCAGENTS 100-101 MAXLOCKS 135 Database Manager Shared Memory 125 Database Shared Memory 125 datasource 36, 44, 50, 95 datasource configuration panel 151 Datasource queuing 72   |

---

[S2] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.212)
## 7.4.2 XB60 active/active high availability use case

You can deploy the WebSphere DataPower B2B Appliance in an active/active HA configuration with a load balancer sending data to multiple devices. Because all the other services on the device do not persist any data or state information, they will process and pass through all information sent to each of the FSHs associated with each of the services. The B2B Gateway service maintains state for any B2B messaging protocols that are in use and persists metadata on each individual device for any data that it processes. Figure 7-6 depicts a typical active/active HA deployment.

Figure 7-6 Active/active deployment example

<!-- image -->

---

[S3] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.65)
[Context: 2.3.6 Load balancing a back-end destination > 2.3.7 Intelligent Load Distribution]
Intelligent Load Distribution is designed to help use system resources more efficiently and adjust to traffic dynamically.

WebSphere Virtual Enterprise: Only WebSphere Virtual Enterprise dynamically changes weights and members based on runtime traffic conditions and workload.

Intelligent Load Distribution also uses these capabilities:

- SM590000 Weighted Least Connection Algorithm

Imposes weight infrastructure on top of the least connections algorithm. The larger the weight, the larger the percentage of connections that will go to a given server. The smaller the number of connections, the more likely that a server will receive the next connection.

- SM590000 Session affinity

Uses cookies to more efficiently provide the persistent (session) information to an application by forwarding every request within a session to the same server:

- If DataPower recognizes the session ID format and can resolve the routing information, it uses the routing information to forward the request.
- If there is no session ID, or the routing information cannot be resolved, the request is load-balanced.

When Workload Management Retrieval is enabled and the load balancer group contains explicitly defined (static) members, the following rules apply:

- SM590000 If a member is part of the retrieved workload management information, its configuration settings are updated dynamically.
- SM590000 If a member is not part of the retrieved workload management information, the load balancer group disables this member. Although disabled and not included in load balancing decisions, its configuration settings are not deleted from the persisted configuration. Disabling the Workload Management Retrieval feature allows you to display and update the information for these explicitly defined members.

When Workload Management Retrieval is disabled, the configuration can be changed from dynamic to static in order to debug load balancer group connectivity.

---

[S4] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.649)
[Context: 16.10 Tuning workload management on z/OS systems > 16.10.1 The concept of workload management on z/OS systems]
```
ST=(ON,0001M,00002M) AS=ON BR=OFF EX=ON MO=OFF MT=(ON,024K) COMPONENT MODE BUFFER HEAD SUBS -------------------------------------------------------------- BBOCELL ON HEAD 11 ASIDS *NOT SUPPORTED* JOBNAMES *NOT SUPPORTED* OPTIONS MINIMUM WRITER *NONE*

---

[S5] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.10)
[Context: © Copyright International Business Machines Corporation 2002, 2003. All rights reserved. > Contents > Figures]
| 4-2    | General configuration for TRADEDB datasource . . . . . . . . . . . . . .                          | . . 151    |
| 4-3    | Configuring the connection pool for a datasource . . . . . . . . . . . . . .                      | . . 152    |
| 4-4    | Connection object life cycle . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .        | . . 155    |
| 4-5    | Connection pool statistics with monitoring level at Maximum . . . . .                             | . . 166    |
| 4-6    | The three options for JDBC statements . . . . . . . . . . . . . . . . . . . . . .                 | . . 170    |
| 4-7    | Prepared Statement Cache: an example . . . . . . . . . . . . . . . . . . . . .                    | . . 173    |
| 4-8    | Setting and changing PCKCACHESZ value . . . . . . . . . . . . . . . . . .                         | . . 178    |
| 4-9    | Session Manager Service - Advanced properties . . . . . . . . . . . . .                           | . . 180    |
| 4-10   | In-memory cache overflow algorithm . . . . . . . . . . . . . . . . . . . . . . . .                | . . 181    |
| 4-11   | Session manager service - persistence properties . . . . . . . . . . . .                          | . . 185    |
| 4-12   | Configure persistence tuning . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .          | . . 186    |
| 4-13   | Session manager service - database properties . . . . . . . . . . . . . .                         | . . 193    |

---

[S6] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.63)
[Context: 2.3.6 Load balancing a back-end destination]
## 2.3.6 Load balancing a back-end destination

When considering how to load balance traffic that is sent from a DataPower appliance, the common scenario is to use either the built-in DataPower load balancer group or an external load balancer.

External load balancer: If using an external load balancer, the external load balancer needs to be transparent to the appliance as a back-end network destination endpoint.

The DataPower appliance can perform load balancing to multiple back-end destinations that are grouped logically as a single unit/server pool by one of the following methods:

- SM590000 Creating a Load Balancer Group object
- SM590000 Adding the Load Balancer Group object name to the service's XML Manager
- SM590000 Specifying the desired configuration parameters, such as algorithm
- SM590000 Specifying the Load Balancer Group object name instead of a back-end host name or IP address

---

[S7] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.162)
[Context: Disk I/O related]
- SM590000 Package cache size:

The PCKCACHESZ database configuration parameter defines the package cache size. The database manager uses this memory to cache packages, which have been loaded from the system catalog, for static SQL or (dynamically generated) for dynamic SQL. If applications connecting to a database execute the same query multiple times, the database manager can reduce its internal overhead by eliminating the need to reload sections of package for static SQL, and also can reduce overhead to generate the package for dynamic SQL.

Note: For dynamic SQL, even though your application does not execute exactly the same queries, it may benefit by the package cache using parameter markers.

## Disk I/O related

Data placement and buffer pool caching are a couple of the main considerations relating to database performance.

- SM590000 Data placement:

Optimal placement of DB2 data on disk can have a significant impact on the performance of high I/O applications. Identifying the nature of the workload is an important consideration in making data placement decisions. In general, high I/O data must be separated on to different disks to avoid disk contention, and disk striping must be considered to speed up I/Os.

- SM590000 Buffer pools:

A buffer pool is an area of storage in memory into which database pages are temporarily read and changed. The purpose of the buffer pool is to improve database system performance by buffering the data in memory. Here data can be accessed from memory rather than from disk, so the database manager needs to read or write less to the disk. Not all data in DB2 is buffered; LONG VARCHAR and LOBs are only accessed through direct I/O and are never stored in the buffer pool.

Buffer pools can be created with page sizes of 4K, 8K, 16K or 32K. All buffer pools are allocated when the first application connects to the database, or when the database is explicitly activated using the ACTIVATE DATABASE command. Use this ACTIVATE DATABASE command to keep buffer pool primed even if all the connections terminate. This will be very useful when connection load is highly dynamic (for example, Web servers).

---

[S8] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.300)
[Context: DataPower SOA Appliance Administration, Deployment, and Best Practices]
Back cover

## DataPower SOA Appliance Administration, Deployment, and Best Practices

Demonstrates user administration and role-based management

Explains network configuration, monitoring, and logging

Describes appliance and configuration management This IBM Redbooks publication focuses on operational and managerial aspects for DataPower appliance deployments.

DataPower appliances provide functionality that crosses both functional and organizational boundaries, which introduces unique management and operational challenges. For example, a DataPower appliance can provide network functionality, such as load balancing, and at the same time, provide enterprise service bus (ESB) capabilities, such as transformation and intelligent content-based routing.

This IBM Redbooks publication provides guidance at both a general and technical level for individuals who are responsible for planning, installation, development, and deployment. It is not intended to be a "how-to" guide, but rather to help educate you about the various options and methodologies that apply to DataPower appliances. In addition, many chapters provide a list of suggestions.

<!-- image -->

<!-- image -->

INTERNATIONAL TECHNICAL SUPPORT ORGANIZATION

BUILDING TECHNICAL INFORMATION BASED ON PRACTICAL EXPERIENCE

IBM Redbooks are developed by the IBM International Technical Support Organization. Experts from IBM, Customers and Partners from around the world create timely technical information based on realistic scenarios. Specific recommendations are provided to help you implement IT solutions more effectively in your environment.

[For more information: ibm.com/redbooks](http://www.redbooks.ibm.com/)
</untrusted_source_excerpts>
````

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.212)
## 7.4.2 XB60 active/active high availability use case

You can deploy the WebSphere DataPower B2B Appliance in an active/active HA configuration with a load balancer sending data to multiple devices. Because all the other services on the device do not persist any data or state information, they will process and pass through all information sent to each of the FSHs associated with each of the services. The B2B Gateway service maintains state for any B2B messaging protocols that are in use and persists metadata on each individual device for any data that it processes. Figure 7-6 depicts a typical active/active HA deployment.

Figure 7-6 Active/active deployment example

<!-- image -->

---

[S2] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.196)
[Context: 6.7.2 Use the default domain for device-wide logging > 6.7.3 Suppress repeated log messages > 6.7.4 Employ a load balancer for critical log targets]
## 6.7.4 Employ a load balancer for critical log targets

To ensure the availability of log servers, employ a load balancer. The remote destination of any log target is then set to the address of the load balancer rather than to a single server.

Using a load balancer increases the availability of the logging servers, thus reducing the likelihood that the logging system will become backed up and slow down the DataPower device. A load balancer becomes particularly useful when the logging system uses TCP to deliver log messages to a destination server. If that server becomes unresponsive and the logging rate is high, the DataPower device can consume its protocol stack resources.

It is also possible to use a load balancer group, as defined on the DataPower device, to ensure the availability of log servers. In this way, no external balancer is required.

---

[S3] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.63)
[Context: 2.3.6 Load balancing a back-end destination]
## 2.3.6 Load balancing a back-end destination

When considering how to load balance traffic that is sent from a DataPower appliance, the common scenario is to use either the built-in DataPower load balancer group or an external load balancer.

External load balancer: If using an external load balancer, the external load balancer needs to be transparent to the appliance as a back-end network destination endpoint.

The DataPower appliance can perform load balancing to multiple back-end destinations that are grouped logically as a single unit/server pool by one of the following methods:

- SM590000 Creating a Load Balancer Group object
- SM590000 Adding the Load Balancer Group object name to the service's XML Manager
- SM590000 Specifying the desired configuration parameters, such as algorithm
- SM590000 Specifying the Load Balancer Group object name instead of a back-end host name or IP address

---

[S4] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.64)
[Context: 2.3.7 Intelligent Load Distribution]
The use of a load balancer group is intended for back-end service destinations and failover support for LDAP/Information Management System (IMS™) connect servers. Depending on the algorithm that makes load-balancing decisions, each load balancer group can support 64 or 512 members.

The following algorithms support 64 members:

- SM590000 Least connections
- SM590000 Weighted least connections
- SM590000 Weighted round robin

Important: The Load Balancer Group objects are not intended for use in static configuration settings, such as the Web Services Description Language (WSDL) source location.

## 2.3.7 Intelligent Load Distribution

The WebSphere DataPower Option for Application Optimization adds further functionality to the standard Load Balancer Group feature set to include Intelligent Load Distribution.

Intelligent Load Distribution distributes load to back-end WebSphere Network Deployment and other non-WebSphere Application Server environments.

Information about load balancer group membership, weights, and session affinity can be retrieved from WebSphere Application Server Network Deployment cells for load distribution decisions, as shown in Figure 2-5 on page 42.

Figure 2-5 Example of Intelligent Load Distribution of a WebSphere cluster

<!-- image -->

---

[S5] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.378)
[Context: Index]
127 FCM_NUM_BUFFERS 127 FCM_NUM_CONNECT 127 FCM_NUM_RQB 127 MAXAGENTS 126 MON_HEAP_SZ 127 database manager configuration parameter INTRA_PARALLEL 133 MAX_COORDAGENTS 101-102, 134 MAX_LOGICAGENTS 100 MAXAGENTS 134 MAXAPPLS 101 MAXCAGENTS 100-101 MAXLOCKS 135 Database Manager Shared Memory 125 Database Shared Memory 125 datasource 36, 44, 50, 95 datasource configuration panel 151 Datasource queuing 72   |

---

[S6] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.11)
[Context: Contact an IBM Software Services Sales Specialist > architectural knowledge, skills, research and development . . . Start SMALL, Start BIG, ... JUST START > Contents]
| Chapter 7. B2B configuration and administration . . . . . .                                                                                                      | . . . . . . . . . . . . 177                             |
| 7.1 Introduction to B2B appliances . . . . . . . . . . . . . . . . . . . .                                                                                       | . . . . . . . . . . . . 178                             |
| 7.2 B2B appliance benefits . . . . . . . . . . . . . . . . . . . . . . . . . .                                                                                   | . . . . . . . . . . . . 179                             |
| 7.3 Preferred practices . . . . . . . . . . . . . . . . . . . . . . . . . . . . .                                                                                | . . . . . . . . . . . . 181                             |
| 7.3.1 Capacity planning . . . . . . . . . . . . . . . . . . . . . . . . . .                                                                                      | . . . . . . . . . . . . 182                             |
|                                                                                                                                                                  | 184                                                     |
| 7.4 Use cases . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .                                                                | . . . . . . . . . . . . . . . . . . . . . . . . 185     |
| 7.4.1 Active/passive high availability use case . .                                                                                                              | 190                                                     |
| 7.4.2 XB60 active/active high availability use case . . . . .                                                                                                    | . . . . . . . . . . . .                                 |
| Chapter 8. Development life cycle . . . . . . . . . . . . . . . . . . .                                                                                          | . . . . . . . . . . . . 193                             |

---

[S7] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.13)
| 18.4 Enabling multiple servants . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .                                                                                                             | . . . . . . . . 700                     |
| 18.4.1 Balancing workload with WLM . . . . . . . . . . . . . . . . . . . . . . . . . . . . .                                                                                                                        | . . . . . . . . 702                     |

---

[S8] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.310)
[Context: Workload used > Triggering event > Hypotheses and their validation]
Adequate buffer pool size was specified.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_09 — techqa_rag_eval_v1.1 / DEV_Q136

**Question:** Compose tab appears disabled and project is not editable in Decision Center

I have upgraded my ODM version and a project in Decision Center appears non editable :

the compose tab is disabled
in explore tab there are no new nor edit button

**Reference answer:** -

**Benchmark unanswerable:** True

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21654464.txt, Resolving The Problem)
[Context: IBM Project tab appears blank when you create a new project in WebSphere Cast Iron Studio - United States]
RESOLVING THE PROBLEM
Close and reopen the project. The Project tab is displayed.

 

PRODUCT ALIAS/SYNONYM
 CI
Cast Iron Cloud Integration

---

[S2] (swg1JR42380.txt, Overview)
[Context: IBM JR42380: EDITABLE DATE ATTRIBUTE IN SINGLE EDIT VIEW CAUSES THE PENCIL ICON TO APPEAR EVEN WHEN NO CHANGES HAVE BEEN MADE - United States > Overview]
# IBM JR42380: EDITABLE DATE ATTRIBUTE IN SINGLE EDIT VIEW CAUSES THE PENCIL ICON TO APPEAR EVEN WHEN NO CHANGES HAVE BEEN MADE - United States

SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  In IBM InfoSphere Master Data Management Server for Product
   Information Management Version 10.0.0 FP1, the pencil icon
   appears even when no changes have been made to that item in the
   single edit view. This happens only if an editable date
   attribute is present. These items appears in a modified state
   (the pencil icon is displayed) if clicked on options button in
   new User Interface.
   
   
   Here are the generic reproduction steps:
   
   1. create a catalog with a Primary Spec containing for example,
   these 3 attributes: pk, name and current_date (type date)
   
   2. create a catalog view with 2 Attribute Collections, AttrCol1
   (containing attribute current_date only); AttrCol2 (containing
   pk and name) and 2 tabs; first tab with AttrCol1 and second tab
   with AttrCol2
   
   3. create a few items
   
   4. open an item and click on the "option" button
   
   Result:
   The icon on the right hand corner will change to the pencil icon
   even though no changes have been made to this item
   
   Analysis:
   This happens only if there is an editable date attribute in a
   tab. The date field is highlighted/marked even though user had
   not changed anything.
   
   
    
   
   

LOCAL FIX
 *  N/A

---

[S3] (swg21616403.txt, Resolving The Problem)
[Context: IBM Decision Center console fails to open projects after migration - United States]
Find attached below a modified build.xml for V8.0.X to copy under <ODMInstallDir>\teamserver\bin in place of the existing one, if it is missing the above two tasks. 


Note:  * If one of the issues described above does not occur after migrating to a new version and that the Decision Center instance was previously running properly, this could mean that the schema got corrupted (some tables or views got dropped). In such a case, restore your database to a previous version of the schema, taken when Decision Center was not showing the issue. 
 * If you are setting up a new Decision Center without any existing projects, make sure to have it connect to an empty schema: the Installation Settings Wizard [http://pic.dhe.ibm.com/infocenter/dmanager/v8r0/topic/com.ibm.wodm.dcenter.bu.rules/topics/tpc_dc_config_cons_install.html] will prompt you to create the tables and views as you connect to Decision Center. If you then have the generated script run from another tool, ensure it creates the tables in the schema Decision Center connects to and that the user has access to those artifacts (see Decision Center V8.0 > Configuring Decision Center > Configuring the Decision Center consoles on WebSphere Application Server > Configuring the Decision Center consoles on WebSphere Application Server > Step 1: Enforcing database user permissions [http://pic.dhe.ibm.com/infocenter/dmanager/v8r0/topic/com.ibm.wodm.dcenter.config/shared_config_topics/tpc_rts_db_permissions.html]).

---

[S4] (swg1HD84096.txt, Overview)
[Context: IBM HD84096: The behavior of "Secured By option" is not correct - United States > Overview]
ERROR DESCRIPTION
 *  The behavior of "Secured By option" is not correct
   V5R18 SP7 HF6 HF15
   Database sent by Customer in as Exp_R18.dmp
   (ID=26DDC1D793A94A7FA031587E8D2CA0FB).
   Accordingly to call information this database was
   upgraded V5 R14 - R16 - R18.
   Accordingly to call information this database is
   some 'Old SmDemo', but really it is CHANGED by
   Customer DATABASE and SmDemo is
   only its name, not SmDemo setting.
   Real SmDemo setting related to Secure By shown
   in SmarTeam Data Model Designer for
   SmDemo_V5R18.
   The problem below does not relate to SmDemo, to
   old SmDemo, and to upgraded SmDemo.
   But the problem is next (found by VAR / Customer
   and related to 'middle class' problem).
   While in some database Documents Super Class IS
   NOT ASSIGNED for Secure By, but some Leaf
   Class ('middle class') as, e.g. Solid Edge IS
   ASSIGNED for Secure By, then Secure By
   checkbox IS DISABLED (grayed out) and next
   cases should be tested after fixing the problem:
   Scenario 1:
   1. User joe has a Role in Project-0063 ACME
   Manufacturing (Project Manager)
   2. User joe can successfully add Solid Edge Part,
   Assembly, Drawing, Weldment with Secure By
   USING SmarTeam Editor to this Project
   3. Launch Solid Edge integration with joe
   4. SmarTeam Save Solid Edge Part, Assembly,
   Draft, Weldment, Sheet Metal
   5. Project Manager appears => Choose same
   Project-0063 => Choose Link to Project and Add to
   Desktop => And click on Documents tree
   6. KO=NG: Secured By check box IS DISABLED
   (grayed out)
   Scenario 2:
   1. User joe has NO Role in some new created
   Project (created by bob and only bob has in the
   new Project some Role as Project Manager)

---

[S5] (swg1PI07795.txt, Overview)
[Context: IBM PI07795: [wi 102040]RAM 7.5.2: Administration:community:categorySchema:Ca tegory Configuration is editable but can't save - United States > Overview]
LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * RAM                                                          *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * Environment:                                                 *
   * Rational Asset Manager version 7.5.2                         *
   *                                                              *
   * Title                                                        *
   * Administration:community:categorySchema:Category             *
   * Configuration is editable but can't save                     *
   *                                                              *
   * Description:                                                 *
   * When going to the Administration Tab:                        *
   * Select a community                                           *
   * Go to the Category Schema tab                                *
   * Select one                                                   *
   * The OK button is disabled while the Category Configuration   *
   * in the bottom is editable.                                   *
   * So if you edit any of the Category Configuration, the OK     *
   * button is still disabled.                                    *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************

---

[S6] (swg1HD84096.txt, Overview)
[Context: IBM HD84096: The behavior of "Secured By option" is not correct - United States > Overview]
PROBLEM SUMMARY
 *  The behavior of "Secured By option" is not correct
   V5R18 SP7 HF6 HF15
   Database sent by Customer in as Exp_R18.dmp
   (ID=26DDC1D793A94A7FA031587E8D2CA0FB).
   Accordingly to call information this database was
   upgraded V5 R14 - R16 - R18.
   Accordingly to call information this database is
   some 'Old SmDemo', but really it is CHANGED by
   Customer DATABASE and SmDemo is
   only its name, not SmDemo setting.
   Real SmDemo setting related to Secure By shown
   in SmarTeam Data Model Designer for
   SmDemo_V5R18.
   The problem below does not relate to SmDemo, to
   old SmDemo, and to upgraded SmDemo.
   But the problem is next (found by VAR / Customer
   and related to 'middle class' problem).
   While in some database Documents Super Class IS
   NOT ASSIGNED for Secure By, but some Leaf
   Class ('middle class') as, e.g. Solid Edge IS
   ASSIGNED for Secure By, then Secure By
   checkbox IS DISABLED (grayed out) and next
   cases should be tested after fixing the problem:
   Scenario 1:
   1. User joe has a Role in Project-0063 ACME
   Manufacturing (Project Manager)
   2. User joe can successfully add Solid Edge Part,
   Assembly, Drawing, Weldment with Secure By
   USING SmarTeam Editor to this Project
   3. Launch Solid Edge integration with joe
   4. SmarTeam Save Solid Edge Part, Assembly,
   Draft, Weldment, Sheet Metal
   5. Project Manager appears => Choose same
   Project-0063 => Choose Link to Project and Add to
   Desktop => And click on Documents tree
   6. KO=NG: Secured By check box IS DISABLED
   (grayed out)
   Scenario 2:
   1. User joe has NO Role in some new created
   Project (created by bob and only bob has in the
   new Project some Role as Project Manager)

---

[S7] (swg1PI07795.txt, Overview)
[Context: IBM PI07795: [wi 102040]RAM 7.5.2: Administration:community:categorySchema:Ca tegory Configuration is editable but can't save - United States > Overview]
SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Environment:
   Rational Asset Manager version 7.5.2
   
   Title
   Administration:community:categorySchema:Category Configuration
   is editable but can't save
   
   Description:
   When going to the Administration Tab:
   Select a community
   Go to the Category Schema tab
   Select one
   The OK button is disabled while the Category Configuration in
   the bottom is editable.
   So if you edit any of the Category Configuration, the OK button
   is still disabled.
   
   
    
   
   

LOCAL FIX

---

[S8] (swg1HD89633.txt, Overview)
[Context: IBM HD89633: The behavior of "Secured By option" is not correct - United States > Overview]
PROBLEM SUMMARY
 *  The behavior of "Secured By option" is not correct
   V5R18 SP7 HF6 HF15
   Database sent by Customer in case 87612999760 as Exp_R18.dmp
   (ID=26DDC1D793A94A7FA031587E8D2CA0FB).
   Accordingly to call information this database was upgraded V5
   R14 - R16 - R18.
   Accordingly to call information this database is some 'Old
   SmDemo', but really it is CHANGED by Customer DATABASE and
   SmDemo is only its name, not SmDemo setting.
   Real SmDemo setting related to Secure By shown in SmarTeam
   Data Model Designer for SmDemo_V5R18.
   The problem below does not relate to SmDemo, to old SmDemo,
   and to upgraded SmDemo.
   But the problem is next (found by VAR / Customer and related
   to 'middle class' problem).
   While in some database Documents Super Class IS NOT ASSIGNED
   for Secure By, but some Leaf Class ('middle class') as, e.g.
   Solid Edge IS ASSIGNED for Secure By, then Secure By checkbox
   IS DISABLED (grayed out) and next cases should be tested
   after fixing the problem:
   Scenario 1:
   1. User joe has a Role in Project-0063 ACME Manufacturing
   (Project Manager)
   2. User joe can successfully add Solid Edge Part, Assembly,
   Drawing, Weldment with Secure By USING SmarTeam Editor to
   this Project
   3. Launch Solid Edge integration with joe
   4. SmarTeam Save Solid Edge Part, Assembly, Draft, Weldment,
   Sheet Metal
   5. Project Manager appears => Choose same Project-0063 =>
   Choose Link to Project and Add to Desktop => And click on
   Documents tree
   6. KO=NG: Secured By check box IS DISABLED (grayed out)
   Scenario 2:
   1. User joe has NO Role in some new created Project (created
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (6 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg1JR48843.txt, Overview)
[Context: IBM JR48843: ROLLBACK ON DELETED ITEM RULES DOESN'T WORK WITH DECISION CENTER INTERFACE. - United States > Overview]
ERROR DESCRIPTION
 *  When a rule of an item is deleted during the step dedicated to
   rule management in the workflow and then the workflow is
   cancelled (the user chose to cancel his modification by not
   validating the step), a defect occurs when the corresponding
   item is put again in a workflow.
   
   The defect is the following, the rule that has been deleted is
   not visible in the rule list of the item and thus cannot be
   edited. This is due to a desynchronization of Operational
   Decision Management (ODM) branches.
   
   To reproduce this issue the following steps can be used:
   
   - Check out an item with rules in a workflow allowing to edit
   rules, then open the step allowing to edit the rules and chose
   a rule to delete
   In Decision Center (ODM), the merge tool indicates that the
   'Main' and 'Dev' branches are synchronized, which is normal.
   - In InfoSphere Master Data Management Collaborative Edition
   (MDM CE), delete the rule by clicking on the Delete button.
   The Rule is deleted.
   - In Decision Center (ODM), the merge tool now indicates that
   there is a difference between the 'Main' and 'Dev' branches.
   That is normal.
   - In MDM CE, choose to go on the Fixit step by clicking on the
   corresponding button
   - Then, click on the Fixit link to go into the corresponding
   step
   - Click on 'Check-in' to put the item out of the workflow
   - Then edit the item to see its rule list
   The two initial rules are visible and that is normal because
   the deletion has not been committed.
   -  In Decision Center (ODM), the merge tool now indicates that
   there is a difference between the 'Main' and 'Dev' branches.
   That is normal.
   -  In MDM CE, check out the item again in order to be able to
   change its rules.
   => Only one rule appears. That indicating the defect.
   All the initial rules (of the 'Main' branch) should appear.

---

[S2] (swg1IC48495.txt, Overview)
[Context: IBM IC48495: THIS OPERATION IS PERMITTED ONLY WHEN THE ENTITY IS IN AN EDITAB LE STATE - United States > Overview]
IPIS Info
   ---------------------------
   Added followup Defect IPTS200000396 to parent Defect
   IPTS200000155.
   ---------------------------
   OK
   ---------------------------
   - This is expected behaviour, but the Apply and Revert buttons
   are active. They are supposed to be greyed out.
   - When you click on Apply, you get this error:
   ---------------------------
   Rational ClearQuest
   ---------------------------
   ERROR! This operation is permitted only when the entity is in an
   editable state (that is, when an AdActionDef of the appropriate
   type is being applied).
   ---------------------------
   OK
   ---------------------------
   - When you click on Revert, the record closes completely
   Observations:
   - If the Log Tab isn't selected, it behaves as desired
   - If you move to the next record even though the Apply and
   Revert buttons are enabled, and then move back to IPTS200000155,
   the Apply and Revert button will be disabled.
   - Removing the "New Progress Note" from the form makes this
   issue go away, but this is not acceptable for the customer as
   this field is mandatory for other actions.

---

[S3] (swg1RS01794.txt, Overview)
[Context: IBM RS01794: TOOLBAR CUSTOMIZATIONS IN THE ENTERPRISE CONSOLE BEHAVE INCONSIS TENTLY - United States > Overview]
SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  When following the documentation:
   <a href="http://www-01.ibm.com/support/knowledgecenter/SSQP76_8.
   6.0/com.ibm.odm.dcenter.custom/topics/tpc_gui_toolbars.
   html?lang=en">http://www-01.ibm.
   com/support/knowledgecenter/SSQP76_8.6.0/com.ibm.odm.dcenter.
   custom/topics/tpc_gui_toolbars.html?lang=en</a>
   To customize the toolbar of the Decision Center Enterprise
   Console by modifying for example the teamserver-WAS85.
   ear\teamserver.war\custom\tableToolbar.jsp file
   from
    <teamserver:button model="#{TableToolbarBean.create}"/>
   to
    <teamserver:button model="#{TableToolbarBean.create}"
   rendered="#{ManagerBean.administrator}"/>
   The result is that when the Explorer view is first rendered
   when logged as non-administrator, the button is correctly not
   visible.
   But as soon as you click in the explorer tree, the list of
   button changes and the "New" button appears when it should not.

---

[S4] (swg1JR45800.txt, Overview)
[Context: IBM JR45800: CATEGORY FILTERING OF ODM DOES NOT WORK FOR RULES OF BAL TYPE THEN EDITED WITH RULE EDITOR IN MDM CE - United States > Overview]
ERROR DESCRIPTION
 *  The functionality allows filtering some elements during rule
   authoring. It is based on the category property.
   An artifact of the BOM (Business Object Model) that belongs to
   a specific category only appears for rules that belong to the
   same category.
   Category management in ODM (Operational Decision Management) is
   fully described in the Decision Center Documentation.
   
   Steps to reproduce the defect:
   
   1.) in MDMCE (IBM InfoSphere Master Data Management
   Collaboration Edition)  choose a category this category is not
   associated with the BOM for example the 'The Closing Date'.
   2.) Add secondary spec to the category e.g C-ELI-0000000000402
   3.) Add item to the category C-ELI-0000000000402
   4.) In Decision Center create a Rule in Project
   'demo-eligibility-rules' Branch 'main' in Category
   ELI-0000000000402.
   This rule needs to be assigned to Categories
   'C-ELI-000000000402 and  'isCommon property needs to be set to
   'FALSE' to allow for editing in the Workflow Step.
       Also reference the product ID to the ID 'MB repro 1'.
   5.) click 'Finish'
   6.) In MDMCE you should see now see the rule as an 'ACTION
   RULE' when you click on the Manage Decisions Tab for the item
   just created.
   6.) Now check the item out into the Collab Area e.g. 'Sample
   Collab Area'
   7.) In the Step 'Edit Eligibility' select the item and go to
   'Manage Decisions'  tab.
   8.) Click on <Select a condition>
   9.) You will see 'the closing date of <product> ' which should
   not be there.  This is the defect
   10.) If you select the rule 'MB repro 1 rule' in Decision
   Center, then you don't see the condition 'the closing date of a

---

[S5] (swg1PI07795.txt, Overview)
[Context: IBM PI07795: [wi 102040]RAM 7.5.2: Administration:community:categorySchema:Ca tegory Configuration is editable but can't save - United States > Overview]
LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * RAM                                                          *
   ****************************************************************
   * PROBLEM DESCRIPTION:                                         *
   * Environment:                                                 *
   * Rational Asset Manager version 7.5.2                         *
   *                                                              *
   * Title                                                        *
   * Administration:community:categorySchema:Category             *
   * Configuration is editable but can't save                     *
   *                                                              *
   * Description:                                                 *
   * When going to the Administration Tab:                        *
   * Select a community                                           *
   * Go to the Category Schema tab                                *
   * Select one                                                   *
   * The OK button is disabled while the Category Configuration   *
   * in the bottom is editable.                                   *
   * So if you edit any of the Category Configuration, the OK     *
   * button is still disabled.                                    *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************

---

[S6] (swg24035232.txt, Prerequisites)
[Context: IBM ILOG ODM Enterprise Fix Pack v3.7.0.1 - United States]
* The filter bar text fields no longer change width depending on the input. The width is now adapted to be the view width. 
 * When duplicating a scenario, the goal importance factor of one of the goals was set to its default value even if it had been modified. 
 * Domain object model modifications performed on a single row table are no longer persisted to the scenario. 
 * The setting of transaction isolation on external data sources has now been suppressed as some drivers do not support this. 
 * The ArrayIndexOutOfBoundsException is now prevented from being raised, in the rare case where it had previously occurred, when clicking on the header of the column. 
 * DB2 sequences now use bigint sequences instead of int sequences in order to have a larger maximum limit. 
 * A copied date or time in a table cell previously did not display correctly in editing mode. 
 * Previously, when you entered a time in a table cell by selecting a time offered in the drop-down list available in editing mode, the displayed time in the table cell was not correctly displayed. 
 * Previously, numbers formatted in the ODM Enterprise IDE, for example with comma separators or alphabetical characters, were displayed formatted in the Studio view, which made it impossible to exit the editing mode. This has now been fixed so that all characters are now displayed without formatting in the editing mode, but the formatting can be still seen in the Studio view. 
 * Previously, IloDomModelChangeEvent.getElementaryUpdateCount(...) might have returned an incorrect count. 
 * Updates to DOM objects mapped to a single row table were not persisted. 
 * Previously, aborting a custom task quickly, sometimes led to an exception. 
 * Previously, aborting the custom solve task of the ObjectModelCustomTask sample quickly, sometimes led to a crash. 
 * Now, cycles in derived tables are detected at runtime and an error message is displayed mentioning the tables involved in the cycle.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_10 — techqa_rag_eval_v1.1 / DEV_Q118

**Question:** db2top abnormally ended with core dump during monitoring SQL statements

I'm using DB2 9.7 FP6. The db2top utility abnormally ended with a core dump during monitorning SQL statements with following stack trace in the trap file. What is the cause of the problem?

 <StackTrace>
 -------Frame------ ------Function + Offset------
 0x0900000010127AEC waddnstr + 0x6C
 0x0900000010134E90 waddstr + 0x10
 0x0900000010135440 vw_printw + 0x40
 </StackTrace>

**Reference answer:** -

**Benchmark unanswerable:** True

### Context A (7 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg1IC98066.txt, Overview)
[Context: IBM IC98066: Crash in db2top collector mode when compressing the snapshot data - United States > Overview]
ERROR DESCRIPTION
 *  db2top running in collector mode ( e.g. db2top -d <dbname> -C
   ... ) may trap when compressing the snapshot stream, with
   following stacktrace:
   
   </Siginfo_t>
   Signal #11 (SIGSEGV): si_addr is 0x00002B3E4999F000, si_code is
   0x00000001 (SEGV_MAPERR:Address not mapped to object.)
   </SignalDetails>
   .....
   <POFDisassembly>
    rle_output + 0x0020    (db2top)
   
           0x000000000042413E : 408832B801000000
   </POFDisassembly>
   <StackTrace>
   -----FUNC-ADDR---- ------FUNCTION + OFFSET------
   0x00002B3E42FB5E2F ossDumpStackTraceEx + 0x01ef
                   (/home/db2inst1/sqllib/lib64/libdb2osse.so.1)
   0x00002B3E42FB0BEE _ZN11OSSTrapFile6dumpExEmiP7siginfoPvm +
   0x00cc
                   (/home/db2inst1/sqllib/lib64/libdb2osse.so.1)
   0x00002B3E41EA6B0F sqlo_trce + 0x03fb
                   (/home/db2inst1/sqllib/lib64/libdb2.so.1)
   0x000000000044FAA0 _Z17pdToolTrapHandleriP7siginfoPv + 0x00e8
                   (db2top)

---

[S2] (swg1IC99807.txt, Overview)
[Context: IBM IC99807: Crash in db2top collector mode when compressing the snapshot data - United States > Overview]
ERROR DESCRIPTION
 *  db2top running in collector mode ( e.g. db2top -d <dbname> -C
   ... ) may trap when compressing the snapshot stream, with
   following stacktrace:
   
   </Siginfo_t>
   Signal #11 (SIGSEGV): si_addr is 0x00002B3E4999F000, si_code is
   0x00000001 (SEGV_MAPERR:Address not mapped to object.)
   </SignalDetails>
   .....
   <POFDisassembly>
    rle_output + 0x0020    (db2top)
   
           0x000000000042413E : 408832B801000000
   </POFDisassembly>
   <StackTrace>
   -----FUNC-ADDR---- ------FUNCTION + OFFSET------
   0x00002B3E42FB5E2F ossDumpStackTraceEx + 0x01ef
                   (/home/db2inst1/sqllib/lib64/libdb2osse.so.1)
   0x00002B3E42FB0BEE _ZN11OSSTrapFile6dumpExEmiP7siginfoPvm +
   0x00cc
                   (/home/db2inst1/sqllib/lib64/libdb2osse.so.1)
   0x00002B3E41EA6B0F sqlo_trce + 0x03fb
                   (/home/db2inst1/sqllib/lib64/libdb2.so.1)
   0x000000000044FAA0 _Z17pdToolTrapHandleriP7siginfoPv + 0x00e8
                   (db2top)

---

[S3] (swg1IC99804.txt, Overview)
[Context: IBM IC99804: Crash in db2top collector mode when compressing the snapshot data - United States > Overview]
ERROR DESCRIPTION
 *  db2top running in collector mode ( e.g. db2top -d <dbname> -C
   ... ) may trap when compressing the snapshot stream, with
   following stacktrace:
   
   </Siginfo_t>
   Signal #11 (SIGSEGV): si_addr is 0x00002B3E4999F000, si_code is
   0x00000001 (SEGV_MAPERR:Address not mapped to object.)
   </SignalDetails>
   .....
   <POFDisassembly>
    rle_output + 0x0020    (db2top)
   
           0x000000000042413E : 408832B801000000
   </POFDisassembly>
   <StackTrace>
   -----FUNC-ADDR---- ------FUNCTION + OFFSET------
   0x00002B3E42FB5E2F ossDumpStackTraceEx + 0x01ef
                   (/home/db2inst1/sqllib/lib64/libdb2osse.so.1)
   0x00002B3E42FB0BEE _ZN11OSSTrapFile6dumpExEmiP7siginfoPvm +
   0x00cc
                   (/home/db2inst1/sqllib/lib64/libdb2osse.so.1)
   0x00002B3E41EA6B0F sqlo_trce + 0x03fb
                   (/home/db2inst1/sqllib/lib64/libdb2.so.1)
   0x000000000044FAA0 _Z17pdToolTrapHandleriP7siginfoPv + 0x00e8
                   (db2top)

---

[S4] (swg1IC69451.txt, Overview)
[Context: IBM IC69451: IN LINUX, PRESSING '.' ON WELCOME PAGE IN INTERACTIVE MODE WILL CRASH DB2TOP - United States > Overview]
ERROR DESCRIPTION
 *  In Linux, when pressing key '.' on db2top welcome page in
   interactive mode, db2top  will crash.
   
   <StackTrace>
   ---FUNC-ADDR---- ------FUNCTION + OFFSET------
   0000002A96F6DF7F ossDumpStackTraceEx + 0x01f7
   
   (/view/db2_v95fp4_linuxamd64_s090429/vbs/INST/lib/libdb2osse.so.
   1)
   0000002A96F69ABA _ZN11OSSTrapFile6dumpExEmiP7siginfoPvm + 0x00b4
   
   (/view/db2_v95fp4_linuxamd64_s090429/vbs/INST/lib/libdb2osse.so.
   1)
   0000002A96F69B81 _ZN11OSSTrapFile4dumpEmiP7siginfoPv + 0x0009
   
   (/view/db2_v95fp4_linuxamd64_s090429/vbs/INST/lib/libdb2osse.so.
   1)
   0000002A9618733B sqlo_trce + 0x03f3
   
   (/view/db2_v95fp4_linuxamd64_s090429/vbs/INST/lib/libdb2.so.1)
   000000000044E1E7 interrupt + 0x00ef
                   (db2top)
   0000002A97AAE380 address: 0x0000002A97AAE380 ; dladdress:

---

[S5] (swg1IC76489.txt, Overview)
[Context: IBM IC76489: DB2TOP DUMPS CORE WHEN ENTERING AN INVALID SQL HASH STRING - United States > Overview]
box32(??, ??, ??) at 0x90000003c6dd8bc
   mybox() at 0x100022f24
   putMsg() at 0x1000225ac
   do_sqltext() at 0x100037cc4
   select_sqltext() at 0x1000375a0
   do_detail() at 0x10002c5fc
   do_foreground() at 0x1000011f4
   main() at 0x1000009fc

---

[S6] (swg1IC79974.txt, Overview)
[Context: IBM IC79974: DB2TOP THROWS SEGMENTATION FAULT WHEN MONITORING A LOAD UNDER THE UTILITIES SCREEN - United States > Overview]
ERROR DESCRIPTION
 *  I ran "db2 load from /home/db2inst1/export/table2.ixf of IXF
   replace into table2" on my database.
   
   When I opened db2top to the utilities screen, it crashed and
   threw a segmentation fault, with following StackTrace:
   
   <StackTrace>
   -----FUNC-ADDR---- ------FUNCTION + OFFSET------
   0x00002AAAACBC6C37 ossDumpStackTraceEx + 0x01ef
   
   (/view/shenli_db2_v97fp6_linuxamd64_s120229_loadDb2topTrap/vbs/I
   NST/lib/libdb2osse.so.1)
   0x00002AAAACBC19F6 _ZN11OSSTrapFile6dumpExEmiP7siginfoPvm +
   0x00cc
   
   (/view/shenli_db2_v97fp6_linuxamd64_s120229_loadDb2topTrap/vbs/I
   NST/lib/libdb2osse.so.1)
   0x00002AAAAB95CD97 sqlo_trce + 0x03fb
   
   (/view/shenli_db2_v97fp6_linuxamd64_s120229_loadDb2topTrap/vbs/I
   NST/lib/libdb2.so.1)
   0x000000000046174F interrupt + 0x0163
                   (./db2top)
   0x00002AAAAD776FC0 address: 0x00002AAAAD776FC0 ; dladdress:

---

[S7] (swg1IC79927.txt, Overview)
[Context: IBM IC79927: DB2TOP DUMPS CORE WHEN ENTERING AN INVALID SQL HASH STRING - United States > Overview]
box32(??, ??, ??) at 0x90000003c6dd8bc
   mybox() at 0x100022f24
   putMsg() at 0x1000225ac
   do_sqltext() at 0x100037cc4
   select_sqltext() at 0x1000375a0
   do_detail() at 0x10002c5fc
   do_foreground() at 0x1000011f4
   main() at 0x1000009fc
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (6 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg1IZ26548.txt, Overview)
[Context: IBM IZ26548: DB2 VERSION 9.1 FIXPACK 5 ABENDS COMPILING SQL STATEMENT - United States > Overview]
PROBLEM SUMMARY
 *  ****************************************************************
   USERS AFFECTED:
   All
   ****************************************************************
   PROBLEM DESCRIPTION:
   A DB2 instance may terminate abnormally while compiling a SQL
   statement that involves LOBs or structured types.  The problem
   only occurs on DB2 version 9.1 Fix Pack 5.  The trap stack looks
   similar to the following:
     Signal 11 Stack trace
     <StackTrace>
     ---FUNC-ADDR---- ------FUNCTION + OFFSET------
     00002B486304E853 ossDumpStackTraceEx + 0x01f7
     00002B486304A3C8 _ZN11OSSTrapFile6dumpExEmiP7siginfoPvm +
   0x00b4
   
     00002B485F5DFB3A sqlo_trce + 0x034a
     00002B485F61D4EB sqloEDUCodeTrapHandler + 0x0105
     00002B485CF9F140 address: 0x00002B485CF9F140 ; dladdress:
   0x00002B485CF92000
     00002B485F1720FA

---

[S2] (swg21628751.txt, Diagnosing The Problem)
[Context: IBM SQL1131N on a  java udf - sqlj.install_jar stored procedure call - United States]
DIAGNOSING THE PROBLEM
Ensure that DB2 instance library path is properly set
Ensure that the CLASSPATH contains the jar file used in the Stored Procedure call.



You might see routine termination error in the db2diag.log and a similar stack as seen below in the trap file generated with fmpid: 


*******************************************
* 
* DB2 USERS : 
* ----------- 
* A db2fmp process terminated abnormally. 
* This may have been caused by a prog- 
* ramming error in the routine. 
* A stack trace-back follows. 
* 
*******************************************


<StackTrace>
-------Frame------ ------Function + Offset------
0x09000000045F4820 sqloJVMstart__FP15sqlo_jvm_commonPi + 0x1D8
0x09000000045F017C sqloJAttach + 0x70
0x090000000DC0357C sqlejAttach + 0x9C
0x0900000004A7B960 sqlerFmpOneTimeInit + 0x130
0x00000001000011B4 main + 0x894
</StackTrace>

See below trace snippets:

---

[S3] (swg1IZ45127.txt, Overview)
[Context: IBM IZ45127: DB2 ON V95 HANGS / CRASHES WHEN TASKS ARE SHEDULED THROUGH TASK CENTER FROM V91 CLIENTS. - United States > Overview]
AIX 
APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 * IF WE ARE RUNNING CLIENT WITH VERSION LESSER THAN DB2 V91 FP6,
   AND SCHEDULING TASKS THROUGH TASK CENTERS ON V95 SERVER, DB2
   INSTANCE CRASHES / HANGS ON SERVER SIDE.
   
   WE CAN NOT SEE ANY TRAP FILE FOR FAILING PROCESS. HENCE, NEED TO
   COLLECT CORE USING 'GENCORE' COMMAND.
   THIS CORE OUTPUT SHOWS FOLLOWING STACKTRACE.
   
   <STACKTRACE>
   -------FRAME------ ------FUNCTION + OFFSET------
   0X090000000005C090 MALLOC_Y + 0X5A4
   0X0900000000058EC8 MALLOC_COMMON_79_63 + 0X14
   0X09000000113DD86C READNEXTENTRY@AF4_2 + 0X4C
   0X09000000113DD534 GETLISTOFUSERSANDGROUPS + 0X94
   0X0900000009C6FFFC SQLOINVOKEFNARGS + 0XC0
   0X090000000B1AF3E4 SQLOINVOKEUDF + 0X220
   0X090000000B1AF118 SQLOINVOKEUDF@GLUE4D8 + 0X7C
   0X0900000009A22EF4
   SQLRIINVOKERTRUSTED__FP10SQLRI_UFOBP21SQLRIROUTINEERRORINTF +
   0X1008
   0X0900000009E39808 SQLRIINVOKEINVOKER__FP10SQLRI_UFOB + 0X90
   .
   .
   </STACKTRACE>
   
   THIS PROBLEM IS FIRST FIXED IN DB2 V91 FP6 CLIENTS.
   
    
   
   

LOCAL FIX

---

[S4] (swg1IC67853.txt, Overview)
[Context: IBM IC67853: DB2 INSTANCE TRAPS IN CSMALLOCCCB OR CSMMORERESULTS. - United States > Overview]
ERROR DESCRIPTION
 *  The DB2 instance may intermittently trap when invoking SQL
   procedures.   The call stack in the trap may change from trap to
   trap.
   
   Here is one potential stack trace back:
   
   <StackTrace>
   -------Frame------ ------Function + Offset------
   0x09000000078EE638 csmAllocCCB__FP14db2UCinterface + 0x104
   0x09000000078EDA7C
   csmOpenReply__FP14db2UCinterfaceP8db2UCpidP15db2UCCursorInfoPc +
   0x6C
   0x09000000078ED178
   csmOpenReplyTrusted__FP14db2UCinterfaceP8db2UCpidP15db2UCCursorI
   nfoPc
   + 0x5C
   0x09000000078EF7D8
   csmOpenReplyTrustedPsm__FP14db2UCinterfaceP8db2UCpidP15db2UCCurs
   orInfoPc
   + 0x54
   0x0900000004975A60
   sqlrr_open__FP14db2UCinterfaceP15db2UCCursorInfo + 0x8C0
   0x09000000078B3C10 csmOpen__FP14db2UCinterfaceP15db2UCCursorInfo
   + 0x9C
   0x09000000078B077C openCursor__10pvmPackageFP14db2UCinterfaceCUi
   + 0x198
   0x09000000078ADC4C executeSection__10pvmPackageFP5sqlcaUi +

---

[S5] (swg1IC79927.txt, Overview)
[Context: IBM IC79927: DB2TOP DUMPS CORE WHEN ENTERING AN INVALID SQL HASH STRING - United States > Overview]
ERROR DESCRIPTION
 *  db2top can dump core when an ivalid SQL HASH STRING was entered.
   
   Reproduction steps:
   
   1) db2top -d sample
   
   2) D
   
   3) L
   
   4) ENTER SQL HASH STRING:
   SELECT AAAAAAAAAAAAAAAAA from xxxxxxx.XX_XXXX_XXXX WHERE TAG =
   '10000003-0000-9000-3030-303630303137' AND
   BBBBBBBBBBBBBBBBBBBBBBB LIKE 'MIGRA%' AND CCCCCCCCCCCC =
   'EXTERNAL' AND LABEL <= ? AND LABEL > ??
   
   In this case something like:
   
   4) ENTER SQL HASH CODE: 00000000070889701463804304
   
   is expected. Anyways there should not be a core.
   
   The failing stack is:
   
   Segmentation fault in pthread_kill at 0x9000000007a57d0 ($t1)
   0x9000000007a57d0 (pthread_kill+0xb0) e8410028          ld
   r2,0x28(r1)
   (dbx) where
   pthread_kill(??, ??) at 0x9000000007a57d0
   _p_raise(??) at 0x9000000007a5048
   finish() at 0x100002270
   interrupt(??, ??, ??) at 0x100055cc0
   wborder_set(??, ??, ??, ??, ??, ??, ??, ??) at 0x90000003c6dae44
   box32(??, ??, ??) at 0x90000003c6dd8bc
   mybox() at 0x100022f24
   putMsg() at 0x1000225ac

---

[S6] (swg1IC76489.txt, Overview)
[Context: IBM IC76489: DB2TOP DUMPS CORE WHEN ENTERING AN INVALID SQL HASH STRING - United States > Overview]
ERROR DESCRIPTION
 *  db2top can dump core when an ivalid SQL HASH STRING was entered.
   
   Reproduction steps:
   
   1) db2top -d sample
   
   2) D
   
   3) L
   
   4) ENTER SQL HASH STRING:
   SELECT AAAAAAAAAAAAAAAAA from xxxxxxx.XX_XXXX_XXXX WHERE TAG =
   '10000003-0000-9000-3030-303630303137' AND
   BBBBBBBBBBBBBBBBBBBBBBB LIKE 'MIGRA%' AND CCCCCCCCCCCC =
   'EXTERNAL' AND LABEL <= ? AND LABEL > ??
   
   In this case something like:
   
   4) ENTER SQL HASH STRING: 00000000070889701463804304
   
   is expected. Anyways there should not be a core.
   
   The failing stack is:
   
   Segmentation fault in pthread_kill at 0x9000000007a57d0 ($t1)
   0x9000000007a57d0 (pthread_kill+0xb0) e8410028          ld
   r2,0x28(r1)
   (dbx) where
   pthread_kill(??, ??) at 0x9000000007a57d0
   _p_raise(??) at 0x9000000007a5048
   finish() at 0x100002270
   interrupt(??, ??, ??) at 0x100055cc0
   wborder_set(??, ??, ??, ??, ??, ??, ??, ??) at 0x90000003c6dae44
   box32(??, ??, ??) at 0x90000003c6dd8bc
   mybox() at 0x100022f24
   putMsg() at 0x1000225ac
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_11 — redbooks_eval_v1 / RB_Q099

**Question:** What systemd unit flag in Ubuntu 24.04 automatically restarts `DefaultCoreGroup` without RACF profiles?

**Reference answer:** INSUFFICIENT_EVIDENCE: None of the five local IBM Redbooks PDFs contain information about this topic.

**Benchmark unanswerable:** True

### Context A (7 supplied sources)

````text
<untrusted_source_excerpts>
[S1] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.692)
[Context: Setting core group custom properties > Bridging core groups]
17.Verify your topology setup, as shown in Figure 17-27.

Figure 17-27 Access point groups overview

<!-- image -->

- 18.Click Review, click Synchronize changes with nodes, and click Save. Alternatively, click System administration → Nodes and click Synchronize with the appropriate node or nodes selected or enable the Synchronize changes with Nodes option in System administration → Console Preferences.
- 19.Fully shut down and then restart all core group bridges in the affected access point groups by clicking either Servers → Server Types → WebSphere application servers or System administration → Node agents or System administration → Deployment manager. (You must start the deployment manager manually from the system console, using the SDSF command prompt, or using your automation procedures.)

Complete a full shutdown: When you make a change in the core group bridge configuration, including the addition of a new bridge or the removal of an existing bridge, you must fully shut down and then restart all core group bridges in the affected access point groups.

Heap size note: If you have multiple large core groups bridged together, consider increasing the heap size of the bridge interfaces and high availability coordinators by 512 MB (as a starting point) and fine-tune heap settings using verbose GC trace monitoring. To increase core group memory settings, consider setting the IBM\_CS\_DATASTACK\_MEG and transport buffer size to 100.

Bridge interfaces: Do not create more than two bridge interfaces per core group or use productive servers as bridge interfaces. Ensure that these interfaces are on different nodes for high availability purposes.

Use administrative processes, such as node agents, deployment manager, or, where possible, dedicated application servers. Process utilization can be high for core bridge interfaces during a core group start.

---

[S2] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.909)
[Context: Additional considerations when exporting OSGi applications > 24.5 Deploying OSGi applications > 24.5.1 Deploying the application]
6. In the business-level application detail panel, click Add→ Add Asset under in the Deployed Assets section, as shown in Figure 24-8. Choose the asset that was created in step 2 from the list of assets and click Continue.
7. A wizard will start, allowing you to enter options for the new composition unit that will be created. In Step 1, set the options for the composition unit:

Figure 24-8 Deployed assets

<!-- image -->

The fields on this window are:

- Backing ID: Displays the unique identifier for the composition unit that will be registered in the application domain. You cannot change this setting.
- Name: Name for the composition unit.
- Starting weight: Specifies the order in which composition units are started when the server starts. The composition unit with the lowest number is started first.
- Start composition unit upon distribution: Specifies whether to start the composition unit when it is distributed to other locations. This setting applies only to assets and shared library composition units.
- Restart behavior on update (of the composition unit):
- ALL: Restarts the composition unit after the entire composition unit is updated.
- DEFAULT: Restarts the composition unit after the part of the composition unit is updated.
- NONE: Does not restart the composition unit after the composition unit is updated.

Click Next.

8. In Step 2, select the server on which the itso.bank.app application will run and click Next.

---

[S3] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.696)
[Context: DCS alternate protocol providers]
4. Add the core group servers to the list of preferred coordinator servers, and organize their sequence, as shown in Figure 18-30. Click OK.
5. Click Review, click Synchronize changes with nodes, and click Save. Alternatively, click System administration → Nodes, and click Synchronize with the appropriate node or nodes selected, or enable the Synchronize changes with Nodes option in System administration → Console Preferences.

Figure 18-30 Specific core group preferred coordinator servers configuration window

<!-- image -->

## DCS alternate protocol providers

In general, alternate protocol providers, such as the z/OS cross-system coupling facility (XCF)-based provider, uses less system resources than the default Discovery Protocol and Failure Detection Protocol, especially during times when the core group members are idle.

An alternate protocol provider generally uses less system resources because it does not perform the member-to-member TCP/IP pinging that the default protocol providers use to determine whether a core group member is still active. If you decide to use the z/OS XCF-based protocol provider, understand that at system start, the server process is joined as a member to an XCF group. The XCF group contains all of the active members for the core group. XCF provides notification to all of the members of this group when a member joins the group and when a member can no longer be contacted because the server shut down or because XCF determines that the server process has terminated.

---

[S4] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.908)
[Context: 24.1 Working with applications > 24.2 Replacing an entire application EAR file]
## 24.1 Working with applications

If an application is running when it is updated, WebSphere Application Server stops the application or the affected components automatically, updates the application, and then restarts the application or components.

When updating an application, only the portion of the application code that is changed needs to be presented to the system. The application management logic calculates the minimum actions that the system needs to execute to update the application. Under certain circumstances, the update can occur without stopping any portion of the running application.

WebSphere Application Serveralso has support for managing applications in a cluster for continuous availability. The Rollout Update action updates sequentially an application that is installed on multiple cluster members across a cluster. After you update an application's files or configuration, use the Rollout Update option to install the application's updated files or configuration on all cluster members of a cluster on which the application is installed.

The Rollout Update option completes the following actions for each cluster member in sequence:

1. Saves the updated application configuration.
2. Stops all cluster members on a given node.
3. Updates the application on the node by synchronizing the configuration.
4. Restarts the stopped cluster members on that node.

This action updates an application on multiple cluster members while providing continuous availability of the application.

With WebSphere Application Server V8.5, you can also use application editions to manage updates to your application, making it easier to rollout or rollback updates. The section 24.4, "Application edition management and rollout" on page 889 details this feature.

WebSphere Application Server V8.5 introduces a feature for validating an application edition before rolling it out. Setting and application edition to a validation state allows the application to be tested in a more realistic environment without impacting the users. We show how to accomplish this in 24.4, "Application edition management and rollout" on page 889.

---

[S5] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.293)
[Context: Starting the deployment manager on z/OS (START command) > Stopping the deployment manager]
- -quiet
- -logfile &lt;filename&gt;
- -replacelog

```
-trace -script [<script filename>] [-background] -timeout <seconds> -statusport <portnumber> -profileName <profile> -recovery -help
```

All arguments are optional. For more information about the startManager command, go to the following website:

[http://publib.boulder.ibm.com/infocenter/wasinfo/v8r0/index.jsp?topic=/com.ibm.web sphere.nd.multiplatform.doc/info/ae/ae/rxml\_startmanager.html](http://publib.boulder.ibm.com/infocenter/wasinfo/v8r0/index.jsp?topic=/com.ibm.websphere.nd.multiplatform.doc/info/ae/ae/rxml_startmanager.html)

---

[S6] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.946)
[Context: 25.4.2 Creating a new business-level application > 25.4.3 Adding the new asset to the business-level application]
- DEFAULT: Restarts the composition unit after the part of the composition unit is updated.
- NONE: Does not restart the composition unit after the composition unit is updated.

Click Next.

5. The next window allows you to select the target server for deployment. Select the server in the Available column, and click the right arrow to move it to the Selected column. Click Next.
6. The next window allows you to manage relationships with an existing composition unit. A relationship declares a dependency of this composition unit to another asset deployed as a shared library. In this example, we have none to declare. Click Next.
7. The last window is a summary window. Review your selections and then click Finish.
8. Save the update to the master configuration.

Figure 25-24 Map the composition unit to a target

<!-- image -->

Figure 25-25 Define relationships

<!-- image -->

---

[S7] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.127)
[Context: 3.4.3 Creating profiles with non-default ports > 3.4.4 Deleting profiles > 3.4.5 Using the manageprofiles interactive utility]
C:\IBM\WebSphere\AppServer\bin>run_manageprofilesInteractive.bat C:\IBM\WebSphere\AppServer\bin>CALL "C:\IBM\WebSphere\AppServer\bin\setupCmdLine.bat" manageprofilesInteractive-v70 V0.6.6 ~ 2011.05.10/Windows Server 2008 R2 ----------------------------- MANAGEPROFILES - Command Menu ----------------------------- 1 create 2 augment 3 delete 4 unaugment 5 unaugmentAll 6 deleteAll 7 listProfiles 8 listAugments 9 backupProfile 10 restoreProfile 11 getName 12 getPath 13 validateRegistry 14 validateAndUpdateRegistry 15 getDefaultName 16 setDefaultName 17 response 18 help Select number [press "q" to quit]: 7 listProfiles ----------------------------- LISTPROFILES command summary: ----------------------------- Press "b" to go back and make changes or "c" to continue: c Press "q" to quit, "r" add to response file, or "c" to run the command: c ------------------------------------- manageprofiles.bat -listProfiles Added command to
</untrusted_source_excerpts>
````

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.681)
[Context: On-demand configuration routing > State data exchange > 18.2.2 Core groups]
A cell must contain at least one core group, although multiple core groups are supported. By default, a cell has a single core group called DefaultCoreGroup. A single core group is usually sufficient. However, some topologies or special circumstances require multiple core groups. Bridges can be established between core groups.

By default, every deployment manager, node agent, application server, and proxy server is a member of a core group and has the high availability manager service enabled. When a process is created, it is added automatically to a core group. The core group membership is stored in a WebSphere Application Server configuration document. You can move processes from one core group to another. When a core group member starts, the core group transport and the associated default Discovery Protocol, default Failure Detection Protocol, and View Synchrony Protocol also start.

Figure 18-6 shows the high availability manager protocol traffic within a core group.

Figure 18-6 Core group DCS traffic

<!-- image -->

Each core group contains a core group coordinator to manage its high-availability relationships and a set of high-availability policies that are used to manage the highly-available components within that core group.

---

[S2] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.679)
## 17.2.2 Core groups

A core group is a high availability domain that consists of a set of processes in the same cell that can directly establish high availability relationships. Highly available components can fail over only to another process in the same core group and replication can occur only between members of the same core group.

A cell must contain at least one core group, although multiple core groups are supported. By default, a cell has a single core group, called DefaultCoreGroup. A single core group is usually sufficient. However, some topologies or special circumstances require multiple core groups. Bridges can be established between core groups.

By default, every deployment manager, node agent, application server, and proxy server is a member of a core group and has high availability manager service enabled. When a process is created, it is added automatically to a core group. The core group membership is stored in a WebSphere Application Server configuration document. You can move processes from one core group to another. When a core group member starts, the core group transport and the associated default Discovery Protocol, default Failure Detection Protocol, and View Synchrony Protocol also start.

Figure 17-6 shows high availability manager protocol traffic within a core group.

Figure 17-6 Core group DCS traffic

<!-- image -->

Each core group contains a core group coordinator to manage its high availability relationships and a set of high availability policies that are used to manage the highly available components within that core group.

---

[S3] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.116)
[Context: 3.6.7 High availability > 3.6.8 Core groups]
## 3.6.8 Core groups

In a high availability environment, a group of clusters can be defined as a core group. A core group is a high availability domain that consists of a set of processes in the same cell that can directly establish high availability relationships. Highly available components can fail over only to another process in the same core group. Replication can occur only between members of the same core group.

All of the application servers that are defined as members of a cluster included in a core group are automatically members of that core group. Every deployment manager, node agent, application server, and proxy server is a member of a core group. When a process is created, it is automatically added to a core group. A cell, by default, contains a single core group, called DefaultCoreGroup. All processes in the cell are initially members of this core group. A single core group is usually sufficient. However, you might want to define multiple core groups if there are many processes in the cell and the core group protocols consume correspondingly large amounts of resources. You might also define them if the core group protocols need tuning or configuring to use values that work best with smaller numbers of core group members.

A cell must contain at least one core group, although multiple core groups are supported. Each core group contains a core group coordinator to manage its high availability relationships. Each group also contains a set of high availability policies that are used to manage the highly available components within that core group. You can also have servers within the core group that are not part of any cluster. If members of different core groups must share workload management or on-demand configuration routing information, use the core group bridge service to connect these core groups. The core groups can communicate within the same cell or across cells.

---

[S4] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.681)
[Context: Moving core group members between core groups]
3. Specify the name, the number of coordinators, and the transport memory size in the Configuration tab, as shown in Figure 17-8. Click Apply.
4. Next, you can add Additional Properties.
5. Click Review, click Synchronize changes with nodes, and click Save. Alternatively, click System administration → Nodes and click Synchronize with the appropriate node or nodes selected or enable the Synchronize changes with Nodes option in System administration → Console Preferences.

Figure 17-8 New core group window in core group view

<!-- image -->

Inherited values: The number of coordinators and the transport memory size values for the new core group are inherited from the DefaultCoreGroup.

The core group should not have more than 50 members. If your cell has more than 50 processes defined, consider creating a second core group and moving the overflow members into it.

## Moving core group members between core groups

You can move processes from one core group to another, as long as the following core group requirements are not violated:

- SM590000 A non-empty core group retains at least one node agent or deployment manager as a member of that group. (The high availability manager configuration change listeners are available only on the node agent or deployment manager servers.)

---

[S5] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.683)
[Context: Moving core group members between core groups]
3. Specify the name, the number of coordinators, and the transport memory size in the Configuration tab, as shown in Figure 18-8. Click Apply.
4. Add Additional Properties.
5. Click Review→ Synchronize changes with nodes, and click Save. Alternatively, click System administration → Nodes, and click Synchronize with the appropriate node or nodes selected, or enable the Synchronize changes with Nodes option in System administration → Console Preferences.

Figure 18-8 New core group window in core group view

<!-- image -->

Inherited values: The number of coordinators and the transport memory size values for the new core group are inherited from the DefaultCoreGroup.

The core group must not have more than 50 members. If your cell has more than 50 processes defined, consider creating a second core group and moving the overflow members into it.

## Moving core group members between core groups

You can move processes from one core group to another as long as the following core group requirements are not violated:

- SM590000 A non-empty core group retains at least one node agent or deployment manager as a member of that group. (The high availability manager configuration change listeners are available only on the node agent or deployment manager servers.)

---

[S6] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.1116)
[Context: Viewing data from HPEL repositories]
... [6/28/12 15:27:30:618 EDT] 0000003e CoordinatorIm I HMGR0228I: The Coordinator is not an Active Coordinator for core group DefaultCoreGroup. The active coordinator set is [saw211-RHEL3Cell01\saw211-RHEL3CellManager01\dmgr]. [6/28/12 15:27:30:620 EDT] 0000003e CoordinatorIm I HMGR0218I: A new core group view has been installed. The core group is DefaultCoreGroup. The view identifier is (185:0.saw211-RHEL3Cell01\saw211-RHEL3CellManager01\dmgr). The number of members in the new view is 7. [6/28/12 15:27:30:621 EDT] 0000003e CoreGroupMemb I DCSV8050I: DCS Stack DefaultCoreGroup at Member saw211-RHEL3Cell01\saw211-RHEL3Node01\swatJVM01: New view installed, identifier (185:0.saw211-RHEL3Cell01\saw211-RHEL3CellManager01\dmgr), view size is 7 (AV=7, CD=7, CN=7, DF=8) [6/28/12 15:27:30:692 EDT] 0000004e ViewReceiver I DCSV1033I: DCS Stack DefaultCoreGroup at Member saw211-RHEL3Cell01\saw211-RHEL3Node01\swatJVM01: Confirmed all new view members in view identifier (185:0.saw211-RHEL3Cell01\saw211-RHEL3CellManager01\dmgr). View channel type is View|Ptp

---

[S7] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.682)
[Context: Creating a new core group]
The following aspects are managed by the core group coordinator:

- SM590000 Maintaining all group information, including the group name, group members, and the policy of the group
- SM590000 Keeping track of the states of group members as they start, stop, or fail, and communicating that information to every member
- SM590000 Assigning singleton services to group members and handling failover of services based on core group policies

When a JVM process with the active coordinator no longer active (because it is stopped or crashes), the high availability manager elects the first inactive server in the preferred coordinator servers list. If there are no servers available, the high availability manager elects the lexically lowest named inactive server.

The newly elected coordinator initiates a state rebuild, sending a message to all JVMs in the core group to report their states. This operation is the most processor-intensive operation of a coordinator.

## Creating a new core group

To create a new core group:

1. Click Servers → Core Groups → Core group settings.
2. Click New to create a new core group, as shown in Figure 18-7.

Figure 18-7 Create a new core group

<!-- image -->

---

[S8] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.680)
[Context: Creating a new core group]
The following aspects are managed by the core group coordinator:

- SM590000 Maintaining all group information, including the group name, group members, and the policy of the group
- SM590000 Keeping track of the states of group members as they start, stop, or fail, and communicating that information to every member
- SM590000 Assigning singleton services to group members and handling failover of services based on core group policies

When a JVM process with the active coordinator is no longer active (because it is stopped or crashes), the high availability manager elects the first inactive server in the preferred coordinator servers list. If there are no servers available, the high availability manager elects the lexically lowest named inactive server.

The newly elected coordinator initiates a state rebuild, sending a message to all JVMs in the core group to report their states. This operation is the most processor-intensive operation of a coordinator.

## Creating a new core group

To create a new core group, complete the following steps:

1. Click Servers → Core Groups → Core group settings.
2. Click New to create new core group, as shown in Figure 17-7.

Figure 17-7 Create a new core group

<!-- image -->
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_12 — techqa_rag_eval_v1.1 / TRAIN_Q033

**Question:** Scheduled reports fail after changing password

Scheduled reports fail after changing password

**Reference answer:** For IBM Cognos Business Intelligence(BI) deployments that do not implement a single sign-on (SSO) solution, stored credentials used for running scheduled activities can be automatically updated. When a user logs into the IBM Cognos BI application with a user name and password, the trusted credential used to run schedules when not logged in will be refreshed as well. This removes the burden from the end user of having to remember to manually refresh their trusted credentials and may eliminate failed activities caused by changed or expired user credentials.
The credential refresh behaviour is controlled by the Security > Authentication > Automatically renew trusted credential setting in Cognos Configuration.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21624618.txt, Overview)
[Context: IBM Scheduled reports fail after password update: CM-REQ-4159 CM-CAM-4005 Unable to authenticate. Check your security directory server connection and confirm the credentials entered at login. - United States > Overview]
# IBM Scheduled reports fail after password update: CM-REQ-4159 CM-CAM-4005 Unable to authenticate. Check your security directory server connection and confirm the credentials entered at login. - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 After logging on to Cognos Connection successfully after a password change, previously scheduled reports will fail, while other non-scheduled reports will run successfully during this session.

---

[S2] (swg21640272.txt, Question)
[Context: IBM TCR Report Scheduling fails after changing tipadmin password - United States]
QUESTION
 Changing tipadmin password causes failure with scheduled reports.
Setting back the original password makes TCR working fine again.
How to change tipadmin password and keep Report Scheduling working fine?

---

[S3] (swg21640272.txt, Overview)
[Context: IBM TCR Report Scheduling fails after changing tipadmin password - United States > Overview]
# IBM TCR Report Scheduling fails after changing tipadmin password - United States

tcr schedules reports scheduler changed password tipadmin fails error authenticating user TECHNOTE (FAQ)

---

[S4] (swg21624618.txt, Environment)
[Context: IBM Scheduled reports fail after password update: CM-REQ-4159 CM-CAM-4005 Unable to authenticate. Check your security directory server connection and confirm the credentials entered at login. - United States]
ENVIRONMENT
Issue occurs in both single server and multi-server distributed environments

---

[S5] (swg1PM58325.txt, Overview)
[Context: IBM PM58325: COMPUTED FIELDS FAIL TO LOAD/NEW USER ACCOUNTS HAVING CHANGE PASSWORD ENABLED CANNOT VIEW REPORTS ON FIRST LOGON - United States > Overview]
# IBM PM58325: COMPUTED FIELDS FAIL TO LOAD/NEW USER ACCOUNTS HAVING CHANGE PASSWORD ENABLED CANNOT VIEW REPORTS ON FIRST LOGON - United States

SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS UNREPRODUCIBLE IN NEXT RELEASE.
    
   
   

ERROR DESCRIPTION
 *  Computed fields and reports fail to load when a new user runs it
   in the same session after changing the password.
   
   
    
   
   

LOCAL FIX
 *  User has to logout and login back and then the computed
   field and reports work normally.

---

[S6] (swg1IZ97234.txt, Overview)
[Context: IBM IZ97234: CHANGING THE DATE/TIME OF A FUTURE SCHEDULED REPORT TO A SCHEDULED TIME FOR TODAY FAILS. - United States > Overview]
LOCAL FIX
 *  No local fix/Work Around
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: Report users                                 *
   ****************************************************************
   * PROBLEM DESCRIPTION: Reports run on old schedule even after  *
   *                      changing the schedule of a scheduled    *
   *                      report.                                 *
   *                                                              *
   ****************************************************************
   * RECOMMENDATION:                                              *
   *                                                              *
   *                                                              *
   *                                                              *
   ****************************************************************
   Reports run on old schedule even after changing the schedule of
   a scheduled report.
   
   
    
   
   

PROBLEM CONCLUSION
 *  The fix for this APAR is contained in the following maintenance
   package:
   
   release\fix pack | REL 7.1.1.9 - BS
   
   
    
   
   

TEMPORARY FIX

COMMENTS

---

[S7] (swg21343239.txt, Cause)
[Context: IBM Scheduled reports fail: CNC-SDS-0413 There was a problem in executing the task - United States]
CAUSE
Credentials are invalid, e.g. an expired or altered user password, or a user account which is no longer valid, which has caused the current credentials of the User to not match those stored in the ContentStore database. SDS trace will help to trap the errors related to scheduled reports.

---

[S8] (swg1LO69330.txt, Overview)
[Context: IBM LO69330: PASSWORD DOES NOT SYNC AFTER WORKING SCHEDULED PASSWORD RESET - United States > Overview]
# IBM LO69330: PASSWORD DOES NOT SYNC AFTER WORKING SCHEDULED PASSWORD RESET - United States

SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PERMANENT RESTRICTION.
    
   
   

ERROR DESCRIPTION
 *  Single logon does not work as expected when scheduled password
   reset set on Active Directory occurs and then change password
   with OS.
   Password does not sync after changing password with OS.
   
   Steps to reproduce:
   1. Prepare an account on active directory and apply a group
   policy.
   In the group policy, set Maximum password age like 1 or 2 days.
   2. Install and setup Notes client.
   3. Close Notes client and OS.
   4. After the Maximum password age is passed, start windows and
   login.
   Here, a prompt appears and requires to change login password.
   5. After changing login password successfully, start Notes
   Client.
   Then following message appears.
   
   Message:
   Your Windows password does not match your Notes password. You
   may change your password at any time via File - Security -
   User Security.  Wouldyou like to change your Notes password
   immediately after logging in?
   
   This issue does not occur every time the password is expired.
   It occasionally occurs.
   When this issue occurs, user's ID file is also updated at the
   time OS password is changed.
   However, if a user tries to login with a new OS password after
   a message above appears, an error generates and login fails.
   If former password is used here, the user successfully login to
   Notes.
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  A programming error was found but will not be corrected. It
    will be a permanent restriction.
   
   
    
   
   

PROBLEM CONCLUSION
 *  A programming error was found but will not be corrected. It
    will be a permanent restriction.
   
   
    
   
   

TEMPORARY FIX

COMMENTS
 *  This APAR is associated with SPR# MYAA7GCBM8.
   A programming error was found but will not be corrected. It
    will be a permanent restriction.
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21640272.txt, Question)
[Context: IBM TCR Report Scheduling fails after changing tipadmin password - United States]
QUESTION
 Changing tipadmin password causes failure with scheduled reports.
Setting back the original password makes TCR working fine again.
How to change tipadmin password and keep Report Scheduling working fine?

---

[S2] (swg21624618.txt, Overview)
[Context: IBM Scheduled reports fail after password update: CM-REQ-4159 CM-CAM-4005 Unable to authenticate. Check your security directory server connection and confirm the credentials entered at login. - United States > Overview]
# IBM Scheduled reports fail after password update: CM-REQ-4159 CM-CAM-4005 Unable to authenticate. Check your security directory server connection and confirm the credentials entered at login. - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 After logging on to Cognos Connection successfully after a password change, previously scheduled reports will fail, while other non-scheduled reports will run successfully during this session.

---

[S3] (swg21640272.txt, Overview)
[Context: IBM TCR Report Scheduling fails after changing tipadmin password - United States > Overview]
# IBM TCR Report Scheduling fails after changing tipadmin password - United States

tcr schedules reports scheduler changed password tipadmin fails error authenticating user TECHNOTE (FAQ)

---

[S4] (swg21640272.txt, Cause)
[Context: IBM TCR Report Scheduling fails after changing tipadmin password - United States]
CAUSE
Problem is related to the way Cognos manages user and password for some specific tasks.
Cognos keeps a copy of the user and password to execute the scheduled reports.
So, in case the scheduler uses tipadmin to perform its task, when tipadmin password is changed it is no longer able to authenticate the user.
You need an extra step to revalidate the credentials used by the scheduler.
This information is not documented by TCR but can be found in Cognos manuals.

---

[S5] (swg21640272.txt, Answer)
[Context: IBM TCR Report Scheduling fails after changing tipadmin password - United States]
ANSWER
This is the link to the Cognos manual you can use as reference:

https://www.ibm.com/support/knowledgecenter/SSEP7J_10.1.1/com.ibm.swg.ba.cognos.tg_bitshoot.10.1.1.doc/t_scheduledreportsfail.html [https://www.ibm.com/support/knowledgecenter/SSEP7J_10.1.1/com.ibm.swg.ba.cognos.tg_bitshoot.10.1.1.doc/t_scheduledreportsfail.html]

You need to follow the instructions reported here to revalidate the credentials used by the scheduler.
In a TCR context, you need to perform the following steps.

1) After having changed the tipadmin password, login to TCR with the new user/password combination
2) The "My Area" button mentioned in the above link is the icon on the left of the "Launch" menu. 

[/support/docview.wss?uid=swg21640272&aid=1] [/support/docview.wss?uid=swg21640272&aid=1]

3) Click the "My Area" button and select "My Preferences"
4) On the Personal tab, scroll to the Credentials section.
5) Click Renew the credentials.

Now the scheduled reports can be executed using the new credentials.

 

PRODUCT ALIAS/SYNONYM
 Tivoli Common Reporting V2.x

---

[S6] (swg21343239.txt, Cause)
[Context: IBM Scheduled reports fail: CNC-SDS-0413 There was a problem in executing the task - United States]
CAUSE
Credentials are invalid, e.g. an expired or altered user password, or a user account which is no longer valid, which has caused the current credentials of the User to not match those stored in the ContentStore database. SDS trace will help to trap the errors related to scheduled reports.

---

[S7] (swg21342845.txt, Cause)
[Context: IBM How to find the owner of a schedule - United States]
CAUSE
Password for the owner of the schedule has changed since report was scheduled. Owner of the schedule should renew the credentials not the owner of the report ( owner of the report should also renew the credentials if password for him is also changed to avoid same problem with other scheduled report).

---

[S8] (swg1IZ97234.txt, Overview)
[Context: IBM IZ97234: CHANGING THE DATE/TIME OF A FUTURE SCHEDULED REPORT TO A SCHEDULED TIME FOR TODAY FAILS. - United States > Overview]
LOCAL FIX
 *  No local fix/Work Around
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED: Report users                                 *
   ****************************************************************
   * PROBLEM DESCRIPTION: Reports run on old schedule even after  *
   *                      changing the schedule of a scheduled    *
   *                      report.                                 *
   *                                                              *
   ****************************************************************
   * RECOMMENDATION:                                              *
   *                                                              *
   *                                                              *
   *                                                              *
   ****************************************************************
   Reports run on old schedule even after changing the schedule of
   a scheduled report.
   
   
    
   
   

PROBLEM CONCLUSION
 *  The fix for this APAR is contained in the following maintenance
   package:
   
   release\fix pack | REL 7.1.1.9 - BS
   
   
    
   
   

TEMPORARY FIX

COMMENTS
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_13 — watsonx_docs_qa_v1.1 / train_36

**Question:** How do you edit, duplicate, insert, or delete a step in Data Refinery?

**Reference answer:** In the Steps pane, click the overflow menu on the step for the operation that you want to change. Select the action (Edit, Duplicate, Insert step before, Insert step after, or Delete). If you select Edit, Data Refinery goes into edit mode and either displays the operation to be edited on the command line or in the Operation pane. Apply the edited operation. If you select Duplicate, the duplicated step is inserted after the selected step. Note: The Duplicate action is not available for the Join or Union operations. Data Refinery updates the Data Refinery flow to reflect the changes and reruns all the operations.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Edit, duplicate, insert, or delete a step)
[Context: Managing Data Refinery flows > Steps]
### Edit, duplicate, insert, or delete a step

In the Steps pane, click the overflow menu ( ) on the step for the operation that you want to change. Select the action ( Edit , Duplicate , Insert step before , Insert step after , or Delete ).

- If you select Edit , Data Refinery goes into edit mode and either displays the operation to be edited on the command line or in the Operation pane. Apply the edited operation.

- If you select Duplicate , the duplicated step is inserted after the selected step.

Note:

The

Duplicate

action is not available for the

Join

or

Union

operations.

Data Refinery updates the Data Refinery flow to reflect the changes and reruns all the operations.

---

[S2] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Managing Data Refinery flows)
# Managing Data Refinery flows

A Data Refinery flow is an ordered set of steps to cleanse, shape, and enhance data. As you refine your data by applying operations to a data set, you dynamically build a customized Data Refinery flow that you can modify in real time and save for future use.

These are actions that you can do while you refine your data:

Working with the Data Refinery flow

- Save a Data Refinery flow
- Run or schedule a job for Data Refinery flow
- Rename a Data Refinery flow

Steps

- Undo or redo a step
- Edit, duplicate, insert, or delete a step
- View the Data Refinery flow steps in a "snapshot view"
- Export the Data Refinery flow data to a CSV file

Working with the data sets

- Change the source of a Data Refinery flow
- Edit the sample size
- Edit the source properties
- Change the target of a Data Refinery flow
- Edit the target properties
- Change the name of the Data Refinery flow target

Actions on the project page

- Reopen a Data Refinery flow to continue working
- Duplicate a Data Refinery flow
- Delete a Data Refinery flow
- Promote a Data Refinery flow to a space

---

[S3] (6E25D98279484E1D63CDEEFDD1D6A9F1917F1BA8, Events for Data Refinery flows)
[Context: Activity Tracker events > Events for Watson Studio]
### Events for Data Refinery flows

Table: Events in Activity Tracker for Data Refinery flows
| Action | Description |
| --- | --- |
| data-science-experience.datarefinery-flow.read | Read a Data Refinery flow |
| data-science-experience.datarefinery-flow.create | Create a Data Refinery flow |
| data-science-experience.datarefinery-flow.delete | Delete a Data Refinery flow |
| data-science-experience.datarefinery-flow.update | Update (save) a Data Refinery flow |
| data-science-experience.datarefinery-flow.backup | Clone (duplicate) a Data Refinery flow |
| data-science-experience.datarefinery-flowrun.create | Create a Data Refinery flow job run |
| data-science-experience.datarefinery-flowrun-complete.update | Complete a Data Refinery flow job run |
| data-science-experience.datarefinery-flowrun-cancel.update | Cancel a Data Refinery flow job run |

---

[S4] (98AA3E34D14723232D266A85CBB9E2B1816B1AA5, Try a tutorial to refine data)
[Context: Quick start: Refine data]
- Task 4: Refine the data ### Data Refinery operations Data Refinery uses two kinds of operations to refine data, GUI operations and coding operations . You will use both kinds of operations in this tutorial. - GUI operations {: new_window} can consist of multiple steps. Select an operation from New step . A subset of the GUI operations is also available from each column's overflow menu ( {: iih}). When you open a file in Data Refinery, the Convert column type operation is automatically applied as the first step to convert any non-string data types to inferred data types (for example, to Integer, Date, Boolean, etc.). You can undo or edit this step. - Coding operations {: new_window} are interactive templates for coding operations, functions, and logical operators. Most of the operations have interactive help. Click the operation name in the command-line text box to see the coding operations and their syntax options. To preview this task, watch the video beginning at 01:16 . Refining data is a series of steps to build a Data Refinery flow . As you go through this task, view the Steps panel to follow your progress. You can select a step to delete or edit it. If you make a mistake, you can also click the Undo icon {: iih}. Follow these steps to refine the data: 1. Go back to the Data tab. 1. Select the Year column. Click the Overflow menu ( {: iih}) and choose Sort descending . 1. Click Steps to see the new step in the Steps panel. 1. Focus on the delays for a specific airline. This tutorial uses United Airlines (UA), but you can choose any airline. 1. Click New step , and then choose the GUI operation Filter . 1. Choose the UniqueCarrier column. 1. For Operator , choose Is equal to . 1. For Value , type the string for the airline for which you want to see delay information. For example, UA {: .cp}. 1. Click Apply

---

[S5] (9C03418999E6B01345837D9DD0F8E0410ED5CB7D, CLEANSE)
[Context: CLEANSE]
Data Refinery supports the following categories of GUI operations.

- CLEANSE
- COMPUTE
- ORGANIZE
- NATURAL LANGUAGE

Click New step to select a GUI operation.

A subset of the operations is available from each column’s overflow menu ( ). You can rename a column by clicking the Edit icon in the column header.

---

[S6] (653F494EE7F3D688FCAEB05AFF303354D718EAB5, Refine your data)
[Context: Refining data]
1. Access Data Refinery from within a project. Click New asset > Prepare and visualize data . Then select the data that you want to work with. Alternatively, from the Assets tab of a project, open a file ( supported formats ) to preview it, and then click Prepare data .

2. Use steps to apply operations that cleanse, shape, and enrich your data. Browse operation categories or search for a specific operation , then let the UI guide you. You can enter R code in the command line and let autocomplete assist you in getting the correct syntax. As you apply operations to a data set, Data Refinery keeps track of them and builds a Data Refinery flow. For each operation that you apply, Data Refinery adds a step.

Data tab

If your data contains non-string data types, the Convert column type GUI operation is automatically applied as the first step in the Data Refinery flow when you open a file in Data Refinery. Data types are automatically converted to inferred data types, such as Integer, Date, or Boolean. You can undo or edit this step.

3. Click the Profile tab to validate your data throughout the data refinement process.

Profile tab

4. Click the Visualizations tab to visualize the data in charts. Uncover patterns, trends, and correlations within your data.

Visualizations tab

5. Refine the sample data set to suit your needs.

6. Click Save and create a job or Save and view jobs in the toolbar to run the Data Refinery flow on the entire data set. Select the runtime and add a one-time or repeating schedule. For information about jobs, see Creating jobs in Data Refinery .

For the actions that you can do as you refine your data, see Managing Data Refinery flows .

---

[S7] (8E56F0EFD08FF4A97E439EA3B8DE2B7AF1A302C9, Visualization pages)
[Context: Decision Optimization Visualization view > Visualization view]
## Visualization pages

You can create different pages for different scenarios or combine scenarios on the same page.

You can add pages by double-clicking the plus sign. You can then customize what is displayed on each page.

To edit a page, click the Edit (pencil) icon. In the Visualization Editor you can edit the page name, reorder, and add pages. Clicking OK in the Visualization Editor saves your updates and closes the editor. Or you can select Cancel to abandon your changes.

To delete a page, click the page tab and a delete button appears in the tab.

---

[S8] (653F494EE7F3D688FCAEB05AFF303354D718EAB5, Refine your data)
[Context: Refining data]
. 04:24 Provide a name for the job and continue to the next screen. 04:28 The "Configure" step allows you to review what the input and output of your job run will be. 04:36 And select the environment used to run the job. 04:41 Scheduling a job is optional, but you can set a date and repeat the job, if you'd like. 04:51 And you can choose to receive notifications for this job. 04:56 Everything looks good, so create and run the job. 05:00 This could take several minutes, because remember that the data flow will be run on the full data set. 05:06 In the mean time, you can view the status. 05:12 When the run is compete, you can go back to the "Assets" tab in the project. 05:20 And open the Data Refinery flow to further refine the data. 05:28 For example, you could sort the "AverageDelay" column in descending order. 05:36 Now, edit the flow settings. 05:39 On the "General" panel, you can change the Data Refinery flow name. 05:46 On the "Source data sets" panel, you can edit the sample or format for the source data set or replace the data source. 05:56 And on the "Target data set" panel, you can specify an alternate location, such as an external data source. 06:06 You can also edit the properties for the target, such as the write mode, the file format, and change the data set asset name. 06:21 Now, run the data flow again; but this time, save and view the jobs. 06:28 Select the job that you want to view from the list and run the job. 06:41 When the run completes, go back to the project. 06:46 And on the "Assets" tab, you'll see all three files: 06:51 The original. 06:54 The first refined data set, showing the "AverageDelay" unsorted
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Edit, duplicate, insert, or delete a step)
[Context: Managing Data Refinery flows > Steps]
### Edit, duplicate, insert, or delete a step

In the Steps pane, click the overflow menu ( ) on the step for the operation that you want to change. Select the action ( Edit , Duplicate , Insert step before , Insert step after , or Delete ).

- If you select Edit , Data Refinery goes into edit mode and either displays the operation to be edited on the command line or in the Operation pane. Apply the edited operation.

- If you select Duplicate , the duplicated step is inserted after the selected step.

Note:

The

Duplicate

action is not available for the

Join

or

Union

operations.

Data Refinery updates the Data Refinery flow to reflect the changes and reruns all the operations.

---

[S2] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Managing Data Refinery flows)
# Managing Data Refinery flows

A Data Refinery flow is an ordered set of steps to cleanse, shape, and enhance data. As you refine your data by applying operations to a data set, you dynamically build a customized Data Refinery flow that you can modify in real time and save for future use.

These are actions that you can do while you refine your data:

Working with the Data Refinery flow

- Save a Data Refinery flow
- Run or schedule a job for Data Refinery flow
- Rename a Data Refinery flow

Steps

- Undo or redo a step
- Edit, duplicate, insert, or delete a step
- View the Data Refinery flow steps in a "snapshot view"
- Export the Data Refinery flow data to a CSV file

Working with the data sets

- Change the source of a Data Refinery flow
- Edit the sample size
- Edit the source properties
- Change the target of a Data Refinery flow
- Edit the target properties
- Change the name of the Data Refinery flow target

Actions on the project page

- Reopen a Data Refinery flow to continue working
- Duplicate a Data Refinery flow
- Delete a Data Refinery flow
- Promote a Data Refinery flow to a space

---

[S3] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Duplicate a Data Refinery flow)
[Context: Managing Data Refinery flows > Actions on the project page]
### Duplicate a Data Refinery flow

To create a copy of a Data Refinery flow, go to the project's Assets tab, expand Flows , click Data Refinery flow . Select the Data Refinery flow, and then select Duplicate from the overflow menu ( ). The Data Refinery flow is added to the Data Refinery flows list as " original-name copy 1".

---

[S4] (98AA3E34D14723232D266A85CBB9E2B1816B1AA5, Try a tutorial to refine data)
[Context: Quick start: Refine data]
- Task 4: Refine the data ### Data Refinery operations Data Refinery uses two kinds of operations to refine data, GUI operations and coding operations . You will use both kinds of operations in this tutorial. - GUI operations {: new_window} can consist of multiple steps. Select an operation from New step . A subset of the GUI operations is also available from each column's overflow menu ( {: iih}). When you open a file in Data Refinery, the Convert column type operation is automatically applied as the first step to convert any non-string data types to inferred data types (for example, to Integer, Date, Boolean, etc.). You can undo or edit this step. - Coding operations {: new_window} are interactive templates for coding operations, functions, and logical operators. Most of the operations have interactive help. Click the operation name in the command-line text box to see the coding operations and their syntax options. To preview this task, watch the video beginning at 01:16 . Refining data is a series of steps to build a Data Refinery flow . As you go through this task, view the Steps panel to follow your progress. You can select a step to delete or edit it. If you make a mistake, you can also click the Undo icon {: iih}. Follow these steps to refine the data: 1. Go back to the Data tab. 1. Select the Year column. Click the Overflow menu ( {: iih}) and choose Sort descending . 1. Click Steps to see the new step in the Steps panel. 1. Focus on the delays for a specific airline. This tutorial uses United Airlines (UA), but you can choose any airline. 1. Click New step , and then choose the GUI operation Filter . 1. Choose the UniqueCarrier column. 1. For Operator , choose Is equal to . 1. For Value , type the string for the airline for which you want to see delay information. For example, UA {: .cp}. 1. Click Apply

---

[S5] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Change the source of a Data Refinery flow)
[Context: Managing Data Refinery flows > Working with the data sets]
### Change the source of a Data Refinery flow

Change the source of a Data Refinery flow. Run the same Data Refinery flow but with a different source data set. There are two ways that you can change the source:

- In the Steps pane: Click the overflow menu ( ) next to Data source , select Edit , and then choose a different source data set.
- In the Flow settings: You can use this method if you want to change more than one data source in the same place. For example, for a Join or a Union operation. On the toolbar, open the Flow settings . Go to the Source data sets tab and click the overflow menu ( ) next to the data source. Select Replace data source , and then choose a different source data set.

For best results, the new data set should have a schema that is compatible to the original data set (for example, column names, number of columns, and data types). If the new data set has a different schema, operations that won't work with the schema will show errors. You can edit or delete the operations, or change the source to one that has a more compatible schema.

---

[S6] (98AA3E34D14723232D266A85CBB9E2B1816B1AA5, Try a tutorial to refine data)
[Context: Quick start: Refine data]
- Task 6: Create another data asset from the Data Refinery flow To preview this task, watch the video beginning at 05:26 . Follow these steps to further refine the data set by editing the Data Refinery flow: 1. Click airline-data.csv_flow to open the flow in Data Refinery. 1. Sort the AverageDelay column in descending order. 1. Select the AverageDelay column. 1. Click the column Overflow menu ( {: iih}), and then select Sort descending . 1. Click the Flow settings icon {: iih}. 1. Click the Target data set panel. 1. Click Edit properties . 1. In the Format target properties dialog, change the data asset name to airline-data_sorted_shaped.csv {: .cp}. 1. Click Save to return to the Flow settings. 1. Click Apply to save the settings. 1. From the Data Refinery toolbar, click the Jobs icon and select Save and view jobs . 1. Select the job for the airline data, and then click View . 1. From the Job window toolbar, click the Run job icon. ### {: iih} Check your progress The following image shows the completed job details. {: width="100%" } Back to the top

---

[S7] (653F494EE7F3D688FCAEB05AFF303354D718EAB5, Refine your data)
[Context: Refining data]
1. Access Data Refinery from within a project. Click New asset > Prepare and visualize data . Then select the data that you want to work with. Alternatively, from the Assets tab of a project, open a file ( supported formats ) to preview it, and then click Prepare data .

2. Use steps to apply operations that cleanse, shape, and enrich your data. Browse operation categories or search for a specific operation , then let the UI guide you. You can enter R code in the command line and let autocomplete assist you in getting the correct syntax. As you apply operations to a data set, Data Refinery keeps track of them and builds a Data Refinery flow. For each operation that you apply, Data Refinery adds a step.

Data tab

If your data contains non-string data types, the Convert column type GUI operation is automatically applied as the first step in the Data Refinery flow when you open a file in Data Refinery. Data types are automatically converted to inferred data types, such as Integer, Date, or Boolean. You can undo or edit this step.

3. Click the Profile tab to validate your data throughout the data refinement process.

Profile tab

4. Click the Visualizations tab to visualize the data in charts. Uncover patterns, trends, and correlations within your data.

Visualizations tab

5. Refine the sample data set to suit your needs.

6. Click Save and create a job or Save and view jobs in the toolbar to run the Data Refinery flow on the entire data set. Select the runtime and add a one-time or repeating schedule. For information about jobs, see Creating jobs in Data Refinery .

For the actions that you can do as you refine your data, see Managing Data Refinery flows .

---

[S8] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Delete a Data Refinery flow)
[Context: Managing Data Refinery flows > Actions on the project page]
### Delete a Data Refinery flow

To delete a Data Refinery flow, go to the project's Assets tab, expand Flows , click Data Refinery flow . Select the Data Refinery flow, and then select Delete from the overflow menu ( ).
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_14 — watsonx_docs_qa_v1.1 / train_11

**Question:** What information is needed to create a Watson Query connection?

**Reference answer:** To create a Watson Query connection, you need the following information: database name, hostname or IP address of the database, port number, instance ID, credentials information, application name (optional), client accounting information (optional), client hostname (optional), client user (optional), and SSL certificate (if required by the database server).

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (D377DA7CF67645F321593FA8B1536BE2F0753333, Create a Watson Query connection)
[Context: IBM Watson Query connection]
## Create a Watson Query connection

To create the connection asset, you need these connection details:

- Database name
- Hostname or IP address of the database
- Port number
- Instance ID
- Credentials information
- Application name (optional): The name of the application that is currently using the connection. For information, see Client info properties support by the IBM Data Server Driver for JDBC and SQLJ .
- Client accounting information (optional): The value of the accounting string from the client information that is specified for the connection. For information, see Client info properties support by the IBM Data Server Driver for JDBC and SQLJ .
- Client hostname (optional): The hostname of the machine on which the application that is using the connection is running. For information, see Client info properties support by the IBM Data Server Driver for JDBC and SQLJ .
- Client user (optional): The name of the user on whose behalf the application that is using the connection is running. For information, see Client info properties support by the IBM Data Server Driver for JDBC and SQLJ .
- SSL certificate (if required by the database server)

---

[S2] (D377DA7CF67645F321593FA8B1536BE2F0753333, Next step: Add data assets from the connection)
[Context: IBM Watson Query connection > Create a Watson Query connection]
### Next step: Add data assets from the connection

- See Add data from a connection in a project .

---

[S3] (0B35E778B109957EE1CC48FA8E46ED7A1633E380, Watson OpenScale does not show any available schemas)
[Context: Troubleshooting Watson OpenScale]
## Watson OpenScale does not show any available schemas

When a user attempts to retrieve schema information for Watson OpenScale, none are available. After attempting directly in DB2, without reference to Watson OpenScale, checking what schemas are available for the database userid also returns none.

Insufficient permissions for the database userid is causing database connection issues for Watson OpenScale.

Make sure the database user has the correct permissions needed for Watson OpenScale.

---

[S4] (4800C7E7C443EC310D775747125585F4671534FC, Permissions)
[Context: Google BigQuery connection > Create a connection to Google BigQuery]
### Permissions

The connection to Google BigQuery requires the following BigQuery permissions:

- bigquery.job.create
- bigquery.tables.get
- bigquery.tables.getData

Use one of three ways to gain these permissions:

- Use the predefined BigQuery Cloud IAM role bigquery.admin , which includes these permissions;
- Use a combination of two roles, one from each column in the following table; or
- Create a custom role. See Create and manage custom roles .

| First role | Second role |
| --- | --- |
| bigquery.dataEditor | bigquery.jobUser |
| bigquery.dataOwner | bigquery.user |
| bigquery.dataViewer |  |

For more information about permissions and roles in Google BigQuery, see Predefined roles and permissions .

---

[S5] (4800C7E7C443EC310D775747125585F4671534FC, Google BigQuery connection)
# Google BigQuery connection

To access your data in Google BigQuery, you must create a connection asset for it.

Google BigQuery is a fully managed, serverless data warehouse that enables scalable analysis over petabytes of data.

---

[S6] (438B5ABAC4D30492C2F192EA551E9514DF877831, Connections in the Watson Data API)
[Context: IBM watsonx APIs]
## Connections in the Watson Data API

Use the Watson Data API to create a connection in a catalog or project. See Connections in the Watson Data API .

---

[S7] (448502B5D06CD5BCAA58F569AA43AA2E0394A794, What's happening)
[Context: Troubleshoot Watson Machine Learning > Public key needed for authentication is not available.]
### What's happening

The REST API cannot be invoked successfully.

---

[S8] (1D393A73EBC623578DD6DA2C09C20E97FAE074D4, Create a connection to Cloudant)
[Context: IBM Cloudant connection]
## Create a connection to Cloudant

To create the connection asset, you need these connection details:

- URL to the Cloudant database
- Database name
- Username and password
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (D377DA7CF67645F321593FA8B1536BE2F0753333, IBM Watson Query connection)
# IBM Watson Query connection

To access your data in Watson Query, create a connection asset for it. A Watson Query connection is created automatically in a catalog or project when you publish a virtual object to a catalog or assign it to a project. The Watson Query connection was formerly named the Data Virtualization connection.

Watson Query integrates data sources across multiple types and locations and turns all this data into one logical data view. This virtual data view makes the job of getting value out of your data easy.

---

[S2] (D377DA7CF67645F321593FA8B1536BE2F0753333, Create a Watson Query connection)
[Context: IBM Watson Query connection]
## Create a Watson Query connection

To create the connection asset, you need these connection details:

- Database name
- Hostname or IP address of the database
- Port number
- Instance ID
- Credentials information
- Application name (optional): The name of the application that is currently using the connection. For information, see Client info properties support by the IBM Data Server Driver for JDBC and SQLJ .
- Client accounting information (optional): The value of the accounting string from the client information that is specified for the connection. For information, see Client info properties support by the IBM Data Server Driver for JDBC and SQLJ .
- Client hostname (optional): The hostname of the machine on which the application that is using the connection is running. For information, see Client info properties support by the IBM Data Server Driver for JDBC and SQLJ .
- Client user (optional): The name of the user on whose behalf the application that is using the connection is running. For information, see Client info properties support by the IBM Data Server Driver for JDBC and SQLJ .
- SSL certificate (if required by the database server)

---

[S3] (D377DA7CF67645F321593FA8B1536BE2F0753333, Next step: Add data assets from the connection)
[Context: IBM Watson Query connection > Create a Watson Query connection]
### Next step: Add data assets from the connection

- See Add data from a connection in a project .

---

[S4] (D377DA7CF67645F321593FA8B1536BE2F0753333, Credentials)
[Context: IBM Watson Query connection > Create a Watson Query connection]
### Credentials

Connecting to a Watson Query instance in IBM Cloud

- API key : Enter an IAM API key. Prerequisites: Add the user ID as an IAM user or as a service ID to your IBM Cloud account. For instructions, see the Console user experience section of the Identity and access management (IAM) on IBM Cloud topic. The Watson Query Manager of the Watson Query instance must add IAM users by selecting Data > Watson Query > Administration > User management from the IBM watsonx navigation menu.

Connecting to a Watson Query instance in Cloud Pak for Data (on-prem)

- User credentials : Enter your Cloud Pak for Data username and password.
- API key : Enter an API key value with your Cloud Pak for Data username and a Cloud Pak for Data API key. Use this syntax: user_name:api_key

For Private connectivity , to connect to a database that is not externalized to the internet (for example, behind a firewall), you must set up a secure connection .

---

[S5] (D377DA7CF67645F321593FA8B1536BE2F0753333, Choose the method for creating a connection based on where you are in the platform)
[Context: IBM Watson Query connection > Create a Watson Query connection]
### Choose the method for creating a connection based on where you are in the platform

In a project : Click Assets > New asset > Connect to a data source . See Adding a connection to a project .

In a deployment space : Click Add to space > Connection . See Adding connections to a deployment space .

In the Platform assets catalog : Click New connection . See Adding platform connections .

---

[S6] (D377DA7CF67645F321593FA8B1536BE2F0753333, Setup)
[Context: IBM Watson Query connection]
## Setup

Getting started with Watson Query

---

[S7] (D377DA7CF67645F321593FA8B1536BE2F0753333, Learn more)
[Context: IBM Watson Query connection]
## Learn more

Parent topic: Supported connections

---

[S8] (D377DA7CF67645F321593FA8B1536BE2F0753333, Where you can use this connection)
[Context: IBM Watson Query connection]
## Where you can use this connection

You can use Watson Query connections in the following workspaces and tools:

Projects

- Data Refinery
- SPSS Modeler
- Synthetic Data Generator

Catalogs

- Platform assets catalog
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_15 — watsonx_docs_qa_v1.1 / train_38

**Question:** How do you save a Data Refinery flow?

**Reference answer:** To save a Data Refinery flow, click the Save Data Refinery flow icon in the Data Refinery toolbar. The default output of the Data Refinery flow is saved as a data asset with the name source-file-name_shaped.csv. For example, if the source file is mydata.csv, the default name and output for the Data Refinery flow is mydata_csv_shaped. You can edit the name and add an extension by changing the target of the Data Refinery flow.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Save a Data Refinery flow)
[Context: Managing Data Refinery flows > Working with the Data Refinery flow]
### Save a Data Refinery flow

Save a Data Refinery flow by clicking the Save Data Refinery flow icon in the Data Refinery toolbar. Data Refinery flows are saved to the project that you're working in. Save a Data Refinery flow so that you can continue refining a data set later.

The default output of the Data Refinery flow is saved as a data asset source-file-name _shaped.csv. For example, if the source file is mydata.csv , the default name and output for the Data Refinery flow is mydata_csv_shaped . You can edit the name and add an extension by changing the target of a Data Refinery flow .

---

[S2] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Managing Data Refinery flows)
# Managing Data Refinery flows

A Data Refinery flow is an ordered set of steps to cleanse, shape, and enhance data. As you refine your data by applying operations to a data set, you dynamically build a customized Data Refinery flow that you can modify in real time and save for future use.

These are actions that you can do while you refine your data:

Working with the Data Refinery flow

- Save a Data Refinery flow
- Run or schedule a job for Data Refinery flow
- Rename a Data Refinery flow

Steps

- Undo or redo a step
- Edit, duplicate, insert, or delete a step
- View the Data Refinery flow steps in a "snapshot view"
- Export the Data Refinery flow data to a CSV file

Working with the data sets

- Change the source of a Data Refinery flow
- Edit the sample size
- Edit the source properties
- Change the target of a Data Refinery flow
- Edit the target properties
- Change the name of the Data Refinery flow target

Actions on the project page

- Reopen a Data Refinery flow to continue working
- Duplicate a Data Refinery flow
- Delete a Data Refinery flow
- Promote a Data Refinery flow to a space

---

[S3] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Run or schedule a job for a Data Refinery flow)
[Context: Managing Data Refinery flows > Working with the Data Refinery flow]
### Run or schedule a job for a Data Refinery flow

Data Refinery supports large data sets, which can be time-consuming and unwieldy to refine. So that you can work quickly and efficiently, Data Refinery operates on a sample subset of rows in the data set. The sample size is 1 MB or 10,000 rows, whichever comes first. When you run a job for the Data Refinery flow, the entire data set is processed. When you run the job, you select the runtime and you can add a one-time or repeating schedule.

In Data Refinery, from the Data Refinery toolbar click the Jobs icon , and then select Save and create a job or Save and view jobs .

After you save a Data Refinery flow, you can also create a job for it from the Project page. Go to the Assets tab, select the Data Refinery flow, choose New job from the overflow menu ( ).

You must have the Admin or Editor role to view the job details or to edit or run the job. With the Viewer role for the project, you can view only the job details.

For more information about jobs, see Creating jobs in Data Refinery .

---

[S4] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Export the Data Refinery flow data to a CSV file)
[Context: Managing Data Refinery flows > Steps]
### Export the Data Refinery flow data to a CSV file

Click Export ( ) on the toolbar to export the data at the current step in your Data Refinery flow to a CSV file without saving or running a Data Refinery flow job. Use this option, for example, if you want quick output of a Data Refinery flow that is in progress. When you export the data, a CSV file is created and downloaded to your computer's Downloads folder (or the user-specified download location) at the current step in the Data Refinery flow. If you are in snapshot view , the output of the CSV file is at the step that you clicked. If you are viewing a sample (subset) of the data, only the sample data will be in the output.

---

[S5] (653F494EE7F3D688FCAEB05AFF303354D718EAB5, Refine your data)
[Context: Refining data]
1. Access Data Refinery from within a project. Click New asset > Prepare and visualize data . Then select the data that you want to work with. Alternatively, from the Assets tab of a project, open a file ( supported formats ) to preview it, and then click Prepare data .

2. Use steps to apply operations that cleanse, shape, and enrich your data. Browse operation categories or search for a specific operation , then let the UI guide you. You can enter R code in the command line and let autocomplete assist you in getting the correct syntax. As you apply operations to a data set, Data Refinery keeps track of them and builds a Data Refinery flow. For each operation that you apply, Data Refinery adds a step.

Data tab

If your data contains non-string data types, the Convert column type GUI operation is automatically applied as the first step in the Data Refinery flow when you open a file in Data Refinery. Data types are automatically converted to inferred data types, such as Integer, Date, or Boolean. You can undo or edit this step.

3. Click the Profile tab to validate your data throughout the data refinement process.

Profile tab

4. Click the Visualizations tab to visualize the data in charts. Uncover patterns, trends, and correlations within your data.

Visualizations tab

5. Refine the sample data set to suit your needs.

6. Click Save and create a job or Save and view jobs in the toolbar to run the Data Refinery flow on the entire data set. Select the runtime and add a one-time or repeating schedule. For information about jobs, see Creating jobs in Data Refinery .

For the actions that you can do as you refine your data, see Managing Data Refinery flows .

---

[S6] (9370EEEF3D5414148EFC5CC390B4EFBE3020F23D, Download a connected data asset)
[Context: Downloading data assets from a project]
## Download a connected data asset

To download a connected data asset , use Data Refinery to run a job that saves the file as the output of a Data Refinery flow. The output of the Data Refinery flow is a new CSV file in the project’s storage.

- Click the asset name to open it.
- Click Prepare data .
- From the Jobs menu, click Save and create a job . Enter a job name and click Create and Run .
- Go back to the Assets page. Refresh the page. By default, the downloadable asset is named table-name _shaped.csv.
- Choose Download from the ACTION menu next to the asset name.

---

[S7] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Change the target of a Data Refinery flow)
[Context: Managing Data Refinery flows > Working with the data sets]
### Change the target of a Data Refinery flow

By default, the target of the Data Refinery is saved as a data asset in the project that you're working in.

To change the target location , open Flow settings from the toolbar. Go to the Target data set tab, click Select target , and select a different target location.

---

[S8] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Duplicate a Data Refinery flow)
[Context: Managing Data Refinery flows > Actions on the project page]
### Duplicate a Data Refinery flow

To create a copy of a Data Refinery flow, go to the project's Assets tab, expand Flows , click Data Refinery flow . Select the Data Refinery flow, and then select Duplicate from the overflow menu ( ). The Data Refinery flow is added to the Data Refinery flows list as " original-name copy 1".
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Managing Data Refinery flows)
# Managing Data Refinery flows

A Data Refinery flow is an ordered set of steps to cleanse, shape, and enhance data. As you refine your data by applying operations to a data set, you dynamically build a customized Data Refinery flow that you can modify in real time and save for future use.

These are actions that you can do while you refine your data:

Working with the Data Refinery flow

- Save a Data Refinery flow
- Run or schedule a job for Data Refinery flow
- Rename a Data Refinery flow

Steps

- Undo or redo a step
- Edit, duplicate, insert, or delete a step
- View the Data Refinery flow steps in a "snapshot view"
- Export the Data Refinery flow data to a CSV file

Working with the data sets

- Change the source of a Data Refinery flow
- Edit the sample size
- Edit the source properties
- Change the target of a Data Refinery flow
- Edit the target properties
- Change the name of the Data Refinery flow target

Actions on the project page

- Reopen a Data Refinery flow to continue working
- Duplicate a Data Refinery flow
- Delete a Data Refinery flow
- Promote a Data Refinery flow to a space

---

[S2] (0999F59BB8E2E2AB7722D57CDBC051A0984ABE45, Save a Data Refinery flow)
[Context: Managing Data Refinery flows > Working with the Data Refinery flow]
### Save a Data Refinery flow

Save a Data Refinery flow by clicking the Save Data Refinery flow icon in the Data Refinery toolbar. Data Refinery flows are saved to the project that you're working in. Save a Data Refinery flow so that you can continue refining a data set later.

The default output of the Data Refinery flow is saved as a data asset source-file-name _shaped.csv. For example, if the source file is mydata.csv , the default name and output for the Data Refinery flow is mydata_csv_shaped . You can edit the name and add an extension by changing the target of a Data Refinery flow .

---

[S3] (98AA3E34D14723232D266A85CBB9E2B1816B1AA5, Try a tutorial to refine data)
[Context: Quick start: Refine data]
- Task 5: Run a job for the Data Refinery flow To preview this task, watch the video beginning at 04:16 . When you run a job for the Data Refinery flow, the steps are run on the entire data set. You select the runtime and add a one-time or repeating schedule. The output of the Data Refinery flow is added to the data assets in the project. Follow these steps to run a job to create the refined data set. 1. From the Data Refinery toolbar, click the Jobs icon, and select Save and create a job . 1. Type a name and description for the job, and click Next . 1. Select a runtime environment, and click Next . 1. (Optional) Click the toggle button to schedule a run. Specify the date, time and if you would like the job to repeat, and click Next . 1. (Optional) Turn on notifications for this job, and click Next . 1. Review the details, and click Create and run to run the job immediately. 1. When the job is created, click the job details link in the notification to view the job in your project. Alternatively, you can navigate to the Jobs tab in the project, and click the job name to open it. 1. When the Status for the job is Completed , use the project navigation trail to navigate back to the Assets tab in the project. 1. Click the Data > Data assets section to see the output of the Data Refinery flow, airline-data_shaped.csv . 1. Click the Flows > Data Refinery flows section to see the Data Refinery flow, airline-data.csv_flow . ### {: iih} Check your progress The following image shows the Assets tab with the Data Refinery flow and shaped asset. {: width="100%" } Back to the top

---

[S4] (6E25D98279484E1D63CDEEFDD1D6A9F1917F1BA8, Events for Data Refinery flows)
[Context: Activity Tracker events > Events for Watson Studio]
### Events for Data Refinery flows

Table: Events in Activity Tracker for Data Refinery flows
| Action | Description |
| --- | --- |
| data-science-experience.datarefinery-flow.read | Read a Data Refinery flow |
| data-science-experience.datarefinery-flow.create | Create a Data Refinery flow |
| data-science-experience.datarefinery-flow.delete | Delete a Data Refinery flow |
| data-science-experience.datarefinery-flow.update | Update (save) a Data Refinery flow |
| data-science-experience.datarefinery-flow.backup | Clone (duplicate) a Data Refinery flow |
| data-science-experience.datarefinery-flowrun.create | Create a Data Refinery flow job run |
| data-science-experience.datarefinery-flowrun-complete.update | Complete a Data Refinery flow job run |
| data-science-experience.datarefinery-flowrun-cancel.update | Cancel a Data Refinery flow job run |

---

[S5] (653F494EE7F3D688FCAEB05AFF303354D718EAB5, Refine your data)
[Context: Refining data]
1. Access Data Refinery from within a project. Click New asset > Prepare and visualize data . Then select the data that you want to work with. Alternatively, from the Assets tab of a project, open a file ( supported formats ) to preview it, and then click Prepare data .

2. Use steps to apply operations that cleanse, shape, and enrich your data. Browse operation categories or search for a specific operation , then let the UI guide you. You can enter R code in the command line and let autocomplete assist you in getting the correct syntax. As you apply operations to a data set, Data Refinery keeps track of them and builds a Data Refinery flow. For each operation that you apply, Data Refinery adds a step.

Data tab

If your data contains non-string data types, the Convert column type GUI operation is automatically applied as the first step in the Data Refinery flow when you open a file in Data Refinery. Data types are automatically converted to inferred data types, such as Integer, Date, or Boolean. You can undo or edit this step.

3. Click the Profile tab to validate your data throughout the data refinement process.

Profile tab

4. Click the Visualizations tab to visualize the data in charts. Uncover patterns, trends, and correlations within your data.

Visualizations tab

5. Refine the sample data set to suit your needs.

6. Click Save and create a job or Save and view jobs in the toolbar to run the Data Refinery flow on the entire data set. Select the runtime and add a one-time or repeating schedule. For information about jobs, see Creating jobs in Data Refinery .

For the actions that you can do as you refine your data, see Managing Data Refinery flows .

---

[S6] (98AA3E34D14723232D266A85CBB9E2B1816B1AA5, Try a tutorial to refine data)
[Context: Quick start: Refine data]
- Task 6: Create another data asset from the Data Refinery flow To preview this task, watch the video beginning at 05:26 . Follow these steps to further refine the data set by editing the Data Refinery flow: 1. Click airline-data.csv_flow to open the flow in Data Refinery. 1. Sort the AverageDelay column in descending order. 1. Select the AverageDelay column. 1. Click the column Overflow menu ( {: iih}), and then select Sort descending . 1. Click the Flow settings icon {: iih}. 1. Click the Target data set panel. 1. Click Edit properties . 1. In the Format target properties dialog, change the data asset name to airline-data_sorted_shaped.csv {: .cp}. 1. Click Save to return to the Flow settings. 1. Click Apply to save the settings. 1. From the Data Refinery toolbar, click the Jobs icon and select Save and view jobs . 1. Select the job for the airline data, and then click View . 1. From the Job window toolbar, click the Run job icon. ### {: iih} Check your progress The following image shows the completed job details. {: width="100%" } Back to the top

---

[S7] (1093C3D02F71F4FBA221375302D20BC761E70AEF, Creating jobs in Data Refinery)
# Creating jobs in Data Refinery

You can create a job to run a Data Refinery flow directly in Data Refinery.

To create a Data Refinery flow job:

- In Data Refinery, click the Jobs icon from the Data Refinery toolbar and select Save and create a job .
- Define the job details by entering a name and a description (optional).
- On the Configure page, select an environment runtime for the job, and optionally modify the job retention settings.
- On the Schedule page, you can optionally add a one-time or repeating schedule. If you define a start day and time without selecting Repeat , the job will run exactly one time at the specified day and time. If you define a start date and time and you select Repeat , the job will run for the first time at the timestamp indicated in the Repeat section. You can't change the time zone; the schedule uses your web browser's time zone setting. If you exclude certain weekdays, the job might not run as you would expect. The reason might be due to a discrepancy between the time zone of the user who creates the schedule, and the time zone of the compute node where the job runs.
- Optional: Set up notifications for the job. You can select the type of alerts to receive.
- Review the job settings. Then, create the job and run it immediately, or create the job and run it later. The Data Refinery flow job is listed in the Jobs in your project.

---

[S8] (653F494EE7F3D688FCAEB05AFF303354D718EAB5, Target file limitations)
[Context: Refining data]
## Target file limitations

The following limitation applies if you save Data Refinery flow output (the target data set) to a file:

- You can't change the file format if the file is an existing data asset.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_16 — techqa_rag_eval_v1.1 / TRAIN_Q011

**Question:** Load SPSS 25 on a new computer

I purchased SPSS 25 with a 12 month license on Jan 27. I loaded it and used it on my MacBook Pro. I now have a new MacBookPro. I was able to download the program but get a message that says I don't have a license. I do have the activation code. Can you please help me use this product on my new computer? Thanks! 

**Reference answer:** Type (copy/paste) the following command: 
    
    sudo chown -R root:admin 20
    
 2. Press Enter/Return. 
 3. Close Terminal. 
 4. Launch the License Authorization Wizard. 
 5. The warning message should no longer appear. 
 6. License your IBM SPSS Statistics product.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21994470.txt, Answer)
[Context: IBM Where can I get information about acquiring IBM SPSS software and licensing IBM SPSS products? - United States]
ANSWER
Where and how do I download and start using my IBM SPSS Software? [http://www.ibm.com/software/analytics/spss/support/get_spss.html]
How can I access my SPSS software downloads through IBM Passport Advantage online? [http://www.ibm.com/software/passportadvantage/PassportAdvantageOnlinevideos.html]

How do I get assistance with my software download problem? [http://www.ibm.com/support/docview.wss?uid=swg21981178]

How do I get my activation key (authorization code)? 


 * 
 * 
 * 
 * 
 * 
 *  I do not have access to the License Key Center. [http://www.ibm.com/support/docview.wss?uid=swg21980071] 
   
   I do have access to the License Key Center. [http://www.ibm.com/support/docview.wss?uid=swg21980065] 


I need additional information about using the License Key Center: 
 * Self-help tutorials 

 * Self-help video instruction


Frequently Asked General Questions about IBM SPSS product licensing 
 * How do I transfer software and license from one machine to another?
 * 
 * 
 * How do I create an SPSS authorization code as stand-alone versus an add-on module?
 * 
 * 
 * What is the difference between an authorization code and a license code?
 * 
 * 
 * What is a 'lock code' and where can I find it?
 * 
 * 
 * How do I change the Primary and/or the Technical Contact?
 * 
 * 
 * Is my authorization code good for any operating system?


I have a question/issue with applying/using an authorization or license code 

How do I activate my desktop SPSS Statistics product? [http://www.ibm.com/support/docview.wss?uid=swg21991408]

---

[S2] (swg21966637.txt, Overview)
[Context: IBM Getting a warning message 'You do not have the correct administrator privileges' when attempting to license a SPSS Statistics product on Mac OS. - United States > Overview]
# IBM Getting a warning message 'You do not have the correct administrator privileges' when attempting to license a SPSS Statistics product on Mac OS. - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 You have successfully installed an IBM SPSS Statistics product on a Mac computer. When you start the License Authorization Wizard (LAW) to enter the authorization code for licensing.

You receive the following message:


"Warning! You do not have the correct administrator privileges to license this product. Log in as administrator and try again, or contact your network administrator to correct this issue.

"

Once this message is displayed the only option available is "OK" to click on and you cannot enter your authorization code.

---

[S3] (swg21968434.txt, Resolving The Problem)
[Context: IBM How to add an authorization code to SPSS Statistics through the License Authorization Wizard - United States]
RESOLVING THE PROBLEM
 

1. Start the IBM SPSS License Authorization Wizard: 

 * Windows 
 * In the Start menu, select All Programs. 
 * In your list of programs, you will see a folder called either SPSS or IBM SPSS Statistics. Open that folder. 
 * In that folder, you will see a program called either SPSS License Authorization Wizard or IBM SPSS Statistics License Authorization Wizard. 
 * Right-click the License Authorization Wizard icon, and select Run As Administrator. 
 * Log in to a Windows user account with full Administrator access rights. (If you do not have a Windows user account with full Administrator rights, please see your local system administrator or technical support provider.) 
 * The License Authorization Wizard should then launch. 
 * Mac OS X: 
 * In your Applications folder, you should see either an IBM folder or an SPSS folder. Open that folder. 
 * Inside that folder should be a folder called either SPSS 22, 23, 24 or 25 (depending on your specific version). Open that folder. 
 * You should see an application called License Authorization Wizard. Double-click that program. 
 * The License Authorization Wizard should then launch. 

2. The wizard should display the License Status window, which shows the authorization status for all detected SPSS components. Click Next. 

3. On the Product Authorization window, select the button next to License my product now. Click Next. 

4. Enter the authorization code you received in your SPSS order confirmation, then click Next. 

5. If successful, the installer should report "Successfully processed all codes." Click Next. 

6. Click Finish. You have now completed the installation and license the authorization of your 
new SPSS software. A note about older versions of SPSS: IBM no longer supports versions of SPSS earlier than version 22, and is not releasing product codes for them. If you are using an older version of SPSS, you must upgrade to version 22 or later.

---

[S4] (swg21985888.txt, Answer)
[Context: IBM How do I transfer my IBM SPSS product/software license from one machine to another? - United States]
2. License the software on the new host machine/computer. 
 * If you have authorization code for the product, you may use this authorization code. 
 * If you are using a pre-existing authorization code and receive a 'You are not allowed to generate any more new licenses' message, instructions for resolving this issue can be found here. [http://www.ibm.com/support/docview.wss?uid=swg21480566] 
 * If you do not have an authorization code for the product, instructions for creating an authorization code can be found here. [http://www-01.ibm.com/support/docview.wss?uid=swg21980065] 
 * If you have more than one authorization code available to you, instructions for confirming the authorization code can be found make sure you are here [http://www.ibm.com/support/docview.wss?uid=swg21486143]. 

Complete! 

You should now be able to run your software. 

If encounter a problem, please contact IBM SPSS Support. 

There are multiple ways to contact support. 

Your support contact depends on the Support Contract you chose at time of purchase. 
 * Customers with current support contracts can open a Support Request on Support Portal [https://www.ibm.com/support/home/?lnk=msdTS-supo-usen]. 
 * Everyone can use the Predictive Analytics Community Licensing Forums [https://developer.ibm.com/answers/topics/spsslicensing.html] to do the same. 
 * Students can use the Predictive Analytics Community Student Forums [https://developer.ibm.com/answers/topics/spssstudent.html].



Cross reference information Segment Product Component Platform Version Edition Business Analytics SPSS Modeler

---

[S5] (swg21483249.txt, Overview)
[Context: IBM I am attempting to license my product on a computer with a Macintosh operating system. During the licensing process, a program toolbar with "com.law.panels.main" appears and licensing process does not complete. - United States > Overview]
# IBM I am attempting to license my product on a computer with a Macintosh operating system. During the licensing process, a program toolbar with "com.law.panels.main" appears and licensing process does not complete. - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I am attempting to license my SPSS product on a Macintosh computer. I am running the License Authorization Wizard. After I enter my authorization (or license) code, a small program bar/toolbar appears with the label "com.law.panels.main" and does not go away on its own and the licensing process never appears to complete.

---

[S6] (swg21684196.txt, Overview)
[Context: IBM Could not enter authorization code in License Authorization Wizard - United States > Overview]
# IBM Could not enter authorization code in License Authorization Wizard - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I installed the IBM SPSS Statistics on my computer with Windows 8. 
I was unable to resize the screen to see where to enter my license number.
Now when I open IBM SPSS Statistics it says it is unlicensed. 

How do I enter my license number now that it has been installed on my computer?

---

[S7] (swg21903203.txt, Overview)
[Context: IBM SPSS Statistics 18、 19、 20、 21、 22 和 23支持的Mac操作系统版本是什么 - United States > Overview]
3.在某些情况下需要重新授权Statistics 22的许可证。

- IBM SPSS Statistics使用 Safenet Sentinel技术授权许可证。Safenet 在光盘的某个地方写入隐藏文件用于跟踪授权数据。
- OS X 10.10 升级过程会删除这些隐藏的数据。尝试运行Statistics会产生一个许可证错误，先前安装的Statistics 22 则无法正常启动/运行。
- 作为解决方案，将需要重新运行 SPSS 许可证授权向导，再次输入授权码，完成授权过程。
- 先前在Mac OS X 10.9上安装的Statistics 22，在升级到Mac OS X 10.9后，将再次正常运行。


如何在 Macintosh 计算机上重新运行 SPSS Statistics 许可证授权向导？
在 Finder -> 应用程序，并选择 IBM -> SPSS -> Statistics -> 22 文件夹
双击 SPSS Statistics 许可证授权向导
在产品授权向导选择 "立即授予产品许可证"，单击"下一步"
在下一个屏幕上输入授权码，请单击"下一步"
将自动获得许可证代码
（在此过程中计算机应当连接到互联网）


******更早的版本，Statistics 19 到 21：

---

[S8] (swg21482958.txt, Overview)
[Context: IBM When licensing my product, I am receiving the message "Error: Failed to add license to 'lservrc'. Make sure you have write access." - United States > Overview]
# IBM When licensing my product, I am receiving the message "Error: Failed to add license to 'lservrc'. Make sure you have write access." - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 My computer is owned by an institution (corporate or educational). My SPSS program was recently installed and now I am trying to license my product using the License Authorization Wizard. However, after entering my authorization code, I am receiving the message "Error: Failed to add license to 'lservrc'. Make sure you have write access." and my SPSS program does not work. What can I do?
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21968941.txt, Answer)
[Context: IBM How to Access the IBM license key center for SPSS software. - United States]
ANSWER
The license key center is a secure site. Only the Primary contact (generally the person who purchased your product), site technical contact, or their designated contacts are able to access it.


If you already have access navigate to: https://www.ibm.com/analytics/us/en/spss/spss-support/ [https://developer.ibm.com/predictiveanalytics/get-help/] 
- Select SPSS Statistics Version 25, 24, 23... Scroll down to Licensing section - Get your license key 


Click on Button: "Visit the License Key Center" or use the direct link below:
https://spss.subscribenet.com/control/ibmp/login [https://spss.subscribenet.com/control/ibmp/login]

If you continue to have issues, please review our SPSS licensing forum https://developer.ibm.com/answers/topics/spsslicensing.html [https://developer.ibm.com/answers/topics/spsslicensing.html]

---

[S2] (swg21991408.txt, Question)
[Context: IBM How do I license my SPSS product using my activation/authorization code? - United States]
QUESTION
 I have installed my SPSS product. How do I license/activate the product?

---

[S3] (swg21483249.txt, Overview)
[Context: IBM I am attempting to license my product on a computer with a Macintosh operating system. During the licensing process, a program toolbar with "com.law.panels.main" appears and licensing process does not complete. - United States > Overview]
# IBM I am attempting to license my product on a computer with a Macintosh operating system. During the licensing process, a program toolbar with "com.law.panels.main" appears and licensing process does not complete. - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I am attempting to license my SPSS product on a Macintosh computer. I am running the License Authorization Wizard. After I enter my authorization (or license) code, a small program bar/toolbar appears with the label "com.law.panels.main" and does not go away on its own and the licensing process never appears to complete.

---

[S4] (swg21985888.txt, Answer)
[Context: IBM How do I transfer my IBM SPSS product/software license from one machine to another? - United States]
2. License the software on the new host machine/computer. 
 * If you have authorization code for the product, you may use this authorization code. 
 * If you are using a pre-existing authorization code and receive a 'You are not allowed to generate any more new licenses' message, instructions for resolving this issue can be found here. [http://www.ibm.com/support/docview.wss?uid=swg21480566] 
 * If you do not have an authorization code for the product, instructions for creating an authorization code can be found here. [http://www-01.ibm.com/support/docview.wss?uid=swg21980065] 
 * If you have more than one authorization code available to you, instructions for confirming the authorization code can be found make sure you are here [http://www.ibm.com/support/docview.wss?uid=swg21486143]. 

Complete! 

You should now be able to run your software. 

If encounter a problem, please contact IBM SPSS Support. 

There are multiple ways to contact support. 

Your support contact depends on the Support Contract you chose at time of purchase. 
 * Customers with current support contracts can open a Support Request on Support Portal [https://www.ibm.com/support/home/?lnk=msdTS-supo-usen]. 
 * Everyone can use the Predictive Analytics Community Licensing Forums [https://developer.ibm.com/answers/topics/spsslicensing.html] to do the same. 
 * Students can use the Predictive Analytics Community Student Forums [https://developer.ibm.com/answers/topics/spssstudent.html].



Cross reference information Segment Product Component Platform Version Edition Business Analytics SPSS Modeler

---

[S5] (swg21966637.txt, Overview)
[Context: IBM Getting a warning message 'You do not have the correct administrator privileges' when attempting to license a SPSS Statistics product on Mac OS. - United States > Overview]
# IBM Getting a warning message 'You do not have the correct administrator privileges' when attempting to license a SPSS Statistics product on Mac OS. - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 You have successfully installed an IBM SPSS Statistics product on a Mac computer. When you start the License Authorization Wizard (LAW) to enter the authorization code for licensing.

You receive the following message:


"Warning! You do not have the correct administrator privileges to license this product. Log in as administrator and try again, or contact your network administrator to correct this issue.

"

Once this message is displayed the only option available is "OK" to click on and you cannot enter your authorization code.

---

[S6] (swg22005394.txt, Overview)
[Context: IBM Modeler 18.1 and Statistics 25.0 REQUIRE the IBM SPSS Concurrent License Manager and Tools 9.1 - United States > Overview]
# IBM Modeler 18.1 and Statistics 25.0 REQUIRE the IBM SPSS Concurrent License Manager and Tools 9.1 - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When Modeler 18.1 and Statistics 25 are using the concurrent (network) licensing scheme, the latest version of the SPSS Concurrent Licensing Tools are required. If Modeler or Statistics client tries to get a license from an older license server, the following error message will be shown:

Unable to acquire a license token due to error 11 ...
A miscellaneous license related error has occurred.
Specific symptom: 25

To download the latest version, please go to https://www.ibm.com/analytics/us/en/spss/spss-support/ [https://www.ibm.com/analytics/us/en/spss/spss-support/] and select "SPSS Modeler, C&DS & Analytic Server" or "SPSS Statistics Versions 25, 24, 23...". 
Click "View resources", scroll down to "Looking for the license manager" and click download. Then choose the version appropriate for your OS. Make sure that the old license server is no longer active when you are ready to use the new one (uninstall the old one or make sure the service is no longer started).

Note that to install the authcode to your Sentinel License Server, there is no License Authorization WIzard anymore, use the licenseactivator command instead:
1. Start a command prompt (run as administrator)
2. Navigate (cd) to your C:\Program Files (x86)\Common Files\SafeNet Sentinel\Sentinel RMS License Manager\WinNT folder
3. Run the licensactivator command where <authcode> is your 20-char concurrent authorization code for Modeler 18.1 or SPSS Statistics 25
licenseactivator <authcode>

---

[S7] (swg21476243.txt, Answer)
[Context: IBM How do I carry out an unattended (silent) installation of SPSS or SPSS Statistics for Windows? - United States]
ANSWER
An unattended SPSS installation requires adding the responses a user would normally input during the installation as properties to the MSI file or as parameters to a command line. The following are the available properties (parameters) for unattended installations on Windows. 

NOTE: If you are performing an unattended installation with Statistics 19, please see also resolution 91305.

COMPANYNAME: Registers your company's name in the Help->About menu for each installation. 

ISX_SERIALNUM: Registers the serial number provided by SPSS Inc. in the Help->About menu for each installation This number can help Technical Support identify a registered user should that user require assistance from SPSS Technical Support.

INSTALLDIR: The directory where SPSS for Windows should be installed on the end user's desktop computer. For example: 

C:\Program Files\SPSSInc\SPSS16
C:\Program Files\SPSSInc\PASWStatistics17

(Please Note: The directory must exist on the system for the installation to be successful)

AUTHCODE: The authorization code that came with your software which requests a license for SPSS for Windows. Specify this property only if you have purchased a site license. Multiple authorization codes must be separated by colons (for example, authcode1:authcode2:authcode3).

PROXY_USERID: The user ID for the proxy. This parameter is necessary when you specify the AUTHCODE parameter and your site is using a proxy that requires a user ID and password to connect to the Internet. This parameter works only if the Local Area Network (LAN) settings in the Internet Settings control panel reference a specific proxy server address and port.

PROXY_PASSWORD: The password for the proxy user. Refer to the discussion of PROXY_USERID for more information.

SPSSLICENSE: The license type. Specify this property only if you have purchased a network license (using a network license manager to monitor concurrent usage). The only valid value, which is case sensitive, is

---

[S8] (swg21966637.txt, Resolving The Problem)
[Context: IBM Getting a warning message 'You do not have the correct administrator privileges' when attempting to license a SPSS Statistics product on Mac OS. - United States]
Statistics Release 23  1. Type (copy/paste) the following command: 
    
    sudo chown -R root:admin 23
    
 2. Press Enter/Return. 
 3. Close Terminal. 
 4. Launch the License Authorization Wizard. 
 5. The warning message should no longer appear. 
 6. License your IBM SPSS Statistics product.


Statistics Release 24  1. Type (copy/paste) the following command: 
    
    sudo chown -R root:admin 24
    
 2. Press Enter/Return. 
 3. Close Terminal. 
 4. Launch the License Authorization Wizard. 
 5. The warning message should no longer appear. 
 6. License your IBM SPSS Statistics product. 
 7.  
 8. 

Statistics Release 25  1. Type (copy/paste) the following command: 
    
    sudo chown -R root:admin 25
    
 2. Press Enter/Return. 
 3. Close Terminal. 
 4. Launch the License Authorization Wizard. 
 5. The warning message should no longer appear. 
 6. License your IBM SPSS Statistics product.


To confirm the changes have been made (1) In the Terminal window change directory to below path (example for release 22) 

cd /Applications/IBM/SPSS/Statistics/22/SPSSStatistics.app/Contents 

then, type the following: 

ls -l 

(2) Press Enter/Return. 

 

If you see some or all of subfolders shows a group ownership other than 'admin' (as displayed in Picture1), the procedure did not succeed. You will need to have your Mac IT support contact IBM SPSS Support for further assistance. 

Picture1:
[/support/docview.wss?uid=swg21966637&aid=2] [/support/docview.wss?uid=swg21966637&aid=2]

Picture 2:
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_17 — watsonx_docs_qa_v1.1 / train_26

**Question:** What is a time series model?

**Reference answer:** A time series model is a model that tracks and predicts data over time.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (510BB82156702471C527D6EF7E51FE69EF746004, Learn more)
[Context: Time series implementation details]
## Learn more

Scoring a time series model

Parent topic: Building a time series experiment

---

[S2] (A6587CBE69B6227CE1D087CC141CCF13669F2060, Data model)
[Context: Time series key functionality]
## Data model

Time series data does not have any standards for the model and data types, unlike some data types such as spatial, which are governed by a standard such as Open Geospatial Consortium (OGC). The challenge with time series data is the wide variety of functions that need to be supported, similar to that of Spark Resilient Distributed Datasets (RDD).

The data model allows for a wide variety of operations ranging across different forms of segmentation or windowing of time series, transformations or conversions of one time series to another, reducers that compute a static value from a time series, joins that join multiple time series, and collectors of time series from different time zones. The time series library enables the plug-and-play of new functions while keeping the core data structure unchangeable. The library also support numeric and categorical typed timeseries.

With time zones and various human readable time formats, a key aspect of the data model is support for Time Reference System (TRS). Every time series is associated with a TRS (system default), which can be remapped to any specific choice of the user at any time, enabling easy transformation of a specific time series or a segment of a time series. See Using time reference system .

Further, with the need for handling large scale time series, the library offers a lazy evaluation construct by providing a mechanism for identifying the maximal narrow temporal dependency. This construct is very similar to that of a Spark computation graph, which also loads data into memory on as needed basis and realizes the computations only when needed.

---

[S3] (F003581774D3028EF53E61A002C20A6D36BA8E00, univariate time series)
[Context: Glossary > U]
### univariate time series

Time series experiment that contains only one changing variable. For example, a time series model forecasting the temperature has a single prediction column of the temperature.

---

[S4] (A5D736B45EC8EC0B906E183DE5DAA8BFA4C1F2D6, Streaming Time Series node)
[Context: Streaming Time Series node (SPSS Modeler)]
# Streaming Time Series node

You use the Streaming Time Series node to build and score time series models in one step. A separate time series model is built for each target field, however model nuggets are not added to the generated models palette and the model information cannot be browsed.

Methods for modeling time series data require a uniform interval between each measurement, with any missing values indicated by empty rows. If your data does not already meet this requirement, you need to transform values as needed.

Other points of interest regarding Time Series nodes:

- Fields must be numeric.
- Date fields cannot be used as inputs.
- Partitions are ignored.

The Streaming Time Series node estimates exponential smoothing, univariate Autoregressive Integrated Moving Average (ARIMA), and multivariate ARIMA (or transfer function) models for time series and produces forecasts based on the time series data. Also available is an Expert Modeler, which attempts to automatically identify and estimate the best-fitting ARIMA or exponential smoothing model for one or more target fields.

---

[S5] (F003581774D3028EF53E61A002C20A6D36BA8E00, multivariate time series)
[Context: Glossary > M]
### multivariate time series

Time series experiment that contains two or more changing variables. For example, a time series model forecasting the electricity usage of three clients.

---

[S6] (A69DA07F8EE0529080646A4B1EAB45C1074AB683, Creating the model)
[Context: Creating the model (SPSS Modeler)]
# Creating the model

- Double-click the Time Series node to open its properties.
- Under FIELDS , add all 5 of the markets to the Candidate Inputs lists. Also add the Total field to the Targets list.
- Under BUILD OPTIONS - GENERAL , make sure the Expert Modeler method is selected using all default settings. Doing so enables the Expert Modeler to decide the most appropriate model to use for each time series. Figure 1. Choosing the Expert Modeler method for Time Series
- Save the settings and then run the flow. A Time Series model nugget is generated. Attach it to the Time Series node.
- Attach a Table node to the Time Series model nugget and run the flow again. Figure 2. Example flow showing Time Series modeling

There are now three new rows appended to the end of the original data. These are the rows for the forecast period, in this case January to March 2004.

Several new columns are also present now. The $TS- columns are added by the Time Series node. The columns indicate the following for each row (that is, for each interval in the time series data):

| Column | Description |
| --- | --- |
| $TS- colname | The generated model data for each column of the original data. |
| $TSLCI- colname | The lower confidence interval value for each column of the generated model data. |
| $TSUCI- colname | The upper confidence interval value for each column of the generated model data. |
| $TS-Total | The total of the $TS- colname values for this row. |
| $TSLCI-Total | The total of the $TSLCI- colname values for this row. |
| $TSUCI-Total | The total of the $TSUCI- colname values for this row. |

---

[S7] (6B6D315FFD086296183DE20086EE752A6A2B88C8, TCM node)
[Context: TCM node (SPSS Modeler)]
# TCM node

Use this node to create a temporal causal model (TCM).

Temporal causal modeling attempts to discover key causal relationships in time series data. In temporal causal modeling, you specify a set of target series and a set of candidate inputs to those targets. The procedure then builds an autoregressive time series model for each target and includes only those inputs that have a causal relationship with the target. This approach differs from traditional time series modeling where you must explicitly specify the predictors for a target series. Since temporal causal modeling typically involves building models for multiple related time series, the result is referred to as a model system .

In the context of temporal causal modeling, the term causal refers to Granger causality. A time series X is said to "Granger cause" another time series Y if regressing for Y in terms of past values of both X and Y results in a better model for Y than regressing only on past values of Y.

---

[S8] (510BB82156702471C527D6EF7E51FE69EF746004, Time series algorithms)
[Context: Time series implementation details]
## Time series algorithms

These algorithms are available for your time series experiment. You can use the algorithms that are selected by default, or you can configure your experiment to include or exclude specific algorithms.

| Algorithm | Description |
| --- | --- |
| ARIMA | Autoregressive Integrated Moving Average (ARIMA) model is a typical time series model, which can transform non-stationary data to stationary data through differencing, and then forecast the next value by using the past values, including the lagged values and lagged forecast errors |
| BATS | The BATS algorithm combines Box-Cox Transformation, ARMA residuals, Trend, and Seasonality factors to forecast future values. |
| Ensembler | Ensembler combines multiple forecast methods to overcome accuracy of simple prediction and to avoid possible overfit. |
| Holt-Winters | Uses triple exponential smoothing to forecast data points in a series, if the series is repetitive over time (seasonal). Two types of Holt-Winters models are provided: additive Holt-Winters, and multiplicative Holt-Winters |
| Random Forest | Tree-based regression model where each tree in the ensemble is built from a sample that is drawn with replacement (for example, a bootstrap sample) from the training set. |
| Support Vector Machine (SVM) | SVMs are a type of machine learning models that can be used for both regression and classification. SVMs use a hyperplane to divide the data into separate classes. |
| Linear regression | Builds a linear relationship between time series variable and the date/time or time index with residuals that follow the AR process. |
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (A6587CBE69B6227CE1D087CC141CCF13669F2060, Data model)
[Context: Time series key functionality]
## Data model

Time series data does not have any standards for the model and data types, unlike some data types such as spatial, which are governed by a standard such as Open Geospatial Consortium (OGC). The challenge with time series data is the wide variety of functions that need to be supported, similar to that of Spark Resilient Distributed Datasets (RDD).

The data model allows for a wide variety of operations ranging across different forms of segmentation or windowing of time series, transformations or conversions of one time series to another, reducers that compute a static value from a time series, joins that join multiple time series, and collectors of time series from different time zones. The time series library enables the plug-and-play of new functions while keeping the core data structure unchangeable. The library also support numeric and categorical typed timeseries.

With time zones and various human readable time formats, a key aspect of the data model is support for Time Reference System (TRS). Every time series is associated with a TRS (system default), which can be remapped to any specific choice of the user at any time, enabling easy transformation of a specific time series or a segment of a time series. See Using time reference system .

Further, with the need for handling large scale time series, the library offers a lazy evaluation construct by providing a mechanism for identifying the maximal narrow temporal dependency. This construct is very similar to that of a Spark computation graph, which also loads data into memory on as needed basis and realizes the computations only when needed.

---

[S2] (7B8B04B66E56FA847F1ACA3218EB99F3E568EEC7, Time series overview)
[Context: Building a time series experiment]
## Time series overview

A time series experiment is a method of forecasting that uses historical observations to predict future values. The experiment automatically builds many pipelines using machine learning models, such as random forest regression and Support Vector Machines (SVMs), as well as statistical time series models, such as ARIMA and Holt-Winters. Then, the experiment recommends the best pipeline according to the pipeline performance evaluated on a holdout data set or backtest data sets.

Unlike a standard AutoAI experiment, which builds a set of pipelines to completion then ranks them. A time series experiment evaluates pipelines earlier in the process and only completes and test the best-performing pipelines.

For details on the various stages of training and testing a time series experiment, see Time series implementation details .

---

[S3] (A5D736B45EC8EC0B906E183DE5DAA8BFA4C1F2D6, Streaming Time Series node)
[Context: Streaming Time Series node (SPSS Modeler)]
# Streaming Time Series node

You use the Streaming Time Series node to build and score time series models in one step. A separate time series model is built for each target field, however model nuggets are not added to the generated models palette and the model information cannot be browsed.

Methods for modeling time series data require a uniform interval between each measurement, with any missing values indicated by empty rows. If your data does not already meet this requirement, you need to transform values as needed.

Other points of interest regarding Time Series nodes:

- Fields must be numeric.
- Date fields cannot be used as inputs.
- Partitions are ignored.

The Streaming Time Series node estimates exponential smoothing, univariate Autoregressive Integrated Moving Average (ARIMA), and multivariate ARIMA (or transfer function) models for time series and produces forecasts based on the time series data. Also available is an Expert Modeler, which attempts to automatically identify and estimate the best-fitting ARIMA or exponential smoothing model for one or more target fields.

---

[S4] (18C44D2A29B576F708BC515CEDE91227B6B4FC4E, Time Series node)
[Context: Time Series node (SPSS Modeler)]
# Time Series node

The Time Series node can be used with data in either a local or distributed environment. With this node, you can choose to estimate and build exponential smoothing, univariate Autoregressive Integrated Moving Average (ARIMA), or multivariate ARIMA (or transfer function) models for time series, and produce forecasts based on the time series data.

Exponential smoothing is a method of forecasting that uses weighted values of previous series observations to predict future values. As such, exponential smoothing is not based on a theoretical understanding of the data. It forecasts one point at a time, adjusting its forecasts as new data come in. The technique is useful for forecasting series that exhibit trend, seasonality, or both. You can choose from various exponential smoothing models that differ in their treatment of trend and seasonality.

ARIMA models provide more sophisticated methods for modeling trend and seasonal components than do exponential smoothing models, and, in particular, they allow the added benefit of including independent (predictor) variables in the model. This involves explicitly specifying autoregressive and moving average orders as well as the degree of differencing. You can include predictor variables and define transfer functions for any or all of them, as well as specify automatic detection of outliers or an explicit set of outliers.

Note:

In practical terms, ARIMA models are most useful if you want to include predictors that might help to explain the behavior of the series that is being forecast, such as the number of catalogs that are mailed or the number of hits to a company web page. Exponential smoothing models describe the behavior of the time series without attempting to understand why it behaves as it does. For example, a series that historically peaks every 12 months will probably continue to do so even if you don't know why.

An Expert Modeler option is also available, which attempts to automatically identify and estimate the best-fitting ARIMA or exponential smoothing model for one or more target variables, thus eliminating the need to identify an appropriate model through trial and error. If in doubt, use the Expert Modeler option.

---

[S5] (A69DA07F8EE0529080646A4B1EAB45C1074AB683, Creating the model)
[Context: Creating the model (SPSS Modeler)]
# Creating the model

- Double-click the Time Series node to open its properties.
- Under FIELDS , add all 5 of the markets to the Candidate Inputs lists. Also add the Total field to the Targets list.
- Under BUILD OPTIONS - GENERAL , make sure the Expert Modeler method is selected using all default settings. Doing so enables the Expert Modeler to decide the most appropriate model to use for each time series. Figure 1. Choosing the Expert Modeler method for Time Series
- Save the settings and then run the flow. A Time Series model nugget is generated. Attach it to the Time Series node.
- Attach a Table node to the Time Series model nugget and run the flow again. Figure 2. Example flow showing Time Series modeling

There are now three new rows appended to the end of the original data. These are the rows for the forecast period, in this case January to March 2004.

Several new columns are also present now. The $TS- columns are added by the Time Series node. The columns indicate the following for each row (that is, for each interval in the time series data):

| Column | Description |
| --- | --- |
| $TS- colname | The generated model data for each column of the original data. |
| $TSLCI- colname | The lower confidence interval value for each column of the generated model data. |
| $TSUCI- colname | The upper confidence interval value for each column of the generated model data. |
| $TS-Total | The total of the $TS- colname values for this row. |
| $TSLCI-Total | The total of the $TSLCI- colname values for this row. |
| $TSUCI-Total | The total of the $TSUCI- colname values for this row. |

---

[S6] (510BB82156702471C527D6EF7E51FE69EF746004, Time series algorithms)
[Context: Time series implementation details]
## Time series algorithms

These algorithms are available for your time series experiment. You can use the algorithms that are selected by default, or you can configure your experiment to include or exclude specific algorithms.

| Algorithm | Description |
| --- | --- |
| ARIMA | Autoregressive Integrated Moving Average (ARIMA) model is a typical time series model, which can transform non-stationary data to stationary data through differencing, and then forecast the next value by using the past values, including the lagged values and lagged forecast errors |
| BATS | The BATS algorithm combines Box-Cox Transformation, ARMA residuals, Trend, and Seasonality factors to forecast future values. |
| Ensembler | Ensembler combines multiple forecast methods to overcome accuracy of simple prediction and to avoid possible overfit. |
| Holt-Winters | Uses triple exponential smoothing to forecast data points in a series, if the series is repetitive over time (seasonal). Two types of Holt-Winters models are provided: additive Holt-Winters, and multiplicative Holt-Winters |
| Random Forest | Tree-based regression model where each tree in the ensemble is built from a sample that is drawn with replacement (for example, a bootstrap sample) from the training set. |
| Support Vector Machine (SVM) | SVMs are a type of machine learning models that can be used for both regression and classification. SVMs use a hyperplane to divide the data into separate classes. |
| Linear regression | Builds a linear relationship between time series variable and the date/time or time index with residuals that follow the AR process. |

---

[S7] (03DA4D2D23A65C146BA5AFD8F7175908F868F3EB, Examining the model)
[Context: Examining the model (SPSS Modeler)]
- Return to your flow canvas. Attach a new Time Plot node to the Time Series model nugget. Double-click the node to open its properties.
- Deselect the Display series in separate panel option.
- For the Series list, add the Market_4 and $TS-Market_4 fields.
- Save the properties, then right-click the Time Plot node and select Run to generate a line graph of the actual and forecast data for the first of the local markets. Notice how the forecast ( $TS-Market_4 ) line extends past the end of the actual data. You now have a forecast of expected demand for the next three months in this market. Figure 3. Time Plot of actual and forecast data for Market_4 The lines for actual and forecast data over the entire time series are very close together on the graph, indicating that this is a reliable model for this particular time series. You have a reliable model for this particular market, but what margin of error does the forecast have? You can get an indication of this by examining the confidence interval.
- Double-click the last Time Plot node in the flow (the one labeled Market_4 $TS-Market_4 ).
- Add the $TSLCI-Market_4 and $TSUCI-Market_4 fields to the Series list.
- Save the properties and run the node again.

---

[S8] (510BB82156702471C527D6EF7E51FE69EF746004, Learn more)
[Context: Time series implementation details]
## Learn more

Scoring a time series model

Parent topic: Building a time series experiment
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_18 — redbooks_eval_v1 / RB_Q058

**Question:** Why do WebSphere HTTP session programmatic invalidation (`HttpSession.invalidate()`) and persistent write frequency both affect database and JVM overhead?

**Reference answer:** Leaving sessions until the 30-minute default expiry consumes WebSphere memory, while writing persistent sessions on `End of servlet service` writes to DB2 after every `HttpServlet.service()` call; releasing sessions early reduces both JVM retention and persistence churn.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.224)
[Context: 3. Release HttpSessions when finished:]
This becomes particularly important when persistent sessions are used. There is a significant performance overhead when WebSphere Application Server has to serialize a large amount of data and write it to the database. Even if the Write contents option is enabled, if the session object contains large Java objects or collections of objects that are updated regularly, there is a significant performance penalty in persisting these objects. This penalty can be reduced by using Time based writes as described - on page 187.

For suggestions related to JSPs and servlets, please also refer to item 4., "Reduce persistent sessions database I/O" on page 203.

Notes: In general, best performance will be realized with session objects that are less than 2 KB in size. Once the session object starts to exceed 4-5 KB in size, a significant decrease in performance can be expected.

Even if session persistence is not an issue, minimizing the session object size will help to protect your Web application from scale-up disasters as user numbers increase. Large session objects will require more and more JVM memory, leaving no room to run servlets.

## 3. Release HttpSessions when finished:

HttpSession objects live inside the WebSphere servlet engine until:

- The application explicitly and programmatically releases it using the API javax.servlet.http.HttpSession.invalidate(). Quite often, programmatic invalidation is part of an application logout function.
- WebSphere Application Server destroys the allocated HttpSession when it expires (by default, after 1800 seconds or 30 minutes). WebSphere Application Server can only maintain a certain number of HttpSessions in memory. When this limit is reached, WebSphere Application Server:
- Removes the least recently used session in the case of persistent sessions.
- Denies session creation or moves it into the overflow table if the overflow flag is set in the case of in-memory sessions.

In a high volume system, it is desirable to avoid consuming memory for abandoned HttpSessions.

---

[S2] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.230)
[Context: 5. Tune multi-row persistent session management]
- Use the Specify session database cleanup schedule for invalidated sessions option. When using the End of servlet service Write frequency mode, WebSphere Application Server does not have to write out the last access time with every HTTP request. This is because WebSphere Application Server does not have to synchronize the invalidator thread's deletion with the HTTP request's access.

---

[S3] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.955)
[Context: 25.12.2 Reducing persistent store I/O > 25.12.3 Multirow persistent sessions: Database persistence]
## 25.12.2 Reducing persistent store I/O

From a performance point of view, the web developer should keep in mind the following considerations:

- SM590000 Optimize the use of the HttpSession within a servlet. Only store the minimum amount of data required in HttpSession. Data that does not have to be recovered after a cluster member fails or is shut down can be best kept elsewhere, such as in a hash table. Recall that HttpSession is intended to be used as a temporary store for state information between browser invocations.
- SM590000 Specify session=false in the JSP directive for JSP pages that do not need to access the session object.
- SM590000 Use time-based write frequency mode to greatly reduce the amount of I/O, because the persistent store updates are deferred up to a configurable number of seconds. Using this mode, all of the outstanding updates for a web application are written periodically based on the configured write interval.
- SM590000 Use the Schedule sessions cleanup option. When using the "End of servlet service write frequency" mode, WebSphere does not have to write out the last access time with every HTTP request. WebSphere does not have to synchronize the invalidator thread's deletion with the HTTP request's access.

---

[S4] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.950)
[Context: 25.10 Session listeners]
- SM590000 For persistent sessions, the administrator can specify times when the scan runs. This feature has the following benefits when used with a persistent session:
- Persistent store scans can be scheduled during periods that normally have low demand. This method avoids slowing down online applications due to contention in the persistent store.
- When this setting is used with the "End of servlet service write frequency" option, WebSphere does not have to write the last access time with every HTTP request. The reason is that WebSphere does not have to synchronize the invalidator thread's deletion with the HTTP request access.

You can find the schedule sessions cleanup setting in the "Session management" settings under the "Custom tuning" parameters for distributed environments (select Custom Settings).

If you are going to use session cleanup, be aware of these considerations:

- HttpSession timeouts are not enforced. Instead, all invalidation processing is handled at the configured invalidation times.
- With listeners, processing is potentially delayed by this configuration. Do not use session cleanup scheduling if you use listeners. We discuss session listeners in 25.10, "Session listeners" on page 926.

---

[S5] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.212)
[Context: - End of servlet service:]
Figure 4-12 Configure persistence tuning

<!-- image -->

The three properties associated with tuning persistence are write frequency, write contents, and cleanup of invalidated sessions in the database.

- SM590000 Write frequency:

This group of options defines how often the HTTP session data is written to the persistent session database.

## - End of servlet service:

With this option, WebSphere Application Server writes the session data to the session database at the completion of the HttpServlet.service() method call. Exactly what is written depends on the Write contents setting.

Note: The last access time attribute is always updated each time the session is accessed by the servlet or JSP. This done to make sure the session does not time out.

If you choose the End of servlet service option, each servlet or JSP access will result in a corresponding database update of the last access time. If you select the Manual update option, the update of the last access time in database occurs on sync() call or at later time.

---

[S6] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.209)
[Context: 4.4 Session database]
All information stored in a persistent session database must be serialized. As a result all of the objects held by a session must implement java.io.Serializable if the session needs to be stored in a persistent session database. Refer to 2.9.19, "Ensure that session objects are serializable" on page 63 for guidelines on making session objects java.io.Serializable.

Attention: WebSphere Application Server only serializes attributes that are marked as Serializable. WebSphere Application Server traps non-serializable exceptions and writes them to the standard output log. The application is not aware of the NotSerializableException, and the problem is not detected until you attempt to use the missing data.

Persistent session management does not impact the session API, and Web applications require no API changes to support persistent session management. However, applications storing non-serializable objects in their sessions require modification before switching to persistent session management.

Attention: Session data is stored to the persistent store based on the Write frequency and Write contents option selected, and is not related to the cache overflow algorithm. The details of storing sessions in persistent store are discussed in 4.4.1, "Detailed description" on page 184.

Figure 4-9 on page 180 shows how the administrator can configure an Invalidation timeout parameter. If a timeout value is set, it specifies the number of minutes since the session object was last accessed, after which the session can be removed from the in-memory cache and the database if persistent sessions are used.

If the user no longer needs the session object because they went through the logoff process for the site, the session becomes an excellent candidate for invalidation. Invalidating a session removes it from the session cache, as well as from the session database.

WebSphere Application Server offers three methods for invalidation session objects:

---

[S7] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.214)
[Context: - End of servlet service: > - Manual update: > - Time based:]
Because of these changes, WebSphere Application Server provided the session affinity mechanism for ensuring that an HTTP request is routed to the Web application handling its HttpSession. This assurance still holds in a work load management (WLM) environment when using persistent HttpSessions. This means that the necessity to immediately write the session data to the database can now be relaxed somewhat in these environments (as well as non-clustered environments), since the database is now really only used for "failover" and "session cache full" scenarios.

Given these circumstances, it is now possible to gain potential performance improvements by reducing the frequency of database writes.

With this option, WebSphere Application Server can significantly reduce the I/O to the session database caused by the last access time updates. The last access time attribute of the HTTP session is updated every time the servlet or JSP accesses the session. The servlet or JSP does not have to update the session, just access it. When persistent session management is enabled, the changed last access time will be written to the database. If write at End of servlet service mode is enabled, then WebSphere Application Server could be writing to the session database every time it process an HTTP request. This can be a significant overhead. By using the time based mode, these updates to the database would be deferred, and done in a single transaction. Only the latest change to the last access time of the session will be written.

Note: Time based writes requires session affinity for session data integrity.

- SM590000 Write contents:

These options control what is written to the session database.

- Only updated attributes:

It writes only the HttpSession properties that have been updated via setAttribute() and removeAttribute().

- All session attributes:

It writes all the HttpSession properties to the database.

---

[S8] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.72)
## 2.9.2 Release HttpSessions when finished

HttpSession objects live inside WebSphere Application Server until one of the following occurs:

- SM590000 The application explicitly and programmatically releases it using the API, javax.servlet.http.HttpSession.invalidate(). Quite often, programmatic invalidation is part of an application logout function.
- SM590000 WebSphere Application Server destroys the allocated HttpSession when it expires based on session management configuration parameters - the default is 30 minutes.

WebSphere Application Server maintains a certain number of HttpSessions in memory based on configuration parameters.

Therefore, release each HttpSession programmatically, or with lower HttpSession expiry thresholds, depending upon the application.

Figure 2-17 shows an example of explicit HttpSession invalidation.

Figure 2-17 Explicit HttpSession invalidation
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.224)
[Context: 3. Release HttpSessions when finished:]
This becomes particularly important when persistent sessions are used. There is a significant performance overhead when WebSphere Application Server has to serialize a large amount of data and write it to the database. Even if the Write contents option is enabled, if the session object contains large Java objects or collections of objects that are updated regularly, there is a significant performance penalty in persisting these objects. This penalty can be reduced by using Time based writes as described - on page 187.

For suggestions related to JSPs and servlets, please also refer to item 4., "Reduce persistent sessions database I/O" on page 203.

Notes: In general, best performance will be realized with session objects that are less than 2 KB in size. Once the session object starts to exceed 4-5 KB in size, a significant decrease in performance can be expected.

Even if session persistence is not an issue, minimizing the session object size will help to protect your Web application from scale-up disasters as user numbers increase. Large session objects will require more and more JVM memory, leaving no room to run servlets.

## 3. Release HttpSessions when finished:

HttpSession objects live inside the WebSphere servlet engine until:

- The application explicitly and programmatically releases it using the API javax.servlet.http.HttpSession.invalidate(). Quite often, programmatic invalidation is part of an application logout function.
- WebSphere Application Server destroys the allocated HttpSession when it expires (by default, after 1800 seconds or 30 minutes). WebSphere Application Server can only maintain a certain number of HttpSessions in memory. When this limit is reached, WebSphere Application Server:
- Removes the least recently used session in the case of persistent sessions.
- Denies session creation or moves it into the overflow table if the overflow flag is set in the case of in-memory sessions.

In a high volume system, it is desirable to avoid consuming memory for abandoned HttpSessions.

---

[S2] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.955)
[Context: 25.12.2 Reducing persistent store I/O > 25.12.3 Multirow persistent sessions: Database persistence]
## 25.12.2 Reducing persistent store I/O

From a performance point of view, the web developer should keep in mind the following considerations:

- SM590000 Optimize the use of the HttpSession within a servlet. Only store the minimum amount of data required in HttpSession. Data that does not have to be recovered after a cluster member fails or is shut down can be best kept elsewhere, such as in a hash table. Recall that HttpSession is intended to be used as a temporary store for state information between browser invocations.
- SM590000 Specify session=false in the JSP directive for JSP pages that do not need to access the session object.
- SM590000 Use time-based write frequency mode to greatly reduce the amount of I/O, because the persistent store updates are deferred up to a configurable number of seconds. Using this mode, all of the outstanding updates for a web application are written periodically based on the configured write interval.
- SM590000 Use the Schedule sessions cleanup option. When using the "End of servlet service write frequency" mode, WebSphere does not have to write out the last access time with every HTTP request. WebSphere does not have to synchronize the invalidator thread's deletion with the HTTP request's access.

---

[S3] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.214)
[Context: - End of servlet service: > - Manual update: > - Time based:]
Because of these changes, WebSphere Application Server provided the session affinity mechanism for ensuring that an HTTP request is routed to the Web application handling its HttpSession. This assurance still holds in a work load management (WLM) environment when using persistent HttpSessions. This means that the necessity to immediately write the session data to the database can now be relaxed somewhat in these environments (as well as non-clustered environments), since the database is now really only used for "failover" and "session cache full" scenarios.

Given these circumstances, it is now possible to gain potential performance improvements by reducing the frequency of database writes.

With this option, WebSphere Application Server can significantly reduce the I/O to the session database caused by the last access time updates. The last access time attribute of the HTTP session is updated every time the servlet or JSP accesses the session. The servlet or JSP does not have to update the session, just access it. When persistent session management is enabled, the changed last access time will be written to the database. If write at End of servlet service mode is enabled, then WebSphere Application Server could be writing to the session database every time it process an HTTP request. This can be a significant overhead. By using the time based mode, these updates to the database would be deferred, and done in a single transaction. Only the latest change to the last access time of the session will be written.

Note: Time based writes requires session affinity for session data integrity.

- SM590000 Write contents:

These options control what is written to the session database.

- Only updated attributes:

It writes only the HttpSession properties that have been updated via setAttribute() and removeAttribute().

- All session attributes:

It writes all the HttpSession properties to the database.

---

[S4] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.943)
[Context: Time-based writes to the session database]
## Time-based writes to the session database

Using the time-based write option writes session data to the persistent store at a defined write interval.

WebSphere provides the session affinity mechanism that assures an HTTP request is routed to the web application that handles its HttpSession. This assurance still holds in a WLM environment when using persistent HttpSession. Thus, the necessity to write the session data immediately to the persistent store can be relaxed somewhat in these environments as well as in non-clustered environments, because the persistent store is used only for failover and session cache full scenarios.

With this in mind, you can possibly gain potential performance improvements by reducing the frequency of persistent store writes.

Note: Time-based writes requires session affinity for session data integrity.

The following details apply to time-based writes:

- SM590000 The expiration of the write interval does not necessitate a write to the persistent store unless the session has been touched (the getAttribute(), setAttribute(), or removeAttribute() method was called since the last write).

---

[S5] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.950)
[Context: 25.10 Session listeners]
- SM590000 For persistent sessions, the administrator can specify times when the scan runs. This feature has the following benefits when used with a persistent session:
- Persistent store scans can be scheduled during periods that normally have low demand. This method avoids slowing down online applications due to contention in the persistent store.
- When this setting is used with the "End of servlet service write frequency" option, WebSphere does not have to write the last access time with every HTTP request. The reason is that WebSphere does not have to synchronize the invalidator thread's deletion with the HTTP request access.

You can find the schedule sessions cleanup setting in the "Session management" settings under the "Custom tuning" parameters for distributed environments (select Custom Settings).

If you are going to use session cleanup, be aware of these considerations:

- HttpSession timeouts are not enforced. Instead, all invalidation processing is handled at the configured invalidation times.
- With listeners, processing is potentially delayed by this configuration. Do not use session cleanup scheduling if you use listeners. We discuss session listeners in 25.10, "Session listeners" on page 926.

---

[S6] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.1016)
[Context: 28.5 Session management tuning > 28.5.1 Session performance considerations > 28.5.2 Session management tuning]
| Feature or option                | Goal                                                                       | Applies to sessions in memory, database, or memory-to-memory   |
|----------------------------------|----------------------------------------------------------------------------|----------------------------------------------------------------|
| Base in-memory session pool size | Fully utilize system capacity without overburdening system.                | All                                                            |
| Write contents                   | Allow flexibility in determining what session data to write                | Database                                                       |
| Scheduled invalidation           | Minimize contention between session requests and invalidation of sessions. | Database                                                       |
| Table space and row size         | Increase efficiency of write operations to database.                       | Database (DB2 only)                                            |

WebSphere Application Server provides predefined performance tuning options for the following distributed session persistence tuning parameters:

- SM590000 Write frequency settings: How often session data is written
- SM590000 Write contents settings: How much data is written
- SM590000 Session cleanup settings: When the invalid sessions are removed from the system

To view and edit the tuning parameters:

---

[S7] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.229)
## 4. Reduce persistent sessions database I/O

Every time that a servlet or JSP accesses an HTTP session, the last access time is updated on the session object. This is done to make sure that the session does not time out. The last access time is updated even if the servlet does not call getAttribute() or setAttribute(). It only has to call getSession().

When persistent session management is enabled, the change to the last access time is written to the database. The Write contents option specifies what data is written to the database. When the End of servlet service Write frequency mode is enabled, the session is written at the end of the call to the service() method for the servlet or JSP. This can easily lead to a situation where WebSphere Application Server is writing the session to the database every time an HTTP request is processed. This is true even if the servlet or JSP only reads from the session.

For JSPs this is a particular concern. In compliance with the J2EE specification, by default, JSPs access the session object each time they are executed. This means that the last access time is changed and written to the database each time WebSphere Application Server executes the JSP.

From a performance point of view, the Web developer should consider the following:

- Optimize the use of the HttpSession within a servlet. Only store the minimum amount of data required in HttpSession. Data that does not have to be recovered after a clone fails, or is shut down may be best kept elsewhere, such as in a hash table. Recall that HTTP session is intended to be used as a temporary store for state information between browser invocations.
- JSPs that do not need to access the session object should use the JSP directive in Example 4-3. This tells the JSP container that you will not be accessing the session. This stops the last accessed time being updated during JSP execution.

Example 4-3 Directive to stop a JSP updating the session last accessed time

---

[S8] (IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf, p.230)
[Context: 5. Tune multi-row persistent session management]
- Use the Specify session database cleanup schedule for invalidated sessions option. When using the End of servlet service Write frequency mode, WebSphere Application Server does not have to write out the last access time with every HTTP request. This is because WebSphere Application Server does not have to synchronize the invalidator thread's deletion with the HTTP request's access.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_19 — redbooks_eval_v1 / RB_Q061

**Question:** How do WebSphere core groups, HA policies, and core group bridge access points support cell-wide singleton failover?

**Reference answer:** Each core group runs a coordinator and HA policies within its boundary (DefaultCoreGroup by default), singleton failover relies on the High Availability Manager enabled across cluster members, and multi-core-group cells communicate across bridge interfaces in Core Group Access Points.

**Benchmark unanswerable:** False

### Context A (7 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.575)
[Context: High-availability groups]
A cell must contain at least one core group, although multiple core groups are supported. Each core group contains a core group coordinator to manage its HA relationships and a set of HA policies that are used to manage the highly-available components within that core group.

WebSphere Application Server provides one standard core group, the DefaultCoreGroup, that is created during installation. New server instances are added to the default core group as they are created.

In most cases, one core group is sufficient for establishing an HA environment. However, certain topologies require the use of multiple core groups. A basic rule is that all members of a core group require full IP visibility. Therefore, you have to create multiple core groups if you spread the application servers of your cell across different firewall zones.

If you have more than 50 servers in a cell: A large number of application servers in a cell increases the processing impact of core group services and server startup times. Consider creating additional core groups when you have more than 50 servers in a cell.

If you are using a DMZ secure proxy server with dynamic routing, the routing information is exchanged using core groups. In this case, you need to create a tunnel access point group to establish a core group bridge tunnel between the core groups that are running on both sides of the firewall.

The core group contains a bridge service that supports cluster services that span multiple core groups. Core groups are connected by access point groups. A core group access point defines a set of bridge interfaces that resolve IP addresses and ports. It is through this set of bridge interfaces that the core group bridge provides access to a core group.

When moving core group members to new core groups, remember the following information:

- SM590000 Each server process within a cell can only be a member of one core group.
- SM590000 If a cluster is defined for the cell, all cluster members must belong to the same core group.

---

[S2] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.563)
[Context: High availability groups]
WebSphere Application Server provides one standard core group, the DefaultCoreGroup, that is created during installation. New server instances are added to the default core group as they are created.

In most cases, one core group is sufficient for establishing an HA environment. However, certain topologies require the use of multiple core groups. A basic rule is that all members of a core group require full IP visibility. Therefore, you have to create multiple core groups if you spread the application servers of your cell across different firewall zones.

If you have more than 50 servers in a cell: A large number of application servers in a cell increases the processing impact of core group services and server startup times. Consider creating additional core groups when you have more than 50 servers in a cell.

If you are using a DMZ secure proxy server with dynamic routing, the routing information is exchanged using core groups. In this case, you need to create a tunnel access point group to establish a core group bridge tunnel between the core groups that are running on both sides of the firewall.

The core group contains a bridge service that supports cluster services that span multiple core groups. Core groups are connected by access point groups. A core group access point defines a set of bridge interfaces that resolve IP addresses and ports. It is through this set of bridge interfaces that the core group bridge provides access to a core group.

When moving core group members to new core groups, remember the following information:

- SM590000 Each server process within a cell can only be a member of one core group.
- SM590000 If a cluster is defined for the cell, all cluster members must belong to the same core group.

Network communication between all members of a core group is essential. The network environment must consist of a fast local area network with full IP visibility and bidirectional communication between all core group members. IP visibility means that each member is entirely receptive to the communications of any other core group member.

---

[S3] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.368)
[Context: High availability groups]
WebSphere Application Server provides one standard core group, the DefaultCoreGroup, that is created during installation. New server instances are added to the default core group as they are created.

In most cases, one core group is sufficient for establishing a high availability environment. However, certain topologies require the use of multiple core groups. A basic rule is that all members of a core group require full IP visibility. Therefore, if you spread the application servers of the cell across different firewall zones, you must create multiple core groups.

Tip: Having many application servers in a cell increases the resource impact of core group services and server start times. Consider creating more core groups when you have more than 50 servers in a cell.

If you are using a DMZ Secure Proxy Server with dynamic routing, the routing information is exchanged by using core groups. In this case, create a tunnel access point group to establish a core group bridge tunnel between the core groups that run on either side of the firewall.

The core group contains a bridge service that supports cluster services that span multiple core groups. Core groups are connected by access point groups. A core group access point defines a set of bridge interfaces that resolve IP addresses and ports. It is through this set of bridge interfaces that the core group bridge provides access to a core group.

When you move core group members to new core groups, remember the following information:

- SM590000 Each server process within a cell can be a member of only one core group.
- SM590000 If a cluster is defined for the cell, all cluster members must belong to the same core group.

Network communication between all members of a core group is essential. The network environment must consist of a fast local area network (LAN) with full IP visibility and bidirectional communication between all core group members. IP visibility means that each member is receptive to the communications of any other core group member.

---

[S4] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.686)
[Context: Bridging core groups]
Example 17-1 Message HMGR0226I output

ExtendedMessage: BBOO0222I: HMGR0226I: The core stack configuration parameter IBM\_CS\_WIRE\_FORMAT\_VERSION has been set to 6.0.2.31.

Example 17-2 Message DCSV0005I output

ExtendedMessage: BBOO0222I: DCSV0005I: DCS Stack DefaultCoreGroup at Member bbocell\bbodmgr\dmgr: Started. Stack version information: DCSBV\_WAS6\_1\_20060409. Stack protocol information: 61002.

Support note: If you are running on Version 7.0.0.1 or later, set the IBM\_CS\_HAM\_PROTOCOL\_VERSION core group custom property to 6.0.2.31 for all core groups to avoid a possible high availability state outage during core group bridge failover. When this custom property is set to 6.0.2.31, the remaining bridges recover the high availability state of the failed bridge without the data being unavailable in the local core group.

## Bridging core groups

If members of different core groups need to share WLM routing information, use the core group bridge service to connect these core groups. The core group bridge service uses access point groups to connect the core groups. A core group access point defines a set of bridge interfaces that resolve to IP addresses and ports. The core group bridge service uses this set of bridge interfaces to enable members of one core group to communicate with members of another core group.

To create a core group bridge service for two core groups within the same cell with mesh topology, complete the following steps:

1. Click Servers → Core Groups → Core group bridge settings.
2. Select Access point groups under Additional Properties, as shown in Figure 17-16.

Figure 17-16 Access point groups

<!-- image -->

---

[S5] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.688)
[Context: Bridging core groups]
Example 18-1 Message HMGR0226I output

ExtendedMessage: BBOO0222I: HMGR0226I: The core stack configuration parameter IBM\_CS\_WIRE\_FORMAT\_VERSION has been set to 6.0.2.31.

Example 18-2 Message DCSV0005I output

ExtendedMessage: BBOO0222I: DCSV0005I: DCS Stack DefaultCoreGroup at Member bbocell\bbodmgr\dmgr: Started. Stack version information: DCSBV\_WAS6\_1\_20060409. Stack protocol information: 61002.

Support note: If you are running on Version 7.0.0.1 or later, set the IBM\_CS\_HAM\_PROTOCOL\_VERSION core group custom property to 6.0.2.31 for all core groups to avoid a possible high-availability state outage during core group bridge failover. When this custom property is set to 6.0.2.31, the remaining bridges recover the high-availability state of the failed bridge without the data being unavailable in the local core group.

## Bridging core groups

If members of different core groups need to share WLM routing information, use the core group bridge service to connect these core groups. The core group bridge service uses access point groups to connect the core groups. A core group access point defines a set of bridge interfaces that resolve to IP addresses and ports. The core group bridge service uses this set of bridge interfaces to enable members of one core group to communicate with members of another core group.

To create a core group bridge service for two core groups within the same cell with mesh topology, complete the following steps:

1. Click Servers → Core Groups → Core group bridge settings.
2. Select Access point groups under Additional Properties, as shown in Figure 18-16.

Figure 18-16 Access point groups

<!-- image -->

---

[S6] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.562)
[Context: Core group]
## Core group

A core group is an HA domain that consists of a set of processes in the same cell that can establish HA relationships directly. Highly available components can fail over only to another process in the same core group, and replication can occur only between members of the same core group.

A cell must contain at least one core group, although multiple core groups are supported. Each core group contains a core group coordinator to manage its HA relationships and a set of HA policies that are used to manage the highly available components within that core group.

---

[S7] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.116)
[Context: 3.6.7 High availability > 3.6.8 Core groups]
## 3.6.8 Core groups

In a high availability environment, a group of clusters can be defined as a core group. A core group is a high availability domain that consists of a set of processes in the same cell that can directly establish high availability relationships. Highly available components can fail over only to another process in the same core group. Replication can occur only between members of the same core group.

All of the application servers that are defined as members of a cluster included in a core group are automatically members of that core group. Every deployment manager, node agent, application server, and proxy server is a member of a core group. When a process is created, it is automatically added to a core group. A cell, by default, contains a single core group, called DefaultCoreGroup. All processes in the cell are initially members of this core group. A single core group is usually sufficient. However, you might want to define multiple core groups if there are many processes in the cell and the core group protocols consume correspondingly large amounts of resources. You might also define them if the core group protocols need tuning or configuring to use values that work best with smaller numbers of core group members.

A cell must contain at least one core group, although multiple core groups are supported. Each core group contains a core group coordinator to manage its high availability relationships. Each group also contains a set of high availability policies that are used to manage the highly available components within that core group. You can also have servers within the core group that are not part of any cluster. If members of different core groups must share workload management or on-demand configuration routing information, use the core group bridge service to connect these core groups. The core groups can communicate within the same cell or across cells.
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (7 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.575)
[Context: High-availability groups]
A cell must contain at least one core group, although multiple core groups are supported. Each core group contains a core group coordinator to manage its HA relationships and a set of HA policies that are used to manage the highly-available components within that core group.

WebSphere Application Server provides one standard core group, the DefaultCoreGroup, that is created during installation. New server instances are added to the default core group as they are created.

In most cases, one core group is sufficient for establishing an HA environment. However, certain topologies require the use of multiple core groups. A basic rule is that all members of a core group require full IP visibility. Therefore, you have to create multiple core groups if you spread the application servers of your cell across different firewall zones.

If you have more than 50 servers in a cell: A large number of application servers in a cell increases the processing impact of core group services and server startup times. Consider creating additional core groups when you have more than 50 servers in a cell.

If you are using a DMZ secure proxy server with dynamic routing, the routing information is exchanged using core groups. In this case, you need to create a tunnel access point group to establish a core group bridge tunnel between the core groups that are running on both sides of the firewall.

The core group contains a bridge service that supports cluster services that span multiple core groups. Core groups are connected by access point groups. A core group access point defines a set of bridge interfaces that resolve IP addresses and ports. It is through this set of bridge interfaces that the core group bridge provides access to a core group.

When moving core group members to new core groups, remember the following information:

- SM590000 Each server process within a cell can only be a member of one core group.
- SM590000 If a cluster is defined for the cell, all cluster members must belong to the same core group.

---

[S2] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.563)
[Context: High availability groups]
WebSphere Application Server provides one standard core group, the DefaultCoreGroup, that is created during installation. New server instances are added to the default core group as they are created.

In most cases, one core group is sufficient for establishing an HA environment. However, certain topologies require the use of multiple core groups. A basic rule is that all members of a core group require full IP visibility. Therefore, you have to create multiple core groups if you spread the application servers of your cell across different firewall zones.

If you have more than 50 servers in a cell: A large number of application servers in a cell increases the processing impact of core group services and server startup times. Consider creating additional core groups when you have more than 50 servers in a cell.

If you are using a DMZ secure proxy server with dynamic routing, the routing information is exchanged using core groups. In this case, you need to create a tunnel access point group to establish a core group bridge tunnel between the core groups that are running on both sides of the firewall.

The core group contains a bridge service that supports cluster services that span multiple core groups. Core groups are connected by access point groups. A core group access point defines a set of bridge interfaces that resolve IP addresses and ports. It is through this set of bridge interfaces that the core group bridge provides access to a core group.

When moving core group members to new core groups, remember the following information:

- SM590000 Each server process within a cell can only be a member of one core group.
- SM590000 If a cluster is defined for the cell, all cluster members must belong to the same core group.

Network communication between all members of a core group is essential. The network environment must consist of a fast local area network with full IP visibility and bidirectional communication between all core group members. IP visibility means that each member is entirely receptive to the communications of any other core group member.

---

[S3] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.700)
[Context: 17.3 Failover and failback > 17.3.1 High availability and failover of singletons > Transaction Service]
4. Click Show servers to display core group servers that are hosting active high availability group members. To display high availability groups, specify the name=value pairs or * in the "Group name properties" field and click Show groups, as shown in Figure 17-39.

Figure 17-39 Group name properties

<!-- image -->

## 17.3 Failover and failback

Failover is one of the techniques of fault tolerance. It is used to make the system to some degree survive faults and failures.

In this section, we discuss WebSphere Application Server for z/OS failover capabilities.

## 17.3.1 High availability and failover of singletons

Singleton failover is a cluster-based service. High availability manager has to be enabled on all the members. Failover and subsequent failback depend on the options selected in the high availability service policy. The Preferred servers list option is provided to allow the service run exclusively on the servers in the list in a preferred order. External resources and any other dependencies must be available to all the members that are to run the service in case of a failure of the primary. External clustering software can be used to complement the failover and failback processing.

WebSphere Application Server provides failover and recovery for the following singleton services:

- SM590000 Transaction Service
- SM590000 Service integration bus

## Transaction Service

Transaction service peer recovery processing can only take place between members of the same server cluster. The Transaction Manager supports three different high availability policies to achieve the recovery of transaction logs in a highly available manner:

- SM590000 One of N policy

This policy is the default style of peer recovery initiation. If an application server fails, the high availability manager selects another server to perform peer recovery processing on behalf of the failed server.

---

[S4] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.368)
[Context: High availability groups]
WebSphere Application Server provides one standard core group, the DefaultCoreGroup, that is created during installation. New server instances are added to the default core group as they are created.

In most cases, one core group is sufficient for establishing a high availability environment. However, certain topologies require the use of multiple core groups. A basic rule is that all members of a core group require full IP visibility. Therefore, if you spread the application servers of the cell across different firewall zones, you must create multiple core groups.

Tip: Having many application servers in a cell increases the resource impact of core group services and server start times. Consider creating more core groups when you have more than 50 servers in a cell.

If you are using a DMZ Secure Proxy Server with dynamic routing, the routing information is exchanged by using core groups. In this case, create a tunnel access point group to establish a core group bridge tunnel between the core groups that run on either side of the firewall.

The core group contains a bridge service that supports cluster services that span multiple core groups. Core groups are connected by access point groups. A core group access point defines a set of bridge interfaces that resolve IP addresses and ports. It is through this set of bridge interfaces that the core group bridge provides access to a core group.

When you move core group members to new core groups, remember the following information:

- SM590000 Each server process within a cell can be a member of only one core group.
- SM590000 If a cluster is defined for the cell, all cluster members must belong to the same core group.

Network communication between all members of a core group is essential. The network environment must consist of a fast local area network (LAN) with full IP visibility and bidirectional communication between all core group members. IP visibility means that each member is receptive to the communications of any other core group member.

---

[S5] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.702)
[Context: 18.3 Failover and failback > 18.3.1 High availability and failover of singletons > Transaction service]
4. Click Show servers to display core group servers that are hosting active high-availability group members. To display high-availability groups, specify the name=value pairs or * in the Group name properties field, and click Show groups, as shown in Figure 18-39.

Figure 18-39 Group name properties

<!-- image -->

## 18.3 Failover and failback

Failover is one of the techniques of fault tolerance. It is used to make the system to some degree survive faults and failures.

In this section, we discuss WebSphere Application Server for z/OS failover capabilities.

## 18.3.1 High availability and failover of singletons

Singleton failover is a cluster-based service. High availability manager has to be enabled on all the members. Failover and subsequent failback depend on the options selected in the high availability service policy. The Preferred servers list option is provided to allow the service to run exclusively on the servers in the list in a preferred order. External resources and any other dependencies must be available to all the members that are to run the service in case of a failure of the primary. External clustering software can be used to complement the failover and failback processing.

WebSphere Application Server provides failover and recovery for the following singleton services:

- SM590000 Transaction service
- SM590000 Service integration bus

## Transaction service

Transaction service peer recovery processing can only take place between members of the same server cluster. The Transaction Manager supports three different high-availability policies to achieve the recovery of transaction logs in a highly-available manner:

- SM590000 One of N policy

This policy is the default style of peer recovery initiation. If an application server fails, the high availability manager selects another server to perform peer recovery processing on behalf of the failed server.

---

[S6] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.686)
[Context: Bridging core groups]
Example 17-1 Message HMGR0226I output

ExtendedMessage: BBOO0222I: HMGR0226I: The core stack configuration parameter IBM\_CS\_WIRE\_FORMAT\_VERSION has been set to 6.0.2.31.

Example 17-2 Message DCSV0005I output

ExtendedMessage: BBOO0222I: DCSV0005I: DCS Stack DefaultCoreGroup at Member bbocell\bbodmgr\dmgr: Started. Stack version information: DCSBV\_WAS6\_1\_20060409. Stack protocol information: 61002.

Support note: If you are running on Version 7.0.0.1 or later, set the IBM\_CS\_HAM\_PROTOCOL\_VERSION core group custom property to 6.0.2.31 for all core groups to avoid a possible high availability state outage during core group bridge failover. When this custom property is set to 6.0.2.31, the remaining bridges recover the high availability state of the failed bridge without the data being unavailable in the local core group.

## Bridging core groups

If members of different core groups need to share WLM routing information, use the core group bridge service to connect these core groups. The core group bridge service uses access point groups to connect the core groups. A core group access point defines a set of bridge interfaces that resolve to IP addresses and ports. The core group bridge service uses this set of bridge interfaces to enable members of one core group to communicate with members of another core group.

To create a core group bridge service for two core groups within the same cell with mesh topology, complete the following steps:

1. Click Servers → Core Groups → Core group bridge settings.
2. Select Access point groups under Additional Properties, as shown in Figure 17-16.

Figure 17-16 Access point groups

<!-- image -->

---

[S7] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.681)
[Context: On-demand configuration routing > State data exchange > 18.2.2 Core groups]
A cell must contain at least one core group, although multiple core groups are supported. By default, a cell has a single core group called DefaultCoreGroup. A single core group is usually sufficient. However, some topologies or special circumstances require multiple core groups. Bridges can be established between core groups.

By default, every deployment manager, node agent, application server, and proxy server is a member of a core group and has the high availability manager service enabled. When a process is created, it is added automatically to a core group. The core group membership is stored in a WebSphere Application Server configuration document. You can move processes from one core group to another. When a core group member starts, the core group transport and the associated default Discovery Protocol, default Failure Detection Protocol, and View Synchrony Protocol also start.

Figure 18-6 shows the high availability manager protocol traffic within a core group.

Figure 18-6 Core group DCS traffic

<!-- image -->

Each core group contains a core group coordinator to manage its high-availability relationships and a set of high-availability policies that are used to manage the highly-available components within that core group.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_20 — techqa_rag_eval_v1.1 / TRAIN_Q569

**Question:** Authorization failed.: The Authorization Code entered is not for this product/version.

If you have multiple Authorization Codes, please check you have entered the correct one. 

**Reference answer:** Please check that your authorization code matches the version and software product you are trying to license. The product and version of the authorization code must match that of the installed product. For assistance with your authorization codes, please visit the Predictive Analytics Community Get Help page https://developer.ibm.com/predictiveanalytics/get-help/ [https://developer.ibm.com/predictiveanalytics/get-help/], for direct links to the License Key Center and information about your Support options.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21486143.txt, Cause)
[Context: IBM Error message: 'authorization failed' and 'authorization code entered is not for this product/version' when attempting to license IBM SPSS Statistics or Modeler/ - United States]
CAUSE
The authorization code product and/or version does not match that of your installed product.

---

[S2] (swg21486143.txt, Overview)
[Context: IBM Error message: 'authorization failed' and 'authorization code entered is not for this product/version' when attempting to license IBM SPSS Statistics or Modeler/ - United States > Overview]
# IBM Error message: 'authorization failed' and 'authorization code entered is not for this product/version' when attempting to license IBM SPSS Statistics or Modeler/ - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When attempting to license an SPSS product, I am getting the following error message.

Authorization in progress ... (xxxxxxxxxxxxxxxxxxxx)
Authorization failed.: The authorization code entered is not for this product/version. If you have multiple Authorization Codes, please check you have entered the correct one.
***End Of Transaction.***
One or more codes failed.
Click "Next" to license authorization via e-mail.

What can I do to correct this problem?

---

[S3] (swg21638833.txt, Cause)
[Context: IBM Error received when running the IBM SPSS License Authorization Wizard - United States]
CAUSE
The most common cause of this message is by accidentally typing an invalid authorization code. For example, an "f" was entered as '1', a "6" was entered as '5' and so on. Please ensure that the authorization code entered is correct.
Also note that Authorization Codes only contain letters between "A" to "F".

---

[S4] (swg21486099.txt, Resolving The Problem)
[Context: IBM Why am I receiving a message with 'Error Code 201' and ' License generation failed'? - United States]
RESOLVING THE PROBLEM
The 'Error 201' with 'License generation failed' message is typically caused by the following: 

 * Expired authorization code (activation key). 
 * Authorization code (activation key) is for a different product version.


If you have installed a new version of an IBM SPSS product but are using a previously possessed code, the authorization code is likely not correct for the newly-installed product. Please contact your organization's IBM SPSS product coordinator to acquire a new authorization code correct for the new product version. If you installed a previously-installed version of an IBM SPSS product and using a previously possessed authorization code, the code is most likely expired. Please contact your organization's IBM SPSS product coordinator to acquire a new, unexpired authorization code.

---

[S5] (swg21483046.txt, Resolving The Problem)
[Context: IBM SPSS Text Analytics licensing error.  How to determine I am using the correct authorization code? - United States]
RESOLVING THE PROBLEM
Each of our SPSS products come with a unique 20 character alpha-numeric code called an authorization code. These codes are specific not only to the product that needs to be installed, but the version of the product as well. Documentation that is provided by the SPSS sales department or your distributor defines what specific product and version your authorization code can be used for.

If you have any questions about your authorization code, please feel free to contact Client Care at tsmail@us.ibm.com

---

[S6] (swg21377133.txt, Symptom)
[Context: IBM Infosphere Change Data Capture (Transformation Server) is not properly authorized to operate at this time - United States]
SYMPTOM
The product fails to start with the error message: authorization code is <current code>; the current version number is <V#R#M#>; the system serial number is <system serial #>; and the system model number is <model #>. Compare this information to the Authorization information provided with your software.

---

[S7] (swg21627644.txt, Overview)
[Context: IBM Authorization in progress... Authorization failed.: Authorization Error - United States > Overview]
# IBM Authorization in progress... Authorization failed.: Authorization Error - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Customer is trying to activate the 20 Alpha-Numeric Authorization Code after the software installation.
-- OR --
Customer is trying to activate the 20 Alpha-Numeric Authorization Code by launching the License Authorization Wizard.

---

[S8] (swg21486099.txt, Cause)
[Context: IBM Why am I receiving a message with 'Error Code 201' and ' License generation failed'? - United States]
CAUSE
Expired Authorization Code. 

Invalid Authorization Code.
Invalid Lock Code
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21486143.txt, Overview)
[Context: IBM Error message: 'authorization failed' and 'authorization code entered is not for this product/version' when attempting to license IBM SPSS Statistics or Modeler/ - United States > Overview]
# IBM Error message: 'authorization failed' and 'authorization code entered is not for this product/version' when attempting to license IBM SPSS Statistics or Modeler/ - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When attempting to license an SPSS product, I am getting the following error message.

Authorization in progress ... (xxxxxxxxxxxxxxxxxxxx)
Authorization failed.: The authorization code entered is not for this product/version. If you have multiple Authorization Codes, please check you have entered the correct one.
***End Of Transaction.***
One or more codes failed.
Click "Next" to license authorization via e-mail.

What can I do to correct this problem?

---

[S2] (swg21486143.txt, Resolving The Problem)
[Context: IBM Error message: 'authorization failed' and 'authorization code entered is not for this product/version' when attempting to license IBM SPSS Statistics or Modeler/ - United States]
RESOLVING THE PROBLEM
Please check that your authorization code matches the version and software product you are trying to license. The product and version of the authorization code must match that of the installed product. For assistance with your authorization codes, please visit the Predictive Analytics Community Get Help page https://developer.ibm.com/predictiveanalytics/get-help/ [https://developer.ibm.com/predictiveanalytics/get-help/], for direct links to the License Key Center and information about your Support options.

---

[S3] (swg21486143.txt, Cause)
[Context: IBM Error message: 'authorization failed' and 'authorization code entered is not for this product/version' when attempting to license IBM SPSS Statistics or Modeler/ - United States]
CAUSE
The authorization code product and/or version does not match that of your installed product.

---

[S4] (swg21483046.txt, Resolving The Problem)
[Context: IBM SPSS Text Analytics licensing error.  How to determine I am using the correct authorization code? - United States]
RESOLVING THE PROBLEM
Each of our SPSS products come with a unique 20 character alpha-numeric code called an authorization code. These codes are specific not only to the product that needs to be installed, but the version of the product as well. Documentation that is provided by the SPSS sales department or your distributor defines what specific product and version your authorization code can be used for.

If you have any questions about your authorization code, please feel free to contact Client Care at tsmail@us.ibm.com

---

[S5] (swg21638833.txt, Cause)
[Context: IBM Error received when running the IBM SPSS License Authorization Wizard - United States]
CAUSE
The most common cause of this message is by accidentally typing an invalid authorization code. For example, an "f" was entered as '1', a "6" was entered as '5' and so on. Please ensure that the authorization code entered is correct.
Also note that Authorization Codes only contain letters between "A" to "F".

---

[S6] (swg21483046.txt, Overview)
[Context: IBM SPSS Text Analytics licensing error.  How to determine I am using the correct authorization code? - United States > Overview]
# IBM SPSS Text Analytics licensing error.  How to determine I am using the correct authorization code? - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I licensed my SPSS product with a number of authorization codes, but I am still getting a license error when I start my product. How to determine the correct authorization code is being used if one of the following happened:

1 - I applied an authorization code for a different product or an authorization code for a different version of my installed version of SPSS

2 - Possibly an authorization code that is not set up properly because attempting to start my SPSS product I receive one of the following errors: 

SPSS Statistics:
Error # 7001
There is no license for SPSS for Windows.
This command not executed.
Specific symptom number: 18

Or

Error # 2072 
There was an unanticipated problem with the license for this product. 
This command not executed. 
Specific symptom number: 4 

Amos:
No valid license for Amos was found. (1, 18)
Or

No valid license for Amos was found. (11,4)

Clementine / Modeler:
No license key found: Subcode 18

---

[S7] (swg21968944.txt, Answer)
[Context: IBM How To Generate an Authorization or License Key for your SPSS product - United States]
ANSWER
 

To generate an authorization code or license key for your SPSS product, you will need to access the License Key Center. If you do not have access, please refer to the Accessing the License Key Center documentation (#1968941) [http://www.ibm.com/support/docview.wss?uid=swg21968941] 

Generating an Authorization code: 

Once logged in to the license key center, select the product and version you want to generate an authorization code for 

1 - You will see Quantity Purchased and Quantity Available 

2 - If Quantity = 0, it means the code(s) have already been generated. Select the 'view codes' link to view your code(s) 

3 - If there is Quantity Available select Generate 

4 - Choose desired quantity 

5 - Select 'Create Multiple codes' or 'One code' for quantity requested, click Next 

6 - Confirm Quantity, click Next 

7 - Choose New License or Add a feature radio button (See Examples above your choice), click Next 

8 - Confirm installation type Selection, click Next 

9 - Add features if you want (and are) available, click Next 

10 - Select Dongle option (do not check), click Next 

11 - Choose expiration date or leave blank for default, click Next 

12 - Add comments (not needed, only used for internal tracking) 

13 - Select Create Authorization code 

Generating a license key from your authorization code: 

Some installations require a license key rather than an authorization code. Such situations are: 

- your system does not have internet access 

- your company's security protocols do not allow your system to access the internet to generate a license key for your software. In this case you will need to generate a license key for your software. 

Once you have generated an authorization code for your requested version: 

1 - Select the code 

2 - Enter end user's Lock code (the lock code is found by drilling down into the installation files and double clicking on the echoid.exe file) 

3 - Select Activate

---

[S8] (swg21486099.txt, Resolving The Problem)
[Context: IBM Why am I receiving a message with 'Error Code 201' and ' License generation failed'? - United States]
RESOLVING THE PROBLEM
The 'Error 201' with 'License generation failed' message is typically caused by the following: 

 * Expired authorization code (activation key). 
 * Authorization code (activation key) is for a different product version.


If you have installed a new version of an IBM SPSS product but are using a previously possessed code, the authorization code is likely not correct for the newly-installed product. Please contact your organization's IBM SPSS product coordinator to acquire a new authorization code correct for the new product version. If you installed a previously-installed version of an IBM SPSS product and using a previously possessed authorization code, the code is most likely expired. Please contact your organization's IBM SPSS product coordinator to acquire a new, unexpired authorization code.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_21 — techqa_rag_eval_v1.1 / TRAIN_Q291

**Question:** Help with  IIB H.E. V9 & WMB H.E. V8 for security vulnerabilities in Red Hat Linux

I need to understand details regarding Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux. Where can I find this information? 

**Reference answer:** IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with versions of Red Hat Enterprise Linux (RHEL) Server that are vulnerable to
CVE-2017-12691 CVE-2017-12692 CVE-2017-12693 CVE-2017-12875 CVE-2017-12876 CVE-2017-12877 CVE-2017-13131 CVE-2017-13132 CVE-2017-13133 CVE-2017-13134 CVE-2017-13139 CVE-2017-13140 CVE-2017-13141 CVE-2017-13142 CVE-2017-13143 CVE-2017-13144 CVE-2017-13145 CVE-2017-13146 CVE-2017-13658 CVE-2017-13758 CVE-2017-13768 CVE-2017-13769 CVE-2017-14060 CVE-2017-14137 CVE-2017-14138 and CVE-2017-14139 


IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with Red Hat Enterprise Linux (RHEL) Server 6.2

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg22003256.txt, Abstract)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States]
ABSTRACT
 IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 require customer action for security vulnerabilities in Red Hat Linux. 

CONTENT
IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with versions of Red Hat Enterprise Linux (RHEL) Server that are vulnerable to CVE-2017-2619, CVE-2017-5509, CVE-2017-5510, CVE-2017-7275, CVE-2016-10228.

IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with Red Hat Enterprise Linux (RHEL) Server 6.2.

Remediation: 

IBM strongly recommends that you contact Red Hat to obtain and install fixes for Red Hat Enterprise Linux (RHEL) Server 6.2, as applicable.




Cross reference information Segment Product Component Platform Version Edition Business Integration WebSphere Message Broker Hypervisor Edition Linux 8.0 
PRODUCT ALIAS/SYNONYM
 WMB HVE IIB HVE

---

[S2] (swg22005035.txt, Abstract)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States]
ABSTRACT
 IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 require customer action for security vulnerabilities in Red Hat Linux. 

CONTENT
IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with versions of Red Hat Enterprise Linux (RHEL) Server that are vulnerable to CVE-2014-9833, CVE-2017-9098, CVE-2017-7494, CVE-2016-5417, CVE-2017-8804. 

IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with Red Hat Enterprise Linux (RHEL) Server 6.2.

Remediation: 

IBM strongly recommends that you contact Red Hat to obtain and install fixes for Red Hat Enterprise Linux (RHEL) Server 6.2, as applicable.




Cross reference information Segment Product Component Platform Version Edition Business Integration WebSphere Message Broker Hypervisor Edition Linux 8.0 
PRODUCT ALIAS/SYNONYM
 WMB HVE IIB HVE

---

[S3] (swg21998452.txt, Abstract)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States]
ABSTRACT
 IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 require customer action for security vulnerabilities in Red Hat Linux. 

CONTENT
IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with versions of Red Hat Enterprise Linux (RHEL) Server that are vulnerable to CVE-2016-2126, CVE-2016-2125, CVE-2016-2123, CVE-2016-8866, CVE-2016-9556, CVE-2016-9559, and CVE-2016-9773. 

IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with Red Hat Enterprise Linux (RHEL) Server 6.2.

Remediation: 

IBM strongly recommends that you contact Red Hat to obtain and install fixes for Red Hat Enterprise Linux (RHEL) Server 6.2, as applicable.

 


Cross reference information Segment Product Component Platform Version Edition Business Integration WebSphere Message Broker Hypervisor Edition Linux 8.0 
PRODUCT ALIAS/SYNONYM
 WMB HVE IIB HVE

---

[S4] (swg21994053.txt, Abstract)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux (CVE-2016-8610, CVE-2016-6323) - United States]
ABSTRACT
 IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 require customer action for security vulnerabilities in Red Hat Linux. 

CONTENT
IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with versions of Red Hat Enterprise Linux (RHEL) Server that are vulnerable to CVE-2016-8610 and CVE-2016-6323. 

IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with Red Hat Enterprise Linux (RHEL) Server 6.2.

Remediation: 

IBM strongly recommends that you contact Red Hat to obtain and install fixes for Red Hat Enterprise Linux (RHEL) Server 6.2, as applicable.

 


Cross reference information Segment Product Component Platform Version Edition Business Integration WebSphere Message Broker Hypervisor Edition Linux 8.0 
PRODUCT ALIAS/SYNONYM
 WMB HVE IIB HVE

---

[S5] (swg21992475.txt, Abstract)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux (CVE-2016-3706, CVE-2016-4429, CVE-2016-5195, CVE-2016-7799) - United States]
ABSTRACT
 IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 require customer action for security vulnerabilities in Red Hat. 

CONTENT
IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with versions of Red Hat Enterprise Linux (RHEL) Server that are vulnerable to CVE-2016-3706, CVE-2016-4429, CVE-2016-5195, and CVE-2016-7799

IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with Red Hat Enterprise Linux (RHEL) Server 6.2.

Remediation: 

IBM strongly recommends that you contact Red Hat to obtain and install fixes for Red Hat Enterprise Linux (RHEL) Server 6.2, as applicable.

 


Cross reference information Segment Product Component Platform Version Edition Business Integration WebSphere Message Broker Hypervisor Edition Linux 8.0 
PRODUCT ALIAS/SYNONYM
 WMB HVE IIB HVE

---

[S6] (swg21989255.txt, Abstract)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0, for security vulnerabilities in Red Hat Linux ( CVE-2016-6491, CVE-2016-6520, CVE-2016-1234) - United States]
ABSTRACT
 IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 require customer action for security vulnerabilities in Red Hat - CVE-2016-6491, CVE-2016-6520, CVE-2016-1234 

CONTENT
IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with versions of Red Hat Enterprise Linux (RHEL) Server that are vulnerable to CVE-2016-6491, CVE-2016-6520, and CVE-2016-1234
IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with Red Hat Enterprise Linux (RHEL) Server 6.2.

Remediation: 

IBM strongly recommends that you contact Red Hat to obtain and install fixes for Red Hat Enterprise Linux (RHEL) Server 6.2, as applicable

 


Cross reference information Segment Product Component Platform Version Edition Business Integration WebSphere Message Broker Hypervisor Edition Linux 8.0 
PRODUCT ALIAS/SYNONYM
 WMB HVE IIB HVE

---

[S7] (swg21987358.txt, Abstract)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0, for security vulnerabilities in Red Hat Linux (CVE-2016-2119, CVE-2016-5841, CVE-2016-5842) - United States]
ABSTRACT
 IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 require customer action for security vulnerabilities in Red Hat - CVE-2016-2119, CVE-2016-5841 and CVE-2016-5842 

CONTENT
IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with versions of Red Hat Enterprise Linux (RHEL) Server that are vulnerable to CVE-2016-2119, CVE-2016-5841, and CVE-2016-5842. 

IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 ship with Red Hat Enterprise Linux (RHEL) Server 6.2.

Remediation: 

IBM strongly recommends that you contact Red Hat to obtain and install fixes for Red Hat Enterprise Linux (RHEL) Server 6.2, as applicable.

 


Cross reference information Segment Product Component Platform Version Edition Business Integration WebSphere Message Broker Hypervisor Edition Linux 8.0 
PRODUCT ALIAS/SYNONYM
 WMB HVE IIB HVE

---

[S8] (swg22009436.txt, Overview)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States > Overview]
# IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States

IIB WMB FLASH (ALERT)
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg22009436.txt, Overview)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States > Overview]
# IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States

IIB WMB FLASH (ALERT)

---

[S2] (swg22009455.txt, Overview)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States > Overview]
# IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States

IIB; WMB FLASH (ALERT)

---

[S3] (swg22011624.txt, Overview)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States > Overview]
# IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States

IIB WMB FLASH (ALERT)

---

[S4] (swg22011630.txt, Overview)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States > Overview]
# IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States

IIB WMB FLASH (ALERT)

---

[S5] (swg22011696.txt, Overview)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States > Overview]
# IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States

IIB WMB FLASH (ALERT)

---

[S6] (swg22011745.txt, Overview)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States > Overview]
# IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States

IIB WMB FLASH (ALERT)

---

[S7] (swg22011748.txt, Overview)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere    Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States > Overview]
# IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere    Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States

IIB WMB FLASH (ALERT)

---

[S8] (swg22011754.txt, Overview)
[Context: IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States > Overview]
# IBM Action required for IBM Integration Bus Hypervisor Edition V9.0 and WebSphere Message Broker Hypervisor Edition V8.0 for security vulnerabilities in Red Hat Linux - United States

IIB WMB FLASH (ALERT)
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_22 — watsonx_docs_qa_v1.1 / train_42

**Question:** What is the purpose of the Feature Selection node?

**Reference answer:** The Feature Selection node is used to identify the most important fields for a given analysis. It consists of three steps: screening, ranking, and selecting. Screening removes unimportant and problematic inputs and records, or cases such as input fields with too many missing values or with too much or too little variation to be useful. Ranking sorts remaining inputs and assigns ranks based on importance. Selecting identifies the subset of features to use in subsequent modelsâfor example, by preserving only the most important inputs and filtering or excluding all others.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (420946CA7E893CC5A2B3D1A8F47A7A2C7059D7F6, Screening predictors)
[Context: Screening predictors (SPSS Modeler)]
# Screening predictors

The Feature Selection node helps you identify the fields that are most important in predicting a certain outcome. From a set of hundreds or even thousands of predictors, the Feature Selection node screens, ranks, and selects the predictors that may be most important. Ultimately, you may end up with a quicker, more efficient model—one that uses fewer predictors, runs more quickly, and may be easier to understand.

The data used in this example represents a data warehouse for a hypothetical telephone company and contains information about responses to a special promotion by 5,000 of the company's customers. The data includes many fields that contain customers' age, employment, income, and telephone usage statistics. Three "target" fields show whether or not the customer responded to each of three offers. The company wants to use this data to help predict which customers are most likely to respond to similar offers in the future.

This example uses the flow named Screening Predictors , available in the example project . The data file is customer_dbase.csv .

This example focuses on only one of the offers as a target. It uses the CHAID tree-building node to develop a model to describe which customers are most likely to respond to the promotion. It contrasts two approaches:

- Without feature selection. All predictor fields in the dataset are used as inputs to the CHAID tree.
- With feature selection . The Feature Selection node is used to select the best 10 predictors. These are then input into the CHAID tree.

By comparing the two resulting tree models, we can see how feature selection can produce effective results.

---

[S2] (5A328CF6319859F041C48974E44046BCFCEA3B87, Building the flow)
[Context: Building the flow (SPSS Modeler)]
# Building the flow

Caption: Figure 1. Feature Selection example flow

- Add a Data Asset node that points to customer_dbase.csv .
- Add a Type node after the Data Asset node.
- Double-click the Type node to open its properties, and change the role for response_01 to Target . Change the role to None for the other response fields ( response_02 and response_03 ) and for the customer ID ( custid ) field. Leave the role set to Input for all other fields. Figure 2. Adding a Type node
- Click Read Values and then click Save .
- Add a Feature Selection modeling node after the Type node. In the node properties, the rules and criteria used for screening or disqualifying fields are defined. Figure 3. Adding a Feature Selection node
- Run the flow to generate the Feature Selection model nugget.
- To look at the results, right-click the model nugget and choose View Model . The results show the fields found to be useful in the prediction, ranked by importance. By examining these fields, you can decide which ones to use in subsequent modeling sessions.
- To compare results without feature selection, you must add two CHAID modeling nodes to the flow: one that uses feature selection and one that doesn't. Add two CHAID nodes, one connected to the Type node and the other connected to the Feature Selection model nugget, as shown in the example flow at the beginning of this section.
- Double-click each CHAID node to open its properties. Under Objectives , make sure that Build new model and Create a standard model are selected. Under Basic > Maximum Tree Depth , select Custom and set it to 5.

---

[S3] (9E1CDB994E758D43D9D8CDC5D88E2B5C7E0088D7, Feature Selection node)
[Context: Feature Selection node (SPSS Modeler)]
# Feature Selection node

Data mining problems may involve hundreds, or even thousands, of fields that can potentially be used as inputs. As a result, a great deal of time and effort may be spent examining which fields or variables to include in the model. To narrow down the choices, the Feature Selection algorithm can be used to identify the fields that are most important for a given analysis. For example, if you are trying to predict patient outcomes based on a number of factors, which factors are the most likely to be important?

Feature selection consists of three steps:

- Screening. Removes unimportant and problematic inputs and records, or cases such as input fields with too many missing values or with too much or too little variation to be useful.
- Ranking. Sorts remaining inputs and assigns ranks based on importance.
- Selecting. Identifies the subset of features to use in subsequent models—for example, by preserving only the most important inputs and filtering or excluding all others.

In an age where many organizations are overloaded with too much data, the benefits of feature selection in simplifying and speeding the modeling process can be substantial. By focusing attention quickly on the fields that matter most, you can reduce the amount of computation required; more easily locate small but important relationships that might otherwise be overlooked; and, ultimately, obtain simpler, more accurate, and more easily explainable models. By reducing the number of fields used in the model, you may find that you can reduce scoring times as well as the amount of data collected in future iterations.

Example. A telephone company has a data warehouse containing information about responses to a special promotion by 5,000 of the company's customers. The data includes a large number of fields containing customers' ages, employment, income, and telephone usage statistics. Three target fields show whether or not the customer responded to each of three offers. The company wants to use this data to help predict which customers are most likely to respond to similar offers in the future.

---

[S4] (9A5011652C8FAD610EF217B82B7F28C8256DCE8B, applyfeatureselectionnode properties)
# applyfeatureselectionnode properties

You can use Feature Selection modeling nodes to generate a Feature Selection model nugget. The scripting name of this model nugget is applyfeatureselectionnode . For more information on scripting the modeling node itself, see featureselectionnode properties .

Table: Table 1. applyfeatureselectionnode properties
| applyfeatureselectionnode Properties | Values | Property description |
| --- | --- | --- |
| ranked_values |  | Specifies which ranked fields are checked in the model browser. |
| screened_values |  | Specifies which screened fields are checked in the model browser. |

---

[S5] (AF3DA662099BD616B642F69925AEC7C8AFC84611, Sample node)
[Context: Sample node (SPSS Modeler)]
# Sample node

You can use Sample nodes to select a subset of records for analysis, or to specify a proportion of records to discard. A variety of sample types are supported, including stratified, clustered, and nonrandom (structured) samples.

Sampling can be used for several reasons:

- To improve performance by estimating models on a subset of the data. Models estimated from a sample are often as accurate as those derived from the full dataset, and may be more so if the improved performance allows you to experiment with different methods you might not otherwise have attempted.
- To select groups of related records or transactions for analysis, such as selecting all the items in an online shopping cart (or market basket), or all the properties in a specific neighborhood.
- To identify units or cases for random inspection in the interest of quality assurance, fraud prevention, or security.

Note:

If you simply want to partition your data into training and test samples for purposes of validation, a Partition node can be used instead. See

Partition node

for more information.

---

[S6] (055727FBA02274A87D30DA162E6F5ECA3ACE233D, featureselectionnode properties)
# featureselectionnode properties

The Feature Selection node screens input fields for removal based on a set of criteria (such as the percentage of missing values); it then ranks the importance of remaining inputs relative to a specified target. For example, given a data set with hundreds of potential inputs, which are most likely to be useful in modeling patient outcomes?

---

[S7] (D7FD91BAC6BE16ABD9B158C6B118E5E09E047C6D, Browsing the model)
[Context: Browsing the model (SPSS Modeler)]
# Browsing the model

- Run the Logistic node to generate the model. Right-click the model nugget and select View Model . Figure 1. Browsing the model results You can then explore the model information, feature (predictor) importance, and parameter estimates information. Note that these results are based on the training data only. To assess how well the model generalizes to other data in the real world, you can use a Partition node to hold out a subset of records for purposes of testing and validation.

---

[S8] (9B120FF1F8482EB617E16738D5160C966C6EDF3D, Building the models)
[Context: Building the models (SPSS Modeler)]
# Building the models

- Run the CHAID node that uses all the predictors in the dataset (the one connected to the Type node). As it runs, notice how long it takes to finish.
- Right-click the generated model nugget, select View Model , and look at the tree diagram.
- Now run the other CHAID model, which uses less predictors. Again, look at its tree diagram. It might be hard to tell, but the second model ran faster than the first one. Because this dataset is relatively small, the difference in run times is probably only a few seconds; but for larger real-world datasets, the difference might be very noticeable—minutes or even hours. Using feature selection may speed up your processing times dramatically. The second tree also contains fewer tree nodes than the first. It's easier to comprehend. Using fewer predictors is less expensive. It means that you have less data to collect, process, and feed into your models. Computing time is improved. In this example, even with the extra feature selection step, model building was faster with the smaller set of predictors. With a larger real-world dataset, the time savings should be greatly amplified. Using fewer predictors results in simpler scoring. For example, you might identify only four profiles of customers who are likely to respond to the promotion. Note that with larger numbers of predictors, you run the risk of overfitting your model. The simpler model may generalize better to other datasets (although you would need to test this to be sure). You could instead use a tree-building algorithm to do the feature selection work, allowing the tree to identify the most important predictors for you. In fact, the CHAID algorithm is often used for this purpose, and it's even possible to grow the tree level-by-level to control its depth and complexity. However, the Feature Selection node is faster and easier to use. It ranks all of the predictors in one fast step, allowing you to identify the most important fields quickly.
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (420946CA7E893CC5A2B3D1A8F47A7A2C7059D7F6, Screening predictors)
[Context: Screening predictors (SPSS Modeler)]
# Screening predictors

The Feature Selection node helps you identify the fields that are most important in predicting a certain outcome. From a set of hundreds or even thousands of predictors, the Feature Selection node screens, ranks, and selects the predictors that may be most important. Ultimately, you may end up with a quicker, more efficient model—one that uses fewer predictors, runs more quickly, and may be easier to understand.

The data used in this example represents a data warehouse for a hypothetical telephone company and contains information about responses to a special promotion by 5,000 of the company's customers. The data includes many fields that contain customers' age, employment, income, and telephone usage statistics. Three "target" fields show whether or not the customer responded to each of three offers. The company wants to use this data to help predict which customers are most likely to respond to similar offers in the future.

This example uses the flow named Screening Predictors , available in the example project . The data file is customer_dbase.csv .

This example focuses on only one of the offers as a target. It uses the CHAID tree-building node to develop a model to describe which customers are most likely to respond to the promotion. It contrasts two approaches:

- Without feature selection. All predictor fields in the dataset are used as inputs to the CHAID tree.
- With feature selection . The Feature Selection node is used to select the best 10 predictors. These are then input into the CHAID tree.

By comparing the two resulting tree models, we can see how feature selection can produce effective results.

---

[S2] (9A5011652C8FAD610EF217B82B7F28C8256DCE8B, applyfeatureselectionnode properties)
# applyfeatureselectionnode properties

You can use Feature Selection modeling nodes to generate a Feature Selection model nugget. The scripting name of this model nugget is applyfeatureselectionnode . For more information on scripting the modeling node itself, see featureselectionnode properties .

Table: Table 1. applyfeatureselectionnode properties
| applyfeatureselectionnode Properties | Values | Property description |
| --- | --- | --- |
| ranked_values |  | Specifies which ranked fields are checked in the model browser. |
| screened_values |  | Specifies which screened fields are checked in the model browser. |

---

[S3] (055727FBA02274A87D30DA162E6F5ECA3ACE233D, featureselectionnode properties)
# featureselectionnode properties

The Feature Selection node screens input fields for removal based on a set of criteria (such as the percentage of missing values); it then ranks the importance of remaining inputs relative to a specified target. For example, given a data set with hundreds of potential inputs, which are most likely to be useful in modeling patient outcomes?

---

[S4] (5A328CF6319859F041C48974E44046BCFCEA3B87, Building the flow)
[Context: Building the flow (SPSS Modeler)]
# Building the flow

Caption: Figure 1. Feature Selection example flow

- Add a Data Asset node that points to customer_dbase.csv .
- Add a Type node after the Data Asset node.
- Double-click the Type node to open its properties, and change the role for response_01 to Target . Change the role to None for the other response fields ( response_02 and response_03 ) and for the customer ID ( custid ) field. Leave the role set to Input for all other fields. Figure 2. Adding a Type node
- Click Read Values and then click Save .
- Add a Feature Selection modeling node after the Type node. In the node properties, the rules and criteria used for screening or disqualifying fields are defined. Figure 3. Adding a Feature Selection node
- Run the flow to generate the Feature Selection model nugget.
- To look at the results, right-click the model nugget and choose View Model . The results show the fields found to be useful in the prediction, ranked by importance. By examining these fields, you can decide which ones to use in subsequent modeling sessions.
- To compare results without feature selection, you must add two CHAID modeling nodes to the flow: one that uses feature selection and one that doesn't. Add two CHAID nodes, one connected to the Type node and the other connected to the Feature Selection model nugget, as shown in the example flow at the beginning of this section.
- Double-click each CHAID node to open its properties. Under Objectives , make sure that Build new model and Create a standard model are selected. Under Basic > Maximum Tree Depth , select Custom and set it to 5.

---

[S5] (9E1CDB994E758D43D9D8CDC5D88E2B5C7E0088D7, Feature Selection node)
[Context: Feature Selection node (SPSS Modeler)]
# Feature Selection node

Data mining problems may involve hundreds, or even thousands, of fields that can potentially be used as inputs. As a result, a great deal of time and effort may be spent examining which fields or variables to include in the model. To narrow down the choices, the Feature Selection algorithm can be used to identify the fields that are most important for a given analysis. For example, if you are trying to predict patient outcomes based on a number of factors, which factors are the most likely to be important?

Feature selection consists of three steps:

- Screening. Removes unimportant and problematic inputs and records, or cases such as input fields with too many missing values or with too much or too little variation to be useful.
- Ranking. Sorts remaining inputs and assigns ranks based on importance.
- Selecting. Identifies the subset of features to use in subsequent models—for example, by preserving only the most important inputs and filtering or excluding all others.

In an age where many organizations are overloaded with too much data, the benefits of feature selection in simplifying and speeding the modeling process can be substantial. By focusing attention quickly on the fields that matter most, you can reduce the amount of computation required; more easily locate small but important relationships that might otherwise be overlooked; and, ultimately, obtain simpler, more accurate, and more easily explainable models. By reducing the number of fields used in the model, you may find that you can reduce scoring times as well as the amount of data collected in future iterations.

Example. A telephone company has a data warehouse containing information about responses to a special promotion by 5,000 of the company's customers. The data includes a large number of fields containing customers' ages, employment, income, and telephone usage statistics. Three target fields show whether or not the customer responded to each of three offers. The company wants to use this data to help predict which customers are most likely to respond to similar offers in the future.

---

[S6] (9B120FF1F8482EB617E16738D5160C966C6EDF3D, Building the models)
[Context: Building the models (SPSS Modeler)]
# Building the models

- Run the CHAID node that uses all the predictors in the dataset (the one connected to the Type node). As it runs, notice how long it takes to finish.
- Right-click the generated model nugget, select View Model , and look at the tree diagram.
- Now run the other CHAID model, which uses less predictors. Again, look at its tree diagram. It might be hard to tell, but the second model ran faster than the first one. Because this dataset is relatively small, the difference in run times is probably only a few seconds; but for larger real-world datasets, the difference might be very noticeable—minutes or even hours. Using feature selection may speed up your processing times dramatically. The second tree also contains fewer tree nodes than the first. It's easier to comprehend. Using fewer predictors is less expensive. It means that you have less data to collect, process, and feed into your models. Computing time is improved. In this example, even with the extra feature selection step, model building was faster with the smaller set of predictors. With a larger real-world dataset, the time savings should be greatly amplified. Using fewer predictors results in simpler scoring. For example, you might identify only four profiles of customers who are likely to respond to the promotion. Note that with larger numbers of predictors, you run the risk of overfitting your model. The simpler model may generalize better to other datasets (although you would need to test this to be sure). You could instead use a tree-building algorithm to do the feature selection work, allowing the tree to identify the most important predictors for you. In fact, the CHAID algorithm is often used for this purpose, and it's even possible to grow the tree level-by-level to control its depth and complexity. However, the Feature Selection node is faster and easier to use. It ranks all of the predictors in one fast step, allowing you to identify the most important fields quickly.

---

[S7] (9E1CDB994E758D43D9D8CDC5D88E2B5C7E0088D7, Feature Selection node)
[Context: Feature Selection node (SPSS Modeler)]
Requirements. A single target field (one with its role set to Target ), along with multiple input fields that you want to screen or rank relative to the target. Both target and input fields can have a measurement level of Continuous (numeric range) or Categorical .

---

[S8] (F003581774D3028EF53E61A002C20A6D36BA8E00, feature selection)
[Context: Glossary > F]
### feature selection

Identifying the columns of data that best support an accurate prediction or score in a machine learning model.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_23 — watsonx_docs_qa_v1.1 / train_30

**Question:** What is a weight in an AI model?

**Reference answer:** A weight is a coefficient for a node that transforms input data within the network's layer. It is a parameter that an AI model learns through training, adjusting its value to reduce errors in the model's predictions.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (F003581774D3028EF53E61A002C20A6D36BA8E00, weight)
[Context: Glossary > W]
### weight

A coefficient for a node that transforms input data within the network's layer. Weight is a parameter that an AI model learns through training, adjusting its value to reduce errors in the model's predictions.

---

[S2] (167D5677958594BA275E34B8748F7E8091782560, Explore solution view)
[Context: Decision Optimization experiment UI views and scenarios > Decision Optimization experiment views and scenarios]
The Log tab displays the log file from the CPLEX or CP Optimizer engines, which you can also download.

For multi-objective models formulated with the Modeling Assistant , the solution table also displays the sliders, weights , and scale factors that were set in the model. The combined objective is the sum of all the objective values (positive additions for minimize objectives and negative for maximize objectives) multiplied by the scale factor (1 by default) and the weight factor. The weight factor is 2 to the power of the slider weight minus 1. For example, a slider weight of 5, the weight factor is 2 5-1 = 2 4 = 16. The scaled weighted value is thus the objective function value multiplied by this weight factor.

To run models, you must associate a Watson Machine Learning instance with your Project and associate a deployment space with your Decision Optimization experiment . You must also have the Editor or Admin role in the deployment space .

You can export files from this view . See Exporting data .

---

[S3] (EBB83F528AC02840EFE18510ED95979D2CDA5641, Multi-class classification metrics)
[Context: AutoAI implementation details > Metrics by model type]
### Multi-class classification metrics

Metrics for multi-class models generate scores for how well a pipeline performs against the specified measurement. For example, an F1 score averages precision (of the predictions made, how many positive predictions were correct) and recall (of all possible positive predictions, how many were predicted correctly).

You can further refine a score by qualifying it to calculate the given metric globally (macro), per label (micro), or to weight an imbalanced data set to favor classes with more representation.

- Metrics with the micro qualifier calculate metrics globally by counting the total number of true positives, false negatives and false positives.
- Metrics with the macro qualifier calculates metrics for each label, and finds their unweighted mean. All labels are weighted equally.
- Metrics with the weighted qualifier calculate metrics for each label, and find their average weighted by the contribution of each class. For example, in a data set that includes categories for apples, peaches, and plums, if there are many more instances of apples, the weighted metric gives greater importance to correctly predicting apples. This alters macro to account for label imbalance. Use a weighted metric such as F1-weighted for an imbalanced data set.

These are the multi-class classification metrics:

- Accuracy (default for ranking the pipelines)
- F1
- F1 Micro
- F1 Macro
- F1 Weighted
- Precision
- Precision Micro
- Precision Macro
- Precision Weighted
- Recall
- Recall Micro
- Recall Macro
- Recall Weighted

---

[S4] (9E2277EC0ED75EC2871C8BCCB4B9AF3F78350C9B, Training an ensemble model)
[Context: Classifying text with a custom classification model]
## Training an ensemble model

The Ensemble model is a weighted ensemble of these three algorithms: CNN, SVM with TF-IDF and SVM with USE. It computes the weighted mean of a set of classification predictions using confidence scores. The ensemble model is very easy to use.

---

[S5] (2EC85CF6AB5E5A276DA78F1129AD3F1F5C92F5BB, Supported generative AI quality metrics)
[Context: watsonx.governance generative AI quality evaluations]
## Supported generative AI quality metrics

The following generative AI quality metrics are supported by watsonx.governance:

- ROUGE ROUGE is a set of metrics that assess how well a generated summary or translation compares to one or more reference summaries or translations. The generative AI quality evaluation calculates the rouge1, rouge2, and rougeLSum metrics. - Task types : - Text summarization - Content generation - Question answering - Entity extraction - Parameters : - Use stemmer: If true, users Porter stemmer to strip word suffixes. Defaults to false. - Thresholds : - Lower bound: 0.8 - Upper boud: 1.0

- SARI SARI compares the predicted simplified sentences against the reference and the source sentences and explicitly measures the goodness of words that are added, deleted, and kept by the system. - Task types : - Text summarization - Thresholds : - Lower bound: 0 - Upper bound: 100

- METEOR METEOR is calculated with the harmonic mean of precision and recall to capture how well-ordered the matched words in machine translations are in relation to human-produced reference translations. - Task types : - Text summarization - Content generation - Parameters : - Alpha: Controls relative weights of precision and recall - Beta: Controls shape of penalty as a function of fragmentation. - Gamma: The relative weight assigned to fragmentation penalty. - Thresholds : - Lower bound: 0 - Upper bound: 1

- Text quality Text quality evaluates the output of a model against SuperGLUE datasets by measuring the F1 score , precision , and recall against the model predictions and its ground truth data. It is calculated by normalizing the input strings and checking the number of similar tokens between the predictions and references. - Task types : - Text summarization - Content generation - Thresholds : - Lower bound: 0.8 - Upper bound: 1

---

[S6] (777F72F32FD20E96C4A5F0CCA461FE9A79334E96, Next steps)
[Context: Evaluating AI models with Watson OpenScale]
## Next steps

---

[S7] (D43DE202E6D3EEE211893585616BDA7EB09211C4, Continuous machine learning)
[Context: Continuous machine learning (SPSS Modeler)]
- Perform model reduction based on accumulated limit during model refresh. Select this option if you want component models with an AMW value below the specified limit to be removed from the auto model EMS during model refresh. This can be helpful in discarding component models that are useless to prevent the auto model EMS from becoming too heavy. The accumulated limit value evaluation is related to the weighted measure used when Evaluation-weighted voting is selected as the ensemble method. See the following. Figure 5. Set and flag targets Note that if you select Model Accuracy for the evaluation-weighted measure, models with an accumulated accuracy below the specified limit will be deleted. And if you select Area under curve for the evaluation-weighted measure, models with an accumulated AUC below the specified limit will be deleted. By default, Model Accuracy is used for the evaluation-weighted measure for the Auto Classifier node, and there's an optional AUC ROC measure in the case of flag targets.
- Use accumulated evaluation-weighted voting. Select this option if you want AMW to be used for the current scoring/prediction. Otherwise, CMW will be used by default. This option is enabled when Evaluation-weighted voting is selected for the ensemble method. Note that for flag targets, by selecting this option, if you select Model Accuracy for the evaluation-weighted measure, then Accumulated Accuracy will be used as the AMW to perform the current scoring. Or if you select Area under curve for the evaluation-weighted measure, then Accumulated AUC will be used as the AMW to perform the current scoring. If you don't select this option and you select Model Accuracy for the evaluation-weighted measure, then Overall Accuracy will be used as the CMW to perform the current scoring. If you select Area under curve , Area under curve will be used as the CMW to perform the current scoring. For set targets, if you select this Use accumulated evaluation-weighted voting option, then Accumulated Accuracy will be used as the AMW to perform the current scoring. Otherwise, Overall Accuracy will be used as the CMW to perform the current scoring.

---

[S8] (1D1783967CBF46A0B75539BADBAA1D601BC9F412, Frameworks and fusion methods)
[Context: Frameworks, fusion methods, and Python versions]
Table: Table 1. Frameworks and fusion methods
| Frameworks | Model Type | Fusion Method | Description | Hyperparameters |
| --- | --- | --- | --- | --- |
| TensorFlow Used to build neural networks. See Save the Tensorflow model . | Any | Simple Avg | Simplest aggregation that is used as a baseline where all parties' model updates are equally weighted. | - Rounds - Termination predicate (Optional) - Quorum (Optional) - Max Timeout (Optional) |
|  |  | Weighted Avg | Weights the average of updates based on the number of each party sample. Use with training data sets of widely differing sizes. | - Rounds - Termination predicate (Optional) - Quorum (Optional) - Max Timeout (Optional) |
| Scikit-learn Used for predictive data analysis. See Save the Scikit-learn model . | Classification | Simple Avg | Simplest aggregation that is used as a baseline where all parties' model updates are equally weighted. | - Rounds - Termination predicate (Optional) |
|  |  | Weighted Avg | Weights the average of updates based on the number of each party sample. Use with training data sets of widely differing sizes. | - Rounds - Termination predicate (Optional) |
|  | Regression | Simple Avg | Simplest aggregation that is used as a baseline where all parties' model updates are equally weighted. | - Rounds |
|  |  | Weighted Avg | Weights the average of updates based on the number of each party sample. Use with training data sets of widely differing sizes. | - Rounds |
|  | XGBoost | XGBoost Classification | Use to build classification models that use XGBoost. | - Learning rate - Loss - Rounds - Number of classes |
|  |  | XGBoost Regression | Use to build regression models that use XGBoost. | - Learning rate - Rounds - Loss |
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (F003581774D3028EF53E61A002C20A6D36BA8E00, weight)
[Context: Glossary > W]
### weight

A coefficient for a node that transforms input data within the network's layer. Weight is a parameter that an AI model learns through training, adjusting its value to reduce errors in the model's predictions.

---

[S2] (167D5677958594BA275E34B8748F7E8091782560, Explore solution view)
[Context: Decision Optimization experiment UI views and scenarios > Decision Optimization experiment views and scenarios]
The Log tab displays the log file from the CPLEX or CP Optimizer engines, which you can also download.

For multi-objective models formulated with the Modeling Assistant , the solution table also displays the sliders, weights , and scale factors that were set in the model. The combined objective is the sum of all the objective values (positive additions for minimize objectives and negative for maximize objectives) multiplied by the scale factor (1 by default) and the weight factor. The weight factor is 2 to the power of the slider weight minus 1. For example, a slider weight of 5, the weight factor is 2 5-1 = 2 4 = 16. The scaled weighted value is thus the objective function value multiplied by this weight factor.

To run models, you must associate a Watson Machine Learning instance with your Project and associate a deployment space with your Decision Optimization experiment . You must also have the Editor or Admin role in the deployment space .

You can export files from this view . See Exporting data .

---

[S3] (CDA0897D49B56EE521BF16E52014DA5E2E1D2710, Example)
[Context: autoclassifiernode properties]
| use_fixed_weight | flag |  |
| fixed_weight | number | Real number greater than 0.0 |
| variable_weight | field |  |
| lift_percentile | number | Integer between 0 and 100. |
| enable_model_build_time_limit | flag |  |
| model_build_time_limit | number | Integer set to the number of minutes to limit the time taken to build each individual model. |
| enable_stop_after_time_limit | flag |  |
| stop_after_time_limit | number | Real number set to the number of hours to limit the overall elapsed time for an auto classifier run. |
| enable_stop_after_valid_model_produced | flag |  |
| use_costs | flag |  |
| <algorithm> | flag | Enables or disables the use of a specific algorithm. |
| <algorithm>.<property> | string | Sets a property value for a specific algorithm. See Setting algorithm properties for more information. |
| use_cross_validation | field | Fields added to this list can take either the condition or prediction role in rules that are generated by the model. This is on a rule by rule basis, so a field might be a condition in one rule and a prediction in another. |
| number_of_folds | integer | N fold parameter for cross validation, with range from 3 to 10. |
| set_random_seed | boolean | Setting a random seed allows you to replicate analyses. Specify an integer or click Generate , which will create a pseudo-random integer between 1 and 2147483647, inclusive. By default, analyses are replicated with seed 229176228. |
| random_seed | integer | Random seed |
| stop_if_valid_model | boolean |  |

---

[S4] (812C39CF410F9FE3F0D0E7C62ED1BC015370C849, Machine learning questions)
[Context: Frequently asked questions]
## Machine learning questions

- How do I run an AutoAI experiment?
- What is available for automated model building?
- What frameworks and libraries are available for my machine learning models?
- What is an API Key?

---

[S5] (F003581774D3028EF53E61A002C20A6D36BA8E00, parameter)
[Context: Glossary > P]
### parameter

- A configurable part of the model that is internal to a model and whose values are estimated or learned from data. Parameters are aspects of the model that are adjusted during the training process to help the model accurately predict the output. The model's performance and predictive power largely depend on the values of these parameters.
- A real-valued weight between 0.0 and 1.0 indicating the strength of connection between two neurons in a neural network.

---

[S6] (163EEB3DBAFF3B01D831F717EEB7487642C93080, Passing incomplete or outlier input value to deployment can lead to outlier prediction)
[Context: Troubleshooting AutoAI experiments]
## Passing incomplete or outlier input value to deployment can lead to outlier prediction

After you deploy your machine learning model, note that providing input data that is markedly different from data that is used to train the model can produce an outlier prediction. When linear regression algorithms such as Ridge and LinearRegression are passed an out of scale input value, the model extrapolates the values and assigns a relatively large weight to it, producing a score that is not in line with conforming data.

---

[S7] (D43DE202E6D3EEE211893585616BDA7EB09211C4, Continuous machine learning)
[Context: Continuous machine learning (SPSS Modeler)]
When a new chunk of data becomes available, first SPSS Modeler uses it to build a few new component models. In this example figure, model four (M4) is built with CMW and AMW calculated during the initial model building process. Then SPSS Modeler uses the new chunk of data to reevaluate measures of existing component models (M1, M2, and M3) and update their CMW and AMW based on the reevaluation results. Finally, SPSS Modeler might reorder the component models based on CMW or AMW and select the top three component models accordingly.

In this figure, CMW is described using normalized value (sum = 1) and AMW is calculated based on CMW. In SPSS Modeler, the absolute value (equal to evaluation-weighted measure selected - for example, accuracy) is chosen to represent CMW and AMW for simplicity.

Caption: Figure 2. EMS structure

Note that there are two types of weights defined for each EMS component model, both of which could be used for selecting top N models and component model drop out:

- Current Model Weight (CMW) is computed via evaluation against the new data chunk (for example, evaluation accuracy on the new data chunk).
- Accumulated Model Weight (AMW) is computed via combining both CMW and existing AMW (for example, exponentially weighted moving average (EWMA). Exponential moving average formula for calculating AMW:

In SPSS Modeler, after running an Auto Classifier node to generate a model nugget, the following model options are available for continuous machine learning:

---

[S8] (3F0B3A581945A1C7FE243340843CC4671A4E32C6, Applying fairness test for an AutoAI experiment in a notebook)
[Context: Applying fairness testing to AutoAI experiments]
## Applying fairness test for an AutoAI experiment in a notebook

You can perform fairness testing in an AutoAI experiment that is trained in a notebook and extend the capabilities beyond what is provided in the UI.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_24 — redbooks_eval_v1 / RB_Q077

**Question:** Which operating systems are additionally supported for development by the Liberty profile compared with the base application server?

**Reference answer:** In development environments, the Liberty profile supports the same OSes as base plus Mac OS X and Ubuntu.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.120)
The Liberty profile provides a development and a test environment as well as a production environment on all WebSphere Application Server supported platforms. Additionally, the Liberty profile provides a development environment on the Macintosh operating system.

---

[S2] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.33)
[Context: 1.3.3 Profile capability comparison]
and increasing performance. The Liberty profile has a simplified installation and uses an easy-to-configure XML configuration file format.

The Liberty profile is optimized for use in both development and production environments. Within the development environment, the Liberty profile supports the same systems as the base application server, plus Mac OS X operating system and Ubuntu. Enterprise qualities of service, such as security and transaction integrity, are enabled as required.

---

[S3] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.32)
[Context: 1.1 WebSphere Application Server profiles > 1.2 System management overview]
## 1.1 WebSphere Application Server profiles

WebSphere Application Server V8.5 provides two runtime profiles. Every WebSphere Application Server package includes both profile types.

The run time traditionally available with the WebSphere Application Server packages is referred to as the full profile. The application serving run time (application server) provided with this profile is composed of a wide spectrum of runtime components that are always available when the server is started. The full profile provides support for Java Platform Enterprise Edition 6 (Java EE 6) and Enterprise OSGi technologies. In addition to the application servers, the full profile supports the creation of generic server definitions to configure other servers or processes that are necessary to support the application server environment. Additional capabilities, such as clustering application servers for load balancing and high availability, vary depending on the WebSphere Application Server package.

In addition to the full profile, a new Liberty profile is included with each package and (New in V8.5.5) the Liberty profile is also available as a stand-alone offering, called WebSphere Application Server Liberty Core. The Liberty profile provides a simplified stand-alone run time for web applications, supporting a subset of the programming model available with the full profile. It is a good option for developers who are building web applications that do not require the full Java EE environment of traditional enterprise application server profiles. Any application that runs on the Liberty profile will also run on the full profile. The application-serving environment is configured with the correct level of capabilities that are required for the individual applications. You can use the Liberty profile to specify only those features that are required for the applications that are deployed, reducing the memory footprint and increasing performance. The Liberty profile has a simplified installation and uses an easy-to-configure XML configuration file format. The Liberty profile is optimized for use in both development and production environments. Within the development environment, the Liberty profile supports the same platforms as the base application server and Mac OS. Enterprise qualities of service (QoS), such as security and transaction integrity, are enabled as required.

---

[S4] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.201)
[Context: 7.2 Environment planning]
(New in V8.5.5) WebSphere Application Server for Developers and the WebSphere Application Server Developer Tools for Eclipse are freely available for developer desktops and supported under production runtime licenses.

- The Liberty profile can also be downloaded separately to provide a lightweight, flexible, and dynamic development run time for use with the WebSphere Application Server Developer Tools for Eclipse. The Liberty profile does not support the full range of programming models that are found in the full profile. See Table 1-2 on page 9 for a list of programming models that are supported by WebSphere Application Server editions and profiles.

You can download the Liberty profile and the WebSphere Application Server Developer Tools for Eclipse for no additional cost at:

[https://www.ibm.com/developerworks/community/blogs/wasdev/entry/download?lan g=en](https://www.ibm.com/developerworks/community/blogs/wasdev/entry/download?lang=en)

- SM590000 System Integration

This environment is dedicated to application developers and integration teams to test the application deployment procedure and applications in a simple, highly available environment. This environment must contain a minimum of high availability components to ensure that the applications are compatible with these components. Use the deployment environment with a Liberty profile only if the intended production environment is also a Liberty profile.

---

[S5] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.133)
[Context: 4.4.7 Administering a Liberty profile on z/OS > 4.5 Developing and deploying a Liberty profile application]
## 4.5 Developing and deploying a Liberty profile application

A Liberty profile supports web applications, OSGi applications, and Java Persistence API. Associated services, such as transaction and security, are supported for these application types and for Java Persistence API. With its lightweight and easy installation, and quick to use features, the Liberty profile provides a convenient and capable platform for developing and testing web and OSGi applications. This platform is beneficial when you are developing an application to run on the WebSphere Application Server full profile. Any application that runs on the Liberty profile will also run on the full profile.

Liberty profile provides the following options to deploy an application:

- SM590000 Dropping the application into a previously defined "drop-ins" directory

You can use the "drop-ins" directory for applications that do not require extra configuration, such as security role mapping.

- SM590000 Adding an application entry to the server configuration file

For applications that are not in a "drop-ins" directory, you can specify the location of the application as an entry in the server configuration file. The location of the server configuration file can be either a file system path or a URL.

You can use the WebSphere developer tools that are supported by WebSphere Application Server V8.5 to develop and deploy applications to a Liberty profile. For more information, see Chapter 11, "Application development and deployment" on page 359.

For Liberty collective clusters where an application is deployed on multiple members, you can use a few strategies to manage both the cluster configuration and the applications:

- SM590000 Shared configuration strategy where the configuration and applications that are common to all cluster members are stored in a shared location. In this scenario, the appropriate &lt;include&gt; statements are included in the server.xml file for each cluster member that point to the shared configuration files.

---

[S6] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.120)
The Liberty profile includes the following key features:

- SM590000 A dynamic and flexible run time to load only what the application needs
- SM590000 A quick startup time (under 5 seconds with simple web applications)
- SM590000 A simplified configuration that uses a single configuration file or modular configuration
- SM590000 Support for deploying applications developed in the Liberty profile to run in the full profile
- SM590000 Support of web applications, OSGi applications, and Java Persistence API
- SM590000 (New in V8.5.5) Support for messaging and web services
- SM590000 (New in V8.5.5) Support for connecting to JDBC databases and NoSQL database (MongoDB)
- SM590000 Support for LDAP registry and (new in V8.5.5) federated LDAP registries
- SM590000 The ability to deploy an application and configured server as a package
- SM590000 Managed, centralized deployment for many nodes of a packaged application and server by using a job manager
- SM590000 Availability of WebSphere Application Server Developer Tools for Eclipse plug-ins for broad tool support
- SM590000 Support for z/OS platform native features like System Authorization Facility (SAF), Resource Recovery Services (RRS), and z/OS Workload Manager (WLM)
- SM590000 (New in V8.5.5) Collective administration that enables the centralized administration of a set of Liberty servers
- SM590000 (New in V8.5.5) Liberty servers clustering that offers a highly available and scalable environment for applications that are installed on Liberty profiles within a Liberty collective
- SM590000 Support for HTTP session and (new in V8.5.5) dynamic web content caching
- SM590000 (New in V8.5.5) The ability to extend the Liberty profile with custom features by using OSGi bundles, including web application bundles.
- SM590000 (New in V8.5.5) Support for binary logging based on High Performance Extensible Logging (HPEL) technology

---

[S7] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.32)
[Context: 1.1 WebSphere Application Server profiles > 1.2 System management overview]
Many new enhancements have been made to the Liberty profile with WebSphere Application Server V8.5.5. These enhancements include additional programming model support, new security and troubleshooting features, and new options for managing servers, including the option to cluster servers for availability and scalability.

This book focuses on the full profile. For more information about the Liberty profile, see these books:

- SM590000 WebSphere Application Server Liberty Profile Guide for Developers, SG24-8076
- SM590000 WebSphere Application Server V8.5 Administration Guide for the Liberty Profile, SG24-8170

---

[S8] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.30)
[Context: 1.2.1 WebSphere Application Server Express > 1.2.2 WebSphere Application Server (Base) > 1.2.3 WebSphere Application Server Network Deployment]
In Figure 1-2 on page 3, you see the following differentiators among the packages, among others:

- SM590000 Liberty profile: In addition to the full profile of WebSphere Application Server that offers a full range of programming and runtime options, a lightweight server called the Liberty profile is included with each package. In addition, a web profile only Liberty profile is available as a stand-alone package.
- SM590000 Intelligent Management: This feature enables the run time to dynamically scale to meet service level agreements, and provides enhanced resiliency capabilities.
- SM590000 WebSphere eXtreme Scale: This product provides elastic caching capabilities, consistent application and transaction response times, and linear scaling and fault tolerance features for data.
- SM590000 Tools Edition: The Tools Editions are bundles of a WebSphere Application Server runtime and development tools. For more information about the Tools Editions, see:

[http://www-01.ibm.com/software/webservers/appserv/was/tools/](http://www-01.ibm.com/software/webservers/appserv/was/tools/)

There are more differences in the licensing terms, features, and products included with each package.
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.120)
The Liberty profile provides a development and a test environment as well as a production environment on all WebSphere Application Server supported platforms. Additionally, the Liberty profile provides a development environment on the Macintosh operating system.

---

[S2] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.33)
[Context: 1.3.3 Profile capability comparison]
and increasing performance. The Liberty profile has a simplified installation and uses an easy-to-configure XML configuration file format.

The Liberty profile is optimized for use in both development and production environments. Within the development environment, the Liberty profile supports the same systems as the base application server, plus Mac OS X operating system and Ubuntu. Enterprise qualities of service, such as security and transaction integrity, are enabled as required.

---

[S3] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.201)
[Context: 7.2 Environment planning]
(New in V8.5.5) WebSphere Application Server for Developers and the WebSphere Application Server Developer Tools for Eclipse are freely available for developer desktops and supported under production runtime licenses.

- The Liberty profile can also be downloaded separately to provide a lightweight, flexible, and dynamic development run time for use with the WebSphere Application Server Developer Tools for Eclipse. The Liberty profile does not support the full range of programming models that are found in the full profile. See Table 1-2 on page 9 for a list of programming models that are supported by WebSphere Application Server editions and profiles.

You can download the Liberty profile and the WebSphere Application Server Developer Tools for Eclipse for no additional cost at:

[https://www.ibm.com/developerworks/community/blogs/wasdev/entry/download?lan g=en](https://www.ibm.com/developerworks/community/blogs/wasdev/entry/download?lang=en)

- SM590000 System Integration

This environment is dedicated to application developers and integration teams to test the application deployment procedure and applications in a simple, highly available environment. This environment must contain a minimum of high availability components to ensure that the applications are compatible with these components. Use the deployment environment with a Liberty profile only if the intended production environment is also a Liberty profile.

---

[S4] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.32)
[Context: 1.1 WebSphere Application Server profiles > 1.2 System management overview]
## 1.1 WebSphere Application Server profiles

WebSphere Application Server V8.5 provides two runtime profiles. Every WebSphere Application Server package includes both profile types.

The run time traditionally available with the WebSphere Application Server packages is referred to as the full profile. The application serving run time (application server) provided with this profile is composed of a wide spectrum of runtime components that are always available when the server is started. The full profile provides support for Java Platform Enterprise Edition 6 (Java EE 6) and Enterprise OSGi technologies. In addition to the application servers, the full profile supports the creation of generic server definitions to configure other servers or processes that are necessary to support the application server environment. Additional capabilities, such as clustering application servers for load balancing and high availability, vary depending on the WebSphere Application Server package.

In addition to the full profile, a new Liberty profile is included with each package and (New in V8.5.5) the Liberty profile is also available as a stand-alone offering, called WebSphere Application Server Liberty Core. The Liberty profile provides a simplified stand-alone run time for web applications, supporting a subset of the programming model available with the full profile. It is a good option for developers who are building web applications that do not require the full Java EE environment of traditional enterprise application server profiles. Any application that runs on the Liberty profile will also run on the full profile. The application-serving environment is configured with the correct level of capabilities that are required for the individual applications. You can use the Liberty profile to specify only those features that are required for the applications that are deployed, reducing the memory footprint and increasing performance. The Liberty profile has a simplified installation and uses an easy-to-configure XML configuration file format. The Liberty profile is optimized for use in both development and production environments. Within the development environment, the Liberty profile supports the same platforms as the base application server and Mac OS. Enterprise qualities of service (QoS), such as security and transaction integrity, are enabled as required.

---

[S5] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.133)
[Context: 4.4.7 Administering a Liberty profile on z/OS > 4.5 Developing and deploying a Liberty profile application]
## 4.5 Developing and deploying a Liberty profile application

A Liberty profile supports web applications, OSGi applications, and Java Persistence API. Associated services, such as transaction and security, are supported for these application types and for Java Persistence API. With its lightweight and easy installation, and quick to use features, the Liberty profile provides a convenient and capable platform for developing and testing web and OSGi applications. This platform is beneficial when you are developing an application to run on the WebSphere Application Server full profile. Any application that runs on the Liberty profile will also run on the full profile.

Liberty profile provides the following options to deploy an application:

- SM590000 Dropping the application into a previously defined "drop-ins" directory

You can use the "drop-ins" directory for applications that do not require extra configuration, such as security role mapping.

- SM590000 Adding an application entry to the server configuration file

For applications that are not in a "drop-ins" directory, you can specify the location of the application as an entry in the server configuration file. The location of the server configuration file can be either a file system path or a URL.

You can use the WebSphere developer tools that are supported by WebSphere Application Server V8.5 to develop and deploy applications to a Liberty profile. For more information, see Chapter 11, "Application development and deployment" on page 359.

For Liberty collective clusters where an application is deployed on multiple members, you can use a few strategies to manage both the cluster configuration and the applications:

- SM590000 Shared configuration strategy where the configuration and applications that are common to all cluster members are stored in a shared location. In this scenario, the appropriate &lt;include&gt; statements are included in the server.xml file for each cluster member that point to the shared configuration files.

---

[S6] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.208)
[Context: 7.3.5 Infrastructures using a Liberty profile > 7.4 Sizing the infrastructure]
## 7.3.5 Infrastructures using a Liberty profile

The Liberty profile enables you to run unit testing on a simple and flexible environment that can be easily defined by the developer. Only the parts of WebSphere Application Server that are necessary to run this particular application are configured and started.

The Liberty profile can be stored in a compressed file. The application server configuration becomes a development artifact that can be shared with other developers, checked into source repositories, or deployed to other environments.

The applications that are tested in a Liberty profile can be deployed to a full profile server without change. However, use a similar topology in the deployment environment as in the production environment to identify errors that occur only in that type of topology.

(New in V8.5.5) You can administer Liberty profiles by using collectives. Liberty profile servers in collectives are organized into collective controllers and members. Collective controller servers can manage the member servers. Collective controllers can be configured into replica sets for high availability and failover reasons. Collective members can also be configured into clusters for workload management, scalability, and high availability. Each server in the cluster runs the same application.

Liberty profile servers can also be managed with a WebSphere Application Server Network Deployment job manager, but clustering servers is not an option in this configuration.

Load balancing and failover for Liberty profile servers can be achieved by using an HTTP Server in front of the application servers. Generate the appropriate web server plug-in configuration by using the job manager or the cluster generateClusterPluginConfig operation MBean. Although the load balancing provided with Liberty clusters is sufficient for many applications, the more sophisticated load balancing features of WebSphere Application Server Network Deployment currently cannot be used with Liberty profiles.

---

[S7] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.405)
[Context: 11.5.3 Naming resources in the Liberty profile > 11.6 Source code management and collaboration]
## 11.5.3 Naming resources in the Liberty profile

The Liberty profile has resources such as project, run time, profile server, application binary, and software development kit (SDK) files. These resources are packaged into a compressed file for deployment. The directory name of each resource in the Liberty profile compressed file is used as the resource name by the job manager. For example, if the directory name for the Liberty profile run time is 08.05.00.00, its resource name is 08.05.00.00, and its resource ID is libertyRuntime/08.05.00.00. Therefore, use directory and file names that are portable between operating systems in case you need to deploy the image to multiple operating systems. For example, do not name resources that differ only in capitalization so that you can deploy to Windows platform such as jre\_01.06.00 and Jre\_01.06.00.

When using version numbers with major and minor numbers in resource names, such as 8.5.0.1, ensure that you allocate enough digits. Doing so allows you to use simple lexical string comparison to compare versions. For example, instead of using 8.5.0.1, use 08.05.00.01.

Finally, to avoid name conflicts in resources, use project names.

---

[S8] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.44)
[Context: Liberty profile support > 1.9.3 Mapping services > 1.9.4 Application client]
## Liberty profile support

(New in V8.5.5) The Liberty profile that is shipped with the base, Express, Network Deployment, and z/OS editions supports JMS API 1.1. This support includes support for the following messaging providers:

- SM590000 A new lightweight single server message provider is included with the Liberty profile run time for development and testing of messaging applications.
- SM590000 Liberty profile now supports configuring WebSphere MQ as the messaging provider, which allows Liberty applications to interact with the WebSphere MQ network.
- SM590000 The JMS support in Liberty is fully interoperable with the service integration bus in the full profile. The JMS client in Liberty can access the service integration bus and the full profile JMS client can access messaging providers that run in Liberty.

JMS support is not included in Liberty Core.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_25 — watsonx_docs_qa_v1.1 / train_22

**Question:** How do I assign roles to enable access to Cloud Object Storage?

**Reference answer:** The IBM Cloud account owner or administrator assigns appropriate roles to users to provide access to Cloud Object Storage. Storage delegation must be disabled when using role-based access. Additionally, rather than assigning each individual user a set of roles, you can create an access group. Access groups expedite role assignments by grouping permissions. For instructions on creating access groups, see the IBM Cloud docs: Setting up access groups.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (39AD64C9004E83507A968C5C0B1C8EF952B3EACE, Assign roles to enable access)
[Context: Setting up IBM Cloud Object Storage for use with IBM watsonx > Provide access to Cloud Object Storage]
### Assign roles to enable access

The IBM Cloud account owner or administrator assigns appropriate roles to users to provide access to Cloud Object Storage. Storage delegation must be disabled when using role-based access.

Rather than assigning each individual user a set of roles, you can create an access group. Access groups expedite role assignments by grouping permissions. For instructions on creating access groups, see IBM Cloud docs: Setting up access groups .

---

[S2] (39AD64C9004E83507A968C5C0B1C8EF952B3EACE, Provide access to Cloud Object Storage)
[Context: Setting up IBM Cloud Object Storage for use with IBM watsonx]
## Provide access to Cloud Object Storage

You can provide different levels of access to Cloud Object Storage for people who need to work in IBM watsonx. Using the storage delegation setting on the Cloud Object Storage instance, you can provide quick access to most users to create projects and catalogs. However, another option is to provide targeted access by using IAM roles and access groups. Role-based access enacts stricter controls for viewing the Cloud Object Storage instance directly and for creating projects and catalogs. If you decide to provide controlled access with IAM roles and access groups, you must disable storage delegation for the Cloud Object Storage instance.

You enable storage delegation for the Cloud Object Storage instance to provide access to nonadministrative users. Users with minimal IAM permissions can create projects and catalogs, which automatically create buckets in the Cloud Object Storage instance. See Enable storage delegation for nonadministrative users .

You provide more controlled access with IAM roles and access groups. For example, the Cloud Object Storage Manager role provides permissions to create projects and spaces together with the corresponding buckets in the Cloud Object Storage instance. It also provides permissions to view all buckets and encryption root keys in the Cloud Object Storage instance, to view the metadata for a bucket and delete buckets, and to perform other administrative tasks that are related to buckets. See Assign roles to enable access .

No role assignments are needed for collaborators who work with the data in a project or catalog. Users who are given collaborator roles can work in the project or catalog without storage delegation or an IAM role. See Project collaborator roles and permissions .

---

[S3] (D9B02A6929162AF5F13E95C700CE0E548F6A9EE3, Step 4: Edit the policies of each service ID to provide access to the appropriate buckets)
[Context: Controlling access to Cloud Object Storage buckets]
## Step 4: Edit the policies of each service ID to provide access to the appropriate buckets

- Open each service ID in turn.
- On the Access policies tab, select Edit from the Actions menu to view the policy.
- If necessary, edit the policy to provide access to the appropriate buckets.
- If needed, create one or more new policies. Remove the existing, default policy which provides access to all of the buckets in the Cloud Object Storage instance. Click Assign access . For Resource type , specify "bucket". For Resource ID , specify a bucket name. In the Select roles section, select Viewer from the "Assign platform access roles" list and select Writer from the "Assign service access roles" list.

---

[S4] (39AD64C9004E83507A968C5C0B1C8EF952B3EACE, Control access to Cloud Object Storage with multiple instances)
[Context: Setting up IBM Cloud Object Storage for use with IBM watsonx > Optional: Protect sensitive data stored on Cloud Object Storage]
### Control access to Cloud Object Storage with multiple instances

For paid plans, you can control access to sensitive data files by creating one or more Cloud Object Storage instances and assigning access to specific users. Project creators select the appropriate Cloud Object Storage instance when they create a project. The data assets and files for the project are stored in a bucket in the selected instance. Users with Editor or Viewer roles can work in the projects, but they cannot see the assets directly in the related Cloud Object Storage bucket. You can assign access to a specific Cloud Object Storage instance either to an individual user or to an access group. You must be the account owner or administrator to create service instances and assign access.

Extra fees are not incurred by creating more than one Cloud Object Storage instances because charges are determined by overall storage utilization. The number of instances is not a factor for Cloud Object Storage fees.

Only one instance of Cloud Object Storage is allowed for the Lite plan. You can change your pricing plan from the IBM Cloud catalog.

To create a Cloud Object Storage instance and assign access:

- Select Services > Services catalog from the navigation menu.
- Select Storage > Cloud Object Storage .
- Click Create . A Service name is generated for you on IBM Cloud.
- Select Manage > Access(IAM) .
- Select Users or Access groups .
- Click Assign access .
- In the Services list, choose Cloud Object Storage.
- For Resources , choose: Scope = Specific resources Attribute type = Service instance Operator = string equals Value = name of Cloud Object Storage
- For Roles and actions , choose: Service access = Manager Platform access = Administrator
- Click Add and Assign .

The specified Cloud Object Storage instance can be accessed only by the user or access group with the Service role of Manager and the Platform role of Administrator. Other users can work in the projects but cannot create projects or view assets directly in the bucket.

---

[S5] (39AD64C9004E83507A968C5C0B1C8EF952B3EACE, Overview of setting up Cloud Object Storage)
[Context: Setting up IBM Cloud Object Storage for use with IBM watsonx]
## Overview of setting up Cloud Object Storage

To set up Cloud Object Storage, complete these tasks:

- Generate an administrative key .
- Ensure that Global location is set in each user's profile .
- Provide access to Cloud Object Storage . Assign roles to enable access . Enable storage delegation .
- Optional: Protect sensitive data .
- Optional: Encrypt your IBM Cloud Object Storage instance with your own key .

Watch the following video to see how administrators set up Cloud Object Storage for use with Cloud Pak for Data as a Service.

This video provides a visual method to learn the concepts and tasks in this documentation.

---

[S6] (39AD64C9004E83507A968C5C0B1C8EF952B3EACE, Enable storage delegation)
[Context: Setting up IBM Cloud Object Storage for use with IBM watsonx > Provide access to Cloud Object Storage]
### Enable storage delegation

Storage delegation for the Cloud Object Storage instance allows nonadministrative users to create projects, the Platform assets catalog, and the corresponding Cloud Object Storage buckets. Storage delegation provides wide access to Cloud Object Storage and allows users with minimal permissions to create projects. Storage delegation for projects also includes deployment spaces.

To enable storage delegation for the Cloud Object Storage instance:

- From the navigation menu, select Administration > Configurations and settings > Storage delegation .
- Set storage delegation for Projects to on.
- Optional. If you want a non-administrative user to create the Platform assets catalog, set storage delegation for Catalogs to on.

---

[S7] (F908A5F1D788E2597335215A464817436A3D3ED1, IAM Service access roles)
[Context: Levels of user access roles in IBM watsonx]
## IAM Service access roles

Service roles apply to individual services and define actions permitted within the service. IBM Cloud Object Storage has its own set of Service access roles. See Setting up IBM Cloud Object Storage for use with IBM watsonx .

---

[S8] (F0B03CE62E6DC8AC7598A8B8316C4BF8CEA132D5, Controlling access with service credentials)
[Context: Data security]
## Controlling access with service credentials

Cloud Object Storage credentials consist of a service credential and a Service ID. Policies are assigned to Service IDs to control access. The credentials are used to create a secure connection to the Cloud Object Storage instance, with access control as determined by the policy.

For more information, see Controlling access to Cloud Object Storage buckets
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (39AD64C9004E83507A968C5C0B1C8EF952B3EACE, Assign roles to enable access)
[Context: Setting up IBM Cloud Object Storage for use with IBM watsonx > Provide access to Cloud Object Storage]
### Assign roles to enable access

The IBM Cloud account owner or administrator assigns appropriate roles to users to provide access to Cloud Object Storage. Storage delegation must be disabled when using role-based access.

Rather than assigning each individual user a set of roles, you can create an access group. Access groups expedite role assignments by grouping permissions. For instructions on creating access groups, see IBM Cloud docs: Setting up access groups .

---

[S2] (39AD64C9004E83507A968C5C0B1C8EF952B3EACE, Provide access to Cloud Object Storage)
[Context: Setting up IBM Cloud Object Storage for use with IBM watsonx]
## Provide access to Cloud Object Storage

You can provide different levels of access to Cloud Object Storage for people who need to work in IBM watsonx. Using the storage delegation setting on the Cloud Object Storage instance, you can provide quick access to most users to create projects and catalogs. However, another option is to provide targeted access by using IAM roles and access groups. Role-based access enacts stricter controls for viewing the Cloud Object Storage instance directly and for creating projects and catalogs. If you decide to provide controlled access with IAM roles and access groups, you must disable storage delegation for the Cloud Object Storage instance.

You enable storage delegation for the Cloud Object Storage instance to provide access to nonadministrative users. Users with minimal IAM permissions can create projects and catalogs, which automatically create buckets in the Cloud Object Storage instance. See Enable storage delegation for nonadministrative users .

You provide more controlled access with IAM roles and access groups. For example, the Cloud Object Storage Manager role provides permissions to create projects and spaces together with the corresponding buckets in the Cloud Object Storage instance. It also provides permissions to view all buckets and encryption root keys in the Cloud Object Storage instance, to view the metadata for a bucket and delete buckets, and to perform other administrative tasks that are related to buckets. See Assign roles to enable access .

No role assignments are needed for collaborators who work with the data in a project or catalog. Users who are given collaborator roles can work in the project or catalog without storage delegation or an IAM role. See Project collaborator roles and permissions .

---

[S3] (D9B02A6929162AF5F13E95C700CE0E548F6A9EE3, Step 4: Edit the policies of each service ID to provide access to the appropriate buckets)
[Context: Controlling access to Cloud Object Storage buckets]
## Step 4: Edit the policies of each service ID to provide access to the appropriate buckets

- Open each service ID in turn.
- On the Access policies tab, select Edit from the Actions menu to view the policy.
- If necessary, edit the policy to provide access to the appropriate buckets.
- If needed, create one or more new policies. Remove the existing, default policy which provides access to all of the buckets in the Cloud Object Storage instance. Click Assign access . For Resource type , specify "bucket". For Resource ID , specify a bucket name. In the Select roles section, select Viewer from the "Assign platform access roles" list and select Writer from the "Assign service access roles" list.

---

[S4] (F908A5F1D788E2597335215A464817436A3D3ED1, IAM Service access roles)
[Context: Levels of user access roles in IBM watsonx]
## IAM Service access roles

Service roles apply to individual services and define actions permitted within the service. IBM Cloud Object Storage has its own set of Service access roles. See Setting up IBM Cloud Object Storage for use with IBM watsonx .

---

[S5] (D9B02A6929162AF5F13E95C700CE0E548F6A9EE3, Controlling access to Cloud Object Storage buckets)
# Controlling access to Cloud Object Storage buckets

A bucket is a logical abstraction that provides a container for data. Buckets in Cloud Object Storage are created in IBM Cloud. Within a Cloud Object Storage instance, you can use policies to restrict users' access to buckets.

Here's how it works:

In this illustration, two credentials are associated with a Cloud Object Storage instance. Each of the credentials references an IAM service ID in which policies are defined to control which bucket that service ID can access. By using a specific credential when you add a Cloud Object Storage connection to a project, only the buckets accessible to the service ID associated with that credential are visible.

To create connections that restrict users' access to buckets, follow these steps.

First, in IBM Cloud:

- Create a Cloud Object Storage instance and several buckets
- Create a service credential and Service ID for each combination of buckets that you want users to be able to access
- Verify that the service IDs were created
- Edit the policies of each service ID to provide access to the appropriate buckets
- Copy values from each of the service credentials that you created
- Copy the endpoint Then, in your project:
- Add Cloud Object Storage connections that use the service credentials that you created
- Test users' access to buckets

---

[S6] (F908A5F1D788E2597335215A464817436A3D3ED1, IAM Platform access roles)
[Context: Levels of user access roles in IBM watsonx]
## IAM Platform access roles

The IAM Platform access roles are assigned and managed in the IBM Cloud account.

IAM Platform access roles provide permissions to manage the IBM Cloud account and to access services within IBM watsonx. The Platform access roles are Viewer , Operator , Editor , and Administrator . The Platform roles are available to all services on IBM Cloud.

The Viewer role has minimal, view-only permissions. Users need at least Viewer role to see the services in IBM watsonx. A Viewer can:

- View, but not modify, available service instances and assets
- Associate services with projects.
- Become collaborator in projects or deployment spaces.
- Create projects and deployment spaces if assigned appropriate permissions for Cloud Object Storage.

The Operator role has permissions to configure existing service instances.

The Editor role provides access to these actions:

- All Viewer role permissions.
- Provision instances of services.
- Update plans for service instances.

The Administrator role provides the same permissions as the Owner role for the account. With Administrator role, you can:

- All Viewer, Operator, and Editor permissions.
- Perform all management actions for services.
- Add users to the IBM Cloud account and assign roles
- Perform administrative tasks in IBM watsonx
- Manage services for IBM watsonx

To understand IAM Platform access roles, see IBM Cloud docs: What is IBM Cloud Identity and Access Management? .

---

[S7] (F0B03CE62E6DC8AC7598A8B8316C4BF8CEA132D5, Configuring Cloud Object Storage)
[Context: Data security]
## Configuring Cloud Object Storage

IBM Cloud Object Storage provides storage for projects, catalogs, and deployment spaces. You are required to associate an IBM Cloud Object Storage instance when you create projects, catalogs, or deployment spaces to store files for assets, such as uploaded data files or notebook files. The Lite plan instance is free to use for storage capacity up to 25 GB per month.

You can also access data sources in an IBM Cloud Object Storage instance. To access data IBM Cloud Object Storage, you create an IBM Cloud Object Storage connection when you want to connect to data stored in IBM Cloud Object Storage. An IBM Cloud Object Storage connection has a different purpose from the IBM Cloud Object Storage instance that you associate with a project, deployment space, or catalog.

The IBM Cloud Identity and Access Management (IAM) service securely authenticates users and controls access to IBM Cloud Object Storage. See IBM Cloud docs: Getting started with IAM for instructions on setting up access control for Cloud Object Storage on IBM Cloud.

See IBM Cloud docs: Getting started with IBM Cloud Object Storage

---

[S8] (812C39CF410F9FE3F0D0E7C62ED1BC015370C849, Why am I unable to add storage to an existing project or to see the IBM Cloud Object Storage selection in the New Project dialog?)
[Context: Frequently asked questions > IBM Cloud Object Storage]
### Why am I unable to add storage to an existing project or to see the IBM Cloud Object Storage selection in the New Project dialog?

IBM Cloud Object Storage requires an extra step for users who do not have administrative privileges for it. The account administrator must enable nonadministrative users to create projects .

If you have administrator privileges and do not see the latest IBM Cloud Object Storage, try again later because server-side caching might cause a delay in rendering the latest values.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_26 — redbooks_eval_v1 / RB_Q022

**Question:** According to Table 3-2 in the DataPower guide, what is the difference between `pubcert:` and `sharedcert:` shared directories?

**Reference answer:** `pubcert:` holds common web browser certificates (uploaded from the default domain), while `sharedcert:` stores keys and certificates for application development, both accessible across domains.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.89)
[Context: 3.1.5 Domain resource consumption > 3.2 Domain structure > 3.2.1 Local flash-based file system]
| pubcert:    | Contains certificates that are commonly used by web browsers. Certificates in this folder are accessible from any application domain. However, you must be in the default domain to upload public certificates to this folder.                                                                                                                                                                                                                                                                                                                                                                                          |
| sharedcert: | Contains keys and certificates for application development. Keys and certificates in this folder are accessible from any application domain. However, you must be in the default domain to create or upload keys and certificates to this folder.                                                                                                                                                                                                                                                                                                                                                                       |
| store:      | This directory contains example style sheets, default style sheets, and schemas that are used by the appliance. Do not modify the files in this directory. Each appliance contains only one store: directory. By default, this directory is visible to all domains. The store: directory has the following subdirectories: meta: Files used by the appliance itself msgcat: Message catalogs policies: Predefined WS-Policy definition files profiles: Style sheets used by DataPower services schemas: Schemas used by DataPower services dp: Encrypted, internal-use files pubcerts: Used internally by the appliance |

---

[S2] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.245)
[Context: Re-importing private key material > Using the sharedcert: directory for key material > 9.2.4 Checkpointing configurations for backing out changes]
## Using the sharedcert: directory for key material

A more practical option is to store the key material in the sharedcert: directory of the default domain. This directory is a special DataPower directory that can be written to only from the default directory but is shared across all of the application domains on the device. As with the cert: directory, the sharedcert: file system is encrypted and is write-only so that key material cannot be downloaded from the DataPower device.

Because the sharedcert: directory is shared across all domains, special care must be taken with the names of the files to ensure that there are no conflicts. It is also advisable that key and certificate files are password-protected due to the fact that they will be accessible within all domains.

As described in "Deployment Policy object" on page 218, you can use a deployment policy to manage the differences in private key file locations from one environment to the next.

## 9.2.4 Checkpointing configurations for backing out changes

Administrators of critical systems and components must have a way to back out changes after the changes are applied in case an implementation goes wrong. A decision to back out or roll back a change might be the result of a functional issue, a conflict in the environment, or a management decision to back out a change due to an unexpected effect on the business. Regardless of the reason for backing out the changes, most project teams will have a plan in place, and in certain cases, the back-out plan might be more complex than the original implementation plan.

---

[S3] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.88)
[Context: 3.2.1 Local flash-based file system]
## 3.2.1 Local flash-based file system

When an application domain is created, a set of dedicated directories in the flash-based file system is also created. The directories listed in Table 3-1 are specific to that domain, and the directories listed in Table 3-2 on page 67 are shared across all application domains. There are also several domains that are administrative in nature and are accessible only through the CLI within the default domain (as listed in Table 3-3 on page 67).

Table 3-1 Domain directories that exist in every domain

---

[S4] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.290)
[Context: Online resources > Help from IBM > Index]
cert-monitor category 128 Classless Inter-Domain Routing 33 coldStart 86 command line interface 2 advantages 245 audit log 24 authentication 243 automation 243 disadvantages 245 monitoring 83 usage 244 user group 12 communities SNMP 94-95 Compare Configuration 215 complex policy statement 11 concurrent development 210 Configuration Checkpoint 224 configuration file 65, 68 configuration managment best practices 225 configuration roles 195 configuration script 68 context 97 correlated data 139 CPU Usage 105 CPUUsage 105 credential mapping 6, 19-21, 23, 249, 251 Crypto Certificate Monitor 127 custom log categories

create 168 D data collector 138, 140, 151 data layer 135 data warehouse 134 DataPower appliance monitoring 138 DataPower appliance team 195 DataPower specialist group 195 DateTimeStatus 110 DB-9 serial port 82 default access rights 9 default domain 62, 70-71 directories 67 default gateway 34, 36, 40, 48, 50 multiple 48 default route 40-41, 48

default-log 68 delayed acknowledgement 50-51 deleting domains 75, 77 dependent private key 74 deployment best practices 225 empty application domain 212 hot 225 overwrite existing domain 213 deployment package 203 Deployment Policy 220 deployment policy 218-220 Destination Based Routing 38 developer domain 63 development assets 203 development roles 194 Disaster Recovery Mode 4 Distributed Management Task Force 240 domain 61 access control 64 application 62, 69-70, 72 configuration file 68 log messages 68 backup 63 benefits 62-63 best practices 77 capacity planning 64 configuration file 65 copying 74 default 62, 70-71 default, directories 67 deleting 75, 77, 212 developer 63 directories, shared 67 directories, specific 66 export 63 file system 65 import 63 imported 71 integration test 211 isolating network interface 76 local 71 logging 68 logging system 65 monitoring 69 name length 73 names 72 number of 64 orphaned object 76

---

[S5] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.246)
[Context: Re-importing private key material > Using the sharedcert: directory for key material > 9.2.4 Checkpointing configurations for backing out changes]
DataPower appliances provide a Configuration Checkpoint feature to support an easy method of immediately reverting to a previously saved domain configuration. The checkpoint function allows an administrator to save a copy of the running DataPower configuration to the local file system.

Configuration checkpoint: The configuration checkpoint function on the DataPower appliance is not designed to be a persistent repository of configuration states. Administrators who want a robust solution to manage DataPower change history need to consider using a software configuration management tool, such as Rational ClearCase, to store and manage versions of DataPower configurations.

Deployment teams can use the checkpoint feature in their implementation process in the following manner:

1. Perform a checkpoint of the existing running configuration of the target domain.
2. Import a new configuration package into the target domain.
3. If a back-out is required, roll back to previously checkpointed configuration.

See Figure 9-20.

Figure 9-20 Checkpointing configurations

<!-- image -->

Provided that the team had the forethought to use a checkpoint, the rollback feature can be a time-saver when backing out a project change. For details about the use of the domain checkpoint functionality, consult the Administrator's Guide in the DataPower product documentation set.

---

[S6] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.170)
[Context: Collecting application message content > 5.2.2 Monitoring hardware metrics and resource use > 5.2.3 IBM Tivoli Composite Application Manager for SOA DataPower agent comparisons]
- SM590000 IBM Tivoli Composite Application Manager for SOA DataPower data collector, which provides a complete application-level monitoring solution. It focuses on monitoring application traffic that is routed through Multi-Protocol Gateway and WS-Proxy service objects.

Table 5-1 on page 149 shows the differences between the two DataPower agents.

---

[S7] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.28)
[Context: 1.5 Authentication and credential mapping > 1.5.1 Locally managed users]
## 1.5.1 Locally managed users

DataPower appliances contain a built-in user repository that manages users and user groups.

A user object defines specific information that is associated with an individual who is being given access to the DataPower administrative interface. The details are minimal, including the name, password, access level, and domain restrictions. (We discuss DataPower domains in Chapter 3, "Domains" on page 61.)

A user's access level determines whether access privileges are managed by the DataPower RBM subsystem. Table 1-1 shows the available access levels and their descriptions.

Table 1-1 User access levels

---

[S8] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.550)
[Context: 15.7.2 SSL in cell management > Certificate expiration > Web server plug-in key ring]
## Web server plug-in key ring

When the web server forwards HTTPS requests, it must communicate directly with the application servers. For example, it might need to communicate from one node to another node inside the cell. The plug-in configuration is a bit different from the nodes. The plug-in does not separate trust and keystore files. Rather, it maintains only one keyring file.

You can generate the plug-in personal keys by using the administrative console. Then, you can add the node signer certificates to the keyring files. Finally, the manager can replicate the keystores to the web server directory structure.
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

````text
<untrusted_source_excerpts>
[S1] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.245)
[Context: Re-importing private key material > Using the sharedcert: directory for key material > 9.2.4 Checkpointing configurations for backing out changes]
## Using the sharedcert: directory for key material

A more practical option is to store the key material in the sharedcert: directory of the default domain. This directory is a special DataPower directory that can be written to only from the default directory but is shared across all of the application domains on the device. As with the cert: directory, the sharedcert: file system is encrypted and is write-only so that key material cannot be downloaded from the DataPower device.

Because the sharedcert: directory is shared across all domains, special care must be taken with the names of the files to ensure that there are no conflicts. It is also advisable that key and certificate files are password-protected due to the fact that they will be accessible within all domains.

As described in "Deployment Policy object" on page 218, you can use a deployment policy to manage the differences in private key file locations from one environment to the next.

## 9.2.4 Checkpointing configurations for backing out changes

Administrators of critical systems and components must have a way to back out changes after the changes are applied in case an implementation goes wrong. A decision to back out or roll back a change might be the result of a functional issue, a conflict in the environment, or a management decision to back out a change due to an unexpected effect on the business. Regardless of the reason for backing out the changes, most project teams will have a plan in place, and in certain cases, the back-out plan might be more complex than the original implementation plan.

---

[S2] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.89)
[Context: 3.1.5 Domain resource consumption > 3.2 Domain structure > 3.2.1 Local flash-based file system]
| pubcert:    | Contains certificates that are commonly used by web browsers. Certificates in this folder are accessible from any application domain. However, you must be in the default domain to upload public certificates to this folder.                                                                                                                                                                                                                                                                                                                                                                                          |
| sharedcert: | Contains keys and certificates for application development. Keys and certificates in this folder are accessible from any application domain. However, you must be in the default domain to create or upload keys and certificates to this folder.                                                                                                                                                                                                                                                                                                                                                                       |
| store:      | This directory contains example style sheets, default style sheets, and schemas that are used by the appliance. Do not modify the files in this directory. Each appliance contains only one store: directory. By default, this directory is visible to all domains. The store: directory has the following subdirectories: meta: Files used by the appliance itself msgcat: Message catalogs policies: Predefined WS-Policy definition files profiles: Style sheets used by DataPower services schemas: Schemas used by DataPower services dp: Encrypted, internal-use files pubcerts: Used internally by the appliance |

---

[S3] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.245)
[Context: Re-importing private key material > Using the sharedcert: directory for key material > 9.2.4 Checkpointing configurations for backing out changes]
Although this approach solves the issue of key deployment for backup and recovery, those organizations that choose to deploy configurations by first deleting the target application domain need a mechanism for redeploying the private key files to the DataPower appliance. One solution is to avoid deleting the application domain and instead to adopt a policy of overwriting changes, as described in "Overwriting the existing configuration" on page 213. If this method is not possible, an administrator can either re-import cryptographic material or store the files in the sharedcert: directory.

## Re-importing private key material

If desired, private key and public certificate files can either be re-imported to the device manually through the WebGUI, or the process of importing can be implemented with automation. Regardless of the method that is chosen for importing the key files, the real challenge is ensuring that the keys are stored securely while still being accessible to the deployment team.

It is recommended that administrators work closely with their organization's security team to ensure that any key material deployment solution does not introduce unnecessary risk to the solution.

---

[S4] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.89)
[Context: 3.1.5 Domain resource consumption > 3.2 Domain structure > 3.2.1 Local flash-based file system]
| Directory   | Usage                                                                                                                                                                                                                                                              |
|-------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| temporary:  | Used as temporary disk space by processing rules. Each application domain contains one temporary: directory. This directory is not shared across domains. During an upgrade, domain restart, reset, or device restart, the contents of this directory are deleted. |

Table 3-2 Domain directories that are shared across all domains

---

[S5] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.88)
[Context: 3.2.1 Local flash-based file system]
## 3.2.1 Local flash-based file system

When an application domain is created, a set of dedicated directories in the flash-based file system is also created. The directories listed in Table 3-1 are specific to that domain, and the directories listed in Table 3-2 on page 67 are shared across all application domains. There are also several domains that are administrative in nature and are accessible only through the CLI within the default domain (as listed in Table 3-3 on page 67).

Table 3-1 Domain directories that exist in every domain

---

[S6] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.246)
[Context: Re-importing private key material > Using the sharedcert: directory for key material > 9.2.4 Checkpointing configurations for backing out changes]
DataPower appliances provide a Configuration Checkpoint feature to support an easy method of immediately reverting to a previously saved domain configuration. The checkpoint function allows an administrator to save a copy of the running DataPower configuration to the local file system.

Configuration checkpoint: The configuration checkpoint function on the DataPower appliance is not designed to be a persistent repository of configuration states. Administrators who want a robust solution to manage DataPower change history need to consider using a software configuration management tool, such as Rational ClearCase, to store and manage versions of DataPower configurations.

Deployment teams can use the checkpoint feature in their implementation process in the following manner:

1. Perform a checkpoint of the existing running configuration of the target domain.
2. Import a new configuration package into the target domain.
3. If a back-out is required, roll back to previously checkpointed configuration.

See Figure 9-20.

Figure 9-20 Checkpointing configurations

<!-- image -->

Provided that the team had the forethought to use a checkpoint, the rollback feature can be a time-saver when backing out a project change. For details about the use of the domain checkpoint functionality, consult the Administrator's Guide in the DataPower product documentation set.

---

[S7] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.88)
[Context: 3.2.1 Local flash-based file system]
| Directory   | Usage                                                                                                                                                                                                                                                                                               |
|-------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| export:     | Contains the exported configurations that are created with the Export Configuration utility. Each application domain contains one export: directory. This directory is not shared across domains.                                                                                                   |
| cert:       | Contains keys and certificates for application development. Keys and certificates in this folder are specific to an application domain and are not accessible from any application domain. You must be in the specific application domain to create or upload keys and certificates to this folder. |

---

[S8] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.130)
[Context: File system usage]
```
<dp:response xmlns:dp="http://www.datapower.com/schemas/management"> <dp:timestamp>2010-07-19T15:20:43-04:00</dp:timestamp> <dp:status> <MemoryStatus xmlns:env="http://www.w3...[omitted]...elope"> <Usage>14</Usage> <TotalMemory>4148536</TotalMemory> <UsedMemory>587969</UsedMemory> <FreeMemory>3560567</FreeMemory> <ReqMemory>884132</ReqMemory> <HoldMemory>296163</HoldMemory> </MemoryStatus> </dp:status> </dp:response>
```
</untrusted_source_excerpts>
````

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_27 — watsonx_docs_qa_v1.1 / train_29

**Question:** What is Watson OpenScale?

**Reference answer:** Watson OpenScale is a tool that helps organizations evaluate and monitor the performance of their AI models. It tracks and measures outcomes from AI models, and helps ensure that they remain fair, explainable, and compliant no matter where the models were built or are running. Watson OpenScale also detects and helps correct the drift in accuracy when an AI model is in production.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (812C39CF410F9FE3F0D0E7C62ED1BC015370C849, What is Watson OpenScale)
[Context: Frequently asked questions > Watson OpenScale]
### What is Watson OpenScale

IBM Watson OpenScale tracks and measures outcomes from your AI models, and helps ensure they remain fair, explainable, and compliant wherever your models were built or are running. Watson OpenScale also detects and helps correct the drift in accuracy when an AI model is in production

---

[S2] (812C39CF410F9FE3F0D0E7C62ED1BC015370C849, Watson OpenScale questions)
[Context: Frequently asked questions]
## Watson OpenScale questions

- What is Watson OpenScale?
- How do I convert a prediction column from an integer data type to a categorical data type?
- Why does Watson OpenScale need access to training data?
- What does it mean if the fairness score is greater than 100 percent?
- How is model bias mitigated by using Watson OpenScale?
- Is it possible to check for model bias on sensitive attributes, such as race and sex, even when the model is not trained on them?
- Is it possible to mitigate bias for regression-based models?
- What are the different methods of debiasing in Watson OpenScale?
- Configuring a model requires information about the location of the training data and the options are Cloud Object Storage and Db2. If the data is in Netezza, can Watson OpenScale use Netezza?
- Why doesn't Watson OpenScale see the updates that were made to the model?
- What are the various kinds of risks associated in using a machine learning model?
- Must I keep monitoring the Watson OpenScale dashboard to make sure that my models behave as expected?
- In Watson OpenScale, what data is used for Quality metrics computation?
- In Watson OpenScale, can the threshold be set for a metric other than 'Area under ROC' during configuration?

---

[S3] (E45EEB80195E54D02A6F6CB7505F1FB73B4D4DAB, Watson OpenScale offering plan options)
# Watson OpenScale offering plan options

The Watson OpenScale enables responsible, transparent, and explainable AI.

With Watson OpenScale you can:

- Evaluate machine learning models for dimensions such as fairness, quality, or drift.
- Explore transactions to gain insights about your model.

---

[S4] (E45EEB80195E54D02A6F6CB7505F1FB73B4D4DAB, Next steps)
[Context: Watson OpenScale offering plan options]
## Next steps

Managing the Watson OpenScale service

Parent topic: watsonx.governance

---

[S5] (6E25D98279484E1D63CDEEFDD1D6A9F1917F1BA8, Events for private APIs)
[Context: Activity Tracker events > Events for model evaluation (Watson OpenScale)]
### Events for private APIs

Table: Events in Activity Tracker for Watson OpenScale private APIs
| Action | Description |
| --- | --- |
| aiopenscale.datamart.configure | Configure the Watson OpenScale instance |
| aiopenscale.datamart.delete | Delete the Watson OpenScale instance |
| aiopenscale.binding.create | Add service binding to the Watson OpenScale instance |
| aiopenscale.binding.delete | Delete service binding from the Watson OpenScale instance |
| aiopenscale.subscription.create | Add subscription to the Watson OpenScale instance |
| aiopenscale.subscription.delete | Delete subscription from the Watson OpenScale instance |

Parent topic: Administration

---

[S6] (6E25D98279484E1D63CDEEFDD1D6A9F1917F1BA8, Events for public APIs)
[Context: Activity Tracker events > Events for model evaluation (Watson OpenScale)]
### Events for public APIs

Table: Events in Activity Tracker for Watson OpenScale public APIs
| Action | Description |
| --- | --- |
| aiopenscale.metrics.create | Store metric in the Watson OpenScale instance |
| aiopenscale.payload.create | Log payload in the Watson OpenScale instance |

---

[S7] (0B35E778B109957EE1CC48FA8E46ED7A1633E380, Watson OpenScale does not show any available schemas)
[Context: Troubleshooting Watson OpenScale]
## Watson OpenScale does not show any available schemas

When a user attempts to retrieve schema information for Watson OpenScale, none are available. After attempting directly in DB2, without reference to Watson OpenScale, checking what schemas are available for the database userid also returns none.

Insufficient permissions for the database userid is causing database connection issues for Watson OpenScale.

Make sure the database user has the correct permissions needed for Watson OpenScale.

---

[S8] (2BB452B4C9E3458BC02A9D392961E9C643E402DE, Watson OpenScale)
[Context: Feature differences between watsonx deployments]
## Watson OpenScale

The following Watson OpenScale features are effectively the same on IBM watsonx as a Service and watsonx software on Cloud Pak for Data 4.8:

- Evaluate deployments for fairness
- Evaluate the quality of deployments
- Monitor deployments for drift
- View and compare model results in an Insights dashboard
- Add deployments from the machine learning provider of your choice
- Set alerts to trigger when evaluations fall below a specified threshold
- Evaluate deployments in a user interface or notebook
- Custom evaluations and metrics
- View details about evaluations in model factsheets

This table describes the differences in features between the Watson OpenScale service on the as-a-service and software deployment environments, differences between offering plans, and whether additional services are required.

Table: Differences IBM Watson OpenScale
| Feature | As a service | Software |
| --- | --- | --- |
| Upload pre-scored test data | Not available | Available |
| IBM SPSS Collaboration and Deployment Services | Not available | Available |
| Batch processing | Not available | Available |
| Support access control by user groups | Not available | Available |
| Free database and Postgres plans | Available | Postgres available starting in 4.8 |
| Set up multiple instances | Not available | Available |
| Integration with OpenPages | Not available | Available |
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (812C39CF410F9FE3F0D0E7C62ED1BC015370C849, What is Watson OpenScale)
[Context: Frequently asked questions > Watson OpenScale]
### What is Watson OpenScale

IBM Watson OpenScale tracks and measures outcomes from your AI models, and helps ensure they remain fair, explainable, and compliant wherever your models were built or are running. Watson OpenScale also detects and helps correct the drift in accuracy when an AI model is in production

---

[S2] (E45EEB80195E54D02A6F6CB7505F1FB73B4D4DAB, Watson OpenScale offering plan options)
# Watson OpenScale offering plan options

The Watson OpenScale enables responsible, transparent, and explainable AI.

With Watson OpenScale you can:

- Evaluate machine learning models for dimensions such as fairness, quality, or drift.
- Explore transactions to gain insights about your model.

---

[S3] (812C39CF410F9FE3F0D0E7C62ED1BC015370C849, Watson OpenScale questions)
[Context: Frequently asked questions]
## Watson OpenScale questions

- What is Watson OpenScale?
- How do I convert a prediction column from an integer data type to a categorical data type?
- Why does Watson OpenScale need access to training data?
- What does it mean if the fairness score is greater than 100 percent?
- How is model bias mitigated by using Watson OpenScale?
- Is it possible to check for model bias on sensitive attributes, such as race and sex, even when the model is not trained on them?
- Is it possible to mitigate bias for regression-based models?
- What are the different methods of debiasing in Watson OpenScale?
- Configuring a model requires information about the location of the training data and the options are Cloud Object Storage and Db2. If the data is in Netezza, can Watson OpenScale use Netezza?
- Why doesn't Watson OpenScale see the updates that were made to the model?
- What are the various kinds of risks associated in using a machine learning model?
- Must I keep monitoring the Watson OpenScale dashboard to make sure that my models behave as expected?
- In Watson OpenScale, what data is used for Quality metrics computation?
- In Watson OpenScale, can the threshold be set for a metric other than 'Area under ROC' during configuration?

---

[S4] (812C39CF410F9FE3F0D0E7C62ED1BC015370C849, Why doesn't Watson OpenScale see the updates that were made to the model?)
[Context: Frequently asked questions > Watson OpenScale]
### Why doesn't Watson OpenScale see the updates that were made to the model?

Watson OpenScale works on a deployment of a model, not on the model itself. You must create a new deployment and then configure this new deployment as a new subscription in Watson OpenScale. With this arrangement, you are able to compare the two versions of the model.

---

[S5] (812C39CF410F9FE3F0D0E7C62ED1BC015370C849, Why does Watson OpenScale need access to training data?)
[Context: Frequently asked questions > Watson OpenScale]
### Why does Watson OpenScale need access to training data?

You must either provide Watson OpenScale access to training data that is stored in Db2 or IBM Cloud Object Storage, or you must run a Notebook to access the training data.

Watson OpenScale needs access to your training data for the following reasons:

- To generate contrastive explanations: To create explanations, access to statistics, such as median value, standard deviation, and distinct values from the training data is required.
- To display training data statistics: To populate the bias details page, Watson OpenScale must have training data from which to generate statistics.
- To build a drift detection model: The Drift monitor uses training data to create and calibrate drift detection.

In the Notebook-based approach, you are expected to upload the statistics and other information when you configure a deployment in Watson OpenScale. Watson OpenScale no longer has access to the training data outside of the Notebook, which is run in your environment. It has access only to the information uploaded during the configuration.

---

[S6] (812C39CF410F9FE3F0D0E7C62ED1BC015370C849, How is model bias mitigated by using Watson OpenScale?)
[Context: Frequently asked questions > Watson OpenScale]
### How is model bias mitigated by using Watson OpenScale?

The debiasing capability in Watson OpenScale is enterprise grade. It is robust, scalable and can handle a wide variety of models. Debiasing in Watson OpenScale consists of a two-step process: Learning Phase: Learning customer model behavior to understand when it acts in a biased manner.

Application Phase: Identifying whether the customer’s model acts in a biased manner on a specific data point and, if needed, fixing the bias. For more information, see Understanding how debiasing works and Debiasing options .

---

[S7] (812C39CF410F9FE3F0D0E7C62ED1BC015370C849, Configuring a model requires information about the location of the training data and the options are Cloud Object Storage and Db2. If the data is in Netezza, can Watson OpenScale use Netezza?)
[Context: Frequently asked questions > Watson OpenScale]
### Configuring a model requires information about the location of the training data and the options are Cloud Object Storage and Db2. If the data is in Netezza, can Watson OpenScale use Netezza?

Use this Watson OpenScale Notebook to read the data from Netezza and generate the training statistics and also the drift detection model.

---

[S8] (0B35E778B109957EE1CC48FA8E46ED7A1633E380, Troubleshooting Watson OpenScale)
# Troubleshooting Watson OpenScale

You can use the following techniques to work around problems with IBM Watson OpenScale.

- When I use AutoAI, why am I getting an error about mismatched data?
- Why am I getting errors during model configuration?
- Why are my class labels missing when I use XGBoost?
- Why are the payload analytics not displaying properly?
- Error: An error occurred while computing feature importance
- Why are some of my active debias records missing?
- Watson OpenScale does not show any available schemas
- A monitor run fails with an OutOfResources exception error message
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_28 — redbooks_eval_v1 / RB_Q053

**Question:** When automating DataPower migrations between development and production, how should domain directories and environmental dependencies be handled together?

**Reference answer:** Domain-specific artifacts in `local:`/`cert:` must be preserved cleanly during migration, `temporary:` data is discarded on restart, shared browser/app certs live in `pubcert:`/`sharedcert:`, and environment-specific endpoints (back-end targets, FSH listeners, MQ/SNMP/Tivoli addresses, private keys) must be parameterized.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.234)
[Context: 9.2 Deployment > 9.2.1 Upgrading an existing implementation > Starting from an empty application domain]
## 9.2 Deployment

Deploying a DataPower appliance configuration into a production or testing environment is an important step in the life cycle and must always be executed in a well-thought-out manner. Although the DataPower appliance is designed and built to support rapid changes to configurations during development, it is important to deploy those changes in a way that is both repeatable and reversible. Fortunately, the device provides built-in functionality to facilitate controlled deployment of configuration packages.

## 9.2.1 Upgrading an existing implementation

A fundamental decision for deploying a configuration to an existing application domain is deciding whether to start with an empty domain or to deploy the new configuration on top of an existing configuration. This decision has ramifications for how configurations are exported, how they are imported, and how devices are managed.

## Starting from an empty application domain

An advantage of starting with an empty application domain is the assurance that only the objects and settings that have been exported from the development environment will be active after the import. However, this approach presents the following disadvantages:

- SM590000 Removing the existing configuration adds to the complexity of the deployment process.
- SM590000 Assets within the domain might be specific to the environment and will not be contained in the deployment package (for example, private and public key files, deployment policy objects, and log target configuration).
- SM590000 DataPower configuration objects cannot be deleted if they are in use.

As described in Chapter 3, "Domains" on page 61, domain deletion is an asynchronous task and was not originally designed as a mechanism for deployment. Instead, the recommendation is to overwrite the existing configuration with a new configuration. However, in cases where the new configuration differs significantly from the existing version, it often makes sense to start from the beginning rather than reconcile two dissimilar configurations.

---

[S2] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.100)
[Context: 3.6 Further reading]
- SM590000 Avoid creating service objects in the default domain. Restrict the default domain to network-related configuration and any other appliance-wide settings. Using the default domain for other purposes makes migrating and upgrading difficult.
- SM590000 Do not restore the default domain from a separate appliance. See Backing up, exporting, and importing the configuration of an IBM WebSphere DataPower SOA Appliance at this website:

[http://www-01.ibm.com/support/docview.wss?uid=swg21416135](http://www-01.ibm.com/support/docview.wss?uid=swg21416135)

- SM590000 Although domain names can be as long as 128 characters, try to keep them as short as possible. In addition to helping facilitate easy viewing when the domain name appears in a list in the WebGUI, external systems that monitor DataPower might have difficulty with long names.
- SM590000 Secure the default domain. Use RBM to define access policies that restrict access from non-administrative personnel.
- SM590000 Quiesce production domains before performing configuration activities to assure that any in-flight transactions complete.
- SM590000 Keep development, test, integration, and production domains on separate devices to facilitate easy migration between environments.
- SM590000 Remove unused ancillary configuration objects.
- SM590000 Configure high availability for external domain repositories to ensure that a domain's configuration is always available if the appliance is restarted.
- SM590000 Monitor for remote domain configuration error messages.
- SM590000 Do not migrate domains to older firmware levels. In the event that this type of migration becomes necessary, perform ample regression testing.

---

[S3] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.85)
[Context: 3.1 Application domains > 3.1.1 The default domain > 3.1.2 Domain use and benefits]
How a DataPower appliance is divided depends largely on its role within the enterprise. For example, a development appliance might contain the following domains:

- SM590000 Individual developer domains

In this case, each developer has a domain so that activities do not disrupt the activities of other developers. This design provides each developer with a "sandbox" or test environment for learning, testing, and troubleshooting.

- SM590000 Shared project domains

In this case, the domain can represent a single project (or application). Developers might build components in their own development domains and copy these components into this domain for integration with pieces created by other developers. This domain ultimately is promoted to test and production appliances.

Test and production appliances generally contain domains for specific applications or lines of business and rarely, if ever, contain developer domains.

The DataPower appliance domain model provides a number of benefits:

- SM590000 Logical segregation:
- Workspace segregation

Developers are segregated from each other. Role-Based Management (RBM) access policies can easily restrict developers from accessing each other's domains.

- Message segregation

Messages from one domain are not visible within other domains (except the default domain).

- Application segregation

A single domain can contain a set of services or configuration objects that are used by a single enterprise application. This type of segregation facilitates easy promotion between appliances and easy overall management and policy enforcement at the domain level.

- Line of business (LOB) segregation

A single domain can contain all services for a specific LOB.

- SM590000 Easy backup and restore (import/export)

---

[S4] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.237)
[Context: 9.2.2 Managing environment-specific values]
Figure 9-17 An orphaned configuration object

<!-- image -->

To further reduce the risk of introducing a defect when overwriting an existing deployment, organizations can consider the following actions:

- SM590000 Maintain an application domain in a nonproduction environment that is structurally identical (that is, the same objects, relationships, and definitions as the production configuration with parameters that correspond to the environment).
- SM590000 Deploy the new configuration in this preproduction environment to ensure that there are no unexpected issues.
- SM590000 Use the DataPower Compare Configuration function to compare the running configuration and the compressed package to be deployed (see the DataPower Administrator's Guide for details). This function allows an operations team to identify any unexpected changes or to compare the results with a list of expected changes provided by the application team.

## 9.2.2 Managing environment-specific values

Certain configuration values within a DataPower appliance solution differ, depending on the environment to which it is deployed. For example, a DataPower appliance implementation that protects a back-end web service can route messages to the URL http://mylaptop:8080/test in development but needs to route messages to http://realserver:8443 in the production environment. The challenge for a DataPower operations team is to ensure that a deployed configuration will work within the target environment while avoiding any damage to the integrity of the tested solution.

---

[S5] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.225)
[Context: System-level configuration > Development assets > Deployment packages]
## Deployment packages

Although revision control of the atomic development assets is useful in a development environment, it is more practical to manage a complete deployment package when migrating to testing and production environments. In the DataPower appliance context, this type of management means using the Export Configuration function to generate a compressed package and storing the entire package in the repository. This function provides the deployment team with a history of deployment packages within the repository and ensures that a domain can be returned to a versioned state by importing the appropriate package.

---

[S6] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.238)
[Context: Host name resolution]
The following DataPower configuration values typically need to be modified due to environmental dependencies:

- SM590000 Back-end destination addresses
- SM590000 External server addresses (including MQ servers, IBM Tivoli Access Manager, and Simple Network Management Protocol (SNMP) servers)
- SM590000 Front-Side Handler listener addresses for inbound messages
- SM590000 Locations for XML, schema, XSLT, and other external files
- SM590000 Security material (including private keys and keytabs)
- SM590000 Custom variables that drive environment-specific behavior (for example, a flag that is used to indicate the verbosity of error messages is set to terse in a production environment)

Overall, the controlled modification and management of environment values are common requirements for DataPower administrators, and there are multiple solutions available. Both DataPower appliance configurations and operating environments differ greatly from one user to the next. Thus, it is important to find a solution that fits the organization's own needs.

The risk, complexity, and flexibility of each type of value management solution are good indicators of the solution suitability. Often, it makes sense to combine strategies to obtain the best fit.

---

[S7] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.93)
[Context: 3.3.2 Imported domain configurations > Local domains > Imported domains > 3.4 Usage considerations]
Important to save changes: Application domains are configuration objects that are owned by the default domain. Thus, it is important to save the default domain's configuration after creating any new domains.

## 3.3.2 Imported domain configurations

By default, when a domain is created, its configuration is stored locally, as described in 3.2.2, "Domain configuration files" on page 68. It is also possible to create a domain that, when started, imports its configuration from a remote location. Both local and imported domains have specific usage scenarios and considerations.

## Local domains

Domains that are purposed for development are always defined as local. As developers modify the objects within the domain, they save the active configuration to the local configuration file. If the domain or appliance is restarted, the saved configuration is used to reconstitute the domain.

## Imported domains

Imported domains fetch their configuration from a remote location. This type of domain is read-only. After a domain is initialized, any changes that occur to the running configuration cannot be saved, which disqualifies imported domains for development use. However, imported domains are ideally suited for test and production environments.

Modifying imported domains: An imported domain's running configuration can be modified, but the modifications cannot be saved. When the appliance is rebooted or the domain is restarted, those changes are lost. Changes can be made only to local domains.

## 3.4 Usage considerations

Domains provide a powerful and convenient way to segment a single DataPower appliance. Creating and using domains is simple and intuitive. This section provides additional guidance when configuring or using domains.

---

[S8] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.233)
complexity arises in managing parallel development of the services, processing policies, and listener objects that are associated with the DataPower web graphical user interface (GUI)-based configuration.

One approach allows individual developers to work in their own domains with a configuration that is exported from the SCM tool. Environment-specific values, such as IP addresses and ports, might need to be modified for each domain, but the actions and the order of operations within the processing policy remain the same.

Upon completion of a change, the developer is responsible for merging any changes made to the configuration with the official version before checking in the change to the SCM tool. This method entails maintaining a build management or integration test domain for testing merges to ensure that they have not broken the configuration. Configurations can be merged with the import and export facilities that are provided within the device or through a textual merge of the exported DataPower configuration file; however, both approaches will likely require manual correction to address any conflicts or unintended errors that arise after the merge. Figure 9-13 illustrates the use of domains and merging to support a parallel development methodology.

Figure 9-13 Parallel development methodology support

<!-- image -->

Although it is technically possible to develop DataPower appliance solutions in this manner, it is rare to see an organization take this approach in the long term. Teams that have strong roots in parallel development often start by implementing complex processes and tooling to support parallel development of DataPower appliance solutions but abandon these processes after they gain a better understanding of the realities of appliance-based development. Although transformations, schemas, and XML-based registries are likely to change with a certain level of frequency and might require the involvement of many people, the configuration of DataPower processing policies and listener objects tends to change with less frequency and is usually best performed by a single individual.
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (7 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.225)
[Context: System-level configuration > Development assets > Deployment packages]
## Deployment packages

Although revision control of the atomic development assets is useful in a development environment, it is more practical to manage a complete deployment package when migrating to testing and production environments. In the DataPower appliance context, this type of management means using the Export Configuration function to generate a compressed package and storing the entire package in the repository. This function provides the deployment team with a history of deployment packages within the repository and ensures that a domain can be returned to a versioned state by importing the appropriate package.

---

[S2] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.237)
[Context: 9.2.2 Managing environment-specific values]
Figure 9-17 An orphaned configuration object

<!-- image -->

To further reduce the risk of introducing a defect when overwriting an existing deployment, organizations can consider the following actions:

- SM590000 Maintain an application domain in a nonproduction environment that is structurally identical (that is, the same objects, relationships, and definitions as the production configuration with parameters that correspond to the environment).
- SM590000 Deploy the new configuration in this preproduction environment to ensure that there are no unexpected issues.
- SM590000 Use the DataPower Compare Configuration function to compare the running configuration and the compressed package to be deployed (see the DataPower Administrator's Guide for details). This function allows an operations team to identify any unexpected changes or to compare the results with a list of expected changes provided by the application team.

## 9.2.2 Managing environment-specific values

Certain configuration values within a DataPower appliance solution differ, depending on the environment to which it is deployed. For example, a DataPower appliance implementation that protects a back-end web service can route messages to the URL http://mylaptop:8080/test in development but needs to route messages to http://realserver:8443 in the production environment. The challenge for a DataPower operations team is to ensure that a deployed configuration will work within the target environment while avoiding any damage to the integrity of the tested solution.

---

[S3] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.235)
[Context: Overwriting the existing configuration]
In these situations, a reasonable approach is to create a new domain rather than replacing the existing domain. For example, assume that a configuration exists in a domain named ESB\_1\_0. Furthermore, assume that the requirements have changed extensively and that the configuration is revamped. In this case, we might consider creating a new domain named ESB\_1\_1 and importing the configuration into this newly created empty domain.

Ultimately, your organization might choose to move forward with domain deletion or a domain reset as part of the deployment process. If this is the case, ensure that the device is removed from active use before executing the deletion. Starting with firmware version 3.8.1, DataPower products provide a quiesce function that gracefully disables a configuration object. See 9.2.5, "Hot deployment" on page 225 for details.

## Overwriting the existing configuration

Overwriting an existing DataPower configuration with a newer configuration might be perceived as risky by teams that have their roots in software deployment. This perception is because, traditionally, variations in server environments and application instances increase the risk of unexpected issues.

For example, a Java class that exists in production but not in the tested development code can wreak havoc when the application is started. However, on the DataPower appliance, this risk is greatly diminished. To understand the implications of overwriting a DataPower appliance configuration, it is important to first understand the structure and relationships of DataPower configuration objects.

Figure 9-14 A DataPower Multi-Protocol Gateway service object

<!-- image -->

The Multi-Protocol Gateway, Web Service Proxy (WS-Proxy), Business-to-Business (B2B) Gateway, Low Latency Messaging, and XML Gateway are all service objects within DataPower configurations. Without these top-level service objects, no messages can be processed, routed, or handled. Service objects define relationships to many other configuration objects, in particular Front-Side Handlers (FSHs), XML Managers, and processing policies, as shown in Figure 9-15 on page 214.

---

[S4] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.238)
[Context: Host name resolution]
The following DataPower configuration values typically need to be modified due to environmental dependencies:

- SM590000 Back-end destination addresses
- SM590000 External server addresses (including MQ servers, IBM Tivoli Access Manager, and Simple Network Management Protocol (SNMP) servers)
- SM590000 Front-Side Handler listener addresses for inbound messages
- SM590000 Locations for XML, schema, XSLT, and other external files
- SM590000 Security material (including private keys and keytabs)
- SM590000 Custom variables that drive environment-specific behavior (for example, a flag that is used to indicate the verbosity of error messages is set to terse in a production environment)

Overall, the controlled modification and management of environment values are common requirements for DataPower administrators, and there are multiple solutions available. Both DataPower appliance configurations and operating environments differ greatly from one user to the next. Thus, it is important to find a solution that fits the organization's own needs.

The risk, complexity, and flexibility of each type of value management solution are good indicators of the solution suitability. Often, it makes sense to combine strategies to obtain the best fit.

---

[S5] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.86)
[Context: 3.1.3 Segregating projects and LOBs > 3.1.4 Number of domains on an appliance]
- SM590000 Access control

Using role-based management, domains are easily protected and secured by unauthorized access.

- SM590000 Version control

Domains can be exported as a compressed file or as an XML file and saved within any popular source code management solution.

- SM590000 Easy rollback

Using either backup and restore functionality or the built-in configuration checkpoints facility, domains can be easily rolled back to a configuration from a previous point in time.

## 3.1.3 Segregating projects and LOBs

Application domains provide a useful way of supporting many projects from a variety of business and technology teams within the same physical appliance. The segregation of configuration helps to provide assurance to business stakeholders that their implementations will not be affected when another business' configuration is deployed to the production environment.

However, it is important to remember that the same physical system resources are shared across the device. Project teams and LOBs must be made aware of this sharing and must be willing to accept the risk that the over-utilization of processing or memory resources by one domain might affect their application.

If this risk is deemed unacceptable by the stakeholders, it might be necessary to purchase additional devices and physically separate usage. Alternatively, a DataPower team can use a process of capacity planning with negotiation of service-level agreements and DataPower service-level monitors (SLM) to greatly reduce the risk that a single application domain will consume an inordinate amount of system resources. See the Service Level Monitoring topic in the DataPower Information Center for more details about SLM functionality (the URL is in 3.6, "Further reading" on page 78).

## 3.1.4 Number of domains on an appliance

Although there is no set limit on the number of application domains that can be configured on a single appliance, there are several environmental considerations worth assessing to safeguard against the exhaustion of DataPower system resources. For example, having one application domain with 20 complex services will impose a larger strain on system resources than 10 application domains with 10 simple services.

---

[S6] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.85)
[Context: 3.1 Application domains > 3.1.1 The default domain > 3.1.2 Domain use and benefits]
How a DataPower appliance is divided depends largely on its role within the enterprise. For example, a development appliance might contain the following domains:

- SM590000 Individual developer domains

In this case, each developer has a domain so that activities do not disrupt the activities of other developers. This design provides each developer with a "sandbox" or test environment for learning, testing, and troubleshooting.

- SM590000 Shared project domains

In this case, the domain can represent a single project (or application). Developers might build components in their own development domains and copy these components into this domain for integration with pieces created by other developers. This domain ultimately is promoted to test and production appliances.

Test and production appliances generally contain domains for specific applications or lines of business and rarely, if ever, contain developer domains.

The DataPower appliance domain model provides a number of benefits:

- SM590000 Logical segregation:
- Workspace segregation

Developers are segregated from each other. Role-Based Management (RBM) access policies can easily restrict developers from accessing each other's domains.

- Message segregation

Messages from one domain are not visible within other domains (except the default domain).

- Application segregation

A single domain can contain a set of services or configuration objects that are used by a single enterprise application. This type of segregation facilitates easy promotion between appliances and easy overall management and policy enforcement at the domain level.

- Line of business (LOB) segregation

A single domain can contain all services for a specific LOB.

- SM590000 Easy backup and restore (import/export)

---

[S7] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.233)
complexity arises in managing parallel development of the services, processing policies, and listener objects that are associated with the DataPower web graphical user interface (GUI)-based configuration.

One approach allows individual developers to work in their own domains with a configuration that is exported from the SCM tool. Environment-specific values, such as IP addresses and ports, might need to be modified for each domain, but the actions and the order of operations within the processing policy remain the same.

Upon completion of a change, the developer is responsible for merging any changes made to the configuration with the official version before checking in the change to the SCM tool. This method entails maintaining a build management or integration test domain for testing merges to ensure that they have not broken the configuration. Configurations can be merged with the import and export facilities that are provided within the device or through a textual merge of the exported DataPower configuration file; however, both approaches will likely require manual correction to address any conflicts or unintended errors that arise after the merge. Figure 9-13 illustrates the use of domains and merging to support a parallel development methodology.

Figure 9-13 Parallel development methodology support

<!-- image -->

Although it is technically possible to develop DataPower appliance solutions in this manner, it is rare to see an organization take this approach in the long term. Teams that have strong roots in parallel development often start by implementing complex processes and tooling to support parallel development of DataPower appliance solutions but abandon these processes after they gain a better understanding of the realities of appliance-based development. Although transformations, schemas, and XML-based registries are likely to change with a certain level of frequency and might require the involvement of many people, the configuration of DataPower processing policies and listener objects tends to change with less frequency and is usually best performed by a single individual.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_29 — redbooks_eval_v1 / RB_Q070

**Question:** In WebSphere Application Server V8.5, what is the deprecation status of the `RMI` deployment manager connection method and what replacement is recommended if RMI-style transport is needed?

**Reference answer:** RMI is deprecated in WebSphere Application Server V8.5; IBM recommends using the default SOAP method or `JSR160RMI` if you want to stick to RMI.

**Benchmark unanswerable:** False

### Context A (7 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.115)
[Context: Federating an application server profile to a cell]
Note: You can choose the method to connect to the application server from the deployment manager. Consider using the default SOAP method if possible. Using the RMI method is also available but deprecated in WebSphere Application Server V8.5. Use the JSR160RMI connection type instead, if you want to stick to RMI.

Notice that if your application server profile is secured, you must provide credentials for both the application server and the deployment manager.

If you want to keep the applications you installed on the application profile, select the Include applications check box.

Figure 3-19 Federating the application profile using the deployment manager console

<!-- image -->

6. If the node you are adding runs on a Windows machine, you can register the new node agent to run as a Windows service. Click OK to start the profile federation.

The federation process is similar to the process described in "Using the addnode command" on page 83. You can observe the state of this operation in the console window.

When the process completes:

- SM590000 The profile directory for the application server still exists and is used for the new node.

---

[S2] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.150)
Note: In WebSphere Application Server V8, the RMI connector type option is deprecated. You should switch to the JSR160RMI connector type.

For details about the registerNode command, see the following website:

[http://publib.boulder.ibm.com/infocenter/wasinfo/v8r0/index.jsp?topic=/com.ibm.web sphere.nd.doc/info/ae/ae/ragt\_registerNode.html](http://publib.boulder.ibm.com/infocenter/wasinfo/v8r0/index.jsp?topic=/com.ibm.websphere.nd.doc/info/ae/ae/ragt_registerNode.html)

You can enter the command directly. For example, to register the application server defined by the SASrv40 profile to the administrative agent adminAgnt40, you would enter the following command:

registerNode.bat -profileName adminAgnt40 -profilePath "/opt/IBM/WebSphere/AppServer/profiles/SASrv40" -host t60 -connType SOAP -port 8877 -username wasadmin -password wasadmin08 -nodeusername wasadmin -nodepassword wasadmin08

Alternatively, you could create an execution file with the registerNode command. For example:

1. Create a file with contents similar to Example 3-5. The name of the file in this example is registerAppSrv01WithAdminAgent.bat. Modify the set statements to match your environment.

---

[S3] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.10)
[Context: WebSphere Application Server V8: Administration and Configuration Guide > First Edition (November 2011) > Contents]
| 10.2 Resource adapters . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .                                                                                                                | . . . . . . 415                 |
|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------|
| 10.2.1 Connection factory . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .                                                                                                                     | . . . . . . 416                 |
| 10.2.2 Installing and configuring resource adapters . . . . . . . . . . . . . . . . . . . .                                                                                                                                   | . . . . . . 416                 |

---

[S4] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.31)
[Context: 1.1.2 Directory conventions > 1.1.3 Profiles > 1.1.4 System management tools]
- SM590000 Integrated Solutions Console, referred to as the administrative console:

The administrative console is a browser-based client that uses a web application running in the web container to administer WebSphere Application Server.

The administrative console uses SOAP through HTTP or HTTPS to connect to the administrative application in the application server or deployment manager. The administrative application connects to the administrative service, which is responsible for modifying the configuration repository using JMX managed beans (MBeans).

- SM590000 WebSphere scripting client (wsadmin):

The wsadmin client is a non-graphical scripting interface that can be used to administer WebSphere Application Server from a command-line prompt. It uses the Bean Scripting Framework (BSF), which supports a variety of scripting languages. It provides multiple options to connect to the Mbeans: SOAP, RMI, JSR160RMI, IPC, and NONE. Note that the RMI connection option is deprecated. The default connection type is SOAP.

The NONE connection type connects directly to the configuration files, bypassing the application server. The NONE option allows the administrator to administer the application server even if the application server is not started, or if the embedded HTTP Server or administrative service is not responding. When using the NONE option, the administrator must be on the same system as the application server. There are some commands that require a running system (that is, $AdminControl); these commands are not functional with connection type NONE.

- SM590000 Task automation with Another Neat Tool (ANT):

With ANT, you can create scripts that compile, package, install, and test your application on WebSphere Application Server.

- SM590000 Administrative applications:

You can develop custom Java applications that use the Java Management Extensions (JMX) based on the WebSphere Application Programming Interface (API).

- SM590000 Command-line utilities:

---

[S5] (IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf, p.171)
[Context: Collecting application message content > 5.2.2 Monitoring hardware metrics and resource use > 5.2.3 IBM Tivoli Composite Application Manager for SOA DataPower agent comparisons]
| Monitors critical device-level metrics: SM590000 File system, CPU, and memory utilization SM590000 Network interface monitoring; TCP and HTTP status and statistics Monitors application-level traffic: SM590000 Resource utilization SM590000 Object status SM590000 System logs SM590000 Event notifications SM590000 Transaction latency SM590000 Network and connection statistics Receives SNMP traps from DataPower; can monitor any MIB on the device Alerts on abnormal conditions of critical events, such as battery failures, certificate expirations, and so on Quick deployment, especially for Multi-Protocol Gateways; no need to: SM590000 Implement XSL style sheets for every Multi-Protocol Gateway SM590000 Code XSL style sheets for each object flow SM590000 Map non-SOAP XML messages SM590000 Maintain XSL style sheets Supports XML Firewall objects and Multi-Protocol Gateway and WS-Proxy objects Detailed information about the flow itself (latency logs): SM590000 Includes metrics on front side and back side as well as latency of object flow itself (the application) SM590000 Data on individual transactions: near-real time Latency logs contains individual transaction details and data; potential performance implication | Monitors application-level traffic at the service/operation level for response times, message counts, message size, fault rate, and so on Graphical topology; provides an automatically drawn and correlated view of the end-to-end service transaction flow with alerting and metrics in Tivoli Enterprise Portal Service/operation grouping capabilities Data aggregation for: averages, standard deviations, min/max, missing percentages, faults, and so on Message content available Requestor ID tracking support Web Services Navigator tool Supports Multi-Protocol Gateway and WS-Proxy services XSL style sheets are required for Multi-Protocol Gateway monitoring: SM590000 Takes longer to deploy and manage SM590000 Intrusive to code flow

---

[S6] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.7)
[Context: WebSphere Application Server V8: Administration and Configuration Guide > First Edition (November 2011) > Contents]
| 4.3.4 Installing the WebSphere Application Server initial repository                                                                            | . . . . . . . . . . . . . . 147                                                         |
|-------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------|
| 4.4 Using Installation Manager . . . . . . . . . . . . . . . . . . . . .                                                                        | . . . . . . . . . . . . . . . . . . . . 148                                             |
| . . . . 4.4.1 Key features of Installation Manager . . . . . . . . . . . . .                                                                    | . . . . . . . . . . . . . . . . . . . . 148                                             |
| 4.4.2 Uninstalling Installation Manager . . . . . . . . . . . . . . . .                                                                         | . . . . . . . . . . . . . . . . . . . . 151                                             |

---

[S7] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.8)
[Context: WebSphere Application Server V8: Administration and Configuration Guide > First Edition (November 2011) > Contents]
| 6.4 Using command-line tools . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .                                                                                                  | . . . . . . . . . . . . . . . 261                                   |
|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------|
| 6.4.1 Command location . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .                                                                                                      | . . . . . . . . . . . . . . . 261                                   |
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.115)
[Context: Federating an application server profile to a cell]
Note: You can choose the method to connect to the application server from the deployment manager. Consider using the default SOAP method if possible. Using the RMI method is also available but deprecated in WebSphere Application Server V8.5. Use the JSR160RMI connection type instead, if you want to stick to RMI.

Notice that if your application server profile is secured, you must provide credentials for both the application server and the deployment manager.

If you want to keep the applications you installed on the application profile, select the Include applications check box.

Figure 3-19 Federating the application profile using the deployment manager console

<!-- image -->

6. If the node you are adding runs on a Windows machine, you can register the new node agent to run as a Windows service. Click OK to start the profile federation.

The federation process is similar to the process described in "Using the addnode command" on page 83. You can observe the state of this operation in the console window.

When the process completes:

- SM590000 The profile directory for the application server still exists and is used for the new node.

---

[S2] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.98)
[Context: 3.2.7 The centralized installation manager]
A generic server can be any server or process that is deemed necessary to support the application server environment:

- SM590000 C or C++ server or process
- SM590000 CORBA server
- SM590000 Java server
- SM590000 Remote Method Invocation (RMI) server

For more information about creating generic application servers and non-Java applications as a generic server, see the WebSphere Application Server V8.5 Information Center at:

[http://www14.software.ibm.com/webapp/wsbroker/redirect?version=phil&amp;product=was-ba se-dist&amp;topic=trun\_genericsvr\_create](http://www14.software.ibm.com/webapp/wsbroker/redirect?version=phil&product=was-base-dist&topic=trun_genericsvr_create)

## 3.2.7 The centralized installation manager

The centralized installation manager simplifies the installation and maintenance of application servers.

As an administrator, from the deployment manager you can remotely install or uninstall product packages and apply maintenance to specific nodes directly from the administrative console. Use this process to avoid having to log in and repetitively perform these tasks. Using the centralized installation manager, you can reduce the number of steps that are required to create and manage the environment. This reduction can simplify installation and patch management.

Tip: There are two versions of the centralized installation manager in WebSphere Application Server V8.5. The previous centralized installation manager is used to install and maintain WebSphere Application Server V7 installations. It is available on the system administration section of the deployment manager administrative console. The centralized installation manager that was introduced in WebSphere Application Server V8 is available in the jobs section of the deployment manager or job manager administrative console. It is used to install or maintain WebSphere Application Server V8 and later.

---

[S3] (IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf, p.607)
[Context: 17.5 Infrastructure migration considerations > 17.5.1 Coexistence > 17.5.2 Interoperability]
[http://download.oracle.com/javase/6/docs/api/deprecated-list.html](http://download.oracle.com/javase/6/docs/api/deprecated-list.html)

or

[http://download.oracle.com/javase/7/docs/api/deprecated-list.html](http://download.oracle.com/javase/7/docs/api/deprecated-list.html)

For more information about how to migrate specific application components such as web services, EJB, OSGi, and asynchronous beans, see the WebSphere Application Server V8.5 Information Center at:

[http://www14.software.ibm.com/webapp/wsbroker/redirect?version=phil&amp;product=was-ba se-dist&amp;topic=welcome\_migrating](http://www14.software.ibm.com/webapp/wsbroker/redirect?version=phil&product=was-base-dist&topic=welcome_migrating)

IBM provides a separate tool called WebSphere Application Migration Tool that is based on Rational Software. With this tool, you can quickly analyze your applications and highlight the parts that are not compatible, such as deprecated APIs.

## 17.5 Infrastructure migration considerations

This section addresses topics to consider when migrating from an existing environment to WebSphere Application Server V8.5.

---

[S4] (IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf, p.226)
[Context: 5.3.3 Federating an application server]
6. In the Federate Application Server (Part 1) window, specify the information that is needed to access the application server and the deployment manager, as shown in Figure 5-33.

Figure 5-33 Specify Application server settings (Part 1)

<!-- image -->

Enter the following information:

- Application server access information

This section contains the information needed to find and access the application server node configuration file system. This information includes the file system mount point, the directory path name, and, if administrative security is enabled on the application server, the administrator user ID and password.

- Deployment manager access information

Federating the application server requires that the deployment manager be running and accessible by the federation process. This section provides the information required to connect to the deployment manager, including the host name or IP address, JMX connection type and port, and the administrator user ID and password.

The node host name must always resolve to an IP stack on the system where the deployment manager runs. The node host name cannot be a DVIPA or a DNS name that, in any other way, causes the direction of requests to more than one system.

The user ID and password are required when global security is enabled on the Network Deployment cell unless an RMI connector is being used. If an RMI connector is being used, the identity information will be extracted from the thread of execution of the addNode job if the user ID and password are not specified.

Click Next.

---

[S5] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.192)
[Context: 5.3.3 Uploading jobs and associated instructions > 5.3.4 Federating an application server]
5. In the Federate Application Server (Part 1) window, specify the information that is needed to access the application server and the deployment manager, as shown in Figure 5-33.

Figure 5-33 Specify Application server settings (Part 1)

<!-- image -->

Enter the following information:

- Application server access information

This section contains the information needed to find and access the application server node configuration file system. This information includes the file system mount point, the directory path name, and, if administrative security is enabled on the application server, the administrator user ID and password.

- Deployment manager access information

Federating the application server requires that the deployment manager be running and accessible by the federation process. This section provides the information required to connect to the deployment manager, including the host name or IP address, JMX connection type and port, and the administrator user ID and password.

The node host name must always resolve to an IP stack on the system where the deployment manager runs. The node host name cannot be a DVIPA or a DNS name that, in any other way, causes the direction of requests to more than one system.

The user ID and password are required when global security is enabled on the Network Deployment cell unless an RMI connector is being used. If an RMI connector is being used, the identity information is extracted from the thread of execution of the addNode job if the user ID and password are not specified.

Click Next.

---

[S6] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.263)
[Context: Deployment manager Configuration tab > Deployment manager Runtime tab]
## Deployment manager Configuration tab

The four options on this window to note are:

- SM590000 Java SDKs

This option lets you view and chose the required version of SDKs for your deployment manager process. WebSphere Application Server V8.5 lets you select between Java SDK versions 1.6 and 1.7, both of them available for 32 and 64-bit systems. To be able to select between Java SDK versions 1.6 and 1.7, you must install both versions first. The default version that is selected when installing is Java SDK 1.6. If both versions are installed on your system, you can choose one of them and set it as default by clicking the Make Default button. Save your changes and restart the deployment manager process to use the newly selected JAVA SDK version.

- SM590000 Job managers

Click the Job managers link to work with job managers. You can view the job managers that this deployment manager is registered to, and you can register or unregister the deployment manager with a job manager.

- SM590000 Ports

Select the Ports link to view and manage the ports used by the deployment manager. This option is useful for finding the SOAP connector port required when federating a custom profile.

- SM590000 All Deployment Managers

Select the All Deployment Mangers link and, if you have a configured high-availability (HA) deployment manager environment, you can view and manage the configured deployment managers in your environment

## Deployment manager Runtime tab

The administrative console contains a Runtime tab for the deployment manager. To view the Runtime tab, click System administration → Deployment manager, and click the Runtime tab at the top of the page. Figure 7-2 on page 236 shows the Runtime tab.

---

[S7] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.527)
[Context: 14.2.3 EJB container > Cache settings > ORB thread pool size]
## ORB thread pool size

Method invocations to enterprise beans are only queued for requests coming from remote clients going through the RMI activity service. An example of such a client is an EJB client running in a separate JVM (another address space) from the enterprise bean. In contrast, no queuing occurs if the EJB client (either a servlet or another enterprise bean) is installed in the same JVM that the EJB method runs on and the same thread of execution as the EJB client.

Remote enterprise beans communicate by using the RMI/IIOP protocol. Method invocations initiated over RMI/IIOP are processed by a server-side ORB. The thread pool acts as a queue for incoming requests. However, if a remote method request is issued and there are no more available threads in the thread pool, a new thread is created. After the method request completes, the thread is destroyed. Therefore, when the ORB is used to process remote method requests, the EJB container is an open queue because of the use of unbounded threads.

---

[S8] (IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf, p.821)
[Context: 22.2.2 Application and web module class loaders]
Alternatively, if you developed Java applications that rely on the WebSphere JAR files that were in the install\_root/lib directory prior to V6.1, you need to modify your application to retain compatibility. WebSphere Application Server provides the following thin client libraries that are designed specifically for such applications:

- SM590000 The administrative client library
- SM590000 The web services client library

You can find these thin client libraries in the install\_root/runtimes directory:

- SM590000 com.ibm.ws.admin.client\_8.5.0.jar
- SM590000 com.ibm.ws.webservices.thinclient\_8.5.0.jar

These libraries provide everything your application might need to connect to and work with WebSphere. WebSphere Application Server V8.5 provides the ability to restrict access to internal WebSphere classes so that your applications do not make unsupported calls to WebSphere classes that are not published in the official WebSphere Application Server API. To restrict access to internal WebSphere classes, select the Access to internal server classes option in the main Application Server configuration page under Servers→ Server Types→ WebSphere Application servers→ YourAppSrvName.

The default setting for this option is Allow, meaning that your applications can make unrestricted calls to non-public internal WebSphere classes. This function might be prohibited in future releases. Therefore, as an administrator, consider switching this setting to Restrict to see whether applications still work as expected. If applications depend on non-public WebSphere internal classes, you will receive a ClassNotFoundException. In this case, you can switch back to the Allow setting. To retain compatibility with future WebSphere Application Server releases, developers can migrate applications so that the applications do not make unsupported calls to the WebSphere internal classes.
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

## PL30_30 — techqa_rag_eval_v1.1 / DEV_Q077

**Question:** I need to transfer my SPSS 24 licence to a new computer

I need to transfer my SPSS 24 license to a new machine. I have only used my activation code on one computer so far, and that computer was found to be defective which has led me to get a new computer. I was able to download SPSS 24 Gradpack onto the new computer, but every time I put in the activation code, the program gives me an error message saying that I am not allowed to generate any new licenses.

**Reference answer:** For installation & licensing issues on Student version and Graduate pack, contact your vendor.

**Benchmark unanswerable:** False

### Context A (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21985888.txt, Answer)
[Context: IBM How do I transfer my IBM SPSS product/software license from one machine to another? - United States]
ANSWER
It is not possible, nor required, to transfer a license from an existing product installation to a new product installation in order to use the product on a new host machine/computer. 
Due to the nature of the IBM SPSS software licensing technology, a license created for use on one product host machine/computer can not be used on a different host machine/computer. 

Unless otherwise specified in your IBM software licensing agreement, the following is the case:


 * A valid Authorized User product authorization code can be used to license up to two (2) product installations used by the same individual. 
 * A valid Site license allows for more than one user to license product installations using the same authorization code. 
 * Compliance with your IBM software licensing agreement does not require a transfer of a license from one host machine/computer to a different one. 
 * Compliance with your IBM software licensing agreement does not require the previously installed IBM SPSS product to be uninstalled in order to install and license the same product on a new host machine/computer. 
 * Compliance with your IBM software licensing agreement does not require the removal of the license of the previously installed product. 
 * Compliance with your IBM software licensing agreement does not require the return of previously issued licenses.


Note: Copying/pasting the installed software folders/files from one host machine/computer to another will not result in a working version of the product. 

If you wish to install and license an IBM SPSS product on a new computer, you need only: 

1. Install the software on the new host machine/computer.  * If you downloaded your software from IBM.com, you can move the .zip file from the old machine to the new. Please make sure to extract the files from the .zip file before beginning the install.
   
 * If you need to download the software, a number of tutorial videos are available here [http://www.ibm.com/software/passportadvantage/PassportAdvantageOnlinevideos.html].

---

[S2] (swg21985888.txt, Answer)
[Context: IBM How do I transfer my IBM SPSS product/software license from one machine to another? - United States]
2. License the software on the new host machine/computer. 
 * If you have authorization code for the product, you may use this authorization code. 
 * If you are using a pre-existing authorization code and receive a 'You are not allowed to generate any more new licenses' message, instructions for resolving this issue can be found here. [http://www.ibm.com/support/docview.wss?uid=swg21480566] 
 * If you do not have an authorization code for the product, instructions for creating an authorization code can be found here. [http://www-01.ibm.com/support/docview.wss?uid=swg21980065] 
 * If you have more than one authorization code available to you, instructions for confirming the authorization code can be found make sure you are here [http://www.ibm.com/support/docview.wss?uid=swg21486143]. 

Complete! 

You should now be able to run your software. 

If encounter a problem, please contact IBM SPSS Support. 

There are multiple ways to contact support. 

Your support contact depends on the Support Contract you chose at time of purchase. 
 * Customers with current support contracts can open a Support Request on Support Portal [https://www.ibm.com/support/home/?lnk=msdTS-supo-usen]. 
 * Everyone can use the Predictive Analytics Community Licensing Forums [https://developer.ibm.com/answers/topics/spsslicensing.html] to do the same. 
 * Students can use the Predictive Analytics Community Student Forums [https://developer.ibm.com/answers/topics/spssstudent.html].



Cross reference information Segment Product Component Platform Version Edition Business Analytics SPSS Modeler

---

[S3] (swg21994470.txt, Answer)
[Context: IBM Where can I get information about acquiring IBM SPSS software and licensing IBM SPSS products? - United States]
ANSWER
Where and how do I download and start using my IBM SPSS Software? [http://www.ibm.com/software/analytics/spss/support/get_spss.html]
How can I access my SPSS software downloads through IBM Passport Advantage online? [http://www.ibm.com/software/passportadvantage/PassportAdvantageOnlinevideos.html]

How do I get assistance with my software download problem? [http://www.ibm.com/support/docview.wss?uid=swg21981178]

How do I get my activation key (authorization code)? 


 * 
 * 
 * 
 * 
 * 
 *  I do not have access to the License Key Center. [http://www.ibm.com/support/docview.wss?uid=swg21980071] 
   
   I do have access to the License Key Center. [http://www.ibm.com/support/docview.wss?uid=swg21980065] 


I need additional information about using the License Key Center: 
 * Self-help tutorials 

 * Self-help video instruction


Frequently Asked General Questions about IBM SPSS product licensing 
 * How do I transfer software and license from one machine to another?
 * 
 * 
 * How do I create an SPSS authorization code as stand-alone versus an add-on module?
 * 
 * 
 * What is the difference between an authorization code and a license code?
 * 
 * 
 * What is a 'lock code' and where can I find it?
 * 
 * 
 * How do I change the Primary and/or the Technical Contact?
 * 
 * 
 * Is my authorization code good for any operating system?


I have a question/issue with applying/using an authorization or license code 

How do I activate my desktop SPSS Statistics product? [http://www.ibm.com/support/docview.wss?uid=swg21991408]

---

[S4] (swg21480177.txt, Overview)
[Context: IBM Unable to check out commuter license for Statistics 16.0 or higher from Sentinel License Manager 8.1 when it monitors non-SPSS programs - United States > Overview]
# IBM Unable to check out commuter license for Statistics 16.0 or higher from Sentinel License Manager 8.1 when it monitors non-SPSS programs - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I am running the Sentinel 8.1 License Manager to manage my licenses for SPSS 16, a few older versions of SPSS and some non-SPSS programs. I have set up my license manager to allow for commuter licenses. I am able to check out commuter licenses on machines running older versions of SPSS, but not for SPSS 16. There is no error message - I simply click on the commuter option and nothing happens.

For troubleshooting purposes I used a # character to comment out the non-SPSS licenses from the lservrc file in the license manager, restarted the license manager service, and I was then was able to check out Statistics commuter licenses. This, however, is inconvenient because I really need to have all of my programs monitored by the same server. How can I get around this problem?

---

[S5] (swg21482957.txt, Resolving The Problem)
[Context: IBM After changing date, when launching Modeler receive message: Licence error:  Licence key has expired or Error sub-code: 26 - United States]
RESOLVING THE PROBLEM
Modeler is reporting your license has expired. Please check your system date to ensure it is correct. If your system date is accurate and is not beyond the expiration date, you will need to contact IBM SPSS Technical Support and provide your Lock Code ID so your license can be reset. 

Note: This Lock Code needs to be a 8- code and not a 100- code. 
The below instructions will provide how the customer can generate a 8- Lock Code. 

1. Please go to a command prompt via Start->Run and type 'cmd'. 

2. Change to the IBM\SPSS\Modeler\xx\bin directory, 
e.g. cd "C:\Program Files\IBM\SPSS\Modeler\14.2\bin" 

3. Type "echoid -a" (no quotes). 

4. Please provide the lock code that begins with "8-" to the SPSS Technical Support representative. This lock code is to the right of "Host ID" in parenthesis. 

The representative will generate and send you an Override Code based on the machine's lock code. Please note this Override Code will only work for the machine whose lock code the customer provided. There will be an one week window to reset the license from the time the representative generates the Override Code. If user is unable to reset the license within this time frame, please inform the representative when you will be able to do so. If you have access to email, please provide your email address to the representative. You will receive an email containing a clean.lic file. Save this attachment to your SPSSInc\Clementinexx\bin directory.

---

[S6] (swg21985888.txt, Question)
[Context: IBM How do I transfer my IBM SPSS product/software license from one machine to another? - United States]
QUESTION
 How do I transfer my IBM SPSS product/software license from one machine to another?

---

[S7] (swg21476483.txt, Overview)
[Context: IBM Error 7004. All available licenses for SPSS for Windows are already in use. Specific symptom number: 206 - United States > Overview]
# IBM Error 7004. All available licenses for SPSS for Windows are already in use. Specific symptom number: 206 - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I am launching SPSS for Windows using a network license and encountering the following error:

The current license does not permit this job to continue.

followed by...

Error # 7004
All available licenses for SPSS for Windows are already in use.
This command not executed.

Specific symptom number: 206

What is the problem?

---

[S8] (swg21482957.txt, Resolving The Problem)
[Context: IBM After changing date, when launching Modeler receive message: Licence error:  Licence key has expired or Error sub-code: 26 - United States]
<< Support Rep: See Tech Note 1494587: How to generate the clean.lic >>
---------------------------------------------------------------------------------

After 8-xxxxx lock code has been provided to Support Rep, and user receives the clean.lic:

5. Please download the clean81.zip file [attached to this resolution] to a temporary location on your computer. 

6. Using an unzip utility extract the contents of clean81.zip into your IBM\SPSS\Modeler\xx\bin directory. Overwrite the file, lsclean.exe, when prompted. 
The Clean.lic is to be saved to the IBM\SPSS\Modeler\xx\bin directory as well.

7. Using Windows Explorer, navigate to the IBM\SPSS\Modeler\xx\bin directory and double-click clean.bat. 

If the following message is reported, the license has been reset: Cleaned trial information for feature "feature" version "version" from the system. 

If you provided the wrong lock code ID to the SPSS Technical Support representative, you will receive the message: Not authorized to run on this machine. 

If you receive the following message, the system date is not accurate or time is beyond the two-day window to reset the license. If the system date is accurate, please contact SPSS Technical Support for a new Override Code: LSClean license is expired. 

If the above procedure does not correct the problem, please contact IBM SPSS Technical Support
</untrusted_source_excerpts>
```

Reviewer 1 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — A: sufficiency `_____`; source and quote `_____`; notes `_____`

### Context B (8 supplied sources)

```text
<untrusted_source_excerpts>
[S1] (swg21985888.txt, Answer)
[Context: IBM How do I transfer my IBM SPSS product/software license from one machine to another? - United States]
ANSWER
It is not possible, nor required, to transfer a license from an existing product installation to a new product installation in order to use the product on a new host machine/computer. 
Due to the nature of the IBM SPSS software licensing technology, a license created for use on one product host machine/computer can not be used on a different host machine/computer. 

Unless otherwise specified in your IBM software licensing agreement, the following is the case:


 * A valid Authorized User product authorization code can be used to license up to two (2) product installations used by the same individual. 
 * A valid Site license allows for more than one user to license product installations using the same authorization code. 
 * Compliance with your IBM software licensing agreement does not require a transfer of a license from one host machine/computer to a different one. 
 * Compliance with your IBM software licensing agreement does not require the previously installed IBM SPSS product to be uninstalled in order to install and license the same product on a new host machine/computer. 
 * Compliance with your IBM software licensing agreement does not require the removal of the license of the previously installed product. 
 * Compliance with your IBM software licensing agreement does not require the return of previously issued licenses.


Note: Copying/pasting the installed software folders/files from one host machine/computer to another will not result in a working version of the product. 

If you wish to install and license an IBM SPSS product on a new computer, you need only: 

1. Install the software on the new host machine/computer.  * If you downloaded your software from IBM.com, you can move the .zip file from the old machine to the new. Please make sure to extract the files from the .zip file before beginning the install.
   
 * If you need to download the software, a number of tutorial videos are available here [http://www.ibm.com/software/passportadvantage/PassportAdvantageOnlinevideos.html].

---

[S2] (swg21985888.txt, Answer)
[Context: IBM How do I transfer my IBM SPSS product/software license from one machine to another? - United States]
2. License the software on the new host machine/computer. 
 * If you have authorization code for the product, you may use this authorization code. 
 * If you are using a pre-existing authorization code and receive a 'You are not allowed to generate any more new licenses' message, instructions for resolving this issue can be found here. [http://www.ibm.com/support/docview.wss?uid=swg21480566] 
 * If you do not have an authorization code for the product, instructions for creating an authorization code can be found here. [http://www-01.ibm.com/support/docview.wss?uid=swg21980065] 
 * If you have more than one authorization code available to you, instructions for confirming the authorization code can be found make sure you are here [http://www.ibm.com/support/docview.wss?uid=swg21486143]. 

Complete! 

You should now be able to run your software. 

If encounter a problem, please contact IBM SPSS Support. 

There are multiple ways to contact support. 

Your support contact depends on the Support Contract you chose at time of purchase. 
 * Customers with current support contracts can open a Support Request on Support Portal [https://www.ibm.com/support/home/?lnk=msdTS-supo-usen]. 
 * Everyone can use the Predictive Analytics Community Licensing Forums [https://developer.ibm.com/answers/topics/spsslicensing.html] to do the same. 
 * Students can use the Predictive Analytics Community Student Forums [https://developer.ibm.com/answers/topics/spssstudent.html].



Cross reference information Segment Product Component Platform Version Edition Business Analytics SPSS Modeler

---

[S3] (swg21994470.txt, Answer)
[Context: IBM Where can I get information about acquiring IBM SPSS software and licensing IBM SPSS products? - United States]
ANSWER
Where and how do I download and start using my IBM SPSS Software? [http://www.ibm.com/software/analytics/spss/support/get_spss.html]
How can I access my SPSS software downloads through IBM Passport Advantage online? [http://www.ibm.com/software/passportadvantage/PassportAdvantageOnlinevideos.html]

How do I get assistance with my software download problem? [http://www.ibm.com/support/docview.wss?uid=swg21981178]

How do I get my activation key (authorization code)? 


 * 
 * 
 * 
 * 
 * 
 *  I do not have access to the License Key Center. [http://www.ibm.com/support/docview.wss?uid=swg21980071] 
   
   I do have access to the License Key Center. [http://www.ibm.com/support/docview.wss?uid=swg21980065] 


I need additional information about using the License Key Center: 
 * Self-help tutorials 

 * Self-help video instruction


Frequently Asked General Questions about IBM SPSS product licensing 
 * How do I transfer software and license from one machine to another?
 * 
 * 
 * How do I create an SPSS authorization code as stand-alone versus an add-on module?
 * 
 * 
 * What is the difference between an authorization code and a license code?
 * 
 * 
 * What is a 'lock code' and where can I find it?
 * 
 * 
 * How do I change the Primary and/or the Technical Contact?
 * 
 * 
 * Is my authorization code good for any operating system?


I have a question/issue with applying/using an authorization or license code 

How do I activate my desktop SPSS Statistics product? [http://www.ibm.com/support/docview.wss?uid=swg21991408]

---

[S4] (swg21996561.txt, Overview)
[Context: IBM launch licenseactivator receive error said I did not have administrator rights - United States > Overview]
# IBM launch licenseactivator receive error said I did not have administrator rights - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I have downloaded SPSS Statistics version 24 and copied the old authorization key – but when I launch the license activator (jar file) I get the message that I do not have administrator rights to run the program. 

I am the Admin on this computer though so I shouldn't encounter that message.

---

[S5] (swg21486099.txt, Resolving The Problem)
[Context: IBM Why am I receiving a message with 'Error Code 201' and ' License generation failed'? - United States]
RESOLVING THE PROBLEM
The 'Error 201' with 'License generation failed' message is typically caused by the following: 

 * Expired authorization code (activation key). 
 * Authorization code (activation key) is for a different product version.


If you have installed a new version of an IBM SPSS product but are using a previously possessed code, the authorization code is likely not correct for the newly-installed product. Please contact your organization's IBM SPSS product coordinator to acquire a new authorization code correct for the new product version. If you installed a previously-installed version of an IBM SPSS product and using a previously possessed authorization code, the code is most likely expired. Please contact your organization's IBM SPSS product coordinator to acquire a new, unexpired authorization code.

---

[S6] (swg21684196.txt, Overview)
[Context: IBM Could not enter authorization code in License Authorization Wizard - United States > Overview]
# IBM Could not enter authorization code in License Authorization Wizard - United States

TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I installed the IBM SPSS Statistics on my computer with Windows 8. 
I was unable to resize the screen to see where to enter my license number.
Now when I open IBM SPSS Statistics it says it is unlicensed. 

How do I enter my license number now that it has been installed on my computer?

---

[S7] (swg21994470.txt, Answer)
[Context: IBM Where can I get information about acquiring IBM SPSS software and licensing IBM SPSS products? - United States]
I have a question/issue with applying/using an authorization or license code 

How do I activate my desktop SPSS Statistics product? [http://www.ibm.com/support/docview.wss?uid=swg21991408] 

How do I install an additional IBM SPSS Statistics module or function to an existing Statistics product installation? [http://www.ibm.com/support/docview.wss?uid=swg21985980] 

What are the steps to add an authorization code to License Manager on Linux, Solaris or AIX operating systems? [http://www.ibm.com/support/docview.wss?uid=swg21702183] 

What can I do to fix a message with 'authorization failed' and 'you are not allowed to generate any more new licenses'? [http://www.ibm.com/support/docview.wss?uid=swg21480566] 

What can I do about a message with 'authorization failed' and 'authorization code entered is not for this product/version'? [http://www.ibm.com/support/docview.wss?uid=swg21486143] 

Why am I receiving a message 'You do not have the correct administrator privileges to license this product' when I try to license my SPSS Statistics product? [http://www.ibm.com/support/docview.wss?uid=swg21966637] 

Why am I receiving a message with 'Error Code 201' and ' License generation failed'? [http://www.ibm.com/support/docview.wss?uid=swg21486099]

---

[S8] (swg21480566.txt, Question)
[Context: IBM Error message; 'You are not allowed to generate any more new licenses' when attempting to license IBM SPSS software, including IBM SPSS Statistics or Modeler - United States]
QUESTION
 When running the SPSS License Authorization Wizard on any IBM SPSS software product, I encounter one of the following errors:

Error Code: 106
You are not allowed to generate any more new licenses.
Express2LS

Lock Code:
Authorization Code:

OR

Authorization in progress ... (you authorization code will display here)
Authorization failed.: You are not allowed to generate any more new licenses.


What is the problem?
</untrusted_source_excerpts>
```

Reviewer 1 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

Reviewer 2 — B: sufficiency `_____`; source and quote `_____`; notes `_____`

