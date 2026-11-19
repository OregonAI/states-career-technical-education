# 07 — Perkins plan structure: the Guide's items, three plans mapped, slicing and versioning

Researched 2026-11-19 for issue #8. Builds on 01 §2 (federal frame), 02 §2 (where plans live), 03 §2.2, §3.3,
§6 and §9 decisions 6, 8 and 9, and 04 §4 (Oregon's plan files). Not legal advice.

## How to read this

Evidence tags, as in 01-04:

- **F**: the page or file was fetched and read in this pass.
- **S**: seen only in a search-result snippet or in another note's summary; the page was not opened here.
- **UNVERIFIED**: not confirmed.
- **BLOCKED**: the site refused the fetch or served only a JavaScript shell.

Method:

- 35 requests with `curl`, User-Agent `research-fetcher/1.0 (automated public-document check; low rate; curl)`,
  about 2 seconds apart. None was refused. Three returned 404: an old Workforce Board path and two old Oregon file
  names (§3.1). Downloads were kept outside the repo.
- Text tools: `pdftotext` (poppler), `pandoc` 3.11 (DOCX to GFM, plain text and JSON), and Python 3 run with `-I`
  using only `zipfile` and `lxml`. `python-docx` is not installed for `python3 -I` (`ModuleNotFoundError`). Nothing
  was installed.
- Coverage calls are this research's judgement. **present** means the plan's text answers the Guide item.
  **partial** means it answers part of the item, or describes or links something the Guide says to include.
  **absent** means no text answers the item. Every heading in a coverage table is copied from the extracted text,
  odd spacing included. `>` separates a heading from one under it. `…` marks a long heading cut short after the
  words shown.
- Counts of rows by coverage (§4) are tallies of this note's own tables, not sourced figures.

---

## Bottom line

1. **The Guide fixes 29 narrative items.** It also has a 9-item cover page, 18 assurances and forms, a 14-line
   budget and a 14-indicator performance form (§1, F). The prompts exist in three versions that number the fiscal
   items differently: the Guide PDF, ED's Perkins State Plan Portal and DOL's WIOA portal (§1.3, F). **Guide numbers
   are not a stable key.** The statutory citation each item carries (for example 122(d)(4)(H)) is.
2. **Plans written to the Guide map onto it almost item for item; plans written as strategy documents do not.**
   Washington's 2026 PDF quotes every prompt, most under a `PLAN CONTENT Section 122 (d)(…)` label. In this note's
   tables it answers 27 of 35 rows fully. Oklahoma's combined-plan narrative uses the Guide's letters as its own
   subheadings: 23 of 35 rows. Oregon's plan is "a high-level, four-year strategic plan" organised by three
   outcomes: 19 of 35 rows, with the answers scattered across the main file and six appendices (§3, §4).
3. **No published plan carries the whole submission.** The cover page, assurances and budget form are filed in
   ED's portal (`perkins.ed.gov`). They appear in public only where a state posts the portal export. Washington did
   for 2025: that export prints the cover page, narrative, assurances, EDGAR certifications, budget and SDPL forms,
   with OCTAE's approval date for each part. The III.C forms appear only as an approval line (§3.3, F). Oregon's
   posted budget appendix is the FY 2023 form (§3.1, F).
4. **Recommended slicing unit: one document per Guide block (II.A, II.B, II.C, II.D) where the source marks the
   blocks. Plans not written to the Guide (Oregon) get one document per published file. Not one document per
   Guide item.** Item-level comparison should come from a crosswalk keyed by statutory citation, which fills 03's
   `perkins_provisions` field. Per-item documents should not be cut (§6.1).
5. **Editions: whole plan as in force, replaced in place each year, under stable document ids.** Washington posts
   each year's submission as a full restatement. The DOL portal holds each cycle as a complete set of blocks.
   Oregon edits one file in place. None publishes a base plan plus revision deltas. So the sibling rule ("In force only. A replaced
   instrument is removed; git history is the record") works without base-plus-revision documents. A "no
   substantive change" year still changes the text: Washington's 2026 plan says "No substantive changes" and adds
   paragraphs absent from its 2025 export. Re-fetch everything each year (§6.2).
6. **Combined plans cut cleanly on the DOL portal.** The home page's settings JSON maps every state and year to a
   plan node, which gets past the gated search. Each plan lists its Perkins blocks a-d as separate nodes, and each
   node holds the state's answer in its own `div` apart from the federal prompt (§6.3, F). This also settles one
   gap in 02: **Oklahoma's current Perkins plan is the Perkins section of its "Oklahoma PYs 2026-2027 (Mod)"
   combined plan.** Its 2024 combined plan carried only JVSG (F).
7. **Word headings survive extraction exactly; the authors' use of them is inconsistent.** Oregon's 19
   heading-styled paragraphs come through pandoc and the raw XML unchanged, 4 of them empty. Pandoc's plain-text
   output drops the heading marks. 55 more paragraphs use Title or Subtitle styles with no outline level, so they
   become ordinary paragraphs. Appendix files start at different heading levels. Washington's tagged PDF has no
   heading tags at all (§5, F).

---

## 1. The Plan Guide

File read: OCTAE, *Perkins V Guide for the Submission of State Plans*, OMB 1830-0029, expiration 1/31/2028. This is
the PCRN copy named in the ticket: 37 pages, PDF created 2026-01-06, `Last-Modified: Tue, 06 Jan 2026` (F). 03 read
the March 2025 reginfo copy. This copy's SDPL form has columns PY 2025-26 to PY 2028-29. Whether it differs from the
reginfo copy in other ways is UNVERIFIED.

### 1.1 Items, in the Guide's own numbering (F)

| Part | Item | What it asks | Statute cited by the Guide |
|---|---|---|---|
| I Cover Page | A-I | A State Name; B Eligible Agency (State Board); C Authorized Representative (1-5); D State Agency delegated responsibilities; E State Director for CTE (1-5); F Type of submission (4-Year State Plan / Annual Revisions – Narrative Items / Annual Revisions – SDPLs); G part of a WIOA Combined State Plan (yes/no, year); H Governor's joint signatory authority (date sent; letter yes/no); I signature and agreement (1-2) | §3(18) (footnote 5); item D cites "section 131(b)" |
| II.A Plan Development and Consultation | 1 | Consultation with stakeholders under §122(c)(2) (Text Box 1 quotes §122(c)(1)) | 122(c) |
| | 2 | Consultation with the State agencies in §122(e)(1)(A)-(C) on reserved funds; any objections and the response | 122(e) |
| | 3 | Opportunities for public comment in person and in writing | 122(d)(14) |
| II.B.1 State's Vision for Education and Workforce Development | a | State-supported workforce development activities; alignment with employer needs identified by the State board | 122(d)(1) |
| | b | Strategic vision and goals | 122(d)(2) |
| | c | Joint planning, alignment, coordination and leveraging of funds with the workforce system, WIOA core programs, ESEA and HEA | 122(d)(3) |
| | d | Use of State leadership funds for the §124(a) purposes (Text Box 2) | 122(d)(7) |
| II.B.2 Implementing CTE Programs and Programs of Study | a | Programs and programs of study supported or developed at State level | 122(d)(4)(A) |
| | b (i-iii) | Process and criteria for approving locally developed programs of study or career pathways (Text Box 3); continuous improvement, access for special populations, employability skills | 122(d)(4)(B) |
| | c (i-vii) | i information to students and parents, in an understandable language; ii collaboration among recipients, multiple entry and exit points; iii labor market data; iv equal access; v coordination with the State board on career pathways; vi secondary-postsecondary-employer collaboration, including WBL; vii outcomes and performance gaps | 122(d)(4)(C) |
| | d | Dual or concurrent enrollment, early college high school, competency-based education (if the State opts in) | 122(d)(4)(D) |
| | e | Involvement of parents, teachers, faculty, counselors, business, labor, Tribes | 122(d)(12) |
| | f | A copy of the local application template (Text Box 4 quotes §134(b)) | 134(b) |
| | g | A copy of the CLNA template or guidelines (Text Box 5 quotes §134(c)) | 134(c) |
| | h | Definition of "size, scope, and quality" | 135(b) |
| II.B.3 Special Populations | a (i-v) | Equal access; non-discrimination; programs to meet SDPLs; accommodations; integrated settings | 122(d)(9) |
| II.B.4 Teachers and Faculty | a | Recruitment and preparation of teachers, faculty, leaders, support staff | 122(d)(6) |
| II.C Fiscal Responsibility | 1 (a-c) | Criteria and process for approving eligible recipients | 122(d)(5) |
| | 2 (a-b) | Distribution between secondary and postsecondary/adult; among consortia | 122(d)(8) |
| | 3 | Adjusting allocation data for boundary changes and LEAs without boundaries | 131(a)(3) |
| | 4 (a-b) | Secondary formula waiver | 131(b) |
| | 5 (a-b) | Postsecondary formula waiver | 132(b) |
| | 6 | Process and criteria for awarding reserve funds | 112(c) |
| | 7 | Fiscal effort baseline (continuing or new) | 211(b)(1)(D) |
| II.D Accountability for Results | 1 (a-c) | At least one secondary program quality indicator; optional others | 113(b)(2)(A)(iv) |
| | 2 | SDPLs for each year on the form in V.B | 113(b)(3)(A)(i)(I) |
| | 3 (i-iii) | Procedure for setting SDPLs: public comment, explanation against Text Box 8, alignment with other laws; baseline process | 122(d)(10) |
| | 4 | Written response to comments on SDPLs | 113(b)(3)(B)(iii) |
| | 5 | Addressing disparities or gaps; added actions if no progress before the third program year | 122(d)(11) |
| III Assurances, Certifications, Other Forms | A 1-6 | Statutory assurances | 122(a)(4), 122(d)(13) |
| | B 1-8 | EDGAR certifications (34 CFR 76.104); a revision certifies the same procedures (76.141) | — |
| | C 1-4 | SF 424B, SF LLL, ED 80-0013, GEPA 427 | — |
| IV Budget | A, B | Instructions; form of 14 lines (line 4 split 4a-4d) | 112 |
| V State Determined Performance Levels | A, B | Instructions; form with 11 secondary indicators (1S1, 1S2, 2S1-2S3, 3S1, 4S1, 5S1-5S4) and 3 postsecondary (1P1, 2P1, 3P1) | 113(b) |

The narrative items number 29: 3 in II.A, 14 in II.B, 7 in II.C and 5 in II.D.

### 1.2 Inconsistencies inside the Guide (F)

- The submission instructions say a state revising SDPLs "must include a response to Item D.5" (public comment) and
  "should update its response to Item D.4" (baseline). In the body, D.4 is the written response to comments and
  D.5 is disparities. Baseline sits in D.3.
- Cover item D cites "section 131(b)" for delegation. The Guide itself cites §131(b) at C.4 as the secondary
  formula waiver. 03 places delegation at §121(b).
- V.A.2 describes "Columns 3-10 ... beginning for FY 2020". The form in V.B has columns 1-6, PY 2025-26 to PY
  2028-29.
- Footnote 6 flags the statute's own typo: B.2.b's "section 132" should read §134.

### 1.3 Three versions of the prompts (F)

| Where the prompts are printed | II.C fiscal items | II.D.1 | Read in |
|---|---|---|---|
| Guide PDF (PCRN, Jan 2026) | 1 approval; 2 distribution; 3 data adjustment; 4, 5 waivers; 6 reserve; 7 fiscal effort | No numerator/denominator request | §1.1 |
| ED Perkins State Plan Portal export | Same 1-7, reserve at 6 | Adds "Provide the eligible agency's measurement definition with a numerator and denominator" | Washington FY 2025 export |
| DOL WIOA portal, Perkins section of combined plans | 1 approval; 2 distribution; **3, 4 "specific dollar allocations" under §131(a)-(e) and §132(a)**; 5 data adjustment; 6, 7 waivers; 8 fiscal effort; **no reserve item** | Same numerator/denominator sentence; D.2 says "beginning in FY 2020"; D.3 lettered a-c | Oklahoma and Washington 2026 nodes |

States answer to the prompts in front of them. Oklahoma numbers its fiscal answers 1 to 9, adding "8. Reserve
Funds" and "9. Establish a baseline". Washington follows the DOL numbers 1-8 and appends the reserve item unnumbered
(§3.2, §3.3). A crosswalk keyed by Guide number would point at different text in each state. The statutory citation
is the only key all three versions share.

---

## 2. The three plans read

| State | Eligible agency | Edition read | Host and format | Size | Why this plan |
|---|---|---|---|---|---|
| Oregon | Oregon Department of Education (04 §4) | "2024-2028 Adopted CTE State Plan" plus appendices A, B, C, D, E, F, H, I, J | ODE plan page; DOCX | Main file: Word's own statistics say 31 pages, 8,997 words. Appendices A 2,670, B 287, C 957, D 2,101, E 824, F 870, H 293, I 4,885, J 2,980 words (pandoc plain) | Required by the ticket |
| Oklahoma | Oklahoma Department of Career and Technology Education (ODCTE), a standalone CTE agency under its own State Board (02 §3.1) | Perkins section of "Oklahoma PYs 2026-2027 (Mod)", a WIOA Combined Plan, 2-year modification | DOL WIOA State Plan Portal; HTML, one node per block | Answers: a 1,564, b 10,115, c 791, d 1,183 words; 22 inline images | The WIOA combined plan. Chosen because (1) Oklahoma is a pilot state whose current plan 02 could not find; (2) its governance model differs from Oregon's and Washington's; (3) it joined Perkins to its combined plan in 2026 (its 2024 plan listed only JVSG), the case PM 26-3 expects more of; (4) the DOL portal's HTML is the format every combined plan shares |
| Washington | Workforce Training and Education Coordinating Board, a workforce board (02 §3.1) | "Perkins V State Plan Program Year 2026-2027", dated August 2026 | Workforce Board site; PDF made from Word, tagged | 76 pages, 29,183 words (layout text, prompts and allocation tables included) | Workforce-board eligible agency, per the ticket. Also read for comparison: the FY 2025 Perkins-portal export (41 pages) and block a of the same plan on the DOL portal |

Washington is also a combined-plan state. The PDF's page 2 opens "2026-27 Perkins State Plan submitted under the
federal WIOA Combined State Plan". Its block a on the DOL portal ("Washington PYs 2026-2027 (Mod)") carries the
same text. After normalising case and punctuation, the PDF's block a (1,560 words) and the DOL answer (1,559 words)
match at a word-level similarity of 0.996 (Python `difflib`). Both include the Guide prompts, because Washington
typed them into its answer. Only block a was compared.

---

## 3. Coverage tables

### 3.1 Oregon: 2024-2028 plan (DOCX) and appendices

The main file's Word heading styles give 15 non-empty headings. Bold or Subtitle-styled run-in heads are quoted
where an answer sits under one. "Appendix X >" names the appendix file's own title heading.

| Guide item | Section heading(s), as extracted | Coverage |
|---|---|---|
| I Cover page (A-I) | None. The cover reads "Oregon’s CTE State Plan", "Oregon Department of Education", "In partnership with the", "Oregon Higher Education Coordinating Commission" | absent |
| II.A.1 | Achieving Our Vision; Appendix A: Community Partner Engagement > Process for Engagement, Phase 1: Revisiting Our Vision to Phase 4: Refining Our Strategies and Activities and Building Our Plan | present |
| II.A.2 | No text on consultation with State agencies about reserved funds, or on objections | absent |
| II.A.3 | Appendix A: Community Partner Engagement > Phase 5: Public Comment | present |
| II.B.1.a | Building Equitable Aligned Career and Technical Education (CTE); Outcome 2: … > "Alignment to labor needs and state priorities:" | partial: alignment described; no summary of state-supported workforce development activities |
| II.B.1.b | Oregon’s Vision for CTE; Building Equitable Aligned Career and Technical Education (CTE) (the three outcomes "By 2028") | present |
| II.B.1.c | Building Equitable Aligned Career and Technical Education (CTE); Achieving Our Vision; Outcome 1: Career connected learning that is systemically integrated with education and workforce development. | present |
| II.B.1.d | Fiscal Guidance and Support > "Leadership Set Asides" | partial: §124(a)(1)(A)-(C) uses named; technical assistance and reporting on effectiveness not described |
| II.B.2.a | Matching Strategies to the Vision; Outcome 2: … > "Consistency and Support Statewide:" | present |
| II.B.2.b | Outcome 2: … > "Quality Program Support:"; Appendix E: Career and Technical Education (CTE) Program Approval Process for a CTE Program of Study | present |
| II.B.2.c (i-vii) | Outcome 3: Expanded communication, transparency, and diversity of voices and contributors connected to education and workforce development partnerships. (i); "Alignment to labor needs and state priorities:" (iii); Oregon CTE Today, Achieving Equity (iv, vii); Outcome 1: … (vi); Achieving Our Vision (v) | partial: i, iii, iv, vi, vii answered; ii and v only in passing; no language-access statement for i |
| II.B.2.d | Outcome 3: … > "Accelerated Learning" | present |
| II.B.2.e | Achieving Our Vision (Statewide CTE Advisory Council, CTE Student Advisory Council); Appendix A | present |
| II.B.2.f | Fiscal Guidance and Support (K-12 Perkins application folded into "Aligning for Student Success", linked) | partial: described and linked; no template included |
| II.B.2.g | Appendix B: CTE Needs Assessment Templates > Secondary Recipients, Postsecondary Recipients | partial: lists and links the guides; templates not in the file |
| II.B.2.h | Appendix F: CTE Program Size, Scope, and Quality; Outcome 2: … > "Quality Program Support:" | present |
| II.B.3.a (i-v) | Oregon CTE Today > "Improving Equity"; Achieving Equity; Fiscal Guidance and Support > "Leadership Set Asides" | partial: access, the Methods of Administration plan, improvement plans and accommodations covered; integrated settings (v) only through one disability program |
| II.B.4.a | Outcome 2: … (Strategy 3 and the educator paragraphs); "Leadership Set Asides" (onboarding program) | present |
| II.C.1 | Fiscal Guidance and Support; Perkins Reserve Fund Use | present |
| II.C.2 (a-b) | Fiscal Guidance and Support ("split evenly"); its footnote 9 (consortia) | present |
| II.C.3 | Perkins Reserve Fund Use ("The data used to calculate allocations takes into account all current data reflecting school district boundaries.") | partial: no word on charter or BIE-funded schools |
| II.C.4, II.C.5 | Perkins Reserve Fund Use ("does not seek a waiver" for each formula) | present (2 rows) |
| II.C.6 | Perkins Reserve Fund Use | present |
| II.C.7 | Perkins Reserve Fund Use ("Oregon intends to maintain the current level of effort.") | partial: no baseline figure |
| II.D.1 | Accountability (work-based learning kept); Appendix I: Performance Targets > 5S3 | present |
| II.D.2 | Appendix I: Performance Targets (Tables 1-2) | present |
| II.D.3 | Appendix A > "Engagement on State Determined Performance Levels:"; Appendix I > Performance Level Analysis & Proposed Targets | partial: process and baselines given; alignment with other laws (iii) not addressed |
| II.D.4 | Appendix A > Oregon Public Comment Overview | present |
| II.D.5 | Accountability; Oregon CTE Today (state-level improvement plans) | partial: no third-year step |
| III.A, III.B, III.C | None | absent (3 rows) |
| IV Budget | Appendix H: Perkins Budget ("Fiscal Year (FY): 2023"); Fiscal Guidance and Support, Figure 3 (2024-2025 allocation, as an image with alt text) | partial: the posted form is FY 2023 |
| V SDPL form | Appendix I: Performance Targets, Table 1 (secondary 2024-25 to 2027-28), Table 2 (postsecondary FY 2024 to FY 2027) | present |

**Not in the Guide (F):** the career connected learning framework (Figure 2); the plan organised under Advance CTE's
"CTE Without Limits" framework, with Appendix D as an action plan and Appendix C as "Proposed Partner Actions";
"Our Beliefs:" equity statements; quotations from college presidents and employers; photographs; Statewide CTE
Advisory Council membership; "Youth Corrections"; the ESSER III-funded CCL Resource Hub; accelerated-learning credit
trends; the Small/Rural Regional Funding Supplement; Oregon's CTE completer definition (Appendix I); local rules in
footnote 10 (a 15% professional-development set-aside, a 30% staffing cap); Appendix J glossary; and Appendix K,
which is the whole CTE Policy Guidebook (04 §5 lists it as a procedures document).

**How revisions are published (F):**

- ODE's page lists the current plan and its appendices first. Earlier editions sit under "Previous Versions" ("Oregon
  CTE State Plan — Revised August 2022" with its own appendices A-O, "July 2021", "March 2020"), with
  "Archived Information" and yearly "Accomplishments" files below.
- The current DOCX is edited in place under the same URL. Its header reads "May 2025". Its core properties record
  `modified 2026-01-08`, while the page still dates adoption to 2024-04-18 (State Board) and 2024-07-01 (OCTAE).
  Appendix D was re-issued under a "24-28" file name, also modified 2026-01-08.
- Replaced files take their links with them. The plan's own link to "Appendix D … 2024-2027.docx" and its link to
  "CTE Policy Guidebook_FINAL.pdf" both return 404. Its Appendix J link still answers 200 under the old name.
- No annual revision submission (FY 2025 or FY 2026 budget or SDPLs) is posted on the page. Whether Oregon filed one
  is UNVERIFIED. All appendix files answer with `Last-Modified` 2026-06-19, which looks like a site republish, not a
  content date.

### 3.2 Oklahoma: Perkins section of "Oklahoma PYs 2026-2027 (Mod)"

Headings are the DOL block titles (a-d) and the state's bold subheadings inside each answer, as extracted.

| Guide item | Section heading(s), as extracted | Coverage |
|---|---|---|
| I Cover page | Not on the DOL portal. Block a > "Governor Input" covers H in part | absent |
| II.A.1 | a. Plan Development and Consultation > State Plan Developed in Consultation with Stakeholders; Governor Input; Stakeholder Procedures | present |
| II.A.2 | a > Consultation with State Agencies | partial: says consultation "will occur during the public comment period"; no statement on objections |
| II.A.3 | a > Public Comment in Person and in Writing | present |
| II.B.1.a | b. Program Administration and Implementation > State’s Vision for Education and Workforce Development > a) Summary of state-supported workforce development activities | present |
| II.B.1.b | b > b) State’s strategic vision and goals for an educated skilled workforce | present |
| II.B.1.c | b > c) Strategy for joint planning and coordination | present |
| II.B.1.d | b > d) State leadership funds (Table 2) | present |
| II.B.2.a | b > 2.Implement Career and Technical Education Programs and Programs of Study > a) Supported CTE programs and programs of study | present |
| II.B.2.b (i-iii) | b > b) Process and criteria for approving locally developed programs and programs of study; i. Promote continuous improvement in academic and technical skill attainment; ii. Expand access to career and technical education for special populations; iii. Employability skills in programs of study | present |
| II.B.2.c (i-vii) | b > c) Programs of Study and Career Pathways; i. Making information available; ii. Collaboration among recipients in program and programs of study development; iii. Use of labor market data for program of study development; iv. Equal access; v. Coordinate with state board for career pathways; vi. Collaboration among secondary, postsecondary and employer; vii.Improve outcomes and reduce performance gaps | present |
| II.B.2.d | b > d)Opportunity for Dual or Concurrent enrollment | present |
| II.B.2.e | b > e) Involvement in planning, development, implementation, and evaluation of CTE programs | present |
| II.B.2.f, II.B.2.g | b > f) Local application template & g) CLNA template ("See appendix C: Perkins Application and CLNA templates") | partial (2 rows): pointer; the "Other Appendices" node was not fetched |
| II.B.2.h | b > h)Size, Scope and Quality (Table 11) | present |
| II.B.3.a | b > 3. Meeting the Needs of Special Populations | partial: answers by cross-reference ("addressed in 2(a)(ii) … and 2(a)(iv)", which are b.ii and c.iv) plus partner and training lists |
| II.B.4.a | b > 4. Preparing Teachers and Faculty | present |
| II.C.1 | c. Fiscal Responsibility > 1. Agency’s approval of eligible recipients for funding | present |
| II.C.2 | c > 2. Distribution of funding - Secondary and Post-Secondary; 3 &4. Allocation amounts (consortia) | present |
| II.C.3 | c > 5. School district boundary changes | partial: no word on LEAs without boundaries |
| II.C.4, II.C.5 | c > 6 & 7. Secondary and Post-Secondary Waiver | present (2 rows) |
| II.C.6 | c > 8. Reserve Funds | present |
| II.C.7 | c > 9. Establish a baseline ($134,351,297, continuing) | present |
| II.D.1 | d. Accountability for Results > Indicator of Program Quality | present |
| II.D.2 | d > Levels of Performance (Table 13, FY 2025 to FY2028) | present |
| II.D.3 | d > Procedures for Determining Levels of Performance (a. Public comment.; b. Process to determine levels of performance) | partial: alignment with other laws not addressed; "Table 14 Actual Performance Levels" is an image |
| II.D.4 | d > Written response to comments of State determined levels | present |
| II.D.5 | d > How Oklahoma will address disparities or performance gaps | partial: no third-year step |
| III.A, III.B, III.C | Not on the DOL portal | absent (3 rows) |
| IV Budget | Not on the DOL portal | absent |
| V SDPL form | Inside II.D.2 (Table 13) | present |

