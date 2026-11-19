# 03 — Domain taxonomy: state career and technical education (CTE)

Research date: 2026-11-19. Ticket: OregonAI/states-career-technical-education#3. Question: what the CTE domain consists of, how existing bodies carve it, what the inclusion test and instrument types should be, which tags to use, how to settle the contested edges with the sibling corpora (OregonAI/.github#6, #7, #8), which fields every record needs, and a draft of analyst questions.

This note replaces the unresearched CTE sketch in `states-government-it/docs/research/03-domain-taxonomy.md` section 6 [SIBLING-03]. Section 10 below says what changed.

Citations use the keys in [Sources](#sources). Evidence tags follow the sibling project: **F** fetched and read in this pass; **S** seen only in a snippet or a summary, not in the owner's own text; **UNVERIFIED** not confirmed; **BLOCKED** the site refused the fetch. Every source in the Sources table carries its tag; a claim with no tag next to it takes the tag of the source it cites. Oregon instruments appear only as worked examples for the edge decisions; the Oregon inventory is ticket #4. They were read through the OregonAI Executive & Regulatory Frameworks mirror, which is non-authoritative, so each one is cited by its official URL.

## 1. Headline findings

1. **Perkins V supplies the anchor for the inclusion test.** It defines CTE as "organized educational activities" offering a sequence of courses that "provides technical skill proficiency or a recognized postsecondary credential, which may include an industry-recognized credential, a certificate, or an associate degree", with career exploration allowed "as early as the middle grades" (§3(5)). For postsecondary formula funds the credential test excludes the baccalaureate (§3(20)(B)). Each state has one "eligible agency", "the sole State agency responsible for the administration of career and technical education" (§3(18)). That agency files one 4-year plan covering secondary, postsecondary and adult CTE (§122(a)(1), §122(d)(8)(A)) [PERKINS-COMP].
2. **The state plan has a fixed federal template, and much of the comparable content sits in it.** ED's State Plan Guide (OMB 1830-0029; OIRA approved 11/17/2025; expires 01/31/2028; 54 respondents) has five parts: cover page, narrative descriptions, assurances, budget, and state determined performance levels [PSPG-ICR][PSPG-2025]. The narrative must attach the local application template and the comprehensive local needs assessment (CLNA) template, and must define "size, scope, and quality" [PSPG-2025]. Every state's plan therefore answers the same prompts in the same order.
3. **Three independent carvings arrive at the same ten or so subjects.** Perkins §122(d) plan contents and the Advance CTE/ACTE annual policy categories [ACTE-YIR24][ACTE-YIR25] both name funding, program approval and programs of study, work-based learning, credentials, dual credit and articulation, accountability, teachers, access for special populations, career advising and governance. The nine data points of the ECS secondary CTE comparison all fall within that set [ECS-SCTE23]. Those subjects become the tag list (section 4).
4. **Much of the domain is sub-statutory, and several of its instruments are issued by bodies that are not the CTE agency.** Oregon delegates CTE course and program standards to "CTE Approval Procedures" and a "Policy and Process Book" that the rule incorporates [OR-589-006-0300]. CTE teaching licences come from a licensing board, Oregon's Teacher Standards and Practices Commission [ECS-SCTE23][OR-584-230-S]. In 2024, 44 states had public lists of industry-recognized credentials and 23 named the state workforce agency as their most common partner in approving them [SOCTE-25]. The obligated-party leg of the test therefore has to name the CTE function, not one agency. That matches the roadmap's "scope by function, not by agency" (OregonAI/.github#4).
5. **Most contested edges can be settled one section at a time, and real instruments sit on both sides of each line.** Washington has a CTE-only dual credit statute (RCW 28B.50.531) next to a general dual credit program that "may include both academic and career and technical education" (RCW 28A.600.287) [WA-28B.50.531][WA-28A.600.287]. Oregon has a CTE program approval rule (OAR 589-006-0300) next to a general program approval rule (OAR 589-006-0100) [OR-589-006-0300][OR-589-006-0100]. It also has college-side rules for apprenticeship related training (OAR 589-007-0110), while apprenticeship programs themselves are approved under the labor bureau's rules (OAR 839-011-0084) [OR-589-007-0110][OR-839-S]. One test sorts every pair: does the provision apply to CTE as such?
6. **Secondary CTE dominates the governing structure.** By my tally of ECS's entity column, the state CTE director sits in a K-12 agency or state board of education in 39 of 51 jurisdictions, in a postsecondary system in 8, in a workforce body in 2 and in a stand-alone CTE agency in 2 [ECS-SCTE23]. In 2025, 116 enacted state CTE policies affected secondary education, 88 postsecondary and 79 adult education or workforce development [ACTE-YIR25]. Programs of study are by definition sequences "at the secondary and postsecondary level" (§3(41)). A postsecondary-only corpus would leave out, in most states, the agency that houses the state CTE director.
7. **The federal frame moved in 2025-26, and the plan template stayed.** OCTAE's March 2026 memo says ED and DOL "co-administer Perkins V and WIOA Title II" under an interagency agreement of May 21, 2025, while "ED retains statutory oversight and control". It also reports that only nine states have a WIOA Combined State Plan that includes Perkins V [OCTAE-PM26-3]. In March 2025 ED withdrew the January 2025 numerator and denominator specifications and reinstated the prior guide [PSPG-2025][PSPG-SS]. In February 2026 it relaxed when a plan change needs the full amendment procedure [OCTAE-PM26-2]. Plans therefore change year to year, and versioning matters.
8. **No cross-state comparison of postsecondary CTE law was found.** ECS's comparison is secondary only [ECS-SCTE23]. The September 2026 IES national evaluation "does not examine CTE offered by postsecondary institutions or other adult-serving education providers" [NECTEP-26]. Advance CTE/ACTE track postsecondary policy as policy actions enacted each year; they do not code the law in force [ACTE-YIR25]. A state-by-state comparison of postsecondary CTE program approval and funding would be new work. The absence comes from a limited search in this pass and is **UNVERIFIED**.

## 2. How existing bodies carve the domain

### 2.1 Perkins V's own structure

Text: the House Legislative Counsel compilation "As Amended Through P.L. 116-6", which incorporates Pub. L. 115-224 effective July 1, 2019 [PERKINS-COMP]; amending text cross-checked in the OregonAI federal-reference copy of Pub. L. 115-224 [PERKINS-PL]. Whether any later law amended the Act was not checked (**UNVERIFIED**).

| Part | Sections (20 U.S.C.) | What it governs | Use for this corpus |
|---|---|---|---|
| Definitions | §3 (2302) | CTE (5), career guidance and academic counseling (7), career pathways (8, borrowed from WIOA), credit transfer agreement (11), CTE concentrator (12), dual or concurrent enrollment (15, borrowed from ESEA §8101), eligible agency (18), eligible institution (20), eligible recipient (21), non-traditional fields (33), program of study (41), recognized postsecondary credential (43, borrowed from WIOA), special populations (48), work-based learning (55) | Inclusion test and tag definitions |
| Title I Part A: allotment and allocation | §§111-117 (2321-2327) | State allotment; within-state split: at least 85% to local formula, up to 10% state leadership (with set-asides for State institutions, non-traditional fields and recruitment of special populations), and for administration up to 5% or $250,000, whichever is greater, with a dollar-for-dollar match; reserve of up to 15% of the 85% (§112); accountability: core indicators and state determined levels of performance (§113) | `funding`, `accountability`, `special-populations` |
| Title I Part B: state provisions | §§121-124 (2341-2344) | Eligible agency duties and delegation (§121); state plan (§122); improvement plans (§123); state leadership: 4 required and 25 permissible uses (§124) | `governance`; the `perkins_plan` instrument type; most tags |
| Title I Part C: local provisions | §§131-135 (2351-2355) | Secondary formula, 30% population and 70% poverty (§131); postsecondary formula by Pell Grant and BIA assistance recipients, $50,000 minimum (§132); special rules (§133); local application and comprehensive local needs assessment updated at least every 2 years (§134); local uses of funds and "size, scope, and quality" (§135) | `funding`, `program-approval` |
| Title II: general provisions | §§211-224 (2391-2414) | Supplement not supplant and state maintenance of effort (§211); "may issue regulations ... only to the extent necessary" (§218); joint funding with WIOA Title I and Wagner-Peyser (§221); state administrative cost maintenance (§223) | Few federal rules exist, so state instruments carry the detail |

Two textual points matter for the edges (my searches of the compilation text, F):

- "integrated education and training" does not appear in the Act (0 occurrences). The Act does cover "postsecondary and adult" CTE (§122(d)(8)(A), §122(e)(1)) and permits state support for "career and technical education programs for adults and out-of-school youth concurrent with their completion of their secondary school education" (§124(b)(10)).
- "apprentice" appears once, as "pre-apprenticeship programs" in a list of national-activity research topics (§114). Perkins V struck "apprenticeship" from the definition of postsecondary educational institution and put "other skilled training" in its place [PERKINS-PL §7(18)].

### 2.2 The state plan template

| Guide part | Items (statutory source) | Source |
|---|---|---|
| I Cover page | State; eligible agency (state board); its authorized representative; any state agency delegated responsibilities; the state CTE director; plan type (4-year plan, or annual revision of narrative or of performance levels); whether part of a WIOA Combined State Plan; date sent to the Governor and whether the Governor co-signed | [PSPG-2025] |
| II.A Plan development and consultation | Stakeholder consultation (§122(c)); consultation with the agencies for postsecondary, secondary and adult education on fund reservations, with objections filed with the plan (§122(e)); public comment (§122(d)(14)) | [PSPG-2025] |
| II.B Program administration and implementation | State's vision: workforce activities and alignment, strategic vision, joint planning with WIOA, use of state leadership funds (§122(d)(1)-(3), (7)). Implementing programs and programs of study: state programs of study, approval of local programs of study, labor-market alignment, dual or concurrent enrollment, local application template, CLNA template, definition of size, scope and quality (§122(d)(4), (12); §134). Special populations (§122(d)(9)). Preparing teachers and faculty (§122(d)(6)) | [PSPG-2025] |
| II.C Fiscal responsibility | Criteria for approving eligible recipients (§122(d)(5)); split among secondary, postsecondary and adult, and among consortia (§122(d)(8)); data adjustments and formula waivers (§131, §132(b)) | [PSPG-2025] |
| II.D Accountability for results | Secondary program quality indicator(s) (§113(b)(2)(A)(iv)); levels of performance, baseline, written response to comments; disparities and gaps (§122(d)(10)-(11)) | [PSPG-2025] |
| III Assurances, certifications | Statutory assurances (§122(d)(13)); EDGAR certifications under 34 CFR 76.104, including that "All provisions of the plan are consistent with State law"; SF-424B, lobbying and GEPA 427 forms | [PSPG-2025] |
| IV Budget | 14 lines: allocation, administration, leadership, State institutions, non-traditional, recruitment, local formula, reserve (secondary and postsecondary), secondary and postsecondary formula amounts, state match | [PSPG-2025] |
| V State determined performance levels | Form by core indicator, baseline and plan year | [PSPG-2025] |

Process facts that shape the record model: plans run 4 years, with annual revisions allowed and a review after year 2 (§122(a)(1)-(2)); at least 30 days of public comment (§122(a)(4)); the Governor has 30 days to sign (§122(e)(3)); ED approves within 120 days (§122(f)) [PERKINS-COMP]. Awards issue July 1 and October 1, and FY 2026 funds run from July 1, 2026 to September 30, 2027 [PSPG-2025][OCTAE-PM26-2]. ED's estimate for 2025-2027 has 10, 10 and 5 of the 54 respondents filing new 4-year plans in successive years, so plan cycles are staggered across states [PSPG-ICR]. The supporting statement says that "With few exceptions, the State boards delegate to another State agency" the administration of the plan, "including the development and submission of the State plan" [PSPG-SS].

### 2.3 Trackers, comparisons and federal studies

| Body | Instrument | How it carves the domain | Unit and scope | Source |
|---|---|---|---|---|
| Advance CTE and ACTE | State Policies Impacting CTE: 2024 Year in Review (12th annual; 40 states, 152 policy actions) | Top 10 categories: Funding (63 policies); Industry Partnerships and Work-Based Learning (46); Access and Supports (37); Data, Reporting and/or Accountability (32); Industry-Recognized Credentials (27); Governance (22); Dual/Concurrent Enrollment, Articulation and Early College (22); Career/Academic Counseling (19); CTE Teacher Certification (13); Graduation Requirements (11). A single policy may carry several categories | Enacted policy actions in the calendar year, statewide impact, by any state-level actor (legislature, board of education, state education agency, higher education authority, governor's office); validated by state CTE directors | [ACTE-YIR24] |
| Advance CTE and ACTE | 2025 Year in Review (49 states, 172 policies; "13th annual collaboration" per the webinar deck) | Same categories; 2025 counts: Funding 67 (34 states), Industry Partnerships/WBL 67 (34), Data 63 (34), Access 54 (27), Credentials 47 (30), Dual/Concurrent 33 (25), Governance 32 (23), Counseling 23 (17), Teacher Certification/Development 18 (14), Graduation Requirements 14 (13), CTSOs 8 (8). A second axis, "Systems Affected": secondary 116, postsecondary 88, adult education and/or workforce development 79, middle school/junior high 16 | As above; "the 7th year that policies have been categorized by system" | [ACTE-YIR25][ACTE-YIR25-DECK] |
| Advance CTE and ACTE | Longitudinal State Policy Tracker tag list (2025 webinar deck) | 15 tags: Funding; Work-Based Learning; Access/Supports; Data, Reporting and/or Accountability; Industry-Recognized Credentials; Dual/Concurrent Enrollment and Articulation; Career/Academic Counseling; CTE Teacher Development; Graduation Requirements; CTE Standards; CTSOs; Governance; Credit for Prior Learning; STEM; Technical/Employability Assessments | Policies since 2013; filter by year, state, system level, tag. Tracker itself not opened (**UNVERIFIED** beyond the deck) | [ACTE-YIR25-DECK] |
| Education Commission of the States | 50-State Comparison: Secondary Career and Technical Education 2023 (March 2023; 50 states and DC) | Nine data points: entity housing the state CTE director; how funds reach districts (ECS totals: student-based 28, cost-based 11, hybrid 6, not identified 4, resource-based 2); policy for program establishment or approval (yes 45, no 6) and its criteria (closed set: course details, curriculum, equipment and facilities, stakeholder engagement, workforce data, postsecondary alignment, teacher certification/training, program evaluation, student development organizations, additional student experience, student outcomes, finance, student counseling/guidance); CTE teacher licensure requirements (work experience 48, education 45, teacher or CTE training 41, certification 26, assessments 17); CTE diploma or designation (yes 22, no 29); dual enrollment allowing CTE coursework (yes 43, not identified 6, no statewide program 2); Perkins secondary quality measures (WBL 26, credential 23, postsecondary credit 12); ESSA college and career readiness measure including CTE or WBL (yes 31, no 20) | One row per state; each answer cites a statute, rule, Perkins plan or ESSA plan; secondary only | [ECS-SCTE23] |
| Advance CTE | The State of CTE: Credentials of Value (2025) | Four briefs: identifying and approving credentials of value; revalidating approved credentials; incentivizing credentials; collecting data. 44 states had public credential lists in 2024, 34 with a formal approval process; value tests: employer recommendations (34 states), educator recommendations (27), occupational demand (24), wage data (23); in Kentucky the workforce board makes final approval | 2024 scan, 50-state survey, interviews | [SOCTE-25] |
| IES / NCEE | National Evaluation of CTE Under Perkins V (NCEE 2026-007, September 2026) | Three Perkins V priorities: expand access and participation (including special populations and middle grades); improve quality and alignment (CLNA, labor-market alignment, dual enrollment, WBL); use funding and accountability flexibilities (reserve fund, leadership funds, choice of quality indicator). 40 of 51 states created a reserve fund | 2022-23 program year; state director survey 51 of 52 jurisdictions; 651 of 835 districts; K-12 only | [NECTEP-26] |
| ED OCTAE (linked from the PCRN home page [PCRN]) | Program Memorandum 26-3, Aligning WIOA and Perkins V (March 26, 2026) | Combined planning elements: employer input; economic and labor market analysis; stakeholder engagement; needs assessments; recognized postsecondary credentials (with a proposed "credentials of value" checklist); WBL and registered apprenticeship; local and regional program alignment; shared data; braided funding; coordinated intake | Guidance to Governors, state CTE directors and workforce boards | [OCTAE-PM26-3] |
| ED OCTAE | Consolidated Annual Report (OMB 1830-0569, exp. 01/31/2028) | Cover page; narrative performance report; financial status reports; performance data, disaggregated by the 16 legacy career clusters, with a note that ED "intends to update" to the modernized framework | Annual state data report | [CAR-28] |
| Advance CTE | National Career Clusters Framework (created 2002, modernized 2024) | 14 Clusters and 72 Sub-Clusters "as the primary organizing structures for CTE programs" | National framework, not a state instrument | [ACTE-CC] |
| U.S. Congress | WIOA §103 combined state plan | Perkins CTE is the first optional program a state may add to a WIOA combined plan | Statute | [WIOA-PL] |

### 2.4 Crosswalk of the carvings to the proposed tags

| Proposed tag | Perkins V | ED plan guide | Advance CTE/ACTE | ECS 2023 |
|---|---|---|---|---|
| `governance` | §3(18), §121 | Cover page; II.A | Governance | Director entity; approving body |
| `funding` | §§111-112, 131-133, 211, 223 | II.C; IV budget | Funding | Funding model |
| `program-approval` | §122(d)(4)(B), (d)(5); §124(b)(2); §§134-135 | II.B (local application, CLNA, size/scope/quality); II.C | CTE Standards | Approval policy and criteria |
| `programs-of-study` | §3(41), §3(6); §122(d)(4)(A); §124(b)(1), (17), (19) | II.B | CTSOs | (criteria: student development organizations) |
| `work-based-learning` | §3(55); §122(d)(4)(C)(vi); §124(b)(4)(C), (18); §134(b)(6) | II.B; II.D | Industry Partnerships/WBL | Quality measure (WBL) |
| `credentials` | §3(43); §113(b)(2); §124(b)(8) | II.D | Industry-Recognized Credentials; Graduation Requirements; Technical/Employability Assessments | CTE diploma; quality measure (credential) |
| `credit-transfer` | §3(4), §3(11), §3(15); §124(b)(3); §134(b)(7) | II.B (dual or concurrent enrollment) | Dual/Concurrent Enrollment and Articulation; Credit for Prior Learning | Dual enrollment allowing CTE; quality measure (credit) |
| `accountability` | §113, §123; §124(b)(22) | II.D; V | Data, Reporting and/or Accountability | Quality measures; CCR measure |
| `educators` | §3(40); §122(d)(6); §124(a)(1)(C), (b)(5); §134(b)(8) | II.B (teachers and faculty) | CTE Teacher Certification/Development | Licensure requirements |
| `special-populations` | §3(33), §3(48); §112(a)(2); §122(d)(9); §124(a)(1)(A)-(B) | II.B; IV lines 4-6 | Access and Supports | — |
| `career-advising` | §3(7); §3(5)(D); §124(b)(14); §135(b)(1) | II.B | Career/Academic Counseling | (criteria: student counseling/guidance) |

Not carried as tags: STEM (an academic subject area, out unless delivered as a CTE program) and the Advance CTE "Funding" sub-type for student scholarships (see edge 5.8).

## 3. Proposed boundary, inclusion test and instrument types

### 3.1 Scope statement (draft)

Instruments that govern how a state organizes, funds, approves, staffs and holds accountable career and technical education at the secondary, postsecondary and adult levels, including the state's Perkins V plan.

### 3.2 Inclusion test (draft)

An instrument, or a section of one, is in scope when both legs hold:

1. **Obligated party.** A state-level body acting for CTE: the Perkins eligible agency or an agency it delegates to (§3(18), §121(b)); the state education agency, a postsecondary system office or board, or a stand-alone CTE board; or a licensing board when it issues CTE licences. The leg also covers a CTE provider (district, area CTE school or center, community or technical college) when a state-level instrument obliges it.
2. **Subject.** Career and technical education as Perkins §3(5) defines it, or the governance, funding, approval, accountability, staffing or student access of it. A provision that applies to all programs or all students, CTE among them, is not CTE-specific and goes to its default corpus. A provision qualifies when it names CTE, a CTE program type (for example "occupational preparatory course", "career and technical education program", "skill center"), or Perkins.

Leg 2 is the one-document-one-corpus tie-breaker the roadmap needs. It does the job of the sibling's subject leg ("IT, data or AI as a government function"): the subject must be the domain itself, not something that touches it.

Also required, as in the sibling: a state-level instrument (local district and college board policies out), in force (no pending bills).

### 3.3 Instrument types

| Type | What it holds | Evidence it carries comparable content | Recommendation |
|---|---|---|---|
| `statute` | CTE statutes and CTE sections of education codes: governance, CTE funding, CTE dual credit, program approval mandates | ECS answers cite statutes for funding, approval and dual enrollment, e.g. Colo. Rev. Stat. §§23-8-102, 23-8-103; Wash. Rev. Code §28A.700.010 [ECS-SCTE23]; ORS 341.655 [OR-341.655] | In |
| `rule` | Administrative rules of the CTE agency, the postsecondary system and licensing boards | ECS cites rules for approval and licensure, e.g. Ala. Admin. Code 290-6-1-.01, Or. Admin. R. 584-230-0020 [ECS-SCTE23]; OAR 589-006-0300 [OR-589-006-0300] | In |
| `board_policy` | Policies of state-level boards (state board of education, CTE board, community college system board) that are not codified as rules | Advance CTE counts board of education actions as state policy [ACTE-YIR24]; ECS names state boards as approving bodies in many states [ECS-SCTE23]. Which boards publish binding policies outside rules: **UNVERIFIED** | In, state-level boards only; aligns with corpus 3's open decision on institution boards |
| `perkins_plan` | The 4-year Perkins V plan and its annual revisions, with attached local application and CLNA templates; for combined-plan states, the Perkins sections of the WIOA Combined State Plan | §122; guide contents [PERKINS-COMP][PSPG-2025]; nine states file combined plans [OCTAE-PM26-3] | In, as the core document of each state |
| `procedures` | Program approval procedures, policy and process books, CLNA guides, local application requirements, WBL manuals issued by the CTE agency | Incorporated by rule: "The Office will use the appropriate Career and Technical Education Approval Procedures" and "the Oregon Community College Policy and Process Book" [OR-589-006-0300]; local application "in accordance with requirements established by the eligible agency" (§134(a)) | In when a statute, rule or the Perkins plan makes it operative; otherwise left out with a reason. Binding status as a field (section 6) |
| `credential_list` | State-approved lists of industry-recognized credentials or credentials of value | 44 states had public lists in 2024, 34 with formal approval [SOCTE-25] | In; owner decision on format (often a spreadsheet or web table, **UNVERIFIED**) and on watch-only treatment |
| `executive_order` | Governor's orders that move CTE authority or create CTE bodies | Advance CTE's Governance category includes "transfers of authority" [ACTE-YIR24]. No CTE executive order was read in this pass (**UNVERIFIED**) | Allow the type; seed only when found |
| `agreement` | Interagency agreements that delegate Perkins administration | §121(b) delegation; cover page item for the delegated agency [PSPG-2025]; "With few exceptions" states delegate [PSPG-SS]. Whether these are published: **UNVERIFIED** | Allow the type; stub when not public |

A funding formula is not a separate type. ECS's funding answers point to statutes [ECS-SCTE23], and the Perkins split sits in the plan's budget form [PSPG-2025]. Formulas are tagged `funding` within statutes, rules and plans.

### 3.4 Clearly in and clearly out

| Clearly in | Why |
|---|---|
| Perkins V state plans and annual revisions | Required of every state; single template (2.2) |
| CTE governance: designation of the eligible agency, CTE boards, delegation, state CTE director's office, area CTE school and center structures | §3(18), §121; ECS director entity; Advance CTE Governance |
| State CTE funding (secondary weights, cost reimbursement, CTE grants and equipment funds, postsecondary CTE reimbursement) and the within-state Perkins distribution | ECS funding model; Advance CTE Funding; §§112, 131-133 |
| CTE program, course and program-of-study approval and standards, at both levels | ECS approval; §122(d)(4)(B), §124(b)(2); OAR 589-006-0300 |
| Work-based learning in CTE, CTE credentials and credential lists, CTE-specific dual and articulated credit, CTE accountability, CTE licences, special populations in CTE, career advising tied to CTE | Sections 2.4 and 4 |

| Clearly out | Default home | How the line is drawn |
|---|---|---|
| Adult basic education, high school equivalency, AEFLA-funded IET and IELCE | Corpus 2 (OregonAI/.github#6) | IET is an adult-education "service approach" (WIOA §203(11)) [WIOA-PL]; absent from Perkins (2.1) |
| General dual credit, general articulation and transfer, general credit for prior learning | Corpus 4 (#8) | Leg 2: not CTE-specific (RCW 28A.600.287 example) |
| General program approval, institutional governance, general funding formulas, community college baccalaureate authority | Corpus 3 (#7) | Leg 2; roadmap defaults |
| State student financial aid, including CTE-targeted scholarships to students | Corpus 5 (#9) | See edge 5.8 |
| Private career school licensing | Corpus 6 (#10) | Obligated party is a private school |
| Apprenticeship registration, standards and apprenticeship councils; WIOA Title I (eligible training provider lists, individual training accounts, workforce board policy); Wagner-Peyser | Not built (roadmap) | Labor law; see edge 5.4 |
| General K-12 graduation requirements, academic standards, general teacher licensure, STEM education | No corpus | Leg 2; CTE-specific sections stay in (edges 5.1, 5.6) |
| Federal instruments (Perkins V, EDGAR, WIOA) | Reference layer (federal-reference corpus) | Not state law |
| Local district and college board policies; bills not enacted | — | State-level, in force only |

## 4. Tag vocabulary (11 tags)

| Tag | Covers | Evidence |
|---|---|---|
| `governance` | Eligible agency designation, CTE boards and councils, delegation between agencies, state CTE director, area CTE schools, centers and districts | §3(18), §121 [PERKINS-COMP]; ECS director entity [ECS-SCTE23]; Advance CTE Governance (22 policies in 2024, 32 in 2025) [ACTE-YIR24][ACTE-YIR25] |
| `funding` | State CTE funding models and amounts; within-state Perkins distribution, reserve, waivers; maintenance of effort and match | §§111-112, 131-133, 211, 223; guide budget [PSPG-2025]; ECS funding model; Advance CTE Funding (first in both years) |
| `program-approval` | Approval of CTE courses, programs and programs of study; approval criteria and program standards; size, scope and quality; local applications and CLNA | §122(d)(4)(B), (d)(5); §124(b)(2); §§134-135; ECS approval (45 of 51 have policy); OAR 589-006-0300 |
| `programs-of-study` | Statewide programs of study and career pathways structure; career clusters as adopted by the state; CTSOs as part of instruction (§3(6): "an integral part of the instructional program"); middle grades CTE | §3(41); §122(d)(4)(A); §124(b)(1), (17), (19); Advance CTE CTSOs tag |
| `work-based-learning` | WBL definitions, requirements and incentives in CTE; pre-apprenticeship and youth apprenticeship delivered as CTE; school- and college-side apprenticeship related instruction | §3(55); §124(b)(18); Advance CTE Industry Partnerships/WBL; ECS (WBL is the most chosen quality measure, 26); OAR 589-007-0110 |
| `credentials` | Industry-recognized credentials, credential lists and value tests, CTE diploma endorsements and seals, technical skill assessments | §3(43); §113(b)(2)(A)(iv)(I)(aa); §124(b)(8); [SOCTE-25]; ECS CTE diploma (22 yes); Advance CTE Credentials, Graduation Requirements, Assessments |
| `credit-transfer` | CTE-specific dual or concurrent enrollment, articulated credit, statewide CTE articulation agreements, credit for technical assessments or credentials in CTE programs | Perkins' own term: "credit transfer agreement" includes "dual credit, articulated credit, and credit granted on the basis of performance on technical or academic assessments" (§3(11)); §124(b)(3); RCW 28B.50.531 |
| `accountability` | Core indicators, state determined performance levels, program quality indicators, improvement plans, CTE data systems and reporting, CTE in ESSA readiness measures | §113, §123; guide II.D, V; ECS quality and CCR measures; Advance CTE Data (32 in 2024, 63 in 2025) |
| `educators` | CTE teacher licences and alternative routes, postsecondary CTE faculty qualifications, CTE educator recruitment and professional development | §122(d)(6); §124(b)(5)(C) "assisting those with relevant industry experience in obtaining State teacher licensure"; ECS licensure; Advance CTE Teacher Certification/Development |
| `special-populations` | Equal access, special populations, non-traditional fields, CTE in State institutions (corrections, juvenile justice, institutions serving individuals with disabilities) | §3(33), §3(48); §112(a)(2)(A)-(C); §122(d)(9); Advance CTE Access and Supports |
| `career-advising` | Career guidance and academic counseling, career exploration, individual career and academic plans | §3(7); §3(5)(D); §124(b)(14); §135(b)(1); Advance CTE Career/Academic Counseling |

Folded in, so the list stays at 11: graduation requirements and assessments go in `credentials`; CTE standards go in `program-approval`; CTSOs go in `programs-of-study`; credit for prior learning, where CTE-specific, goes in `credit-transfer`. The owner may split any of these if analysts use them on their own.

Level (secondary, postsecondary, adult, middle grades) is a field, not a tag (section 6). Advance CTE treats it as a separate axis from topic [ACTE-YIR25].

## 5. Contested edges

### 5.1 Secondary versus postsecondary CTE

| Option | For | Against |
|---|---|---|
| A. Postsecondary only (CCWD's side) | Smaller corpus; matches the first user's office | The state CTE director sits in a K-12 agency or state board of education in 39 of 51 jurisdictions; 8 name a postsecondary system: Colorado, Hawaii, Kansas, Louisiana, Minnesota, Montana, West Virginia, Wisconsin (my tally of ECS's entity column) [ECS-SCTE23]. The plan cannot be split by level (§122(a)(1), (d)(8)) [PERKINS-COMP]. Programs of study span both levels (§3(41)) |
| B. Both levels, with a `level` field | Matches the Perkins unit (one plan, one eligible agency); Advance CTE counts both [ACTE-YIR25]; CCWD questions about program-of-study articulation and dual credit need the secondary side | More K-12 material: secondary funding weights, CTE graduation provisions, licences |
| C. Both, but secondary only through the Perkins plan | Keeps K-12 law small | Loses ECS's main data points (secondary funding, approval, licensure), which live in statutes and rules [ECS-SCTE23] |

**Recommendation: B.** Leg 2 of the test keeps K-12 material to CTE-specific sections, so general school finance, general graduation requirements and general licensure stay out. ECS's director entity is where the state CTE director sits, which may not be the Perkins eligible agency; the cover page of each plan settles that (section 6). The analyst's view is still pending (OregonAI/.github#5).

### 5.2 Dual credit (default home: corpus 4)

| Option | For | Against |
|---|---|---|
| A. All dual credit in corpus 4 | One home for dual enrollment law | CTE-only regimes vanish from the CTE corpus, including one of Perkins' three secondary quality measures (12 of 51 jurisdictions chose postsecondary credit) [ECS-SCTE23] and its credit transfer agreements (§3(11)) |
| B. CTE-specific dual and articulated credit in corpus 1; general dual credit in corpus 4 | The roadmap default; testable. RCW 28B.50.531 ("dual high school and college credit for secondary career and technical courses"; all colleges "shall accept the course") is CTE-only; RCW 28A.600.287 ("may include both academic and career and technical education") is general [WA-28B.50.531][WA-28A.600.287] | Analysts must query two corpora for a full dual credit picture |
| C. Any dual credit rule that mentions CTE in corpus 1 | Fuller CTE view | Breaks one-document-one-corpus: most general dual enrollment laws mention CTE in passing |

**Recommendation: B, with leg 2 as the test.** Perkins borrows its dual enrollment definition from ESEA §8101: a partnership program through which a secondary student can "enroll in one or more postsecondary courses and earn postsecondary credit" that transfers within the partnership [ESSA-PL]. That definition is not CTE-specific, so a general program that "may include" CTE stays in corpus 4. Articulated credit, credit for technical assessments and statewide CTE articulation agreements (§124(b)(3)) are CTE-specific by nature and come here. ECS cites both kinds under one question (Washington cites both sections), so ECS rows are leads to sort and cannot be imported as they stand [ECS-SCTE23].

### 5.3 CTE program approval versus academic program approval (default: CTE to 1, academic to 3)

| Option | For | Against |
|---|---|---|
| A. All program approval in corpus 3 | One place for approval law | Loses the CTE-specific criteria that ECS compares and Perkins requires (§122(d)(4)(B)) |
| B. Slice by section: CTE approval to 1, general approval to 3 | Oregon shows the line at section level. OAR 589-006-0100 governs approval of all community college programs (AAOT, AS, AAS, AGS, certificates, BAS, BSN). OAR 589-006-0300 holds the CTE-only standards: occupational preparatory and supplementary courses, employer advice, labor market need, special populations access [OR-589-006-0100][OR-589-006-0300] | A section that mixes both needs a rule |
| C. All community college program approval in corpus 1 | CCWD runs both | Puts transfer degrees in a CTE corpus |

**Recommendation: B.** Mixed sections go by their dominant subject, recorded in `why_relevant`. One complication to settle now: OAR 589-006-0300 approves Bachelor of Applied Science and BSN programs as CTE programs, while the roadmap sends community college baccalaureates to corpus 3. Keep 589-006-0300 whole in corpus 1, since a section is the smallest unit. The baccalaureate standards in OAR 589-006-0100(4) and (8)-(10) sit in the general approval section, which goes to corpus 3 anyway. Perkins supports the line: the baccalaureate does not count as a credential for postsecondary formula funds (§3(20)(B)).

### 5.4 Apprenticeship and WIOA Title I (out of the plan)

| Option | For | Against |
|---|---|---|
| A. Out entirely | Roadmap: "a labor/workforce domain, not postsecondary" | Loses rules colleges and schools must follow when they teach apprentices |
| B. Out, except education-side provisions: related instruction delivered by colleges or schools, academic credit for apprenticeship, pre-apprenticeship and youth apprenticeship run as CTE | Oregon draws this exact line. Apprenticeship programs and standards are approved under the labor bureau's rules (OAR 839-011-0084) [OR-839-S]. The college-side rule says related training courses "will meet the same instructional standards and procedures as for other occupational supplementary and/or occupational preparatory courses" and gives colleges "sole responsibility" for academic credit [OR-589-007-0110]. The statute has HECC adopt these rules "in cooperation with the State Apprenticeship and Training Council", including procedures for "credit for apprenticeship training toward community college associate degrees" [OR-660.162] | Needs care at each state's boundary |
| C. In as a sub-area | Apprenticeship is in WIOA's career pathway definition [WIOA-PL] and OCTAE's alignment memo [OCTAE-PM26-3] | Perkins itself barely mentions apprenticeship (2.1); a labor corpus would have to be built inside a CTE corpus |

**Recommendation: B.** WIOA Title I instruments stay out. For the nine combined-plan states [OCTAE-PM26-3], only the Perkins sections of the WIOA Combined State Plan come in (section 6, `combined_plan`). Advance CTE's Industry Partnerships/WBL category includes apprenticeship incentives, for example Louisiana HB 533, a WBL tax credit for employers that hire and train apprentices, interns and youth workers [ACTE-YIR25-DECK]. Tracker leads will therefore include labor and tax measures that this corpus leaves out.

### 5.5 Adult CTE and integrated education and training (corpus 2)

| Option | For | Against |
|---|---|---|
| A. Everything serving adults goes to corpus 2 | Simple | Perkins funds "postsecondary and adult" CTE (§122(d)(8)(A), §122(e)(1)), so this would move Perkins-funded programs out of the Perkins corpus |
| B. Sort by the program authority the instrument implements: AEFLA (WIOA Title II) IET and IELCE go to corpus 2; adult CTE under Perkins or state CTE authority (non-credit occupational courses, §124(b)(10) programs) goes to corpus 1 | Matches the definitions: IET is a service approach that "provides adult education and literacy activities concurrently and contextually with workforce preparation activities and workforce training" (WIOA §203(11)) [WIOA-PL], and Perkins never uses the term (2.1). Matches corpus 2's stated boundary (OregonAI/.github#6) | Co-funded models need a call per instrument |
| C. IET in both corpora | — | Breaks one-document-one-corpus |

**Recommendation: B.** A co-funded program (for example an IET whose occupational part is a state-approved CTE certificate) goes by the instrument's own authority citation. Washington's I-BEST model is a likely test case but was not read (**UNVERIFIED**).

### 5.6 CTE teacher licensure

| Option | For | Against |
|---|---|---|
| A. Out (teacher licensure is its own domain) | Licensing boards are not CTE agencies | ECS and Advance CTE both treat it as a core CTE comparison [ECS-SCTE23][ACTE-YIR25]; Perkins plans must address it (§122(d)(6)) |
| B. CTE licence provisions in, sliced from licensure rules; general licensure out; postsecondary CTE faculty qualifications in | ECS's response set (work experience, education, CTE training, certification, assessments) compares CTE licences only. Oregon's CTE licences have their own rules (OAR 584-230-0020 "Preliminary CTE Teaching License", issued by TSPC) [OR-584-230-S] | Leg 1 must include licensing boards |
| C. All licensure rules that apply to CTE teachers | Complete | Pulls in all general K-12 licensure |

**Recommendation: B.** No sibling corpus holds K-12 licensure, so there is no collision.

### 5.7 Career pathways and industry credentials

| Option | For | Against |
|---|---|---|
| A. Out (WIOA concepts) | Perkins borrows both definitions from WIOA (§3(8), §3(43)) | Credentials are a Perkins accountability measure (§113(b)(2)) and a top-five Advance CTE category in both years |
| B. In when issued under education or CTE authority, or when used for CTE approval, funding, accountability or graduation; workforce-board pathway policies and eligible training provider lists out | Credential lists are mostly education-led but built with workforce partners (23 states), and Kentucky's workforce board makes final approval [SOCTE-25]. No other planned corpus would hold them | A list issued by a workforce body but used in CTE funding needs a rule (B says in) |
| C. In entirely | — | Pulls in WIOA Title I material |

**Recommendation: B.** Unified cross-system credential lists come in, with the issuer recorded. Career pathway frameworks come in when adopted by the CTE agency or system. Local workforce board pathways are out (§122(d)(4)(C)(v) gives the boards a role, but their instruments are WIOA Title I). The National Career Clusters Framework is a national reference, not a state instrument [ACTE-CC].

### 5.8 Edges found in this research

| Edge | Evidence | Recommendation |
|---|---|---|
| Community college baccalaureates inside CTE approval rules | OAR 589-006-0300 approves BAS and BSN programs as CTE [OR-589-006-0300]; Perkins excludes the baccalaureate from the postsecondary credential test (§3(20)(B)) | As 5.3: CTE sections stay whole in 1; baccalaureate authority stays in 3 |
| CTE scholarships and grants to students | Advance CTE's Funding category includes "creating a scholarship or grant program" [ACTE-YIR24]; the 2025 deck lists Missouri SB 150, a Career-Tech Certificate Program and Fund [ACTE-YIR25-DECK] (statute text not read, **UNVERIFIED**) | Student award rules go to corpus 5 (#9); CTE program grants to schools and colleges stay in 1 |
| CTE weights inside general funding formulas | Some ECS funding answers may cite general school finance sections, not CTE-only ones. Washington's answer cites Wash. Rev. Code §28A.150.260 [ECS-SCTE23]; its text was not read (**UNVERIFIED**) | A separate CTE section comes in; a CTE weight inside a general formula section is recorded in `left_out:` with the reason, so the analyst sees where it lives |
| WIOA Combined State Plans | 9 states [OCTAE-PM26-3]; WIOA §103 [WIOA-PL] | Ingest the Perkins sections only, as one `perkins_plan` document |

### 5.9 Summary

| Edge | Recommendation |
|---|---|
| Secondary vs postsecondary | Both, with a `level` field |
| Dual credit | CTE-only dual and articulated credit here; general dual credit in corpus 4 |
| CTE vs academic program approval | Slice by section; CTE approval here, general approval in corpus 3 |
| Apprenticeship and WIOA Title I | Out, except college- and school-side related instruction, credit and CTE-run pre-apprenticeship |
| Adult CTE and IET | By program authority: AEFLA IET to corpus 2; Perkins or state CTE adult programs here |
| CTE teacher licensure | CTE licence sections and postsecondary CTE faculty qualifications in; general licensure out |
| Career pathways and credentials | In when issued or used under CTE authority; workforce-board pathways and ETPLs out |

## 6. Cross-cutting record fields

| Field | Values | Why | Evidence |
|---|---|---|---|
| `level` | secondary / postsecondary / adult / middle-grades (one or more) | Gives CCWD the postsecondary view and parallels corpus 3's `sector` | §122(d)(8)(A); §3(5)(D); Advance CTE systems axis [ACTE-YIR25] |
| `issuing_body` and `issuer_role` | eligible agency / delegated agency / state education agency / postsecondary system / CTE board / licensing board / workforce body / legislature / governor | The eligible agency and the issuer differ in many states; credential lists and licences have non-CTE issuers | §3(18), §121(b); cover page items B and D [PSPG-2025]; [SOCTE-25] |
| `responsible_official` | Named office (for plans: the state CTE director) | The cover page asks for it; analysts ask "who runs CTE" | [PSPG-2025] |
| `effective_date` and, for plans, `plan_years` | Date; fiscal or program years covered | 4-year plans with annual revisions; staggered cycles | §122(a); [PSPG-ICR][OCTAE-PM26-2] |
| `plan_submission` (plans only) | 4-year plan / annual revision: narrative / annual revision: performance levels | ED's own classification of a submission | Cover page [PSPG-2025] |
| `combined_plan` (plans only) | yes / no | Nine states file inside WIOA plans; changes what the source document is | §122(b); [OCTAE-PM26-3] |
| `funding_source` | perkins / state / both / none | Supplement-not-supplant and maintenance of effort make the state share comparable; ECS funding models are state money | §211 [PERKINS-COMP]; [ECS-SCTE23] |
| `perkins_provisions` | List of 20 U.S.C. sections the text implements (e.g. 2342(d)(4)(B)) | Lets `authority_chain` walk into the federal-reference corpus | Plan items cite sections throughout [PSPG-2025] |
| `approval_authority` (approval instruments) | Body that approves programs | ECS compares it directly | [ECS-SCTE23] |
| `binding_status` | binding / incorporated by reference / guidance | Procedures manuals range from incorporated (OAR 589-006-0300) to advisory | [OR-589-006-0300] |
| `supersedes` | id | In force only; plans revise yearly | Sibling `_meta` rules |

Not recommended as a field: career cluster. ED's annual report still uses the 16 legacy clusters while Advance CTE's framework now has 14 [CAR-28][ACTE-CC], so values would not be stable.

## 7. Draft analyst questions

**DRAFT for the owner and the CCWD analyst to revise (ticket #5). This is not the final test set.** Each question says which text in the corpus would answer it. Where a state has no such text, the expected answer is a `none_reason`, as in the sibling's eval. Section and item references are to Perkins V and the ED plan guide [PERKINS-COMP][PSPG-2025].

| # | Question | Answered by text in |
|---|---|---|
| 1 | Which body is the Perkins eligible agency, which agency (if any) has it delegated postsecondary administration to, who is the state CTE director, and what powers does state law give the board? | Plan cover page (eligible agency, delegated agency, state director); statute creating or designating the board; delegation agreement if public |
| 2 | How does the state split Perkins local formula funds between secondary and postsecondary/adult recipients, and what reason does the plan give? | Plan narrative under §122(d)(8)(A) (guide II.C); budget lines 12-13 |
| 3 | Does the state reserve funds under §112(c), how much, for which level, and for which of the two permitted purposes? | Budget lines 8-10; plan narrative on the reserve |
| 4 | Has the state sought a waiver of the postsecondary formula under §132(b), and how is its alternative built? | Plan fiscal items (guide II.C) |
| 5 | How does the state define "size, scope, and quality" for local funding? | Plan item required by the guide (II.B) |
| 6 | Which body approves new postsecondary CTE certificates and associate of applied science programs, and what must a program show (employer advice, labor market need, access for special populations)? | State CTE program approval rule (e.g. OAR 589-006-0300) and the procedures it incorporates |
| 7 | Which body approves secondary CTE programs, and what criteria apply? | Secondary CTE approval statute or rule (ECS cites one per state) |
| 8 | Which statewide programs of study has the state developed, and how are locally developed programs of study approved? | Plan under §122(d)(4)(A)-(B); approval rules or procedures |
| 9 | Which secondary program quality indicator(s) did the state choose, and what levels has it set for the postsecondary indicators (placement, credential attainment, non-traditional concentration)? | Plan Accountability for Results (guide II.D); performance level form (V) |
| 10 | How does the state fund secondary CTE beyond Perkins (student-based weight, cost reimbursement, resource-based, hybrid), and at what rate? | State CTE funding statute or rule (CTE-specific sections) |
| 11 | Does the state fund postsecondary CTE separately from its general community college formula (CTE reimbursement, equipment or high-cost program grants)? | State CTE funding statutes and rules (e.g. ORS 341.655); `left_out:` records for CTE weights inside general formulas |
| 12 | Does the state keep an approved list of industry-recognized credentials or credentials of value? Who approves it, how often is it revalidated, and what is it used for (funding, accountability, graduation)? | Credential list and the statute, rule or board action that authorizes it |
| 13 | Which rules govern dual credit or articulated credit specific to CTE courses, and must other colleges accept that credit? | CTE dual credit statutes or rules (e.g. RCW 28B.50.531); statewide CTE articulation agreements |
| 14 | What must a person show for an entry-level CTE teaching licence (work hours, industry credential, degree, pedagogy training, tests), and is there a route without a bachelor's degree? | CTE licence rules (e.g. OAR 584-230) |
| 15 | What qualifications must postsecondary CTE faculty meet under state rule or system policy? | Community college rules or system board policy on CTE instructor qualifications |
| 16 | How does the state define work-based learning, and is WBL required for program approval or for funding? | WBL definitions and requirements in statute, rule, procedures or plan |
| 17 | How do community colleges deliver and credit apprenticeship related training, and can apprenticeship count toward an associate degree? | College-side apprenticeship rules (e.g. OAR 589-007-0110; ORS 660.162) |
| 18 | What must a local application and comprehensive local needs assessment contain beyond the federal minimum, and on what cycle? | Local application and CLNA templates attached to the plan (guide II.B); state rules |
| 19 | How does the state serve special populations and non-traditional fields, and how much does it set aside for State institutions such as corrections? | Plan narrative under §122(d)(9); budget lines 4-6 |
| 20 | Does the state require career exploration or individual career and academic plans, from what grade, and who must provide them? | Statute or rule on career advising; plan under §122(d)(4)(C)(i) |
| 21 | Does the state file Perkins in a WIOA Combined State Plan, and how does the plan align CTE programs with occupations the state workforce board identifies as in demand? | Plan cover page; narrative under §122(d)(1) and (3) |

Questions 2-5, 9, 18, 19 and 21 can be answered from the Perkins plan alone, so every state that has a plan in the corpus gets a text answer. Questions 6, 7, 10-17 and 20 depend on state law and procedures, where coverage will vary. That split is a useful early measure of how deep the seed lists go.

## 8. Draft `_meta/domain.yml` (illustrative only; the owner writes the file)

```yaml
scope: >
  Instruments that govern how a state organizes, funds, approves, staffs and holds
  accountable career and technical education at the secondary, postsecondary and adult
  levels, including the state's Perkins V plan.

inclusion_test:
  - The obligated party is a state-level body acting for CTE (the Perkins eligible agency
    or an agency it delegates to, the state education agency, a postsecondary system office
    or board, a CTE board, or a licensing board issuing CTE licences), or a CTE provider
    obliged by a state-level instrument.
  - The subject is career and technical education as Perkins V section 3(5) defines it, or
    its governance, funding, approval, accountability, staffing or student access. A
    provision that applies to all programs or all students goes to its default corpus.

instrument_types: [statute, rule, board_policy, perkins_plan, procedures, credential_list, executive_order, agreement]

tags:
  governance: Eligible agency, CTE boards, delegation, state CTE director, area CTE schools
  funding: State CTE funding and the within-state Perkins distribution
  program-approval: Approval and standards for CTE courses, programs and programs of study
  programs-of-study: Statewide programs of study, career pathways structure, CTSOs, middle grades
  work-based-learning: WBL in CTE, CTE-run pre-apprenticeship, college-side related instruction
  credentials: Industry-recognized credentials, credential lists, CTE diploma endorsements
  credit-transfer: CTE-specific dual, concurrent and articulated credit
  accountability: Performance indicators and levels, improvement plans, CTE data and reporting
  educators: CTE licences, postsecondary CTE faculty qualifications, CTE educator development
  special-populations: Access, special populations, non-traditional fields, State institutions
  career-advising: Career guidance, exploration and individual career plans

out_of_scope:
  - adult basic education, high school equivalency and AEFLA-funded IET (corpus 2)
  - general dual credit, transfer and credit for prior learning (corpus 4)
  - general program approval, institutional governance and finance, CC baccalaureates (corpus 3)
  - state student aid, including CTE scholarships to students (corpus 5)
  - private career school licensing (corpus 6)
  - apprenticeship registration and standards; WIOA Title I; Wagner-Peyser
  - general K-12 graduation requirements, academic standards and teacher licensure
  - local district and college board policies
  - federal requirements
  - bills not yet enacted
```

`level`, `combined_plan` and the other section 6 fields need toolkit support beyond `tags`. Whether `OregonAI/corpus-toolkit` already carries custom fields was not checked (**UNVERIFIED**).

## 9. Open decisions for the owner

1. Secondary CTE in scope (recommendation 5.1 B), pending the analyst's view.
2. `level` as a record field (recommended) or as tags.
3. Whether `procedures`, `credential_list` and `agreement` are instrument types, given uncertain binding status, formats and publication.
4. Section slicing across corpora that do not exist (K-12 finance, general licensure, graduation requirements): accept CTE-only slices and record the rest in `left_out:`?
5. OAR 589-006-0300 and community college baccalaureates (5.3): keep the CTE section whole in corpus 1?
6. Combined WIOA plans: one `perkins_plan` document made of the Perkins sections only?
7. CTE scholarships to students: corpus 5 (recommended) or here?
8. A `perkins` tag, or the `perkins_provisions` field plus the `perkins_plan` type (recommended)? The roadmap says Perkins lives in this corpus "as an instrument type and tags".
9. Plan versions: keep only the current plan and latest revision (in force only, as in the sibling), or each annual revision as an iteration?
10. Whether to code question answers as a dataset or ship text plus tags (the sibling's open decision 6).

## 10. What this replaces

The sibling's section 6 sketch (UNVERIFIED, from general knowledge) against this research:

| Sketch | Finding |
|---|---|
| Scope test: "state education or workforce agency, district or postsecondary system delivering CTE" | Narrower and testable: CTE function plus CTE-specific subject (3.2); workforce agencies only as issuers of instruments used in CTE |
| Instrument types: statute, rule, state board policy, Perkins plan, funding formula, graduation requirements | Funding formulas and graduation requirements are subjects, not instrument types. Added: procedures manuals, credential lists, agreements, executive orders (3.3) |
| Taxonomy: governance; funding; program approval and standards; credentials and dual credit; teacher licensure; work-based learning; accountability | Confirmed, with credentials and dual credit split. Added: programs of study, special populations, career advising (section 4) |
| Seed lists: state CTE director offices, state Perkins plans, education-policy 50-state comparisons | ECS rows cite statutes and rules per state and are good leads, though they mix general and CTE-specific law (5.2). Advance CTE's tracker gives enacted policy leads. Seeding is tickets #2 and #4 |
| Contested edges: apprenticeship, adult workforce programs, higher-education governance | Seven edges plus four found here (section 5) |

## Access problems and gaps

| Item | Status |
|---|---|
| uscode.house.gov section pages for 20 U.S.C. 2302 | 404; the site says it "is currently operating in a temporary format". Used the govinfo statute compilation instead [PERKINS-COMP] |
| Later amendments to the Perkins Act after P.L. 116-6 | Not checked; **UNVERIFIED** |
| ecs.org pages (comparison landing pages, secondary CTE funding brief, credentials brief) [ECS-WWW] | **BLOCKED** (403 to curl and to the fetch tool). The reports.ecs.org data page was reachable and is the ECS source used |
| ECS comparisons on dual enrollment, work-based learning, postsecondary governance | Not found or not reachable; **UNVERIFIED** whether ECS has a postsecondary CTE comparison |
| ED fact sheet on the ED-DOL partnership (ed.gov media PDF, July 15, 2025) [ED-DOL-FS] | **BLOCKED** (403). Interagency agreement facts taken from OCTAE PM 26-3 [OCTAE-PM26-3] |
| Text of the ED-DOL interagency agreement | Not read; **UNVERIFIED** beyond PM 26-3 |
| Advance CTE Longitudinal State Policy Tracker | Not opened; tag list taken from the 2025 webinar deck [ACTE-YIR25-DECK] |
| Vermont legislature summary of the ECS comparison | Read (F) but it is a committee intern's summary, so S for ECS's own words; used only as a cross-check (its "38 states + D.C." K-12 director count matches my tally of 39 jurisdictions) [VT-ECS-S] |
| OAR 584-230-0020 and OAR 839-011-0084 | Title and issuing body seen only in OregonAI corpus metadata and search snippets (S); rule text not read |
| Missouri SB 150 (2025), Wash. Rev. Code §28A.150.260, Washington I-BEST | Not read; **UNVERIFIED** |
| Individual state Perkins plans | None read in this pass; the guide's structure is assumed to carry into the plans. To be confirmed (proposed follow-up) |
| Advance CTE "Without Limits" vision, NCSL CTE material, ACTE state profiles | Not checked |
| Whether corpus-toolkit supports custom record fields | Not checked; **UNVERIFIED** |

## Sources

| Key | Source | Tag |
|---|---|---|
| PERKINS-COMP | Carl D. Perkins Career and Technical Education Act of 2006, statute compilation COMPS-3096, as amended through P.L. 116-6 (reflects P.L. 115-224, effective July 1, 2019): https://www.govinfo.gov/content/pkg/COMPS-3096/pdf/COMPS-3096.pdf (details page https://www.govinfo.gov/app/details/COMPS-3096) | F |
| PERKINS-PL | Pub. L. 115-224 (Perkins V), via OregonAI federal-reference corpus `pl-115-224`; official https://www.govinfo.gov/content/pkg/PLAW-115publ224/pdf/PLAW-115publ224.pdf | F |
| PSPG-2025 | ED OCTAE, Perkins V Guide for the Submission of State Plans, OMB 1830-0029 (March 2025 reinstated version): https://www.reginfo.gov/public/do/DownloadDocument?objectID=153662501 ; PCRN copy https://s3.us-east-1.amazonaws.com/PCRN/docs/FINAL_1830-0029_Perkins_State_Plan_Guide_Revision_Instrument_exp01.31.2028.pdf (PCRN copy not opened) | F |
| PSPG-ICR | OIRA, ICR 202503-1830-002 (approved without change 11/17/2025; expires 01/31/2028): https://www.reginfo.gov/public/do/PRAViewICR?ref_nbr=202503-1830-002 | F |
| PSPG-SS | Supporting Statement for 1830-0029 State Plan Guide Revision, 03.05.2025: https://www.reginfo.gov/public/do/DownloadDocument?objectID=153662401 | F |
| OCTAE-PM26-2 | OCTAE Program Memorandum 26-2, Requirements and Instructions for the Submission of Perkins V State Plan Revisions and Budgets for FY 2026 (February 4, 2026): https://s3.amazonaws.com/PCRN/docs/OS-26-000555_Final_memo_Perkins_state_plan_revisions_FY26.pdf | F |
| OCTAE-PM26-3 | OCTAE Program Memorandum 26-3, Aligning Activities Under WIOA and Perkins V (March 26, 2026): https://s3.amazonaws.com/PCRN/docs/FINAL_Aligning_WIOA_Perkins_03.26.2026.pdf | F |
| CAR-28 | Perkins V Consolidated Annual Report, OMB 1830-0569, exp. 01/31/2028: https://s3.amazonaws.com/PCRN/docs/FINAL_1830-0569_Perkins_V_Consolidated_Annual_Report_Exp.01.31.2028.pdf | F |
| PCRN | Perkins Collaborative Resource Network home (links to the above): https://cte.ed.gov/ | F |
| NECTEP-26 | Linkow et al., National Evaluation of Career and Technical Education Under Perkins V, NCEE 2026-007r (September 2026): https://ies.ed.gov/use-work/resource-library/report/evaluation-report/national-evaluation-career-and-technical-education-under-perkins-v ; PDF https://ies.ed.gov/sites/default/files/ncee/document/2026/09/NCEE%202026007r.pdf | F |
| ED-DOL-FS | ED fact sheet, ED and DOL workforce development partnership (July 15, 2025): https://www.ed.gov/media/document/fact-sheet-ed-and-dol-workforce-development-partnership-july-15-2025-110396.pdf | BLOCKED |
| WIOA-PL | Pub. L. 113-128 (WIOA) §3(7), §3(52), §103, §203(11): https://www.govinfo.gov/content/pkg/PLAW-113publ128/pdf/PLAW-113publ128.pdf | F |
| ESSA-PL | Pub. L. 114-95, ESEA §8101 definitions of dual or concurrent enrollment program and early college high school: https://www.govinfo.gov/content/pkg/PLAW-114publ95/pdf/PLAW-114publ95.pdf | F |
| ACTE-YIR24 | Advance CTE and ACTE, State Policies Impacting CTE: 2024 Year in Review: https://acteonline.org/wp-content/uploads/2025/02/State-Policies-Impacting-CTE-2024-Year-in-Review.pdf | F |
| ACTE-YIR25 | Advance CTE and ACTE, 2025 Year in Review: https://www.acteonline.org/wp-content/uploads/2026/02/ACTE_AdvanceCTE_2025YearInReview-Accessible.pdf | F |
| ACTE-YIR25-DECK | 2025 Year in Review webinar slide deck: https://www.acteonline.org/wp-content/uploads/2026/03/2025-Year-in-Review-Webinar-Slidedeck.pdf | F |
| SOCTE-25 | Advance CTE, The State of Career Technical Education: Credentials of Value, full report (2025): https://careertech.org/wp-content/uploads/2025/05/StateofCTE_2025_FullReport-1.pdf | F |
| ACTE-CC | Advance CTE, National Career Clusters Framework: https://careertech.org/career-clusters/ | F |
| ECS-SCTE23 | Education Commission of the States, Secondary Career and Technical Education 2023, all data points (March 2023): https://reports.ecs.org/comparisons/secondary-career-and-technical-education-2023 | F |
| ECS-WWW | ECS pages on www.ecs.org (e.g. https://www.ecs.org/50-state-comparison-secondary-career-and-technical-education-2023/) | BLOCKED |
| VT-ECS-S | Vermont House Commerce intern document summarizing ECS (2-13-2026): https://legislature.vermont.gov/Documents/2026/Workgroups/House%20Commerce/Intern%20Documents/2026%20Intern%20Documents/W~Bailey%20Davis~ECS%20Additional%20CTE%20Education%20Information~2-13-2026.pdf | S (secondary summary) |
| WA-28B.50.531 | RCW 28B.50.531, Dual high school and college credit for secondary career and technical courses: https://app.leg.wa.gov/RCW/default.aspx?cite=28B.50.531 | F |
| WA-28A.600.287 | RCW 28A.600.287, College in the high school program: https://app.leg.wa.gov/RCW/default.aspx?cite=28A.600.287 | F |
| OR-589-006-0100 | OAR 589-006-0100, General Community College Course and Program Approval Requirements (effective 2024-02-08), read via OregonAI ERF mirror (retrieved 2026-08-28): https://secure.sos.state.or.us/oard/view.action?ruleNumber=589-006-0100 | F (mirror) |
| OR-589-006-0300 | OAR 589-006-0300, Approval of CTE Courses, Certificate of Completion, AAS, BAS and BSN Programs (effective 2024-02-08), via OregonAI ERF mirror (retrieved 2026-08-28): https://secure.sos.state.or.us/oard/view.action?ruleNumber=589-006-0300 | F (mirror) |
| OR-589-007-0110 | OAR 589-007-0110, Apprenticeship Related Training Courses, Work-Based Learning and Academic Credit, via OregonAI ERF mirror (retrieved 2026-07-19): https://secure.sos.state.or.us/oard/view.action?ruleNumber=589-007-0110 | F (mirror) |
| OR-660.162 | ORS 660.162 (2025 edition), via OregonAI ERF mirror (retrieved 2026-07-20): https://www.oregonlegislature.gov/bills_laws/ors/ors660.html | F (mirror) |
| OR-341.655 | ORS 341.655, Distribution of federal funds for career and technical education (2025 edition), via OregonAI ERF mirror (retrieved 2026-07-20): https://www.oregonlegislature.gov/bills_laws/ors/ors341.html | F (mirror) |
| OR-584-230-S | OAR 584-230-0020 "Preliminary CTE Teaching License" and OAR 584-230-0010 (issuing body Teacher Standards and Practices Commission), OregonAI ERF metadata and snippet: https://secure.sos.state.or.us/oard/view.action?ruleNumber=584-230-0020 | S |
| OR-839-S | OAR 839-011-0084, Apprenticeship and Training Committees: Approval of New Programs and Standards (issuing body Bureau of Labor and Industries), OregonAI ERF snippet: https://secure.sos.state.or.us/oard/view.action?ruleNumber=839-011-0084 | S |
| SIBLING-03 | states-government-it `docs/research/03-domain-taxonomy.md` (format model; section 6 sketch replaced here) and `_meta/domain.yml` | F |
