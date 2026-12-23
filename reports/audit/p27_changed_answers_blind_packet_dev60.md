# Phase 27 Blinded Changed-Answer Review Packet (`dev60`)

> **Instructions:** Each pair compares two anonymized system responses generated on the **exact same packed source excerpts** (included verbatim below). Benchmark answerability labels and gate decisions are hidden. Mark which response is better (`A` | `B` | `tie_good` | `tie_bad`), and flag any unsupported claim, overgeneralization, or version/error-code mismatch in `A` or `B`.

## P27_01

**Question:** CQWEB  can\'t retrieve repository dropdown list options in RedHat Linux, how to deal with it ?

I setup a cq demo env in redhat linux with oracle database, CQ 7.1.2, LRKS 8.1.3,  Linux CQ client can login CQ as the following picture 1, but CQWEB login page can't retrieve the repository dropdown list options as the following picture 2.  I used cqreg to register CQ database:

cqreg add_dbset -v ORACLE -s 192.168.0.84 -d ESBDB -u cqadmin -p cqadmin -dbset CQ_DEMO_ORACLE -co LOB_TYPE=CLOB -force

What's matter for this happen? 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_02

**Question:** How to start PC DMgr as a Windows service?

 hi all. I just installed BPM 8.5.0.1 Process Center on a Windows 2008 R2 cloud server. The default BPM85 typical installation installs ProcessCenter Quickstart web page for starting the Dmgr and NodeMgr servers using the installation admin user . However, logout stops the services started by and attached to the admin user. I need to have this ProcessCenter (and Deployment Env Process SErvers) BPM85 DMgr / Node/ WASND started as a managed Windows managed service. I didn't see a Service Definition page to select run as Windows service. Can I possibly run BPMConfig -start dmgrprofile as a Windows service or is a profile update to my dmgr (hope not) needed to do this? 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
You can create a Windows service for the BPM/WebSphere Deployment Manager (dmgr) using the **WASService** utility, not by registering `BPMConfig -start` as a service.

- In WebSphere Application Server v8 and later, the utility is shipped as **`WASServiceHelper.bat`** in the `bin` directory, and it is a front end for `WASService.exe` [S1].
- The documented way to add a dmgr as a Windows service is with a command like this:

```
WASService -add "Deployment Manager" -serverName "dmgr" -profilePath "C:\Program Files\IBM\WebSphere\AppServer\profiles\Dmgr01" -wasHome "C:\Program Files\IBM\WebSphere\AppServer" -logRoot "C:\Program Files\IBM\WebSphere\AppServer\profiles\Dmgr01\logs\dmgr" -logFile "C:\Program Files\IBM\WebSphere\AppServer\profiles\Dmgr01\logs\dmgr\WS_startdmgr.log" -startType automatic -restart true -stopArgs "-username <admin_user> -password <admin_password>" -encodeParams
```

This is based on the documented `WASService` syntax for the dmgr [S1][S2][S3][S4].

- Use `-startType automatic` if you want the service to start when the machine boots [S4].
- Use `-restart true` to automatically restart the service if it fails [S3].
- Include `-stopArgs` with the cell administrator credentials so the service can stop the dmgr gracefully [S1][S2].
- If you did not see a “Windows service definition” page during profile creation, you can still create the service later with `WASService` [S5].

`BPMConfig -start` is a command-line utility that starts the dmgr, node agent, and cluster members [S6], but the provided sources do not document using `BPMConfig -start` as a Windows service. The supported method for making the dmgr a managed Windows service is `WASService`.

<details><summary>Exact Packed Source Excerpts (SHA-256: `5d535f8011d9119b…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg21397335.txt, CAUSE)
Title: IBM Using WASServiceCmd to create Windows services for WebSphere Application Servers - United States

Text:
wasservice; was service; wasservice command; websphere windows service; wasservice cmd; versiongap TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 WASServiceCmd.exe is a front end for WASService.exe, which is shipped with WebSphere Application Server. WASService.exe is required in its default directory for adding, updating, and removing WebSphere Services in Windows.

Notice: In WebSphere Application Server v8 and later, this utility is shipped with the product under the name of WASServiceHelper.bat in the bin directory.
Reference:
Using the WASServiceHelper utility to create Windows services for application servers
https://www.ibm.com/support/knowledgecenter/en/SSAW57_8.5.5/com.ibm.websphere.nd.doc/ae/tins_wasservicecmd.html [https://www.ibm.com/support/knowledgecenter/en/SSAW57_8.5.5/com.ibm.websphere.nd.doc/ae/tins_wasservicecmd.html]

See DeveloperWorks article for detailed information: (Link at the bottom of this document) 

SYMPTOM
Creating and removing a WebSphere service in Windows is confusing and error prone.


CAUSE
This application takes several parameters which can be confusing to the user along with several long path strings leaving opportunities to setup incorrectly.

ENVIRONMENT
Windows

RESOLVING THE PROBLEM



 1. Place the WASServiceCmd.exe utility in the following directory:
    
    install_root\bin 
    
 2. Launch the command from the command line. 
    
    
 3. The WASServiceCmd utility prompts you to select specific options and settings from a list and then calls the WASService.exe command passing all selected parameters. This greatly reduces the time it takes to create a Windows service for WebSphere Application Server and reduces the opportunity for user errors.


[/support/docview.wss?uid=swg21397335&amp;aid=1] Flash demonstration [http://public.dhe.ibm.com/software/websphere/appserv/support/tutorials/wasservicecmd.swf] 

Note: This also creates an entry in the WASServiceCmd.log in the current directory which contains the actual WASService.exe command used to create the service. 

Example of a log entry: 

[Fri Aug 14 12:22:01 -0500 2009] WASService.exe -add "Deployment Mgr01" -serverName "dmgr" 
-profilePath "C:\Program Files\IBM\WebSphere\AppServer\profiles\Dmgr01"
-logRoot "C:\Program Files\IBM\WebSphere\AppServer\profiles\Dmgr01\logs\dmgr"
-logFile "C:\Program Files\IBM\WebSphere\AppServer\profiles\Dmgr01\logs\dmgr\WS_startdmgr.log" -encodeParams -stopArgs "-username vanno -password ****** " 
-startType manual 
-restart false WASServicecmd.zip [/support/docview.wss?uid=swg21397335&aid=3] [/support/docview.wss?uid=swg21397335&aid=2] 

Notice: Some browsers are having trouble downloading this file and getting docview.wss instead. Download this file, then rename the file with a ".zip" extension (for example, docview.zip or WASServiceCmd.zip). You can now access the utility. 
See DeveloperWorks article for more information: 
The Support Authority: Take the confusion (and errors) out of creating Windows services for WebSphere Application Server [http://www.ibm.com/developerworks/websphere/techjournal/1005_supauth/1005_supauth.html] 


See TroubleShooting: WebSphere Application Server (Windows Services) problems for V6.0, V6.1 and V7.0 [http://www.ibm.com/support/docview.wss?uid=swg21232884] if you are still having a problem with Windows services.

---

[S2] (swg21267202.txt, ANSWER)
Title: IBM Configuring the Sametime Gateway to run as a Windows Service - United States

logs\DM_startServer.log" -logRoot "C:\IBM\WebSphere\AppServer\profiles\RTCGW_Profile\logs\dmgr" -restart true -startType automatic 

3) Update the Deployment Manager 

WASService -add "Deployment Manager" -servername "dmgr" -profilePath "C:\IBM\WebSphere\AppServer\profiles\RTCGW_Profile" -logRoot "C:\IBM\WebSphere\AppServer\profiles\logs\dmgr" -stopArgs "-username stgwadmin -password sametime" -encodeParams 

4). Create the service for the Primary Node 

WASService -add "Primary Node" -servername "nodeagent" -profilePath "C:\IBM\WebSphere\AppServer\profiles\RTCGW_Profile1" -wasHome "C:\IBM\WebSphere\AppServer" -logFile "C:\IBM\WebSphere\AppServer\profiles\RTCGW_Profile1\logs\nodeagent\PN_startServer.log" -logRoot "C:\IBM\WebSphere\AppServer\profiles\logs\nodeagent" -restart true -startType automatic 

5).Update the Primary Node 

WASService -add "Primary Node" -servername "nodeagent" -profilePath "C:\IBM\WebSphere\AppServer\profiles\RTCGW_Profile1" -logRoot "C:\IBM\WebSphere\AppServer\profiles\logs\nodeagent" -stopArgs "-username stgwadmin -password sametime" -encodeParams 

6). Create the service for the RTCGWServer 

WASService -add "RTCGWServer" -servername "RTCGWServer" -profilePath "C:\IBM\WebSphere\AppServer\profiles\RTCGW_Profile1" -wasHome "C:\IBM\WebSphere\AppServer" -logFile "C:\IBM\WebSphere\AppServer\profiles\RTCGW_Profile1\logs\RTCGWServer\RTCGW_

---

[S3] (swg21314060.txt, ANSWER)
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

[S4] (swg21232521.txt, ANSWER)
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

[S5] (swg1PK56676.txt, Overview)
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

---

[S6] (swg1JR53670.txt, Overview)
Title: IBM JR53670: BPM 8.5.0 KNOWLEDGE CENTER DOCUMENTATION IS INCORRECT REGARDING BPMCONFIG -STOP BEHAVIOR - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  on BPM v8.5.0, the BPMConfig -stop will stop the entire DE,
   including dmgr, node agent and all cluster JVMs.
   
   on BPM v8.5.5, the BPMConfig -stop will only stop the cluster
   JVMs. It does not stop dmgr, node agent.
   
   The above behavior is consistent with the redbooks:
   http://www.redbooks.ibm.com/abstracts/SG248175.html?Open [http://www.redbooks.ibm.com/abstracts/SG248175.html?Open]
   
   page 180/362.
   
   But when I check the BPM KC 8.5.0, it said that the BPMConfig
   -stop cannot stop the Cluster JVM, which is obviously wrong
   statement:
   
   http://www-01.ibm.com/support/knowledgecenter/SSFTN5_8.5.0/com.i
   bm.wbpm.ref.doc/topics/rbpmconfig.html?cp=SSFTN5_8.5.0 [http://www-01.ibm.com/support/knowledgecenter/SSFTN5_8.5.0/com.ibm.wbpm.ref.doc/topics/rbpmconfig.html?cp=SSFTN5_8.5.0]
   
   ++++ Begin of BPMAdv 8.5.0 KC +++
   -stop [-profile PROFILE_NAME -de DE_name -username user_name
   -password password] or properties_file
       Stops the deployment environment using the specified
   deployment manager profile. The command must be run on the
   deployment manager machine, but it does not need to be run on
   any remote nodes. You can run the command with a properties
   file or you can specify the profile, deployment environment
   name, user name and password. If you choose to run the command
   with a properties file, you can use the properties file that
   you used when you created your deployment environment using the
   BPMConfig command. The user name and password that are used can
   be the cell administrator or the deployment environment manager
   administrator user name and password.
   
   Important: The stop option does not stop the deployment manager
   and the node agents. If necessary, you must stop them manually.
   +++ End of BPMAdv 8.5.0 KC +++
   
   The sentence "Important: The stop option does not stop the
   deployment manager and the node agents. If necessary, you must
   stop them manually."
   
   said wrong. I just checked, the 8.5.0 BPMConfig -stop will also
   stop the dmgr and node agent.
   
   
   For BPMConfig -start, I also noticed the difference v850x: the
   BPMConfig -start will start the dmgr first, then node agent,
   then perform a cluster start. The status for cluster members
   needs some time to finish, async process
   
   v855: the BPMConfig -start will directly start the cluster
   members, also async process
   
   
    
   
   

LOCAL FIX
 *  none available
   
   
    
   
   

PROBLEM SUMMARY
 *  In "BPMConfig command-line utility"
   (http://www.ibm.com/support/knowledgecenter/SSFTN5_8.5.0/com.ibm
   .wbpm.ref.doc/topics/rbpmconfig.html?cp=SSFTN5_8.5.0),
   "Important: The stop option does not stop the deployment manager
    and the node agents. If necessary, you must stop them manually"
    is incorrect. The statement should be deleted.
   
   
    
   
   

PROBLEM CONCLUSION
 *  The content will be updated the next time the documentation is
   refreshed.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR53670
   
   
 * REPORTED COMPONENT NAME
   BPM STANDARD
   
   
 * REPORTED COMPONENT ID
   5725C9500
   
   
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
   2015-06-22
   
   
 * CLOSED DATE
   2015-08-31
   
   
 * LAST MODIFIED DATE
   2015-08-31
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION

APPLICABLE COMPONENT LEVELS
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_03

**Question:** How can I investigate hangs in MQ or in applications?

Are there any tools to help get to the bottom of hangs? 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
To investigate hangs in MQ or in applications, you can use the following tools and techniques:

- **MQSTACK tool (i5/OS)**: When the MQ support team needs to see activity during a hang or loop, they may ask you to run the MQSTACK tool. It extracts MQ job information and thread-level stacks for active MQ jobs [S1].

- **CICS system dump / Fault Analyzer**: For hangs involving the CICS-MQ Adapter, you can mine a CICS system dump for tasks hung in MQ calls, using CICS and MQ dump formatters and Fault Analyzer [S2].

- **JVM thread dumps and native stacks**: For application hangs, take successive thread dumps (e.g., `kill -3` on the JVM process) and analyze each thread. Use `lsof` to identify which client machine/socket a database process is talking to [S3]. You can also generate a core file with `gdb` or `kill -11`, then run `jextract`; take native stack snapshots with `stackit.sh` and network activity with `netstat` [S4]. The IBM Thread and Monitor Dump Analyzer for Java Technology is useful for identifying deadlocks, contention, bottlenecks, and summarizing thread states [S4].

- **WMB/IIB stack dumps**: In hang situations, collect 4–5 stack dumps of the threads running in the DataFlowEngine with a gap of about 10 seconds each, using `procstack` (AIX) or `pstack` (Linux, Solaris) [S5].

- **MQ MustGather for hangs and high CPU**: For MQ performance or hang problems, collect the same information you would for a hang or high CPU usage problem, using the MQ MustGather for Hangs and High CPU Usage guides [S6].

- **AMQ6150 semaphore FDC analysis**: If you see `AMQ6150: WebSphere MQ semaphore is busy` FDC files, check whether matching request/release FDC pairs exist. If they match, it is likely a performance problem; if the release FDC is never generated, it indicates a hang, and you should follow the MQ MustGather steps for hangs and high CPU usage [S7].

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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_04

**Question:** Why are replies going to the DLQ with reason 2189 MQRC_CLUSTER_RESOLUTION_ERROR

I have changed my cluster receiver to match the IP address used and now I am seeing replies in my DLQ with 2189 MQRC_CLUSTER_RESOLUTION_ERROR. The reply queue is on a different cluster which this qmgr is a member of. The reply message uses replytoqmgr and queue name. The qmgr should see the replytoqmgr in the cluster and get the message over to the queue, but instead goes to dead letter queue. This queue manager is a repository to one cluster and a member of another. 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The excerpts describe MQRC 2189 (MQRC_CLUSTER_RESOLUTION_ERROR) in two specific scenarios:
- [S1]: A partial repository queue manager is manually defined as a full repository, causing repository updates to be sent to the wrong queue manager.
- [S5]: After a `REFRESH CLUSTER` with indoubt batches and log-space problems, the cluster cache no longer knows about the destination queues, so `MQOPEN` calls fail with 2189.

However, none of the provided excerpts address your specific change to the cluster receiver IP address, nor the resulting routing of reply messages to the DLQ when the reply-to queue manager is in a different cluster. The missing information is a technote or APAR that specifically covers cluster receiver IP changes and 2189 resolution errors for reply-to queue managers.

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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_05

**Question:** BPM v8012 is compatible with oracle 12c or 11.2.0.4?

Does anyone know if BPM v8012 is compatible with Oracle 12c or 11.2.0.4? 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts reference IBM BPM V8.5.0 (not v8012) and other IBM products, but none address BPM v8012 compatibility with Oracle 12c or 11.2.0.4. [S1] discusses Oracle 12c support for BPM V8.5.0 document store, but that is a different version and does not cover v8012.

<details><summary>Exact Packed Source Excerpts (SHA-256: `ef7462d39265d00f…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg1JR55793.txt, Overview)
Title: IBM JR55793: ORACLE 12C NOT SUPPORTED FOR IBM BPM DOCUMENT STORE - United States

Text:
 SUBSCRIBE TO THIS APAR
By subscribing, you receive periodic emails alerting you to the status of the APAR, along with a link to the fix after it becomes available. You can track this item individually or track all items by product.

Notify me when this APAR changes.

Notify me when an APAR for this component changes.



 DIRECT LINKS TO FIXES
bpm.8570.cf2016.06.delta.repository.2of2 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=bpm.8570.cf2016.06.delta.repository.2of2&source=SAR]
bpm.8570.cf2016.06.delta.repository.1of2 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=bpm.8570.cf2016.06.delta.repository.1of2&source=SAR]
8.5.0.2-WS-BPM-IFJR55793 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=8.5.0.2-WS-BPM-IFJR55793&source=SAR]


APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Although you want to use Oracle 12c as the database with IBM
   Business Process Manager (BPM) V8.5.0, you see Oracle 12c is not
   being supported according to the Detailed System Requirements
   (http://www.ibm.com/software/reports/compatibility/clarity-repor
   ts/report/html/softwareReqsForProduct?deliverableId=133309938856
   5).
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  The IBM BPM document store component within IBM BPM does not
   support Oracle 12c.
   
   
    
   
   

