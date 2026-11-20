# 08 — Postsecondary CTE: program approval, state funding and applied degrees in five states

Research date: 2026-11-19. Ticket: OregonAI/states-career-technical-education#9. Question: for five states, at least two of them states whose CTE director sits in a postsecondary system, which instruments govern postsecondary CTE program approval, state CTE funding for colleges, and applied associate and applied baccalaureate degrees; and does the draft inclusion test and the 11 tags in `03-domain-taxonomy.md` [NOTE-03] fit them. Not legal advice.

Follows 03 headline finding 8: no cross-state comparison of postsecondary CTE law was found [NOTE-03]. This note is a first, small one. Oregon's postsecondary rows (OAR 589-006, ORS 341.655, ORS 660.390) are in `04-oregon-inventory.md` [NOTE-04] and are used here only for comparison.

## How to read this

Evidence tags, as in 01-04:

- **F**: the page or file was fetched and read in this pass. "F (WebFetch)" means the session's WebFetch tool fetched it after curl was refused.
- **S**: seen only as a citation or quotation in another fetched document, or in a snippet; the owner's own text was not read. Treat as a lead.
- **UNVERIFIED**: not confirmed. "(memory)" marks a recollection, not a finding.
- **BLOCKED**: the site refused the fetch (403, 406, bot challenge) or served only a JavaScript shell.

A claim with no tag takes the tag of the source key it cites. Every citation, title and URL below was copied from a fetched page or file, or carries S or UNVERIFIED.

Method:

