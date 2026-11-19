# 04 — Oregon CTE instrument inventory and platform overlap

Researched 2026-11-19 for issue #4. Not legal advice. It covers every Oregon instrument corpus 1 (CTE and
Perkins) could hold, which of them the OregonAI platform already mirrors, the pages to watch for changes, and
Oregon examples for the open boundary questions in the taxonomy ticket (#3).

## How to read this

Evidence tags:

- **F**: the page or file was fetched and read in this pass. "F (link)" means the link and its label were read on
  a fetched page but the linked file was not opened.
- **S**: seen only in a search-result snippet; the page itself was not opened. Treat it as a lead.
- **UNVERIFIED**: not confirmed. Anything marked "(memory)" is a recollection, not a finding.
- **BLOCKED**: the site refused the fetch, returned 404, or served only a JavaScript shell.

Platform lookups are given as corpus id plus document id, exactly as the OregonAI Corpus gateway returned them.
**ERF** = `executive-regulatory-frameworks` (overview: commit `2ff3da472 2026-11-18`, 39,002 statute and 42,897
rule documents). **FR** = `federal-reference` (commit `4024dff 2026-11-18`, 711 documents). `list_corpora` reported
all eight corpora `reachable: true`. Every `resolve_citation`, `search`, `corpus_overview` and `get_document` call in
this pass returned `_gateway.complete: true` with every queried corpus in `corpora_answered`, so no lookup result
below comes from a corpus that was down. Lookups were by
`resolve_citation` on the exact citation. Search was used only where no citation exists (plans, guidance, executive
orders). Its hits are nearest neighbours and are reported as "no document found", never as proof of absence.

Method:

- ORS: 15 chapter pages fetched from oregonlegislature.gov (327, 329, 336, 340, 341, 342, 344, 345, 348, 350, 351,
  352, 657, 660, 285A), turned into text, and searched by section for "career and technical", "career pathway",
  "program(s) of study", "work-based learning", "Perkins", "vocational", "apprenticeship", "workforce", "career-related",
  "industry-recognized" and program-approval wording. Headings and quotes are from the 2025 Edition as served on
  2026-11-19. The 2026 A&R table was checked for later changes.
- OAR: the OARD chapter pages for 581 (ODE), 584 (TSPC), 589 (HECC CCWD) and 715 (HECC), then the division pages
  listed in section 3, searched the same way. Rule titles, authority and latest history lines are as OARD printed
  them on 2026-11-19.
- Plans and guidance: ODE and HECC pages, plus the U.S. Department of Education's OCTAE site and the PCRN file store.
- Fetches used `curl` with its default User-Agent, one request at a time, 1 to 1.5 seconds apart. Downloaded files
  stayed outside the repo.
- "None found" means none in the chapters, divisions and pages listed here. That is weaker than "none exist".
- Level (secondary, postsecondary, both) and scope calls (core, candidate, boundary) are this research's judgment.
  The boundary destinations follow the roadmap defaults in OregonAI/.github#4.

---

## 1. Summary

| Type | Found | In an OregonAI corpus (looked up) | Not in any corpus |
|---|---|---|---|
| Statute sections (ORS): core and candidate | 29 | 29, all ERF | 0 |
| Statute sections (ORS): boundary | 12 | 12, all ERF | 0 |
| Administrative rules (OAR): core | 32 rules in 6 groups | 32, all ERF | 0 |
| Administrative rules (OAR): boundary | 46 rules in 10 groups | 19 looked up, all ERF; 27 not looked up | not established |
| Perkins V state plan and its versions | 1 current plan with 11 appendices; 4 earlier versions; 1 federal approval letter; 1 draft | 0 | all (searches found no plan document) |
| HECC and ODE program-of-study, approval and Perkins guidance | 8 opened, 8 more linked | 0 | all (searches found no guidance document) |
| Executive orders on CTE | 0 found | n/a | n/a |
| Federal frame | 6 | 2 in FR (`pl-115-224`, `2-cfr-200`) | not found: the Perkins Act as amended and in force, 34 CFR Part 76. Not looked up: 2 OCTAE documents |

Main findings:

1. **All Oregon CTE statute and rule text is already in ERF, at section and rule level.** Everything the corpus would
   need to *write* is outside the platform: the Perkins state plan, its appendices, and the HECC and ODE guidance.
2. **ERF copies can lag.** ERF's `oar-589-006-0300` (retrieved 2026-08-28) predates the CCWD 1-2026 minor correction
   that OARD shows as filed and effective 2026-10-21, so its title lacks "Non-credit Training Certificate". ERF
   reports `upstream_tracking: "none"` for the ODE and TSPC CTE rules it was asked about (`oar-581-044-0220`,
   `oar-581-017-0287`, `oar-584-230-0020`), against `"manifest"` for the HECC rules (`oar-589-006-0050`,
   `oar-589-006-0300`). ORS text in ERF is the 2025 Edition retrieved 2026-07-20, and ORS 344.755 has a 2026 amendment
   (section 2.4).
3. **The federal government does not publish Oregon's current plan.** The PCRN explorer's code builds plan links
   only from 2019, 2020 and 2022 file names, and `OR_2024_State_Plan.pdf` returns 404. The adopted 2024 plan is available only from ODE. The posted
   file carries a "May 2025" page header and was last modified 2026-01-08 per its own metadata, but the ODE page has
   no revision note.
4. **ODE and HECC link different editions of the same guidebook:** ODE links the CTE Policy Guidebook 2025-2026 and
   HECC links the 2024-2025 edition (section 5).
5. **Inconsistencies inside the official texts** are listed in section 7.9.

---

## 2. Statutes (ORS)

Issuer of every row: Oregon Legislative Assembly. The Legislature serves one HTML page per chapter, so each section
would be a section slice of the chapter page (see section 8). Chapter URLs, all **F**:

- ch. 327: https://www.oregonlegislature.gov/bills_laws/ors/ors327.html
- ch. 329: https://www.oregonlegislature.gov/bills_laws/ors/ors329.html
- ch. 341: https://www.oregonlegislature.gov/bills_laws/ors/ors341.html
- ch. 342: https://www.oregonlegislature.gov/bills_laws/ors/ors342.html
- ch. 344: https://www.oregonlegislature.gov/bills_laws/ors/ors344.html. Chapter title: "Career and Technical
  Education; Education Related to Employment".
- ch. 350: https://www.oregonlegislature.gov/bills_laws/ors/ors350.html
- ch. 660: https://www.oregonlegislature.gov/bills_laws/ors/ors660.html

Level: Sec = secondary, Post = postsecondary, Both. Evidence for every row is **F** (read in the chapter page).

### 2.1 Core and candidate sections (29)

| Citation | Heading as printed (2025 Edition) | Administered by (per text) | Level | Scope | OregonAI |
|---|---|---|---|---|---|
| ORS 344.055 | Policy on career and technical education and employment training. | state policy, no agency named | Both | core | ERF `ors-344.055` |
| ORS 344.059 | Advancement of policy on career and technical education by Department of Education. | ODE | Sec | core | ERF `ors-344.059` |
| ORS 344.062 | Advancement of policy on career and technical education by Teacher Standards and Practices Commission. | TSPC | Sec | core (CTE teacher preparation) | ERF `ors-344.062` |
| ORS 344.070 | Revolving accounts for federally sponsored education or training; rules. | Superintendent or CCWD Director, under HECC rules | Both | core | ERF `ors-344.070` |
| ORS 344.075 | Career and Technical Education Revitalization Grant Program; rules. | ODE, with a joint ODE-BOLI committee | Sec | core (grant program) | ERF `ors-344.075` |
| ORS 344.077 | Career and Technical Student Organization Grant Program; rules. | ODE | Sec | core (grant program) | ERF `ors-344.077` |
| ORS 344.080 | Reimbursement vouchers; accounts and records; bond; rules. | Superintendent or CCWD Director; HECC | Both | core | ERF `ors-344.080` |
| ORS 344.090 | Procedure when training and educational programs are no longer needed, or when advances are improperly handled or accounted for. | Superintendent or CCWD Director | Both | core | ERF `ors-344.090` |
| ORS 344.095 | Frontier Learning Network program; grant. | ODE | Sec | core (grant program) | ERF `ors-344.095` |
| ORS 344.100 | Acceptance of provisions of federal Act. | the State | Both | core. The section identifies the federal Act only by a quoted purpose clause, not by name; which Act it means is UNVERIFIED | ERF `ors-344.100` |
| ORS 344.120 | Payment of claims approved by State Board of Education. | State Board of Education; DAS | Both | core | ERF `ors-344.120` |
| ORS 344.125 | Collaboration by state agencies on issues related to career and technical education; joint report. | ODE, CCWD, BOLI | Both | core | ERF `ors-344.125` |
| ORS 344.130 | Cooperation by district school boards to establish career and technical education. | district school boards; State Board | Sec | core | ERF `ors-344.130` |
| ORS 344.141 | Website for information related to career and technical education. | ODE | Sec | core | ERF `ors-344.141` |
| ORS 344.742 | Materials regarding opportunities to work as apprentice; provision of materials to schools, students, parents and guardians. | ODE with BOLI Apprenticeship and Training Division | Sec | core (youth apprenticeship and work-based learning; see 7.4) | ERF `ors-344.742` |
| ORS 344.745 | Youth apprenticeship, training and work based learning programs; number of participants; qualifications; guidelines; credit. | State Apprenticeship and Training Council and ODE | Sec | core (as above). Participants "must be enrolled in a high school career and technical education program" | ERF `ors-344.745` |
| ORS 344.750 | Ratios of apprentices or trainees; rules; workers’ compensation coverage required; wages; hours; removal. | State Apprenticeship and Training Council | Sec | core (as above) | ERF `ors-344.750` |
| ORS 344.753 | Employers eligible for reimbursement for costs of training programs; education service credits. | not stated in the section's opening | Sec | core (as above; a reimbursement program) | ERF `ors-344.753` |
| ORS 344.755 | Loss of eligibility for tax credit and for program participation. | apprenticeship committee; Department of Revenue | Sec | core (as above). Amended in 2026 (section 2.4) | ERF `ors-344.755` |
| ORS 344.757 | Gifts and grants. | ODE and BOLI | Sec | core (as above) | ERF `ors-344.757` |
| ORS 327.372 | Funding for activities related to science, technology, engineering and mathematics education and to career and technical education; report. | ODE, on recommendations of the STEM Investment Council (40%) and the ORS 344.075 committee (60%) | Sec (recipients may include community colleges and universities, subsection (5)) | core (funding; the "Secondary Career Pathway" funding, see 581-017-0287) | ERF `ors-327.372` |
| ORS 327.820 | Connecting to the World of Work Program; strategic investments for program. | State Board; ODE | Both (grades 6 to 12 and community colleges) | candidate (STEM and CTE mixed) | ERF `ors-327.820` |
| ORS 327.865 | Portion of funds for career and technical education. | school districts (Measure 98 fund, ODE) | Sec | core (funding; one of three uses in ORS 327.850-327.895) | ERF `ors-327.865` |
| ORS 327.910 | Coordination between Department of Education and Oregon FFA Association for agricultural education courses. | ODE with Oregon FFA Association | Sec | core | ERF `ors-327.910` |
| ORS 327.915 | Grants to manage programs of study in agricultural science and technology. | ODE | Sec | core (grant program) | ERF `ors-327.915` |
| ORS 329.885 | School-to-work transitions and work experience programs; funding; eligibility for grants. | ODE | Both (secondary schools and community colleges) | candidate (work-based learning grants) | ERF `ors-329.885` |
| ORS 341.655 | Distribution of federal funds for career and technical education. | CCWD Director approves the programs | Post | core | ERF `ors-341.655` |
| ORS 350.170 | Advanced technology education and training grants and loans; public-private partnerships; requirements; rules. | HECC | Both (partners may include school districts and postsecondary institutions) | candidate (workforce training grants, not named CTE) | ERF `ors-350.170` |
| ORS 660.390 | Grant program for development of post-secondary career pathway programs; rules. | HECC | Post | core (grant program; career pathways). Enacted 2022 c.28 §4 and not added to ORS chapter 660 by the Legislature (note on the page) | ERF `ors-660.390` |

### 2.2 Boundary sections (12)

| Citation | Heading as printed | Why it is a boundary case | Default home | OregonAI |
|---|---|---|---|---|
| ORS 350.075 | Powers, duties and functions; investigation of student complaints; rules. | (3)(g): HECC "Approve or disapprove any significant change to the academic program of a community college or a public university". One paragraph covers CTE and academic programs alike. | 3 (governance), with 1 citing it | ERF `ors-350.075` |
| ORS 341.465 | Certificates and associate degrees; rules. | Community college boards award certificates and degrees "upon approval of the Higher Education Coordinating Commission". HECC's program approval page (section 9) says: "HECC approval is needed for new Career and Technical Education (CTE) academic programs, including certificates and associate degrees, as directed in Oregon Revised Statute (ORS) 341.465." | 1 or 3 | ERF `ors-341.465` |
| ORS 341.013 | Applied baccalaureate degrees; Bachelor of Science: Nursing degrees; approval process; funding; rules. | Cited by OAR 589-006-0300 as implemented law. | 3 | ERF `ors-341.013` |
| ORS 341.009 | Policy. | Community college mission; names CTE as half the comprehensive mission ((1), (9), (10)). | 3 | ERF `ors-341.009` |
| ORS 341.455 | Credit for career school courses; transcripting fee. | Career-school credit at community colleges, approved by the CCWD Director. | 6 or 4 | ERF `ors-341.455` |
| ORS 341.665 | Receipt of funds for apprenticeship programs. | Apprenticeship, which the roadmap leaves out of the plan. | out of plan | ERF `ors-341.665` |
| ORS 327.856 | High School Graduation and College and Career Readiness Fund; amounts available to fund. | Measure 98 fund that ORS 327.865 draws on. | 1 only as context for 327.865 | ERF `ors-327.856` |
| ORS 327.868 | Portion of funds for college-level educational opportunities for students in high schools. | Measure 98's college-credit use, which is dual credit. | 4 | ERF `ors-327.868` |
| ORS 327.874 | Requirements for use of moneys received by school districts. | Sets the CTE portion that 327.865(3) refers to, plus the other two uses. | 1 or 3 | ERF `ors-327.874` |
| ORS 327.180 | Allowed uses of grants from Student Investment Account. | General K-12 grants; one allowed use is "Career and technical education, including career and technical student organization programs". | out (general K-12 finance) | ERF `ors-327.180` |
| ORS 329.451 | High school diploma; modified diploma; extended diploma; certificate of attendance; grade level advancement; rules. | Lets districts require extra credits in "Courses provided as part of a career and technical education program"; also cited by ORS 344.075(3)(d). | out (K-12 standards) | ERF `ors-329.451` |
| ORS 344.840 | Career and technical instruction in public schools; reimbursement. | CTE instruction that school districts give, at DCBS request, to persons the Director of DCBS designates; it sits under the chapter heading "REHABILITATION OF WORKERS". | out | ERF `ors-344.840` |

### 2.3 Searched and left out

- **ORS 342.208**, "Model career pathways for instructional assistants to become licensed teachers." (F): a teacher
  workforce provision that shares the term "career pathways". Out. Not looked up on the platform.
- **ORS 344.415 to 344.425** (youth job development organizations; F): referenced by 344.070, 344.075 and 344.125,
  but about public-resource youth jobs. Out. Not looked up.
- **ORS 344.511 to 344.735** (vocational rehabilitation), **344.257 to 344.259** (continuing education) and
  **344.760 to 344.770** (adult literacy; corpus 2): in chapter 344 but not CTE. Not looked up.
- **ORS 660.300 to 660.440** other than 660.390 (WIOA, Prosperity 10,000, other workforce grants; F headings): out
  of plan as WIOA Title I and workforce.
- **ORS 327.013** (State School Fund distribution): contains no "career and technical" wording (F). None found for a
  CTE weight in the K-12 formula.
- **ORS 657.335 to 657.360** (unemployment training benefits; F headings): out.

### 2.4 Currency of the statute text

- Every ch. 344 page says: "ORS sections in this chapter were amended or repealed by the Legislative Assembly during
  its 2026 regular session." The 2026 A&R table
  (https://www.oregonlegislature.gov/bills_laws/lawsstatutes/2026OrLawAR.pdf, F) lists `344.755 A c.42 §15 (HB 4066) E`.
  No other section in sections 2.1 and 2.2 appears in it. ORS 340.005 (accelerated college credit, corpus 4) and
  660.380 and 660.385 (Prosperity 10,000, out) also appear. The amended text of 344.755 was not read.
- ERF's ORS copies say "2025 Edition" and were retrieved 2026-07-20 (`get_document` on `ors-327.372` and
  `ors-344.075`). They therefore cannot show the 2026 change to 344.755 either.
- ORS 327.372 was amended by 2025 c.386 §1 (history note, F). The ODE rules under it (581-017-0287 to -0297) were
  last filed in 2015 (section 3.1). Whether the rules still match the amended statute is UNVERIFIED.
- Oregon Legislature corpus: `measure-2025r1-hb2708` would have moved WIOA and workforce duties from HECC to BOLI. Its
  reference list includes ORS 341.655, 344.070-.125 and 660.390. The gateway's live status (queried
  2026-11-19T17:37:32Z) shows `CurrentLocation: "In House Committee"` and no chapter number, so it was not enacted.