**Not in the Guide (F):** an overview "Comprehensive local needs assessment process" (Table 3, six CLNA steps)
placed ahead of item a; rubrics used to score local applications (Tables 5-8); the Governor's nine-strategy
workforce table (Table 1); the program evaluation process (Table 4) with CareerTech rule citations (780:10-7-3);
the answer "3 &4. Allocation amounts", which replies to DOL prompts the current Guide dropped; staff contact
details; and the board approval date (March 28, 2024). Of 22 inline images in the answers, the alt text checked
names the chart (for example "Professional Development for Classroom Management Chart") and gives no data.

**How revisions are published (F):**

- Each WIOA cycle is a separate node tree: "Oklahoma PYs 2024-2027" (node 452081) and "Oklahoma PYs 2026-2027
  (Mod)" (node 585366). Each Perkins block links to its "corresponding narrative from PYs 2024-2027". For Oklahoma
  that narrative reads "Narrative not saved yet.", because Perkins was not in the 2024 plan.
- The Mod restates each block in full. Its text is dated 2024 throughout: public comment "March 29 – April 29,
  2024", board approval "March 28, 2024", Governor's input "April 2, 2024". It looks like Oklahoma's 2024 standalone
  plan moved into the 2026 Mod. Whether it was edited on the way is UNVERIFIED.