- Client 1: `curl` with the User-Agent `research-fetcher/1.0 (automated public-document availability check; low rate; curl)`, the same honest label as 02 [NOTE-02]. Two seconds between requests, one at a time; 85 curl requests in total. Client 2: the session's WebFetch tool, used only on hosts that refused curl (`kansasregents.gov`, three calls) or served curl a JavaScript shell (`statutes.capitol.texas.gov`, one call).
- robots.txt was read for every host before its first content fetch. Findings that bear on a production fetcher are in [Access problems and gaps](#access-problems-and-gaps).
- PDFs were turned into text with `pdftotext`, and HTML with an HTML parser, inside `python3 -I`, outside the repo.
- "None found" means none in the documents listed. That is weaker than "none exist".
- Corpus calls ("corpus 1", "corpus 3") use the roadmap numbering in 03 section 3.4: corpus 1 is this CTE corpus, 2 adult education, 3 postsecondary governance and program approval, 4 dual credit and transfer, 5 student aid.
- Verdicts in section 4 are this research's application of 03's draft test, not settled decisions.

---

## 1. Headline findings

1. **Four of 03's eight "postsecondary system" states check out against primary text.** In Wisconsin the eligible agency is the Wisconsin Technical College System Board, and the state director works for WTCS (April 2026 plan cover) [WI-PLAN26]. Minnesota's Board of Trustees is "the sole state agency" by statute [MN-136F]. Kansas's Board of Regents is "the sole agency for supervision of the administration of the state plan" [KS-74-32405]. Colorado's State Board for Community Colleges and Occupational Education (SBCCOE) is "charged with coordinating all aspects of Colorado CTE delivered by public secondary and postsecondary entities" [CO-HB27]. Texas was added as the contrast case. There the eligible agency is the K-12 agency, the Texas Education Agency [TX-PLAN20], and the coordinating board implements the Act for colleges [TX-PERKINS]. That is Oregon's ODE and HECC split.
2. **Program approval sits in board policy and manuals in all five states.** Statute assigns the power: Wis. Stat. 38.04(4), Minn. Stat. 136F.30, K.S.A. 74-32,402. The criteria live in a system manual or board policy: the WTCS Educational Services Manual, Minnesota State System Procedure 3.36.1, the Colorado CTE Administrators' Handbook, the KBOR Policy Manual chapter III, and the THECB Career and Technical Education Guidelines. Of the instruments found, only Texas puts postsecondary approval criteria in administrative rule, and its guidelines restate that rule text [TX-CTEG]. This repeats 02's finding for the pilot states [NOTE-02].
3. **State CTE money for colleges takes four forms, and two states have none that is CTE-specific.**
   - Kansas has a CTE-specific formula: the Postsecondary Tiered Technical Education State Aid Act pays per "tiered technical course" credit hour, under a cost model "tiered to recognize and support cost differentials in providing high-demand, high-tech training" [KS-71-1803]. Kansas also pays colleges for high school students in postsecondary CTE programs [KS-72-3810].
   - Wisconsin funds a CTE-only system through general state aid. Since 2016-17, 30 percent of that aid is allocated on outcomes, including job placement and degrees "in high-demand fields" [WI-STAT38].
   - Texas funds colleges through a general performance formula, with additional funding for credentials in high-demand fields (TEC 130A.101(c)(1), S) [TX-HDF].
   - Minnesota and Colorado: no CTE-specific state money for colleges was found. Colorado's Career and Technical Act funds secondary programs only [CO-HB27]. The 2020 Colorado plan gives 60 percent of non-reserved Perkins local funds to postsecondary, partly for that reason [CO-PLAN20].
4. **Applied associate degrees are defined in every state, with different credit rules.** Wisconsin needs written WTCS president approval above 70 credits [WTCS-ESM]; Minnesota 60 credits with at least 30 "occupational or technical" [MN-SP3361]; Colorado 60 to 75 [CO-SP930A]; Kansas 60 to 68 [KBOR-PM]; Texas 60 unless "a compelling academic reason" [TX-CTEG].
5. **Applied baccalaureates are split.**
   - Wisconsin's technical colleges are limited by statute to programs "below the baccalaureate level" [WI-STAT38].
   - Minnesota gives baccalaureate authority to universities only [MN-BP336].
   - Colorado's system colleges offer the Bachelor of Applied Science and the BSN [CO-SP930B].
   - Kansas's two-year approval section contains a "reduced credit baccalaureate" procedure; who uses it was not established [KBOR-PM].
   - Texas guidance names the BAS, BAAS and BAT as built on the AAS. The statute could not be read [TX-CTEG].
6. **Whether a college program "is CTE" is often a classification, not something its text says.** In Minnesota, "Perkins-eligible career and technical education programs are determined by the CIP code assigned" [MN-OG5]. In Colorado, CCCS "has approved a list of CIP codes to be utilized for Program Approval" [CO-HB27]. In Kansas, the state board identifies "tiered technical" courses for funding, and "Program approval does not indicate eligibility for Perkins funds" [KS-71-1802][KBOR-PM]. 03's subject leg cannot see any of these classifications.
7. **The draft test misfires most in technical-college-only systems.** In Wisconsin every WTCS program but collegiate transfer is occupational by statute. So the provisions "that apply to all programs" are the CTE approval, funding and faculty law, and 03's leg 2 sends them to corpus 3. The 11 misfits are in section 4.2. Each has proposed wording.
8. **Statutory designations of the CTE agency are stale in two states.** Minn. Stat. 136F.79 still names "the Vocational Education Act of 1963, as amended in the education amendments of 1976" and "Code of Federal Regulations, title 34, part 400" [MN-136F]. Colorado names one statute article three ways in its own documents: "State Assistance for Career and Technical Education" (BP 9-30), the "Career and Technical Act" (handbook 1.2.2) and the "Colorado Technical Education Act" (handbook 2.1) [CO-BP930][CO-HB27].
9. **Fetchability splits the five states cleanly.** Wisconsin, Minnesota and Kansas statutes and Wisconsin rules fetched with curl. Colorado statutes are served only through a LexisNexis JavaScript container (BLOCKED). The Texas statutes site and the Texas Administrative Code viewer are JavaScript apps (BLOCKED to both clients). The Kansas Board of Regents site answers curl with HTTP 406 (Mod Security) but served WebFetch.

---

## 2. The five states and why

| State | Where the eligible agency and state CTE director sit | Evidence | Why chosen |
|---|---|---|---|
| **Wisconsin** | Postsecondary system: WTCS Board is the eligible agency; the "State Director of Career & Technical Education" is a WTCS official | Cover page of the April 2026 submission ("Type of Perkins State Plan Submission – Subsequent Years X State Plan Revisions"; not a WIOA combined plan; signed 4/21/2026) [WI-PLAN26]. Wis. Stat. 38.04(5): the board "shall cooperate with the federal government in carrying out any federal act pertaining to technical education" [WI-STAT38] | Technical-college-only system with a statutory mission "below the baccalaureate level"; 02's named runner-up pilot [NOTE-02]; tests leg 2 hardest |
| **Minnesota** | Postsecondary system: Minnesota State Board of Trustees; the "System Director for Career and Technical Education/State Director" is in Minnesota State's Academic Affairs Division | Minn. Stat. 136F.79 [MN-136F]; Operational Guide section 1: "the eligible agency authorized to receive and disburse federal funds", "pursuant to Minnesota Statute § 136F.79" [MN-OG1] | Mixed system (colleges and universities under one board); Perkins run by consortia of colleges and school districts; a public Perkins operational guide |
| **Colorado** | Postsecondary system: SBCCOE "oversees the programmatic elements of CTE for secondary and postsecondary institutions" | 2020 plan [CO-PLAN20]; handbook section 1.3 [CO-HB27] | A community college board that approves secondary programs and postsecondary CTE programs at institutions it does not govern |
| **Kansas** | Postsecondary system: Board of Regents, with a statutory Postsecondary Technical Education Authority (TEA) | K.S.A. 74-32,405 and 74-32,402 [KS-74-32405][KS-74-32402] | The only CTE-specific state funding formula for colleges found; a CTE board inside a postsecondary system |
| **Texas** | K-12 agency: "Texas Education Agency on behalf of the Texas State Board of Education"; THECB runs the college side | 2020 plan cover [TX-PLAN20]; THECB Perkins page [TX-PERKINS] | Oregon's structure (K-12 eligible agency, higher education board for colleges) at scale; a new outcomes-based finance model; a procedures manual that restates rule |

Not chosen: Hawaii, Louisiana, Montana and West Virginia, the other four 03 tallied for a postsecondary system [NOTE-03]; Washington, which 02 already covers [NOTE-02].

---

## 3. State by state

Columns: **Covers** marks A (postsecondary CTE program approval), F (state CTE funding for colleges), D (applied degrees). **Fetch** is the result for the URL given.

### 3.1 Wisconsin

Statute edition: "2023-24 Wisconsin Statutes updated through 2025 Wis. Act 247 ... Published and certified under s. 35.18. November 4, 2026" (chapter PDF header) [WI-STAT38].

| # | Citation | Title as printed | Issuer | Official URL | Type | Covers | Fetch |
|---|---|---|---|---|---|---|---|
| WI-1 | Wis. Stat. 38.001 | Mission and purpose. | Legislature | https://docs.legis.wisconsin.gov/statutes/statutes/38.pdf | statute | A, D | F |
| WI-2 | Wis. Stat. 38.01 | Definitions. ("Associate degree program", "Collegiate transfer program", "Vocational diploma program") | Legislature | same | statute | A, D | F |
| WI-3 | Wis. Stat. 38.04(4) | Technical college system board; powers and duties: (4) TEACHER AND COURSE REQUIREMENTS | Legislature | same | statute | A, D | F |
| WI-4 | Wis. Stat. 38.04(5) | (5) COOPERATE WITH FEDERAL GOVERNMENT | Legislature | same | statute | (governance) | F |
| WI-5 | Wis. Stat. 38.27 | Incentive grants. | Legislature | same | statute | F | F |
| WI-6 | Wis. Stat. 38.28 | State aid. (incl. (2)(be) outcomes formula; 30 percent from 2016-17) | Legislature | same | statute | F | F |
| WI-7 | Wis. Stat. 38.41; Wis. Admin. Code ch. TCS 17 | Training program.; "Training Program Grants" | Legislature; WTCS Board | same; TCS 17 listed at https://docs.legis.wisconsin.gov/code/admin_code/tcs | statute; rule | F | F (38.41); TCS 17 title only (F), text not opened |
| WI-8 | Wis. Admin. Code ch. TCS 3 | CERTIFICATION OF PERSONNEL REQUIREMENTS AND PROCEDURES | WTCS Board | https://docs.legis.wisconsin.gov/code/admin_code/tcs/3.pdf | rule | A (faculty) | F |
| WI-9 | WTCS Board Policy #310 | Program Approval, Suspension and Discontinuance (current revision January 29, 2013) | WTCS Board | https://www.wtcsystem.edu/assets/WTCS-Board-Policy-Manual.pdf ("Current as of November 2026") | board_policy | A, D | F |
| WI-10 | WTCS Board Policies #300, #309, #312, #317, #323, #404, #407 | Apprentice-Related Technical Instruction; Advisory Committee for WTCS Degree Programs; Recognition of Student Organizations; High School-Age Youth Services; Credit for Prior Learning; Funding of the Wisconsin Technical College System; Federal Funds Distribution | WTCS Board | same | board_policy | A, F | F (#300 and #323 titles only) |
| WI-11 | WTCS Educational Services Manual | "2026 WTCS Educational Services Manual" (footer "Update 10/02/2026") | WTCS System Office | https://mywtcs.wtcsystem.edu/wp-content/uploads/2026/08/WTCS-ESM-Complete-2026-0925.pdf (landing page https://mywtcs.wtcsystem.edu/educational-services/instructional-resources/educational-services-manual/) | procedures | A, D | F |
| WI-12 | Perkins V plan, April 2026 revision | Strengthening Career and Technical Education for the 21st Century Act (Perkins) State Plan | WTCS Board | https://www.wtcsystem.edu/assets/Perkins-V-State-of-Wisconsin-Plan-April-2026.pdf | perkins_plan | A, F | F |

Notes from the text:

- **Approval.** "The qualifications of educational personnel and the courses of study for each program offered in district schools shall be approved by the board" (38.04(4)(a)). Collegiate transfer programs "shall not comprise more than 25 percent of the approved credit hours offered in any technical college district" (38.04(4)(c)) [WI-STAT38]. Policy #310 requires districts to develop, suspend and discontinue programs "in accordance with the program development, approval, suspension and discontinuance processes in the WTCS Educational Services Manual" [WTCS-BPM]. The ESM's new-program chapter rests on "demonstration of local employment need": districts "must compare expected job openings in the district to the number of projected program completers", and a Concept Review and a Program Approval phase each go to the WTCS Board [WTCS-ESM]. The plan confirms the same process for postsecondary Perkins programs: "The WTCS program approval process is detailed in the Educational Services Manual (ESM)" [WI-PLAN26].
- **Funding.** General state aid (38.28) has been allocated in part by a formula "based on a district's performance in the 3 previous fiscal years". Its criteria include "The placement rate of students in jobs related to students' programs of study", "The number of degrees and certificates awarded in high-demand fields" and "The number of programs or courses with industry-validated curriculum". Each district picks 7 of the 10 criteria. The share has been 30 percent "In fiscal year 2016-17 and each fiscal year thereafter" (38.28(2)(be) and the paragraph that follows it) [WI-STAT38]. Incentive grants (38.27) fund programs "Which address the need to train emerging skills" and "high-cost instructional equipment necessary to develop or improve new or expanding occupational training programs". The same section also funds adult high school, ABE and ESL courses (38.27(1)(a)) [WI-STAT38]. Policy #407 "authorizes the System President to administer the distribution of federal funds to technical college districts", Perkins included [WTCS-BPM].
- **Applied degrees.** Applied associate degrees ("Associate Degree of Applied Arts (AAA) or Applied Sciences (AAS)", aid code 10) "are developed to assist people who are preparing for, or advancing in, an occupation". "Programs with more than 70 credits in the curriculum require written approval by the WTCS president" [WTCS-ESM]. Baccalaureate: the board supervises programs "with specific occupational orientations below the baccalaureate level" (38.001(1m)) [WI-STAT38]. No applied baccalaureate authority found.
- **Faculty.** TCS 3 sets minimum requirements, under s. 38.04(4)(a), for "district instructors teaching courses that apply to a degree or adult basic education". It defines its exclusions by reference to aid codes "as defined in the Wisconsin technical college system educational services manual" [WI-TCS3]. A rule therefore leans on the manual for its definitions.

### 3.2 Minnesota

Statute edition: "2026 Minnesota Statutes" (page header) [MN-136F].

| # | Citation | Title as printed | Issuer | Official URL | Type | Covers | Fetch |
|---|---|---|---|---|---|---|---|
| MN-1 | Minn. Stat. 136F.79 | SOLE STATE AGENCY. | Legislature | https://www.revisor.mn.gov/statutes/cite/136F/full | statute | (governance) | F |
| MN-2 | Minn. Stat. 136F.30 | COURSES AND PROGRAMS. | Legislature | same | statute | A | F |
| MN-3 | Minn. Stat. 136F.32 | DEGREES; DIPLOMAS; CERTIFICATES. | Legislature | same | statute | A, D | F |
| MN-4 | Minn. Stat. 136F.37 | JOB PLACEMENT IMPACT ON PROGRAM REVIEW; INFORMATION TO STUDENTS. | Legislature | same | statute | A | F |
| MN-5 | Minn. Stat. 136F.31 | CENTERS OF EXCELLENCE. | Legislature | same | statute | F | F |
| MN-6 | Minn. Stat. 136F.361 | CAREER AND TECHNICAL EDUCATION CERTIFICATION AND LICENSURE. | Legislature | same | statute | (educators) | F |
| MN-7 | Minn. Stat. 136F.38 | WORKFORCE DEVELOPMENT SCHOLARSHIPS. | Legislature | same | statute | (student aid) | F |
| MN-8 | Board Policy 3.36 | Academic Programs (Date of Last Review: 6/18/24) | Board of Trustees | https://www.minnstate.edu/board/policy/336.html | board_policy | A, D | F |
| MN-9 | System Procedure 3.36.1 | Academic Programs (Date of Last Review: 3/17/25) | Chancellor | https://www.minnstate.edu/board/procedure/336p1.html | procedures | A, D | F |
| MN-10 | Minnesota Perkins V Operational Guide, sections 1, 5, 8 | Section 1 - Administration of the Perkins V Grant; Section 5 - High-Quality CTE Programming; Section 8 - Distribution of Perkins Funding & Financial Requirements ("Date of Implementation: 07/01/2026") | Minnesota State System Office | https://www.minnstate.edu/system/cte/operational-guide/index.html, `.../section-1-administration.html`, `.../section-5-high-quality-cte-programming.html`, `.../section-8-distribution-of-perkins-and-financial-requirements.html` | procedures | A, F | F |
| MN-11 | Board Policy 5.9 | State Budget Requests and Annual Operating Budget Planning and Approval | Board of Trustees | https://www.minnstate.edu/board/policy/509.html | board_policy | F | F |
| MN-12 | 2020-2023 WIOA combined plan, Perkins section | MINNESOTA PYS 2020-2023 | State of Minnesota | https://s3.amazonaws.com/PCRN/docs/stateplan/MN_2020_State_Plan.pdf | perkins_plan | A, F | F; current plan not located (UNVERIFIED) |

Notes from the text:

- **Approval.** The board "shall review and approve or disapprove campus proposals for adding, deleting, or substantially changing programs of study", across all levels (136F.30) [MN-136F]. Policy 3.36 delegates: "The chancellor or designee's approval is required for new academic programs" [MN-BP336]. Procedure 3.36.1 Part 5 lists what a new program application must address, including "Program supply and demand data and unnecessary duplication" [MN-SP3361]. Its definitions carry the CTE content. An "Occupational program" is one "designed to prepare program graduates for entry, retention, or advancement in a specific occupation or set of closely allied occupations". "Technical credits" are "Credits in a field of study in applied scientific, technological, or occupational/professional fields in an approved CTE program" [MN-SP3361]. The board must "assess labor market data when conducting college program reviews" (136F.37) [MN-136F]. For Perkins: "Postsecondary programs must be approved by the Minnesota State Academic Programs unit and appear in the official program inventory in accordance with Minnesota State Board Policy 3.36 and System Procedure 3.36.1 ... Perkins-eligible career and technical education programs are determined by the CIP code assigned" [MN-OG5].
- **Funding.** No CTE-specific state funding for colleges was found in chapter 136F or in Board Policy 5.9, which covers budget planning only [MN-136F][MN-BP59]. Minnesota State's internal allocation framework was not located (UNVERIFIED). Perkins: 85 percent to consortia by formula, 10 percent leadership, 5 percent administration. Consortium funds are "split 50/50 between secondary and postsecondary", with "a maximum of 15% of funds going to local consortia as 'reserve'" [MN-OG8]. Centers of Excellence (136F.31) are program designations with "new designated funding"; the section does not use any CTE term [MN-136F].
- **Applied degrees.** "Technical colleges have the authority to confer undergraduate certificates, diplomas, and the following degrees: associate of science, and associate of applied science"; community and consolidated colleges may also confer the associate of arts and associate of fine arts; "Universities have the authority to confer ... baccalaureate, and graduate degrees" [MN-BP336]. An AAS "is awarded upon completion of a 60 credit academic program" and requires "a minimum of 15 credits selected from at least three of the ten goal areas of the Minnesota Transfer Curriculum. At least 30 credits must be in the academic program's occupational or technical field of preparation". A BAS "includes at least 30 credits focused on an occupation or set of closely allied occupations" [MN-SP3361]. Statute requires technical colleges to offer "diplomas or certificates in each technical education program, unless the board determines that a degree is the only acceptable credential for career entry" (136F.32 subd. 2) [MN-136F].
- **Stale designation.** 136F.79 makes the board "the sole state agency to receive and disburse federal funds authorized by the Vocational Education Act of 1963, as amended in the education amendments of 1976, Public Law 94-482, and Code of Federal Regulations, title 34, part 400". It adds that the board "shall develop the state plan according to terms of agreement with the state Board of Education" [MN-136F]. The Operational Guide cites 136F.79 together with Pub. L. 115-224 [MN-OG1]. Whether 34 CFR part 400 and a Minnesota state Board of Education still exist is UNVERIFIED (memory says neither does).

### 3.3 Colorado

Colorado statute text could not be read (section 6). Every C.R.S. citation below is S: it is copied from a CCCS document that cites it.

| # | Citation | Title as printed | Issuer | Official URL | Type | Covers | Fetch |
|---|---|---|---|---|---|---|---|
| CO-1 | C.R.S. 23-8-101 et seq. | "Career and Technical Education" (BP 9-73 reference); "State Assistance for Career and Technical Education" (BP 9-30 reference to §§ 23-8-102-103) | General Assembly | https://leg.colorado.gov/laws/colorado-revised-statutes (links to LexisNexis) | statute | F (secondary) | **BLOCKED**; S via [CO-BP930][CO-BP973] |
| CO-2 | C.R.S. 23-60-111, 23-60-202, 23-60-301 to -307 (incl. 23-60-303) | "Community College and Occupational Education Act of 1967"; "Acceptance of Congressional Acts" | General Assembly | same | statute | A, (governance) | **BLOCKED**; S |
| CO-3 | C.R.S. 23-60-211 (with 23-60-201, 23-1-133) | cited by SP 9-30b; title not seen | General Assembly | same | statute | D | **BLOCKED**; S |
| CO-4 | SBCCOE BP 9-30 | Approval of Academic Programs (revised May 8, 2024; reaffirmed June 11, 2025) | SBCCOE | https://cccs.edu/about/governance/policies-procedures/bp-9-30-approval-of-academic-programs/ | board_policy | A | F |
| CO-5 | SBCCOE BP 9-73 | Monitoring of Federal and State CTE Programs (revised October 8, 2025) | SBCCOE | https://cccs.edu/about/governance/policies-procedures/bp-9-73-monitoring-of-federal-and-state-cte-programs/ | board_policy | (accountability) | F |
| CO-6 | CCCS SP 9-30a | Associate Degrees (revised August 1, 2024) | CCCS Chancellor | https://cccs.edu/about/governance/policies-procedures/sp-9-30a-associate-degrees/ | procedures | D | F |
| CO-7 | CCCS SP 9-30b | Bachelor Degrees (revised March 11, 2020; appendices revised August 5, 2021) | CCCS Chancellor | https://cccs.edu/about/governance/policies-procedures/sp-9-30b-bachelor-degrees/ | procedures | D | F |
| CO-8 | Colorado CTE Administrators' Handbook 2026-27 | "Administrators Handbook: 2026-27" (159 pages) | CCCS | https://cteincolorado.org/wp-content/uploads/2026/07/Administrators-Handbook-2026_27.pdf (from https://cteincolorado.org/about-us/administrators-handbook/) | procedures | A, F | F |
| CO-9 | Postsecondary Program Approval web guidance | Postsecondary Program Approval | CCCS | https://cteincolorado.org/program-approval/postsecondary/ | procedures | A | F |
| CO-10 | 8 CCR 1504-2 | "SBCCOE Rules and Regulations (Colorado Career and Technical Education Act 8 CCR 1504-2 section 5)" as printed in the handbook | SBCCOE | Code of Colorado Regulations, https://www.sos.state.co.us/CCR/Welcome.do | rule | (secondary) | S; rule text not fetched |
| CO-11 | Perkins V plan, 2020 | COLORADO PERKINS V STATE PLAN | SBCCOE | https://s3.amazonaws.com/PCRN/docs/stateplan/CO_2020_State_Plan.pdf | perkins_plan | F | F; current plan not opened (a "Perkins State Plan" link is on https://cteincolorado.org/funding/) |

Notes from the text:

- **Approval.** BP 9-30 has two operative sentences. "All post-secondary certificate programs, all degree programs, and all high school diploma programs offered within the Colorado Community College System must have the approval of the State Board". And "All secondary career and technical education programs must have the approval of the Board, in order to receive federal and state career and technical education funding" [CO-BP930]. The handbook reads the policy more widely: "The SBCCOE (BP 9-30) requires that all institutions seeking state and/or federal funding for secondary CTE programs or postsecondary CTE degree or certificates shall submit such programs for Board approval". Its postsecondary providers are "Colorado Public Community Colleges, Postsecondary Area Technical Colleges, and the Department of Corrections" [CO-HB27]. BP 9-30's own text does not say "postsecondary CTE"; the handbook's wider reading is a discrepancy to flag, like 04 section 7.9 [NOTE-04]. Applications go through the "Colorado CTE Gateway". For postsecondary programs CCCS "has approved a list of CIP codes to be utilized for Program Approval" [CO-HB27]. The web guidance asks for an advisory committee roster and work-based learning evidence, and says "Programs must show a high school program of study collaboration" [CO-PSPA].
- **Funding.** The CTA entitles "school districts conducting any course of career and technical education, approved by the [SBCCOE]" to program support (handbook 1.2.2, "State Legislation: Secondary") [CO-HB27]. No CTE-specific state funding for colleges was found. The 2020 plan kept "its historical split of 60% of the Non-Reserved Local funds for postsecondary education and 40% for secondary education". Its reasons: area technical colleges sit in the postsecondary share, secondary per-pupil funding "is significantly higher than the College Opportunity Fund (COF) stipend", and secondary recipients get "approximately $25 million" through CTA appropriations [CO-PLAN20]. Whether the current plan keeps the split is UNVERIFIED.
- **Applied degrees.** The A.A.S. ("with the occupational field specified") ranges from "60 (minimum) to 75 (maximum)" semester credit hours, with 15 of general education [CO-SP930A]. SP 9-30b covers the "Bachelor of Applied Science" ("generally a career-oriented degree that is typically designed to build on the Associate of Applied Science") and the BSN at system colleges. It cites C.R.S. 23-60-211, and the board must approve upper-division tuition rates [CO-SP930B].
- **Accountability.** BP 9-73 has CCCS monitor "5% of the eligible population of subrecipients" each year. That covers "all state, postsecondary, and secondary institutions (subrecipients) that receive federal and/or state career and technical education funding", including civil rights compliance under the state's "Methods of Administration (MOA) Plan" [CO-BP973].

### 3.4 Kansas

Statute pages carry no edition line beyond the site footer "www.ksrevisor.gov 2026". Currency is UNVERIFIED.

| # | Citation | Title as printed | Issuer | Official URL | Type | Covers | Fetch |
|---|---|---|---|---|---|---|---|
| KS-1 | K.S.A. 74-32,405 | Acceptance of federal act; state board to prepare state plan and supervise administration. | Legislature | https://www.ksrevisor.gov/statutes/chapters/ch74/074_032_0405.html | statute | (governance) | F |
| KS-2 | K.S.A. 74-32,402 | Postsecondary technical education authority; powers and duties; credit hour funding distribution formula; vice-president of workforce development and executive director of authority. | Legislature | https://www.ksrevisor.gov/statutes/chapters/ch74/074_032_0402.html | statute | A, F | F |
| KS-3 | K.S.A. 71-1801 to 71-1810 (71-1802, -1803, -1810 read) | POSTSECONDARY TIERED TECHNICAL EDUCATION STATE AID ACT | Legislature | https://www.ksrevisor.gov/statutes/ksa_ch71.html; sections at `.../chapters/ch71/071_018_0002.html`, `..._0003.html`, `..._0010.html` | statute | F, A | F |
| KS-4 | K.S.A. 72-3810 | Tuition and fees of students; liability; schedule. | Legislature | https://www.ksrevisor.gov/statutes/chapters/ch72/072_038_0010.html | statute | F | F |
| KS-5 | K.S.A. 74-32,410 | Allocation and distribution of state and federal funds. | Legislature | listed on https://www.ksrevisor.gov/statutes/ksa_ch74.html | statute | F | heading only (F); text not opened |
| KS-6 | KBOR Policy Manual ch. III, "APPROVAL OF PROGRAMS FOR COMMUNITY COLLEGES, TECHNICAL COLLEGES AND WASHBURN INSTITUTE OF TECHNOLOGY" (III.A.5) | as printed; manual "Rev. 6/18/2026" | Kansas Board of Regents | https://www.kansasregents.gov/resources/PDF/About/Policies_ByLaws_Missions/06182026_Policy_Manual.pdf (link text "Kansas Board of Regents Policy Manual (pdf)" on https://www.kansasregents.gov/about/policies-by-laws-missions/board_policy_manual_2, "Last revised October 12, 2026") | board_policy | A, D | curl **406**; F (WebFetch) |
| KS-7 | KBOR Policy Manual ch. III, degree definitions ("Associate in applied science degree") and dual credit section | as printed | Kansas Board of Regents | same | board_policy | D, F | F (WebFetch) |
| KS-8 | Perkins V plan, 2020 | KANSAS STATE PLAN for CAREER TECHNICAL EDUCATION (2020-2023) | Kansas Board of Regents | https://s3.amazonaws.com/PCRN/docs/stateplan/KS_2020_State_Plan.pdf | perkins_plan | — | F; current plan not located (UNVERIFIED) |

Notes from the text:

- **Approval.** The TEA has "delegated authority from the board of regents to coordinate state-wide planning for postsecondary technical education, new postsecondary technical education programs and contract training". It reviews programs "and make[s] recommendations to the state board of regents for approval or disapproval of such programs for state funding purposes". Its recommendations take effect "unless the state board, by majority vote thereof, vetoes the recommendation within 45 days" (74-32,402(a)(1), (3), (b)) [KS-74-32402]. The Board Policy Manual requires "Board approval ... for the establishment of new degree and technical certificate programs" at two-year institutions. "Completed proposals for technical degree and certificate programs are reviewed by the Kansas Postsecondary Technical Education Authority". The criteria include "labor data regarding employment trends, projected job openings, specific support from local business/industry" and an advisory council "in the planning and development of a new technical program". The section adds: "Note: Program approval does not indicate eligibility for Perkins funds" [KBOR-PM].
- **Funding.** Community colleges, technical colleges and the Washburn Institute of Technology get "postsecondary tiered technical education state aid" for tiered technical course credit hours, "in an amount to be determined by the state board using a credit hour cost calculation model". The model must be "tiered to recognize and support cost differentials in providing high-demand, high-tech training" and "take[] into consideration target industries critical to the Kansas economy" (71-1803(a)) [KS-71-1803]. A "Technical program" must "lead to technical skill proficiency, an industry-recognized credential, a certificate or an associate degree" (71-1802(i)). A "Tiered technical course" is one "which the state board has identified as a tiered technical course" (71-1802(j)) [KS-71-1802]. 72-3810(c) bars tuition for secondary students in a college "career technical education course or program". It has the Board of Regents "distribute state funds to community colleges, technical colleges and the Washburn institute of technology for the cost associated with secondary students enrolled in postsecondary career technical education programs" [KS-72-3810]. The statute does not use the name "Excel in CTE". The Policy Manual's dual credit section does ("the Excel in Career Technical Education program") [KBOR-PM]. That 72-3810(c)(2) is that program's funding authority is this research's reading (UNVERIFIED).
- **Applied degrees.** An "Associate in applied science degree" consists of "a minimum of 60 semester credit hours and a maximum of 68 semester credit hours, in which not less than 15 semester credit hours in general education and not less than 30 semester credit hours in the area of specialized preparation are required" [KBOR-PM]. Universities "are encouraged to develop program-to-program articulation agreements for the AAS degree, particularly when offering applied baccalaureate degrees" [KBOR-PM]. The two-year approval section also holds a "Reduced credit baccalaureate degree programs" procedure, with approval "limited to three academic years" and no TEA review [KBOR-PM]. Whether any Kansas two-year college has baccalaureate authority was not checked (UNVERIFIED).
- **Vocabulary.** The Revisor's Note to 74-32,405: "the phrase 'career and technical education' generally is used when referring to federal law or federal requirements; the phrase 'career technical education' generally is used when referring to state law and state requirements" [KS-74-32405].

### 3.5 Texas

Texas statute and rule text could not be read (section 6). Rule citations are copied from the THECB guidelines (F for the citation, S for the rule's content).

| # | Citation | Title as printed | Issuer | Official URL | Type | Covers | Fetch |
|---|---|---|---|---|---|---|---|
| TX-1 | Perkins V plan, 2020 | TEXAS STATE PLAN FOR THE STRENGTHENING CAREER AND TECHNICAL EDUCATION FOR THE 21ST CENTURY ACT (PERKINS V) | Texas Education Agency | https://s3.amazonaws.com/PCRN/docs/stateplan/TX_2020_State_Plan.pdf | perkins_plan | — | F; current plan not located (UNVERIFIED) |
| TX-2 | THECB Career and Technical Education Guidelines | Career and Technical Education Guidelines, April 2025 ("effective April 1, 2025"); replaces the GIPWE | THECB Workforce Education Division | https://reportcenter.highered.texas.gov/agency-publication/guidelines-manuals/career-and-technical-education-guidelines/ (serves a PDF) | procedures | A, D, F | F |
| TX-3 | 19 TAC ch. 2, subch. A (rules 2.3, 2.5), L (2.262), M (2.293), N (2.322) | as cited in TX-2 | THECB | https://texas-sos.appianportalsgov.com/rules-and-meetings (links on THECB pages) | rule | A, D | **BLOCKED** (JavaScript app); S |
| TX-4 | TEC 130A.101(c)(1) | cited on the THECB High-Demand Fields page | Legislature | https://statutes.capitol.texas.gov/ | statute | F | **BLOCKED** (JavaScript shell, both clients); S via [TX-HDF] |
| TX-5 | 19 TAC ch. 13, subch. T (rules 13.592, 13.597); rule 13.556(b) "(relating to Performance Tier: Fundable Outcomes)" | as cited | THECB | as TX-3 | rule | F, A | **BLOCKED**; S |
| TX-6 | THECB Formula Funding and High-Demand Fields pages | Formula Funding; High-Demand Fields | THECB | https://www.highered.texas.gov/community-college-finance/formula-funding/ ; https://www.highered.texas.gov/community-college-finance/high-demand-fields/ | guidance | F | F |
| TX-7 | TEC 130.0012 (junior college baccalaureates) | not seen | Legislature | https://statutes.capitol.texas.gov/Docs/ED/htm/ED.130.htm | statute | D | **BLOCKED**; citation from memory, UNVERIFIED |

Notes from the text:

- **Approval.** The guidelines "include rules adopted by the Texas Higher Education Coordinating Board ..., codified in TAC, Title 19, Part 1. For the purposes of these guidelines, all references to 'must' mean the same as 'shall' in the applicable Texas Administrative Code subchapter". They cover applied associate degrees (chapter 2), certificates (chapter 3), local need courses (chapter 4) and CTE course maintenance [TX-CTEG]. Applied associate criteria point to "Texas Administrative Code, Chapter 2, Subchapter A, Rule 2.5". Factors include "labor market information, and value of the credential" and a 30-day comment period for institutions offering "substantially similar programs in the region" [TX-CTEG]. A new certificate "for which there is no graduate and wage data must be determined to be a credential of value, as defined in Rule 13.556(b)". That definition sits in the finance rules [TX-CTEG].
- **Funding.** Performance Tier funding "is calculated based on the number of credentials the college awards, with an emphasis on credentials for high-demand occupations" [TX-FORMULA]. "Texas Education Code Section 130A.101(c)(1) provides for public junior colleges to earn additional funding for a credential conferred in a high-demand field (HDF)", identified under "Texas Administrative Code, Title 19, Chapter 13, Subchapter T" [TX-HDF]. The formula is general (all credentials, transfer and dual credit outcomes), with a high-demand weight.
- **Applied degrees.** "The AAS program may serve as a foundation for the Bachelor of Applied Science (BAS), Bachelor of Applied Arts and Sciences (BAAS), and the Bachelor of Applied Technology (BAT) degree". An applied associate degree "is limited to 60 SCHs unless the institution determines that there is a compelling academic reason" (TEC 61.05151, S) [TX-CTEG].
- **Apprenticeship.** Related classroom instruction may count toward an applied associate degree or a CTE certificate. Classroom costs can be funded by the Texas Workforce Commission under TEC chapter 133 (S) [TX-CTEG]. This is 03's edge 5.4 option B in practice.

### 3.6 Summary: how each state governs postsecondary CTE

| State | Approval | State CTE funding for colleges | Applied associate | Applied baccalaureate |
|---|---|---|---|---|
| WI | WTCS Board approves all programs of an occupational-only system (38.04(4); Policy #310); process in the ESM | General state aid, 30% allocated on outcomes incl. related-job placement and high-demand fields (38.28); incentive grants for occupational programs and equipment (38.27) | AAS/AAA; >70 credits needs WTCS president approval | None: "below the baccalaureate level" (38.001(1m)) |
| MN | Board (via chancellor) approves all programs (136F.30; Policy 3.36; Procedure 3.36.1); Perkins status follows CIP code | None CTE-specific found | AAS 60 credits, ≥30 occupational/technical | BAS at universities only |
| CO | SBCCOE approves secondary and (per handbook) postsecondary CTE programs at every provider seeking CTE money; CIP list | None for colleges found; CTA funds secondary; Perkins 60/40 postsecondary (2020 plan) | AAS 60-75 credits | BAS at system colleges (SP 9-30b; C.R.S. 23-60-211, S) |
| KS | Board of Regents approves after TEA review (74-32,402; Policy Manual III.A.5) | CTE-specific: tiered technical state aid per course credit hour (71-1801 et seq.); state funds for secondary students in college CTE (72-3810(c)) | AAS 60-68 credits | Universities via AAS articulation; a reduced-credit baccalaureate procedure in the two-year section |
| TX | THECB approves applied associate degrees and CTE certificates (19 TAC ch. 2, S; CTE Guidelines) | General performance formula with high-demand field funding (TEC 130A.101(c)(1), S) | AAS/AAA, 60 SCH default | BAS/BAAS/BAT named; statute BLOCKED |

Against Oregon [NOTE-04]: Oregon is closest to Texas. Approval is by a higher education commission under a CTE-specific rule (OAR 589-006-0300) that names a process book. ORS 341.655 distributes federal CTE funds. State money reaches CTE through the general Community College Support Fund formula, which counts "CTE/Workforce students" as a prioritized population (OAR 589-002-0120; 04 section 7.8): a CTE weight inside a general formula.

---

## 4. Testing the taxonomy

### 4.1 Instrument-by-instrument results

Leg 1 (obligated party) passed for every instrument: each is issued by, or binds, an eligible agency, a postsecondary system board or a CTE provider. The CTE-provider clause covered Colorado's approval of programs at area technical colleges and local district colleges, which SBCCOE does not govern. "Verdict under 03" applies leg 2 as written in 03 section 3.2 [NOTE-03]. "Should be" is this research's view. Misfit numbers refer to 4.2.

| # | Instrument | Verdict under 03 (corpus) | Should be | Tags (03 list) | Level | Misfit |
|---|---|---|---|---|---|---|
| WI-1 | 38.001 mission | out: no listed CTE term; institutional mission (3) | in, as the provision that makes the system CTE | governance | post | 1, 2 |
| WI-2 | 38.01 definitions | out (3) | in | program-approval | post | 1, 4 |
| WI-3 | 38.04(4) approval of courses and faculty | out: applies to all programs (3) | in, except (4)(e) driver education | program-approval, educators | post | 1 |
| WI-4 | 38.04(5) federal cooperation | out: "technical education" is not a listed term | in | governance | post | 2, 9 |
| WI-5 | 38.27 incentive grants | in if "occupational training programs" counts as a program type; drags ABE/ESL (1)(a) with it | in, with (1)(a) noted for corpus 2 | funding | post, adult | 2, 6 |
| WI-6 | 38.28 state aid | out: general formula (3), `left_out:` per 03 edge 5.8 | in: it is the system's CTE funding | funding, accountability | post | 1, 11 |
| WI-7 | 38.41; TCS 17 | unclear: no edge covers business training grants | out | — | adult | 5 |
| WI-8 | TCS 3 | out: all instructors (3) | in | educators | post | 1 |
| WI-9 | Policy #310 | out unless "occupational areas" counts | in | program-approval | post | 1, 2 |
| WI-10 | Policies #300, #309, #312, #317, #407 | #407 in (names Perkins); #300, #312 in; #309, #317 depend on the term list; #323, #404 out (general) | as stated | work-based-learning, program-approval, programs-of-study, credit-transfer, governance, funding | post | 2 |
| WI-11 | ESM | mixed manual; type `procedures` in only if a statute, rule or plan makes it operative (here a board policy does) | in, by chapter | program-approval, work-based-learning, credentials, credit-transfer, educators | post | 6, 7 |
| WI-12 | Perkins plan | in | in | most | both | — |
| MN-1 | 136F.79 | out: "vocational" is not a listed term | in | governance | both | 2, 9 |
| MN-2 | 136F.30 | out (3) | out (3): covers graduate programs too | — | post | — |
| MN-3 | 136F.32 | in ("technical education program") | in | program-approval | post | 4 |
| MN-4 | 136F.37 | in if "technical and occupational programs" counts | in | accountability, program-approval | post | 2 |
| MN-5 | 136F.31 | out: no CTE term | boundary; leave out with a `left_out:` note | — | post | — |
| MN-6 | 136F.361 | in | in | educators | sec (issuer post) | — |
| MN-7 | 136F.38 | out (5), edge 5.8 | out (5) | — | post | — |
| MN-8 | Policy 3.36 | out (3) | out (3); Part 4 award authority cited from corpus 1 | — | post | 8 |
| MN-9 | Procedure 3.36.1 | mixed: definitions and diploma and AAS standards name CTE terms | slice by Part and Subpart | program-approval | post | 4, 6 |
| MN-10 | Operational Guide | in (names Perkins); type `procedures` not covered, since only grant terms make it operative | in | governance, funding, program-approval, programs-of-study, accountability | both | 3, 7 |
| MN-11 | Policy 5.9 | out (3) | out | — | post | — |
| CO-1 | C.R.S. 23-8 | in | in | funding | sec | — |
| CO-2 | C.R.S. 23-60 (CTE parts) | in for 23-60-303; 23-60-202 mixed | in (CTE sections) | governance | both | 6 |
| CO-3 | C.R.S. 23-60-211 | out (3): CC baccalaureate | out (3) | — | post | 8 |
| CO-4 | BP 9-30 | mixed in one unit: general approval plus secondary CTE approval; dominant subject unclear | in (1), cited from 3 | program-approval | both | 6 |
| CO-5 | BP 9-73 | in | in | accountability, special-populations, governance | both | — |
| CO-6 | SP 9-30a | mixed: A.A., A.S. and A.A.S. | slice; A.A.S. part in | program-approval | post | 4, 6 |
| CO-7 | SP 9-30b | out (3) | out (3), but see misfit 8 | — | post | 8 |
| CO-8 | Handbook | in | in, by section | program-approval, funding, educators, accountability, work-based-learning, programs-of-study | both | 3, 7 |
| CO-9 | Postsecondary approval page | in | in (or watch page) | program-approval, work-based-learning, programs-of-study | post | — |
| CO-10 | 8 CCR 1504-2 | in | in | funding, educators | sec | — |
| CO-11 | Perkins plan | in | in | most | both | — |
| KS-1 | 74-32,405 | in (names Perkins) | in | governance | both | 9 |
| KS-2 | 74-32,402 | out on a literal reading: "postsecondary technical education" is not a listed term | in | governance, program-approval, funding, accountability, programs-of-study | post | 2, 5 |
| KS-3 | 71-1801 et seq. | in only via "technical program"; its definition copies Perkins §3(5) | in | funding, program-approval | post | 2, 3 |
| KS-4 | 72-3810 | in ("career technical education course or program"), but edge 5.8 could send it to 5 | in | funding, credit-transfer | sec, post | 10 |
| KS-6 | Policy Manual III.A.5 | mixed: one section approves all two-year programs, with TEA review for technical ones | in (1), cited from 3 | program-approval | post | 3, 6 |
| KS-7 | AAS definition; dual credit section | AAS definition in a general definitions list; dual credit general (4) except the Excel sentence | AAS definition in; dual credit out, but its Excel sentence is cited | program-approval, credit-transfer | post | 4, 6, 10 |
| TX-2 | CTE Guidelines | in; type `procedures` operative because it restates rule, which 03 does not anticipate | in, with a `restates` link to the rules | program-approval, work-based-learning, credentials | post | 4, 7 |
| TX-3 | 19 TAC ch. 2 subch. L, M, N | in (CTE subchapters); subch. A out (3) | as stated | program-approval | post | — |
| TX-4 / TX-5 | TEC 130A.101(c)(1); 19 TAC ch. 13 | out (3): general formula; `left_out:` per 03 edge 5.8 | out, but 13.556(b) is a definition that CTE approval depends on | (funding) | post | 11 |
| TX-7 | TEC 130.0012 | out (3) | out (3) | — | post | 8 |

### 4.2 Misfits and proposed wording

**Misfit 1. In technical-college-only systems, leg 2 sends the CTE law to corpus 3 (wrongly excluded).** Wisconsin's board supervises "programs with specific occupational orientations below the baccalaureate level", and collegiate transfer is capped at 25 percent of credit hours [WI-STAT38]. Its approval statute (38.04(4)), state aid (38.28), faculty rule (TCS 3) and Policy #310 all "apply to all programs", so 03's leg 2 sends them to the default corpus. A Wisconsin CTE record would then hold the Perkins plan and almost no state law. Kansas's technical colleges and Minnesota's technical colleges are the same kind of institution, but there the CTE-specific text (71-1802, 136F.32 subd. 2) passes on its own words. A naive fix would wrongly include 38.04(4)(e), the driver education course standards. Proposed addition to 03 section 3.2, leg 2:

> A provision that applies to all programs of an institution or system whose statutory mission is occupational or technical education below the baccalaureate (for example Wis. Stat. 38.001(1m)) counts as CTE-specific, except where it governs collegiate transfer programs, general education, adult basic education, or matters outside instruction.

Add a state-level note, `system_mission: technical`, so the rule is applied once per system, not argued per section.

**Misfit 2. The term list in leg 2 is too short (wrongly excluded).** 03 qualifies a provision when it "names CTE, a CTE program type (for example 'occupational preparatory course', 'career and technical education program', 'skill center'), or Perkins" [NOTE-03]. The texts found use:

- "technical education" (Wis. Stat. 38.04(5)); "postsecondary technical education" (K.S.A. 74-32,402);
- "vocational" (Minn. Stat. 136F.79; K.S.A. 72-3810(d); Wis. Stat. 38.01 "Vocational diploma program");
- "career technical education" (Kansas state usage, per the Revisor's Note to 74-32,405);
- "occupational program" (Minn. Proc. 3.36.1); "occupational education" (WTCS Policy #317); "occupational training programs" (Wis. Stat. 38.27);
- "technical program", "tiered technical course" (K.S.A. 71-1802);
- "applied associate degree", "associate of applied science", "technical diploma";
- "workforce education" (THECB's division name, which also covers continuing education).

Proposed replacement sentence:

> A provision qualifies when it uses a term on the CTE term list kept in `_meta/domain.yml` (current and legacy names for CTE, CTE program and award types, and Perkins and its predecessor Acts), or when misfit 1 or misfit 3 applies.

Seed the list with the terms above. "Workforce education" should qualify only with a CTE program or award type next to it, because THECB uses it for non-credit continuing education as well.

**Misfit 3. CTE status is set by a classification the text does not show (wrongly excluded).** Minnesota's only postsecondary approval instruments (Policy 3.36, Procedure 3.36.1) are general. Which programs count as CTE is decided by the CIP code in the program inventory [MN-OG5]. Colorado approves postsecondary programs from a CCCS-approved CIP list [CO-HB27]. Kansas funds courses the board "has identified as a tiered technical course" [KS-71-1802], and says program approval is separate from Perkins eligibility [KBOR-PM]. Proposed additions:

- To leg 2: "... or it governs programs or courses that the eligible agency or a postsecondary system classifies as CTE (for example by a CIP code list, a tiered-course list or a Perkins-eligible flag in a program inventory)."
- To 03 section 3.3: widen `credential_list` to `designation_list`, covering credential lists, CTE CIP lists and tiered-course lists. Formats are likely spreadsheets or database views, which is the same owner question as 03's credential lists.
- To 03 section 6: a field `cte_designation_basis` with values `named in text`, `system mission`, `classification list`.

**Misfit 4. No tag fits award standards (a provision no tag fits).** Credit ranges, general education minimums and technical-credit minimums for AAS degrees, diplomas and technical certificates appear in every state (WI ESM; MN Proc. 3.36.1; CO SP 9-30a; KBOR degree definitions; TX Guidelines chapters 2-3). `credentials` in 03 means industry-recognized credentials and diploma endorsements, and `program-approval` speaks of programs, not award types. Proposed wording for the `program-approval` row in 03 section 4, which keeps the list at 11:

> Approval of CTE courses, programs and programs of study; approval criteria and program standards; standards for CTE awards (certificates, technical diplomas and applied associate degrees: credit ranges, general education and technical credit minimums, stacking rules); size, scope and quality; local applications and CLNA.

**Misfit 5. Customized and contract training has no edge (unclear inclusion).** Wis. Stat. 38.41 grants fund "skills training or other education related to the needs of business", with rules in TCS 17 [WI-STAT38]. K.S.A. 74-32,402(a)(1) gives the TEA planning authority over "contract training" [KS-74-32402]. Perkins §3(5) requires "a sequence of courses" [NOTE-03], which business training usually is not. Proposed line for 03's out-of-scope list:

> customized, contract and incumbent-worker training for employers, and grants for it, unless delivered as an approved credit program or a state-approved non-credit CTE certificate. A section that merely mentions contract training (K.S.A. 74-32,402) stays in for its other content.

**Misfit 6. Mixed smallest units break the dominant-subject rule (wrongly included or excluded).** Examples:

- Colorado BP 9-30 has two sentences, one general (all CCCS programs) and one CTE (secondary CTE programs for funding).
- KBOR III.A.5 approves all two-year programs and gives the TEA the technical ones.
- Wis. Stat. 38.27 funds occupational programs and ABE/ESL in one section.
- Minnesota Procedure 3.36.1 and the WTCS ESM are single documents spanning general, CTE and adult education material.

03 says mixed sections go "by their dominant subject" [NOTE-03]. That gives no answer for BP 9-30, and for 38.27 it carries ABE into corpus 1. Proposed rule for 03 section 5.3:

> For board policies, procedures and manuals the unit is the numbered part, chapter or subsection, not the document. A unit that still mixes CTE and general provisions goes to corpus 1 if it contains an operative CTE approval, funding or accountability requirement, and the other corpus cites it; otherwise it goes to the default corpus. Provisions that belong to corpus 2 (ABE, ESL, adult high school) are named in the record's `left_out:`.

**Misfit 7. The `procedures` type admits too little (wrongly excluded) and cannot mark restated rule text (duplicates).** 03 admits procedures "when a statute, rule or the Perkins plan makes it operative" [NOTE-03]. In practice:

- The WTCS ESM is made operative by Board Policy #310, and rule TCS 3 relies on it for definitions [WTCS-BPM][WI-TCS3].
- The Minnesota Operational Guide is operative through grant terms: "All grant recipients are expected to adhere to the policies and procedures for audit compliance and program quality purposes" [MN-OG].
- The Texas Guidelines restate rule text, and their "must" means "shall" [TX-CTEG].

Proposed wording for 03 section 3.3:

> `procedures`: in when a statute, rule, board policy, the Perkins plan or a grant award makes it operative.

Add `restates rule` as a value of `binding_status`, with a `restates:` link to the rule records, so restated rule text is not counted or retrieved twice.

**Misfit 8. The applied baccalaureate line differs from state to state.** 03 keeps OAR 589-006-0300 whole in corpus 1, BAS and BSN approval included, while community college baccalaureates go to corpus 3 [NOTE-03]. In this sample:

- Colorado's BAS standards (SP 9-30b) go to corpus 3.
- Minnesota's BAS sits in a general procedure (3).
- Kansas's reduced-credit baccalaureate goes to corpus 3.
- Texas's BAT statute goes to corpus 3 (and is BLOCKED).
- Wisconsin has none.

So "applied degrees" is answered from corpus 1 for Oregon and from corpus 3 everywhere else. Proposed note for 03 section 5.3:

> Applied baccalaureate standards belong to corpus 3 in every state. Where a CTE section also approves applied baccalaureates (OAR 589-006-0300), corpus 1 holds it whole with `also_covers: applied-baccalaureate`. Analyst questions about applied degree ladders are answered from both corpora.

The alternative is to bring applied baccalaureates into corpus 1 because they are built on the AAS (CO SP 9-30b; TX Guidelines). That is an owner decision (section 5).

**Misfit 9. `perkins_provisions` cannot hold legacy or generic federal references.** Minn. Stat. 136F.79 cites the Vocational Education Act of 1963 and 34 CFR part 400. Wis. Stat. 38.04(5) cites "any federal act pertaining to technical education". K.S.A. 74-32,405 cites Perkins "and acts amendatory thereof". None of these maps to 20 U.S.C. section numbers. Proposed addition to 03 section 6:

> `federal_act_as_cited` (verbatim). `perkins_provisions` may be empty. `stale_federal_reference: true` when the cited Act or rule has been superseded.

The Minnesota and Colorado naming problems in finding 8 also belong in an inconsistencies list like 04 section 7.9.

**Misfit 10. Edge 5.8 (student aid) does not decide state payments to colleges for dual-enrolled CTE students.** K.S.A. 72-3810(c) bars tuition for secondary students in college CTE programs and pays the colleges instead [KS-72-3810]. 03's edge 5.8 sends "CTE scholarships and grants to students" to corpus 5 and "CTE program grants to schools and colleges" to corpus 1 [NOTE-03]. This payment is both at once. Proposed wording for edge 5.8:

> Decide by payee and purpose. State money paid to a CTE provider, including payments in place of tuition for students in a CTE dual enrollment program, is `funding` (and, where it is dual enrollment, `credit-transfer`) in corpus 1. An award that a student holds and takes to an institution of their choice goes to corpus 5.

**Misfit 11. General funding formulas carry definitions that CTE approval depends on.** Texas certificate approval requires a "credential of value, as defined in Rule 13.556(b)", a finance rule [TX-CTEG]. Wisconsin's outcomes formula uses "industry-validated curriculum" and "high-demand fields", which the board and the Department of Workforce Development determine jointly [WI-STAT38]. 03's `left_out:` record (edge 5.8, CTE weights inside general formulas) shows where a formula lives. It does not carry a definition that a corpus 1 rule depends on. Proposed: a `depends_on:` relation (citation plus corpus) for definitions in default-corpus sections that a CTE approval or funding provision relies on. Also a field `funding_model` with the values found here:

- `none CTE-specific` (MN, CO colleges);
- `CTE-specific formula` (KS, by course tier);
- `general formula, outcomes share` (WI);
- `general formula, high-demand weight` (TX);
- `general formula, CTE weight` (OR, OAR 589-002-0120 [NOTE-04]).

ECS's secondary funding models are the parallel for K-12 [NOTE-03].

### 4.3 Tag use

Instruments in section 4.1 that a tag fits ("in" or "should be in"):

| Tag | Used by | Count |
|---|---|---|
| `program-approval` | WI-2, WI-3, WI-9, WI-10, WI-11; MN-3, MN-4, MN-9, MN-10; CO-4, CO-6, CO-8, CO-9; KS-2, KS-3, KS-6, KS-7; TX-2, TX-3 | 19 |
| `funding` | WI-5, WI-6, WI-10; MN-10; CO-1, CO-8, CO-10; KS-2, KS-3, KS-4 | 10 |
| `governance` | WI-1, WI-4, WI-10; MN-1, MN-10; CO-2, CO-5; KS-1, KS-2 | 9 |
| `accountability` | WI-6; MN-4, MN-10; CO-5, CO-8; KS-2 | 6 |
| `educators` | WI-3, WI-8, WI-11; MN-6; CO-8, CO-10 | 6 |
| `work-based-learning` | WI-10, WI-11; CO-8, CO-9; TX-2 | 5 |
| `programs-of-study` | WI-10 (#312 CTSOs); MN-10; CO-8, CO-9; KS-2 | 5 |
| `credit-transfer` | WI-10 (#317), WI-11; KS-4, KS-7 | 4 |
| `credentials` | WI-11 (technical skill attainment); TX-2 (credential of value) | 2 |
| `special-populations` | CO-5 (civil rights monitoring) | 1 |
| `career-advising` | none | 0 |

`career-advising` was used by nothing in this postsecondary set, and `credentials` and `special-populations` were used only lightly. That reflects the sample, not a flaw in the tags: Perkins plans and secondary law (03 section 7, questions 12, 19, 20) will use them. No tag needs to be dropped. `program-approval` carries almost half the postsecondary load. Splitting off an `awards` tag (misfit 4) is the alternative to broadening it, if analysts filter by award type.

### 4.4 What fitted without change

- **Leg 1's "CTE provider obliged by a state-level instrument"** covered Colorado's approval of programs at institutions SBCCOE does not govern, and Kansas's TEA review [CO-HB27][KBOR-PM].
- **The `level` field with `issuer_role`** handled postsecondary boards issuing secondary rules: BP 9-30's secondary sentence, and Minn. Stat. 136F.361 on secondary CTE teacher preparation by the university and college board [CO-BP930][MN-136F].
- **Perkins §3(5) as the anchor** matched the Kansas statute almost word for word: a technical program must "lead to technical skill proficiency, an industry-recognized credential, a certificate or an associate degree" [KS-71-1802][NOTE-03].
- **Edge 5.8 for student scholarships** sent Minn. Stat. 136F.38 to corpus 5 cleanly.
- **Edge 5.4 option B** matched WTCS Policy #300, ESM chapter 8 and the Texas Guidelines' apprenticeship section, all college-side related instruction.
- **The `governance` tag's "CTE boards"** fitted the Kansas TEA, a CTE board inside a postsecondary system.

---

## 5. Questions for the owner

1. **Technical-college systems (misfit 1).** Adopt the system-mission rule? It moves most of Wisconsin's chapter 38 approval, aid and faculty law into corpus 1 and out of corpus 3's default.
2. **Applied baccalaureates (misfit 8).** Corpus 3 in every state, with Oregon's 589-006-0300 as a noted exception? Or bring applied baccalaureate standards into corpus 1 because they sit on top of the AAS?
3. **Classification lists (misfit 3).** Hold CIP lists and tiered-course lists as `designation_list` documents, or record only the field `cte_designation_basis`?
4. **Customized training (misfit 5).** Out of scope, as proposed?
5. **Access policy.**
   - CCCS's robots.txt disallows `ClaudeBot`, which is not this research's client; is a production fetcher run from this project covered by that rule?
   - The Colorado Secretary of State and KBOR robots files carry `Content-Signal: search=yes,ai-train=no,use=reference`, as `rules.ok.gov` did in 02.
   - KBOR refuses curl with 406 and served WebFetch.

   The same questions as 02 questions 3-4, for three more hosts.
6. **Texas.** Its statutes and administrative code are JavaScript applications that neither client could read. Keep Texas as a comparison state with stubs, or find another official text source? None was looked for, to avoid a workaround.
7. **Pilot swap (02 question 6).** Wisconsin's statutes, rules, board policies, manual and current plan all fetched with curl. On access alone it is the better fourth pilot than Oklahoma.
8. **Current plans.** Only Wisconsin's current submission was found. Minnesota, Colorado, Kansas and Texas were read from 2020-cycle plans. Should finding current plans for non-pilot states be a ticket?

---

## Access problems and gaps

| Item | Status |
|---|---|
| Colorado Revised Statutes | **BLOCKED.** `leg.colorado.gov/laws/colorado-revised-statutes` links only to LexisNexis. The link resolves to `advance.lexis.com/container?...`, a cookie-test JavaScript page with no text. The legislature's robots.txt disallows `/laws/session-laws/*/download`, so session laws were not tried. All C.R.S. content is S |
| Code of Colorado Regulations (8 CCR 1504-2) | Not fetched. The SOS robots.txt declares `Content-Signal: search=yes,ai-train=no,use=reference` and disallows named AI crawlers (not this client). Rule content is S from the handbook |
| `cccs.edu` | Served curl. robots.txt has `User-agent: ClaudeBot` / `Disallow: /` and no rule for other agents. Flagged for the owner (section 5, question 5) |
| `kansasregents.org` / `.gov` | curl: HTTP 406, "blocked by Mod Security", for HTML and for the Policy Manual PDF. WebFetch: served the workforce page, the policy manual page and the PDF (5.5 MB). The PDF text was extracted from the file WebFetch saved. robots.txt carries the same content signals as Colorado's SOS. Page titles and dates for KBOR-WD and KBOR-PM-PAGE come from WebFetch's summary of the page, not from raw HTML |
| `statutes.capitol.texas.gov` | **BLOCKED.** Every URL returns the same Angular shell, robots.txt included, to curl; WebFetch reported "no statute text". TEC 130A.101, 130.0012, 61.05151 and chapter 133 are S or UNVERIFIED |
| `texas-sos.appianportalsgov.com` (TAC) | **BLOCKED.** A JavaScript app; curl got a 3-word page. TAC rule content is S from the THECB guidelines |
| `www.highered.texas.gov` | Served curl. robots.txt returns 404 (no robots file). The guessed GIPWE URL returned 404, and the guidelines were found from the New Program Development page |
| Minnesota | No CTE-specific state college funding instrument found. Minnesota State's internal allocation framework not located. A 2025 special session law fetched for appropriation riders was the wrong chapter (health) and was not used. Board Policy 3.32 (faculty qualifications) not read |
| Wisconsin | TCS 17 text and the 2025-26 Outcomes-Based Funding report not opened. Of the ESM, only chapters 2 and 3 and passages found by keyword search were read |
| Kansas | K.S.A. 74-32,407, -408, -410 headings only. KBOR's Excel in CTE page and TEA program alignment pages not opened. Whether any two-year college has baccalaureate authority not checked |
| Current Perkins plans | Only Wisconsin's (April 2026 revision). The others are 2020-cycle plans from ED's file store, as in 02 section 2.2 [NOTE-02] |
| ECS's eight postsecondary states | Four verified here (CO, KS, MN, WI); Hawaii, Louisiana, Montana and West Virginia not checked |
| Statute currency | Wisconsin and Minnesota pages state their edition. Kansas pages do not (UNVERIFIED). Colorado and Texas could not be read |
| Platform overlap | None of these states is in an OregonAI corpus; not looked up |

---

## Sources

| Key | Source | Tag |
|---|---|---|
| NOTE-02 | `docs/research/02-source-availability.md` (this repo) | F |
| NOTE-03 | `docs/research/03-domain-taxonomy.md` (this repo): inclusion test 3.2, types 3.3, tags 4, edges 5, fields 6 | F |
| NOTE-04 | `docs/research/04-oregon-inventory.md` (this repo) | F |
| WI-STAT38 | Wis. Stat. ch. 38, Technical College System, "Updated 2023-24 Wis. Stats.", published 11-4-26: https://docs.legis.wisconsin.gov/statutes/statutes/38.pdf (requested as `/document/statutes/38.pdf`); table of contents https://docs.legis.wisconsin.gov/statutes/statutes/38 | F |
| WI-TCS-INDEX | Wis. Admin. Code, Technical College System Board (TCS), chapter list: https://docs.legis.wisconsin.gov/code/admin_code/tcs | F |
| WI-TCS3 | Wis. Admin. Code ch. TCS 3: https://docs.legis.wisconsin.gov/code/admin_code/tcs/3.pdf | F |
| WTCS-BP-PAGE | WTCS, Board Policies: https://www.wtcsystem.edu/about/wtcs-board/board-policies/ | F |
| WTCS-BPM | WTCS Board Policy Manual, "Current as of November 2026": https://www.wtcsystem.edu/assets/WTCS-Board-Policy-Manual.pdf | F |
| WTCS-ESM-PAGE | myWTCS, Educational Services Manual: https://mywtcs.wtcsystem.edu/educational-services/instructional-resources/educational-services-manual/ | F |
| WTCS-ESM | 2026 WTCS Educational Services Manual: https://mywtcs.wtcsystem.edu/wp-content/uploads/2026/08/WTCS-ESM-Complete-2026-0925.pdf | F |
| WTCS-PLAN-PAGE | WTCS, Perkins State Plan: https://www.wtcsystem.edu/impact/priorities/perkins-state-plan/ | F |
| WI-PLAN26 | Wisconsin Perkins V State Plan, April 2026 revision: https://www.wtcsystem.edu/assets/Perkins-V-State-of-Wisconsin-Plan-April-2026.pdf | F |
| WTCS-OBF | WTCS, Outcomes-Based Funding: https://www.wtcsystem.edu/impact/priorities/outcomes-based-funding/ | F |
| MN-136F | Minn. Stat. ch. 136F, 2026 Minnesota Statutes: https://www.revisor.mn.gov/statutes/cite/136F/full | F |
| MN-BP336 | Minnesota State Board Policy 3.36, Academic Programs: https://www.minnstate.edu/board/policy/336.html | F |
| MN-SP3361 | Minnesota State System Procedure 3.36.1, Academic Programs: https://www.minnstate.edu/board/procedure/336p1.html | F |
| MN-BP59 | Minnesota State Board Policy 5.9: https://www.minnstate.edu/board/policy/509.html | F |
| MN-OG | Minnesota Perkins V Operational Guide, index: https://www.minnstate.edu/system/cte/operational-guide/index.html | F |
| MN-OG1 | Operational Guide, Section 1: https://www.minnstate.edu/system/cte/operational-guide/section-1-administration.html | F |
| MN-OG5 | Operational Guide, Section 5: https://www.minnstate.edu/system/cte/operational-guide/section-5-high-quality-cte-programming.html | F |
| MN-OG8 | Operational Guide, Section 8: https://www.minnstate.edu/system/cte/operational-guide/section-8-distribution-of-perkins-and-financial-requirements.html | F |
| MN-PLAN20 | Minnesota PYs 2020-2023 WIOA combined plan with Perkins section: https://s3.amazonaws.com/PCRN/docs/stateplan/MN_2020_State_Plan.pdf | F |
| CO-BP930 | SBCCOE BP 9-30: https://cccs.edu/about/governance/policies-procedures/bp-9-30-approval-of-academic-programs/ | F |
| CO-BP973 | SBCCOE BP 9-73: https://cccs.edu/about/governance/policies-procedures/bp-9-73-monitoring-of-federal-and-state-cte-programs/ | F |
| CO-SP930A | CCCS SP 9-30a: https://cccs.edu/about/governance/policies-procedures/sp-9-30a-associate-degrees/ | F |
| CO-SP930B | CCCS SP 9-30b: https://cccs.edu/about/governance/policies-procedures/sp-9-30b-bachelor-degrees/ | F |
| CO-POLPROC | CCCS, Policies & Procedures index: https://cccs.edu/about/governance/policies-procedures/ | F |
| CO-HB27 | Colorado CTE Administrators' Handbook 2026-27: https://cteincolorado.org/wp-content/uploads/2026/07/Administrators-Handbook-2026_27.pdf (landing page https://cteincolorado.org/about-us/administrators-handbook/) | F |
| CO-PSPA | Colorado CTE, Postsecondary Program Approval: https://cteincolorado.org/program-approval/postsecondary/ | F |
| CO-PLAN20 | Colorado Perkins V State Plan (2020): https://s3.amazonaws.com/PCRN/docs/stateplan/CO_2020_State_Plan.pdf | F |
| CO-CRS | Colorado Revised Statutes page: https://leg.colorado.gov/laws/colorado-revised-statutes (F), LexisNexis target http://www.lexisnexis.com/hottopics/colorado/sendSearch.asp?source=4900&tocdisplay=on | BLOCKED |
| CO-CCR | Code of Colorado Regulations home: https://www.sos.state.co.us/CCR/Welcome.do (F); 8 CCR 1504-2 not fetched | S |
| KS-71ART18 | K.S.A. ch. 71 index (art. 18): https://www.ksrevisor.gov/statutes/ksa_ch71.html | F |
| KS-71-1802 | K.S.A. 71-1802: https://www.ksrevisor.gov/statutes/chapters/ch71/071_018_0002.html | F |
| KS-71-1803 | K.S.A. 71-1803: https://www.ksrevisor.gov/statutes/chapters/ch71/071_018_0003.html | F |
| KS-71-1810 | K.S.A. 71-1810: https://www.ksrevisor.gov/statutes/chapters/ch71/071_018_0010.html | F |
| KS-CH74 | K.S.A. ch. 74 index: https://www.ksrevisor.gov/statutes/ksa_ch74.html | F |
| KS-74-32402 | K.S.A. 74-32,402: https://www.ksrevisor.gov/statutes/chapters/ch74/074_032_0402.html | F |
| KS-74-32405 | K.S.A. 74-32,405: https://www.ksrevisor.gov/statutes/chapters/ch74/074_032_0405.html | F |
| KS-CH72 | K.S.A. ch. 72 index (art. 38): https://www.ksrevisor.gov/statutes/ksa_ch72.html | F |
| KS-72-3810 | K.S.A. 72-3810: https://www.ksrevisor.gov/statutes/chapters/ch72/072_038_0010.html | F |
| KBOR-WD | KBOR, Workforce Development: https://www.kansasregents.gov/workforce_development | curl 406; F (WebFetch) |
| KBOR-PM-PAGE | KBOR, Board Policy Manual page: https://www.kansasregents.gov/about/policies-by-laws-missions/board_policy_manual_2 | F (WebFetch) |
| KBOR-PM | Kansas Board of Regents Policy Manual (Rev. 6/18/2026): https://www.kansasregents.gov/resources/PDF/About/Policies_ByLaws_Missions/06182026_Policy_Manual.pdf | curl 406; F (WebFetch) |
| KS-PLAN20 | Kansas State Plan for Career Technical Education (2020-2023): https://s3.amazonaws.com/PCRN/docs/stateplan/KS_2020_State_Plan.pdf | F |
| TX-PLAN20 | Texas Perkins V State Plan (2020): https://s3.amazonaws.com/PCRN/docs/stateplan/TX_2020_State_Plan.pdf | F |
| TX-CTEG | THECB, Career and Technical Education Guidelines (April 2025): https://reportcenter.highered.texas.gov/agency-publication/guidelines-manuals/career-and-technical-education-guidelines/ | F |
| TX-NPD | THECB, New Program Development: https://www.highered.texas.gov/new-program-development/ | F |
| TX-NEWPROG | THECB, New Associate Degree & Certificate Program Requests: https://www.highered.texas.gov/workforce-education-overview/new-associate-degree-and-certificate-program-requests/ | F |
| TX-FORMULA | THECB, Formula Funding: https://www.highered.texas.gov/community-college-finance/formula-funding/ (requested as `/finance-model/`) | F |
| TX-HDF | THECB, High-Demand Fields: https://www.highered.texas.gov/community-college-finance/high-demand-fields/ | F |
| TX-PERKINS | THECB, Carl D. Perkins Career & Technical Education: https://www.highered.texas.gov/workforce-education-overview/carl-d-perkins-grant/carl-d-perkins-career-and-technical-education/ | F |
| TX-STAT | Texas Constitution and Statutes, e.g. https://statutes.capitol.texas.gov/Docs/ED/htm/ED.130A.htm, https://statutes.capitol.texas.gov/Docs/ED/htm/ED.130.htm | BLOCKED |
| TX-TAC | Texas SOS Rules & Meetings (TAC viewer), e.g. https://texas-sos.appianportalsgov.com/rules-and-meetings?recordId=211020&queryAsDate=02%2F20%2F2025&interface=VIEW_TAC_SUMMARY&$locale=en_US | BLOCKED |
