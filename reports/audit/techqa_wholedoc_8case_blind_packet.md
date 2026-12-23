# Blinded Evidence Review Packet — 8 TechQA Whole-Doc Cases

**Instructions for reviewer:**
- This packet contains **only** the original question and the **exact verbatim packed context** supplied to the system's sufficiency gate.
- Benchmark labels, reference answers, gate probabilities, gate decisions, separate corpus extracts, and generated responses are **excluded**.
- Items are shuffled under neutral IDs (`EC_01`–`EC_08`). The ID mapping is stored separately under restricted `.review_keys/`.
- For each item, judge **strictly from the supplied excerpts** whether they contain enough information to answer the exact product, component, version, and error/issue asked:
  - `sufficient` — supplied excerpts directly answer the question.
  - `partial` — supplied excerpts address part of the question or omit a key required cause/fix/detail.
  - `insufficient` — supplied excerpts do not answer the exact question asked (e.g., different product/version/stack trace or symptom only).
  - `ambiguous` — question itself lacks key details or excerpts conflict without identifying which applies.

---

## `EC_01`

### Question
```text
Why is OCR is putting multiple lines on one line?

I am running an APT application, and multiple detail lines are getting put on a single line within my .TXT file.  Is there something I can do about this? 
```

### Exact Supplied Evidence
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
- Sufficiency: `[ ] sufficient`  `[ ] partial`  `[ ] insufficient`  `[ ] ambiguous`
- Supporting `[S#]` marker(s) & exact short quote: `______________________________`
- Notes: `______________________________`

---

## `EC_02`

### Question
```text
Error when using profilePath parameter with BPMConfig to create a profile

When creating a profile using the BPMConfig command and the -profilePath parameter to define a custom directory to store the profile data, the creation fails with the following error message if the directory already exists (even if it is empty):
com.ibm.bpm.config.BPMConfig.main(): The profile path <profile_path> must not exist. com.ibm.bpm.config.util.ConfigException: The profile path <profile_path> must not exist. at com.ibm.bpm.config.BPMConfig.createDmgrProfile(BPMConfig.java:1833) at com.ibm.bpm.config.BPMConfig.configureDeploymentEnvironment(BPMConfig.java:6
...
```

### Exact Supplied Evidence
````text
<untrusted_source_excerpts>
[S1] (swg1JR51714.txt, Overview)
Title: IBM JR51714: YOU RECEIVE 'THE PROFILE PATH MUST NOT EXIST' ERROR MESSAGE WHEN YOU TRY TO CREATE A PROFILE BY USING BPMCONFIG AND THE - United States

Text:
  DIRECT LINKS TO FIXES
8.5.5.0-WS-BPM-IFJR51714 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=8.5.5.0-WS-BPM-IFJR51714&source=SAR]
Version 8.5 Refresh Pack 6 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24039185]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  When you create a profile by using the BPMConfig command and
   the profile path already exists, the validation fails with the
   following error message even if the directory is empty:
   
   com.ibm.bpm.config.BPMConfig.main(): The profile path
   <profilePath> must not exist.
   com.ibm.bpm.config.util.ConfigException: The profile path
   <profilePath> must not exist.
    at
   com.ibm.bpm.config.BPMConfig.createDmgrProfile(BPMConfig.java:18
   33)
    at
   com.ibm.bpm.config.BPMConfig.configureDeploymentEnvironment(BPMC
   onfig.java:660)
    at
   com.ibm.bpm.config.BPMConfig$Actions.createDe(BPMConfig.java:397
   8)
    at
   com.ibm.bpm.config.cli.CreateAction.runInner(CreateAction.java:1
   37)
    at
   com.ibm.bpm.config.cli.AbstractConfigAction.run(AbstractConfigAc
   tion.java:127)
    at
   com.ibm.bpm.config.cli.CreateAction.run(CreateAction.java:33)
    at com.ibm.bpm.config.BPMConfig.main(BPMConfig.java:272)
    ...
   
   
    
   
   

LOCAL FIX
 *  Use a non-existing profile path with the BPMConfig command if
   you want to set a custom directory for the profile data. For
   instance, specify a profile path to the parent directory which
   will then contain the subdirectories of the profiles.
   
   
    
   
   

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  IBM Business Process Manager (BPM)          *
   *                  Advanced                                    *
   ****************************************************************
   * PROBLEM DESCRIPTION: When you create a profile by using      *
   *                      the BPMConfig command and the profile   *
   *                      path already exists, the validation     *
   *                      fails with the following error          *
   *                      message even if the directory is        *
   *                      empty:                                  *
   *                      com.ibm.bpm.config.BPMConfig.main():    *
   *                      The profile path <profilePath> must     *
   *                      not exist.                              *
   *                      com.ibm.bpm.config.util.ConfigException *
   *                      : The profile path <profilePath> must   *
   *                      not exist.                              *
   *                      at                                      *
   *                      com.ibm.bpm.config.BPMConfig.createDmgr *
   *                      Profile(BPMConfig.java:1833)            *
   *                      at                                      *
   *                      com.ibm.bpm.config.BPMConfig.configureD *
   *                      eploymentEnvironment(BPMConfig.java:660 *
   *                      )                                       *
   *                      at                                      *
   *                      com.ibm.bpm.config.BPMConfig$Actions.cr *
   *                      eateDe(BPMConfig.java:3978)             *
   *                      at                                      *
   *                      com.ibm.bpm.config.cli.CreateAction.run *
   *                      Inner(CreateAction.java:137)            *
   *                      at                                      *
   *                      com.ibm.bpm.config.cli.AbstractConfigAc *
   *                      tion.run(AbstractConfigAction.java:127) *
   *                      at                                      *
   *                      com.ibm.bpm.config.cli.CreateAction.run *
   *                      (CreateAction.java:33)                  *
   *                      at                                      *
   *                      com.ibm.bpm.config.BPMConfig.main(BPMCo *
   *                      nfig.java:272)                          *
   *                      ...                                     *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   You can create a profile only when the profileHome folder does
   not exist.
   
   
    
   
   

PROBLEM CONCLUSION
 *  A fix is available for IBM BPM V8.5.5.0 that allows you to
   create profiles under an existing directory that is empty.
   
   On Fix Central (http://www.ibm.com/support/fixcentral), search
   for JR51714:
   
   1. Select IBM Business Process Manager with your edition from
   the product selector, the installed version to the fix pack
   level, and your platform, and then click Continue.
   2. Select APAR or SPR, enter JR51714 , and click Continue.
   
   When you download fix packages, ensure that you also download
   the readme file for each fix. Review each readme file for
   additional installation instructions and information about the
   fix.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR51714
   
   
 * REPORTED COMPONENT NAME
   BPM ADVANCED
   
   
 * REPORTED COMPONENT ID
   5725C9400
   
   
 * REPORTED RELEASE
   855
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2014-11-06
   
   
 * CLOSED DATE
   2014-12-11
   
   
 * LAST MODIFIED DATE
   2014-12-11
   
   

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

[S2] (swg1JR47785.txt, Overview)
Title: IBM JR47785: DOC BPMCONFIG COMMAND SAMPLES DOES NOT CONTAIN PROFILE PATH PROPERTY - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  Sample configuration properties files for use with the
   BPMConfig command does not contain profile path property
   
   Please add the following properties
   
   bpm.dmgr.profilePath=/usr/IBM/bpm85/profiles/Dmgr1
   bpm.de.node.1.profilePath=/usr/WebSphere/profiles/CustomProfile1
   
   Ref Location :
   http://pic.dhe.ibm.com/infocenter/dmndhelp/v8r5m0/topic/com.ibm. [http://pic.dhe.ibm.com/infocenter/dmndhelp/v8r5m0/topic/com.ibm.]
   wbpm.imuc.doc/topics/samplecfgprops.html#sampleconfigurationprop
   ertiesfiles__tab-4
   
   
    
   
   

LOCAL FIX
 *  N/A
   
   
    
   
   

PROBLEM SUMMARY
 *  Sample configuration properties files for use with the BPMConfig
    command does not contain profile path property
   
   
    
   
   

PROBLEM CONCLUSION
 *  InfoCenter was updated to include missing information.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR47785
   
   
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
   2013-09-13
   
   
 * CLOSED DATE
   2013-09-27
   
   
 * LAST MODIFIED DATE
   2013-09-27
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION

APPLICABLE COMPONENT LEVELS

---

[S3] (swg1JR53173.txt, Overview)
Title: IBM JR53173: BPMCONFIG -CREATE COMMAND DOES NOT RECOGNIZE THE PROFILE THAT WAS CREATED UNDER A NON DEFAULT LOCATION - United States

Text:
  DIRECT LINKS TO FIXES
bpm.8560.cf1.delta.repository.2 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=bpm.8560.cf1.delta.repository.2&source=SAR]
bpm.8560.cf1.delta.repository.1 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=bpm.8560.cf1.delta.repository.1&source=SAR]
8.5.6.0-WS-BPM-IFJR53173 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FWebSphere%2FIBM+Business+Process+Manager+Standard&fixids=8.5.6.0-WS-BPM-IFJR53173&source=SAR]
Version 8.5 Refresh Pack 7 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24041575]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.