---

## 3. Administrative rules (OAR)

Issuer per chapter: 589 is "Higher Education Coordinating Commission, Office of Community Colleges and Workforce
Development"; 581 is "Oregon Department of Education"; 584 is "Teacher Standards and Practices Commission"; 715 is
"Higher Education Coordinating Commission" (chapter names as listed on OARD,
https://secure.sos.state.or.us/oard/ruleSearch.action, F). The source of record is the OARD division page,
`https://secure.sos.state.or.us/oard/displayDivisionRules.action?selectedDivision=<id>`, with the ids below. This is
the URL pattern the sibling seed list uses. "Latest" is the first history line OARD printed for the rule.

### 3.1 Core rules (32)

**OAR 589-006, "COMMUNITY COLLEGE COURSE AND PROGRAM APPROVAL"**, division id 2685, F. Level: Post.
https://secure.sos.state.or.us/oard/displayDivisionRules.action?selectedDivision=2685

| Rule | Title as printed | Authority / implements | Latest | Scope | OregonAI |
|---|---|---|---|---|---|
| 589-006-0050 | Definitions | ORS 350.075 & ORS 350.150 / ORS 348.910, ORS 341.013 & ORS 341.465 | CCWD 5-2024, effective 11/14/2024 | core (shared with 3) | ERF `oar-589-006-0050` (effective_date 2024-11-14) |
| 589-006-0100 | General Community College Course and Program Approval Requirements | ORS 350.075 / ORS 341.465 & ORS 341.013 | CCWD 1-2024, effective 02/08/2024 | core (shared with 3) | ERF `oar-589-006-0100` |
| 589-006-0150 | Local Community College Responsibilities for Course and Program Approval | ORS 341.290 / ORS 341.465 & ORS 341.013 | CCWD 1-2024, effective 02/08/2024 | core (shared with 3) | ERF `oar-589-006-0150` |
| 589-006-0300 | Approval of Career and Technical Education Courses, Certificate of Completion, Non-credit Training Certificate, Associate of Applied Science Degree, Bachelor of Applied Science Degree, and Bachelor of Science: Nursing Degree Programs | ORS 350.075 / ORS 350.075 & ORS 341.013 | **CCWD 1-2026, minor correction filed 10/21/2026, effective 10/21/2026** | core | ERF `oar-589-006-0300`: **stale**. ERF title lacks "Non-credit Training Certificate", history starts at CCWD 1-2024, retrieved 2026-08-28 |
| 589-006-0350 | Maintaining Approval of Certificate of Completion, Associate of Applied Science Degree, Bachelor of Applied Science Degree, and Bachelor of Science: Nursing Degree Programs | ORS 350.075 / ORS 350.075 & ORS 341.013 | CCWD 1-2024, effective 02/08/2024 | core | ERF `oar-589-006-0350` |

**OAR 581-044, "WORKFORCE 2000 VOCATIONAL TECHNICAL EDUCATION PROGRAM"**, division id 2581, F. Level: Sec. It holds
the CTE Revitalization Grant rules (581-044-0220: "A Career and Technical Education Revitalization Grant Program has
been established").
https://secure.sos.state.or.us/oard/displayDivisionRules.action?selectedDivision=2581

| Rule | Title | Authority | Latest | OregonAI |
|---|---|---|---|---|
| 581-044-0210 | Definitions | ORS 344.075 | ODE 21-2013, 9-27-13 | ERF `oar-581-044-0210` |
| 581-044-0220 | Policy | ORS 344.075 | ODE 21-2013, 9-27-13 | ERF `oar-581-044-0220` (upstream_tracking "none") |
| 581-044-0230 | Eligibility | 2011 OL Ch. 683 Sec. 7 | ODE 11-2012, cert. ef. 4-2-12 | ERF `oar-581-044-0230` |
| 581-044-0240 | Criteria for Grant Awards | ORS 344.075 | ODE 21-2013, 9-27-13 | ERF `oar-581-044-0240` |
| 581-044-0250 | Grant Advisory Committee | ORS 344.075 | ODE 22-2015, 12-18-15 | ERF `oar-581-044-0250` |
| 581-044-0260 | Method of Awarding Competitive Grants | ORS 344.075 | ODE 21-2013, 9-27-13 | ERF `oar-581-044-0260` |

**OAR 581-017, "STRATEGIC INVESTMENTS"**, division id 2558, F. Level: Sec. Four CTE rule groups:
https://secure.sos.state.or.us/oard/displayDivisionRules.action?selectedDivision=2558

| Rules | Program (from the rule text) | Authority | Latest | OregonAI |
|---|---|---|---|---|
| 581-017-0287 Definitions, -0291 Purpose, -0294 Funding, -0297 Reporting | "Career Pathway Grant": "Career Pathway Funding means the funding allocation established by section 1, chapter 763, Oregon Laws 2015 (Enrolled HB 3072)", which is ORS 327.372 (history note 2015 c.763 §1). ODE calls it "Secondary Career Pathway". | 2015 OL Ch. 763 & Sec. 1 (Enrolled HB 3072) | ODE 25-2015, 12-18-15 (all four) | ERF `oar-581-017-0287`, `-0291`, `-0294`, `-0297` |
| 581-017-0450 Establishment, -0453 Eligibility, -0456 Criteria, -0459 Funding, -0462 Reporting | "The Oregon CTE Teacher Preparation Program" | same | ODE 12-2016, 2-5-16 (all five) | ERF `oar-581-017-0450`, `-0453`, `-0456`, `-0459`, `-0462` |
| 581-017-0466 Definitions, -0470 Establishment, -0474 Eligibility, -0478 Criteria, -0482 Funding, -0486 Reporting | "CTE Summer Youth Engagement Program Grant" | same | ODE 21-2016, 3-22-16 (all six) | ERF `oar-581-017-0466`, `-0470`, `-0474`, `-0478`, `-0482`, `-0486` |
| 581-017-0601 to -0616 (Definitions, Purpose, Funding, Eligibility, Criteria, Annual Report: FFA Summer Duty Extended Contract Grant) | FFA Summer Duty Extended Contract Grant (implements ORS 327.915) | 2019 OL Ch. 588, Sec. 3 (Enrolled HB 2444) | ODE 155-2019, adopt filed 12/16/2019 (all six) | ERF `oar-581-017-0601`, `-0604`, `-0607`, `-0610`, `-0613`, `-0616` |

No rule was found for ORS 344.077 (CTSO grants), 344.095 (Frontier Learning Network) or 660.390 (postsecondary
career pathway grants) in the divisions searched (581-013, -017, -022, -044, -045; 589-002, -006, -007, -008, -020;
715-010, -012, -017). Each of those statutes says rules "may" be adopted.

### 3.2 Boundary rules (46 in 10 groups)

| Rules (OARD division id) | Title as printed | Why boundary | Default home | OregonAI (looked up) |
|---|---|---|---|---|
| 589-006-0200 (2685) | Approval of Collegiate Courses | Academic (lower-division collegiate) approval inside the CTE approval division | 3 | ERF `oar-589-006-0200` |
| 589-006-0400 (2685) | Approval of Other Education Courses | ABE, GED, AHS and ESL ("Other education courses" in -0050(45)) | 2 | ERF `oar-589-006-0400` |
| 589-007-0100 to -0180, 9 rules (2686, "PROGRAMS") | Apprenticeship Definitions; Apprenticeship Related Training Courses, Work-Based Learning and Academic Credit; ... Contracts for Educational Services Between Community Colleges and Local Joint Committees | Apprenticeship related training at community colleges | out of plan | ERF `oar-589-007-0100`, `oar-589-007-0110`, `oar-589-007-0180` (other 6 not looked up) |
| 589-008-0200 (2687) | Use of Community College Instructors in High Schools | College faculty teaching at high school sites, which is dual credit staffing | 4 | ERF `oar-589-008-0200` |
| 589-002-0110, -0120 (2681, "COMMUNITY COLLEGE FUNDING") | Definitions; Community College Funding Distribution | The CC Support Fund formula weights "CTE/Workforce students" as a prioritized population (-0120(5)(d)(D)(iv)); -0110(5) defines CTE by activity codes | 3 | ERF `oar-589-002-0110`, `oar-589-002-0120` |
| 581-013-0005 to -0035, 7 rules (2555, "RULES IMPLEMENTING BALLOT MEASURE 98 (2016)") | Definitions; Equity Lens; Fund Administration; Eligibility; Biennial Plan; Reporting; Monitoring and Technical Assistance | Measure 98 rules covering CTE, college-level and dropout-prevention uses together | 1 for the CTE parts | ERF `oar-581-013-0005`, `oar-581-013-0025` (other 5 not looked up) |
| 581-017-0301 to -0333, 12 rules (2558) | Definitions; Fiscal Agent for CTE and STEM Grants; Regional STEM Hubs and STEM Innovation Grant rules | Mostly STEM; -0301 and -0302 also cover CTE | out, or 1 for -0302 | ERF `oar-581-017-0301`, `oar-581-017-0302` |
| 581-022-2000, -2055 (2563) | Diploma Requirements; Career Education | K-12 standards. -2055: career education plans "may include career and technical education" | out | ERF `oar-581-022-2000`, `oar-581-022-2055` |
| 584-230-0020 to -0110, 9 rules (division 230, "CAREER AND TECHNICAL EDUCATION (CTE) TEACHING LICENSES", id 2665 from the chapter page) and 584-420-0050 | Preliminary CTE Teaching License ... Reinstatement of CTE Teaching Licenses; Preliminary CTE License: Program Standards | CTE teacher licensure | open (see 7.6) | ERF `oar-584-230-0020` (upstream_tracking "none"), `oar-584-230-0050`, `oar-584-230-0110`, `oar-584-420-0050` |
| 715-017-0005 (4666, "Academic Policy") | Definitions | Accelerated learning: "Assessment Based Learning Credit may include Career and Technical Education courses" | 4 | ERF `oar-715-017-0005` |

Rule titles for the 584-230 group come from the OARD chapter page for 584
(https://secure.sos.state.or.us/oard/displayChapterRules.action?selectedChapter=180, F). The division page itself was
not fetched.

---

## 4. Perkins V state plan, its versions and the federal approval

Issuer: Oregon Department of Education, "In partnership with the Oregon Higher Education Coordinating Commission"
(plan cover, F). ODE is the eligible agency: "The Oregon Department of Education (ODE) is the designated eligible
agency responsible for the administration of Perkins V, and ODE is the fiscal agent" (CTE Policy Guidebook foreword,
F). Level: Both throughout.

| Item | Title as printed | URL | Evidence | Notes | OregonAI |
|---|---|---|---|---|---|
| Current plan | Link text "2024-2028 Adopted CTE State Plan". Cover: "Oregon’s CTE State Plan" | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/CTE%20State%20Plan%202024-28.docx | F | ODE page: "adopted by the State Board of Education at their meeting on April 18, 2024, and was adopted by the U.S. Department of Education's Office of Career Technical and Adult Education (OCTAE) on July 1, 2024." The body calls itself "a high-level, four-year strategic plan" and refers to "the 2024-2027 plan" and "By 2028". Page header reads "May 2025"; docx metadata modified 2026-01-08. Word file, no PDF. | none found (search "Oregon CTE State Plan Perkins" across all corpora returned only neighbours, such as ERF `schedule-education`, a records retention schedule, and `oregon-audits` `2020-44`, a Measure 98 audit) |
| Appendices to the current plan | A Community Partner Engagement; B CTE Needs Assessment Templates; C Implementing the Plan - Proposed Partner Actions; D Implementing the Plan - Oregon CTE Without Limits Action Plan; E CTE Program Approval Process; F CTE Program Size, Scope, and Quality; G High Quality Program of Study Rubric; H Perkins Budget; I Performance Targets; J CTE State Plan Glossary; K CTE Policy Guidebook | Listed on https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Oregon-CTE-State-Plan.aspx | E, F, G, K: F. A, B, C, D, H, I, J: F (link) | File names mix "24-27" and "24-28" (Appendix D is "24-28"). Appendix G links the standing rubric under `/CTE/resources/`, and Appendix K links the standing guidebook. | none found |
| Earlier revision | "Oregon CTE State Plan — Revised August 2022", plus Appendices A to O (2022) | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/Oregon%20CTE%20State%20Plan.pdf | F (link) | Also listed: Appendix K (2022) "CTE Program Approval Process" | none found |
| Earlier version | "Oregon CTE State Plan - July 2021" | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/Oregon%20CTE%20State%20Plan%20-%202021.pdf | F (link) | | none found |
| Earlier version | "Oregon CTE State Plan - March 2020"; "CTE State Plan - Executive Summary - March 2020" | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/Oregon%20CTE%20State%20Plan%20-%202020.pdf ; https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/CTE%20State%20Plan%20-%20Executive%20Summary%20-%202020.pdf | F (link) | | none found |
| Federal copy of the 2020 plan | PDF title "2020-2024 Oregon's CTE State Plan"; 88 pages | https://s3.amazonaws.com/PCRN/docs/stateplan/OR_2020_State_Plan.pdf | F | PCRN's code labels the `_2020_State_Plan.pdf` files "Full Perkins V State Plan". Whether this file is identical to ODE's March 2020 file is UNVERIFIED. | none found |
| Federal approval of the 2020 plan | Letter of May 29, 2020: "I am pleased to approve the Oregon 4-year State Plan, covering Fiscal Years (FY) 2020-23" | https://s3.amazonaws.com/PCRN/docs/stateplan/OR_2020_State_Plan_Approval.pdf | F | No approval letter for the 2024 plan was found (section 9). | none found |
| Federal copy of the transition plan | PDF title "Oregon 2019 Perkins V State Plan"; 45 pages; agency "Oregon State Board of Education on Beha[lf]..." | https://s3.amazonaws.com/PCRN/docs/stateplan/OR_2019_State_Plan.pdf | F | PCRN code label: "One-Year (Transition) Perkins V State Plan" | none found |
| Draft of the current plan | "2024 – 2027 Oregon’s CTE State Plan", footer "Draft January 2024"; HECC Commission meeting of February 8, 2024, item 12.1a | https://www.oregon.gov/highered/public-engagement/Documents/Commission/Full-Commission/2024/1-February-8/12.1a%20-%202024-27%20Oregon%27s%20CTE%20State%20Plan%20-%20DRAFT.pdf | F | Shows that HECC reviewed the plan in public session. | none found |

Leads not opened: a "2024-2027 CTE State Plan.docx" under `oregon.gov/workforceboard/about/Documents/` (S), and a
State Library record "2019 Oregon state plan for career and technical education ... Carl D. Perkins Career and
Technical Education Improvement Act of 2006" at https://digitalcollections.library.oregon.gov/nodes/view/188915 (S).
That is a Perkins IV plan, and only historical.

---

## 5. Program-of-study, approval and Perkins guidance (sub-statutory)

| Item | Issuer | Title as printed | URL | Level | Evidence | Notes |
|---|---|---|---|---|---|---|
| Policy and Process Book | HECC (CCWD) | PDF title "Oregon Community College Policy and Process Book July 2026"; 273 pages | https://www.oregon.gov/highered/about/community-colleges-workforce-development/Documents/community-college-program-approval/Oregon_Community_College_Policy_and_Process_Book.pdf | Post | F | Named in OAR 589-006-0150(4) and 589-006-0300(15) as the process new programs must follow. Revision table lists 7/1/26 changes, including "Added new Amendment Policy" and "Updated OAR References". Older copies exist at a `2023_...` path and an `Academic-Approval/...` path (both S). |
| CTE Policy Guidebook, 2025-2026 (ODE link) | ODE with HECC | Cover "2025 - 2026"; PDF title "CTE Policy Guidebook"; 136 pages | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/CTE%20Policy%20Guidebook.pdf | Both | F | Appendix K of the current plan. The ODE CTE home page says it "provides secondary and postsecondary educators with an understanding of federal and state requirements and guidance". |
| CTE Policy Guidebook, 2024-2025 (HECC link) | ODE with HECC | PDF title "Oregon CTE Policy Guidebook 2024-2025"; 136 pages | https://www.oregon.gov/highered/about/community-colleges-workforce-development/Documents/career-technical-education/CTE%20Policy%20Guidebook%202024-25_FINAL.pdf | Both | F | Linked as "CTE Policy Guide" from HECC's postsecondary CTE page. A different file from ODE's (sha256 differs), one edition older. |
| CTE program approval process | ODE | "Appendix E: Career and Technical Education (CTE) Program Approval Process for a CTE Program of Study" | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/CTE%20State%20Plan%2024-27_Appendix%20E_CTE%20Program%20Approval%20Process%20%281%29.docx | Both | F | "The secondary component and postsecondary component may be approved separately or jointly." |
| Size, scope and quality | ODE | "Appendix F: CTE Program Size, Scope, and Quality" | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/CTE%20State%20Plan%2024-27_Appendix%20F_CTE%20Program%20Size%2c%20Scope%2c%20and%20Quality.docx | Both | F | "The secondary component has a minimum of three year-long credits or equivalent and aligns to a community college certificate or degree that is at least 36 quarter credits or equivalent." |
| Program of study rubric | ODE | PDF title "High-Quality Programs of Study Rubric"; heading "Oregon CTE Program of Study Quality Rubric"; 18 pages | https://www.oregon.gov/ode/learning-options/CTE/resources/Documents/High%20Quality%20Programs%20of%20Study%20Rubric.pdf | Sec (used for program-of-study renewal) | F | Appendix G of the current plan. |
| Secondary application guide | ODE | "Application Guide for Secondary CTE Programs 2025-2026" | https://www.oregon.gov/ode/learning-options/CTE/resources/Documents/Application%20Guide%20for%20Secondary%20CTE%20Programs.2026.docx | Sec | F | File name says 2026; the cover says 2025-2026. |
| Work-based learning handbook | ODE | "Work-Based Learning Handbook", "Updated 2025" (link text "Perkins V Work-Based Learning Handbook") | https://www.oregon.gov/ode/learning-options/CTE/careerareas/Documents/Work-Based%20Learning%20Handbook.docx | Sec | F | |
| Approved industry credentials | ODE | "Oregon Secondary CTE IRC Approved List" (2026-27) | https://www.oregon.gov/ode/learning-options/CTE/resources/Documents/Oregon%20Secondary%20CTE%20IRC%20Approved%20List%202026-27.xlsx | Sec | F (link) | The list that ORS 327.372(4)(d)(B) depends on ("industry credential ... approved by the Department of Education"). The page says new recommendations "are currently paused". Spreadsheet, not opened. |
| Secondary Career Pathway guidance | ODE | "CTE Secondary Career Pathway Overview"; "CTE Secondary Career Pathways FAQ"; "CTE Secondary Career Pathway Roles and Responsibilities"; "Secondary Career Pathways (SCP) Milestone Points Report Guide 25-26" | linked from https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Secondary-Career-Pathway.aspx | Sec | F (link) | |
| Perkins local needs assessment guidance | ODE / HECC | "Postsecondary CTE CLNA Guide"; "Statewide Needs Assessment Guide" | linked from https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Perkins-Implementation-2023-2025.aspx (page title "Perkins Grant Application Resources 2025-2027") | Both | F (link) | The page says "2027-29 application updates are coming soon." |
| Perkins indicators | ODE | "Perkins V Performance Indicators" | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/Perkins%20V%20Performance%20Indicators.pdf | Both | F (link) | |

None of these is in a platform corpus. A keyword search for "CTE Policy Guidebook" over all corpora returned no ERF
document and one KPM report, `oregon-kpm` `apprproposed-ode-2024-10-15`. A keyword search for "Community College
Policy and Process Book" returned only rules that cite it (ERF `oar-589-006-0150`) and unrelated neighbours.

Not instruments, but on the same pages: the Statewide CTE Advisory Council minutes (latest "Minutes - 9/23/2026", F
(link)); the CTE Revitalization Grant award notices for 2025-2027 (F (link)); HECC's Webforms program submission
system (https://webforms.hecc.oregon.gov/, linked, not fetched).

---

## 6. Federal frame and executive orders

### 6.1 Federal frame (referenced; issuer named in each row)

| Item | Issuer | Title | URL | Evidence | OregonAI |
|---|---|---|---|---|---|
| Pub. L. 115-224 | U.S. Congress | Strengthening Career and Technical Education for the 21st Century Act (Perkins V) | https://www.govinfo.gov/content/pkg/PLAW-115publ224/pdf/PLAW-115publ224.pdf | URL from FR `source_url`; the URL returned HTTP 200 `application/pdf` (HEAD request only) | FR `pl-115-224` (instrument_kind "public_law", retrieved 2026-07-30) |
| Perkins Act as amended and in force (20 U.S.C. 2301 et seq.) | U.S. Congress | not fetched | UNVERIFIED | UNVERIFIED | none found. `resolve_citation("20 U.S.C. 2301")` and `("Pub. L. 109-270")` resolved nowhere. FR holds the 2018 amending law, which reads as amendments to the 2006 Act. |
| 2 CFR 200 | OMB | Uniform Administrative Requirements, Cost Principles, and Audit Requirements for Federal Awards (title as FR returned it) | not recorded (FR `source_url` not read) | UNVERIFIED (not fetched) | FR `2-cfr-200` |
| 34 CFR Part 76 | U.S. Department of Education | "Education Department General Administrative Regulations (EDGAR) at 34 CFR Part 76" (as named on the OCTAE State Plans page) | not fetched | F (named only) | none found. `resolve_citation("34 CFR 76")` and `("34 CFR 76.140")` resolved nowhere; keyword search "76.140" in FR returned 0 |
| Perkins V State Plan Guide (OMB 1830-0029) | U.S. Department of Education, OCTAE | "OMB-approved Perkins V State Plan Guide - Expires 1/31/2028 (PDF, 564 KB)" | https://s3.us-east-1.amazonaws.com/PCRN/docs/FINAL_1830-0029_Perkins_State_Plan_Guide_Revision_Instrument_exp01.31.2028.pdf | F (link) | not looked up |
| OCTAE Program Memorandum 26-2 | U.S. Department of Education, OCTAE | "Requirements and Instructions for the Submission of Perkins V State Plan Revisions and Budgets for Fiscal Year 2026 Grant Awards", dated February 4, 2026 | https://s3.amazonaws.com/PCRN/docs/OS-26-000555_Final_memo_Perkins_state_plan_revisions_FY26.pdf | F | not looked up |

The memo says each state must submit either "A subsequent (new) 4-year Perkins State Plan" or "A revised Perkins State
Plan". It also gives a "revised interpretation of section 122 of Perkins V and 34 CFR Part 76" on when a revision
must follow the full plan procedures. Which option Oregon used for FY 2026 is UNVERIFIED.

### 6.2 Executive orders

No CTE executive order was found.

- The Governor's index (https://www.oregon.gov/gov/Pages/executive-orders.aspx) returns a page whose list is drawn by
  script (SharePoint list markup, no order links in the HTML): BLOCKED.
- ERF holds 526 executive orders. A search for "career and technical education" restricted to
  `doc_type=executive_order` returned `eo-13-04` and `eo-15-01` (employment services for people with developmental
  disabilities) and `eo-07-13` ("Post-Secondary Quality Education Commission"). A keyword search for "workforce"
  returned `eo-03-16` ("Workforce Development"), `eo-13-08` ("Chartering Partnerships for Job Growth and Talent
  Development") and `eo-07-12` (community college support fund budgeting), among others. None of these governs CTE.
  The older ones are historical context at most.

---

## 7. Oregon boundary cases for the taxonomy ticket (#3)

### 7.1 Secondary vs postsecondary

Oregon's CTE law and plan cannot be split by level without breaking documents.

- ORS 344.070, 344.080 and 344.090 give one power to "the Superintendent of Public Instruction or the Director of the
  Office of Community Colleges and Workforce Development".
- ORS 344.125 requires ODE, CCWD and BOLI to meet "at least four times each year" and report jointly.
- The plan is ODE's "in partnership with" HECC, and the guidebook rests on an ODE-HECC Memorandum of Understanding,
  which was not found (section 9).
- Appendix E defines a program of study as having "a secondary component and a postsecondary component".

Holding both levels, with a `level` tag, matches the material. Of the 61 core and candidate rows in sections 2.1 and
3.1 (29 statutes, 32 rules), 44 are secondary only, 10 are both, and 7 are postsecondary only (ORS 341.655, ORS
660.390 and the five 589-006 rules). The first user is a postsecondary (CCWD) analyst, so "postsecondary only" would
leave Oregon with very little binding CTE law in the corpus beyond program approval.

### 7.2 Dual credit (default home: corpus 4)

CTE-specific dual-credit text is thin. The candidates:

- ORS 344.125(2)(e): "Implement accelerated college credit programs".
- ORS 327.868: Measure 98's college-level portion.
- OAR 589-008-0200: community college instructors in high schools.
- OAR 715-017-0005: "Assessment Based Learning Credit may include Career and Technical Education courses."

Only the last mentions CTE in its own definitions. All of these look like corpus 4 material that corpus 1 cites.

### 7.3 CTE program approval vs academic program approval (corpus 3)

One statute and one rule division serve both.

- ORS 350.075(3)(g) and ORS 341.465 cover every community college program.
- OAR 589-006 mixes the two: -0300 and -0350 are CTE, -0200 is collegiate (academic), -0400 is other education
  (corpus 2), and -0050, -0100 and -0150 are shared.
- The Policy and Process Book covers all of it in 273 pages.

The roadmap default (CTE approval to 1, academic to 3) works at rule level. It does not work for the shared rules or
the Book, which would have to live in one corpus and be cited from the other.

### 7.4 Apprenticeship and WIOA Title I (out of the plan)

- ORS 344.742-344.757 are youth apprenticeship and "work based learning programs" for high school students enrolled in
  a CTE program, run jointly by ODE and the State Apprenticeship and Training Council. They sit in the CTE chapter and
  are core on the WBL reading, but they are apprenticeship law.
- OAR 589-007-0100 to -0180 and ORS 341.665 (community college related training for apprentices) are apprenticeship
  proper.
- ORS 660.390 (postsecondary career pathway grants) sits in the WIOA series ORS 660.300-660.420. The section is
  CTE-like, but its neighbours are not.

### 7.5 Adult CTE and integrated education and training (corpus 2)

OAR 589-006-0400 (ABE, GED, AHS, ESL courses) and ORS 344.760-344.770 (adult literacy) belong to corpus 2. No Oregon
IET-specific instrument was found in the chapters and divisions searched.

### 7.6 CTE teacher licensure

Two layers:

- CTE-specific statutes in the CTE chapter: ORS 344.059 (ODE grants for CTE teacher training) and ORS 344.062 (TSPC
  requirements for CTE teacher preparation).
- A full TSPC license division: OAR 584-230 (9 rules) plus 584-420-0050. OAR 581-017-0450 (CTE Teacher Preparation
  Program) is a grant.

Option: hold the ch. 344 sections and the 581-017 grant (CTE-specific), and leave 584-230 licensure out or as a
citation only. Owner's call.

### 7.7 Career pathways and industry credentials

- "Career pathway" means at least four different things in Oregon:
  - the secondary funding stream (ORS 327.372; OAR 581-017-0291 "Career Pathway Grant");
  - a community college award ("Career Pathways Certificate of Completion", OAR 589-006-0050(15), "12 to 44
    credits");
  - postsecondary training grants for priority populations (ORS 660.390);
  - a teacher workforce program (ORS 342.208, out).
- Industry credentials enter law through ORS 327.372(4)(d)(B) and ODE's approved list.
- A tag for each sense, or one tag with a qualifier, needs deciding.

### 7.8 CTE inside general funding formulas

- OAR 589-002-0120 counts "CTE/Workforce students" in the community college student-support distribution.
- ORS 327.180 lists CTE as an allowed use of Student Investment Account grants.
- Measure 98 (ORS 327.850-327.895) has CTE as one of three uses.

Default: formulas stay in corpus 3, or out for K-12. Slice ORS 327.865 into corpus 1 and cite the rest.

### 7.9 Inconsistencies in the official texts

- OAR 581-044-0210(6) defines "The Act" as "section 7, chapter 683, Oregon Laws 2011 (Enrolled House Bill 3362)",
  and 581-044-0230 cites "2011 OL Ch. 683 Sec. 7". ORS 344.075's history note reads "[2011 c.682 §7; ...]", and
  344.125's reads "[2011 c.682 §6; ...]". One of the two chapter numbers is wrong. Which one is UNVERIFIED.
- OAR 581-017-0466 says its definitions apply to "OAR 581-017-0465, 581-017-0469, 581-017-0473, 581-017-0477,
  581-017-0481, 581-017-0485". The group's rules are numbered -0470, -0474, -0478, -0482 and -0486.
- The OAR 581-044 division name, "WORKFORCE 2000 VOCATIONAL TECHNICAL EDUCATION PROGRAM", no longer describes its
  content.
- The 581-017 CTE rules cite session law ("2015 OL Ch. 763 & Sec. 1"), not ORS 327.372. ERF's graph therefore does
  not link them: `oar-581-017-0287` has empty `relationships`, and `ors-344.075` lists `implemented_by` for 5 of the
  6 581-044 rules, missing -0230. A corpus relying on rule-to-statute edges would need a session-law-to-ORS map.
- OAR 589-006-0300 relies on "CTE Approval Procedures" and "CTE Course Approval Procedures". No document with either
  name was found. The Policy and Process Book does not use the phrase, though -0300(15) and -0150(4) name the Book.
  Whether the Book is those procedures is UNVERIFIED.

---

## 8. Overlap decision and seed-list mapping

**Reference or copy.** The ticket's rule is that an instrument already mirrored is referenced, not copied, unless
there is a reason. Reasons found:

1. The roadmap puts the Perkins plan inside this corpus "because `compare`/`coverage` work within one corpus"
   (OregonAI/.github#4). A cross-state statute comparison faces the same constraint. The sibling corpus copied its
   Oregon statute itself: `_meta/sources/oregon.yml` in states-government-it seeds `or-ors-276a` from the Legislature,
   although ERF holds ORS (F, read in that repo).
2. ERF does not track every rule here for changes (`upstream_tracking: "none"` on the 581 and 584 rules checked), and
   at least one tracked rule is a filing behind (589-006-0300).
3. ERF's body text inserts paragraph breaks at in-text cross-references. In `ors-327.372`, "described in subsection
   (3) of this section" is split into two paragraphs at "(3)". Copying from ERF would inherit that; fetching from the
   Legislature would not.

Against copying: duplicated text in two corpora, two drift checks for one source, and the roadmap rule "One document
lives in exactly one corpus", though that rule was written about this domain's own corpora.

**If the owner chooses to copy**, the entries fit the sibling seed format (`_meta/sources/oregon.yml` in
states-government-it):

- ORS: one entry per section, `url` the chapter page, `format: html`,
  `slice: {section_start, section_end_before}`. Chapter 344 prints repealed and renumbered stubs between sections
  (e.g. `344.058 [... renumbered 344.095 in 2015]` after 344.055). The next heading after a section may therefore be a
  stub, which the slicer must accept as `section_end_before`.
- OAR: one entry per division, `url` the `displayDivisionRules.action?selectedDivision=<id>` page, `format: html`, as
  in `or-oar-128-20`. Divisions 589-006 and 581-017 mix in-scope and boundary rules, so they need rule-level slicing
  or an owner decision to take whole divisions.
- Plan and guidance: `format: docx` for the plan and its appendices (ODE links the 2024 plan only as a Word file),
  `format: pdf` for the Book, the guidebook and the rubric, `xlsx` for the IRC list. The plan's appendices are
  separate files, so the plan is several entries or one entry with `references_out`.

Example in the sibling's format (illustrative; no hashes, no tags):

```yaml
  - id: or-ors-344-075
    url: https://www.oregonlegislature.gov/bills_laws/ors/ors344.html
    format: html
    citation: ORS 344.075
    title: 'ORS 344.075: Career and Technical Education Revitalization Grant Program; rules'
    doc_type: statute
    jurisdiction: oregon
    issuing_body: Oregon Legislative Assembly; published by the Legislative Counsel Committee
    slice: {section_start: '344.075', section_end_before: '344.077'}
  - id: or-oar-589-006
    url: https://secure.sos.state.or.us/oard/displayDivisionRules.action?selectedDivision=2685
    format: html
    citation: OAR chapter 589, division 6
    title: Community College Course and Program Approval
    doc_type: rule
    jurisdiction: oregon
    issuing_body: Higher Education Coordinating Commission, Office of Community Colleges and Workforce Development
```

---

## 9. Watch pages

| Page | What a change there signals | URL | Evidence |
|---|---|---|---|
| ORS chapter pages (327, 329, 341, 344, 350, 660) | Edition or session amendments; each page carries an A&R notice after a session | section 2 | F |
| Session A&R tables | Sections amended or repealed in the latest session | https://www.oregonlegislature.gov/bills_laws/lawsstatutes/2026OrLawAR.pdf | F |
| OARD division pages 2685, 2686, 2687, 2681, 2581, 2558, 2555, 2563, 4666 (and 2665 for 584-230) | New filings; history lines show date and type | section 3 | F (2665 not fetched) |
| HECC Statutes and Administrative Rules | Which ORS chapters and OAR chapters HECC administers (lists ORS 341, 345, 348, 350, 352, 353, 660 and OAR 575, 583, 589, 715) | https://www.oregon.gov/highered/about/Pages/rules-statutes.aspx | F |
| HECC rulemaking hearings, and its email list | Proposed CCWD and HECC rules before filing | https://www.oregon.gov/highered/public-engagement/Pages/oar-hearings.aspx ; https://public.govdelivery.com/accounts/ORHECC/subscriber/new | F (link) |
| HECC Community College Program Approval | Policy and Process Book edition, forms, process | https://www.oregon.gov/highered/about/community-colleges-workforce-development/pages/community-college-program-approval.aspx | F |
| HECC Postsecondary CTE Administration | Which guidebook edition HECC points to; plan link | https://www.oregon.gov/highered/about/community-colleges-workforce-development/Pages/career-technical-education.aspx | F |
| ODE Oregon CTE State Plan | New plan, revisions, appendices, adoption dates | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Oregon-CTE-State-Plan.aspx | F |
| ODE Perkins V | Plan link and Perkins resources | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Perkins-V.aspx | F |
| ODE Perkins Grant Application Resources | Local application and needs-assessment guidance ("2027-29 application updates are coming soon") | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Perkins-Implementation-2023-2025.aspx | F |
| ODE CTE Programs of Study Application Resources | Secondary application guide; renewal cycle | https://www.oregon.gov/ode/learning-options/CTE/resources/Pages/CTEPOS_Application_Resources.aspx | F |
| ODE CTE Industry Recognized Credentials | New year's approved IRC list | https://www.oregon.gov/ode/learning-options/CTE/resources/Pages/Industry-Recognized-Credentials.aspx | F |
| ODE Secondary Career Pathway | Funding guidance and the posted rules | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Secondary-Career-Pathway.aspx | F |
| ODE CTE Revitalization Grant | Grant cycle (page "Update 10/6/2026") | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/CTE-Revitalization-Grant.aspx | F |
| OCTAE State Plans | Federal plan requirements, memos, Plan Guide | https://octae.ed.gov/cte/grants/state-formula-grants/state-plan | F |
| PCRN Perkins State Plans and Data Explorer | Federal copies of state plans | https://octae.ed.gov/pcrn/explorer | BLOCKED (JS shell) |
| Governor's executive orders | Any CTE order | https://www.oregon.gov/gov/Pages/executive-orders.aspx | BLOCKED (script-drawn list) |

---

## 10. Questions for the owner

1. **Copy or reference** the 41 ORS sections and the core OAR rules already in ERF (section 8)?
2. **Rule granularity:** whole OAR divisions, as the sibling does, or rule-level slices? 589-006 and 581-017 each mix
   in-scope and other rules.
3. **Which guidebook edition** is the one to hold: ODE's 2025-2026 or HECC's 2024-2025? Or both, as versions?
4. **Plan history:** hold the superseded plans (2019 transition, 2020, July 2021, August 2022) as historical
   documents, and from ODE or PCRN where both exist?
5. **The plan's label:** "2024-2028" (ODE page and file name) or "2024-2027" (draft, appendix file names, plan body)?
   It matters for the citation field.
6. **Youth apprenticeship and WBL statutes** (ORS 344.742-.757): in, as WBL, or out, as apprenticeship?
7. **CTE teacher licensure** (OAR 584-230): in, cited, or out?
8. **Sub-statutory scope:** the Book (273 pages) and the guidebook (136 pages) cover far more than CTE program rules.
   Mirror in full, under the reproduction policy, or hold only CTE parts?

---

## Sources

All fetched 2026-11-19 unless marked.

Oregon Legislature:

- ORS chapters 285A, 327, 329, 336, 340, 341, 342, 344, 345, 348, 350, 351, 352, 657, 660:
  `https://www.oregonlegislature.gov/bills_laws/ors/ors<chapter>.html` (F)
- 2026 A&R tables: https://www.oregonlegislature.gov/bills_laws/lawsstatutes/2026OrLawAR.pdf (F)

Oregon Secretary of State, OARD:

- Rule search page: https://secure.sos.state.or.us/oard/ruleSearch.action (F)
- Chapter pages: `https://secure.sos.state.or.us/oard/displayChapterRules.action?selectedChapter=` with 67 (589),
  137 (581), 180 (584), 193 (715) (F)
- Division pages: `https://secure.sos.state.or.us/oard/displayDivisionRules.action?selectedDivision=` with 2685,
  2686, 2687, 2681, 2690 (589); 2581, 2582, 2558, 2555, 2563 (581); 6619, 3257, 4666 (715) (F)

ODE:

- https://www.oregon.gov/ode/learning-options/CTE/Pages/default.aspx (F)
- https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Oregon-CTE-State-Plan.aspx (F)
- https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Perkins-V.aspx (F)
- https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Perkins-Implementation-2023-2025.aspx (F)
- https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Secondary-Career-Pathway.aspx (F)
- https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/CTE-Revitalization-Grant.aspx (F)
- https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Statewide-CTE-Advisory-Council.aspx (F)
- https://www.oregon.gov/ode/learning-options/CTE/resources/Pages/CTEPOS_Application_Resources.aspx (F)
- https://www.oregon.gov/ode/learning-options/CTE/resources/Pages/Industry-Recognized-Credentials.aspx (F)
- Documents opened (F): the 2024 plan docx, Appendix E docx, Appendix F docx, HQPOS rubric PDF, CTE Policy Guidebook
  PDF, Application Guide docx, WBL Handbook docx (URLs in sections 4 and 5)

HECC:

- https://www.oregon.gov/highered/about/community-colleges-workforce-development/pages/default.aspx (F; reached by
  redirect from `/highered/institutions-programs/ccwd/Pages/default.aspx`)
- https://www.oregon.gov/highered/about/community-colleges-workforce-development/pages/community-college-program-approval.aspx (F)
- https://www.oregon.gov/highered/about/community-colleges-workforce-development/Pages/career-technical-education.aspx (F)
- https://www.oregon.gov/highered/about/Pages/rules-statutes.aspx (F)
- Documents opened (F): Policy and Process Book PDF, CTE Policy Guidebook 2024-25 PDF, February 8, 2024 draft plan
  PDF (URLs in sections 4 and 5)

U.S. Department of Education:

- https://cte.ed.gov/profiles/oregon (301 to https://octae.ed.gov/profiles/oregon, which returned 404)
- https://octae.ed.gov/ (F)
- https://octae.ed.gov/cte/grants (F)
- https://octae.ed.gov/data-reports (F)
- https://octae.ed.gov/cte/accountability (F)
- https://octae.ed.gov/cte/grants/state-formula-grants/state-plan (F)
- https://octae.ed.gov/pcrn/explorer (BLOCKED, JS shell)
- https://octae.ed.gov/pcrn/profile/fiscal/national (BLOCKED, JS shell)
- https://octae.ed.gov/pcrn/main.12997aac4cda4632.js: the explorer's application code, read for the plan file names
  it links (F)
- https://s3.amazonaws.com/PCRN/docs/stateplan/OR_2019_State_Plan.pdf, `OR_2020_State_Plan.pdf`,
  `OR_2020_State_Plan_Approval.pdf` (F); `OR_2024_State_Plan.pdf` (404)
- https://s3.amazonaws.com/PCRN/docs/OS-26-000555_Final_memo_Perkins_state_plan_revisions_FY26.pdf (F)
- https://www.govinfo.gov/content/pkg/PLAW-115publ224/pdf/PLAW-115publ224.pdf (HEAD only)

Governor:

- https://www.oregon.gov/gov/Pages/executive-orders.aspx (BLOCKED, script-drawn list)
- https://www.oregon.gov/gov/eo/Pages/default.aspx (404)

OregonAI platform (OregonAI Corpus MCP gateway): `list_corpora`; `corpus_overview` for ERF and FR; `resolve_citation`
for every ORS and OAR citation in sections 2 and 3 marked with a document id, and for the federal citations in 6.1;
`get_document` on `ors-327.372`, `ors-344.075`, `oar-589-006-0300`, `oar-589-006-0050`, `oar-581-044-0220`,
`oar-581-017-0287`, `oar-584-230-0020`, `pl-115-224`, `measure-2025r1-hb2708`; `search` as described in sections 4,
5 and 6.

Sibling repo (format model): `states-government-it/docs/research/02-source-availability.md` and
`states-government-it/_meta/sources/oregon.yml` (read locally).

## Access problems and gaps

- **No federal copy of the 2024 plan or its approval letter found.** The PCRN explorer is an Angular app that serves
  no content without JavaScript (BLOCKED). Its code links only 2019, 2020 and 2022 state-plan file names, and the
  Oregon 2024 file name returns 404. The federal plan portal (perkins.ed.gov, named in the app code) was not tried. It
  is a submission portal (OCTAE page: "Perkins Web Portal for State Plan, Consolidated Annual Performance Report (CAR),
  and Monitoring evidence submission").
- **`octae.ed.gov/profiles/oregon` returns 404**, although `cte.ed.gov/profiles/oregon` redirects there.
- **Governor's executive order index is BLOCKED** (script-drawn). The EO finding rests on ERF's holdings, which are a
  mirror, not the list of record.
- **HECC's CCWD landing page** draws its sub-navigation by script. Its CTE and approval pages were reached through
  links on other HECC pages and a web search (S), then fetched.
- **The ODE-HECC Perkins Memorandum of Understanding** named in the guidebook foreword was not found. One web search
  restricted to oregon.gov turned up only an unrelated HECC MOU (S).
- **Not opened:** appendices A, B, C, D, H, I and J of the 2024 plan; the 2022, 2021 and 2020 ODE plan files; the IRC
  spreadsheet; the Secondary Career Pathway guides; the CLNA guides; the Perkins Performance Indicators PDF; the OMB
  State Plan Guide; the TSPC 584-230 division page.
- **Not looked up on the platform:** 27 of the 46 boundary rules (section 3.2), ORS 342.208, and ORS 344.415-425.
- **Not searched:** ORS chapters other than the 15 listed (e.g. 338, 339 and 342 beyond keyword hits); OAR chapters
  471 (Employment Department) and 839 (BOLI); OAR 581 and 715 divisions other than those listed; State Board of
  Education and HECC board policies or minutes; the Oregon Bulletin.
- **Amended text of ORS 344.755** (2026 c.42 §15) was not read. The 2025 Edition is what both the Legislature's
  chapter page and ERF serve.
- **Search behaviour:** hybrid search on ERF and FR returned nearest neighbours for every query. Keyword mode applied
  all terms together, so multi-word keyword queries often returned nothing. No absence claim here rests on a search.