- The portal's download map lists no file for any 2026 entry (23 jurisdictions); 2024 entries offer a DOCX.

### 3.3 Washington: "Perkins V State Plan Program Year 2026-2027" (PDF)

Each item is labelled `PLAN CONTENT` followed by the line quoted below, then the Guide prompt and the answer, often
split into SECONDARY and POSTSECONDARY. Where there is no label, the quoted line is the item's printed opening.

| Guide item | Section heading(s), as extracted | Coverage |
|---|---|---|
| I Cover page | None (title page only: "Perkins V State Plan", "Program Year 2026-2027 Washington", "August 2026") | absent |
| II.A.1 | a. Plan Development and Consultation > Introduction; "1. Describe how the State plan was developed in consultation with the stakeholders …" | present |
| II.A.2 | "2. Consistent with section 122(e)(1) of Perkins V …" (answer "N/A") | partial: answered N/A |
| II.A.3 | "3. Describe opportunities for the public to comment in person and in writing on the State plan." | present |
| II.B.1.a-c | b. Program Administration and Implementation > 1. State’s Vision for Education and Workforce Development > Section 122 (d)(1); Section 122 (d)(2); Section 122 (d)(3) | present (3 rows) |
| II.B.1.d | "(d)Describe how the eligible agency will use State leadership funds …" | present |
| II.B.2.a | Section 122 (d)(4)(A) > "2. Implementing Career and Technical Education Programs and Programs of Study" | present |
| II.B.2.b | Section 122 (d)(4)(B); Section 122 (d)(4)(B)(i); Section 122 (d)(4)(B)(ii); Section 122 (d)(4)(B)(iii) | present |
| II.B.2.c | Section 122 (d)(4)(C)(i); Section 122 (d)(4)(C)(ii); Section 122 (d)(4)(C)(iii); Section 122 (d)(4)(C)(iv); Section 122 (d)(4)(C)(v); Section 122 (d)(4)(C)(vi); Section 122 (d)(4)(C)(vii) | present |
| II.B.2.d, e | Section 122 (d)(4)(D); Section 122 (d)(4)(E) (and again at Section 122 (d)(12) at the end of the plan) | present (2 rows) |
| II.B.2.f, g | Section 122 (d)(4)(F); Section 122 (d)(4)(G) ("Note: The form templates submitted with the 2024 State Plan are unchanged") | absent (2 rows): pointer only |
| II.B.2.h | Section 122 (d)(4)(H) | present |
| II.B.3.a (i-v) | PLAN CONTENT Section 122 (d)(9) > 3. Meeting the Needs of Special Populations; (i.) to (v.) | present |
| II.B.4.a | PLAN CONTENT Section 122 (d)(6) > 4. Preparing Teachers and Faculty | present |
| II.C.1 | c. Fiscal Responsibility > Section 122 (d)(5)(A); Section 122 (d)(5)(B); Section 122 (d)(5)(C) | present |
| II.C.2 | Section 122 (d)(8)(A); Section 122 (d)(8)(B) | present |
| II.C.3 | "5. Describe how the eligible agency will adjust the data used to make the allocations …" | present |
| II.C.4, II.C.5 | "6. If the eligible agency will submit an application for a waiver to the secondary allocation formula …"; "7. … postsecondary …" ("Not applicable at this time.") | present (2 rows) |
| II.C.6 | Unnumbered: "If the eligible agency will award reserve funds to eligible recipients under section 112(c) of Perkins V …" | present |
| II.C.7 | Section 211 (b)(1)(D) > "8. Provide the State’s fiscal effort per student …" | present |
| II.D.1, II.D.2 | d. Accountability for Results > "1. Identify and include at least one (1) …"; "2. Provide on the form in Section V.B …" (SECONDARY and POSTSECONDARY tables) | present (2 rows) |
| II.D.3 | Section 122 (d)(10) > "3. Description of the procedure the eligible agency will adopt …" (a), (b), (c) | present |
| II.D.4 | PLAN CONTENT Section 113(b)(3)(B) > "4. Provide a written response …" ("No comments were received.") | present |
| II.D.5 | Section 122(d)(11) > "5. A description of how the eligible agency will address disparities …" (years 1 to 4 set out) | present |
| III.A, III.B, III.C | Section 122(d)(13) ("The Workforce Board will upload and sign electronically all required assurance forms into the Perkins portal …") | absent (3 rows): pointer |
| IV Budget | No 14-line form; allocations by recipient appear under DOL items 3-4 | absent |
| V SDPL form | Inside II.D.2 | present |