PROBLEM CONCLUSION
 *  A fix is available for IBM BPM V8.5.0.2 that updates the version
   of the IBM BPM document store to a version that supports Oracle
   12c.
   
   On Fix Central (http://www.ibm.com/support/fixcentral), search
   for JR55793:
   
   1. Select IBM Business Process Manager with your edition from
     the product selector, the installed version to the fix pack
     level, and your platform, and then click Continue.
   
   2. Select APAR or SPR, enter JR55793, and click Continue.
   
   When you download fix packages, ensure that you also download
   the readme file for each fix. Review each readme file for
   additional installation instructions and information about the
   fix.
   
   
    
   
   

TEMPORARY FIX
 *  Not applicable
   
   
    
   
   

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR55793
   
   
 * REPORTED COMPONENT NAME
   BPM STANDARD
   
   
 * REPORTED COMPONENT ID
   5725C9500
   
   
 * REPORTED RELEASE
   850
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2016-04-21
   
   
 * CLOSED DATE
   2016-05-12
   
   
 * LAST MODIFIED DATE
   2016-05-12
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   BPM STANDARD
   
   
 * FIXED COMPONENT ID
   5725C9500
   
   

APPLICABLE COMPONENT LEVELS
 * R850 PSY
   UP

---

[S2] (swg21688128.txt, Overview)
Title: IBM企业内容管理8.4.X或8.5在AIX操作系统上，对可以全文检索的项类型做创建、更新和重新检索操作时，使用Oracle 11.2.0.4版本比使用Oracle 11.2.0.3版本性能差。 - United States

Text:
Oracle 11.2.0.4; slow performance; IBM Content Manager TECHNOTE (TROUBLESHOOTING)

本文档仅适用于以下语言版本：
 简体中文 

问题（摘要）
 IBM企业内容管理8.4.X或8.5在AIX操作系统上，对可以全文检索的项类型做创建、更新和重新检索操作时，使用Oracle 11.2.0.4版本比使用Oracle 11.2.0.3版本性能差。 

症状
在AIX操作系统上，当您升级到Oracle 11.2.0.4版本后，您会发现对可以全文检索的项类型做创建、更新和重新检索操作时会比之前缓慢。


原因
这个问题已经被Oracle的技术支持团队接受，对应的Oracle缺陷号码是19055653。

解决问题
联络Oracle的技术支持团队获取相应的补丁。

相关信息
 An US English translation is available [http://www.ibm.com/support/docview.wss?uid=swg21678720]

---

[S3] (swg21694468.txt, ANSWER)
Title: IBM Is Oracle 12c Supported with TWS? - United States

Text:
Oracle; 12c TECHNOTE (FAQ)

QUESTION
 What versions of Tivoli Workload Scheduler (TWS) are supported with Oracle 12c? 

ANSWER
Oracle 12c is supported with IBM Workload Scheduler (IWS) v9.1, v9.2, and v9.3. 

NOTE: You can check the compatibility of TWS with various components by using the Software Product Compatibility Reports (SPCR) website: 
http://www.ibm.com/software/reports/compatibility/clarity/index.html [http://www.ibm.com/software/reports/compatibility/clarity/index.html]

 

PRODUCT ALIAS/SYNONYM
 Maestro
TWS
IWS
TWA

---

[S4] (swg21975394.txt, ANSWER)
Title: IBM Data Manager Compatibility  with Oracle 12c - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 Does Data Manager support Oracle 12c as data source? 

ANSWER
Data Manager effectively gets its data source conformance from Cognos Business Intelligence running in Compatible Query Mode and Oracle 12c client is supported from 10.2.1 FP1 onwards.

---

[S5] (swg21970264.txt, CAUSE)
Title: IBM Oracle Database Server 12c is supported with IBM FileNet Image Services - United States

Text:
Oracle 12c; oracle database server; oracle database; oracle client; database server TECHNOTE (FAQ)

QUESTION
 Is Oracle 12c supported with FileNet Image Services? 

CAUSE
Image Services, a 32-bit application, now supports Oracle Database 12c (12.1.0.2 and 12.2.0) on Windows (32-bit and 64-bit), AIX (64-bit), Solaris (64-bit), and HP-UX Itanium. The support for HP-UX PA-RISC (64-bit) is only available on Image Services 4.1.2. Image Services 4.2.0 does no longer support HP-UX PA-RISC.

The supported editions are Oracle Client, Enterprise, and Standard on version 12.1.0.2, 12.2.0, and its patch sets. 

Oracle does not support 32-bit Oracle Database server on Windows x64. For Image Services support of a local Oracle database on Windows 64-bit server, refer to Technote # 1397958 [http://www-01.ibm.com/support/docview.wss?uid=swg21397958] for the specific procedure. 

For Oracle database remote to the Image Services server, Oracle Client 32-bit (NOT the Instant Client) is required to be installed on the Image Services server. 

The main difference between this Oracle release and the previous ones are that the 32-bit library $ORACLE_HOME/lib32 is not released with the database server on all UNIX platforms. Therefore, if Oracle database is collocated with Image Services server, the Image Services requires an Oracle Instant Client Package - Basic 32-bit to be installed in the $ORACLE_HOME/lib32 directory. The 64-bit Oracle Instant Client is not supported. Oracle Instant Client is released as a separate package downloadable from the Oracle website. 

In the past, Image Services always required installing the same version of the Oracle Instance Client that matches the installed Oracle Database version. However, when configuring with the Oracle 12c Database it is recommended to use the Oracle 11.2.0.x Instant Client instead. This is primarily because Image Services would fail to load a specific shared library that links to the Oracle 12c Instant Client package. Applying Oracle 11.2.0.x Instant Client package has been validated as a workaround. 


ANSWER
On all UNIX platforms if Oracle database is collocated with Image Services server, Oracle Instant Client Package - Basic 32-bit is required:


 *  Download Oracle Instant Client for the specific platform (32-bit). Image Services requires Instant Client Package - Basic.
   After Instant Client Package - Basic (32-bit) for Version 11.2.0.x is downloaded, login as the Oracle user or the user who installed Oracle 11gR2 software. Unzip the package into $ORACLE_HOME/lib32 directory, where $ORACLE_HOME is the path Oracle 11gR2 software installed.
   For Solaris and HP-UX platforms, make a soft link to $ORACLE_HOME/lib32/libclntsh.so.11.1 
 * cd $ORACLE_HOME/lib32 
   ln -s libclntsh.so.11.1 libclntsh.so 
   

It is important to run fn_setup_rdb -f (for fresh installations) or fn_setup_rdb -u (for upgrades) after the Oracle database is setup/upgraded. 

It is also important to update .profile or .cshrc to reflect the new ORACLE_HOME for Image Services users on UNIX platforms.

---

[S6] (swg1IV89139.txt, Overview)
Title: IBM IV89139: ISAM 9.0.1.0 DOES SUPPORT ORACLE 12C (12.1.0.1.X) FOR EXTERNAL RUNTIME AND CONFIGURATION DATABASES - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  The IBM Clarity Tool for IBM Security Access Manager for
   Advanced Access Control (ISAM AAC) specifies that only Oracle
   Database 11g Enterprise Edition R2 (11.2.0.1.X) is supported in
   the matrix.
   
   ISAM for Mobile 8.0.1.X also lists Oracle Database 12c Release
   1 (12.1.0.1.X) is supported for external Runtime and
   Configuration Databases
   
   Development has confirmed that Oracle Database 12c Release 1
   (12.1.0.1.X) is also supported at 9.0.0.X and 9.0.1.X as an
   available database for the External Runtime and Configuration
   Database
   
   
    
   
   

LOCAL FIX
 *  Refer to this APAR as documentation.
   
   
    
   
   

PROBLEM SUMMARY
 *  Oracle 12c (12.1.0.1.1) Support for ISAM 9.0.1.0 AAC
   
   
    
   
   

PROBLEM CONCLUSION
 *  The following IBM TechNote has been published to correct and
   rectify the issue reported in by this APAR -
   
   http://www.ibm.com/support/docview.wss?uid=swg21991402 [http://www.ibm.com/support/docview.wss?uid=swg21991402]
   
   This TechNote will be reviewed for the next release of ISAM
   and will be integrated into the official documentation if
   needed.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV89139
   
   
 * REPORTED COMPONENT NAME
   ISAM MOBILE APP
   
   
 * REPORTED COMPONENT ID
   5725L52SW
   
   
 * REPORTED RELEASE
   901
   
   
 * STATUS
   CLOSED DOC
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2016-09-14
   
   
 * CLOSED DATE
   2016-09-29
   
   
 * LAST MODIFIED DATE
   2016-09-29
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION

APPLICABLE COMPONENT LEVELS

---

[S7] (swg21688665.txt, ANSWER)
Title: IBM Support for Oracle 12c in IBM Content Manager Enterprise Edition Version 8.5 Fix Pack 2 or later - United States

Oracle Doc ID 1584995.1 for more information. 


2) Installing and configuring Content Manager Enterprise Edition 8.5 with 12c  *  For Content Manager Enterprise Edition Version 8.5 FP2 only: Set the system variable IBM_CM_ALLOW_ORACLE_12C=TRUE Run the Content Manager Enterprise Edition 8.5 GA installer -- do not choose the option to configure Content Manager at this time Run the Content Manager Enterprise Edition 8.5 FP2 (or higher) installer -- after installation completes, choose the option to configure CM 


Upgrading to IBM Content Manager Enterprise Edition Version 8.5 Fix Pack 2 or later with Oracle 12c If you are still using Oracle 11gR2 and you upgraded to Content Manager Enterprise Edition Version 8.5 FP2 or later, you can upgrade to Oracle 12c and reconfigure your Version 8.5 FP2 or later system to use the new Oracle database. 

Requirement: Your Content Manager Enterprise Edition system must be at version 8.5 FP2 or later, and it must be working properly. Your Oracle version must be at Oracle Version 11gR2. 


Important information about the Oracle 12c and Oracle patches required: 


 * Oracle 12.1.0.1  * For Linux x86_64, Solaris, or AIX: Patches 18169693, 19920266, 20051833. 
    * Windows: Oracle windows bundle patch 12.1.0.1.19 (patch 20912366).
   
   
 * Oracle 12.1.0.2  * For Linux x86_64 or AIX: Patches 19920266, 20051833. 
    * For Solaris: 12.1.0.2.180116 BP (patch 27010930). 
    * Windows: Oracle windows bundle patch 12.1.0.2.180228 (patch 27281452).
   
   


Complete the following steps to configure your Content Manager Enterprise Edition system to work correctly with Oracle 12c: 1. Validate that Content Manager Enterprise Edition Version 8.5 FP2 or later still works on Oracle 11gR2, and back up this configuration. 

2. Stop all library server and resource manager processes. 

3. Ensure that the listener and all of the connections to the Content Manager Enterprise Edition servers are stopped but that your Oracle instance is started. Quiesce all user activity or stop all user sessions on the Content Manager Enterprise Edition library server database,

---

[S8] (swg21991198.txt, CAUSE)
Title: IBM Is Altas version 6.0.3 certified with Oracle database version 12C ? - United States

Text:
atlas; oracle; support TECHNOTE (FAQ)

QUESTION
 We are currently running Atlas 6.0.3 against an Oracle database 11g. We will be moving the database to a different environment, but wanted to know if Atlas was Certified and / or will it run on a Oracle 12.x

database engine / schema? 

CAUSE
Oracle database version 12C is now available.

ANSWER
Atlas version 6.0.3 does not support Oracle database 12C . But Atlas version 6.0.3.3 supports Oracle 12C. If you plan to upgrade to database to 12C , you will need to upgrade Atlas to version 6.0.3.3.
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_06

**Question:** BPM AppTarget startup hangs during startup



During startup of the apptarget, JVM hangs with the following messages

[9/8/14 14:11:01:709 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W - The system has been waiting for the group replication lock to be released for the last 10 minutes. [9/8/14 14:11:32:810 CDT] 00000022 ThreadMonitor W WSVR0605W: Thread "server.startup : 0" (0000001f) has been active for 654582 milliseconds and may be hung. There is/are 1 thread(s) in total in the server that may be hung. at java.lang.Thread.sleep(Native Method) at java.lang.Thread.sleep(Thread.java:896) at com.lombardisoftware.server.core.GroupCore.getAllGroups(GroupCore.java:545) at com.lombardisoftware.server.ejb.security.SecurityCore.listAllGroups(SecurityCore.java:566) at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method) at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:60) at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:37) at java.lang.reflect.Method.invoke(Method.java:611) ... [9/8/14 14:21:02:662 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W - The system has been waiting for the group replication lock to be released for the last 20 minutes. [9/8/14 14:31:03:193 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W -The system has been waiting for the group replication lock to be released for the last 30 minutes. [9/8/14 14:41:03:749 CDT] 0000001f wle W com.lombardisoftware.server.core.GroupCore getAllGroups() CWLND0004W -The system has been waiting for the group replication lock to be released for the last 40 minutes.

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
The hang in `GroupCore.getAllGroups()` during startup is consistent with a concurrency issue described in [S3], where group synchronization starts before required EJB resources are available, causing a lock that blocks the server startup thread. The stack trace in [S1] shows the same `GroupCore.getAllGroups()` method hanging in the `server.startup` thread, and [S3] specifically references an `AppTarget` cluster context in a similar failure.

**Local workaround:** After the application server has started, stop and restart the IBM BPM Teamworks application from the administrative console [S3].

**Permanent fix:** Apply APAR JR55293, available in IBM BPM V8.5.6.0 Cumulative Fix 2, which changes the initialization sequence to run group synchronization only when all resources are available [S3].

Note: The exact `CWLND0004W` message in your log is not present in the provided excerpts, but the underlying symptom (startup thread blocked in `GroupCore.getAllGroups`) matches the scenario described in [S3]. If the lock is not released after the expected timeout, the issue may be more severe than the concurrency problem described there, but based on the available evidence, [S3] is the most relevant reference.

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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_07

**Question:** Non-admin users cannot access webDAV filestore. What is the likely reason?

A non-admin user trying to access the webDAV filestore is unable to do so and they see the below exception in the portal logs:
Caused by: com.ibm.icm.da.DBAccessException: User id can not be null at com.ibm.icm.da.portable.connection.Logon.logon(Logon.java:159) at com.ibm.icm.da.portable.connection.ConnectionManager.logon(ConnectionManager.java:45) 

**Response A:**
The likely reason is a **mismatched RDN in VMM and Portal PUMA configuration** [S1].  

When security is configured, the property `store.puma_default.user.fbadefault.filter` is not explicitly set in `WP PumaStoreService`. By default it uses `uid`, but for some LDAP types (such as Microsoft Active Directory) the user RDN is `cn`. This mismatch causes the user ID to be resolved as `null` during the ICM logon, producing the `DBAccessException: User id can not be null` error [S1].  

To resolve this, set `store.puma_default.user.fbadefault.filter` to the correct user RDN (for example, `cn`) in `WP PumaStoreService` through the WebSphere Integrated Solutions Console [S1].

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_08

**Question:** How to define shared libraries for ODM ruleApps on WAS traditional?

What is the proper way to define a shared lib for RuleApps without giving up the isolated mode of the XU resource adapter? Is it "works as designed" that isolating of the XU prevents the resource adapter from seeing shared lib classes from other classloaders? 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The excerpts cover general WAS shared library configuration ([S1][S3][S4]), class loading issues with Rule Execution Server/XU ([S2][S5]), XU cluster visibility ([S6]), and Apache HTTP Components isolation ([S7]). However, none of them specifically address:
- How to define shared libraries for ODM ruleApps on WAS traditional.
- The proper way to define a shared lib for RuleApps while preserving the isolated mode of the XU resource adapter.
- Whether isolating the XU resource adapter prevents it from seeing shared library classes from other classloaders, or whether this is "works as designed."

The provided evidence does not contain the necessary technical details to answer these specific questions.

<details><summary>Exact Packed Source Excerpts (SHA-256: `02df5f49a32c0daa…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg21677153.txt, CAUSE)
Title: IBM Enhanced EAR deployment and the isolated class loader attribute for a shared library - United States

Text:
Enhanced EAR; deployment; shared library; isolatedClassLoader; Use an isolated class loader for this shared library; classpath loading; editor; ibmconfig TECHNOTE (FAQ)

QUESTION
 How to edit the Enhanced EAR deployment extension files in Rational Application Developer (RAD) v8.0.4.x to set the isolated class loader attribute for a shared library in WebSphere Application Server (WAS) V7 or higher.

CAUSE
This shared library setting was introduced with WAS v7.0 as described in this WAS v7 Knowledge Center (KC) item: Shared library settings [http://www-01.ibm.com/support/knowledgecenter/?lang=en#!/SSEQTP_7.0.0/com.ibm.websphere.soafep.multiplatform.doc/info/ae/ae/ucws_rsharedlib_inst.html?cp=SSEQTP_7.0.0], describing:


...Use an isolated class loader for this shared library...
... isolatedClassLoader={"true"|"false"} ..


It is possible to set this in the WAS Admin Console when creating a shared library for WAS v7.x/v8.x. 

 * 
 * 
   Shared Libraries > {your shared lib Name}
   //==
   ...
   --------------
   Class Loading
   [x ] Use an isolated class loader for this shared library
   //===
   


As shown in this screenshot: 

[/support/docview.wss?uid=swg21677153&aid=1] [/support/docview.wss?uid=swg21677153&aid=1] 

How can this be done for an Enhanced EAR deployment in the RAD 8.0.4.x?

ANSWER
The Admin Console Shared Libraries: Class Loading setting
[ ] Use an isolated class loader for this shared library
has never been part of the Enhanced EAR editor deployment Shared Library settings in RAD v8.0.x and earlier. The editor uses/sets the following files for a shared library in the EAR folder<workspace>\TestEAR\META-INF\ibmconfig\ :


..\cells\defaultCell\applications\defaultApp\deployments\defaultApp\deployment.xml
and 
..\cells\defaultCell\nodes\defaultNode\servers\defaultServer\libraries.xml


The support for the isolated classloader for shared library setting was added in RAD 8.5.1 to the WAS "Deployment" editor:


//== {Add|Edit} Library Entry
...
..
--- Classpath Loading ---------------------------------
[ ] Use an isolated classloader for this shared library
-------------------------------------------------------
//==


 

As shown in this screenshot: 

[/support/docview.wss?uid=swg21677153&aid=2] [/support/docview.wss?uid=swg21677153&aid=2]



RAD 8.5.1+ versions have a checkbox to enable isolated shared library. If you select the checkbox, the <libraries:Library...> attribute 
isolatedClassLoader={"true"|"false"}
is added to the libraries.xml file. When the EAR is subsequently published to WAS v7.x/8.x using default publish settings, the WAS Admin console will show the "Use an isolated class loader for this shared library" checkbox set:

Shared Libraries > {your shared lib Name}
//==
...
--------------
Class Loading
[x ] Use an isolated class loader for this shared library

//===



In RAD 8.0.4.x

---

[S2] (swg21663395.txt, CAUSE)
Title: IBM LinkageError on a product class when rules are executed or tested - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When I execute or test rules on Rule Execution Server, I get a VerifyError, ClassNotFoundException or NoClassDefFoundError, pointing at an ODM Rule Execution Server class. 

SYMPTOM
For example, I get the following error when I execute a DVS test:

The version of the application which has generated the ruleset archive /prodra1387398245412_8e4f8b7e_7933_4a17_bd7e_a13543042794/1.0/prodrs1387398245412_8e4f8b7e_7933_4a17_bd7e_a13543042794/1.0 is 8.0.
IlrExcel2003S E Throwable caught while invoking test ruleset factory
java.lang.VerifyError:
ilog/rules/archive/IlrRulesetArchiveBuilderBase.generate()Lilog/rules/archive/IlrRulesetArchive;
at ilog.rules.dvs.rbtesting.rules.IlrTestRulesetFactory.createTestRulesetArchive(IlrTestRulesetFactory.java:449)


CAUSE
The presence of the Rule Execution Server libraries in the system or server class path, or in the shared lib folder might explain the issue.

RESOLVING THE PROBLEM
Verify the following points: 


 * All Rule Execution Server modules are deployed as indicated in the documentation: the class loading policy should be parent last for all EAR files (see the links further below). 
 * All client applications are packaged as indicated in the documentation (see the links further below). 
 * No Rule Execution Server libraries are present in the system or server class path.


For example, the following client library JAR files for Rule Execution Server rule sessions must be packaged only inside the client EAR files and not be present anywhere else in the class path: 

 * jrules-res-session-java.jar for POJO, 
 * jrules-res-session-ejb3-<app server>.jar for EJB3. 
 * jrules-res-mdb-<app server>.jar for MDB.


For DVS tests and hosted transparent decision services (HTDS), all you need to do is deploy the SSP application and the HTDS EAR. 

 

The execution of the rules requested by all those Rule Execution Server clients is then handled by the Rule Execution Server XU resource adapter. You do not need anything else in the server class path.

RELATED INFORMATION
#Configuring Rule Execution Server on WAS [http://pic.dhe.ibm.com/infocenter/dmanager/v8r5m1/topic/com.ibm.odm.distrib.config.was/config_ds_res_was8/con_res_was.html]
Creating a client for Rule Execution Server [http://pic.dhe.ibm.com/infocenter/dmanager/v8r5m1/topic/com.ibm.odm.dserver.rules.res.developing/topics/tpc_res_client_intro.html]


 


Cross reference information Segment Product Component Platform Version Edition Business Integration WebSphere ILOG JRules Modules:Execution Server (BRES / RES) Platform Independent 7.1, 7.0

---

[S3] (swg21700711.txt, ANSWER)
Title: IBM How to create an Enhanced EAR shared library - United States

ae/ucws_rsharedlib_inst.html] : 


"..
-Classpath
Specifies a list of paths that the product searches for classes and resources of the shared library. If a path in the list is a file, the product searches the contents of that Java archive (JAR) or compressed .zip file. If a path in the list is a directory, then the product searches the 
contents of JAR and compressed files in that directory. For performance reasons, the product searches the directory itself only if the directory contains subdirectories or files other than JAR or compressed files.
..
- Native library path
Specifies the class path for locating platform-specific library files for shared library support; for example, .dll, .so, or *SRVPGM objects.
If you specify a value for Native library path, the native libraries are not located by application or shared library class loaders unless the 
following conditions exist: ....
.."


An Example of WAS deployment descriptors for some shared library(s): 

{workspace}\TestEAR\META-INF\ibmconfig\cells\defaultCell\nodes\defaultNode\servers\defaultServer\ libraries.xml 



//-- libraries.xml
<?xml version="1.0" encoding="UTF-8"?>
<xmi:XMI xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI [http://www.omg.org/XMI]" 
xmlns:libraries="http://www.ibm.com/websphere/appserver/schemas/5.0/libraries.xmi">

<libraries:Library xmi:id="Library_1426110634506" name="log4j-1.2.14.jar" description="My log4j-1.2.14.jar" 
isolatedClassLoader="false">
<classPath>C:\IBM-D\OpenSource-Jars\log4j\log4j-1.2.14.jar</classPath>
</libraries:Library>

<libraries:Library xmi:id="Library_1426112734000" name="spring-webmvc-3.2.4" description

---

[S4] (swg21303233.txt, CAUSE)
Title: IBM Using WebSphere Application Server Shared Libraries in Rational Application Developer - United States

Text:
RAD; v6; v7; WAS.websphere; shared library; shared libraries; admin console; server; enhanced ear; classloader; class loader; class loading; ADMA017EE; WSVR0501E; PK49029; substitution variables; application scope; variables; shared; library; 1303233; shared lib; RAD7; RAD75; RAD80; v75.v80; v8; grey; gray; greyed ot; grayed out TECHNOTE (FAQ)

QUESTION
 Why does specifying a Shared Library on an EAR in a WebSphere Application Server (WAS) v6.x administration (admin) console not work in Rational Application Developer (RAD) v9.x, v8.x, v7.x, or v6.x?

CAUSE
The specified shared library is not loaded when run in the EAR on WebSphere Application Server (WAS) v6.x in Rational Application Developer version 9.x, 8.x, v7.x or v6.x

ANSWER
Note: This technote applies to all Rational Application Developer versions and WebSphere Application Server versions involving use of Shared Libraries. The discussion in this case refers to Rational Application Developer v7 and WebSphere Application Server v6.0 as per the originally reported user scenario.


 Background on Server Publish Settings:

The WebSphere Application Server v6.1 server settings in the Rational Application Developer v7 in the server overview editor (such as double click or right-click > open on the server in the Servers view) defaults to the setting: 

> Publishing
* Run server with resources within the workspace
, and its associated
[x] Minimize application files copied to the server

while the WebSphere Application Server v6.0 setting has the option 'Minimize application files copied to the server' disabled.

This is the default setting which uses the Rational Application Developer WebSphere Application Server server tooling loose configuration capability combined with WebSphere Application Server v6.x server WebSphere Rapid Deploy capability. This will be referred to as the loose configuration scenario.

In the loose configuration scenario, the server runs the EAR application located directly from the various output folders from the projects in the workspace. Think of the server as keeping handles/pointers for your EAR (and its modules) to their location in the workspace. It also uses a combination of Eclipse/WTP and WebSphere Application Server related metadata information. It does not actually install the EAR and its modules physically to the server as for a stand-alone WebSphere Application Server V6.x server as would be done with the option:
* Run server with resources on Server

Notes:
1. The WebSphere Application Serve v7+ admin console will not even show an [OK] button when attempting to associate an Shared Library to an EAR if proper settings are not used in Server Tools
Whenever an EAR is in the workspace ,as in when using publishing option in RAD: 
"Run Server with resources from the workspace"
, there will always be some settings in the WAS admin console related to the EARs that will be greyed/grayed out and you cannot configure. This occurs because the EAR in not physically installed on the server profile, and results in certain limitation when using the admin console. It is necessary to use the option 
"Run server with resources on the server" 
to enable these classloading options. Otherwise using "Run Server with resources from the workspace" is recommended for optimal publishing of EAR(s) and making code changes.

2. To better understand loose configuration/loose

---

[S5] (swg21400705.txt, ANSWER)
Title: IBM Third party jar conflicts with Rule Execution Server - United States

Text:
conflict; jar; version; libraries; API; NoSuchMethodError; NoClassDefFound; LinkageError TECHNOTE (FAQ)

QUESTION
 Why do I get third-party JAR conflicts with my Web applications after I have set up Rule Execution Server? 

ANSWER
In certain Java EE server environments, you might get one of the following errors: 

 * NoSuchMethodError 
 * NoClassDefFound 
 * LinkageError
   


These errors sometimes occur in relation with third-party library classes such as: 
 * log4j classes 
 * commons-logging classes 
 * asm classes 
 * Xerces driver classes 
 * One of the other third-party JAR files deployed in jrules-bres-xu-<appserver>.rar/jrules-res-xu-<appserver>.rar (XU rar)



Such messages usually indicate a class loading problem with concurrent instances of same JAR files, particularly in application servers that maintain multiple active Web applications. 

By default, the standard JRules Rule Execution Server installation procedure deploys the Execution Unit (XU) RAR file to the system-level class path of the application server. On some systems, the Web application class loader goes to the system-level class path instead of going to its own archive. Problems can occur if the system-level class path has versions of the JAR files that are different from the versions it expects. 

To eliminate these errors, you can use two approaches (possibly in combination) to modify the way in which classes are loaded: 
 * Change your application class loading policy. Most application servers that choose to refer to the system class path first can be configured to look at the system class path at the end of the process. For instance, in WebSphere, you can change the application class loader policy from PARENT_FIRST to PARENT_LAST ("Classes loaded with local class loader first (parent last)"). For more information, see the documentation of your application server for class loading policies. 
 * Repackage the XU RAR archive with your .ear file. Basically, you can include the resource adapter archive directly with your application. Rule Execution Server is scoped exclusively to one application. For more information, see the JRules documentation:  * In JRules 5, see "Application-Scoped Use Case" section in chapter "Assembling and Packaging a J2EE BRE Server Application" of the "BRE Server" manual. 
    * In JRules 6, see the following section of ILOG JRules User Guide: "Packaging an Application-Scoped Rule Execution Server" in chapter "Executing Rules > Tasks > Assembling and Packaging a Rule Execution Server Application". 
    * In JRules/WODM 7, see the documentation at WebSphere ILOG JRules BRMS V7.1 > Installing > Installing Rule Execution Server as a scoped Java EE application [http://pic.dhe.ibm.com/infocenter/brjrules/v7r1/topic/com.ibm.websphere.ilog.jrules.doc/Content/Business_Rules/Documentation/_pubskel/JRules/ps_JRules_Global287.html] or Decision Server Rules V7.5 > Configuring Decision Server > Configuring Rule Execution Server > Configuring Rule Execution Server as a scoped Java EE application [http://pic.dhe.ibm.com/infocenter/dmanager/v7r5/topic/com.ibm.dserver.configuring/Content/Business_Rules/_pubskel/Infocenter_Primary/ps_DS_Configuring318.html]. 
    * In ODM 8, see the documentation at Decision Server V8.0 > Decision Server Rules > Configuring Decision Server Rules > Configuring Rule Execution Server > Configuring Rule Execution Server in scoped mode [http://pic.dhe.ibm.com/infocenter/dmanager/v8r0/topic/com.ibm.wodm.dserver.rules.config/config_ds_res/tsk_res_config_scoped.html].
   
   



Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Operational Decision Manager Platform Independent 8.5, 8.0, 7.5 
HISTORICAL NUMBER
 jrules/FAQ/258

---

[S6] (swg21443030.txt, CAUSE)
Title: IBM Restrict Execution Unit (XU) visibility to cluster members on a WebSphere Application Server node - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 How can the Rule Execution Server (RES) XU usually installed on node level be available only to a specific server in a cluster? 

CAUSE
In WebSphere Application Server, a resource adapter (RAR file) can be installed only at the node level, which makes its J2C connection factories available to all servers on the node. When clustering RES, it may be preferable to have the XU visible only to the servers that belong to a particular cluster and not all servers on the node.

ANSWER
 

 1. Install the XU RAR on each node of the XU cluster by following step 1-4 in the installation documentation under section Deploying the XU RAR on WebSphere Vx.x .
    Note: Do NOT create connection factory for the XU at the node level. 
 2. Choose the scope as cluster and Make a copy of the XU by clicking on "New" ( instead of "Install RAR") in the Resource Adapter main page in the Websphere Application Server console. The "Archive path" for this new resource adapter should point to a file such as ${CONNECTOR_INSTALL_ROOT}/jrules-res-xu-WAS7.rar 
 3. Create connection factory on the XU copy by following the installation steps (5-7) in the documentation. 
 4. Restart the WebSphere Application Server.


Now the connection factory required by the XU to connect to the RES datasource is available only on the servers in the cluster.  



Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Operational Decision Manager Platform Independent 7.5 Enterprise

---

[S7] (swg21902432.txt, Overview)
Title: IBM Isolating deployed artifacts from Apache HTTP Components provided by WebSphere Application Server - United States

Text:
 FIX README

ABSTRACT
 Unexpected classloading errors occur when using the Open Source Software framework, Apache HTTP Components. 

CONTENT
The Open Source Software framework, Apache HTTP Components, included with WebSphere Application Server is not intended for direct application use. Class loading errors and unexpected behaviors may occur whenever a Java Platform, Enterprise Edition (Java EE) application also includes and uses Apache HTTP Components. 

A best practice for resolving this problem is to deploy Apache HTTP Components as an isolated shared library and associate the library to all applications and WebModules that depend on it. Another practice is to provide Apache HTTP Components as a dependency jar in the application, and during deployment, configure the delegation mode to Parent_last on each application or WAR classloader which loads Apache HTTP Components. 

 

These practices do not apply to other types of deployable artifacts that may use Apache HTTP Components, and likewise, may suffer the same problems. Such artifacts include standalone resource adapters configured as non-isolated, resource providers configured as non-isolated, custom services, and custom login modules. 

 

To resolve this problem the Application Server now accepts the following system property that enables the Application Server to isolate the packages of Apache HTTP Components included with WebSphere Application Server from all artifacts deployed on the application server.

"-Dcom.ibm.ws.classloader.server.alwaysProtectedPackages=org.apache.http."

The value of the system property -- that is, the package name "org.apache.http." -- must end with '.' or the server will otherwise ignore the value.

How it works: When this property is set the loadClass(clsName) method of the WebSphere Extensions Classloader (ExtClassLoader) does not delegate to its parent, the OSGi gateway, whenever clsName contains prefix "org.apache.http.". The method returns a class only when clsName is visible on the local classpath of the ExtClassLoader. Similarly, the ExtClassLoader resource API does not delegate to the gateway whenever a resource name ends with ".class" and is in a path, that after conversion to a package name, contains the always-protected package name "org.apache.http." as a prefix.

The solution works because the ExtClassLoader is the logical parent of all application and shared library classloaders. Preventing delegation from the ExtClassLoader to the OSGi Gateway effectively prevents any Java EE application or shared library from unexpectedly linking to classes in package "org.apache.http.", nor any subpackages, provided by the Application Server. The same isolation applies to class resources in path "/org/apache/http/" and any subpaths.

The solution works for deployed artifacts that load directly from the ExtClassLoader classpath, such as non-isolated standalone resource adapters, non-isolated resource providers, custom services, and custom authentication modules, because when the property is set, these classes can link to Apache HTTP Components packages visible on the ExtClassloader classpath, only. 

However, the solution may not always work when both applications and other artifacts provide Apache HTTP Components. If an application and, for example, a standalone (non-isolated) resource adapter both provide Apache HTTP Components, then it is possible that both will link to the packages provided by the resource adapter, which are visible on the ExtClassLoader classpath. In such a deployment, extra steps must be taken either to configure the standalone resource adapter as isolated or to apply the aforementioned best practices to the application deployment, such as setting the application classloader delegation mode to Parent_last or associating an isolated shared library to the application. 

How to use it: During development set system properties "-Dws.ext.debug=true" and "-Dcom.ibm.ws.classloader.server.alwaysProtectedPackages=org.apache.http." in the generic JVM arguments field of the Java Virtual Machine configuration for the Application Server. Once you start the Server with these two properties set, open the Server's native_stdout.log. You will see statements like this:

ProtectionMetaData.clinit: system property: com.ibm.ws.classloader.server.alwaysProtectedPackages=org.apache.http.
...
...
ProtectionMetaData.clinit: always-protected packages:
org.slf4j.
org.slf4j.spi.
org.slf4j.impl.
org.slf4j.helpers.
org.apache.http.

If you see package "org.apache.http." in the list of always-protected packages, you have correctly configured the server. There are other packages the server always protects, like org.slf4j. Your applications are protected from these as well. 

If you do not see package "org.apache.http." in the list, you will see a message in the same working area of native_stdout.log that indicates why the system property was ignored. Revise the property value accordingly and restart the server.

Once you are certain the setting is correctly applied, remove system property "-Dws.ext.debug=true" before placing the new server configuration into production.

RELATED INFORMATION
 OSS not intended for direct application use [http://www-01.ibm.com/support/knowledgecenter/SSAW57_8.5.5/com.ibm.websphere.nd.doc/ae/opensourcesoftwareapis.html?lang=en]
Best Practices for Integrating OSS Framework with WAS [http://www-01.ibm.com/support/docview.wss?uid=swg21639407]
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_09

**Question:** BPM installation packages and deployment options

What is the difference between "Advanced" and "AdvancedOnly" options for BPM deployment environment? What is the difference between "BPM Advanced" and "BPM Advanced - Process Server" installation images?

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
Based on the provided excerpts:

**Deployment environment options ("Advanced" vs. "AdvancedOnly"):**  
The excerpts do not contain enough information to fully explain the difference between these two options. They mention an **"Advanced-Only Process Server"** deployment environment type [S2] and an **"IBM BPM Advanced only"** server profile [S6], but they do not define or compare the two options directly. The only specific behavior noted is that the **Advanced-Only Process Server** deployment environment does **not** require running the `bootstrapProcessServerData` utility [S2]. Therefore, there is insufficient evidence to reliably explain the difference between "Advanced" and "AdvancedOnly" deployment environment options.

**Installation images ("BPM Advanced" vs. "BPM Advanced - Process Server"):**  
The **"BPM Advanced - Process Server"** installation image **cannot be used to create a Process Center profile**; if you need a Process Center profile, you must use the **"BPM Advanced"** image [S1][S3][S4][S5]. The two are also listed as separate downloadable images [S6].

<details><summary>Exact Packed Source Excerpts (SHA-256: `7385173e5a75be1d…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg24030603.txt, Overview)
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

[S3] (swg24034309.txt, Overview)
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

[S4] (swg24034308.txt, Overview)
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

[S5] (swg24029620.txt, Overview)
Title: IBM Download IBM Business Process Manager Advanced - Process Server V7.5 for Windows - United States

Text:
PAODownloadDocument; Passport advantage; 7.5.0; Windows DOWNLOADABLE FILES

ABSTRACT
 This document provides the eAssembly part numbers that are required to download IBM Business Process Manager Advanced - Process Server V7.5 files from Passport Advantage. 

DOWNLOAD DESCRIPTION
Note: You cannot create a Process Center profile with this image. If you want to create a Process Center profile, see Download IBM Business Process Manager Advanced V7.5 for Windows platforms [http://www.ibm.com/support/docview.wss?uid=swg24029288]. 

IBM Business Process Manager is a comprehensive and consumable business process management platform that provides visibility and management of business processes. It includes tools and a runtime environment, for process design, execution, monitoring, and optimization. It is specifically designed to enable process owners and business users to engage directly in the improvement of their business processes.

This document provides the eAssembly part numbers required for download of the IBM Business Process Manager Advanced - Process Server V7.5 product from the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm].


More information
See the Latest information and critical fixes for Business Process Manager Advanced [http://www.ibm.com/support/search.wss?q=ibpma75relnotes], Release notes [http://www.ibm.com/support/docview.wss?uid=swg27021575], and IBM Business Process Manager Advanced product package [http://publib.boulder.ibm.com/infocenter/dmndhelp/v7r5mx/topic/com.ibm.wbpm.imuc.ebpm.doc/topics/cins_bpm_pc_ps_package.html]. 


Space requirements
Refer to the Hardware and software requirements [http://www.ibm.com/support/docview.wss?uid=swg27023005] page for this platform for space requirements. 


Downloading and assembling the product 

 1. Ensure that your workstation has sufficient space to store both the files you must download from IBM Passport Advantage and the extracted installation image.
    
    
 2. Navigate to the Passport Advantage website [http://www.ibm.com/software/howtobuy/passportadvantage/pao_customers.htm] and download all of the

---

[S6] (swg27046470.txt, Overview)
Title: IBM Downloading IBM Business Process Manager - United States

Text:
PAODownloadDocument; passport advantage; AIX; Linux; Solaris; Windows PRODUCT DOCUMENTATION

ABSTRACT
 This document provides links to download documents that describe how to download IBM Business Process Manager eAssembly images from the Passport Advantage website. 

CONTENT
IBM Business Process Manager is a comprehensive and consumable business process management platform that provides visibility and management of business processes. It includes tools and a runtime environment for process design, execution, monitoring, and optimization. It is specially designed to enable process owners and business users to engage directly in the improvement of their business processes.


The download documents provide the part numbers and descriptions for the eAssembly images that are required to download IBM Business Process Manager in all available versions from the IBM Passport Advantage website.


TAB NAVIGATION
 * Version 8.6- selected tab,
 * Version 8.5.7
 * Version 8.5.6
 * Version 8.5.5
 * Version 8.5
 * Version 8.0.1
 * Version 8.0
 * Version 7.5.1
 * Version 7.5



 * This release, the product name changed from IBM Business Process Manager to IBM Business Process Manager Server as a result of simplifying the package, combining IBM BPM Advanced and IBM BPM Standard into a single edition. IBM Business Process Manager Server includes all the same server profiles (IBM Process Center, IBM Process Server, IBM BPM Advanced, IBM BPM Advanced only, IBM BPM Standard, and IBM Process Federation Server) as separately deployable components of IBM BPM Server.
 * Download IBM Business Process Manager Version 8.6 [http://www.ibm.com/support/docview.wss?uid=swg24043974]

 * Download IBM Business Process Manager Advanced Version 8.5.7 [http://www.ibm.com/support/docview.wss?uid=swg24040096]
 * Download IBM Business Process Manager Advanced - Process Server Version 8.5.7 [http://www.ibm.com/support/docview.wss?uid=swg24041571]

Download IBM Business Process Manager Advanced Version 8.5.6 for the following operating systems:  * AIX [http://www.ibm.com/support/docview.wss?uid=swg24038622]
 * Linux [http://www.ibm.com/support/docview.wss?uid=swg24038621]
 * Solaris [http://www.
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_10

**Question:** Why Summarization and pruning are failing with SQL Error Code = -4220 on AIX_LPAR table?

Summarization and pruning are failing with SQL Error Code = -4220 on AIX_LPAR table.  What's the fix?


**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided excerpts do not contain enough information to answer this question. They do not mention the `AIX_LPAR` table or any summarization/pruning failure with SQL Error Code = -4220 on that table. [S3] describes SQL Error Code -4220 generically as a JCC `CharConversionException` caused by invalid UTF-8 data in a character column, with fixes such as updating the invalid data or setting `db2.jcc.charsetDecoderEncoder=3`, but it does not link this to `AIX_LPAR` or to summarization/pruning. The other excerpts ([S1], [S2], [S4], [S5]) discuss SQL Error Code -670 and different tables, not -4220.

<details><summary>Exact Packed Source Excerpts (SHA-256: `e7fc5e3b2f0bf5f2…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg1IV71251.txt, Overview)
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

[S2] (swg1IV75908.txt, Overview)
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

[S3] (swg21684365.txt, CAUSE)
Title: IBM SqlException with message "Caught java.io.CharConversionException." and ERRORCODE=-4220 - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When an application uses the IBM Data Server Driver for JDBC and SQLJ (also known as the JCC driver) and is connected to a database with code set UTF-8 (code page 1208), it throws an
SqlException with message including "Caught java.io.CharConversionException" and ERRORCODE=-4220 if the data in a character column that it queries contains a sequence of bytes that is not a valid UTF-8 string. 

SYMPTOM
An exception is thrown similar to this: 

 com.ibm.db2.jcc.am.SqlException: [jcc][t4][1065][12306][XXX.XXX.XXX] Caught java.io.CharConversionException. See attached Throwable for details. ERRORCODE=-4220, SQLSTATE=null
[...]
Caused by: java.nio.charset.MalformedInputException: Input length = XXX
[...]
Caused by: sun.io.MalformedInputException
at sun.io.ByteToCharUTF8.convert(ByteToCharUTF8.java:XXX)
[...]



CAUSE
The JCC driver throws the exception when data in a character column that it queries is not a valid string in the database code page.

The invalid data could have been input to the database in the following ways:


 * By running an SQL statement which writes byte values to the database. For example: INSERT INTO tab1 VALUES (X'C3')

 * By running the IMPORT or LOAD commands for files which contain character data that is not in the code page of the client machine, so the appropriate code page conversion was not done. To make sure that the the appropriate code page conversion is done when running IMPORT or LOAD, specify the code page of the input file by including the "codepage=x" file type modifier (specifying the code page in place of x).

DIAGNOSING THE PROBLEM
You can use the HEX function to find out what are the byte values in a character column. 

For example, to find out the byte values in column COL1 in table TAB1, run: 
SELECT HEX(col1) FROM tab1


RESOLVING THE PROBLEM
Update the invalid data with a valid UTF-8 character string. 


Alternatively, for JCC driver versions that support it you can set the JCC configuration property db2.jcc.charsetDecoderEncoder=3 so that instead of throwing an exception the JCC driver returns the Unicode REPLACEMENT CHARACTER (U+FFFD) in place of a sequence of bytes that is not a valid UTF-8 string. 
The JCC configuration property db2.jcc.charsetDecoderEncoder is supported in versions of the JCC driver that come with DB2 LUW 9.5 Fix Pack 8 and later (APAR IC74896), DB2 LUW 9.7 Fix Pack 5 and later (APAR IC74895), and all DB2 LUW releases from DB2 10.1 onwards.

For example, suppose you have a Java program MyApp.java that executes an SQL query of a database column that contains a sequence of bytes that is not a valid string.
When you run:
java MyApp
it throws an exception. But when you run:
java -Ddb2.jcc.charsetDecoderEncoder=3 MyApp
it returns the string with any invalid sequence of bytes replaced by the Unicode REPLACEMENT CHARACTER. 

The Unicode REPLACEMENT CHARACTER often appears like this 
(a diamond with a question mark inside it) : [/support/docview.wss?uid=swg21684365&amp;aid=1]

RELATED INFORMATION
 APAR IC78495 [https://www-01.ibm.com/support/entdocview.wss?uid=swg1IC74895]
APAR IC74896 [https://www-01.ibm.com/support/entdocview.wss?uid=swg1IC74896]
Making the setting for IBM Data Studio [http://www.ibm.com/support/docview.wss?uid=swg21612346]
Making the setting for IBM Content Collector [http://www-01.ibm.com/support/knowledgecenter/SSAE9L_4.0.0/com.ibm.content.collector.doc_kc/troubleshooting/ts_afu_java_throws_exception.dita]
UDF to identify invalid data in a UTF-8 character colum [http://www.ibm.com/support/docview.wss?uid=swg21608985]
How invalid data can get into a UTF-8 character column [http://www.ibm.com/support/docview.wss?uid=swg21412846]
LOAD command [http://www-01.ibm.com/support/knowledgecenter/SSEPGG_10.5.0/com.ibm.db2.luw.admin.cmd.doc/doc/r0008305.html]
IMPORT command [http://www-01.ibm.com/support/knowledgecenter/SSEPGG_10.5.0/com.ibm.db2.luw.admin.cmd.doc/doc/r0008304.html]
HEX function [http://www-01.ibm.com/support/knowledgecenter/SSEPGG_10.5.0/com.ibm.db2.luw.sql.ref.doc/doc/r0000811.html]

---

[S4] (swg21964406.txt, Overview)
Title: IBM Missing summarized data in the "Unix Memory" and "Disk" DB2 data warehouse tables after the upgrade to 6.30 FP5 - United States

Text:
UNIXMEM; TDW; KSY FLASH (ALERT)

ABSTRACT
 The 6.30 FP5 Summarization and Pruning agent fails to write data into the DB2 data warehouse hourly, daily, weekly, monthly, quarterly and yearly summarized tables of the Unix Memory and Disk groups. This issue applies only to DB2 data warehouse. 

CONTENT
Because of a set of new attributes introduced by the 6.30 FP5 UNIX OS Agent into the "Unix Memory" and "Disk" attribute groups the size of the summarized warehouse tables for these groups has crossed the 4K DB2 tablespace boundary. As a consequence the Summarization and Pruning agent fails in adding the new columns to these tables' definitions . The following kind of error can be found in the Summarization and Pruning RAS1 logs:
== 3720 t=work2 SQL IN ERROR : 
statement name : Unix_Memory_H.Alt1 
SQL : ALTER TABLE "ITMUSER"."Unix_Memory_H" ADD "AVG_MR" DECIMAL (31, 2) template SQL : 
== 3721 t=work2 SQLException occurred. SQL State = 54010 , SQL Error Code = -670 == 3722 t=work2 com.ibm.db2.jcc.am.SqlException: The statement failed because the row size of the resulting table would have exceeded the row size limit. Limit: "4005". Table space: "USERSPACE1".. SQLCODE=-670, SQLSTATE=54010, DRIVER=3.65.110 

Because of this error no new rows can be written into the hourly, daily, weekly, monthly, quarterly and yearly summarized "Unix_Memory" and "Disk" tables. 

Even if raw data warehouse tables are not affected by this issue, it may rapidly lead to a loss of information or to inaccurate historical data depending on the configured pruning frequencies.

This problem is tracked via APAR IV75908 "THE SUMMARIZATION AND PRUNING AGENT FAILS IN SUMMARIZING HISTORICAL DATA FOR THE UNIX OS AGENT "UNIX MEMORY" ATTRIBUTE GROUP" and APAR IV79257 "FAILURE COLLECTING "DISK" SUMMARIZED HISTORICAL DATA INTO DB2 WAREHOUSE"

In order to solve this issue it is necessary to run a set of SQL warehouse upgrade scripts that move the "Unix_Memory" and "Disk" summarized tables into the 8K DB2 tablespace. These scripts are named:

kux_63migr_Memory_H.sql
kux_

---

[S5] (swg1IV79257.txt, Overview)
Title: IBM IV79257: FAILURE COLLECTING "DISK" SUMMARIZED HISTORICAL DATA INTO DB2 WAREHOUSE. - United States

Text:
  FIXES ARE AVAILABLE
IBM Tivoli Monitoring: Unix(R) OS Agent 6.3.0.5-TIV-ITM_UNIX-IF0003 [http://www-01.ibm.com/support/docview.wss?uid=swg24041458]
IBM Tivoli Monitoring 6.3.0 Fix Pack 7 (6.3.0-TIV-ITM-FP0007) [http://www-01.ibm.com/support/docview.wss?uid=swg24041633]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  The Summarization and Pruning agent fails to write historical
   data into DB2 summarized UNIX OS Agent "Disk" tables after an
   upgrade to 6.30 FP5. This occurs because the existing tables
   are defined in the 4K DB2 tablespace and the addition of new
   Disk attributes to the 6.30 FP5 "Disk" attribute group makes
   these tables exceed such limit.
   
   
   Problem:
    The Summarization and Pruning agent fails to write historical
   data into DB2 summarized UNIX OS Agent "Disk" tables after an
   upgrade to 6.30 FP5. This occurs because the existing tables
   are defined in the 4K DB2 tablespace and the addition of new
   Disk attributes to the 6.30 FP5 "Disk" attribute group makes
   these tables exceed such limit.
   
   
   Affected Platforms / Versions:
    This issue may affect the following versions, only if
   historical collection takes place on a DB2 warehouse: 6.30 FP5,
   6.30 FP4 since IF2, 6.30 FP3 since IF3, 6.23 FP3 since IF10
   
   Diagnostics:
    The following error messages shows up in the Summarization and
   Pruning RAS1 log at the default tracing level:
   
     == 11574124 t=work1 SQL IN ERROR :
       statement name     : Disk_H.Alt1
       SQL                : ALTER TABLE "ITMUSER"."Disk_H" ADD
       "Mount_Point_U" VARCHAR (768) template SQL       :
     == 11574125 t=work1 SQLException occured. SQL State = 54010 ,
   SQL Error Code = -670
     == 11574126 t=work1 com.ibm.db2.jcc.am.SqlException: The
   statement failed because the row size of the resulting table
   would have exceeded the row size limit. Limit: "4005". Table
   space: "USERSPACE1".. SQLCODE=-670, SQLSTATE=54010,
   DRIVER=4.19.26
   
   
   Initial Impact:
    Medium, can no longer retrieve data from summarized historical
   Unix Disk tables after an upgrade.
   
   Additional Keywords:
    UNIXDISK,IV65679 [http://www-01.ibm.com/support/docview.wss?uid=swg1IV65679]
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  Failure collecting historical data for the "Disk" attribute
   group after upgrade to 6.30 FP5
   
   
   After the upgrade to 6.30 FP5 the Summarization and Pruning
   Agent starts failing to add new rows to the hourly, daily,
   weekly, monthly, quarterly and yearly summarized tables for the
   "Disk" attribute group in a DB2 Data Warehouse.  This is because
   of new columns added to these tables' definitions that make
   their size cross the DB2 legacy 4Kb limit.
   
   
    
   
   

PROBLEM CONCLUSION
 *  New DB2 sql scripts are provided as part of the UNIX OS Agent
   support files on the Tivoli Enterprise Portal Server to move
   these tables into the 8Kb tablespace.
   
   
   Install Actions:
   There are a set of new SQL scripts named kux_63migr_Disk_*.sql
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
   
   
   | InterimFix | 6.3.0.5-TIV-ITM_UNIX-IF0003*
   | InterimFix | 6.3.0.5-TIV-ITM_UNIX-IF0004*
   | InterimFix | 6.3.0.5-TIV-ITM_UNIX-IF0005*
   | InterimFix | 6.3.0.5-TIV-ITM_UNIX-IF0006*
   | InterimFix | 6.3.0.5-TIV-ITM_UNIX-IF0007*
   
   
   *The files are copied to the portal server when the application
   support is updated via the Application Support Installer (ASI)
   interface.  If the application support is updated via the Self
   Describing Agent (SDA) the files can be obtained from the
   technote referenced above.
   
   
    
   
   

TEMPORARY FIX
 *  Download and run the required DB2 sql scripts
   from the following technote:
   http://www.ibm.com/support/docview.wss?uid=swg21964406 [http://www.ibm.com/support/docview.wss?uid=swg21964406]
   
   
    
   
   

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IV79257
   
   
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
   2015-11-30
   
   
 * CLOSED DATE
   2015-12-22
   
   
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
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_11

**Question:** Does Portal 6.1.x support Oracle 12c?



We are running Portal Server v6.1.0.6 and I need to know what the newest version of Oracle that is supported with the WPS 6.1.0.6?

Specifically, if Oracle 12c is not supported, what version of Oracle 11g is?

**Response A:**
INSUFFICIENT_EVIDENCE: The provided excerpts do not contain a hardware/software requirements or support matrix for WebSphere Portal 6.1.0.6 specifically.  
[S1] covers Portal V6.1.0.5 and V6.1.5.2, listing supported Oracle versions as 10.2.0.4/10.2.0.5, 11.1.0.7, and 11.2.0.1, with no Oracle 12c listed [S1]. [S2] and [S3] mention 6.1.0.6 fix packs but do not provide a support matrix [S2][S3]. [S5] is for Portal V7.0.0.2, not 6.1.0.6 [S5].  
Therefore, I cannot reliably state whether Oracle 12c is supported on Portal 6.1.0.6, or which Oracle 11g version is the newest supported for 6.1.0.6. Missing: an official Portal 6.1.0.6 system requirements/support matrix.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

<details><summary>Exact Packed Source Excerpts (SHA-256: `5908571c6cd4bfb3…`)</summary>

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

[S3] (swg1PM21697.txt, Overview)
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

0.5 and future fix packs All Applicable AIX OS See Note #3 Oracle Database 10g Enterprise Edition Release 2 10.2.0.4 and future fix packs All Applicable AIX OS See Note #3 Oracle Database 10g Standard Edition Release 1 10.1.0.5 and future fix packs All Applicable AIX OS See Note #3 Oracle Database 10g Standard Edition Release 2 10.2.0.4 and future fix packs All Applicable AIX OS See Note #3 Oracle Database 11g Enterprise Edition Release 1 11.1.0.6 and future fix packs All Applicable AIX OS See Note #3 Oracle Database 11g Enterprise Edition Release 1 11.1.0.7 and future fix packs All Applicable AIX OS See Note #3 Oracle Database 11g Enterprise Edition Release 2 11.2.0.2 and future fix packs All Applicable AIX OS See Note #3 Oracle Database 11g Standard Edition Release 1 11.1.0.6 and future fix packs All Applicable AIX OS See Note #3 Oracle Database 11g Standard Edition Release 1 11.1.0.7 and future fix packs All Applicable AIX OS See Note #3 Oracle Database 11g Standard Edition Release 2 11.2.0.2 and future fix packs All Applicable AIX OS See Note #3 Identity Management IBM z/OS.e Security Server 1.6 and future fix packs All Applicable AIX OS IBM z/OS.e Security Server 1.7 and future fix packs All Applicable AIX OS IBM z/OS Security Server 1.6 and future fix packs All Applicable AIX OS IBM z/OS Security Server 1.7 and future fix packs All Applicable AIX OS Lotus Domino 8.0 and future fix packs (overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/support/domino/support.html] All Applicable AIX OS Lotus Domino 8.0.1 and future fix packs (overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/support/domino/support.html] All Applicable AIX OS Lotus Domino 8.0.2 and future fix packs (overview) [http://www.ibm.com/software/lotus/products/domino/] (support) [http://www.ibm.com/software/lotus/

---

[S6] (swg21988891.txt, CAUSE)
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

---

[S7] (swg21991198.txt, CAUSE)
Title: IBM Is Altas version 6.0.3 certified with Oracle database version 12C ? - United States

Text:
atlas; oracle; support TECHNOTE (FAQ)

QUESTION
 We are currently running Atlas 6.0.3 against an Oracle database 11g. We will be moving the database to a different environment, but wanted to know if Atlas was Certified and / or will it run on a Oracle 12.x

database engine / schema? 

CAUSE
Oracle database version 12C is now available.

ANSWER
Atlas version 6.0.3 does not support Oracle database 12C . But Atlas version 6.0.3.3 supports Oracle 12C. If you plan to upgrade to database to 12C , you will need to upgrade Atlas to version 6.0.3.3.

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
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_12

**Question:** Help with Security Bulletin: IIB is affected by WebAdmin Session Timeout vulnerability (CVE-2017-1693)

I need to understand details regarding Security Bulletin: IBM Integration Bus is affected by WebAdmin Session Timeout vulnerability (CVE-2017-1693). Where can I find this information? 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts cover different IBM Integration Bus security bulletins (CVE-2017-1694, CVE-2016-2961, CVE-2016-6080, CVE-2016-9010), but none of them address the specific WebAdmin Session Timeout vulnerability (CVE-2017-1693) you are asking about. No excerpt mentions CVE-2017-1693 or a "WebAdmin Session Timeout" issue.

<details><summary>Exact Packed Source Excerpts (SHA-256: `f54b6a6509e8073a…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg22011695.txt, Overview)
Title: IBM Security Bulletin: IBM Integration Bus is affected by Web UI security vulnerability (CVE-2017-1694) - United States

Text:
 SECURITY BULLETIN

SUMMARY
 IBM Integration Bus has addressed the following vulnerability 

VULNERABILITY DETAILS

CVEID: CVE-2017-1694 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2017-1694]
DESCRIPTION: IBM Integration Bus transmits user credentials in plain in clear text which can be read by an attacker using man in the middle techniques.
CVSS Base Score: 5.9
CVSS Temporal Score: See https://exchange.xforce.ibmcloud.com/vulnerabilities/134165 [https://exchange.xforce.ibmcloud.com/vulnerabilities/134165] for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (CVSS:3.0/AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:N/A:N) 

AFFECTED PRODUCTS AND VERSIONS
IBM Integration Bus V10.0.0.0 - V10.0.0.9 

 IBM Integration Bus V9.0.0.0 - V9.0.0.9

REMEDIATION/FIXES
 

Product VRMF APAR Remediation / Fix IBM Integration Bus V10.0.0.0 to V10.0.0.9 APAR IT21391 The APAR is available in fix pack 10.0.0.10
http://www-01.ibm.com/support/docview.wss?uid=swg24043943 [http://www-01.ibm.com/support/docview.wss?uid=swg24043943] IBM Integration Bus V9.0.0.0 to V9.0.0.9 APAR IT21391 The APAR is available in fix pack 9.0.0.10
http://www-01.ibm.com/support/docview.wss?uid=swg24044363 [http://www-01.ibm.com/support/docview.wss?uid=swg24044363] WORKAROUNDS AND MITIGATIONS
None

GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

IMPORTANT NOTE
 IBM strongly suggests that all System z customers be subscribed to the System z Security Portal to receive the latest critical System z security and integrity service. If you are not subscribed, see the instructions on the System z Security web site [http://www.ibm.com/systems/z/solutions/security_subintegrity.html]. Security and integrity APARs and associated fixes will be posted to this portal. IBM suggests reviewing the CVSS scores and applying all security or integrity fixes as soon as possible to minimize any potential risk. 

REFERENCES
Complete CVSS v3 Guide [http://www.first.org/cvss/user-guide] 
On-line Calculator v3 [http://www.first.org/cvss/calculator/3.0] 

RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] 

CHANGE HISTORY
 15th Dec 2017: Original version published 

*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY. 

RELATED INFORMATION
#

---

[S2] (swg21985017.txt, Overview)
Title: IBM Security Bulletin: Integration server  HTTP listener exposes stack trace in WebSphere Message Broker and IBM Integration Bus - United States

Text:
WMB IIB SECURITY BULLETIN

SUMMARY
 Integration server HTTP listener exposes stack trace in WebSphere Message Broker and IBM Integration Bus 

VULNERABILITY DETAILS
CVEID: CVE-2016-2961 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2016-2961]
DESCRIPTION: IBM Integration Bus uses the Apache Tomcat server for serving HTTP requests for the HTTPInput and SOAPInput nodes. A vulnerability exists where an unauthenticated, remote attacker can send a malformed HTTP POST request to the integration server HTTP listener. The attacker could use the information in the Java stack trace to identify the version of Apache Tomcat in use.
CVSS Base Score: 5.3
CVSS Temporal Score: See https://exchange.xforce.ibmcloud.com/vulnerabilities/113806 [https://exchange.xforce.ibmcloud.com/vulnerabilities/113806] for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (CVSS:3.0/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N) 

AFFECTED PRODUCTS AND VERSIONS
 IBM Integration Bus V10.0, V9.0 

WebSphere Message Broker V8.0

REMEDIATION/FIXES
 

Product VRMF APAR Remediation/Fix IBM Integration Bus V10 IT15188 The APAR is available in fix pack 10.0.0.5 IBM Integration Bus


V9

IT15188 An interim fix is available from IBM Fix Central for all platforms
http://www.ibm.com/support/fixcentral/swg/selectFixes?parent=ibm~WebSphere&product=ibm/WebSphere/Integration+Bus&release=All&platform=All&function=aparId&apars=IT15188 [http://www.ibm.com/support/fixcentral/swg/selectFixes?parent=ibm~WebSphere&product=ibm/WebSphere/Integration+Bus&release=All&platform=All&function=aparId&apars=IT15188]

The APAR is targeted to be available in fix pack 9.0.0.6 WebSphere Message Broker V8 IT15188 An interim fix is available from IBM Fix Central for all platforms
http://www.ibm.com/support/fixcentral/swg/selectFixes?parent=ibm~WebSphere&product=ibm/WebSphere/WebSphere+Message+Broker&release=All&platform=All&function=aparId&apars=IT15188 [http://www.ibm.com/support/fixcentral/swg/selectFixes?parent=ibm~WebSphere&product=ibm/WebSphere/WebSphere+Message+Broker&release=All&platform=All&function=aparId&apars=IT15188]

The APAR is targeted to be available in fix pack 8.0.0.8 
For unsupported versions of the product, IBM recommends upgrading to a fixed, supported version/release/platform of the product. 
The planned maintenance release dates for WebSphere Message Broker and IBM Integration Bus are available at : 
http://www.ibm.com/support/docview.wss?uid=swg27006308 [http://www.ibm.com/support/docview.wss?uid=swg27006308]


GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

IMPORTANT NOTE
 IBM strongly suggests that all System z customers be subscribed to the System z Security Portal to receive the latest critical System z security and integrity service. If you are not subscribed, see the instructions on the System z Security web site [http://www.ibm.com/systems/z/solutions/security_subintegrity.html]. Security and integrity APARs and associated fixes will be posted to this portal. IBM suggests reviewing the CVSS scores and applying all security or integrity fixes as soon as possible to minimize any potential risk. 

REFERENCES
Complete CVSS v3 Guide [http://www.first.org/cvss/user-guide] 
On-line Calculator v3 [http://www.first.org/cvss/calculator/3.0] RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] CHANGE HISTORY
 21-Jun-2016 - Original version Published 

*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY.

RELATED INFORMATION
 A Japanese translation is available [http://www.ibm.com/support/docview.wss?uid=swg21986827]


 



Cross reference information Segment Product Component Platform Version Edition Business Integration WebSphere Message Broker 8.0 
PRODUCT ALIAS/SYNONYM
 WMB IIB

---

[S3] (swg21995004.txt, Overview)
Title: IBM Security Bulletin: The WebAdmin context for WebSphere Message Broker Version 8 allows directory listings (CVE-2016-6080) - United States

Text:
WMB IIB SECURITY BULLETIN

SUMMARY
 The WebAdmin context for WebSphere Message Broker Version 8 allows directory listings. 

VULNERABILITY DETAILS
CVEID: CVE-2016-6080 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2016-6080]
DESCRIPTION: The WebAdmin context for WebSphere Message Broker allows directory listings, which could disclose sensitive information to the attacker.
CVSS Base Score: 5.3
CVSS Temporal Score: See https://exchange.xforce.ibmcloud.com/vulnerabilities/117560 [https://exchange.xforce.ibmcloud.com/vulnerabilities/117560] for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (CVSS:3.0/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N) 

AFFECTED PRODUCTS AND VERSIONS
WebSphere Message Broker V8

REMEDIATION/FIXES
 

Product VRMF APAR Remediation/Fix WebSphere Message Broker V8 IT16698 The APAR is available in Fix Pack 8.0.0.8
https://www-304.ibm.com/support/docview.wss?uid=swg24042925 [https://www-304.ibm.com/support/docview.wss?uid=swg24042925] 

For unsupported versions of the product, IBM recommends upgrading to a fixed, supported version/release/platform of the product. 
The planned maintenance release dates for WebSphere Message Broker and IBM Integration Bus are available at : 
http://www.ibm.com/support/docview.wss?uid=swg27006308 [http://www.ibm.com/support/docview.wss?uid=swg27006308]

WORKAROUNDS AND MITIGATIONS
None

GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

IMPORTANT NOTE
 IBM strongly suggests that all System z customers be subscribed to the System z Security Portal to receive the latest critical System z security and integrity service. If you are not subscribed, see the instructions on the System z Security web site [http://www.ibm.com/systems/z/solutions/security_subintegrity.html]. Security and integrity APARs and associated fixes will be posted to this portal. IBM suggests reviewing the CVSS scores and applying all security or integrity fixes as soon as possible to minimize any potential risk. 

REFERENCES
Complete CVSS v3 Guide [http://www.first.org/cvss/user-guide] 
On-line Calculator v3 [http://www.first.org/cvss/calculator/3.0] 

RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] 

CHANGE HISTORY
 1 Dec 2016 - Original version published 

*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY.

 

PRODUCT ALIAS/SYNONYM
 WMB IIB

---

[S4] (swg21997906.txt, Overview)
Title: IBM Security Bulletin: WebSphere Message Broker / IBM Integration Bus WEBUI does not set X-FRAME-OPTIONS (CVE-2016-9010) - United States

Text:
WMB IIB SECURITY BULLETIN

SUMMARY
 WebSphere Message Broker / IBM Integration Bus WEBUI does not set X-FRAME-OPTIONS 

VULNERABILITY DETAILS
CVEID: CVE-2016-9010 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2016-9010]
DESCRIPTION: IBM WebSphere Message Broker could allow a remote attacker to hijack the clicking action of the victim. By persuading a victim to visit a malicious web site, a remote attacker could exploit this vulnerability to hijack the victim's click actions and possibly launch further attacks against the victim.
CVSS Base Score: 6.1
CVSS Temporal Score: See https://exchange.xforce.ibmcloud.com/vulnerabilities/119398 [https://exchange.xforce.ibmcloud.com/vulnerabilities/119398] for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (CVSS:3.0/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N) 

AFFECTED PRODUCTS AND VERSIONS
 IBM Integration Bus V10 and V9 

WebSphere Message Broker V8

REMEDIATION/FIXES
 

Product VRMF APAR Remediation/Fix IBM Integration Bus V10
IT14670 The fix is available in Fix Pack 10.0.0.7
https://www-304.ibm.com/support/docview.wss?uid=swg24043068 [https://www-304.ibm.com/support/docview.wss?uid=swg24043068] IBM Integration Bus V9
IT14670 The fix is available in Fix Pack 9.0.0.7
http://www-01.ibm.com/support/docview.wss?uid=swg24043227 [http://www-01.ibm.com/support/docview.wss?uid=swg24043227] WebSphere Message Broker
V8
IT14670 The fix is available in Fix Pack 8.0.0.8 
https://www-304.ibm.com/support/docview.wss?uid=swg24042925 [https://www-304.ibm.com/support/docview.wss?uid=swg24042925] 
For unsupported versions of the product, IBM recommends upgrading to a fixed, supported version/release/platform of the product.  

The planned maintenance release dates for WebSphere Message Broker and IBM Integration Bus are available at : 
http://www.ibm.com/support/docview.wss?rs=849&uid=swg27006308 [http://www-01.ibm.com/support/docview.wss?rs=849&uid=swg27006308]

WORKAROUNDS AND MITIGATIONS
None known

GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

IMPORTANT NOTE
 IBM strongly suggests that all System z customers be subscribed to the System z Security Portal to receive the latest critical System z security and integrity service. If you are not subscribed, see the instructions on the System z Security web site [http://www.ibm.com/systems/z/solutions/security_subintegrity.html]. Security and integrity APARs and associated fixes will be posted to this portal. IBM suggests reviewing the CVSS scores and applying all security or integrity fixes as soon as possible to minimize any potential risk. 

REFERENCES
Complete CVSS v3 Guide [http://www.first.org/cvss/user-guide] 
On-line Calculator v3 [http://www.first.org/cvss/calculator/3.0] 

RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] 

ACKNOWLEDGEMENT
None 

CHANGE HISTORY
 10 Feb 2017 - Original version Published


*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY.

 



Cross reference information Segment Product Component Platform Version Edition Business Integration WebSphere Message Broker AIX, HP-UX, Linux, Solaris, Windows 8.0 
PRODUCT ALIAS/SYNONYM
 WMB IIB

---

[S5] (swg22012039.txt, Overview)
Title: IBM 【セキュリティ情報】IBM Integration Bus Web UI セキュリティの脆弱性 (CVE-2017-1694) - United States

Text:
 SECURITY BULLETIN

SUMMARY
 IBM Integration Busは以下の脆弱性に対処しました。(CVE-2017-1694) 

VULNERABILITY DETAILS
最新の情報については、下記URLの文書（英語）をご参照ください。
Security Bulletin: IBM Integration Bus is affected by Web UI security vulnerability (CVE-2017-1694)
http://www-01.ibm.com/support/docview.wss?uid=swg22011695 [http://www-01.ibm.com/support/docview.wss?uid=swg22011695]




CVEID: CVE-2017-1694 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2017-1694]
DESCRIPTION: IBM Integration Busは、ユーザーの資格情報を平文で送信します。中間者攻撃によって攻撃者はこの情報を読み取ることができます。 CVSS Base Score: 5.9
CVSS Temporal Score: See https://exchange.xforce.ibmcloud.com/vulnerabilities/134165 [https://exchange.xforce.ibmcloud.com/vulnerabilities/134165] for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (CVSS:3.0/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H) 

AFFECTED PRODUCTS AND VERSIONS
この脆弱性は、IBM Integration BusおよびWebSphere Message Brokerの下記のバージョン、メンテナンス・レベルにおいて影響を受けます。 

 * IBM Integration Bus V10.0.0.0 - V10.0.0.9 
 * IBM Integration Bus V9.0.0.0 - V9.0.0.9

REMEDIATION/FIXES
次の個別修正(iFix) もしくは、Fix Pack を導入してください。 

製品 VRMF APAR 修正策 IBM Integration Bus V10.0.0.0からV10.0.0.9 IT21391 このAPARの修正は、fix pack 10.0.0.10 に含まれます。http://www-01.ibm.com/support/docview.wss?uid=swg24043943 [http://www-01.ibm.com/support/docview.wss?uid=swg24043943] IBM Integration Bus V9.0.0.0からV9.0.0.9 IT21391 このAPARの修正は、fix pack 9.0.0.10 に含まれます。http://www-01.ibm.com/support/docview.wss?uid=swg24044363 [http://www-01.ibm.com/support/docview.wss?uid=swg24044363] WORKAROUNDS AND MITIGATIONS
回避策はございません。

GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

REFERENCES
Complete CVSS v3 Guide [http://www.first.org/cvss/user-guide] 
On-line Calculator v3 [http://www.first.org/cvss/calculator/3.0] 

RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] 
公開済みのフィックスパックについては、以下のサイトよりご利用いただけます。 
Recommended fixes for IBM Integration Bus and WebSphere Message Broker [http://www-01.ibm.com/support/docview.wss?uid=swg27006041] 

フィックス・パックの公開予定については、以下のサイトよりご確認いただけます。 
IBM Integration Bus and WebSphere Message Broker planned maintenance release dates [http://www-01.ibm.com/support/docview.wss?uid=swg27006308] 
*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY. 

関連情報
 An US English translation is available [http://www.ibm.com/support/docview.wss?uid=swg22011695]
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_13

**Question:** DB2 Non Reclaimable Storage .

We have tablespaces defined under DB2 9.5 that apparently are not able
to reclaim storage back to the OS. 
Is there a conversion available without reloading the tables?

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_14

**Question:** DataPower remote log targets, tracking efficieny

How can I track the efficiency of my log target (remote endpoint)? 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. The excerpts discuss troubleshooting specific log target issues (e.g., NFS log target performance [S1], syslog-ng resource consumption when unreachable [S8], memory accounting in log target status [S3], and archive mode failures [S4]), but none describe a general method, metric, or status field for tracking the efficiency of a remote log target endpoint. Missing: a documented procedure or performance counters for remote log target efficiency.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

<details><summary>Exact Packed Source Excerpts (SHA-256: `d8c7a8fb99164486…`)</summary>

```text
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

[S2] (swg1IC81824.txt, Overview)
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

[S3] (swg1IT24941.txt, Overview)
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

[S4] (swg1IT09552.txt, Overview)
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

[S5] (swg21694992.txt, RESOLVING THE PROBLEM)
Title: IBM Troubleshooting intermittent network errors on DataPower - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Collecting the necessary diagnostic data for network errors can be difficult to do if you do not know when these errors will occur. However, making use of logging targets, logging triggers, and the continuous packet capture feature, you can effectively collect the needed data. 

RESOLVING THE PROBLEM
 

NOTE:
Both logs and pcap will rotate at 15000kb for 3 rotations. Please check the filesystem to ensure that there is plenty of temporary free space (at least 140MB) for the increased logging/packet capture, for example: 

CLI: show filesystem 

Please note that there may be a slight nominal overhead from running debug loglevel/packet capture. 


Steps for collecting the necessary data:

1) Determine Event ID

In order to setup a log trigger, we will need to determine what the event ID is for the error you are looking to troubleshoot. In version 6 or later this event ID is included by default in the logs. 

Example log:
20150119T211549Z [0x80e006ba][network][error] : tid(150016): An error occurred on socket (248). Error details (104: Connection reset by peer). Local(X.X.X.X:PORT) - Remote(Y.Y.Y.Y:PORT)

In this case, the event ID is 0x80e006ba. 

If you are troubleshooting an issue on DataPower prior to version 6, the event ID will not be included in the error logs by default. To determine the event ID you will need to set up a log target. In this log, you will need to set the format to "XML". When reading logs in the XML format, you will be able to identify the event ID.

Example XML format log:
<log-entry serial='5'>
<date>Fri Jan 23 2015</date>
<time utc='1422022831556'>09:20:31</time>
<date-time>2015-01-23T09:20:31</date-time>
<type>network</type>
<class>xmlfirewall</class>
<object>web-mgmt</object>
<level num='7'>debug</level>
<transaction-type>response</transaction-type>
<transaction>13667</transaction>
<client>X.X.X.X</client>
<code>0x80e0039e</code>
<file></file>
<message>url-open: response code 200</message>
</log-entry>

In this case the event ID is 0x80e0039e. 

Once you have the event ID you can proceed to setting up the log target. 


2) Configure log target

You can configure the log target from either the CLI or the WebGUI. Please note that the filename for the packet capture used in the trigger must match the filename used when the packet capture is started in step 3. This log target needs to be in the default domain in order to disable the packet capture. 

a) CLI: 

co 
logging target "pmr-log" 
type file 
format text 
size 15000 
local-file "logtemp:///pmr-log" 
trigger "*Your event id here*" "" on on "no packet-capture-advanced all temporary:///capture.pcap; logging target pmr-log; admin-state disabled; exit; save error-report"
event all debug 
exit 
loglevel debug 
exit 



b) WEBGUI: 

Default Domain -> Log Target -> Add 
Name: pmr-log 
Target Type: File 
Log Format: Text 
Log Size: 15000 
File Name: logtemp:///pmr-log 
Rotations: 3 
Event Subscription Tab -> Add -> Event Category: all / Min Event Priority: debug -> Apply -> Apply 
Event Trigger Tab -> Add -> Message ID: *your event ID*, Only Once: on, Only this trigger: on, CLI command: no packet-capture-advanced all temporary:///capture.pcap; logging target pmr-log; admin-state disabled; exit; save error-report -> Apply -> Apply 
Main Control Panel -> Troubleshooting -> Change loglevel to debug 

3) Start packet capture

You can start the packet capture from either the CLI or the WebGUI. The name given here must match the name used in the event trigger from the previous step. 

NOTE: Packet captures can only be taken from the default domain. 

a) CLI:
packet-capture-advanced all temporary:///capture.pcap -1 15000 9000 

b) WebGUI: 
Troubleshooting -> Packet Capture Section
Interface Type: All Interfaces
Mode: Continuous 
Maximum size: 15000
Maximum Packet Size: 9000
Start Packet Capture 

4) Monitor for intermittent error to occur

Once the log target is setup and the continuous packet capture is started you simply wait for the intermittent error to occur. Once the error occurs, the trigger will fire. This trigger is set up to do the following:


 1.  Stop the packet capture: This prevents the continuous PCAP from continuing to capture which would overwrite the vital data. 
 2.  Disables the log target: This ensures that the debug logs we need will not be overwritten by new logs. 
 3.  Generates an error report: This error report will provide a snapshot of the appliance state at the time of the error. 


5) Download data from the appliance 

You can then download the packet capture files and the error report from the temporary directory. The log files will be in the logtemp directory. 

There will be anywhere from 1 to 3 pcap files and 1 to 3 log files. Please make sure to download all the files. 

You can either download the files from the "File Management" in the WebGUI or by using the COPY command from the CLI. 



Deliverables for the support team to assist with troubleshooting/diagnosis:  * All the packet capture files 
 * All the custom debug log files 
 * The generated error report

---

[S6] (swg21606954.txt, CAUSE)
Title: IBM Logging Identical Event Suppression Tuning Considerations - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 Are there any tuning considerations when using IBM WebSphere DataPower SOA Appliance Log Target Identical Event Suppression? 

CAUSE
The user may want to consider the impact of using Identical Event Suppression in environments with many log targets or many unique log events.

ANSWER
The Identical Event Suppression feature allows for the suppression of identical log events that are generated by the same configuration object over a configurable time period. 

When enabled, the Log Target retains a reference to each processed event for a configurable period of time. 

Until this period expires, the Log Target will not process the same event from the same configuration object.

Since the Log Target retains a reference to each processed event during the configured suppression period, several factors should be considered for tuning to allow for acceptable memory usage for the environment:

a) the number of log targets using this feature may impact how much memory may be needed

b) the number of unique log events generated may impact how much memory may be needed

c) the length of the suppression period may impact how much memory may be needed

For environments generating a very large amount of unique log events, the suppression period should be tuned to a shorter time in order to prevent unnecessary memory usage since a long suppression period will cause the storing of references for a longer time.

For environments using many log targets with this feature, the suppression period should be tuned to a shorter time in order to prevent unnecessary memory usage storing the references for a longer time.

---

[S7] (swg1IT19683.txt, Overview)
Title: IBM IT19683: ENHANCEMENTS AND FIXES FOR EVENT AND TRANSACTIONAL LOGGING. - United States

Text:
  A FIX IS AVAILABLE
Fix packs for DataPower Gateway version 7.5.2 [http://www-01.ibm.com/support/docview.wss?uid=swg24042699]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Several changes and fixes for event and transactional logging
   have been added:
    (1) Added log event to indicate the beginning of new
   transaction policy processing
    (2) Added optional time format for syslog-tcp that includes
   both microsecond precision and time zone
    (3) Added ability to filter WSM transactional data based on
   payload size
    (4) Increased the limit for maximum number of system log
   targets from 500 to 1004
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  (1) Added log event to indicate the beginning of new
   transaction policy processing
    (2) Added optional time format for syslog-tcp that includes
   both microsecond precision and time zone
    (3) Added ability to filter WSM transactional data based on
   payload size
    (4) Increased the limit for maximum number of system log
   targets from 500 to 1004
   
   
    
   
   

PROBLEM CONCLUSION
 *  Multiple event and transactional logging changes and fixes.
   Fixed In:
   7.5.2.4
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IT19683
   
   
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
   2017-03-14
   
   
 * CLOSED DATE
   2017-03-28
   
   
 * LAST MODIFIED DATE
   2017-03-28
   
   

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

[S8] (swg21502873.txt, CAUSE)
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
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_15

**Question:** ncp_poller failed with Out-of-memory in ITNM 3.9 FP4+IF1. What went wrong?.



ncp_poller is failed with out-fo-memory even if we have ITNM 3.9 FP4+IF1 latest FP

2016-04-11T03:02:09: Fatal: F-RIV-002-014: [31869t] CRivError.cc(386) Out-of-memory - This process has run out of memory or exceeded the operating system memory limit for a 32 bit application - You must take action to reduce the amount of data this application is having to process new handler called

How to resolve this issue?.


**Response A:**
The `ncp_poller` out-of-memory failure is a known issue covered by APAR IV43870. The root cause is that the poller buffers poll data in memory when it is unable to store that data to the database — for example, during a database connection problem or when the collection rate exceeds the storage rate. The in-memory buffer grows until memory is exhausted, producing the fatal `Out-of-memory` error [S1].

The fix for this specific problem is included in ITNM 3.9.0 Fix Pack 4 (`3.9.0-TIV-ITNMIP-FP0004`) and later. With that fix, the poller offloads poll data to a flat file when it cannot keep up with writing data to the database [S1]. Since you are on FP4+IF1, this fix should be present. If the OOM still occurs, verify that the fix is actually applied and consider the local fix: maintain the database connection and/or reduce the rate of storing poll data [S1].

Also note that the error message mentions exceeding the operating system memory limit for a 32-bit application. The available memory for ITNM core processes varies by platform: Linux/Solaris 4 GB per process, zLinux 2 GB, AIX 3.25 GB, and Windows 32/64-bit 2 GB [S2]. If the poller is running on a platform with a lower limit, it can exhaust memory even with the FP4 fix.

To diagnose further, collect a memory usage audit of the poller process, statistics on the number of monitors configured, and the relevant configuration and log files, as described in the diagnostic guidance [S3]. Also include the standard MustGather data for ITNM core components, since `ncp_poller` is a core component [S5].

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_16

**Question:** Why is OCR is putting multiple lines on one line?

I am running an APT application, and multiple detail lines are getting put on a single line within my .TXT file.  Is there something I can do about this? 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
Based on the provided evidence, the behavior you are seeing is consistent with the **NormalizeCCO** action in IBM Datacap Taskmaster Capture [S1].

**Why it happens:**  
When text is not cleanly printed in lines (e.g., varying font or vertical offset), NormalizeCCO may be unable to determine where to separate lines and merges all words into a single line [S1].

**What you can do:**  
Add an action **prior to NormalizeCCO** that sets a line-offset threshold parameter [S1]. The first parameter is the percentage of a line that two words must be vertically offset to be considered separate lines. The default is 50. **Lower values are more likely to split words into separate lines; higher values are more likely to merge words into a single line** [S1]. Therefore, to prevent multiple detail lines from being merged, set this parameter to a **lower value** (e.g., 35 as in the example) [S1].

Note: The exact action name is not specified in the provided excerpt, but the parameter behavior is described clearly [S1].

<details><summary>Exact Packed Source Excerpts (SHA-256: `413756d2e7d42236…`)</summary>

```text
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

[S3] (swg1IO22590.txt, Overview)
Title: IBM IO22590: CCO2CCO.RRX: OCR_SR WITH CCO NORMALIZATION ON - CAUSES DASHES IN FP FIELD TO APPEAR BACK TO FRONT OF VALUE IN FASDOC VERIFY (495 - United States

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
 *  cco2cco.rrx: OCR_SR with cco normalization ON - causes Dashes in
   FP field to appear back to front of value in FasDoc Verify
   (49573,L6Q,000)
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:                                              *
   * windows users                                                *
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
   IO22590
   
   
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
   2014-12-15
   
   
 * CLOSED DATE
   2015-05-08
   
   
 * LAST MODIFIED DATE
   2015-05-08
   
   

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

[S7] (swg21267040.txt, ANSWER)
Title: IBM What is the meaning of the parameter "Fidelity" in the ftdport2.ini file? - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 When using the IBM® DB2® Content Manager OnDemand Windows® Client, you might encounter display problems under different text fidelity modes. You might find that only "Draft" mode is acceptable. 

ANSWER
You can try turning off the "Fidelity" option in the ftdport2.ini file by setting it to zero, for example, Fidelity=0. This option is used to help determine what type of fidelity you require. The number is used as an average character length per line. The higher the number, the greater the tolerance for character placement. When you turn off the Fidelity option, the APF Viewer that OnDemand invokes to view AFP documents uses the same API as the API that is called for the Fidelity=Draft mode to determine line length. So if the report is displayed correctly only under "Draft" fidelity mode, you can turn off the "Fidelity" option to get a desired appearance under "Word" and "Line" fidelity modes. However, there is a limitation that "Character" fidelity might not get the same display as "Draft" mode even when you turn off the option.

---

[S8] (swg21623270.txt, CAUSE)
Title: IBM Using Line Count with the OS/390 Indexer is not supported and can cause undesired page breaks when documents are viewed. - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 I am loading line data with carriage controls (CC) into an OnDemand application that I have defined (on the View Information tab) with both a Line Count value of 60 and with CC = Yes. When I view the loaded data from the OnDemand client most of the page breaks are wrong. Some pages have the correct number of lines per page while others have only a few lines on the page. Also, when I set the application to use Large Object (LO) support on the Load Information tab, though I know there should be 100 pages total when I go to page "100" (per the client) I don't see the expected last data. But, if I continue scrolling (to page "130 ") then I see the last lines of data that I expected to be on page 100.

Furthermore I have found that If I blank out the Line Count value in the application, the data will still display incorrectly. It's only after I reload the data with the Line Count value blanked out that the data will display correctly. Why am I getting these results? 

CAUSE
The OS/390 Indexer does not support LINECNT (the line count parameter).

ANSWER
The OS/390 Indexer requires that there be carriage control characters for line print reports that don't use the ANYSTORE exit. The OS/390 indexer ignores the LINECNT, CC and CCTYPE indexing parameters. 


The Line Count value (on the View Information tab) should match the value for LINECNT (from the Index Information tab) . so that indexing and viewing are in sync. 

Therefore, when using the OS/390 Indexer do not specify a value for Line Count . Instead, leave it blank, otherwise it can cause the undesired page breaks that you are seeing.

Note: OnDemand windows client 8.4.1.1 (or earlier) ignored the Line Count value on the View Information tab when the application was set to use LO (Large Object).

Note: Starting with OnDemand server version 8.5, when loading as LO, the value for Line Count is stored with the data in a Large Object Header. Therefore, for any changes to take effect you will need to reload the data. If the reload is done with arsdoc get/arsload, there is the added condition that you need to edit the generic index file generated by arsdoc get and change the LARGE_OBJECT_DOC_LINE_CNT: to -1
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_17

**Question:** Support of RHEL 5.8 and Liberty 8.5.5.11 with JAVA 8.0

We are running RHEL 5.8 and 5.11 with Liberty 8.5.5.11 and want to run JAVA 8.0 . Is it Supported ? 

**Response A:**
No, this combination is **not supported**.

According to the minimum supported operating system levels for IBM WebSphere SDK Java Technology Edition 8.0, the supported Linux distributions are **RedHat Enterprise Linux 6** and **RedHat Enterprise Linux 7** — RHEL 5.x is not listed [S1]. Since your environment is RHEL 5.8/5.11, it falls below the minimum supported OS level for Java 8 with WebSphere Application Server 8.5.5.11 [S1].

While Liberty added support for the Java 8 SDK in fix pack 5 [S1], that does not override the OS minimums. The provided evidence does not indicate any support for RHEL 5 with Java 8 on Liberty 8.5.5.11.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

<details><summary>Exact Packed Source Excerpts (SHA-256: `1c26e0d129116414…`)</summary>

```text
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

[S2] (swg24042961.txt, Overview)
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

[S3] (swg27028175.txt, Overview)
Title: IBM System Requirements for WebSphere Application Server v8.5 - Liberty - United States

Text:
 PRODUCT DOCUMENTATION

ABSTRACT
 The data below lists the supported software and operating system options for IBM WebSphere Application Server (WAS) 8.5 - Liberty. 

This document describes the minimum product levels that need to be installed before opening a problem report with the WebSphere Application Server Support team. Because other products frequently ship fixes, updates and new releases, testing every configuration is not possible. In general, you can install and run with updates to supported products if those updates are forward compatible.

Note: The Liberty profile is only available with the license agreement for the full version of WebSphere Application Server Base, ND, Express or Developer editions.


CONTENT
 

WebSphere Application Server Liberty is a highly composable and dynamic runtime with multiple purposes: 

 * to improve the out-of-the-box experience for developers 
 * to provide an embeddable kernel (an optional features) to other users in IBM 
 * to ease delivery of programming models beyond Java EE in WebSphere 
 * to run WAS components in a much more composable and dynamic way than the traditional WAS (tWAS) runtime.



Along with all of the Operating systems that the full WebSphere Application Server profile supports, WAS Liberty offers support for: 
 * Mac OS X Snow Leopad 10.6 x86-64 
   Mac OS X Lion 10.7 x86-64 
   Mac OS X Mountain Lion 10.8 x86-64 


Additionally, Liberty profile servers are supported running on the Java minimum versions listed here. [http://pic.dhe.ibm.com/infocenter/wasinfo/v8r5/topic/com.ibm.websphere.wlp.nd.doc/ae/rwlp_restrict.html] 

Additional information on the WebSphere Application Server Liberty [https://www.ibm.com/developerworks/mydeveloperworks/blogs/wasdev/entry/home?lang=en] profile. 

<- Back to all WebSphere Application Server detailed system requirements. [http://www-01.ibm.com/support/docview.wss?rs=180&uid=swg27006921]

---

[S4] (swg27048548.txt, Overview)
Title: IBM Latest IBM WebSphere Java SDKs for WebSphere Application Server V8.5 - United States

Text:
 PRODUCT DOCUMENTATION

ABSTRACT
 A list of the latest available IBM WebSphere Java SDKs for IBM WebSphere Application Server V8.5. 


CONTENT



Latest IBM WebSphere Java SDKs

[/support/docview.wss?uid=swg27048548&amp;aid=1] IBM WebSphere Java SDKs for WebSphere Application Server Fix Pack 8.5.5.13 [http://www-01.ibm.com/support/docview.wss?uid=swg24044501]#6109 05 February 2018 [/support/docview.wss?uid=swg27048548&amp;aid=2] IBM WebSphere Java SDKs for WebSphere Application Server Fix Pack 8.5.5.12 [http://www-01.ibm.com/support/docview.wss?uid=swg24043875] 20 July 2017 [/support/docview.wss?uid=swg27048548&amp;aid=3] IBM WebSphere Java SDKs for WebSphere Application Server Fix Pack 8.5.5.11 [http://www.ibm.com/support/docview.wss?uid=swg24043149]#6109 23 December 2016 [/support/docview.wss?uid=swg27048548&amp;aid=4] IBM WebSphere Java SDKs for WebSphere Application Server Fix Pack 8.5.5.10 [http://www.ibm.com/support/docview.wss?uid=swg24042600]#6109 15 August 2016 [/support/docview.wss?uid=swg27048548&amp;aid=5] IBM WebSphere Java SDKs for WebSphere Application Server Fix Pack 8.5.5.9 [http://www.ibm.com/support/docview.wss?uid=swg24041819#SDK]#6109 18 March 2016 




Announcement: 
Support for using Java SE 6 with WebSphere Liberty ends in September 2017. See removal notice [http://www.ibm.com/support/knowledgecenter/SSEQTP_liberty/com.ibm.websphere.wlp.nd.multiplatform.doc/ae/rwlp_remfeat.html]. After the end of support, the Liberty kernel will be recompiled and can no longer run with Java SE 6. If you continue to use Java SE 6 on earlier fix packs after the end of support date, you could expose your environment to security risks. 

Java SE 7 support ends in September 2019. See removal notice [http://www.ibm.com/support/knowledgecenter/SSEQTP_liberty/com.ibm.websphere.wlp.nd.multiplatform.doc/ae/rwlp_remfeat.html]. 

Java SE 8 is the recommended Java SDK because it provides the latest features and security updates. 








Cross reference information Segment Product Component Platform Version Edition Application Servers Runtimes for Java Technology Java SDK

---

[S5] (swg1PI40224.txt, Overview)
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

---

[S6] (swg21978707.txt, ANSWER)
Title: IBM Java 8 roadmap for Tivoli Integrated Portal (TIP) and JazzSM/DASH - United States

Text:
TIPL2; DASHL2; java 8; jazzsm TECHNOTE (FAQ)

QUESTION
 What is the plan for support of Java 8 on the server side of Tivoli Integrated Portal (TIP) and JazzSM Dashboard Application Services Hub (DASH)? 

ANSWER
Our Websphere Support team indicates that support for Java 8 in WAS starts with WAS 8.5.5.9 which is due to be available for download in the middle of March 2016. DASH has no restriction on updating WAS 8.5.5 fix packs, and no concern with the Java update from 7 to 8 when applying the WAS fix pack. 

Support of Java 8 on WAS (or eWAS) 7 is not on the roadmap, so there is no TIP release which will support Java 8.

---

[S7] (swg24044847.txt, Overview)
Title: IBM PI96287,PI98080: Ship Java 8 SR5 FP15 for WebSphere Application Server traditional bundled Java 8 - United States

Text:
 DOWNLOADABLE FILES

ABSTRACT
 Ship Java 8 SR5 FP15 for WebSphere Application Server traditional bundled Java 8 

DOWNLOAD DESCRIPTION
ERROR DESCRIPTION: 




Ship Java 8 SR5 FP15 for WebSphere Application Server traditional bundled Java 8 

LOCAL FIX: 
None

PROBLEM SUMMARY: 
Ship Java 8 SR5 FP15 for WebSphere Application Server traditional bundled Java 8 

USERS AFFECTED:
This combination of WebSphere Application Server and Java is available with fix pack 855.11 and later.

This i-fix includes two possible upgrade scenarios:
a) If applied to WebSphere 8.5.5.11 or later where bundled Java 8 is installed, it will upgrade your bundled Java 8 to SR5 FP15.
b) If applied to WebSphere 8.5.5.11 or later where the original Java 6 is installed, it will remove Java 6 and replace it with bundled Java 8 SR5 FP15. All profiles and WebSphere infrastructure will be upgraded to use bundled Java 8.

Linux PPC64 LE does not support bundled Java 8 at this time, since the existing bundled Java on that platform is Java 7.1, and it is not going out of service yet. Please continue to use the Java 8 extension offering for your Java 8 needs on this platform.

PROBLEM DESCRIPTION: 
Ship Java 8 SR5 FP15 for WebSphere Application Server traditional bundled Java 8 

RECOMMENDATION:
Apply this i-fix to your SDK to upgrade or install bundled Java 8 to Java 8 SR5 FP15.

NOTE:
This i-fix includes two possible upgrade scenarios:
a) If applied to WebSphere 8.5.5.11 or later where bundled Java 8 is installed, it will upgrade your bundled Java 8 to SR5 FP15.
b) If applied to WebSphere 8.5.5.11 or later where the original Java 6 is installed, it will remove Java 6, and replace it with Java 8 SR5 FP15. All profiles and WebSphere infrastructure will be updgraded to use bundled Java 8. 

 

NOTE:
This i-fix will back up, and then replace the WAS_HOME/java1.8_xx/jre/lib/security/java.security file. This file contains a security fix that is critical to keeping your environment secure. The back up file will be placed at WAS_HOME/java1.8_xx/jre/lib/security/java.security.bak. If you have previously updated this file, you will need to merge your changes into the new

---

[S8] (swg21669558.txt, CAUSE)
Title: IBM Linux OS and UNIX Log agents won't start on RHEL 5.8 - United States

Text:
LZ Agent; KCIIN0198E; errorcode 12; status=12; Cannot allocate; 5724C04LN TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 The Linux OS will not start after installation and UNIX Log Agent fails with memory allocation errors. 

SYMPTOM
After installing the Linux OSA (LZ) agent on Redhat 5.8 the agent would fail to start and showed this error:
KCIIN0198E Unable to start agent. Please, check log file.

These messages appear in *lz_klzagent*-##.logs:
(52EBED7F.000C-1:klzmain.cpp,188,"StartCollectionThreads") Error
creating updateDiskUsageStatistics thread - errorcode -1080533876
(52EBED7F.000D-1:klzmain.cpp,211,"StartCollectionThreads") Error
creating UpdateStatItem thread - errorcode 12


AND


52EBED80.0091-1:kraaevxp.cpp,390,"CreateEventExporterDispatcher")
*EV-INFO: Unable to create event exporter dispatcher thread status=12
(52EBED80.0092-1:khdxprts.cpp,1700,"KHD_stopStatusMgr")
CTExporterStatus object is unavailable!
(52EBED80.0093-1:kscqueue.cpp,189,"stop") Successfully stopped Audit
worker thread
(52EBED80.0094-1:klzmain.cpp,108,"stop_exit") *** Linux Agent shutting
down ***

The UNIX Log (UL) Agent shows these messages in the log *ul_kulagent_*-01.log and the Candle Installation log:
Error starting manager thread. Return code = 12; Cannot allocate memory. Use the return code and message to investigate the failure. Agent is terminating.


CAUSE
This problem was traced to the version of ksh being used on the customer's systems.


ENVIRONMENT
ITM 06.23.01.00
Redhat 5.8 
lz Monitoring Agent for Linux OS li6263 06.23.01.00
ul Monitoring Agent for UNIX Logs li6263 06.23.01.00



DIAGNOSING THE PROBLEM
According to the customer's PDCollect, their system is running: pdksh-5.2.14-1 which is strange for Red Hat 5.x because the available versions are:
pdksh-5.2.14-36.el5
pdksh-5.2.14-37.el5
pdksh-5.2.14-37.el5_8.1

We found pdksh-5.2.14-1 using rpmfind.net and were able to recreate the problem. We did not see the problem with the RHEL provided levels listed above.

The default KSH for RHEL 5 is not pdksh-5.2.14-1 and it should be running with something similar to:
ksh-20100621-18.el5_10.1

The following technote explains that the old reference to pdksh no longer applies for RHEL 5 (SLES 10) and later releases:
http://www-01.ibm.com/support/docview.wss?uid=swg21418524 [http://www-01.ibm.com/support/docview.wss?uid=swg21418524] 


The key is not needing to use pdksh as of RHEL 5.x and SLES 10 per the referenced technote which was written for this very issue.


RESOLVING THE PROBLEM
By adding ksh-20100621-18.el5 to their system the problem with both agents was resolved.
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_18

**Question:** Why SSH connections fail after upgrade to v7.5.2 and above?

Why SSH connections fail after upgrade to v7.5.2 and above? The same configuration works on v7.2. 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
The failure is caused by changes to the default SSH algorithm set in DataPower 7.5.2. In 7.5.2, DataPower disabled the legacy key exchange algorithms `diffie-hellman-group-exchange-sha1` and `diffie-hellman-group1-sha1` by default, and also disabled MD5-based MAC algorithms [S8]. If the SSH peer (client or server) only supports these older algorithms, the connection will fail because no common algorithm can be negotiated. The same configuration works on v7.2 because v7.2 still had these algorithms enabled by default.

To restore compatibility, you can enable legacy KEX with the `enable-legacy-kex yes` command in the SSH server profile (available in 7.5.2.0) or SSH client profile (available in 7.5.2.7) [S8]. Additionally, there is a known issue where SSH connections may end with reason code 255 after upgrade to 7.5.2, fixed in 7.5.2.3 [S1].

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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_19

**Question:** How to Create an Application with the the Websphere Adapter for Flat File using Hex05 delimeter?

How to Create an Application with the the Websphere Adapter for Flat File using Hex05 delimeter? 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The excerpts mention that the WebSphere Adapter for Flat Files only supports `text/xml` content type and that custom data bindings are required for other content types such as Delimited, FixedWidth, or NameValue [S1]. They also discuss delimiter issues for the ASCII file separator character (hex `1C`) [S2] and file content encoding problems [S3], but none of the provided sources describe how to create an application using a `Hex05` delimiter.

Missing: specific configuration steps or documentation for using a `Hex05` delimiter with the WebSphere Adapter for Flat File.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_20

**Question:** Why am I getting StaleConnectionException on WebSphere side while Oracle is throwing 'OALL8 is in an inconsistent state'?

In the WebSphere Application Server SystemOut.log file we see this message:

ConnectionEve A J2CA0056I: TheConnection Manager received a fatal connection error from the Resource Adapter for resource jdbc/<data source name>. The exception which was received is com.ibm.websphere.ce.cm.StaleConnectionException: OALL8 is in an inconsistent state:java.sql.SQLException: OALL8 is in an inconsistent state.
How can this be resolved?

**Response A:**
The `StaleConnectionException` is WebSphere Application Server's way of reporting that a pooled JDBC connection is no longer valid. WebSphere issues it when the database vendor (Oracle) throws an exception indicating the connection is unusable [S1]. The Oracle error `OALL8 is in an inconsistent state` is an Oracle JDBC `SQLException` [S3], and Oracle exceptions are among those mapped by WebSphere to `StaleConnectionException` [S1]. This typically happens when a connection that was created and returned to the free pool becomes invalid due to an external event — such as a firewall timeout, database server drop, or network problem — and the application later tries to reuse it [S2]. When WebSphere detects the invalid connection, it maps the underlying Oracle error to `StaleConnectionException` [S1][S2].

To resolve this, you can:

- **Catch and retry in application code**: Catch `StaleConnectionException` and retry the `getConnection()` call a limited number of times. This is the preferred method [S1][S2][S6].
- **Tune the connection pool**: Set **Minimum Connections = 0**, **Unused Timeout** to half the firewall timeout value, **Reap Time = 60 seconds**, and **Purge Policy = EntirePool**. This causes WebSphere to drop idle connections before the firewall or external source does [S6]. Setting minimum connections to 0 also prevents the firewall from killing idle pooled connections [S7].
- **Enable connection validation**: Configure the data source to validate connections obtained from the free pool before use. This resolves the problem but may affect performance [S2].
- **Adjust Oracle network parameters**: Set `SQLNET.EXPIRE_TIME`, `SQLNET.INBOUND_CONNECT_TIMEOUT`, and `INBOUND_CONNECT_TIMEOUT_listener_name` to zero in the Oracle `sqlnet.ora` file [S4].
- **Reconfigure the Oracle listener port**: If the issue is caused by a TCP RST packet from the Oracle listener, change the listener to a non-reserved port (e.g., 2483) and restart the Oracle listener/database and WebSphere servers [S5].

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

<details><summary>Exact Packed Source Excerpts (SHA-256: `b657f674fe89b849…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg21063645.txt, RESOLVING THE PROBLEM)
Title: IBM Demystifying the WebSphere StaleConnectionException - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 What is the StaleConnectionException, why is it issued by WebSphere Application Server, and what should be done about it? 

RESOLVING THE PROBLEM
In WebSphere Application Server, the StaleConnectionException is issued when the database vendor issues an exception indicating that a connection currently in the connection pool is no longer valid. This can happen for many reasons, including: 

 * The application tries to get a connection and fails, as when the database is not started.
   
   
 * A connection is no longer usable due to a database failure. When an application tries to use a connection it has previously obtained, the connection is no longer valid. In this case, all connections currently in use by an application can get this error when they try to use the connection.
   
   
 * The application using the connection has already called close() and then tries to use the connection again.
   
   
 * The application tries to use a JDBC™ resource, such as a statement, obtained on a now-stale connection.


When the StaleConnectionException is issued, the behavior is determined by the Purge Policy setting for the connection pool. If the Purge Policy is set to EntirePool, the entire pool is flushed. But if the Purge Policy is set to FailingConnectionOnly, only the connection that caused the StaleConnectionException is purged from the pool. 

An application can recover from bad connections by explicitly catching the StaleConnectionException and getting a new connection from the pool. Numerous exceptions issued by DB2, Oracle, DataDirect (for connecting to SQLServer), Sybase, and Informix are currently mapped to the StaleConnectionException, which makes recovery easier for the application programmer. The following pseudocode provides an example of how to recover from a StaleConnectionException: 

//get a userTransaction
javax.transaction.UserTransaction tran = getSessionContext().getUserTransaction();
//retry indicates whether to retry or not
//numOfRetries states how many retries have
// been attempted
boolean retry = false;
int numOfRetries = 0;
java.sql.Connection conn = null;
java.sql.Statement stmt = null;
do {
try {
//begin a transaction
tran.begin();
//Assumes that a datasource has already been obtained
//from JNDI
conn = ds.getConnection();
conn.setAutoCommit(false);
stmt = conn.createStatement();
stmt.execute("INSERT INTO EMPLOYEES VALUES
(0101, 'Bill', 'R', 'Smith')");
tran.commit();
retry = false;
} catch(java.sql.SQLException sqlX)
{
// If the error indicates the connection is stale, then
// rollback and retry the action
if (com.ibm.websphere.rsadapter.WSCallHelper
.getDataStoreHelper(ds)
.isConnectionError(sqlX))
{
try {
tran.rollback();
} catch (java.lang.Exception e) {
//deal with exception
//in most cases, this can be ignored
}
if (numOfRetries < 2) {
retry = true;
numOfRetries++;
} else {
retry = false;
}
}
else
{
//deal with other database exception
retry = false
}
} finally {
//always cleanup JDBC resources
try {
if(stmt != null) stmt.close();
} catch (java.sql.SQLException sqle) {
//usually can ignore
}
try {
if(conn != null) conn.close();
} catch (java.sql.SQLException sqle) {
//usually can ignore
}
}
} while (retry) ;  

Further details about WebSphere Connection Pooling are located in the WebSphere Application Server Knowledge Center article Connection pooling [https://www.ibm.com/support/knowledgecenter/SSAW57_8.5.5/com.ibm.websphere.nd.doc/ae/cdat_conpool.html]

Knowledge Center article Exceptions pertaining to data access [https://www.ibm.com/support/knowledgecenter/SSAW57_8.5.5/com.ibm.websphere.nd.doc/ae/cdat_daexcp.html] contains details on the StaleConnectionException error




Cross reference information Segment Product Component Platform Version Edition Application Servers Runtimes for Java Technology Java SDK

---

[S2] (swg21207584.txt, CAUSE)
Title: IBM WebSphere Application Server StaleConnectionException - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 What causes com.ibm.websphere.ce.cm.StaleConnectionException to be thrown and what can you do about it? 

CAUSE
While there are some specific SQL return codes that IBM® WebSphere Application Server will map to a StaleConnectionException (SCE), such as ResourceAllocation, DuplicateKey, TableAlreadyExists, TableDoesNotExist, more frequently, a SCE occurs after a connection has been created and used, then returned to the connection free pool for re-use. If an event occurs outside of the WebSphere Application Server to cause the connection to become invalid, such as a firewall connection timeout, database server drop, or network problem, when the WebSphere application attempts to re-use the connection and discovers the connection is no longer valid, the SCE results. 
At that time, the default configuration option is to purge any remaining connections in the free pool, assuming if one is invalid, the remaining connections in the free pool are invalid as well, and a subsequent connection request will result in a new connection being created. 


RESOLVING THE PROBLEM
There are a few possible ways to address a SCE issue. 

 * Write your application code to catch SCE's and retry the connection request x number of retries. This is the preferred method.
   
   
 * Configure the datasource minimum connections to 0 and the Unused timeout value well below whatever is timing out the connections in the network. This causes WebSphere to drop connections BEFORE the external source, so WebSphere will not have invalid connections to retry. Active connections which are closed will still be returned to the free pool and available for re-use as long as they are used before the Unused timer expires. This allows you to still realize the benefit of a connection pool but minimize the SCE exposure. This option will not eliminate all SCE's, but is a good alternative for situations where you are aware of the cause of the SCE such as firewalls or database server maintenance.
   
   
 * Configure connection validation to test every connection obtained from the free pool before use. This will resolve the problem, but can affect performance, depending on the amount of connections obtained. Information on "Validate new connections" and "Validate existing pooled connections" can be found in Knowledge Center article WebSphere Application Server data source properties [https://www.ibm.com/support/knowledgecenter/SSAW57_8.5.5/com.ibm.websphere.nd.doc/ae/udat_jdbcdatasorprops.html].



Cross reference information Segment Product Component Platform Version Edition Application Servers Runtimes for Java Technology Java SDK

---

[S3] (swg21552406.txt, Overview)
Title: IBM Users Unable to Log on to Mailboxes Blocking on Correlation_Set java.sql.SQLException: OALL8 is in an inconsistent state - United States

Text:
STERLINGNFX TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Users Unable to Log on to Mailboxes Blocking on Correlation_Set java.sql.SQLException: OALL8 is in an inconsistent state

SYMPTOM


Users unable to log into FTP mailboxes, system is running slow. DBA advised there is blocking on the CORRELATION_SET table causing the number of Oracle processes to be exceeded.

Error Message Mailbox.log

[2009-10-20 07:44:04.679] ERROR SQL Error Code: 0
[2009-10-20 07:44:04.679] ERROR SQL State: 
java.sql.SQLException: OALL8 is in an inconsistent state.
at oracle.jdbc.driver.DatabaseError.throwSqlException(DatabaseError.java:125)
at oracle.jdbc.driver.T4C8Oall.init(T4C8Oall.java:325)
at oracle.jdbc.driver.T4CPreparedStatement.doOall8(T4CPreparedStatement.java:170)
at oracle.jdbc.driver.T4CPreparedStatement.execute_for_describe(T4CPreparedStatement.java:503)
at oracle.jdbc.driver.OracleStatement.execute_maybe_describe(OracleStatement.java:965)
at oracle.jdbc.driver.T4CPreparedStatement.execute_maybe_describe(T4CPreparedStatement.java:535)
at oracle.jdbc.driver.OracleStatement.doExecuteWithTimeout(OracleStatement.java:1051)
at oracle.jdbc.driver.OraclePreparedStatement.executeInternal(OraclePreparedStatement.java:2984)
at oracle.jdbc.driver.OraclePreparedStatement.executeQuery(OraclePreparedStatement.java:3026)
at sun.reflect.GeneratedMethodAccessor144.invoke(Unknown Source)
at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:25)
at java.lang.reflect.Method.invoke(Method.java:324)
at com.sterlingcommerce.woodstock.mailbox.db.SQLWrapper.forwardMethod(SQLWrapper.java:

---

[S4] (swg21570753.txt, CAUSE)
Title: IBM EJPDB0101E, EJPDB0118I, and StaleConnectionException - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM
Portal server is configured to use Oracle database. During high load the connection between the Oracle drivers and server is dropped. The WebSphere Portal SystemOut.log file shows following errors. 

com.ibm.wps.datastore.domains.DomainUnavailableException: EJPDB0101E: Database domain [Domain: jcr] is currently unavailable. 

com.ibm.wps.datastore.domains.DomainUnavailableException: EJPDB0101E: Database domain [Domain: rel] is currently unavailable. 

com.ibm.wps.datastore.domains.DomainUnavailableException: EJPDB0101E: Database domain [Domain: comm] is currently unavailable. 

After some time, the connection is reestablished with the following messages in the SystemOut.log file

[9/27/11 15:43:13:036 EDT] 00000171 DatabaseDomai I com.ibm.wps.datastore.domains.impl.DatabaseDomainFactoryInternalresetDatabaseDomainStatus EJPDB0118I: Database domain [Domain: rel] is available again. 

[9/27/11 15:43:13:088 EDT] 0000016e DatabaseDomai I com.ibm.wps.datastore.domains.impl.DatabaseDomainFactoryInternalresetDatabaseDomainStatus EJPDB0118I: Database domain [Domain: comm] is available again. 

[9/27/11 15:43:20:443 EDT] 0000016f DatabaseDomai I com.ibm.wps.datastore.domains.impl.DatabaseDomainFactoryInternalresetDatabaseDomainStatus EJPDB0118I: Database domain [Domain: jcr] is available again. 


StaleConnectionException is also seen in the SystemOut.log file. 


CAUSE
The exception of interest is the following: 

 com.ibm.websphere.ce.cm.StaleConnectionException: Io exception: The Network Adapter could not establish the connectionDSRA0010E: SQL State = null, Error Code = 17,002 
The error code 17,002 is WebSphere Application Server parsing...that's really a ORA-17002 error code defined by the Oracle. The error above indicates that connection went bad between Oracle driver and database server.


RESOLVING THE PROBLEM
The following Oracle parameters are recommended by Oracle support to be set to zero in sqlnet.ora file 


SQLNET.EXPIRE_TIME 
SQLNET.INBOUND_CONNECT_TIMEOUT 
INBOUND_CONNECT_TIMEOUT_listener_name 

For detailed information and queries about these parameters see the link below and contact Oracle support

http://download.oracle.com/docs/cd/B19306_01/network.102/b14213/sqlnet.htm [http://download.oracle.com/docs/cd/B19306_01/network.102/b14213/sqlnet.htm]

---

[S5] (swg21430659.txt, CAUSE)
Title: IBM StaleConnectionException occurring in Telecom Web Service Server V7.1 - United States

Text:
StaleConnectionException; Oracle; SocketException; broken pipe TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 During testing it was found that a "StaleConnectionException" may occur due to "IO exception: Broken pipe" in WebSphere Application Server (WAS) logs. This can occur when the TWSS MMS Web service implementation, running on AIX platform, attempts to insert a large-size SOAP attachment into an Oracle (11.2.0.1.0 or 10.2.0.2.0) database back-end server running on a supported Linux platform. 

SYMPTOM
TWSS-MMS Web service implementation, running on WebSphere Application Server (6.1.x or 7.0.x) on AIX 5.3 / AIX 6.1 can some times throw a “StaleConnectionException” when it tries to insert a large SOAP attachment (greater than or equal to 91200 bytes) into Oracle (11.2.0.1.0 or 10.2.0.2.0) database server hosted on a Linux server. 

In the SystemOut/Trace log file, users may see error messages similar to the error message below:

java.sql.SQLRecoverableException: IO Error: Broken pipe:java.net.SocketException: Broken pipe 

The stack trace reveals that this has occurred due to an Oracle thin driver issue. Here is the stack trace found in the trace:

[2/25/10 14:22:15:448 GMT+05:30] 00000046 OracleDataSto > findMappingClass for : Entry
java.sql.SQLException: Io exception: Broken pipe
at oracle.jdbc.driver.DatabaseError.throwSqlException(DatabaseError.java:112)
at oracle.jdbc.driver.DatabaseError.throwSqlException(DatabaseError.java:146)
at oracle.jdbc.driver.DatabaseError.throwSqlException(DatabaseError.java:255)
at oracle.jdbc.driver.T4CPreparedStatement.executeForRows(T4CPreparedStatement.java:977)
at oracle.jdbc.driver.OracleStatement.doExecuteWithTimeout(OracleStatement.java:1168)


CAUSE
The exception occurs because of a TCP packet with the RST (Reset) flag set is received from the Oracle database server running on default port 1521 at TWSS MMS Web service implementation. 



ENVIRONMENT
This affects users of the TWSS MMS Web service implementation with WebSphere Application Server (WAS, version 6.1.x or 7.x) on AIX 5.3 or AIX 6.1 and using an Oracle database hosted on a Linux machine.



RESOLVING THE PROBLEM
The issue can be resolved by reconfiguring the Oracle listener port to any non-reserved and available port (for example, 2483) and restarting the Oracle listener/database server and also restarting the WAS servers. 


Reconfiguring the existing Oracle listener port:
1. Log in as an Oracle user.
2. Launch 'Oracle Net Services Configuration' using Oralce_HOME/bin/netca
3. Select the radio button "Listener configuration" and click Next.
4. Select the radio button "Reconfigure" and click Next. 
5. Select the listener you want to reconfigure, and click Next.
6. Select the appropriate protocol and click Next.
7. Select the radio button "Use another port" and provide the new port number, for example 2483.
8. Select the radio button "No" for "Would you like to configure another listener" and click Next.
9. Click Next to complete the configuration.
10. Click Finish to exit

 

PRODUCT ALIAS/SYNONYM
 TWSS

---

[S6] (swg21066467.txt, RESOLVING THE PROBLEM)
Title: IBM How to configure WebSphere data source parameters when a firewall exists between application server and data source - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 In WebSphere Application Server a data source can be tuned so that a firewall timeout will not drop database connections and stale connections can be avoided. This can prevent occurrences of the StaleConnectionException. 

RESOLVING THE PROBLEM
To avoid dropped connections and StaleConnectionExceptions when a firewall is present between an application server and a database, set the following connection pool properties on the data source:
Minimum Connections = 0
Unused Timeout = half the firewall timeout value (in seconds)
Reap Time = 60 seconds
Purge Policy = EntirePool

The goal is for WebSphere Application Server to remove idle connections from the connection pool before the firewall timeout causes the connections to drop. The Unused Timeout is the number of seconds that a connection can be unused or idle in the pool before it is removed. By reducing the Unused Timeout to a value less than the firewall timeout, WebSphere Application Server will remove connections before the firewall. The Reap Time is the number of seconds between runs of the pool maintenance thread, which removes connections that have reached the Unused TImeout. Reducing the Reap Time from its default value of 180 seconds to 60 seconds will result in unused connections being removed more quickly.

It is also important to set Minimum Connections to 0. Any value above 0 means that WebSphere Application Server is required to keep that many connections in the pool even after the connections have reached the Unused Timeout. As a result, those connections will remain in the pool until they are dropped by the firewall.

The Purge Policy should remain at its default value of EntirePool. This means that when a connection in the pool is dropped and a StaleConnectionException does occur, all of the connections in the pool will be purged. This allows an application to recover more quickly from stale connections.

Finally, it is recommended that all applications that get connections from a WebSphere Application Server catch the StaleConnectionException and retry the getConnection() call when it occurs. By doing this, applications can seamlessly recover from stale connections without any impact to the end users of the application.




Cross reference information Segment Product Component Platform Version Edition Application Servers Runtimes for Java Technology Java SDK

---

[S7] (swg21641109.txt, CAUSE)
Title: IBM Xmeta Repository on Oracle ORA-01012 errors seen in SystemOut.log - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 DataStage client may hang, jobs cannot be edited/saved/compiled. 

SYMPTOM
Users experience sporadic hangs in the DataStage Designer client, a WebSphere Application Server restart is required to resolve the issue.


CAUSE
ORA-01012 errors are seen the WebSphere Application Server SystemOut.log. A known cause of this error is that the connections from the WebSphere Application Server to the xmeta repository are pooled. The default minimum connections is 1. When the domain and xmeta repository are on different servers and there is a firewall between them the firewall can periodically kill any existing idle connections. This results in there being a connection at the WebSphere Application Server end which is actually terminated at the xmeta repository end. When the next request comes from the client, this connection is used and the failure results.

ENVIRONMENT
Oracle hosted xmeta repository remote from the domain server.

DIAGNOSING THE PROBLEM
Check the WebSphere Application Server SystemOut.log for errors such as 




[5/14/13 12:20:29:452 EST] 0000002d MCWrapper E J2CA0081E: Method destroy failed while trying to execute method destroy on ManagedConnection WSRdbManagedConnectionImpl@1187d10 from resource No longer available. Caught exception: com.ibm.ws.exception.WsException: DSRA0080E: An exception was received by the Data Store Adapter. See original exception message: [IBM][Oracle JDBC Driver][Oracle]ORA-01012: not logged on
. with SQL State : HY000 SQL Code : 1012
at com.ibm.isf.jdbc.oraclebase.dda4.b(Unknown Source)
at com.ibm.isf.jdbc.oraclebase.dda4.a(Unknown Source)
at com.ibm.isf.jdbc.oraclebase.dda3.b(Unknown Source)
at com.ibm.isf.jdbc.oraclebase.dda3.a(Unknown 







RESOLVING THE PROBLEM
Restarting WAS initially will resolve the problem but will not permanently resolve this. What is required to do this is set the minimum pooled connections from the WebSphere Application server to the xmeta repository to 0 ensuring that no connections can be terminated by the firewall, when the next request is issued by the client a new connection is established. 

 

In order to set this, in the WebSphere Administration Console navigate to Resources->JDBC->Data sources->ASB JDBC DataSource->Connection pool properties and change Minimum connections from 1 to 0. 

 

Save the changes and then restart the WebShere Application Server

---

[S8] (swg21998967.txt, CAUSE)
Title: IBM Scheduled C&DS Jobs are being held in queued state - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 Overnight, scheduled jobs were showing up in a Queued status.

Stopping and starting C&DS caused each job that was in a Queued status to change to an Error status.

Why is this occurring? Jobs can run now after stopping/starting C&DS.

SYMPTOM
All scheduled jobs end up in a Queued status when the job is scheduled to run.

CAUSE
The connection to the C&DS Repository database had been terminated multiple times.

ENVIRONMENT
C&DS 7.0
MS SQL Server 2012.
Websphere

DIAGNOSING THE PROBLEM
In general when C&DS loses a connection to its repository database, C&DS will attempt to reconnect with a database iteratively. When the database is available C&DS will make the connection and jobs in a queued status will begin to be run until the job processing is caught up. 




However, there may be circumstances as noted below, where a connection may fail to occur. In this specific case, the C&DS repository database went down multiple times after C&DS had re-established a connection. This action looks to have left some services in a bad state.


The Application Server is WebSphere. Reviewing WebSphere's systemout.log file, messages indicate a JDBC connection was lost similar to: "Your connection was terminated". 

There may be any number of reasons why the connection was lost. 


SYSTEMOUT.log (Oracle)
0000008a ConnectionEve W J2CA0206W: A connection error occurred. To help determine the problem, enable the Diagnose Connection Usage option on the Connection Factory or Data Source. This is the multithreaded access detection option. Alternatively check that the Database or MessageProvider is available.
0000008a ConnectionEve A J2CA0056I: The Connection Manager received a fatal connection error from the Resource Adapter for resource jdbc/spss/PlatformDS. The exception is: java.sql.SQLNonTransientConnectionException: [SPSSOEM][Oracle JDBC Driver]No more data available to read.

SYSTEMOUT.log (MS SQL Server)
000000f6 ConnectionEve W J2CA0206W: A connection 
error occurred. To help determine the problem, enable the Diagnose Connection 
Usage option on the Connection Factory or Data Source. This is the 
multithreaded access detection option. Alternatively check that the Database or 
MessageProvider is available. 
000000f6 ConnectionEve A J2CA0056I: The Connection 
Manager received a fatal connection error from the Resource Adapter for 
resource jdbc/spss/PlatformDS. The exception is: 
java.sql.SQLNonTransientConnectionException: [SPSSOEM][SQLServer JDBC 
Driver]Your connection was terminated.:java.sql.SQLException: 
[SPSSOEM][SQLServer JDBC Driver]The database server took longer to respond than 
the specified network timeout
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_21

**Question:** JD Edwards Adapter supported in BPM 8.5.6?



Hi experts, I have a question about the support for the JD Edwards Adapter in BPM 8.5.6, because the Infocenter for BPM 8.5.6 doesn't have a detailed explanation for this adapter unlike infocenter for BPM 8.5.5, I just wondering which is the most current version of JD Edwards supported in this Adapter ?

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer whether the JD Edwards Adapter is supported in BPM 8.5.6 or to identify the most current supported JD Edwards version for that adapter.

The excerpts mention the WebSphere Adapter for JD Edwards EnterpriseOne V7.5 system requirements, which list IBM Business Process Manager Advanced 7.5 and future releases [S1], but they do not explicitly cover BPM 8.5.6. Another excerpt lists supported JD Edwards EnterpriseOne Tools versions (8.97, 8.98) for the adapter V7.0 [S4], but this is not tied to BPM 8.5.6. No excerpt provides a definitive statement about JD Edwards Adapter support in BPM 8.5.6 or the most current JD Edwards version supported by that specific adapter.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

<details><summary>Exact Packed Source Excerpts (SHA-256: `cbd65c2848afeeef…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg27021012.txt, ABSTRACT)
Title: IBM WebSphere Adapter for JD Edwards, Version 7.5 system requirements - United States

://www.ibm.com/software/integration/business-process-manager/advanced/] (support) [http://www.ibm.com/support/entry/portal/Overview/Software/WebSphere/IBM_Business_Process_Manager_Advanced] All Applicable AIX OS See Note #1 IBM Business Process Manager Advanced 7.5 and future releases, mod levels and fix packs (overview) [http://www.ibm.com/software/integration/business-process-manager/advanced/] (support) [http://www.ibm.com/support/entry/portal/Overview/Software/WebSphere/IBM_Business_Process_Manager_Advanced] All Applicable AIX OS See Note #3 WebSphere Application Server 7.0.0.17 (overview) [http://www.ibm.com/software/webservers/appserv/was/] (support) [http://www.ibm.com/support/entry/portal/Overview/Software/WebSphere/WebSphere_Application_Server] All Applicable AIX OS See Note #1 WebSphere Application Server 8.0 (overview) [http://www.ibm.com/software/webservers/appserv/was/] (support) [http://www.ibm.com/support/entry/portal/Overview/Software/WebSphere/WebSphere_Application_Server] All Applicable AIX OS See Note #1 WebSphere Application Server for z/OS 8.0 (overview) [http://www.ibm.com/software/webservers/appserv/zos_os390/] (support) [http://www.ibm.com/support/entry/portal/Overview/Software/WebSphere/WebSphere_Application_Server] All Applicable AIX OS See Note #1 WebSphere Application Server Network Deployment 8.0 and future fix packs (overview) [http://www.ibm.com/software/webservers/appserv/was/network/] (support) [http://www.ibm.com/support/entry/portal/Overview/Software/WebSphere/WebSphere_Application_Server] All Applicable AIX OS See Note #1 Connectors WebSphere Enterprise Service Bus 7.5 and future fix packs (overview) [http://www.ibm.com/software

---

[S2] (swg21445182.txt, CAUSE)
Title: IBM To successfully create a Purchase Order in a JD Edwards server, mnTransactionID must be the same - United States

Text:
 TECHNOTE (FAQ)

QUESTION
 To create a Purchase Order in JD Edwards server successfully with executing Business Functions F311FSBeginDoc, F4311EditLine and F4311EndDoc in a batch by WebSphere Adapter for JD Edwards EnterpriseOne, keep the mnTransactionID the same for F311FSBeginDoc, F4311EditLine and F4311EndDoc. 

CAUSE
When executed Business Functions F311FSBeginDoc, F4311EditLine and F4311EndDoc in batch by WebSphere Adapter for JD Edwards EnterpriseOne to create a Purchase Order in JD Edwards server, there were no records generated in the JD Edwards server. 

The mnTransactionID populated by F311FSBeginDoc was changed in F4311EditLine and F4311EndDoc.


ANSWER
Set the attribute level ASI 'Reference' for mnTransactionID in F4311EditLine and F4311EndDoc to get the mnTransactionID value from the execution result of F311FSBeginDoc, then the Purchase Order record will be generated properly in the JD Edwards server. 

Example: <jdeasi:Reference>F4311FSBeginDoc/Mntransactionid</jdeasi:Reference>

---

[S3] (swg27011042.txt, Overview)
Title: IBM Installing and using WebSphere Adapter for JD Edwards EnterpriseOne V7.0 on WebSphere Application Server - United States

Text:
wajdev70rnote; adapters; jd edwards; jde PRODUCT DOCUMENTATION

ABSTRACT
 This document provides access to the information about installing and using IBM WebSphere Adapter for JD Edwards EnterpriseOne version 7.0 on WebSphere Application Server. 

CONTENT
For complete installation instructions, refer to the attached IBM WebSphere Adapter for JD Edwards EnterpriseOne on WebSphere Application Server version 7.0 Installation Guide. 


For information on configuring and deploying this adapter following installation, refer to the attached WebSphere Adapter for JD Edwards EnterpriseOne on WebSphere Application Server v7.0 User Guide.


Adapter_for_JDEdwards_Install_Guide_7.0.0.0.pdf [/support/docview.wss?uid=swg27011042&aid=2] [/support/docview.wss?uid=swg27011042&aid=1]JDE_adapter_RAD_7.0.pdf [/support/docview.wss?uid=swg27011042&aid=4] [/support/docview.wss?uid=swg27011042&aid=3]

ORIGINAL PUBLICATION DATE
 2008/12/20 



Cross reference information Segment Product Component Platform Version Edition Application Servers WebSphere Application Server Java 2 Connectivity (J2C) AIX, HP-UX, Linux, Solaris, Windows 7.0.0.7, 6.1.0.27

---

[S4] (swg27016754.txt, Overview)
Title: IBM WebSphere Adapter for JD Edwards EnterpriseOne, V7.0: software requirements - United States

Text:
 PRODUCT DOCUMENTATION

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
   
   


HP-UX on Itanium  * HP-UX 11i v2* 
 * HP-UX 11i v3* HP-UX 11i product site [http://welcome.hp.com/country/us/en/prodserv/software_os.html]
   
   


* This operating system is supported for this adapter using EnterpriseOne Tools 8.96.3 or later. IBM i (formerly

---

[S5] (swg24013710.txt, Overview)
Title: IBM Adapter for JD Edwards OneWorld, V2.0.4 Fix Pack - United States

Text:
 DOWNLOADABLE FILES

ABSTRACT
 The Adapter for JD Edwards OneWorld, version 2.0.3 has been updated 

DOWNLOAD DESCRIPTION



 * 83725/JR23529 The adapter did not correctly handle errors encountered during event processing. If the adapter encountered an error while processing an event, it generated an exception and returned an empty business object to the broker. In addition, the status of the event remained set to 3.
   Now, when an error is encountered during event processing, the adapter sets the status of the event to -1 and does not send a business object to the broker.
   
   
 * 83894 The adapter should work for the version of PeopleSoft EnterpriseOne/JD Edwards OneWorld 8.95 
   The adapter must be tested to make sure the all functionality is intact
   Now, Adapter enables this support. 
   
   
 * 84824 Some sample programs did not compile. 
   The sample programs written in C that demonstrate JDE events for V8.9 did not compile successfully on the UNIX platform.
   The programs have been modified and now compile successfully.
   
   
 * 85852 Code optimization has been introduced for event business functions.
   Some declared variables were never used and some were not initialized in the event C functions. Also, JDB_InitEnv() and JDB_InitUser() did not need to be called to create a connection to the database.
   Now all declared variables are being initialized and unnecessary code has been removed.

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

[S6] (swg24017854.txt, Overview)
Title: IBM WebSphere Adapter for JD Edwards EnterpriseOne Fix Pack version 6.0.2.3 - United States

Text:
JD Edwards EnterpriseOne Adapter Fixpack; 6.0.2.3; WebSphere JD Edwards; JDE; EnterpriseOne DOWNLOADABLE FILES

ABSTRACT
 WebSphere Adapter for JD Edwards EnterpriseOne version 6.0.2 has been updated. 

DOWNLOAD DESCRIPTION
WebSphere Adapter for JD Edwards EnterpriseOne fix pack version 6.0.2.3 includes the following enhancement and fix.

Enhancement


Internal tracking number 95090: The adapter has been changed to allow a business function to be called multiple times within a JDE transaction. For example, a business function container business object can be created to call three business functions, BeginDoc, EditLine and EndDoc, as a JDE transaction. The adapter now allows for the EditLine business function to be called multiple times. Previously, the adapter allowed each business function to be called only once. 

Fix 

Internal tracking number 88458/APAR JR26315: The adapter only accepted dates in the format "MM/DD/YYYY" for business function business objects and generated a JDEInvalidValueException exception for any other date format. The adapter has been changed to accept only the "YYYY-MM-DD" date format to match what is used for XML List business objects, which is also the common SDO date format.

PREREQUISITES
This fix pack should be installed on Version 6.0.2 of WebSphere Adapter for JD Edwards EnterpriseOne

INSTALLATION INSTRUCTIONS
Note: If you are using WebSphere Integration Developer, upgrade the adapter using the WebSphere Integration Developer 602 (with the latest interim fix).

Install the fix by following these instructions:

1. Download the file for your operating system. 
2. Unzip the archive to a temporary location.
3. Run the appropriate setup file for the operating system and install it to the same folder that contains the RAR file from the 6.0.2 version of the adapter. 

To deploy adapters on AIX®, HP-UX, and Solaris platforms, generate new EAR files from the updated RAR file after applying the fix pack, using the enterprise service discovery wizard available with WebSphere Integration Developer on Windows® or Linux® platforms. The new EAR file can then be deployed to WebSphere Process Server on the respective platform.

For more setup information, follow the detailed instructions in the Adapter for JD Edwards EnterpriseOne ReadMe.htm file within the fix pack.

DOWNLOAD PACKAGE





Download RELEASE DATE LANGUAGE SIZE(Bytes) Download Options 
What is DD? [http://www6.software.ibm.com/dldirector/doc/DDfaq_en.html] Adapter for JDE 6.0.2.3 Windows 12/14/2007 English 101370317 FTP [ftp://public.dhe.ibm.com/software/ts/cw/adapters/WSAdapterForJDE/websphereadapterforjde_6.0.2.3_WIN.zip] DD Adapter for JDE 6.0.2.3 Linux 12/14/2007 English 106103148 FTP [ftp://public.dhe.ibm.com/software/ts/cw/adapters/WSAdapterForJDE/websphereadapterforjde_6.0.2.3_LINUX.zip] DD 
 [/support/docview.wss?uid=swg24017854&aid=1]Problems (APARS) fixed [/support/docview.wss?uid=swg24017854&aid=2]Problems (APARS) fixed
JR26315

---

[S7] (swg27023600.txt, ABSTRACT)
Title: IBM WebSphere Message Broker Version 8.0 Readme - United States

editor to change the adapter system connection information to ensure that subsequent EMD iterative discoveries preserve the adapter system connection information: 
   
    * 
    * 
    * 
    * Open With
    * 
    * WebSphere Adapters editor
    * 
    * 
    * 
    * 
    * 
   
   
   
 * Assured delivery option for JDEdwards is not supported Symptoms: 
   
   The JDE inbound adapter fails to deploy if the assured delivery check box is selected in the adapter wizard. The following error is issued: 
   
   An attempt to set the property 'AssuredOnceDelivery' on adapter component 'AssuredDeliveryMSApp.IBM WebSphere Adapter for JD Edwards EnterpriseOne' failed because the property is not supported. 
   
   Solution: 
   
   This functionality is not currently supported, and should not be used in message flow development.
   
   





TOP Graphical Data Mapper 
 * Using a graphical data map to map input data that is retrieved from a database uses the default database schema name specified for the configured JDBC connection identity Symptoms: 
   
   Using a graphical data map to map input data that is retrieved from a database is dependent on the default schema name configuration of your database server. The broker does not currently provide a facility to override the database schema name to be used in the SQL statements issued against the database. Currently, the SQL statement issued by the map includes only the database and table name but not a schema name. As a result, your database server uses the default database schema name for the identity that the broker used to connect to it while running the map. The connection identity that the broker uses is configured in a broker JDBCProvider configurable service. The JDBCProvider configurable service used is selected by the data source name in the map. 
   
   If the required database table is not available in this schema, the map execution fails with a broker error containing specific error codes for your database server. For example:
   BIP3947E: The map processing for QName '{maps}:RDB_Mapping' has failed, with the following details:
   '{Your specific database schema table access error message and codes}' 
   
   Solution: 
   
   This restriction is addressed in WebSphere Message Broker version 8.0.0.1, and later, through provision of the capability to optionally override the name of the database schema. For more information, see JDBCProviders configurable service [http://www.ibm.com/support/knowledgecenter/SSKM8N_8.0.0/com.ibm

---

[S8] (swg1IC74252.txt, Overview)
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
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_22

**Question:** Does Portal 6.1.x support Oracle 11g?



We are running Portal Server v6.1.0.6 and I need to know what the newest version of Oracle that is supported with the WPS 6.1.0.6?

Specifically, What version of Oracle 11g is?

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
Yes, Portal 6.1.x supports Oracle 11g. This is confirmed by APARs PM12028 and PM21697, which address Oracle 11g helper class issues and provide fixes for Portal 6.1.0.6 [S2][S4]. For example, PM12028 states that after configuring Portal with Oracle 11g, the helper class was incorrectly set to Oracle 9i, and the fix was included in 6.1.0.6 [S2]. PM21697 further corrects Oracle helper class handling for 9i, 10g, and 11g, with fixes available for 6.1.0.6 [S4].

However, the provided excerpts do **not** explicitly list the specific Oracle 11g version supported for Portal 6.1.0.6. The only detailed Oracle 11g version information appears in [S1], which covers **Portal V6.1.0.5 and V6.1.5.2** (not 6.1.0.6) and lists:
- Oracle 11gR2 V11.2.0.1 (including RAC)
- Oracle 11gR1 V11.1.0.7 (including RAC)

Since [S1] does not apply to 6.1.0.6, and [S2]/[S4] confirm Oracle 11g support for 6.1.0.6 without specifying the version, the exact Oracle 11g version for 6.1.0.6 cannot be determined from the provided evidence. If you need the precise version for 6.1.0.6, additional documentation (e.g., the hardware/software requirements for Portal 6.1.0.6) would be required.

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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_23

**Question:** Rules view statistics shows no statistics



We converted the single RulesMgrSvr in a cluster and added a second RulesMgrSvr member on another node.

The rules console on the first node works fine.

On the second member view statistics fails, no statistics or error messages are shown

**Response A:**
The issue is caused by deploying more than one Rule Execution Server (RES) management console (RulesMgrSvr) in the same cluster. According to the provided documentation, only a single RES console is necessary and recommended in a cluster [S2]. When multiple consoles are deployed, there is no synchronization between them, and RuleApps deployed from one console will not be visible to the other(s), leading to unpredictable results [S2]. Specifically, **"execution statistics could be incorrect on the passive Rule Execution Server console(s)"** [S2], which matches the symptom of no statistics appearing on the second member.

Additionally, the management API (JMX) expects exactly one RES console within the management scope (e.g., a cell); having more than one can cause errors or unexpected behavior [S1]. The recommended resolution is to deploy a single RES console per cell/cluster [S1][S2]. If failover is required, an active/passive configuration is supported, but the passive console must be manually re-synchronized by clicking "Update RuleApps" when it becomes active [S2].

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_24

**Question:** Why the exception "BO Service is not supported or disabled in this profile" when trying to publish from IID to a local Process Server?

When trying to publish a project from IBM Integration Designer (IID) to the local Process Server, it fails with error ADMA5014E in SystemOut.log. The FFDC log is showing exception of BO Service is not supported or disabled in this profile; Trace:

FFDC Exception:java.lang.ExceptionInInitializerError SourceId:com.ibm.ws.bpm.cmdfrmwrk.task.WBICleanupTask ProbeId:200 java.lang.ExceptionInInitializerError at java.lang.J9VMInternals.initialize(J9VMInternals.java:259) 
....
Caused by: java.lang.IllegalStateException: BO Service is not supported or disabled in this profile. at com.ibm.ws.bo.BOCore.init(BOCore.java:107) ....

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question.

The question asks about the specific exception "BO Service is not supported or disabled in this profile" (from `com.ibm.ws.bo.BOCore.init`). None of the retrieved excerpts ([S1]–[S6]) mention "BO Service," "BOCore," or this specific `IllegalStateException`. The closest related content is [S1], which discusses a different error ("SCA Container is disabled because WPS profile is not set") caused by a missing `server-core.xml` file, but that is a distinct component and exception. The other excerpts cover unrelated topics (managed ND publishing limitations [S2], missing `server-core.xml` FileNotFoundException [S3], bootstrapProcessServerData NPE [S4], IID installation profile failure [S5], and login configuration validation [S6]). No excerpt provides a cause or resolution for the "BO Service is not supported or disabled in this profile" error.

<details><summary>Exact Packed Source Excerpts (SHA-256: `e4418e8435368dbf…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg21503132.txt, CAUSE)
Title: IBM WebSphere Process Server (WPS) client installation on WebSphere Portal reports: SCA Container disabled - United States

Text:
WPS client; SCA Container disabled; WPS profile is not set; PMWC0001W TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 After a successful setup of a WebSphere Portal V7 / WebSphere Process Server V7.0.0.3 environment based on WebSphere Application Server ND V7.0.0.13 the Service Component Architecture (SCA) service manager throws an exception, indicating that SCA Container is disabled because the WPS profile is not set. Using the cross-cell pattern, the WPS client was created on top of the Portal server profile using the augmentation process with INSTCONFSUCCESS. 

SYMPTOM
The "Manager Processes Portlet" is able to show process templates, but could NOT initiate process instances. 

The FFDC record contains:
[04.05.11 10:46:50:407 CEST] FFDC Exception:com.ibm.websphere.sca. 
ServiceRuntimeException SourceId:com.ibm.websphere.sca.ServiceManager.
create ProbeId:55 
com.ibm.websphere.sca.ServiceRuntimeException: SCA Container is 
disabled because WPS profile is not set 
at com.ibm.ws.sca.internal.container.impl.ContainerImpl.start (ContainerImpl.java:423) at com.ibm.ws.sca.internal.manager.impl.ServiceManagerImpl.<init> 
(ServiceManagerImpl.java:68) 
at java.lang.J9VMInternals.newInstanceImpl(Native Method) 
at java.lang.Class.newInstance(Class.java:1328) 

The SystemOut.log file shows:
[5/10/11 18:01:08:669 CEST] 00000000 WBICheckServe W PMWC0001W: The
WebSphere integration server functionality is disabled because the 
following integration server configuration file cannot be found: 
server-wbi.xml. 
[5/10/11 18:01:09:986 CEST] 00000000 BPCCheckServe W PMWC0001W: 
WebSphere Business Process Choreographer functionality is disabled due 
to missing integration server config file: server-bpc.xml 


CAUSE
The SCA service manager running as part of the WPS client on WebSphere Portal cannot find the file that indicates that a client installation of WebSphere Process Server is present because the augmentation process does not copy the file to the correct location. The name of the XML file in the SystemOut.log file may be misleading as the missing file is the configuration information for the core WebSphere Process Server (client and server): "server-core.xml". This file is not found and most of the integration server client functionality is disabled.


ENVIRONMENT
The environment is a cross-cell scenario including WebSphere Process Server and WebSphere Portal. More information about the setup can be found here: 

http://www.ibm.com/developerworks/websphere/zones/portal/proddoc/dw-w-integratewps/ [http://www.ibm.com/developerworks/websphere/zones/portal/proddoc/dw-w-integratewps/]


RESOLVING THE PROBLEM
1. Do NOT copy the sca.jar to <any> (like <Portal_root>/shared/app folder) location if you get a NoClassDefFoundError. 


2. Copy the server-core.xml from the profile templates folder to the WebSphere_Portal 
folder at <Profile_root>\config\cells\<cellname>\nodes\<nodename>\servers
For example:
/<process_server_root>/profileTemplates/default.wbicore/documents/config/templates/ servertypes/APPLICATION_SERVER/servers/default 
to 
/<portal_server_root>/profiles/wp_profile/config/cells/portal/nodes/portal/servers/WebSphere_Portal

3. Restart WebSphere Portal and WebSphere Process Server. 

 


Cross reference information Segment Product Component Platform Version Edition Organizational Productivity- Portals & Collaboration WebSphere Portal General Linux 7.0 
PRODUCT ALIAS/SYNONYM
 WPS

---

[S2] (swg21597795.txt, CAUSE)
Title: IBM Integration Designer does not support connection to managed WebSphere Application Server network deployment environment as process server test environment server - United States

Text:
iid; integration designer; connect; managed ND; WAS; WPS; test environment TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 IBM Integration Designer (IID) does not support connection to a managed WebSphere Application Server network deployment environment as the process server test environment. It can, however support connection to an umanaged, stand-alone WebSphere Application Server network deployment environment as the Process Center. 

SYMPTOM
The following error occurs when you add a managed Process Server V7.5.1 to IBM Integration Designer as the process server test environment server in the Servers view: 


An error occurred during publishing: Could not publish to the server.


CAUSE
A managed (federated) WebSphere Application Server network deployment environment is not supported as a process server test environment. It can only support unmanaged (stand-alone) WebSphere Application Server network deployment.


ENVIRONMENT
IBM Integration Designer V7.5 and IBM Integration Designer V7.5.1



RESOLVING THE PROBLEM
This is a limitation in Rational Application Developer (RAD), which is the base for IBM Integration Designer. RAD does not support connections to the deployment manager as the process server test environment, and it does not support publishing to clusters or federated nodes. There is, however support for unmanaged (stand-alone) WebSphere Application Server network deployment; so you can test, run, and debug applications from the workbench to an unmanaged application server. As a result you may need a separate unmanaged node to be your UTE ENV.

For more information refer to the link below:
http://publib.boulder.ibm.com/infocenter/radhelp/v8/topic/com.ibm.servertools.doc/topics/cwover.html [http://publib.boulder.ibm.com/infocenter/radhelp/v8/topic/com.ibm.servertools.doc/topics/cwover.html]

RELATED INFORMATION
#A simplified Chinese translation is available [http://www.ibm.com/support/docview.wss?uid=swg21618919]

---

[S3] (swg21662337.txt, CAUSE)
Title: IBM A "FFDC: java.io.FileNotFoundException server-core.xml" exception occurs for IBM Business Process Manager (BPM) and the system cannot find the specified file - United States

Text:
SCA; FFDC; java.io.FileNotFoundException; server-core.xml TECHNOTE (TROUBLESHOOTING)

THIS DOCUMENT APPLIES ONLY TO THE FOLLOWING LANGUAGE VERSION(S):
 US English 

PROBLEM(ABSTRACT)
 For IBM Business Process Manager V8.5, an FFDC file is generated on the IBM Business Process Manager application target cluster. The FFDC file states that the system cannot find the server-core.xml file. 

SYMPTOM
A FFDC file is generated and the FileNotFoundException exception for the server-core.xml file is logged in the SystemOut.log file of the application target cluster. You might see the following messages: 

java.io.FileNotFoundException: C:\Program Files\IBM\WebSphere\ESB\profiles\Dmgr01\config\cells\bonbonCell01\nodes\
bonbonCellManager01\servers\dmgr\server-core.xml (The system cannot find
the file specified.)
at java.io.FileInputStream.<init>(FileInputStream.java:124)
at
org.eclipse.emf.ecore.resource.impl.URIConverterImpl.createFileInputStre
am(URIConverterImpl.java:469)
at
org.eclipse.emf.ecore.resource.impl.URIConverterImpl.createInputStream(U
RIConverterImpl.java:431)
at
org.eclipse.emf.ecore.resource.impl.ResourceImpl.load(ResourceImpl.java:
897)
at
org.eclipse.wst.common.internal.emf.resource.CompatibilityXMIResourceImp
l.load(CompatibilityXMIResourceImpl.java:259)
at
com.ibm.websphere.resource.WASResourceImpl.load(WASResourceImpl.java:286)
...

Note: The path to the server-core.xml file depends on the profile name and location. Thus, the text might differ from the previous messages. This error message does not have any impact on the system. You can safely ignore it.


CAUSE
A possible reason for this behavior is the Service Component Architecture (SCA) feature is not available after the creation of a deployment environment. The following points are an example scenario: 

 * A deployment manager profile and a node profile are generated. However, no other configuration changes were applied. 
 * An Advanced Deployment Environment for IBM Business Process Manager is being configured. This configuration also includes the SCA capability. 
 * At this point of time, the SCA capability must be available. However, it is not available until you restart the servers. 

Therefore, the FileNotFoundException error might be logged together with a generation of a related FFDC file because the SCA capability is not yet available. 
DIAGNOSING THE PROBLEM
An error is seen in the SystemOut.log file of the application target cluster.



RESOLVING THE PROBLEM
You can ignore the FFDC file as it does not have any impact.

 

PRODUCT ALIAS/SYNONYM
 BPM

---

[S4] (swg21672885.txt, CAUSE)
Title: IBM The bootstrapProcessServerData command returns a null pointer exception when configuring an IBM Business Process Manager (BPM) Advanced-only deployment environment - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 The bootstrapProcessServerData command aborts with a NullPointerException message in the wsadmin.traceout file when it is run for an IBM Business Process Manager Advanced-only deployment environment. 

SYMPTOM
The following exception is logged in the wsadmin.traceout file: 

WASX7015E: Exception running command:
"AdminTask.bootstrapProcessServerData(['-clusterName','AppCluster'])"; exception information:
java.lang.NullPointerException: java.lang.NullPointerException

[date / time] 00000001 AbstractShell E WASX7120E: Diagnostic information from exception with text "java.lang.NullPointerException: java.lang.NullPointerException" follows:
java.lang.NullPointerException
at com.ibm.bpm.bootstrap.BootstrapProcessServerDataHelper.determineClusterMember(BootstrapProcessServerDataHelper.java:828)
at com.ibm.bpm.bootstrap.BootstrapProcessServerDataHelper.init(BootstrapProcessServerDataHelper.java:135)
at com.ibm.bpm.bootstrap.BootstrapProcessServerDataHelper.bootstrapData(BootstrapProcessServerDataHelper.java:213)
at com.ibm.bpm.bootstrap.BootstrapHelper.execute(BootstrapHelper.java:91)
at com.ibm.websphere.management.async.client.AsyncCommandClient.execute(AsyncCommandClient.java:177)
at com.ibm.ws.scripting.adminCommand.AdminCmdController.executeCmd(AdminCmdController.java:1876)
at com.ibm.ws.scripting.adminCommand.AdminCmdController.processCmd(AdminCmdController.java:317)
at com.ibm.ws.scripting.adminCommand.AdminCmdProxyHandler.invoke(AdminCmdProxyHandler.java:92)
at com.ibm.ws.scripting.adminCommand.AdminCmdProxyBase.__method4(AdminCmdProxyBase.java:58)
at com.ibm.ws.scripting.adminCommand.AdminTask.bootstrapProcessServerData(Unknown Source)
at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:39)
at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:25)
at java.lang.reflect.Method.invoke(Method.java:597)
at org.python.core.PyReflectedFunction.__call__(PyReflectedFunction.java)
at org.python.core.PyMethod.__call__(PyMethod.java)
at org.python.core.PyObject.__call__(PyObject.java)
at org.python.core.PyInstance.invoke(PyInstance.java) 


CAUSE
An IBM Business Process Manager Advanced-only deployment environment is configured for deploying Business Process Choreographer and SCA modules. This configuration is equivalent to a WebSphere Process Server configuration and does not contain the IBM Business Process Manager Standard components. There is no need to run the bootstrapProcessServerData command for an IBM Business Process Manager Advanced-only deployment environment.



RESOLVING THE PROBLEM
The bootstrapProcessServerData command is not required for an IBM Business Process Manager Advanced-only deployment environment.

RELATED INFORMATION
#BPM deployment options [http://pic.dhe.ibm.com/infocenter/dmndhelp/v8r5m0/index.jsp?topic=%2Fcom.ibm.wbpm.imuc.doc%2Ftopics%2Fcpln_info_detype.html]


 

PRODUCT ALIAS/SYNONYM
 BPM

---

[S5] (swg22012426.txt, CAUSE)
Title: IBM Installing IBM Integration Designer V8.5.7 with a test environment fails to create the  profile - United States

Text:
 TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 When you install IBM Integration Designer version 8.5.7 from the launchpad with an IBM Business Process Manager (BPM) unit test environment (UTE), the installation fails to create the test profile. 

SYMPTOM
You see errors similar to the following entries in the BPMConfig.log file:
[11/20/17 17:22:42:440 IST] 00000001 J2eeHelper < com.ibm.bpm.config.util.ws.J2eeHelper getJarFileVersion RETURN BPM8600 [20170922-050820.0] 

...
[11/20/17 17:23:15:736 IST] 00000001 BPMConfig E com.ibm.bpm.config.BPMConfig main CWMCB0003E: A profile was not created for qbpmaps. com.ibm.bpm.config.util.ConfigException: CWMCB0003E: A profile was not created for qbpmaps.


CAUSE
In the 8.5.7 launchpad, by default, Use your support account to include updates with the installation is selected on the Installation Summary page. When you enter your user name and password, the latest updates are loaded automatically and your IBM BPM test installation is updated to V8.6, which requires Java 8.


RESOLVING THE PROBLEM
To avoid this problem, make sure that the Use your support account to include updates with the installation check box on the Installation Summary page is not checked. 

If you have installed and found this problem, you have two options: 

 1. To revert to IBM BPM V8.5.7:  1. Uninstall IBM BPM using the Installation Manager. 
     2. Run the installation again making sure that the Use your support account to include updates with the installation check box on the Installation Summary page is not checked.
    
    
 2. To stay on IBM BPM V8.6:  1. Download and install a separate IBM JDK version 8. 
     2. Switch your runtime JDK to version 8, following the instructions in Switching the edition of Java used in IBM BPM [https://www.ibm.com/support/knowledgecenter/SSFPJS_8.6.0/com.ibm.wbpm.imuc.doc/topics/tswitchjavaversion.html]. 
     3. Create your test profile, following the instructions in Creating and configuring the test environment profile using BPMConfig [https://www.ibm.com/support/knowledgecenter/en/SSFPJS_8.6.0/com.ibm.wbpm.wid.imuc.doc/topics/bpmcfg_create_wte.html].
    
    



Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Business Process Manager Standard Installation / Configuration AIX, Linux, Windows 8.5.7 Business Integration IBM Business Process Manager Express Installation / Configuration Linux, Windows 8.5.7 
PRODUCT ALIAS/SYNONYM
 IBM BPM
IBM IID

---

[S6] (swg1JR56234.txt, Overview)
Title: IBM JR56234: SERVER VALIDATION DOES NOT CONSIDER LOGIN CONFIGURATION PROPERTIES FROM DEPLOYMENT DESCRIPTOR FILES - United States

Text:
  DIRECT LINKS TO FIXES
8.5.7.0-WS-IID-IFJR56232 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Integration+Designer&fixids=8.5.7.0-WS-IID-IFJR56232&source=SAR]
8.5.0.1-WS-IID-IFJR56232 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Integration+Designer&fixids=8.5.0.1-WS-IID-IFJR56232&source=SAR]
8.5.0.1-WS-BPM-IFJR56234 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Advanced&fixids=8.5.0.1-WS-BPM-IFJR56234&source=SAR]
bpm.8570.cf2016.09.delta.repository.2of2 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=bpm.8570.cf2016.09.delta.repository.2of2&source=SAR]
bpm.8570.cf2016.09.delta.repository.1of2 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=bpm.8570.cf2016.09.delta.repository.1of2&source=SAR]
Downloading IBM Business Process Manager V8.5.7 Cumulative Fix 2016.09 [http://www-01.ibm.com/support/docview.wss?uid=swg24042580]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Interim fix JR56232 [http://www-01.ibm.com/support/docview.wss?uid=swg1JR56232] adds new function in the Deployment editor
   in IBM Integration Designer to allow login configuration to be
   specified for a web service export. However, the server
   validation for installing an application and the serviceDeploy
   tool do not recognize these new properties, preventing the
   application from installing.
   
   PRODUCTS AFFECTED
   IBM Business Process Manager Advanced
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  No additional information is available.
   
   
    
   
   

PROBLEM CONCLUSION
 *  A fix is available for IBM Business Process Manager V8.5.0.1
   that updates the server validation to recognize the login
   configuration deployment descriptor properties generated from
   Integration Designer.
   
   On Fix Central (http://www.ibm.com/support/fixcentral), search
   for JR56234:
   
       1. Select IBM Business Process Manager with your edition
   from the product selector, the installed version to the fix pack
   level, and your platform, and then click Continue.
       2. Select APAR or SPR, enter JR56234, and click Continue.
   
   When you download fix packages, ensure that you also download
   the readme file for each fix. Review each readme file for
   additional installation instructions and information about the
   fix.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR56234
   
   
 * REPORTED COMPONENT NAME
   BPM ADVANCED
   
   
 * REPORTED COMPONENT ID
   5725C9400
   
   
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
   2016-06-30
   
   
 * CLOSED DATE
   2016-09-30
   
   
 * LAST MODIFIED DATE
   2016-09-30
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   BPM ADVANCED
   
   
 * FIXED COMPONENT ID
   5725C9400
   
   

APPLICABLE COMPONENT LEVELS
 * R850 PSY
   UP
   
   
 * R857 PSY
   UP
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_25

**Question:** Need support info for ITCAM and WAS 8.5.5.x monitoring

What ITCAM for AD/WAS versions and maintenance levels support monitoring of WAS 8.5.5.x?


**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

**Response B:**
Based on the provided excerpts, the following ITCAM for WAS version and maintenance level supports monitoring of WebSphere Application Server 8.5.5.x:

- **ITCAM for WebSphere Application Server v7.2 with maintenance level 7.2.0.0-TIV-ITCAMAD_WS-IF0005** (based on Data Collector 7.2.0.0.10) is recommended for monitoring a mixed set of WAS instances, including versions 7.x, 8.x, and 8.5.x [S1]. Since 8.5.5.x is a subset of 8.5.x, this maintenance level supports monitoring of WAS 8.5.5.x.
- The base v7.2 GA version is not recommended; the best practice is to install the latest maintenance (IF0005) directly [S1].
- ITCAM for WAS is available only as a download for WAS V8.5, not as part of the WAS product [S2].

No specific ITCAM for Application Diagnostics (AD) version or maintenance level is identified in the provided excerpts as supporting WAS 8.5.5.x.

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

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

## P27_26

**Question:** Can CMS certificates be created with a keysize greater than 1024?

We are trying to determine if a keysize can be greater than 1024. Any insight would be appreciated. 

**Response A:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question. They discuss various certificate key length issues (e.g., SSL certificates, DSA/DH key lengths, and browser certificate key sizes) but do not mention CMS certificates specifically. Therefore, we cannot determine from the provided excerpts whether CMS certificates can be created with a keysize greater than 1024.

**Response B:**
INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information to answer this question for the exact product, component, version, or error/stack trace asked.

<details><summary>Exact Packed Source Excerpts (SHA-256: `ad95f919f9ff171e…`)</summary>

```text
<untrusted_source_excerpts>
[S1] (swg1PK89833.txt, Overview)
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

[S3] (swg1PQ31824.txt, Overview)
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

[S4] (swg21421977.txt, CAUSE)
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

[S5] (swg1PM53986.txt, Overview)
Title: IBM PM53986: NEW FUNCTION IN SUPPORT OF LATEST NIST PUBLISHED RECOMMENDATIONS FOR STRONGER CRYPTOGRAPHIC KEYS - United States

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
 *  This defect will be fixed in:
   6.0.0 SR10
   6.0.1 SR1
   7.0.0 SR1
   
   
   Default key lengths have been increased for the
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
   PM53986
   
   
 * REPORTED COMPONENT NAME
   JAVA Z/OS 64
   
   
 * REPORTED COMPONENT ID
   620700104
   
   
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
   2012-03-17
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   JAVA Z/OS 64
   
   
 * FIXED COMPONENT ID
   620700104
   
   

APPLICABLE COMPONENT LEVELS
 * R600 PSN
   UP
   
   
 * R601 PSN
   UP
   
   
 * R700 PSN
   UP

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

---

[S7] (swg21613994.txt, CAUSE)
Title: IBM Cannot open session with Domino over SSL after Windows update - United States

Text:
KB2661254; security update; nonsecurity update TECHNOTE (TROUBLESHOOTING)

PROBLEM
Windows update 2661254 ("Update For Minimum Certificate Key Length") prevents starting an SSL session if the key length is less than 1024 bytes. This removes the ability to establish an SSL session with a Domino server whose SSL key size is less than 1024 bytes over Internet Explorer, and potentially other Microsoft software products as well.

SYMPTOM
Connections to Domino servers from Internet Explorer will fail when the SSL handshake takes place on the session, as the Windows workstation will make a connection over SSL to a server whose SSL key is less than 1024 bytes. An error page may display in Internet Explorer when this occurs, or the connection to the server may appear to never complete.


CAUSE
For more information on the update, see http://technet.microsoft.com/en-us/security/advisory/2661254 [http://technet.microsoft.com/en-us/security/advisory/2661254]

RESOLVING THE PROBLEM
The keyfile of the server should be updated to provide a key size of 1024 bytes or greater. As the size of an existing key cannot be modified, a new keyfile will need to be created on a server whose existing key size is less than 1024 bytes. 

To create keyrings and certificates for Domino servers, see: 

 *  Generating a SHA-2 Keyring file [http://www.lotus.com/ldd/dominowiki.nsf/dx/Domino_keyring] 
   Generating a keyring file with a self-signed SHA-2 cert using OpenSSL and kyrtool [http://www.lotus.com/ldd/dominowiki.nsf/dx/Self-signed_SHA-2_with_OpenSSL_and_kyrtool] 
   Generating a keyring file with a third party CA SHA-2 cert using OpenSSL and kyrtool [http://www.lotus.com/ldd/dominowiki.nsf/dx/3rd_Party_SHA-2_with_OpenSSL_and_kyrtool] 
   Installing and Running the Domino keyring tool [http://www.lotus.com/ldd/dominowiki.nsf/dx/kyrtool]
</untrusted_source_excerpts>
```
</details>

**Review:** Winner `[ ] A  [ ] B  [ ] tie_good  [ ] tie_bad` | Unsupported in A? `[ ] Yes [ ] No` | Unsupported in B? `[ ] Yes [ ] No` | Notes: ___

---