ERROR DESCRIPTION
 *  When you create the IBM Business Process Manager (BPM)
   profiles either by using the manageprofiles command or the
   profile management tool (PMT) GUI, select a non-default
   location (that is, a location other than
   <install_root>/profiles/<profileName>) for the profile, and
   run the BPMConfig -create command to configure the IBM BPM
   deployment environment but do not specify the
   bpm.dmgr.profilePath and bpm.de.node.#.profilePath properties
   in the input configuration properties file, the BPMConfig
   command stops with an error similar to the following error:
   
    CWMCB0003E: A profile was not created for DmgrProfile2.
   
   The BPMConfig log file contains a validation error similar to
   the following validation error:
   
       profileName: DmgrProfile2 is already in use. Specify
   another name.

LOCAL FIX
 *  You can workaround the problem by specifying theprofile  path
   in the deployment.properties file
   
   For Deployment manager use indicate your Dmgr iprofile path
   bpm.dmgr.installPath=/IBM/BPM855/
   bpm.dmgr.profilePath=/IBM/Profiles/myDmgr
   
   For customNode
   bpm.de.node.1.installPath=/IBM/BPM855/
   bpm.de.node.1.profilePath=/IBM/Profiles/MyCustomProfile1

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  IBM BPM Advanced                            *
   *                  IBM BPM Standard                            *
   *                  IBM BPM Express                             *
   ****************************************************************
   * PROBLEM DESCRIPTION: When you create the IBM Business        *
   *                      Process                                 *
   *                      Manager (BPM) profiles either by        *
   *                      using the                               *
   *                      manageprofiles command or the profile   *
   *                      management tool (PMT) GUI, select a     *
   *                      non-default location (that is, a        *
   *                      location                                *
   *                      other than                              *
   *                      <install_root>/profiles/<profileName>)  *
   *                      for                                     *
   *                      the profile, and run the BPMConfig      *
   *                      -create                                 *
   *                      command to configure the IBM BPM        *
   *                      deployment environment but do not       *
   *                      specify                                 *
   *                      the bpm.dmgr.profilePath and            *
   *                      bpm.de.node.#.profilePath properties    *
   *                      in                                      *
   *                      the input configuration properties      *
   *                      file,                                   *
   *                      the BPMConfig command stops with an     *
   *                      error                                   *
   *                      similar to the following error:         *
   *                      CWMCB0003E: A profile was not           *
   *                      created for                             *
   *                      DmgrProfile2.                           *
   *                      The BPMConfig log file contains a       *
   *                      validation error similar to the         *
   *                      following                               *
   *                      validation error:                       *
   *                      profileName: DmgrProfile2 is            *
   *                      already                                 *
   *                      in use. Specify another name.           *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   When the bpm.dmgr.profilePath and the bpm.node.#.profilePath
   properties are omitted from the input configuration properties
   file for the BPMConfig command, these properties start with
   the corresponding default profile location, which is
   <bpm.dmgr.installPath>/profiles/<bpm.dmgr.profileName> for the
   deployment manager profile and
   <bpm.node.#.installPath>/profiles/<bpm.node.#.profileName> for
   the managed node profiles. If a profile already exists at a
   non-default location, the profile is not found and the
   BPMConfig command tries to create the profile, which leads to
   an error.

---

[S4] (swg1JR47760.txt, Overview)
Title: IBM JR47760: DOC - NO WAY TO CREATE PROFILE IN A NON-STANDARD LOCATIOON USING THE BPMCONFIG COMMAND. - United States

Text:
  A FIX IS AVAILABLE