**Not in the Guide (F):** a Perkins "Mission – Vision – Values" statement and its alignment with the state's
combined plan, Talent and Prosperity for All; a paragraph on "the pillars of America’s Talent Strategy"; the "FY 26
Secondary Allocations" for every school district, compact and skill center, and the postsecondary allocation for
every college (DOL items 3 and 4, about 700 lines of the text); data notes on military and Peace Corps placement and
on a non-binary gender option; and a second copy of §122(d)(12) at the end.

**How revisions are published (F):**

- The Workforce Board's Perkins page links "Washington's 2026 Perkins State Plan" ("approved by the Office of
  Career and Technical Education") and, below it, "Washington’s 2025 Perkins State Plan". Each is a separate file:
  the 2026 file is a formatted PDF dated August 2026; the 2025 file is the ED portal export printed 07/25/2025. The
  page's other PDF, `WA2025Full.pdf`, is the 2024-25 Consolidated Annual Report, not a plan.
- Each year's file restates the whole plan. The 2025 export opens with a review form giving OCTAE's approval date
  for each part: cover page, narrative descriptions, statutory assurances, EDGAR certifications, other forms,
  budget, and both SDPL tables (06/02/2025; other forms 06/04/2025). Then come cover items A-I, the four narrative
  blocks with prompts, the assurances, the EDGAR certifications, the 14-line budget, both SDPL forms and a
  certification. The III.C forms themselves are not printed. Checkbox states are lost in text extraction (as 02
  found).
