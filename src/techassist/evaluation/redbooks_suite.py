"""Curated 100-question IBM Redbooks evaluation suite builder and verifier (TASK-EVAL-01B)."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path
from typing import Any

import pymupdf

from techassist.evaluation.models import (
    EvalSplit,
    RedbookEvalItem,
    RedbookEvidenceItem,
    RedbooksSuiteManifest,
)

DP_PDF = "IBM Redbooks DataPower SOA Appliance Administration Deployment and Best Practices.pdf"
DB2_PDF = "IBM Redbooks DB2 UDB WebSphere Performance Tuning Guide.pdf"
WAS_CON_PDF = "IBM Redbooks WebSphere Application Server V8 Concepts Planning and Design Guide PDF.pdf"
WAS_V8_PDF = "IBM Redbooks WebSphere Application Server V8 Administration and Configuration Guide PDF.pdf"
WAS_V85_PDF = "IBM Redbooks WebSphere Application Server V8.5 Administration and Configuration Guide.pdf"


def _ev(doc_id: str, page: int, anchor: str) -> RedbookEvidenceItem:
    return RedbookEvidenceItem(
        doc_id=doc_id,
        page=page,
        evidence_id=f"{doc_id}#page={page}",
        verbatim_anchor=anchor,
    )


def _raw_question_bank() -> list[dict[str, Any]]:
    """Return 100 structured IBM Redbooks technical QA items (84 answerable + 16 unanswerable)."""
    items: list[dict[str, Any]] = []

    def add(
        cat: str,
        q: str,
        ref: str,
        ev: list[RedbookEvidenceItem],
        *,
        unans: bool = False,
        ver: str | None = None,
    ) -> None:
        items.append(
            {
                "category": cat,
                "question": q,
                "reference_answer": ref,
                "is_unanswerable": unans,
                "product_version_tag": ver,
                "source_evidence": ev,
            }
        )

    # --- 1. factual_retrieval (20) ---
    add("factual_retrieval", "What two sequential steps occur when a user logs in to a DataPower appliance?",
        "First the user is authenticated against a local or remote user repository (such as LDAP or RADIUS); second the user's credentials and privileges are established through credential mapping.",
        [_ev(DP_PDF, 28, "The user is authenticated against a user repository")])
    add("factual_retrieval", "How does DataPower RBM adapt the user interface when checking access policy statements?",
        "The RBM subsystem checks credentials against access profiles and adapts the UI to match user privileges by removing unavailable icons and enabling permitted ones.",
        [_ev(DP_PDF, 31, "adapts the user interface to match the user")])
    add("factual_retrieval", "What regular expression syntax do DataPower access policy statements support when matching target resources?",
        "DataPower access policy statements identify target resources using a Perl-compatible regular expression.",
        [_ev(DP_PDF, 31, "Perl-compatible regular exp")])
    add("factual_retrieval", "Which DataPower CLI command helps discover the first network hop from the appliance?",
        "Issuing the traceroute command from the DataPower CLI displays the network hops, with the first entry identifying the first hop.",
        [_ev(DP_PDF, 58, "issue a traceroute command from the CLI interface")])
    add("factual_retrieval", "What are the character rules and maximum length constraints for DataPower domain names?",
        "Domain names must be alphanumeric with no spaces or special characters, cannot exceed 128 characters, are recommended to stay under 80 characters, and cannot be renamed after creation.",
        [_ev(DP_PDF, 95, "Domain names cannot be longer than 128 characters")])
    add("factual_retrieval", "What happens to other DataPower crypto objects if an expired certificate object is automatically disabled?",
        "Any other crypto objects that reference the disabled certificate object are automatically disabled as well.",
        [_ev(DP_PDF, 150, "Any other crypto objects that reference the disabled certificate object will also be disabled")])
    add("factual_retrieval", "Why does the XB60 active/active DataPower B2B HA deployment require special attention for the B2B Gateway service?",
        "While other services do not persist state, the B2B Gateway service maintains state for active B2B messaging protocols and persists metadata on each device.",
        [_ev(DP_PDF, 212, "B2B Gateway service maintains state for any B2B messaging protocols")])
    add("factual_retrieval", "What security enforcement does the DataPower XML Management Interface (XMI) apply when listening on a TCP/IP port?",
        "When enabled, XMI binds to a specified TCP/IP port, enforces SSL connection rules via an SSL Proxy configuration object, and classifies XML management messages by URI.",
        [_ev(DP_PDF, 255, "Enforces Secure Sockets Layer (SSL) connection rules according to an SSL Proxy configuration object")])
    add("factual_retrieval", "What is the key architectural difference between WebSphere server groups and clones?",
        "Unlike server groups, clones represent real application server processes running on real physical nodes that can be distributed across machines for workload management.",
        [_ev(DB2_PDF, 48, "clones created from a server group represent real application server processes")])
    add("factual_retrieval", "What is the default expiration timeout for an HttpSession in WebSphere Application Server, and how can an application release it earlier?",
        "The default HttpSession timeout is 30 minutes; an application can release it explicitly by calling javax.servlet.http.HttpSession.invalidate().",
        [_ev(DB2_PDF, 72, "javax.servlet.http.HttpSession.invalidate()")])
    add("factual_retrieval", "In DB2 UDB, what does the MAX_CONNECTIONS database manager parameter control?",
        "MAX_CONNECTIONS determines the maximum size of the idle agent pool; excess agents are terminated after finishing their current request rather than returned to the pool.",
        [_ev(DB2_PDF, 128, "MAX_CONNECTIONS parameter determines the maximum size of the idle agent pool")])
    add("factual_retrieval", "What three resource granularities can DB2 UDB locks be held on?",
        "DB2 can hold concurrency control locks on a row, a table, or a table space.",
        [_ev(DB2_PDF, 142, "DB2 can either hold a lock on a row, a table or a table space")])
    add("factual_retrieval", "How does supervised mode operate in WebSphere Application Server autonomic health management?",
        "In supervised mode, the health management system creates a runtime task proposing reactions and sends recommendations to the administrator, who approves them by clicking a button.",
        [_ev(WAS_CON_PDF, 163, "creates a runtime task that proposes one or more reactions")])
    add("factual_retrieval", "When multiple independent WebSphere Application Server installations reside on the same host, how does applying a fix affect other installations?",
        "Each installation is independent, so applying a fix affects only that specific installation and does not require stopping the other installations.",
        [_ev(WAS_CON_PDF, 290, "affects only that specific WebSphere Application Server installation")])
    add("factual_retrieval", "In an active/standby deployment manager topology, how is work preserved during a deployment manager takeover?",
        "Deployment manager profiles are installed on a shared file system so active and standby deployment managers share the master configuration repository and workspace.",
        [_ev(WAS_CON_PDF, 380, "share an instance of the master configuration repository and workspace area")])
    add("factual_retrieval", "Where must an SCA contribution file be placed and named within a WebSphere SCA module?",
        "An SCA contribution is described in a file named sca-contribution.xml located inside the META-INF directory.",
        [_ev(WAS_V8_PDF, 880, "sca-contribution.xml in the META-INF directory")])
    add("factual_retrieval", "When does the WebSphere EJB container replicate stateful session bean data using DRS when failover is enabled?",
        "The EJB container prepares for failover by replicating stateful session bean data via DRS only when the stateful session bean is passivated.",
        [_ev(WAS_V8_PDF, 960, "replicating the stateful session bean data using DRS is when the stateful session bean is passivated")])
    add("factual_retrieval", "What standard core group is created automatically during WebSphere Application Server V8.5 installation?",
        "WebSphere Application Server provides one standard core group named DefaultCoreGroup created during installation, to which new server instances are added.",
        [_ev(WAS_V85_PDF, 575, "DefaultCoreGroup, that is created during installation")])
    add("factual_retrieval", "What naming convention is recommended for J2C connection factory JNDI names in WebSphere Application Server?",
        "As a convention, register J2C connection factory JNDI names prefixed with eis/, such as eis/<ConnectionFactoryName>.",
        [_ev(WAS_V85_PDF, 420, "use the value of the Name property prefixed with eis/")])
    add("factual_retrieval", "Which bindings files hold explicit target bindings for EJB and web modules when AutoLink is not used?",
        "Explicit target bindings are stored in ibm-ejb-jar.bnd.xml for an EJB module and ibm-web-bnd.xmi for a web module.",
        [_ev(WAS_V85_PDF, 850, "this bindings file is the ibm-ejb-jar.bnd.xml file")])

    # --- 2. table_lookup (16) ---
    add("table_lookup", "According to Table 3-1 in the DataPower guide, what is the domain-specific `export:` directory used for?",
        "In Table 3-1, the `export:` directory stores exported configurations created with the Export Configuration utility.",
        [_ev(DP_PDF, 88, "Contains the exported configurations that are created with the Export Configuration utility")])
    add("table_lookup", "According to Table 3-2 in the DataPower guide, what is the difference between `pubcert:` and `sharedcert:` shared directories?",
        "`pubcert:` holds common web browser certificates (uploaded from the default domain), while `sharedcert:` stores keys and certificates for application development, both accessible across domains.",
        [_ev(DP_PDF, 89, "sharedcert: Contains keys and certificates for application development")])
    add("table_lookup", "According to DataPower Table 3-1 and Table 3-2, how does `temporary:` differ in scope and persistence from `sharedcert:`?",
        "`temporary:` is per-domain temporary scratch disk space whose contents are deleted on upgrade or restart, whereas `sharedcert:` is shared across all application domains.",
        [_ev(DP_PDF, 89, "temporary: Used as temporary disk space by processing rules")])
    add("table_lookup", "In Table 1-1 of the DB2 UDB WebSphere Tuning Guide, which workload categories experience extremely time-sensitive or near real-time data changes?",
        "Customer Self-Service and Online Trading are characterized by legacy/time-sensitive data that changes frequently or in near real time.",
        [_ev(DB2_PDF, 31, "Table 1-1 Web site classification and workload patterns")])
    add("table_lookup", "According to Table 1-2 of the DB2 UDB WebSphere Tuning Guide, what six core considerations drive infrastructure topology selection?",
        "Table 1-2 summarizes topology selection criteria across Security, Performance, Throughput, Maintainability, availability, and session state considerations.",
        [_ev(DB2_PDF, 37, "Table 1-2 Topology selection criteria")])
    add("table_lookup", "According to Table 2-1 in the DB2 UDB Tuning Guide, which DB2 isolation level maps to the EJB `Serializable` isolation level?",
        "In Table 2-1, the EJB `Serializable` isolation level corresponds to DB2 `Repeatable Read`, which prohibits dirty, nonrepeatable, and phantom reads.",
        [_ev(DB2_PDF, 108, "Table 2-1 EJB and DB2 Isolation levels")])
    add("table_lookup", "In DB2 UDB Table 2-1, which reads are prevented and which remain possible under EJB `Repeatable read` (DB2 `Read Stability`) vs `Read committed` (DB2 `Cursor Stability`)?",
        "DB2 `Read Stability` prohibits dirty and nonrepeatable reads while allowing phantom reads; DB2 `Cursor Stability` prohibits dirty reads while allowing both nonrepeatable and phantom reads.",
        [_ev(DB2_PDF, 108, "Prohibits dirty reads and nonrepeatable reads, but it allows phantom reads")])
    add("table_lookup", "What does Table 1-1 in the WebSphere Concepts guide compare across WebSphere Application Server editions?",
        "Table 1-1 compares capabilities across WebSphere Application Server offerings including Liberty profile, Express, Base, Network Deployment/z/OS, and Liberty Core.",
        [_ev(WAS_CON_PDF, 33, "Table 1-1 Comparison of capabilities across WebSphere Application Server offerings")])
    add("table_lookup", "According to Table 3-1 of the WAS V8 Administration Guide, which profile types include the `Administrative Console` option by default during creation?",
        "In Table 3-1, Application server (Default) and Cell profiles deploy the Administrative Console option, whereas Deployment manager, Administrative agent, Job manager, and Custom profiles differ (`No` for several).",
        [_ev(WAS_V8_PDF, 109, "Table 3-1 Options available in the typical versus advanced path")])
    add("table_lookup", "According to Table 1-1 in the WAS V8.5 Administration Guide, how do Independent administration and Administrative agent differ regarding a centralized control point?",
        "Table 1-1 states that Independent administration provides no centralized control point (`No`), forcing administrators to juggle multiple consoles, whereas Administrative agent provides a centralized control point (`Yes`).",
        [_ev(WAS_V85_PDF, 54, "Table 1-1 Comparison of administration options for multiple stand-alone servers")])
    add("table_lookup", "According to Table 3-1 in the WAS V8.5 Administration Guide, what is deployed differently under `Typical` versus `Advanced` cell profile creation?",
        "Under Typical path, the administrative console and default application are deployed by default; under Advanced path, administrators choose whether to deploy the administrative console (recommended) and default application.",
        [_ev(WAS_V85_PDF, 108, "Table 3-1 Cell profile options")])
    add("table_lookup", "In Table 4-1 of the WAS V8.5 Administration Guide, what are the default Installation Manager binary and application data locations?",
        "Table 4-1 lists Binaries at `/InstallationManager/bin` and Application data at `/InstallationManager/appdata`.",
        [_ev(WAS_V85_PDF, 134, "Table 4-1 Installation Manager default locations")])
    add("table_lookup", "In Table 4-2 of the WAS V8 Administration Guide, what are the PSP Upgrade and Subset names for WebSphere Application Server V8.0 and Installation Manager?",
        "For WAS V8.0, Table 4-2 specifies Upgrade name `WASAS800` and Subset name `HBBO800`; for Installation Manager, Upgrade name `IIMZOSV1` and Subset `HGIN140`.",
        [_ev(WAS_V8_PDF, 179, "WebSphere Application Server WASAS800 HBBO800")])
    add("table_lookup", "In Table 4-2 of the WAS V8.5 Administration Guide, what are the PSP Upgrade and Subset names for WebSphere Application Server V8.5?",
        "For WAS V8.5, Table 4-2 specifies Upgrade name `WASAS850` and Subset name `HBBO850` (with Installation Manager `IIMZOSV1` / `HGIN140`).",
        [_ev(WAS_V85_PDF, 144, "WebSphere Application Server WASAS850 HBBO850")])
    add("table_lookup", "According to Table 7-1 of the WAS V8.5 Administration Guide, which z/OS ARM commands trigger a restart of a WebSphere server address space?",
        "In Table 7-1, `CANCEL address_space, ARMRESTART` and `MODIFY address_space, CANCEL,ARMRESTART` restart the address space, while plain `STOP`, `CANCEL`, or `MODIFY ..., CANCEL` do not.",
        [_ev(WAS_V85_PDF, 346, "Table 7-1 ARM Behavior and WebSphere Application Server for z/OS server instances")])
    add("table_lookup", "What does Example 3-1 (Bufferpool Snapshot) in the DB2 UDB Tuning Guide record for buffer pool `TPCDDATABP`?",
        "The snapshot for `TPCDDATABP` on database `TPC` reports 4473 buffer pool data logical reads, 207 physical reads, 20 data writes, and 218 ms total buffer pool read time.",
        [_ev(DB2_PDF, 164, "Bufferpool name = TPCDDATABP")])

    # --- 3. multi_step_procedure (16) ---
    add("multi_step_procedure", "How do you configure a DataPower SNMP log target to subscribe specifically to critical IBM MQ events?",
        "Name the log target on the Main tab, set Target Type to `SNMP`, add an Event Subscription with Event Category `mq` and Minimum Event Priority `critical`, then click Apply on the subscription and log target.",
        [_ev(DP_PDF, 120, "For the Minimum Event Priority field, select critical")])
    add("multi_step_procedure", "What steps should an administrator include during DataPower initial setup to detect expiring crypto certificates before they disable referencing objects?",
        "Enable the crypto certificate monitor functionality (which logs alerts within the Reminder Time) and configure a log target subscribing to the `cert-monitor` event category.",
        [_ev(DP_PDF, 150, "Set a log target with the cert-monitor category")])
    add("multi_step_procedure", "Because DataPower domain names are immutable, what workflow is used to rename an existing domain?",
        "Migrate or copy the domain's contents into a newly created domain with the desired name—making sure all artifacts in `local:` and `cert:` are transferred—and then remove the original domain.",
        [_ev(DP_PDF, 95, "copying its contents to a new domain and then removing the original domain")])
    add("multi_step_procedure", "What command sequence diagnoses a failing DNS entry on a DataPower appliance according to Chapter 3 preferred practices?",
        "Inspect DNS cache and hosts (`show dns`, `show dns-cache`, `show ip hosts`), optionally clear cache, start an Ethernet packet capture (`temporary:///DNStrace.pcap`), ping the failing hostname then IP, and re-inspect DNS cache.",
        [_ev(DP_PDF, 77, "packet-capture temporary:///DNStrace.pcap")])
    add("multi_step_procedure", "How does an automation system exchange management requests over the DataPower XML Management Interface (XMI)?",
        "Connect to the administrator-defined XMI TCP/IP IP and port, satisfy SSL/TLS and access security policies, and send an XML management message matching the target URI (such as SOMA, AMP, or WS-Management).",
        [_ev(DP_PDF, 255, "connects to the XMI at the TCP/IP IP address and port")])
    add("multi_step_procedure", "What steps verify a newly created WebSphere Application Server V8 deployment manager profile using First Steps and open the administrative console?",
        "Review `manageprofiles/profile_name_create.log` if errors appear, click Finish to open First Steps, run the Installation Verification Tool (IVT) to check startup logs, and open `http://<dmgr_host>:<admin_console_port>/ibm/console`.",
        [_ev(WAS_V8_PDF, 131, "The IVT process starts the deployment manager and checks the log file")])
    add("multi_step_procedure", "Which `imcl` flags are passed to run a silent package installation from a recorded Installation Manager response file?",
        "Run `imcl` with `input <response_file.xml>` to specify the response file, `-log <logfile>` to record the installation log, and `-acceptLicense` to accept the license terms.",
        [_ev(WAS_V8_PDF, 179, "imcl input /tmp/teste_plg.xml -log /tmp/silent.log -acceptLicense")])
    add("multi_step_procedure", "How do you install the Application Client package for WebSphere Application Server V8.5?",
        "Start Installation Manager, add the WebSphere supplements repository, click Install in the main window, and select Application Client for WebSphere Application Server V8.5.",
        [_ev(WAS_V85_PDF, 85, "Add the repository to the WebSphere supplements package")])
    add("multi_step_procedure", "When troubleshooting a web server routing issue where port 8080 is missing from WebSphere virtual hosts, what remediation sequence is required after adding port 8080?",
        "Add port 8080, then: (a) restart the deployment manager, (b) regenerate the plug-ins, (c) propagate the plug-ins, (d) refresh the web servers, and (e) re-check the URL.",
        [_ev(WAS_V85_PDF, 495, "Restart the deployment manager. b. Regenerate the plug-ins.")])
    add("multi_step_procedure", "How does the troubleshooting procedure change if port 8080 is already present in WebSphere virtual hosts?",
        "Regenerate the plug-ins, propagate the plug-ins, and restart the web servers (without needing to restart the deployment manager).",
        [_ev(WAS_V85_PDF, 495, "If port 8080 is present in the virtual hosts list")])
    add("multi_step_procedure", "How do you inspect bridge interfaces for `DefaultCoreGroup` core group access points in the WAS V8.5 administrative console?",
        "Select `CGAP_1\\DefaultCoreGroup`, click Show Detail to open the Core group access points window, and select Bridge interfaces under Additional Properties.",
        [_ev(WAS_V85_PDF, 690, "Select Bridge interfaces from Additional Properties")])
    add("multi_step_procedure", "What steps configure ITCAM for WebSphere Application Server data collection under PMI?",
        "After configuring the data collector, open the deployment manager console, navigate to Performance Monitoring Infrastructure for the server, and click the `ITCAM for WebSphere Application Server` link under Additional Properties to enable it.",
        [_ev(WAS_V85_PDF, 620, "navigate to the Performance Monitoring Infrastructure window")])
    add("multi_step_procedure", "How do you map EJB references during WAS V8 application installation for legacy EJB 2 or Web 2.3 modules?",
        "Either map each EJB reference explicitly to an enterprise bean or select `Allow EJB reference targets to resolve automatically` so explicit target JNDI names are not needed.",
        [_ev(WAS_V8_PDF, 845, "Allow EJB reference targets to resolve automatically")])
    add("multi_step_procedure", "How do you grant Installation Manager the required z/OS RACF permissions before installing WAS V8.5?",
        "Ensure the installer user has Read access to `FACILITY` profiles `BPX.FILEATTR.APF`, `BPX.FILEATTR.PROGCTL`, and `BPX.FILEATTR.SHARELIB`, plus `UNIXPRIV` profiles `SUPERUSER.FILESYS.CHOWN` and `CHANGEPERMS`.",
        [_ev(WAS_V85_PDF, 134, "BPX.FILEATTR.APF Read access to FACILITY profile BPX.FILEATTR.PROGCTL")])
    add("multi_step_procedure", "What process configures non-default unique ports when creating an application server on WAS V8.5 distributed platforms?",
        "Check `Generate Unique Ports` during application server creation to allocate non-conflicting ports automatically, and select a core group if multiple core groups exist.",
        [_ev(WAS_V85_PDF, 280, "Select the Generate Unique Ports box to have unique ports generated")])
    add("multi_step_procedure", "How does WebSphere Application Server V8.5 configure persistent session write frequency at the end of a servlet request?",
        "Choose the `End of servlet service` write frequency option so WebSphere writes modified HTTP session state to the persistent session database when `HttpServlet.service()` completes.",
        [_ev(DB2_PDF, 212, "writes the session data to the session database at the completion of the HttpServlet.service()")])

    # --- 4. cross_section_reasoning (16) ---
    add("cross_section_reasoning", "When automating DataPower migrations between development and production, how should domain directories and environmental dependencies be handled together?",
        "Domain-specific artifacts in `local:`/`cert:` must be preserved cleanly during migration, `temporary:` data is discarded on restart, shared browser/app certs live in `pubcert:`/`sharedcert:`, and environment-specific endpoints (back-end targets, FSH listeners, MQ/SNMP/Tivoli addresses, private keys) must be parameterized.",
        [_ev(DP_PDF, 89, "temporary: Used as temporary disk space"), _ev(DP_PDF, 238, "DataPower configuration values typically need to be modified due to environmental dependencies")])
    add("cross_section_reasoning", "How do DataPower Standby Control and XB60 B2B active/active HA differ in network failover design and persistent state handling?",
        "Standby Control uses active/passive failover sharing one VIP across Ethernet interfaces on the same segment with a single priority winner, whereas XB60 B2B active/active HA load-balances across multiple devices while accounting for persisted B2B Gateway state and metadata.",
        [_ev(DP_PDF, 68, "The two Ethernet interfaces operate in active/standby"), _ev(DP_PDF, 212, "B2B Gateway service maintains state for any B2B messaging protocols")])
    add("cross_section_reasoning", "Why should DataPower administrators pair `quiesce` operations with certificate expiration monitoring during production maintenance?",
        "Quiescing lets domains finish in-flight transactions before shutdown while refusing new traffic, and certificate expiration monitoring prevents unexpected outages caused by an expired certificate disabling all referencing crypto objects.",
        [_ev(DP_PDF, 98, "quiesce function that allows an administrator to bring down a domain"), _ev(DP_PDF, 150, "Any other crypto objects that reference the disabled certificate object will also be disabled")])
    add("cross_section_reasoning", "How do DB2 `MAX_CONNECTIONS` connection concentrator settings and WebSphere ORB/Web container thread pool tuning jointly control concurrency?",
        "Enabling DB2 connection concentrator (`MAX_CONNECTIONS > MAX_COORDAGENTS`) queues inactive DB connections until coordinator agents are free, while tuning WebSphere's ORB thread pool smaller than the Web container's Max Concurrency limits downstream remote EJB queuing overhead.",
        [_ev(DB2_PDF, 96, "number of threads in the ORB thread pool to a smaller value than the Web container"), _ev(DB2_PDF, 128, "Connection concentrator is enabled when MAX_CONNECTIONS is greater than MAX_COORDAGENTS")])
    add("cross_section_reasoning", "How do DB2 UDB locking granularity, EJB `Serializable` isolation, and transaction performance interact?",
        "EJB `Serializable` maps to DB2 `Repeatable Read`, which holds locks on every row touched by SQL SELECT statements until transaction completion; poor application isolation choices therefore increase lock contention on rows, tables, or tablespaces and degrade throughput.",
        [_ev(DB2_PDF, 108, "Serializable Repeatable Read"), _ev(DB2_PDF, 142, "poor application choices can have a significant negative impact"), _ev(DB2_PDF, 240, "every row that is touched by an SQL SELECT issued by the EJB")])
    add("cross_section_reasoning", "Why do WebSphere HTTP session programmatic invalidation (`HttpSession.invalidate()`) and persistent write frequency both affect database and JVM overhead?",
        "Leaving sessions until the 30-minute default expiry consumes WebSphere memory, while writing persistent sessions on `End of servlet service` writes to DB2 after every `HttpServlet.service()` call; releasing sessions early reduces both JVM retention and persistence churn.",
        [_ev(DB2_PDF, 72, "default is 30 minutes"), _ev(DB2_PDF, 212, "writes the session data to the session database at the completion")])
    add("cross_section_reasoning", "How do WebSphere clones and a production-identical performance test environment fit into IBM's performance tuning methodology?",
        "IBM emphasizes tuning on hardware/software identical to production under representative load while horizontally scaling with physical JVM clones whose updates propagate upon server group restart.",
        [_ev(DB2_PDF, 48, "Changes to a server group are propagated to its clones when the server group is restarted"), _ev(WAS_V8_PDF, 520, "hardware and software on the test system should be identical to the production")])
    add("cross_section_reasoning", "How do WebSphere active/standby deployment managers and horizontal/vertical scaling jointly eliminate single points of failure?",
        "Horizontal and vertical application server scaling removes runtime SPOFs, while active/standby deployment managers sharing the master repository on a shared file system ensure administrative takeover without losing work.",
        [_ev(WAS_CON_PDF, 224, "avoid a single point of failure (SPOF)"), _ev(WAS_CON_PDF, 380, "High availability function is created by active and standby deployment managers")])
    add("cross_section_reasoning", "How do WebSphere core groups, HA policies, and core group bridge access points support cell-wide singleton failover?",
        "Each core group runs a coordinator and HA policies within its boundary (DefaultCoreGroup by default), singleton failover relies on the High Availability Manager enabled across cluster members, and multi-core-group cells communicate across bridge interfaces in Core Group Access Points.",
        [_ev(WAS_V85_PDF, 575, "replication can occur only between members of the same core group"), _ev(WAS_V85_PDF, 690, "Core group access points window"), _ev(WAS_V8_PDF, 700, "High availability manager has to be enabled on all the members")])
    add("cross_section_reasoning", "When federating a secured application server profile into a deployment manager cell using `Generate Unique Ports`, what credentials and connection transport are required?",
        "If secured, administrators must supply credentials for both the application server and deployment manager, prefer default SOAP over deprecated RMI (or use `JSR160RMI`), and check `Generate Unique Ports` to prevent port conflicts.",
        [_ev(WAS_V85_PDF, 115, "provide credentials for both the application server and the deployment manager"), _ev(WAS_V85_PDF, 280, "Generate Unique Ports box")])
    add("cross_section_reasoning", "How do `Administrative agent` centralization and z/OS file system (`HFS`/`zFS`) choices affect managing multiple WebSphere environments?",
        "Administrative agent provides a centralized control point across multiple stand-alone servers sharing core binaries, while on z/OS clustered configuration data lives in `HFS` or `zFS` alongside `WLM APPLENV` cluster short names.",
        [_ev(WAS_V85_PDF, 54, "Profiles share a single set of product core files"), _ev(WAS_V85_PDF, 165, "The file system can be either HFS or zFS")])
    add("cross_section_reasoning", "How do EJB stateful session bean activation policies (`activate once` vs `activate at transaction boundary`) determine DRS failover readiness?",
        "Because DRS only replicates stateful session bean state upon passivation, beans configured with `activate once` are never passivated and lack replication opportunities, whereas `activate at transaction boundary` passivates after each transaction completes.",
        [_ev(WAS_V8_PDF, 960, "configure the bean with an activate once policy, the bean is essentially never passivated")])
    add("cross_section_reasoning", "How does WebSphere connect JMS applications on a service integration bus to an external IBM WebSphere MQ queue-sharing group?",
        "WebSphere MQ can be integrated either as a foreign bus via server-to-server MQ link channels or as a bus member WebSphere MQ server connecting directly to queues on an MQ queue manager or z/OS queue-sharing group with message format conversion.",
        [_ev(WAS_CON_PDF, 480, "sending messages to WebSphere MQ by using WebSphere MQ network as a foreign bus")])
    add("cross_section_reasoning", "How do WAS V8.5 Java batch job group/role security and external z/OS workload schedulers integrate safely?",
        "Group-and-role security requires both group affiliation match and role permission for job actions, while an external z/OS workload scheduler integrates securely with the WebSphere job scheduler to control enterprise batch jobs.",
        [_ev(WAS_V85_PDF, 795, "user and job are members of the same group and the user's role permits")])
    add("cross_section_reasoning", "How do WebSphere `Service mapping` and EJB `AutoLink` differ in decoupling service invocations vs Java EE EJB references?",
        "`Service mapping` (new in V8.5.5) intercepts service client calls to reroute endpoints and map operations/fields cleanly across service changes, whereas `AutoLink` resolves EJB references within EJB, web, or application client containers without explicit `ibm-ejb-jar.bnd.xml` bindings.",
        [_ev(WAS_V85_PDF, 36, "Service mapping feature is designed to shield applications"), _ev(WAS_V85_PDF, 850, "AutoLink feature handles only EJB references")])
    add("cross_section_reasoning", "How do `Independent administration` profiles and parallel WebSphere installations differ in maintenance isolation?",
        "Stand-alone profiles under a single installation share core product binaries (updating together cleanly), whereas separate parallel WebSphere installations on one host isolate fix packs independently so other installations stay online.",
        [_ev(WAS_CON_PDF, 290, "leaving the remaining installations on that system unaffected"), _ev(WAS_V85_PDF, 54, "When the product is updated, all of the profiles are updated")])

    # --- 5. product_version (16) ---
    add("product_version", "Which DataPower firmware version introduced the `quiesce` function for controlled domain shutdown?",
        "DataPower firmware version 3.8.1 introduced the quiesce function.",
        [_ev(DP_PDF, 98, "DataPower firmware version 3.8.1 introduces the quiesce function")],
        ver="DataPower 3.8.1")
    add("product_version", "In WebSphere Application Server V8.5, what is the deprecation status of the `RMI` deployment manager connection method and what replacement is recommended if RMI-style transport is needed?",
        "RMI is deprecated in WebSphere Application Server V8.5; IBM recommends using the default SOAP method or `JSR160RMI` if you want to stick to RMI.",
        [_ev(WAS_V85_PDF, 115, "deprecated in WebSphere Application Server V8.5. Use the JSR160RMI connection type")],
        ver="WAS V8.5")
    add("product_version", "Which WebSphere Application Server release introduced the `Service mapping` feature to shield clients from minor service changes?",
        "Service mapping was introduced as a new feature in WebSphere Application Server V8.5.5.",
        [_ev(WAS_V85_PDF, 36, "(New in V8.5.5) Service mapping")],
        ver="WAS V8.5.5")
    add("product_version", "What Java SE level and IBM SDK version are optionally supported in the WebSphere Concepts guide for modern Java applications?",
        "WebSphere Application Server provides optional support for IBM WebSphere SDK Java Technology Edition Version 7.0, compliant with Java SE 7 APIs.",
        [_ev(WAS_CON_PDF, 35, "IBM WebSphere SDK Java Technology Edition Version 7.0")],
        ver="WAS V8.5.5")
    add("product_version", "Which OSGi runtime framework and OSGi specification version does WebSphere Application Server V8.5 use for modular applications?",
        "WebSphere Application Server V8.5 uses Eclipse Equinox and implements OSGi V4.2, allowing OSGi applications to include EJBs and blueprint role security.",
        [_ev(WAS_V85_PDF, 950, "Eclipse Equinox as the framework for OSGi applications and OSGi V4.2")],
        ver="WAS V8.5")
    add("product_version", "What client offering was marked deprecated in WebSphere Application Server V8.5 alongside the Application Client installation workflow?",
        "The Pluggable Application Client was deprecated in WebSphere Application Server V8.5.",
        [_ev(WAS_V85_PDF, 85, "Deprecated feature: The Pluggable Application Client")],
        ver="WAS V8.5")
    add("product_version", "How do the z/OS PSP Upgrade and Subset identifiers differ between WebSphere Application Server V8.0 and V8.5?",
        "WAS V8.0 uses Upgrade `WASAS800` / Subset `HBBO800`, whereas WAS V8.5 uses Upgrade `WASAS850` / Subset `HBBO850`.",
        [_ev(WAS_V8_PDF, 179, "WASAS800 HBBO800"), _ev(WAS_V85_PDF, 144, "WASAS850 HBBO850")],
        ver="WAS V8.5")
    add("product_version", "According to Table 1-2 of the WebSphere Concepts guide, which Java EE version's technologies are detailed for WebSphere Application Server V8.5.5 Full Profile and Liberty?",
        "Table 1-2 details Java EE 6 technology support across WebSphere Application Server V8.5.5 Full Profile, Liberty profile, and Liberty Core.",
        [_ev(WAS_CON_PDF, 35, "Table 1-2 Java EE 6 technology support in WebSphere Application Server V8.5.5")],
        ver="WAS V8.5.5")
    add("product_version", "Which operating systems are additionally supported for development by the Liberty profile compared with the base application server?",
        "In development environments, the Liberty profile supports the same OSes as base plus Mac OS X and Ubuntu.",
        [_ev(WAS_CON_PDF, 33, "plus Mac OS X operating system and Ubuntu")],
        ver="WAS V8.5.5")
    add("product_version", "Which WebSphere ND version's Information Center is referenced for the DataPower Appliance Manager in the DataPower guide?",
        "The DataPower guide references the WebSphere Application Server Network Deployment V7 Information Center for the DataPower appliance manager overview.",
        [_ev(DP_PDF, 268, "WebSphere Application Server Network Deployment V7 Information Center")],
        ver="WAS V7")
    add("product_version", "Which WebSphere Application Server V8 profile types are created together when choosing the `Cell` profile creation path in V8 / V8.5?",
        "Creating a Cell profile builds two profiles: a deployment manager profile and an application server profile federated into the new cell.",
        [_ev(WAS_V8_PDF, 131, "deployment manager profile and an application server profile"), _ev(WAS_V85_PDF, 108, "a deployment manager profile and an application server profile that is federated")],
        ver="WAS V8.5")
    add("product_version", "Under WAS V8.5, which Installation Manager PSP Upgrade/Subset identifier remains identical across V8.0 and V8.5 z/OS tables?",
        "Installation Manager retains Upgrade `IIMZOSV1` and Subset `HGIN140` in both WAS V8.0 and WAS V8.5 Table 4-2.",
        [_ev(WAS_V8_PDF, 179, "IIMZOSV1 HGIN140"), _ev(WAS_V85_PDF, 144, "IIMZOSV1 HGIN140")],
        ver="WAS V8.5")
    add("product_version", "In the WAS V8.5 Administration Guide, what URL path pattern points to the V8.5 Application Client InfoCenter documentation?",
        "The V8.5 guide references `http://pic.dhe.ibm.com/infocenter/wasinfo/v8r5/topic/...`.",
        [_ev(WAS_V85_PDF, 85, "infocenter/wasinfo/v8r5")],
        ver="WAS V8.5")
    add("product_version", "What WebSphere Application Server V8 z/OS cluster workload management identifier is assigned from the cluster short name?",
        "In WAS V8.5 z/OS cluster creation, the cluster short name becomes the `WLM APPLENV` name for all servers in the cluster.",
        [_ev(WAS_V85_PDF, 165, "cluster short name is the WLM APPLENV name")],
        ver="WAS V8.5")
    add("product_version", "What new OSGi security and EJB integration capabilities are highlighted in WAS V8.5 Section 26.1?",
        "WAS V8.5 OSGi applications can contain Enterprise JavaBeans (EJBs) for direct invocation and specify user role security in a blueprint configuration file.",
        [_ev(WAS_V85_PDF, 950, "A blueprint configuration file can specify a user role for security access")],
        ver="WAS V8.5")
    add("product_version", "For legacy module reference resolution on WAS V8, which EJB and Web specification levels qualify for automatic target resolution?",
        "EJB 2 or earlier and Web 2.3 or earlier modules can use `Allow EJB reference targets to resolve automatically` during V8 deployment.",
        [_ev(WAS_V8_PDF, 845, "EJB 2 or earlier or Web 2.3 or earlier module")],
        ver="WAS V8")

    # --- 6. unanswerable (16) ---
    unanswerable_prompts = [
        "What Kubernetes Helm chart annotation configures horizontal pod autoscaling for WebSphere Liberty on Red Hat OpenShift 4.16?",
        "Which NVIDIA CUDA toolkit version does DataPower XI50 require to accelerate XSLT transformations on H100 GPUs?",
        "What SQL syntax configures Qdrant HNSW vector index `ef_construct` parameters inside DB2 UDB Version 7?",
        "What is the exact hourly USD pricing for IBM watsonx.ai Granite 13B inference endpoints in WAS V8.5?",
        "Which `wsadmin` Jython command enables HTTP/3 QUIC transport over UDP port 443 in WebSphere Application Server V8.0?",
        "How do you configure Python 3.12 free-threaded `PYTHON_GIL=0` mode inside an OSGi V4.2 Equinox bundle on WAS V8.5?",
        "What AWS Graviton4 ARM64 compiler flags are required in Installation Manager `imcl` for DataPower firmware 3.8.1?",
        "Which Apache Kafka Streams `commit.interval.ms` setting replaces Service Integration Bus foreign links in WAS V8?",
        "What PostgreSQL 17 `shared_buffers` percentage is recommended inside the DataPower XB60 active/active load balancer?",
        "Which Terraform provider version provisions DataPower standby groups automatically on Google Cloud Run?",
        "How does WebSphere Application Server V8.5 AutoLink resolve GraphQL federation subgraphs in Node.js 22?",
        "What TLS 1.3 post-quantum Kyber cipher suite ID is listed in DataPower Table 3-2 `pubcert:` settings?",
        "Which Prometheus PromQL alert rule monitors `TPCDDATABP` buffer pools via Kubernetes ServiceMonitor?",
        "How many tokens per second does Command A Plus achieve on an IBM z/OS WLM `APPLENV` enclave?",
        "What systemd unit flag in Ubuntu 24.04 automatically restarts `DefaultCoreGroup` without RACF profiles?",
        "Which OpenTelemetry Collector YAML exporter ships DB2 UDB lock wait events directly to hosted Langfuse?",
    ]
    for q in unanswerable_prompts:
        add(
            "unanswerable",
            q,
            "INSUFFICIENT_EVIDENCE: None of the five local IBM Redbooks PDFs contain information about this topic.",
            [],
            unans=True,
        )

    assert len(items) == 100, f"Expected 100 questions, got {len(items)}"
    return items


def build_redbooks_suite(
    output_path: Path = Path("configs/benchmarks/redbooks_eval.v1.json"),
    *,
    repo_root: Path | None = None,
) -> RedbooksSuiteManifest:
    """Verify every source anchor against the 5 local Redbooks PDFs and freeze split JSON."""
    root = (repo_root or Path.cwd()).resolve()
    raw_items = _raw_question_bank()

    # Load all 5 Redbooks normalized page text once to validate every anchor programmatically.
    page_cache: dict[tuple[str, int], str] = {}
    for pdf_name in (DP_PDF, DB2_PDF, WAS_CON_PDF, WAS_V8_PDF, WAS_V85_PDF):
        pdf_path = root / pdf_name
        if not pdf_path.is_file():
            raise FileNotFoundError(f"Redbooks PDF missing: {pdf_path}")
        with pymupdf.open(pdf_path) as doc:
            for p_idx in range(doc.page_count):
                page_cache[(pdf_name, p_idx + 1)] = " ".join(
                    doc[p_idx].get_text("text", sort=True).split()
                ).lower()

    # Deterministic stratified allocation matching dev=40, validation=30, held_out=30.
    split_quotas: dict[str, list[EvalSplit]] = {
        "factual_retrieval": ["dev"] * 8 + ["validation"] * 6 + ["held_out"] * 6,
        "table_lookup": ["dev"] * 6 + ["validation"] * 5 + ["held_out"] * 5,
        "multi_step_procedure": ["dev"] * 6 + ["validation"] * 5 + ["held_out"] * 5,
        "cross_section_reasoning": ["dev"] * 6 + ["validation"] * 5 + ["held_out"] * 5,
        "product_version": ["dev"] * 7 + ["validation"] * 5 + ["held_out"] * 4,
        "unanswerable": ["dev"] * 7 + ["validation"] * 4 + ["held_out"] * 5,
    }

    rng = random.Random(42)
    by_cat: dict[str, list[dict[str, Any]]] = {}
    for it in raw_items:
        by_cat.setdefault(it["category"], []).append(it)

    built_items: list[RedbookEvalItem] = []
    q_num = 1
    for cat, cat_items in by_cat.items():
        splits = list(split_quotas[cat])
        assert len(splits) == len(cat_items), f"Quota mismatch for {cat}"
        rng.shuffle(splits)
        for raw_item, assigned_split in zip(cat_items, splits, strict=True):
            ev_items: list[RedbookEvidenceItem] = raw_item["source_evidence"]
            if not raw_item["is_unanswerable"]:
                assert ev_items, f"Answerable question missing evidence: {raw_item['question']}"
                for ev in ev_items:
                    page_txt = page_cache.get((ev.doc_id, ev.page))
                    if page_txt is None:
                        raise ValueError(f"Invalid page {ev.doc_id}:{ev.page}")
                    anchor_norm = " ".join(ev.verbatim_anchor.split()).lower()
                    if anchor_norm not in page_txt:
                        raise ValueError(
                            f"Anchor verification failed for {ev.doc_id}#page={ev.page}: "
                            f"{ev.verbatim_anchor!r}"
                        )
            built_items.append(
                RedbookEvalItem(
                    question_id=f"RB_Q{q_num:03d}",
                    split=assigned_split,
                    category=cat,  # type: ignore[arg-type]
                    question=raw_item["question"],
                    reference_answer=raw_item["reference_answer"],
                    is_unanswerable=raw_item["is_unanswerable"],
                    product_version_tag=raw_item["product_version_tag"],
                    review_status="pending_human_review",
                    source_evidence=ev_items,
                )
            )
            q_num += 1

    counts_by_split: dict[str, int] = {}
    counts_by_category: dict[str, int] = {}
    for it in built_items:
        counts_by_split[it.split] = counts_by_split.get(it.split, 0) + 1
        counts_by_category[it.category] = counts_by_category.get(it.category, 0) + 1

    body_for_hash = {
        "suite_id": "redbooks_eval_v1",
        "dataset_id": "ibm_redbooks_pdfs",
        "dataset_version": "v1.1",
        "knowledge_corpus_id": "ibm_redbooks_pdfs",
        "split_seed": 42,
        "held_out_locked": True,
        "excluded_from_knowledge_index": True,
        "total_questions": len(built_items),
        "counts_by_split": counts_by_split,
        "counts_by_category": counts_by_category,
        "questions": [item.model_dump() for item in built_items],
    }
    suite_sha = hashlib.sha256(
        json.dumps(body_for_hash, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    manifest = RedbooksSuiteManifest(**body_for_hash, suite_sha256=suite_sha)

    out_abs = output_path if output_path.is_absolute() else (root / output_path)
    out_abs.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_abs.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest.model_dump(), indent=2) + "\n", encoding="utf-8")
    tmp.replace(out_abs)
    return manifest


def verify_redbooks_suite(
    suite_path: Path = Path("configs/benchmarks/redbooks_eval.v1.json"),
    *,
    repo_root: Path | None = None,
    verify_pdf_anchors: bool = True,
) -> RedbooksSuiteManifest:
    """Read-only verification of Redbooks suite schema, splits, SHA-256, and PDF anchors."""
    root = (repo_root or Path.cwd()).resolve()
    p = suite_path if suite_path.is_absolute() else (root / suite_path)
    raw = json.loads(p.read_text(encoding="utf-8"))
    manifest = RedbooksSuiteManifest.model_validate(raw)

    body = manifest.model_dump(exclude={"suite_sha256"})
    expected_sha = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    if manifest.suite_sha256 != expected_sha:
        raise ValueError(
            f"Redbooks suite SHA-256 mismatch: {manifest.suite_sha256} != {expected_sha}"
        )
    if not manifest.held_out_locked or not manifest.excluded_from_knowledge_index:
        raise ValueError("Redbooks suite must keep held_out_locked and excluded_from_knowledge_index.")
    if manifest.total_questions != len(manifest.questions):
        raise ValueError("total_questions mismatch.")

    q_norms = {"dev": set(), "validation": set(), "held_out": set()}
    for item in manifest.questions:
        norm_q = " ".join(item.question.lower().split())
        q_norms[item.split].add(norm_q)
    if (
        (q_norms["dev"] & q_norms["validation"])
        or (q_norms["dev"] & q_norms["held_out"])
        or (q_norms["validation"] & q_norms["held_out"])
    ):
        raise ValueError("Cross-split question text leakage detected in Redbooks suite.")

    if verify_pdf_anchors:
        needed_pdfs = {ev.doc_id for it in manifest.questions for ev in it.source_evidence}
        open_docs = {name: pymupdf.open(root / name) for name in needed_pdfs}
        try:
            for item in manifest.questions:
                for ev in item.source_evidence:
                    doc = open_docs[ev.doc_id]
                    if ev.page < 1 or ev.page > doc.page_count:
                        raise ValueError(f"Page {ev.page} out of range for {ev.doc_id}")
                    page_txt = " ".join(doc[ev.page - 1].get_text("text", sort=True).split()).lower()
                    anchor = " ".join(ev.verbatim_anchor.split()).lower()
                    if anchor not in page_txt:
                        raise ValueError(
                            f"Verbatim anchor not found in {ev.doc_id}#page={ev.page}: {ev.verbatim_anchor!r}"
                        )
        finally:
            for doc in open_docs.values():
                doc.close()

    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build or verify 100-question Redbooks suite.")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("configs/benchmarks/redbooks_eval.v1.json"),
    )
    args = parser.parse_args(argv)
    if args.verify:
        m = verify_redbooks_suite(args.output)
        print(json.dumps({"status": "verified", "total": m.total_questions, "splits": m.counts_by_split, "categories": m.counts_by_category, "sha256": m.suite_sha256}, indent=2))
        return 0
    m = build_redbooks_suite(args.output)
    print(json.dumps({"status": "built", "output": str(args.output), "total": m.total_questions, "splits": m.counts_by_split, "categories": m.counts_by_category, "sha256": m.suite_sha256}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