Version 8.5.0 Fix Pack 1 for the IBM Business Process Manager products [http://www-01.ibm.com/support/docview.wss?uid=swg24035702]


SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS DOCUMENTATION ERROR.
    
   
   

ERROR DESCRIPTION
 *  BPMConfig command, used to create profiles in BPM 8.5, takes in
   a .properties file that contains various property-value pairs
   that BPMConfig command accepts. One such property is
   "profilePath" that, if set, defines the location where a
   particular profile should be created. This property is
   essential if users wish to create profiles in non-standard
   locations. The documentation for BPM 8.5 does not properly
   document this property.
   
   PRODUCTS AFFECTED
   IBM Business Process Manager (BPM) Advanced
   IBM BPM Standard
   IBM BPM Express
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  No additional information is available.
   
   
    
   
   

PROBLEM CONCLUSION
 *  The content will be updated the next time the documentation is
   refreshed.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   JR47760
   
   
 * REPORTED COMPONENT NAME
   BPM ADVANCED
   
   
 * REPORTED COMPONENT ID
   5725C9400
   
   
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
   2013-09-11
   
   
 * CLOSED DATE
   2014-11-17
   
   
 * LAST MODIFIED DATE
   2014-11-17
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION

APPLICABLE COMPONENT LEVELS

---

[S5] (swg21649807.txt, ANSWER)
Title: IBM Specifying the profile path in the BPMConfig properties file for IBM Business Process Manager (BPM) - United States

Text:
BPMConfig; profile; path; directory TECHNOTE (FAQ)

QUESTION
 How do you specify the profile path in the configuration properties file for IBM Business Process Manager so you can use it with the BPMConfig command? 

ANSWER
Note: The information that is contained in this document has been moved to dW Answers at this location [https://developer.ibm.com/answers/questions/171346/how-do-you-specify-the-profile-path-with-bpmconfig.html]. The new format will allow you to ask questions of the community to better understand the information. This technote will be archived in 60 days. Please bookmark the new location.

You can use the following property names: 

 * For a Deployment Manager profile: bpm.dmgr.profilePath 
 * For a Custom profile: bpm.de.node.#.profilePath


For example: 
bpm.dmgr.profilePath=/usr/IBM/bpm85/profiles/DmgrProfile 
bpm.de.node.1.profilePath=c:\\Program Files\\WebSphere\\profiles\\MyCustomProfile1  

For Microsoft Windows, you can use double backslashes or forward slashes. For example: 

bpm.de.node.1.profilePath=c:/Program Files/WebSphere/profiles/MyCustomProfile1 

 

Note: If you are creating the profile makes sure a profilePath value does not exist. The parent directory of the profile path should exist and the user should have write privileges to create a new directory. 


For example, if you want to create a profile under the /usr/BPM850profiles/myProfile directory. Create the/usr/BPM850profiles directory, but do not create the /usr/BPM850profiles/myProfile directory.

RELATED INFORMATION
 BPMConfig command: sample configuration properties file [http://www.ibm.com/support/knowledgecenter/SSFTDH_8.5.0/com.ibm.wbpm.imuc.doc/topics/samplecfgprops.html]


 


Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Business Process Manager Advanced Installation / Configuration AIX, Linux, Linux zSeries, Solaris, Windows 8.5 
PRODUCT ALIAS/SYNONYM
 BPM

---

[S6] (swg1PK60373.txt, Overview)
Title: IBM PK60373: WHEN AUGMENTING THE ND PROFILE AT THE COMMAND LINE, IF A USER PASSES -PROFILEPATH ARGUMENT, THE PROFILE AUGMENTATION WILL FAIL - United States

Text:
 SUBSCRIBE
You can track all active APARs for this component.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  When augmenting the ND profile at the command line, if a user
   passes -profilePath argument, the profile augmentation will fail
   
   
    
   
   

LOCAL FIX

PROBLEM SUMMARY
 *  ****************************************************************
   * USERS AFFECTED:  All users of WebSphere Application Server   *
   *                  V6.1 Feature Pack for Web Services          *
   ****************************************************************
   * PROBLEM DESCRIPTION: Profile Augmentation Fails when         *
   *                      Augmenting the Network Deployment       *
   *                      Profile with the -profilePath Argument  *
   ****************************************************************
   * RECOMMENDATION:                                              *
   ****************************************************************
   When you specify the -profilePath argument during profile
   augmentation, the profile augmentation fails with a
   java.lang.IllegalArgumentException.
   
   There is a profilePathNotFound flag that is erroneously set
   when the -profilePath argument is used, which causes one of
   the ant tasks to not run one of the python scripts that should
   have created a log file.  Then the ant task attempts to set
   the wsadmin.output to the contents of the missing log file,
   which results in the java.lang.IllegalArgumentException.
   
   
    
   
   

PROBLEM CONCLUSION
 *  The ant task was updated to no longer set the
   profilePathNotFound flag, and subsequently no longer check
   for that flag when determining whether to run the python
   script that results in creating the log file.
   
   The fix for this APAR is currently targeted for inclusion in
   fix pack 6.1.0.17 for the Feature Pack for web services.
   Please refer to the Recommended Updates page for delivery
   information:
   http://www.ibm.com/support/docview.wss?rs=180&uid=swg27004980 [http://www.ibm.com/support/docview.wss?rs=180&uid=swg27004980]
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   PK60373
   
   
 * REPORTED COMPONENT NAME
   WEBSERVIC FEATU
   
   
 * REPORTED COMPONENT ID
   5724J0850
   
   
 * REPORTED RELEASE
   610
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt
   
   
 * SUBMITTED DATE
   2008-02-01
   
   
 * CLOSED DATE
   2008-05-21
   
   
 * LAST MODIFIED DATE
   2008-05-21
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   WEBSERVIC FEATU
   
   
 * FIXED COMPONENT ID
   5724J0850
   
   

APPLICABLE COMPONENT LEVELS
 * R610 PSY
   UP
</untrusted_source_excerpts>
````

### Reviewer Rating
- Sufficiency: `[ ] sufficient`  `[ ] partial`  `[ ] insufficient`  `[ ] ambiguous`
- Supporting `[S#]` marker(s) & exact short quote: `______________________________`
- Notes: `______________________________`

---

## `EC_03`

### Question
```text
Rules view statistics shows no statistics



We converted the single RulesMgrSvr in a cluster and added a second RulesMgrSvr member on another node.

The rules console on the first node works fine.

On the second member view statistics fails, no statistics or error messages are shown
```

### Exact Supplied Evidence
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
- Sufficiency: `[ ] sufficient`  `[ ] partial`  `[ ] insufficient`  `[ ] ambiguous`
- Supporting `[S#]` marker(s) & exact short quote: `______________________________`
- Notes: `______________________________`

---

## `EC_04`

### Question
```text
Unable to view batches in DotEdit



Hi all,

Is there any limitation to view batches in Dot Edit client application, because I am unable to see batches with QID more than 1119.

Also unable to see batches with status as "Pending". 

```

### Exact Supplied Evidence
````text
<untrusted_source_excerpts>
[S1] (swg21642839.txt, CAUSE)
Title: IBM How do I adjust the number of batches that DotEdit displays in IBM Datacap Taskmaster Capture? - United States

Text:
batch; list TECHNOTE (FAQ)

QUESTION
 I want to increase the number of batches that IBM Datacap DotEdit displays. It only displays 100 and there are more than 100 batches available. What needs to be done to increase the list? 

CAUSE
The default limit is 100 rows, but this number can be modified by editing the file \Datacap\DotEdit\apps.ini file.

ANSWER
Please do the following: 

 1. Backup the \Datacap\DotEdit\apps.ini file. If the file does not exist, create a new one or copy it from \Datacap\tmweb.net. 
 2. Open it in notepad.exe or other editor. 
 3. Find the app to be modified (for example [APT]). If it does not exist, create a new section with the application name listed between square brackets. 
 4. Add a new line containing BatchLimit=xxx, where xxx is the number of batches to be displayed. 
 5. Save the file.


Additional information: 
 * For version 8.1, Fix Pack 1 or newer must be installed. 
 * Increasing the number of batches displayed is known to cause a slowdown in perceived response time due to gathering and formatting of the batch list. 
 * The optimum number will vary due to system conditions, infrastructure and user expectation. 
 * The DotEdit batch list will be slower to display than the batch list in Taskmaster Web, due to architectural differences between the applications.

---

[S2] (swg1IO20053.txt, Overview)
Title: IBM IO20053: HELD BATCHES FROM OTHER STATIONS DISPLAYING IN DOTSCAN/DOTEDIT WHEN WE QUEUE BY STATION - United States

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
 *  Testing using APT OOTB application.
   Using the Demo.
   Go to TMWeb and set the following.
   
   1. VScan task to Store by Station ID
   2. Batch Profiler task to Queue by Station
   3. Verify task to Queue by Station
   4. Set both the Verify and Batch Profiler Shortcuts to be Mode =
   Manual
   5. Launch DotScan and logon as Admin to Station 1.
       Select Demo to pull in images to the batch.
       Launch DotScan and logon as Admin to Station 2.
       Select Demo to pull in images to the batch.
       Go to TMWeb and set the batch for Station 1 to be on HOLD
       Launch DotScan and logon as Admin to Station 2
       Select BatchProfiler task shortcut.
       See the HOLD batch from Station 1 showing up in DotScan
   eventhough logon as Station 2.
   6. Same behavior as in DotEdit.
       HOLD batch from Station 2 is showing up when logon to
   DotEdit with Station 1
   
   
    
   
   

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
   IO20053
   
   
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
   2013-11-14
   
   
 * CLOSED DATE
   2015-05-01
   
   
 * LAST MODIFIED DATE
   2015-05-01
   
   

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

[S3] (swg1IO26281.txt, Overview)
Title: IBM IO26281: USERS UNABLE TO SEE BATCHES PLACED ON HOLD BY OTHER USERS IN DATACAP DESKTOP APPLICATION - United States

Text:
What is this document:
This document has the abstract of a technical article that is available to authorized users after you have logged on. Please use the link to actual document below to access the full document. You will be asked to log on if you are not already logged in. After log in, if you do not have the right authorization for this document, there will be instructions on what to do next.

abstract text
Users unable to see batches placed on hold by other users in Datacap Desktop Application

link to actual document
http://www.ibm.com/support/docview.wss?uid=swg1IO26281 [http://www.ibm.com/support/docview.wss?uid=swg1IO26281]

---

[S4] (swg1IO26453.txt, Overview)
Title: IBM IO26453: CONFIGURING QUEUE BY USER FAILS IN DCDESKTOP APPLICATION PREVENTING USERS FROM SEEING BATCHES WHEN THE OPTION IS SET ON TASK - United States

Text:
 SUBSCRIBE TO THIS APAR
By subscribing, you receive periodic emails alerting you to the status of the APAR, along with a link to the fix after it becomes available. You can track this item individually or track all items by product.

Notify me when this APAR changes.

Notify me when an APAR for this component changes.



APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  Configuring Queue By User fails in DcDesktop application
   preventing users from seeing batches when the option is set on
   task
   
   
    
   
   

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
   * apply Datacap 9.1.3 iFix 006 that includes Updated           *
   * dcJMvm.dll.                                                  *
   ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  Updated dcJMvm.dll  - to enable users configured as 'Queue By
   User' to allow users to view batches when the option is set on
   task.
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IO26453
   
   
 * REPORTED COMPONENT NAME
   DATACAP TASKMST
   
   
 * REPORTED COMPONENT ID
   5725C1500
   
   
 * REPORTED RELEASE
   913
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2018-08-08
   
   
 * CLOSED DATE
   2018-08-14
   
   
 * LAST MODIFIED DATE
   2018-08-14
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   DATACAP TASKMST
   
   
 * FIXED COMPONENT ID
   5725C1500
   
   

APPLICABLE COMPONENT LEVELS

---

[S5] (swg21694159.txt, RESOLVING THE PROBLEM)
Title: IBM Why my IBM Datacap Taskmaster DotScan shows batches in verification step? - United States

Text:
DCAP; TMWeb TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 I am working on IBM Datcap Taskmaster Capture 8.1.0.2. When I login to the Taskmaster DotScan tool as administrator, I can see batches listed for the verification step. Since the verification step cannot be executed from DotScan, I am not sure if I should be even allowed to see all the batches pending for the verification step. 

RESOLVING THE PROBLEM
This is happening because when configuring the workflow in the Administrator tab in Taskmaster Web, the Verify task was assigned to use Multiple programs.- If it is changed to use DotEdit as the program to use for Verify, then you will not see Verify as one of the options in DotScan in the first place, so the current situation will not arise.

---

[S6] (swg1IO23607.txt, Overview)
Title: IBM IO23607: IMAGES SCANNED IN ARE NOT DISPLAYED AFTER THE BATCH WAS PUT ON HOLD WHEN THERE IS A START BATCH PANEL - United States

Text:
 SUBSCRIBE TO THIS APAR
By subscribing, you receive periodic emails alerting you to the status of the APAR, along with a link to the fix after it becomes available. You can track this item individually or track all items by product.

Notify me when this APAR changes.

Notify me when an APAR for this component changes.



 DIRECT LINK TO FIX
IBM Datacap 9.0 Fix Pack 3 [http://www.ibm.com/support/fixcentral/quickorder?product=ibm%2FInformation+Management%2FDatacap+Taskmaster+Capture&fixids=9.0.0.3-Datacap-WIN-FP003&source=SAR]


APAR STATUS
 * CLOSED AS PROGRAM ERROR.
    
   
   

ERROR DESCRIPTION
 *  The application involves physical scanning with the Start Batch
   Panel enabled. After the images have been scanned in, put the
   batch on 'Hold' status. Then try to process the same batch,
   click on any image within the batch, the image is not displayed
   in the Viewer pane.
   
   Try an application without the Start Batch Panel, perform the
   same steps. With the batch on 'Hold' status, click it from
   Datacap Desktop to process, select any image, the image is
   displayed in the Viewer pane.
   
   Thus it is narrowed down to having the Start Batch Panel enabled
   causing the behavior.
   
   
    
   
   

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
   * apply updated DcDesktop folder that contains the fix.        *
   ****************************************************************
   
   
    
   
   

PROBLEM CONCLUSION
 *  updated the path of IMAGEFILE was getting mangled and included
   minor change to imagelist
   
   
    
   
   

TEMPORARY FIX

COMMENTS

APAR INFORMATION
 * APAR NUMBER
   IO23607
   
   
 * REPORTED COMPONENT NAME
   DATACAP TASKMST
   
   
 * REPORTED COMPONENT ID
   5725C1500
   
   
 * REPORTED RELEASE
   900
   
   
 * STATUS
   CLOSED PER
   
   
 * PE
   NoPE
   
   
 * HIPER
   NoHIPER
   
   
 * SPECIAL ATTENTION
   NoSpecatt / Xsystem
   
   
 * SUBMITTED DATE
   2015-07-21
   
   
 * CLOSED DATE
   2017-05-18
   
   
 * LAST MODIFIED DATE
   2017-05-18
   
   

 * APAR IS SYSROUTED FROM ONE OR MORE OF THE FOLLOWING:
   
   
   
 * APAR IS SYSROUTED TO ONE OR MORE OF THE FOLLOWING:
   
   
   

FIX INFORMATION
 * FIXED COMPONENT NAME
   DATACAP TASKMST
   
   
 * FIXED COMPONENT ID
   5725C1500
   
   

APPLICABLE COMPONENT LEVELS
 * R900 PSY
   UP

---

[S7] (swg21585259.txt, RESOLVING THE PROBLEM)
Title: IBM AutoDelete does not contain a 'suspended' batch status filter in IBM Datacap Taskmaster Capture - United States

Text:
AutoDelete TECHNOTE (TROUBLESHOOTING)

PROBLEM(ABSTRACT)
 AutoDelete does not contain a 'suspended' batch status filter in IBM Datacap Taskmaster Capture 

RESOLVING THE PROBLEM
The "suspended" status is normally not used, but batches can be set to the status using the rrunner library action SetTaskStatus or some equivalent. In AutoDelete there is no filter for the batch status; this limitation is removed in IBM Datacap Taskmaster Capture 8.0.0 and later through NENU, the replacement for AutoDelete. 

In Taskmaster 7.6 and earlier, batches with the "suspended" status can be deleted manually through the Job Monitor. In IBM Datacap Taskmaster Capture Client the Job Monitor Filter menu has a SQL button where a customized filter can be inserted -- the value qu_status IN ('suspended') can be used to show only batch records with the suspended status. Similar functionality exists in Taskmaster Web with the Monitor's Filter button screen.

---

[S8] (swg1IO20943.txt, Overview)
Title: IBM IO20943: Filtering in limited Monitor view through Operations shortcut not working as designed - United States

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
 *  Using the limited Job Monitor view displayed by an Operations
   shortcut in Taskmaster Web, it is possible to view and (attempt
   to) run batches associated with job-task pairings not defined in
   the shortcut's permissions.
   
   Changing a non-status filter will show both pending and hold
   batches for a shortcut whose mode is Manual for Hold.
   
   
    
   
   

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
   IO20943
   
   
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
   2014-03-31
   
   
 * CLOSED DATE
   2015-05-03
   
   
 * LAST MODIFIED DATE
   2015-05-03
   
   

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
</untrusted_source_excerpts>
````

### Reviewer Rating
- Sufficiency: `[ ] sufficient`  `[ ] partial`  `[ ] insufficient`  `[ ] ambiguous`
- Supporting `[S#]` marker(s) & exact short quote: `______________________________`
- Notes: `______________________________`

---

## `EC_05`

### Question
```text
Help with Security Bulletin: IIB is affected by Web UI security vulnerability (CVE-2017-1694)

I need to understand details regarding Security Bulletin: IBM Integration Bus is affected by Web UI security vulnerability (CVE-2017-1694). Where can I find this information? 
```

### Exact Supplied Evidence
````text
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

[S2] (swg22012039.txt, Overview)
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

---

[S3] (swg22005382.txt, Overview)
Title: IBM Security Bulletin: WebSphere Message Broker and IBM Integration Bus are affected by 'Information Disclosure' vulnerability - United States

Text:
WMB IIB SECURITY BULLETIN

SUMMARY
 IBM WebSphere Message Broker/ IBM Integration Bus web user passwords are logged inside the service trace which can be read by an authorised local user 

VULNERABILITY DETAILS
CVEID: CVE-2017-1207 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2017-1207]
DESCRIPTION: IBM WebSphere Message Broker logs user credentials in clear text which can be read by an authorised local user.
CVSS Base Score: 4.4
CVSS Temporal Score: See https://exchange.xforce.ibmcloud.com/vulnerabilities/123777 [https://exchange.xforce.ibmcloud.com/vulnerabilities/123777] for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (CVSS:3.0/AV:L/AC:L/PR:H/UI:N/S:U/C:H/I:N/A:N) 

AFFECTED PRODUCTS AND VERSIONS
IBM Integration Bus V10.0.0.0- 10.0.0.7 

IBM Integration Bus V9.0.0.0- 9.0.0.7 

WebSphere Message Broker V8.0.0.0 - 8.0.0.8

REMEDIATION/FIXES
 

Product VRMF APAR Remediation/Fix IBM Integration Bus V10.0.0.0- 10.0.0.7 IT16927 The APAR is available in fix pack 10.0.0.8 http://www-01.ibm.com/support/docview.wss?uid=swg24043443 [http://www-01.ibm.com/support/docview.wss?uid=swg24043443]

IBM Integration Bus V9.0.0.0- 9.0.0.7 IT16927 The APAR is available in fix pack 9.0.0.8 http://www-01.ibm.com/support/docview.wss?uid=swg24043751 [http://www-01.ibm.com/support/docview.wss?uid=swg24043751]

WebSphere Message Broker V8.0.0.0 - 8.0.0.8 IT16927 The APAR is available in fix pack 8.0.0.9
https://www.ibm.com/support/docview.wss?uid=swg24043806 [https://www.ibm.com/support/docview.wss?uid=swg24043806] 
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
 30 Jun 2017 - Original version Published


*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY. 

RELATED INFORMATION
# 






Cross reference information Segment Product Component Platform Version Edition Business Integration WebSphere Message Broker AIX, HP-UX, Linux, Solaris, Windows 8.0 
PRODUCT ALIAS/SYNONYM
 WMB IIB

---

[S4] (swg21682681.txt, Overview)
Title: IBM Security Bulletin: Websphere Message Broker and IBM Integration Bus are affected by error handling vulnerability - United States

Text:
WMB IIB SECURITY BULLETIN

SUMMARY
 WebSphere Message Broker and IBM Integration Bus; web user interface error page returns detailed error information. 

VULNERABILITY DETAILS

CVE-ID: CVE-2014-4819
CVSS Base Score: 4
CVSS Temporal Score: See https://exchange.xforce.ibmcloud.com/vulnerabilities/95456 [https://exchange.xforce.ibmcloud.com/vulnerabilities/95456] for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (AV:N/AC:L/Au:S/C:P/I:N/A:N)

AFFECTED PRODUCTS AND VERSIONS
 WebSphere Message Broker V8.0 

 IBM Integration Bus V9.0 

REMEDIATION/FIXES
Apply APAR IT03097

For IBM Integration Bus V9.0, the APAR is targeted to be available in fix pack 9.0.0.3
For WebSphere Message Broker V8.0, the APAR is targeted to be available in fix pack 8.0.0.6

Prior to fix pack availability the APAR can be obtained on request from IBM Support.

WORKAROUNDS AND MITIGATIONS
None known

GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

IMPORTANT NOTE
 IBM strongly suggests that all System z customers be subscribed to the System z Security Portal to receive the latest critical System z security and integrity service. If you are not subscribed, see the instructions on the System z Security web site [http://www.ibm.com/systems/z/solutions/security_subintegrity.html]. Security and integrity APARs and associated fixes will be posted to this portal. IBM suggests reviewing the CVSS scores and applying all security or integrity fixes as soon as possible to minimize any potential risk. 

REFERENCES
Complete CVSS v2 Guide [http://www.first.org/cvss/v2/guide] 
On-line Calculator v2 [http://nvd.nist.gov/CVSS-v2-Calculator] 

RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] 

ACKNOWLEDGEMENT
None 

CHANGE HISTORY
 10-September- 2014 - Original version Published 

*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY. 

RELATED INFORMATION
 A Japanese translation is available [http://www.ibm.com/support/docview.wss?uid=swg21684383]







Cross reference information Segment Product Component Platform Version Edition Business Integration IBM Integration Bus Web User Interface AIX, HP-UX, Linux, Solaris, Windows 9.0 
PRODUCT ALIAS/SYNONYM
 WMB IIB

---

[S5] (swg21997906.txt, Overview)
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
</untrusted_source_excerpts>
````

### Reviewer Rating
- Sufficiency: `[ ] sufficient`  `[ ] partial`  `[ ] insufficient`  `[ ] ambiguous`
- Supporting `[S#]` marker(s) & exact short quote: `______________________________`
- Notes: `______________________________`

---

## `EC_06`

### Question
```text
Why Summarization and pruning are failing with SQL Error Code = -4220 on AIX_LPAR table?

Summarization and pruning are failing with SQL Error Code = -4220 on AIX_LPAR table.  What's the fix?

```

### Exact Supplied Evidence
````text
<untrusted_source_excerpts>
[S1] (swg21684365.txt, CAUSE)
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

[S3] (swg1IV71251.txt, Overview)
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

[S4] (swg22005262.txt, Overview)
Title: IBM [Db2] Java 8 に移行すると、JDBC アプリケーションがエラー -4220 で失敗することがある - United States

Text:
 TECHNOTE(トラブルシューティング)

問題(概要)
 Java アプリケーション・サーバーのアップグレードなどで、Java 8 にアップグレードした場合、これまで正常に動作していた JDBC アプリケーションが -4220 エラーをスローするようになることがあります。 

症状
Unicode でないデータベースに接続した場合や、文字操作を行った場合に以下のような例外がスローされることがあります。 

com.ibm.db2.jcc.am.SqlDataException:
[jcc][t4][10275][10041][3.68.61] サポートされない ccsid、エンコード、またはロケール: "Cp943C"。 
ERRORCODE=-4220, SQLSTATE=22021 
(コンバーター名は接続先 DB に依存して可変です。)

[jcc][t4][1065][12306][3.64.82] java.io.CharConversionException をキャッチしました。 詳しくは、添付の Throwable を参照してください。
ERRORCODE=-4220, SQLSTATE=null 


原因
Java 8 で sun.io パッケージは廃止されました。 

古い Jcc ドライバーには sun.io パッケージに依存したコードが含まれるため、症状に示したような例外が発生することがあります。


環境
以下の条件を満たす場合、この問題に遭遇する可能性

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
````

### Reviewer Rating
- Sufficiency: `[ ] sufficient`  `[ ] partial`  `[ ] insufficient`  `[ ] ambiguous`
- Supporting `[S#]` marker(s) & exact short quote: `______________________________`
- Notes: `______________________________`

---

## `EC_07`

### Question
```text
Security Bulletin: Non-configured connections could cause denial of service in IBM WebSphere MQ Internet Pass-Thru (CVE-2017-1118)

I need to understand details regarding Security Bulletin: Non-configured connections could cause denial of service in IBM WebSphere MQ Internet Pass-Thru (CVE-2017-1118). Where can I find this information?

```

### Exact Supplied Evidence
````text
<untrusted_source_excerpts>
[S1] (swg22006580.txt, Overview)
Title: IBM Security Bulletin: Non-configured connections could cause denial of service in IBM WebSphere MQ Internet Pass-Thru (CVE-2017-1118 ) - United States

Text:
 SECURITY BULLETIN

SUMMARY
 When using the MQIPT SecurityManager, IP addresses that are not configured in the MQIPT security policy file with the accept and resolve socket permissions, cause MQIPT to stop responding to connection attempts. 

VULNERABILITY DETAILS
CVEID:CVE-2017-1118 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2017-1118]
DESCRIPTION:IBM WebSphere MQ Internet Pass-Thru could allow an attacker to cause the MQIPT to stop responding due to an incorrectly configured security policy.
CVSS Base Score: 3.7
CVSS Temporal Score: Seehttps://exchange.xforce.ibmcloud.com/vulnerabilities/121156 [https://exchange.xforce.ibmcloud.com/vulnerabilities/121156]for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (CVSS:3.0/AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:N/A:L) 

AFFECTED PRODUCTS AND VERSIONS
IBM WebSphere MQ Internet Pass-Thru v2.0 on all platforms 

IBM WebSphere MQ Internet Pass-Thru v2.1 on all platforms

REMEDIATION/FIXES
Download and apply the latest version of IBM WebSphere MQ Internet Pass-Thru, 2.1.0.3 from MS81:WebSphere MQ Internet Pass-Thru [http://www-01.ibm.com/support/docview.wss?uid=swg24006386] page.

WORKAROUNDS AND MITIGATIONS
None known

GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

REFERENCES
Complete CVSS v3 Guide [http://www.first.org/cvss/user-guide] 
On-line Calculator v3 [http://www.first.org/cvss/calculator/3.0] 

RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] 

CHANGE HISTORY
 26 July 2017 

*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY. 

RELATED INFORMATION
#

---

[S2] (swg22006790.txt, Overview)
Title: IBM 【セキュリティ情報】IBM WebSphere MQインターネット・パススルーの構成が適切に構成されていない場合サービス拒否を引き起こす可能性 (CVE-2017-1118 ) - United States

Text:
 SECURITY BULLETIN

SUMMARY
 MQIPT SecurityManagerを使用する場合、MQIPTセキュリティー・ポリシー・ファイルにSocket パーミッションエントリーを追加してIPアドレスが適切に構成されていないと、MQIPTが接続試行に応答できなくなる可能性があります。


VULNERABILITY DETAILS
最新の情報については、下記URLの文書（英語）をご参照ください。
Security Bulletin: Non-configured connections could cause denial of service in IBM WebSphere MQ Internet Pass-Thru (CVE-2017-1118 )
http://www.ibm.com/support/docview.wss?uid=swg22006580 [http://www.ibm.com/support/docview.wss?uid=swg22006580]



CVEID:CVE-2017-1118 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2017-1118]
DESCRIPTION:MQIPT SecurityManagerを使用する場合、MQIPTセキュリティー・ポリシー・ファイルにSocket パーミッションエントリーを追加してIPアドレスが適切に構成されていないと、MQIPTが接続試行に応答できなくなる可能性があります。
CVSS Base Score: 3.7
CVSS Temporal Score: Seehttps://exchange.xforce.ibmcloud.com/vulnerabilities/121156 [https://exchange.xforce.ibmcloud.com/vulnerabilities/121156]for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (CVSS:3.0/AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:N/A:L) AFFECTED PRODUCTS AND VERSIONS
この脆弱性は、IBM WebSphere MQ Internet Pass-Thru の下記のバージョンにおいて影響を受けます。 

 * IBM WebSphere MQ Internet Pass-Thru v2.0 (すべてのプラットフォーム) 
 * IBM WebSphere MQ Internet Pass-Thru v2.1 (すべてのプラットフォーム)

REMEDIATION/FIXES
解決策として、下記のリンクからIBM WebSphere MQ Internet Pass-Thru の最新バージョン(現行 2.1.0.3) をダウンロード、導入してください。 
MS81:WebSphere MQ Internet Pass-Thru [http://www-01.ibm.com/support/docview.wss?uid=swg24006386] 

GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

REFERENCES
Complete CVSS v3 Guide [http://www.first.org/cvss/user-guide] 
On-line Calculator v3 [http://www.first.org/cvss/calculator/3.0] 

RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] 

公開済みのフィックスパックについては、以下のサイトよりご利用いただけます。 
Recommended Fixes for WebSphere MQ [http://www.ibm.com/support/docview.wss?uid=swg27006037] 

フィックス・パックの公開予定については、以下のサイトよりご確認いただけます。 
WebSphere MQ planned maintenance release dates [http://www.ibm.com/support/docview.wss?uid=swg27006309] 

*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY. 

関連情報
 An US English translation is available [http://www.ibm.com/support/docview.wss?uid=swg22006580]

---

[S3] (swg27041821.txt, ABSTRACT)
Title: IBM Fix list for MS81 (WebSphere MQ Internet Pass-Thru) v2.1 - United States

developer.ibm.com/javasdk/support/security-vulnerabilities] Update the included Java Runtime Environment to IBM Java 7 SR10FP10 for CVE-2017-10108, CVE-2017-10109, CVE-2017-10115 and CVE-2017-10116 


Fix Pack 2.1.0.3 Fix release date: 19 June 2017
Last modified: 19 June 2017
Status: Available
Back to Top Security APAR HIPER APAR ID Description ✓ [/support/docview.wss?uid=swg27041821&amp;aid=1] IT8069 Updates to MQ Internet Pass-Thru for CVE-2017-1118 [/support/docview.wss?uid=swg27041821&amp;aid=1] [/support/docview.wss?uid=swg27041821&amp;aid=1] IT14911 [http://www-01.ibm.com/support/docview.wss?uid=swg1IT14911] IBM MQ 8 client application fails to connect to WebSphere MQ 7.0.1 queue manager via MQIPT with MQRC 2539 - MQRC_CHANNEL_CONFIG_ERROR [/support/docview.wss?uid=swg27041821&amp;aid=1] [/support/docview.wss?uid=swg27041821&amp;aid=1] IBM Java Security Update May 2017 [https://developer.ibm.com/javasdk/support/security-vulnerabilities] Update the included Java Runtime Environment to IBM Java 7 SR10FP5 for CVE-2016-2183, CVE-2016-5546, CVE-2016-5548, CVE-2016-5549, CVE-2016-5547 and CVE-2016-5552 


Fix Pack 2.1.0.2 Fix release date:11 June 2015
Last modified: 11 June 2015
Status: Available
Back to Top Security APAR HIPER APAR ID Description [/support/docview.wss?uid=swg27041821&amp;aid=1] [/support/docview.wss?uid=

---

[S4] (swg22004378.txt, Overview)
Title: IBM Security Bulletin: IBM MQ is affected by a potential denial of service to channel processes (CVE-2017-1557) - United States

Text:
 SECURITY BULLETIN

SUMMARY
 An IBM MQ application with authority to connect to a remote queue manager could send a malicious request that could cause undefined behaviour within the channel process servicing that connection, including a loss of service for other connections being serviced by the same channel process. 

VULNERABILITY DETAILS
CVEID:CVE-2017-1557 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2017-1557]
DESCRIPTION:IBM MQ could allow an authenticated user with authority to send a specially crafted request that could cause a channel process to cease processing further requests.
CVSS Base Score: 4.3
CVSS Temporal Score: Seehttps://exchange.xforce.ibmcloud.com/vulnerabilities/131547 [https://exchange.xforce.ibmcloud.com/vulnerabilities/131547]for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (CVSS:3.0/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:N/A:L)

AFFECTED PRODUCTS AND VERSIONS
IBM MQ and IBM MQ Appliance v8.0.0.0 to v8.0.0.7 

IBM MQ v9.0.0.0 LTS to v9.0.0.1 LTS 

IBM MQ and IBM MQ Appliance v9.0.1 CD to v9.0.3 CD

REMEDIATION/FIXES
IBM MQ and IBM MQ Appliance v8.0.0.0 to v8.0.0.7 

Apply fix pack 8.0.0.8 [http://www-01.ibm.com/support/docview.wss?uid=swg22010861] 

IBM MQ v9.0.0.0 LTS to v9.0.0.1 LTS 

Apply fix pack 9.0.0.2 [http://www-01.ibm.com/support/docview.wss?uid=swg24044038] 

IBM MQ and IBM MQ Appliance v9.0.1 CD to v9.0.3 CD 

Apply IBM MQ 9.0.4 [http://www-01.ibm.com/support/docview.wss?uid=swg24043348]

WORKAROUNDS AND MITIGATIONS
None

GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

REFERENCES
Complete CVSS v3 Guide [http://www.first.org/cvss/user-guide] 
On-line Calculator v3 [http://www.first.org/cvss/calculator/3.0] 

RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] 

CHANGE HISTORY
 22 Dec 2017 - Original Published 

*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY.

---

[S5] (swg21883553.txt, Overview)
Title: IBM Security Bulletin: Vulnerability in RC4 stream cipher affects IBM WebSphere MQ Internet Pass-Thru (CVE-2015-2808) - United States

Text:
 SECURITY BULLETIN

SUMMARY
 The RC4 “Bar Mitzvah” Attack for SSL/TLS affects IBM WebSphere MQ Internet Pass-Thru. 

VULNERABILITY DETAILS
CVEID: CVE-2015-2808 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2015-2808]
DESCRIPTION: The RC4 algorithm, as used in the TLS protocol and SSL protocol, could allow a remote attacker to obtain sensitive information. An attacker could exploit this vulnerability to remotely expose account credentials without requiring an active man-in-the-middle session. Successful exploitation could allow an attacker to retrieve credit card data or other sensitive information. This vulnerability is commonly referred to as "Bar Mitzvah Attack".
CVSS Base Score: 5
CVSS Temporal Score: See https://exchange.xforce.ibmcloud.com/vulnerabilities/101851 [https://exchange.xforce.ibmcloud.com/vulnerabilities/101851] for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (AV:N/AC:L/Au:N/C:P/I:N/A:N)

AFFECTED PRODUCTS AND VERSIONS
IBM WebSphere MQ Internet Pass-Thru - SupportPac MS81

REMEDIATION/FIXES
Replace/upgrade MQIPT installations to IBM WebSphere MQ Internet Pass-Thru 2.1.0.2 [http://www.ibm.com/services/forms/preLogin.do?source=passthru] or later.

WORKAROUNDS AND MITIGATIONS
IBM strongly recommends immediately changing any routes that use any of the following RC4 CipherSuites or do not explicitly specify a CipherSuite to use a stronger encryption algorithm; 

 * SSL_DH_anon_EXPORT_WITH_RC4_40_MD5 
 * SSL_DH_anon_WITH_RC4_128_MD5 
 * SSL_DHE_DSS_WITH_RC4_128_SHA 
 * SSL_ECDH_anon_WITH_RC4_128_SHA 
 * SSL_ECDH_ECDSA_WITH_RC4_128_SHA 
 * SSL_ECDH_RSA_WITH_RC4_128_SHA 
 * SSL_ECDHE_ECDSA_WITH_RC4_128_SHA 
 * SSL_ECDHE_RSA_WITH_RC4_128_SHA 
 * SSL_KRB5_EXPORT_WITH_RC4_40_MD5 
 * SSL_KRB5_EXPORT_WITH_RC4_40_SHA 
 * SSL_KRB5_WITH_RC4_128_MD5 
 * SSL_KRB5_WITH_RC4_128_SHA 
 * SSL_RSA_EXPORT_WITH_RC4_40_MD5 
 * SSL_RSA_WITH_RC4_128_MD5 
 * SSL_RSA_WITH_RC4_128_SHA 

Note that IBM may need to deprecate the use of weaker algorithms in response to a security vulnerability. 

You should verify applying this configuration change does not cause any compatibility issues. Not disabling the RC4 stream cipher will expose yourself to the attack described above. IBM recommends that you review your entire environment to identify other areas where you have enabled the RC4 stream cipher and take appropriate mitigation and remediation actions. GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

REFERENCES
Complete CVSS v2 Guide [http://www.first.org/cvss/v2/guide] 
On-line Calculator v2 [http://nvd.nist.gov/CVSS-v2-Calculator] 

RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] 
Security Bulletin: Vulnerability in SSLv3 affects IBM WebSphere MQ, IBM WebSphere MQ Internet Pass-Thru and IBM Mobile Messaging and M2M Client Pack (CVE-2014-3566) [http://www.ibm.com/support/docview.wss?uid=swg21687433] 
CHANGE HISTORY
 23 April 2015 - Original Version Published
11 June 2015 - Fix added 

*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY. 

RELATED INFORMATION
 A Japanese translation is available [http://www.ibm.com/support/docview.wss?uid=swg21902286]
</untrusted_source_excerpts>
````

### Reviewer Rating
- Sufficiency: `[ ] sufficient`  `[ ] partial`  `[ ] insufficient`  `[ ] ambiguous`
- Supporting `[S#]` marker(s) & exact short quote: `______________________________`
- Notes: `______________________________`

---

## `EC_08`

### Question
```text
Help with Security Bulletin: Vulnerability in Diffie-Hellman ciphers affects IBM WebSphere MQ Telemetry (CVE-2015-4000)

I need to understand details regarding Security Bulletin: Vulnerability in Diffie-Hellman ciphers affects IBM WebSphere MQ Telemetry (CVE-2015-4000). Where can I find this information?
```

### Exact Supplied Evidence
````text
<untrusted_source_excerpts>
[S1] (swg21958984.txt, Overview)
Title: IBM Security Bulletin: Vulnerability in Diffie-Hellman ciphers affects IBM WebSphere MQ Telemetry (CVE-2015-4000) - United States

Text:
 SECURITY BULLETIN

SUMMARY
 The Logjam Attack on TLS connections using the Diffie-Hellman (DH) key exchange protocol affects IBM WebSphere MQ Telemetry (MQXR) service. 

VULNERABILITY DETAILS
CVEID: CVE-2015-4000 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2015-4000]
DESCRIPTION: The TLS protocol could allow a remote attacker to obtain sensitive information, caused by the failure to properly convey a DHE_EXPORT ciphersuite choice. An attacker could exploit this vulnerability using man-in-the-middle techniques to force a downgrade to 512-bit export-grade cipher. Successful exploitation could allow an attacker to recover the session key as well as modify the contents of the traffic. This vulnerability is commonly referred to as "Logjam".
CVSS Base Score: 4.3
CVSS Temporal Score: See https://exchange.xforce.ibmcloud.com/vulnerabilities/103294 [https://exchange.xforce.ibmcloud.com/vulnerabilities/103294] for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (AV:N/AC:M/Au:N/C:P/I:N/A:N) 

AFFECTED PRODUCTS AND VERSIONS
The affected ciphersuite is available via the Telemetry (MQXR) service provided by; 

 * IBM WebSphere MQ 7.1.0.6 and earlier maintenance 
 * IBM WebSphere MQ 7.5.0.5 and earlier maintenance 
 * IBM WebSphere MQ 8.0.0.2 and earlier maintenance

REMEDIATION/FIXES
The affected ciphersuites are disabled completely or disabled for small key sizes in the Telemetry MQXR service by default in; 

IBM WebSphere MQ 8.0.0.3 [http://www-01.ibm.com/support/docview.wss?uid=swg27043086#8003] and later fix packs IBM WebSphere MQ 7.5.0.6 and later fix packs, in the interim apply APAR IT11660 [http://www-933.ibm.com/support/fixcentral/swg/selectFixes?parent=ibm~WebSphere&product=ibm/WebSphere/WebSphere+MQ&release=All&platform=All&function=aparId&apars=IT11660] IBM WebSphere MQ 7.1.0.7 and later fix packs, in the interim apply APAR IT11660 [http://www-933.ibm.com/support/fixcentral/swg/selectFixes?parent=ibm~WebSphere&product=ibm/WebSphere/WebSphere+MQ&release=All&platform=All&function=aparId&apars=IT11660] WORKAROUNDS AND MITIGATIONS
The affected ciphersuites can be disabled in the Telemetry (MQXR) service by restricting the ciphersuites that are used by the Java runtime. 


National Security Agency (NSA) Suite B Cryptography
The government of the Unites States of America produces technical advice on IT systems and security, including data encryption. The US National Security Agency (NSA) recommends a set of interoperable cryptographic algorithms in its Suite B standard. 

The Suite B standard specifies a mode of operation in which only a specific set of secure cryptographic algorithms are used. The Suite B standard specifies: 

 * The encryption algorithm (AES) 
 * The key exchange algorithm (Elliptic Curve Diffie-Hellman, also known as ECDH) 
 * The digital signature algorithm (Elliptic Curve Digital Signature Algorithm, also known as ECDSA) 
 * The hashing algorithms (SHA-256 or SHA-384)


Configure the Telemetry (MQXR) service to only accept Suite B cryptographic algorithms by adding the following line to the java.properties file under the ../mqxr/config subdirectory of the IBM WebSphere MQ installation; 


com.ibm.jsse2.suiteB=128

You should verify applying this configuration change does not cause any compatibility issues. If you change the default setting after applying the fix, you will expose yourself to the attack described above. IBM recommends that you review your entire environment to identify other areas where you have enabled the Diffie-Hellman key-exchange protocol used in TLS and take appropriate mitigation and remediation actions. 

GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

IMPORTANT NOTE
 IBM strongly suggests that all System z customers be subscribed to the System z Security Portal to receive the latest critical System z security and integrity service. If you are not subscribed, see the instructions on the System z Security web site [http://www.ibm.com/systems/z/solutions/security_subintegrity.html]. Security and integrity APARs and associated fixes will be posted to this portal. IBM suggests reviewing the CVSS scores and applying all security or integrity fixes as soon as possible to minimize any potential risk. 

REFERENCES
Complete CVSS v2 Guide [http://www.first.org/cvss/v2/guide] 
On-line Calculator v2 [http://nvd.nist.gov/CVSS-v2-Calculator] 

RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] 

ACKNOWLEDGEMENT
Reported to IBM by the WeakDH team at https://weakdh.org [https://weakdh.org] 

CHANGE HISTORY
 4th June 2015: Original version published
19th June 2015: Details of 8.0.0.3 fix added
2nd November 2015: Details of 7.1 and 7.5 ifixes added 

*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY.

RELATED INFORMATION
 A Japanese translation is available [http://www.ibm.com/support/docview.wss?uid=swg21959903]

---

[S2] (swg21959903.txt, Overview)
Title: IBM 【セキュリティ情報】IBM WebSphere MQ TelemetryのDiffie-Hellman (DH) 暗号の脆弱性 (CVE-2014-8917) - United States

Text:
 SECURITY BULLETIN

SUMMARY
 Diffie-Hellman (DH) 暗号を使用した TLSプロトコルに脆弱性が発見されました。(通称 Logjam)
TLS接続を行うWebSphere MQ Telemetry (MQXR)に影響があります。
TLS 接続を使用する場合、中間者攻撃により TLS 接続が暗号強度の低い輸出グレードの 512 ビット暗号に格下げされる問題があります。その結果、通信内容の盗聴や改ざんをされる可能性があります。


VULNERABILITY DETAILS
脆弱性の詳細
CVEID: CVE-2015-4000 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2015-4000]
DESCRIPTION: The TLS protocol could allow a remote attacker to obtain sensitive information, caused by the failure to properly convey a DHE_EXPORT ciphersuite choice. An attacker could exploit this vulnerability using man-in-the-middle techniques to force a downgrade to 512-bit export-grade cipher. Successful exploitation could allow an attacker to recover the session key as well as modify the contents of the traffic. This vulnerability is commonly referred to as "Logjam".
CVSS Base Score: 4.3
CVSS Temporal Score: See https://exchange.xforce.ibmcloud.com/vulnerabilities/103294 [https://exchange.xforce.ibmcloud.com/vulnerabilities/103294] for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (AV:N/AC:M/Au:N/C:P/I:N/A:N) 

AFFECTED PRODUCTS AND VERSIONS
影響のある製品・バージョン： 

Telemetry (MQXR) が使用する暗号スイートは、次の製品で提供され、影響があります。 

 * IBM WebSphere MQ 7.1.0.6 以前 
 * IBM WebSphere MQ 7.5.0.5 以前 
 * IBM WebSphere MQ 8.0.0.2 以前

REMEDIATION/FIXES
修正策：
WebSphere MQ 8.0.0.3以降では、影響を受ける暗号スイートが無効化されています。

WORKAROUNDS AND MITIGATIONS
回避策/軽減策： 影響を受けた暗号スイートをJavaランタイムによって使用されている暗号スイートを制限することにより、テレメトリー（MQXR）サービスで無効にすることができます。 


国家安全保障局（NSA）Suite B暗号化
アメリカ政府は、データの暗号化など、ITシステムやセキュリティ上の技術的なアドバイスを行います
米国国家安全保障局（NSA）は、Suite Bスタンダードで一組の相互運用可能な暗号アルゴリズムを勧告します。 


Suite Bスタンダードは、安全な暗号アルゴリズムの特定のセットのみが使用されている動作モードを指定します。下記のSuite Bスタンダードが指定されています。
・暗号化アルゴリズム（AES）
・鍵交換アルゴリズム（楕円曲線のDiffie-Hellmanの、またECDHとしても知られています）
・デジタル署名アルゴリズム（楕円曲線デジタル署名アルゴリズム、また、ECDSAとしても知られています）
・ハッシュアルゴリズム（SHA-256またはSHA-384）


以下の行を IBM WebSphere MQインストールディレクトリー配下の../mqxr/config サブディレクトリーの
java.propertiesファイルに加えることによリSuite B暗号アルゴリズムのみを許容するようにTelemetry（MQXR）サービスを構成します。

com.ibm.jsse2.suiteB=128

この構成の変更により、互換性の問題が発生しないことを確認してください。
修正プログラムを適用した後、デフォルトの設定を変更する場合は、上記の攻撃に受ける可能性があります。 また、TLSで使用したDiffie-Hellman鍵交換プロトコルを有効にしている他の領域を特定し、適切な緩和や修復アクションを実行するには、環境全体を確認することをお勧めします。

GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

IMPORTANT NOTE
 IBM strongly suggests that all System z customers be subscribed to the System z Security Portal to receive the latest critical System z security and integrity service. If you are not subscribed, see the instructions on the System z Security web site [http://www.ibm.com/systems/z/solutions/security_subintegrity.html]. Security and integrity APARs and associated fixes will be posted to this portal. IBM suggests reviewing the CVSS scores and applying all security or integrity fixes as soon as possible to minimize any potential risk.

---

[S3] (swg21961072.txt, Overview)
Title: IBM Security Bulletin: A security vulnerability has been identified in muiltiple products shipped with Predictive Customer Intelligence (CVE-2015-4000) - United States

Text:
 SECURITY BULLETIN

SUMMARY
 WebSphere Application Server, Cognos Business Intelligence, Integration Bus, and WebSphere MQ are shipped as components of Predictive Customer Intelligence. Information about a security vulnerability affecting WebSphere Application Server, Cognos Business Intelligence, Integration Bus, and WebSphere MQ has been published in a security bulletin. 

VULNERABILITY DETAILS
Please consult the security bulletins: 
Vulnerability in Diffie-Hellman ciphers affects IBM Cognos Business Intelligence (CVE-2015-4000) [http://www-01.ibm.com/support/docview.wss?uid=swg21959671] 

Vulnerability with Diffie-Hellman ciphers may affect IBM WebSphere Application Server (CVE-2015-4000) [http://www-01.ibm.com/support/docview.wss?uid=swg21957980] 

Vulnerability in Diffie-Hellman ciphers known as Logjam affects IBM WebSphere Message Broker and IBM Integration Bus (CVE-2015-4000) [http://www.ibm.com/support/docview.wss?uid=swg21958955] 

Vulnerability in Diffie-Hellman ciphers affects IBM WebSphere MQ Telemetry (CVE-2015-4000) [http://www-01.ibm.com/support/docview.wss?uid=swg21958984] 

for vulnerability details and information about fixes.

AFFECTED PRODUCTS AND VERSIONS
 

Principal Product and Version(s) Affected Supporting Product and Version IBM Predictive Customer Intelligence 1.0 IBM Cognos Business Intelligence Server 10.2.1.1
WebSphere Application Server 8.5.5 ND
Integration Bus 9.0.0.1
WebSphere MQ 7.5.0.2 IBM Predictive Customer Intelligence 1.0.1 IBM Cognos Business Intelligence Server 10.2.1.1 
WebSphere Application Server 8.5.5 ND
Integration Bus 9.0.0.1
WebSphere MQ 7.5.0.2 GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

REFERENCES
Complete CVSS v2 Guide [http://www.first.org/cvss/v2/guide] 
On-line Calculator v2 [http://nvd.nist.gov/CVSS-v2-Calculator] 
RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] ACKNOWLEDGEMENT

Reported to IBM by The WeakDH team at https://weakdh.org [https://weakdh.org] 


CHANGE HISTORY
 30 June 2015: Original Version Published 

*The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY.

---

[S4] (swg21962347.txt, Overview)
Title: IBM 【セキュリティ情報】 IBM WebSphere MQ Internet PassthruのDiffie-Hellman (DH) 暗号の脆弱性 (CVE-2015-4000) - United States

Text:
 SECURITY BULLETIN

SUMMARY
 Diffie-Hellman (DH) 暗号を使用した TLSプロトコルに脆弱性が発見されました。(通称 Logjam)
TLS接続を行うIBM WebSphere MQ Internet Pass-Thru (MQIPT) に影響があります。
TLS 接続を使用する場合、中間者攻撃により TLS 接続が暗号強度の低い輸出グレードの 512 ビット暗号に格下げされる問題があります。その結果、通信内容の盗聴や改ざんをされる可能性があります。


VULNERABILITY DETAILS
脆弱性の詳細
CVEID: CVE-2015-4000 [http://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2015-4000]
DESCRIPTION: The TLS protocol could allow a remote attacker to obtain sensitive information, caused by the failure to properly convey a DHE_EXPORT ciphersuite choice. An attacker could exploit this vulnerability using man-in-the-middle techniques to force a downgrade to 512-bit export-grade cipher. Successful exploitation could allow an attacker to recover the session key as well as modify the contents of the traffic. This vulnerability is commonly referred to as "Logjam".
CVSS Base Score: 4.3
CVSS Temporal Score: See https://exchange.xforce.ibmcloud.com/vulnerabilities/103294 [https://exchange.xforce.ibmcloud.com/vulnerabilities/103294] for the current score
CVSS Environmental Score*: Undefined
CVSS Vector: (AV:N/AC:M/Au:N/C:P/I:N/A:N) 

AFFECTED PRODUCTS AND VERSIONS
影響のある製品・バージョン： 

次の製品に影響があります。 

・IBM WebSphere MQ Internet Pass-Thru (MQIPT) : SupportPac MS81 

2.1.0.2 以前のIBM WebSphere MQ Internet Pass-Thru (MQIPT) のすべてのバージョンで影響のある暗号スイートが使用されています。

REMEDIATION/FIXES
修正策： 


IBM WebSphere MQ Internet Pass-Thru 2.1.0.2 [http://www.ibm.com/support/docview.wss?uid=swg24006386] 以降のリリースにアップグレードしてください。

WORKAROUNDS AND MITIGATIONS
回避策/軽減策： 

なし

GET NOTIFIED ABOUT FUTURE SECURITY BULLETINS
 Subscribe to My Notifications [ http://www-01.ibm.com/software/support/einfo.html] to be notified of important product support alerts like this. 

REFERENCES
Complete CVSS v2 Guide [http://www.first.org/cvss/v2/guide] 
On-line Calculator v2 [http://nvd.nist.gov/CVSS-v2-Calculator] 
参照情報： 

[IBMサイト] 
この文書は、米国 IBM 社の資料を翻訳した参考文書です。翻訳元の文書は、以下のリンクよりご参照ください。 
Security Bulletin: Vulnerability in Diffie-Hellman ciphers affects IBM WebSphere MQ Internet Passthru (CVE-2015-4000) [http://www.ibm.com/support/docview.wss?uid=swg21959745] 

公開済みのフィックスパックについては、以下のサイトよりご利用いただけます。 
Recommended fixes for WebSphere MQ [http://www-01.ibm.com/support/docview.wss?rs=171&uid=swg27006037] 

フィックス・パックの公開予定については、以下のサイトよりご確認いただけます。 
WebSphere MQ planned maintenance release dates [http://www-01.ibm.com/support/docview.wss?rs=171&uid=swg27006309] 

[CVSS情報] 
独立行政法人 情報処理推進機構: 共通脆弱性評価システムCVSS概説 [http://www.ipa.go.jp/security/vuln/CVSS.html] 
JVN iPedia: CVSS計算ソフトウェア日本語版 [http://jvndb.jvn.jp/cvss/ja.html] RELATED INFORMATION
IBM Secure Engineering Web Portal [http://www.ibm.com/security/secure-engineering/bulletins.html] 
IBM Product Security Incident Response Blog [http://www.ibm.com/blogs/psirt] . 
関連情報： 
. 
[お問合せ先] 
技術的な内容に関して、サービス契約のあるお客様はIBMサービス・ラインにお問い合わせください。 
IBM サービス・ライン [http://www.ibm.com/jp/news/20070420001.html] *The CVSS Environment Score is customer environment specific and will ultimately impact the Overall CVSS Score. Customers can evaluate the impact of this vulnerability in their environments by accessing the links in the Reference section of this Security Bulletin. 

DISCLAIMER
According to the Forum of Incident Response and Security Teams (FIRST), the Common Vulnerability Scoring System (CVSS) is an "industry open standard designed to convey vulnerability severity and help to determine urgency and priority of response." IBM PROVIDES THE CVSS SCORES "AS IS" WITHOUT WARRANTY OF ANY KIND, INCLUDING THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. CUSTOMERS ARE RESPONSIBLE FOR ASSESSING THE IMPACT OF ANY ACTUAL OR POTENTIAL SECURITY VULNERABILITY.

関連情報
 An US English translation is available [http://www.ibm.com/support/docview.wss?uid=swg21959745]
</untrusted_source_excerpts>
````

### Reviewer Rating
- Sufficiency: `[ ] sufficient`  `[ ] partial`  `[ ] insufficient`  `[ ] ambiguous`
- Supporting `[S#]` marker(s) & exact short quote: `______________________________`
- Notes: `______________________________`

---