- The narrative says each year changed SDPLs only. For FY 2024 the state "put forward non-substantive revisions to
  our previous four-year plan to include establishment of State Determined Performance Levels(SDPLs) for FY
  2024-28". For 2025-26 and 2026-27 it reports "changes to SDPL’s only" with no substantive changes. Yet the 2026
  PDF has text the 2025 export lacks: the "America’s Talent Strategy" paragraph, "Washington’s Perkins V State Plan
  is intentionally aligned …", "targeted universalism", and "universal access" on 9 lines against 0. The counts come
  from line-wrapped text, so they are lower bounds.
- The same narrative also sits on the DOL portal as "Washington PYs 2026-2027 (Mod)" (block a compared, §2).

---

## 4. Across the three plans

| | Oregon | Oklahoma | Washington |
|---|---|---|---|
| Rows present / partial / absent (35 rows, this note's tables) | 19 / 11 / 5 | 23 / 7 / 5 | 27 / 1 / 7 |
| Written to the Guide's order | No: by three outcomes | Yes: by the DOL template, state lettering | Yes: by the DOL template, prompts quoted |
| Cover page, assurances, forms | Not published | Not published | Not in the 2026 PDF; in the 2025 portal export |
| Budget form | FY 2023 form as Appendix H | Not published | Not in the 2026 PDF; in the 2025 portal export |
| SDPLs | Appendix I | Inside II.D | Inside II.D; also the 2025 export's forms |
| Local application and CLNA templates | Linked guides | Pointer to an appendix | Pointer to the 2024 submission |

Findings that bear on slicing:

1. **Items that can't be located get merged, split or cross-referenced.** Oklahoma answers f and g together, 3 and
   4 together, 6 and 7 together, and answers 3.a by pointing elsewhere. Washington answers §122(d)(12) twice.
   Oregon answers special populations under four headings in two files. A one-item-one-passage cut either
   duplicates text or leaves items empty.
2. **The parts that make a plan comparable as data (cover page, budget, SDPLs) are forms.** Two states put SDPLs
   into the narrative. The budget is public only through a portal export or a stale appendix.
3. **Prompt and answer are separable in only one format, and not always even there.** The DOL node pages hold the
   portal's prompt and the state's answer in separate elements, the answer in `div.plan-answer__value` (F).
   Washington typed the prompts into its own answer as well, so its answer div repeats them; Oklahoma's does not.
   Washington's PDF and the DOL DOCX export print prompts and answers in one stream. Telling them apart there means
   matching the known prompt text.
4. **Figures are images.** Oregon's charts carry their data in alt text (for example Figure 3's allocation
   breakdown). Oklahoma's 22 inline images carry titles only.

---

## 5. Does the Word files' heading structure survive text extraction?

Tried on Oregon's main DOCX and nine appendix files, on the DOL portal's DOCX export of "Washington PYs 2024-2027"
(4,271,082 bytes), and on Washington's PDFs.

| File | Method | Result (F) |
|---|---|---|
| Oregon main DOCX | `unzip` + `lxml` on `word/document.xml` and `styles.xml` | 19 paragraphs in Word heading styles (11 "heading 1", 8 "heading 2"), 4 of them empty. 29 "Subtitle" and 26 "Title" paragraphs (chart titles, run-in heads such as "Leadership Set Asides", the appendix list) carry no outline level. 0 tables |
| Oregon main DOCX | `pandoc -t gfm` and `-t json` | Same 19 Header blocks at levels 1-2, empty ones included (`## ` and `# ` lines). Subtitle and Title paragraphs become ordinary paragraphs. The table of contents comes through as a list of links with page numbers. Image alt text kept |
| Oregon main DOCX | `pandoc -t plain` | Heading text kept as plain lines; heading marks lost |
| Oregon appendices | `lxml` outline | Levels inconsistent: E's only heading is "heading 2"; I opens with "heading 2" then repeats its title as "heading 1"; J styles one glossary entry as "heading 1"; D nests "heading 3" under "heading 2". One error is in the source, not the extraction: I's heading reads "S1: Postsecondary Placement", its table row "3S1" |
| Oregon appendices F, H, I | `pandoc` | Tables kept (grid tables in plain text, HTML or pipe tables in GFM) |
| DOL DOCX export (Washington 2024-2027) | `lxml` outline; `pandoc -t gfm` | Clean hierarchy: 1 "heading 1", 10 "heading 2", 25 "heading 3", 118 "heading 4", 242 "heading 5", 135 "heading 6", 6 "heading 7"; 114 tables. The Perkins section is "heading 3" under "heading 2" "VII. Program-Specific Requirements for Combined State Plan Partner Programs", with "heading 4" blocks a-d. It ends at the next "heading 3" (TANF): 2,676 lines of GFM. Prompts and answers are not marked apart |
| Washington 2026 PDF | `pdfinfo -struct` | Tagged, but no heading elements: 1,241 P, 17 Table, 21 L. Every label ("b. Program Administration and Implementation", `PLAN CONTENT`) is a paragraph |

**Answer:** yes, Word headings survive extraction when the converter reads styles (XML, pandoc GFM or JSON), and
no when it writes plain text. Survival is not the problem. Agency authors use heading levels unevenly, run some
heads in as Subtitle or bold text, and leave headings empty. The heading tree of an agency-authored file is
display structure. It is a safe cut point only in machine-generated files such as the DOL export.

---

## 6. Recommendations

### 6.1 Slicing unit

| Option | For | Against |
|---|---|---|
| A. Whole plan as one document | Simplest; one instrument, one document; nothing editorial | 9,000 to 29,000 words in one document. Under the sibling's "Tags are per document … No per-passage tagging", every tag applies to every plan, so tags filter nothing. The toolkit (local checkout 0076109) cuts at about 3,200 characters on paragraph breaks (`semantic/build.py`) and ranks the best chunk per document (`semantic/search.py`), so item boundaries play no part |
| B. One document per Guide item | Maximum precision for "show item X for every state" | Not possible for Oregon without editorial reassembly. Item numbers differ between the three prompt versions (§1.3). States merge, split and cross-reference items (§4). About 29 small documents per state, some empty or "N/A" |
| C. One document per Guide block (II.A, II.B, II.C, II.D), plus SDPL and budget forms as their own documents where published; one document per published file where the plan isn't written to the Guide | The DOL portal publishes exactly these blocks as separate nodes, so the cut is the source's own. Washington's PDF prints the same four block heads. Tags become meaningful (II.C → `funding`, II.D → `accountability`). Oregon's files already split along Guide lines in several places (Appendix A ≈ II.A, F = II.B.2.h, H = IV, I = V) | Oregon's main file mixes blocks, so it stays one document. II.B is large (about 10,000 words in Oklahoma) |

**Recommendation: C.** Cut only where the source marks a boundary, and no finer than a Guide block. II.B could be
split into B.1-B.4 later: Oklahoma and Washington both print those heads, but the cut would rest on text patterns,
not on node or file boundaries. For item-level comparison, keep a **crosswalk** in curator metadata. One row per
Guide item, keyed by statutory citation, gives the document id, the heading as printed, and present, partial or
absent. That fills 03's `perkins_provisions` field (decision 8) for each block document and serves "item
122(d)(4)(H) for every state" without cutting text the source didn't cut. Mirror full text, prompts excluded from
the state's text (question 3), including the long allocation tables.

### 6.2 Editions and revisions

Under the sibling rule (spec rule 6: "In force only. A replaced instrument is removed; git history is the record"):

1. **The edition in force** is the submission for the current program year: today PY 2026-27, FY 2026 funds. Read
   it from the state's or DOL's current publication. Oregon: the 2024-2028 plan as edited in place. Oklahoma: the
   2026 Mod. Washington: the August 2026 plan.
2. **Stable document ids per state and block** (for example `wa-perkins-plan-ii-c`, `or-perkins-plan-appendix-i`).
   A new year's approved submission overwrites the same files. The commit is the revision record and git history
   keeps the prior text. No "base plus revision" pairs, because none of the three sources publishes one: Washington
   restates the whole plan each year, the DOL portal keeps each cycle as a complete set of blocks, and Oregon edits
   one file.
3. **The one exception.** A state whose base narrative and revision are published apart, each still in force (for
   example an SDPL-only form beside a 2020 narrative), gets both as documents. The form document is replaced each
   year. None of the three plans read is in this shape. Whether any state is, is UNVERIFIED.
4. **Superseded editions are not ingested.** That covers ED's 2020 S3 copies and ODE's "Previous Versions".
   `supersedes` records the citation and URL of what was replaced. This departs from 01 §5, which proposed carrying
   ED's 2020 copy as a superseded edition, and answers 04 question 4 and 03 decision 9.
5. **Re-fetch the whole plan each year.** Washington's "No substantive changes" year changed narrative text (§3.3),
   so a claimed SDPL-only revision is not evidence the narrative is unchanged.
6. **Edition fields** (03 §6): `program_year`; `plan_years` (the four-year cycle); `plan_submission` from cover item
   F where a portal export shows it; `combined_plan`; an approval date only where the source prints one (ODE's page:
   2024-07-01; Washington's 2025 review form: per-part dates). Otherwise record the fetch date and the date the file
   prints (Oregon's header "May 2025"). This bears on 04 question 5 (Oregon's "2024-2028" against "2024-2027").

### 6.3 Cutting a combined plan's Perkins sections

1. **Find the plan.** `https://wioaplans.dol.gov/` embeds a JSON settings block. Under
   `sp_display.download_plan_form.state_plans`, each state lists, per year, a plan `url` (node) and a `pdf`
   download, which may be DOCX or null. That avoids the gated `/plan-search` (F).
2. **Check Perkins is in it.** The plan node's "Combined Plan Partner Program(s)" list must name "Career and
   technical education programs authorized under the Carl D. Perkins …". Oklahoma's 2024 plan did not; its 2026
   Mod did (F).
3. **Take the four blocks.** Under "VII. Program-Specific Requirements for Combined State Plan Partner Programs",
   the Perkins entry links four child nodes: "a. Plan Development and Consultation", "b. Program Administration and
   Implementation", "c. Fiscal Responsibility", "d. Accountability for Results". Each node's title ends with a
   section UUID. It was the same for both states and both cycles checked (`1facf6fa-…` for block a), so the block can
   be identified without parsing its text (F).
4. **Take the answer, not the portal's prompt.** Use `div.plan-answer__value`. Treat "Narrative not saved yet." as
   empty. The `previous-year-link` names the prior edition's node. Some states paste the prompts into their answer
   (Washington does). Those copies are part of the state's text as published and stay in.
5. **Prefer the HTML nodes to the DOCX download.** The DOCX cuts cleanly (§5), but it mixes prompts with answers,
   and no 2026 Mod has a download yet.
6. **What the WIOA portal lacks** (cover page, assurances, budget form, and SDPLs unless the state puts them in
   block d) comes from a Perkins-portal export where the state posts one (Washington 2025). Otherwise it becomes a
   field or a stub.
7. **Corpus boundary.** Only the Perkins blocks go to this corpus. The same plan's AEFLA (Title II) sections go to
   corpus 2 (03 decision 6; one document, one corpus).

### 6.4 Text extraction for Word files

Convert DOCX with `pandoc -t gfm` (or the JSON AST), never `-t plain`. Keep headings as display structure inside a
document. Use heading styles as cut points only in machine-generated exports (the DOL DOCX). Keep image alt text,
since Oregon's chart data lives there. `python-docx` was not needed: `zipfile` + `lxml` read styles and outline
levels directly.

---

## 7. Questions for the owner

1. **Slicing unit:** accept block-level documents (6.1 C), or keep one document per plan file (A)?
2. **Source of record for combined-plan states:** the DOL portal nodes (federal host, prompt and answer apart), or
   the state's own file (Washington's PDF)? Recommended: DOL nodes, with the state's file as a watch page. This
   answers 02 question 2.
3. **Guide prompts in the document:** leave them out of the state's text (recommended), or keep them under a
   designated heading as context?
4. **Oregon's Appendix K** is the whole CTE Policy Guidebook. One document, one corpus says it is held once. Hold it
   as a `procedures` document (04 §5), with the plan pointing to it?
5. **Crosswalk key:** statutory citation (recommended) rather than Guide number?
6. **Missing forms:** ask ODE and Oklahoma CareerTech for their Perkins-portal exports (cover page, assurances,
   budget, SDPLs as filed), or record those items as stubs?
7. **Edition date** where a state prints none: fetch date plus the file's own printed date, as in 6.2(6)?

---

## Access problems and gaps

| Item | Status |
|---|---|
| `python-docx` | Not installed for `python3 -I`; stdlib `zipfile` + `lxml` and `pandoc` used instead. Nothing installed |
| DOL `/plan-search` | Gated (02); not needed, the home page's settings JSON lists every plan node |
| Oklahoma "Other Appendices" node (604746) | Not fetched; whether Appendix C (local application and CLNA templates) is attached is UNVERIFIED |
| Washington 2026 Mod blocks b-d on the DOL portal | Not fetched; only block a compared with the PDF |
| Which of the 23 jurisdictions with a 2026 WIOA entry include Perkins | Not checked (23 node fetches); 02's figure of 21 combined states stays S |
| `perkins.ed.gov` | Login portal; not tried. Oregon's and Oklahoma's filed cover pages, assurances, budgets and SDPL forms are not public as far as found |
| Oregon annual revisions for FY 2025 and FY 2026 | None on ODE's page; whether they were filed is UNVERIFIED |
| Oregon appendices C, D, J | Read for headings and size, skimmed; G (rubric PDF) and K (guidebook) not re-read (04 read them) |
| Images | Oregon's charts and Oklahoma's 22 figures are images; only alt text is text. No OCR attempted |
| Reginfo copy of the Guide | Not re-read; differences from the PCRN copy beyond the SDPL columns are UNVERIFIED |
| Toolkit chunking | Read in the local checkout `corpus-toolkit` 0076109 (2026-09-11), not the current release |
| Guide statute citations | Taken from the Guide; not checked against the statute in this pass |

## Sources

All fetched 2026-11-19 (F) unless marked.

Federal:

- Perkins V State Plan Guide, OMB 1830-0029, exp. 1/31/2028 (PCRN copy):
  https://s3.us-east-1.amazonaws.com/PCRN/docs/FINAL_1830-0029_Perkins_State_Plan_Guide_Revision_Instrument_exp01.31.2028.pdf
- DOL WIOA State Plan Portal home (settings JSON with the state/year plan map): https://wioaplans.dol.gov/
- Oklahoma PYs 2026-2027 (Mod): https://wioaplans.dol.gov/node/585366 ; Perkins blocks
  https://wioaplans.dol.gov/node/688251 , /node/688536 , /node/688821 , /node/689106
- Oklahoma PYs 2024-2027: https://wioaplans.dol.gov/node/452081 ; Perkins blocks (empty)
  https://wioaplans.dol.gov/node/543856 , /node/544141 , /node/544426 , /node/544711
- Washington PYs 2026-2027 (Mod): https://wioaplans.dol.gov/node/585436 ; block a
  https://wioaplans.dol.gov/node/688321
- Washington PYs 2024-2027 DOCX export:
  https://wioaplans.dol.gov/sites/default/files/pdfs/state-plan/2025/Washington_PYs_2024-2027%20%281%29.docx

Oregon (ODE):

- Plan page: https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Oregon-CTE-State-Plan.aspx
- Plan: https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/CTE%20State%20Plan%202024-28.docx
- Appendices, under `https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/`:
  `CTE%20State%20Plan%2024-27_Appendix%20A_2024%20Community%20Partner%20Engagement.docx`,
  `…Appendix%20B_CTE%20Needs%20Assessment.docx`,
  `…Appendix%20C_Implementing%20the%20Plan%e2%80%93Proposed%20Partner%20Actions.docx`,
  `CTE%20State%20Plan%2024-28_Appendix%20D_CTE%20Without%20Limits%20Action%20Plan%202024-2028.docx`,
  `…Appendix%20E_CTE%20Program%20Approval%20Process%20%281%29.docx`,
  `…Appendix%20F_CTE%20Program%20Size%2c%20Scope%2c%20and%20Quality.docx`,
  `…Appendix%20H_Perkins%20Budget%202023-2024.docx`, `…Appendix%20I_Performance%20Targets.docx`,
  `…Appendix%20J_CTE%20State%20Plan%20Glossary%20%281%29.docx`
- In-plan links checked (HEAD): `…Appendix%20D_CTE%20Without%20Limits%20Action%20Plan%202024-2027.docx` (404);
  `…Appendix%20J_CTE%20State%20Plan%20Glossary.docx` (200);
  https://www.oregon.gov/ode/learning-options/CTE/Documents/CTE%20Policy%20Guidebook_FINAL.pdf (404)

Washington (Workforce Board):

- Perkins page: https://wtb.wa.gov/about-us/carl-perkins-cte/ (the older path
  https://wtb.wa.gov/planning-programs/career-technical-education/ returns 404)
- 2026-27 plan: https://wtb.wa.gov/wp-content/uploads/2026/08/26.27-State-Plan-formatted-8.25.26.pdf
- FY 2025 portal export: https://wtb.wa.gov/wp-content/uploads/2025/10/StatePlan_WA_2025-7.25.25-download.pdf
- 2024-25 CAR (set aside; not a plan): https://wtb.wa.gov/wp-content/uploads/2026/06/WA2025Full.pdf

Project and platform (read locally):

- This repo's `docs/research/01-prior-art.md`, `02-source-availability.md`, `03-domain-taxonomy.md`,
  `04-oregon-inventory.md`
- Sibling spec, rules 3 and 6: `states-it-governance/docs/spec.md` (local checkout of OregonAI/states-government-it)
- Toolkit chunking: `corpus-toolkit/corpus_toolkit/semantic/build.py` (local checkout 0076109)
