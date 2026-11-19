# 01 — Prior art: who compares state CTE and Perkins V policy, and what can be reused

Researched 2026-11-19. Sources are the bodies' own sites, documents and application code, the U.S. Department
of Education's (ED) own memos and files, and statute text. Citations use the keys in [Sources](#sources).

Evidence tags: **F** = fetched and read on the research date; **S** = search-result snippet only, page not read;
**UNVERIFIED** = could not be confirmed from a primary source; **BLOCKED** = the site refused automated fetching.
Verdicts: **reuse** (build on it), **competitor** (overlaps the product), **reference** (useful input, not
machine-reusable), **irrelevant**.

## 0. Bottom line

- **No one compares state CTE policy from the full text of the instruments in force.** The comparers publish
  *summaries*: Advance CTE and ACTE log enacted "policy actions" per calendar year since 2013
  [ACTE-YIR][YIR-2025][AC-TRACKER] (F); Advance CTE codes choices from Perkins plans into a dashboard
  [AC-DASH][AC-PV2020] (F); ECS compares secondary CTE only [AC-ECSLIST] (F), [ECS-50] (BLOCKED); NCSL tracks bills
  [NCSL-PS] (F). Every one whose terms could be read is "all rights reserved" or bars copying
  [AC-TRACKER][ACTE-YIR][NCSL-TOU] (F). Full text exists only as federal files: ED's per-state plan PDFs (2020
  edition), ED's annual all-state CAR narrative PDFs, and DOL's WIOA plan portal [ED-APP][ED-CAR2425][DOL-WIOA] (F).
- **ED's own copy of the Perkins plans is stale.** The ED state-profile app links each state's *2020* plan PDF,
  its approval letter and the 2019 one-year transition plan, and nothing later [ED-APP] (F). States have since
  filed new or revised plans on different cycles: 17 new four-year plans in 2024, 8 substantial revisions, 28
  revisions or performance-level updates, a handful of new plans in 2025, 12 states re-submitting as a WIOA
  combined plan in 2026, next four-year plans due 2028 (Advance CTE's tally [AC-KY2026], F; no ED tally found). Oregon's current
  plan is the 2024-2028 plan, published as DOCX on ODE's site, not ED's [OR-ODE] (F).
- **The structure for comparison already exists and is federal.** Every state answers the same questions: the
  OMB-approved Perkins V State Plan Guide (1830-0029, exp. 1/31/2028) fixes the plan's sections [ED-GUIDE] (F),
  and ED's annual CAR narrative report prints every state's answers to the same narrative fields, field by field,
  in one PDF [ED-CAR2425] (F). This is the backbone a structured `compare` can use without inventing a codebook.
- **No dataset, API or MCP server serves the full text of state CTE instruments or Perkins plans** (§3). The MCP
  registry, GitHub and Hugging Face searches found nothing [MCP-REG][GH][HF] (F). ED's Perkins Data Explorer, as
  shipped, calls only enrollment and performance endpoints and exports Excel; no plan-text endpoint is in the
  client [ED-EXPL-APP] (F).
- **The open niche, narrowly:** an open corpus holding, for every state, the full text of the *Perkins plan edition
  in force* and the state CTE statutes, rules and board policies it rests on, sliced so the same plan item or the
  same legal question can be pulled for every state with its edition, date and official source (§4).

## 1. Who compares CTE and Perkins policy across states, and how (Q1, Q3)

### 1a. Bodies that compare state policy

| Body / product | What it compares | Method (unit and coding) | Currency | Licence / terms | Verdict | Evidence |
|---|---|---|---|---|---|---|
| **Advance CTE + ACTE, *State Policies Impacting CTE: Year in Review*** (annual, 2013–2025) | Enacted CTE and career-readiness policy actions. 2025: "49 states enacted 172 CTE-related policies". Top categories 2025: Funding 67; Industry Partnerships/Work-Based Learning 67; Data, Reporting and/or Accountability 63; Access & Supports 53; Industry-Recognized Credentials 47; Dual/Concurrent Enrollment, Articulation, and Early College 33 | **Narrative + tagged list.** Unit = a policy action passed in the calendar year with statewide impact, by legislature, board of education, state education agency, higher education authority, governor, other state agency, or ballot. Sources: "government websites and media stories", "augmented by compilations" from ECS and NASBO; drafts reviewed by State CTE Directors. Report "does not describe every policy enacted" | 13th edition (2025) published Feb 2026; ACTE page reports 2026 tracking in progress (164 policies, 39 states, as of August 2026) | ACTE page "©2026 ... All rights reserved"; report has no licence | **Reference** (seed list and validation set); nearest **competitor** only for "what did states enact this year" | [ACTE-YIR][YIR-2025] F |
| **Advance CTE, Longitudinal State Policy Tracker** | Same policy actions since 2013, "CTE-related budgets, legislation, executive orders, and state board of education actions" | Power BI embed; filters: year, state, system level, analysis tags; "validated annually by State CTE Directors"; page warns some links to state sites may be broken | Resource dated Feb 2024; fed by each Year in Review | "© 2023 Advance CTE ... All rights reserved". Export: not mentioned, **UNVERIFIED** | **Reference** (hand-read seed list; not machine-reusable) | [AC-TRACKER][YIR-2025] F |
| **Advance CTE, Perkins V State Plan Dashboard** | "key policy choices states have made in their approved plans": lead agency, secondary/postsecondary split of funds, program quality indicator chosen | **Structured coding of plans** (fields not listed on the page; embed not visible to the fetch) | Plan years covered not stated: **UNVERIFIED** | "© 2023 ... All rights reserved" | **Reference** | [AC-DASH] F |
| **Advance CTE + ACTE, *The State of CTE: An Analysis of States' Perkins V Priorities*** (Oct 2020) | All approved FY2020 Perkins V plans | **Structured coding + survey.** A nine-person team "reviewed and analyzed all 51 Perkins V state plans that have been approved", using "a common intake form ... 57 unique data elements"; survey of State CTE Directors June–July 2020 (46 states + DC, 2 partial); ED's OCTAE consulted for missing items | One-off, 2020 plan cycle; no 2024-cycle equivalent found (**UNVERIFIED** that none exists) | Report PDF; the 57-element dataset is not published (not found: **UNVERIFIED**) | **Reference** (the 57 elements are a ready-made comparison checklist if the owner can obtain it) | [AC-PV2020] F |
| **Advance CTE, state profiles ("CTE in Your State")** | Per state: schools and enrollment, Perkins eligible agency, Perkins funding (FY25 shown for Oregon), set-asides, program quality indicator, attainment goal, ESSA career readiness measures, state director | **Fact sheet** from federal data (NCES, Perkins Data Explorer 2022-23, IPEDS 2022-23, Lumina 2023, ESSA metrics 2017). No statute, rule or plan citations on the Oregon profile | Mixed years on one page | "© 2023 ... All rights reserved" | **Reference** | [AC-INSTATE][AC-OR][AC-PROFDATA] F |
| **Advance CTE, Compare States** | Per search snippet: accountability indicators, Perkins funding and set-asides, eligible agency, CLNA cycles, combined WIOA plan choice (S) | Behind a login: the URL redirects to `careertech.org/login` (F) | **UNVERIFIED** | Members only | **Reference** at best | [AC-COMPARE] F (redirect), S (contents) |
| **Advance CTE, K-12 CTE funding site** | Secondary CTE funding model per state, FY22: Foundational; Categorical (cost-, student-, unit-based); Hybrid | **Classification + narrative** per state; no statute or rule citations; no download stated | FY22 data; research 2022 to early 2023 | "© 2026 Advance CTE" | **Reference** (secondary only) | [AC-K12FUND] F |
| **Advance CTE, *State of CTE: Credentials of Value*** (May 2025) | State processes for approving industry credentials | 50-state landscape scan of published state documents, a survey (64 responses from 35 states), interviews in 11 states; built "a comprehensive list of more than 12,000 publicly available credentials approved by at least one state" | Research 2024 | Whether the 12,000-credential list is published: **UNVERIFIED** | **Reference** | [AC-SOC2025] F |
| **ECS, 50-State Comparison: Secondary CTE** | Secondary CTE only. The May 2020 edition, per Advance CTE's listing, asks seven questions: where the state CTE director sits, how funds reach districts, program approval policy, recognized Career Clusters, CTE diploma or designation, credentials through coursework, CTE teacher certification (F, listing). A 2023 edition exists (S) | **Structured comparison** by question, 50 states + DC (S) | 2023 edition (S) | **BLOCKED** (HTTP 403) | **Reference** (secondary only; owner to read from a browser) | [ECS-50] BLOCKED; [AC-ECSLIST] F |
| **ECS, State Education Policy Tracking** | Enacted and vetoed K-12 legislation, all states, since 1996 (S) | Bill database (S) | **UNVERIFIED** | **BLOCKED** | **Reference** | S only |
| **NCSL, Postsecondary Legislation Database** | Bills, "all introduced", 2019–present, monthly. Topic "Vocational and Technical Education": "Legislation addressing funding, program creation or governance of career and technical education." Also "Workforce Development", "Dual Enrollment", "Credentials", "Transfer and Articulation", "Adult Education" | **Bill tracking**, human-tagged; "NCSL databases are powered by State Net". The index lists no CTE-specific database; the Pre-K-12 Education database (2023–present, weekly) exists, its topic list not checked (**UNVERIFIED** whether it has a CTE tag) | Live | Terms: no republishing, reproducing or copying "without permission" | **Reference** (seed list for the bill layer only) | [NCSL-DBS][NCSL-PS][NCSL-TOU] F |
| **ACTE, State Fact Sheets** | One sheet per state, "(Updated April 2026)", linking the OCTAE profile, Advance CTE profile and NAPE equity profile | **Fact sheet**; contents of the PDFs not read | April 2026 | "Feel free to duplicate, disseminate or use these fact sheets" | **Reference** | [ACTE-FS] F |
| **CCRC** (Teachers College) | No cross-state CTE or Perkins policy comparison found. Its finance project covers three states (TX, CA, OH), Aug 2021–Jun 2025, and its page does not mention Perkins or CTE funding | Case studies | Ended June 2025 | — | **Irrelevant** to corpus 1 (possible reference for corpus 3, finance) | [CCRC-FUND] F; absence of a CTE scan S |
| **Education Strategy Group** | *Extending the Runway* (2024, with ASA/Britebound): "50-state analysis of middle school career exploration practices", state profiles hosted on asa.org. An ESSA-plan career-readiness review with Advance CTE also exists (S) | **Narrative scan + profiles** | 2024 | "©2026 Education Strategy Group. All rights reserved" | **Reference** (K-12 career readiness, not CTE instruments) | [ESG-RUNWAY] F; [ESG-ESSA] S |
| **ExcelinEd** | 2024 blog on Perkins plans gives state examples only; it codes nothing across states. *Credentials Matter* (with Burning Glass): "The full Credentials Matter site has been sunset due to outdated data" | Narrative | 2019–2020 data, sunset | — | **Irrelevant** | [XED-PERKINS][XED-CM] F |
| **New America** (Feb 26, 2026) | 50-state scan of state definitions of "high-skill", "high-wage", "in-demand": "definitions or criteria for at least one of these terms for 44 states and the District of Columbia" | **Hand-read** state CTE sites, "the most recent Perkins state plans approved by ED", local applications, CLNA templates; author calls it "likely incomplete"; no dataset published | Feb 2026 | Article | **Reference**, and a good test question: it is exactly the cross-state lookup the corpus should answer with citations | [NA-HSHW] F |

### 1b. Federal sources (ED OCTAE, DOL)

| Source | What it holds | Format and access | Currency | Licence / terms | Verdict | Evidence |
|---|---|---|---|---|---|---|
| **ED OCTAE site** (`octae.ed.gov`; `cte.ed.gov` now answers `301 Moved Permanently` to it) | Perkins V and AEFLA program pages, memos, allocations, State Plan Guide, CAR Guide | HTML + PDFs on S3 (`s3.amazonaws.com/PCRN/...`). Footer links a Disclaimer page with no copyright or reuse text | Live; FY2026 memos posted | ED's copyright notice is **BLOCKED** (403); per snippet it applies to `www.ed.gov` and "does not pertain to information at web sites other than www.ed.gov" (S). Status of `octae.ed.gov` and the S3 files: **UNVERIFIED** | **Reuse** (federal layer, memos, guide) | [ED-HOME][ED-DISC] F; [ED-COPY] BLOCKED |
| **Perkins State Plans and Data Explorer** | Page text: "customized searches of States' Perkins V State Plans, covering FY 2020-24" and "annual enrollment and performance data" ([ED-EXPL-PAGE]); the formula-grants page says "covering FY 2020-23" ([ED-SFG]) | Angular app. The shipped explorer module calls only `ExplorerEnrollment/`, `ExplorerPerformance/` and their `...Export/` endpoints and offers "Download and view data from the Perkins Data Explorer in an Excel (XLSX) file." No plan-text endpoint is in the client | Data years served: **UNVERIFIED** | No API documentation or terms found | **Reuse** for numbers (enrollment, performance, SDPLs); **irrelevant** for plan text | [ED-EXPL-PAGE][ED-SFG][ED-EXPL-APP] F |
| **ED state profiles: linked plan PDFs** | Per state: "Full Perkins V State Plan" = `{ST}_2020_State_Plan.pdf`, "Department Approval Letter" = `{ST}_2020_State_Plan_Approval.pdf`, "One-Year (Transition) Perkins V State Plan" = `{ST}_2019_State_Plan.pdf`; WIOA-combined states link their combined plan (`{ST}_2020`, Rhode Island `_2022`) | The app's state table flags 41 states, DC and Puerto Rico as standalone-plan and 9 states (AL, DE, IN, MN, OH, PA, RI, VA, WA) as WIOA-combined; this matches ED's "only nine states currently have a WIOA Combined State Plan that includes Perkins V" [ED-PM26-3]. No link to any plan after 2020 is in the app | Oregon's file: `Last-Modified: Fri, 29 May 2020`, 7,301,802 bytes. Oregon's current plan is 2024-2028 [OR-ODE] | State-authored documents hosted by ED | **Reuse** as the *historical* 2020 edition of each plan, not the current one | [ED-APP][ED-OR2020][ED-PM26-3][OR-ODE] F |
| **CAR narrative all-states reports** (PY2019-20 to PY2024-25) | Every state's narrative answers in the Consolidated Annual Report | One PDF per year. PY2024-25: 336 pages, "CAR Narrative Responses Custom Report", columns *State / Year / Narrative Section / Narrative Field / Response*, "Date Printed: 10/05/2026". Each field quotes its statute section (e.g. "Section 112(a)(2)(A) of Perkins V"). Earlier years linked from the profile app (files not opened) | Annual | As above | **Reuse** (self-reported implementation, uniform fields across states: the closest thing to a ready-made cross-state text layer) | [ED-CAR2425][ED-APP] F |
| **Perkins V State Plan Guide** (OMB 1830-0029, exp. 1/31/2028) | The plan's required structure: I Cover Page; II Narrative Descriptions (A Plan Development and Consultation; B Program Administration and Implementation: 1 vision, 2 programs and programs of study, 3 special populations, 4 teachers and faculty; C Fiscal Responsibility; D Accountability for Results); III Assurances; IV Budget; V State Determined Performance Levels. Also: "The Department plans to publish Perkins V State plans, including SDPLs on its website or through other means available." | PDF, linked from ED's State Plans page ("Expires 1/31/2028") | Current | Federal form | **Reuse** (comparison skeleton and tag set) | [ED-SPLAN][ED-GUIDE] F |
| **DOL/ED WIOA State Plan Portal** (`wioaplans.dol.gov`) | Unified and Combined WIOA plans, years 2016, 2018, 2020, 2022, 2024, 2026. Combined plans can include Perkins | Plan narrative rendered as HTML per section, with a link to "corresponding narrative from PYs 2020-2023" (West Virginia example); "View Plan" / "Download Plan". "all anonymous users of the WIOA State Plan Portal must request access before using the portal's search feature" | Live | "produced and funded at least in part with federal funds from the U.S. Department of Education and U.S. Department of Labor"; other terms **UNVERIFIED** | **Reuse** (source for the Perkins part of combined plans; also corpus 2) | [DOL-WIOA][DOL-WIOA-WV][DOL-WIOA-SEARCH] F |

### 1c. Checked and set aside

| Item | Finding | Verdict | Evidence |
|---|---|---|---|
| NCES CTE Statistics tables | Statistics (credits earned, awards); no state CTE policy tables found | Irrelevant | [NCES-CTES] S |
| NRCCTE, *State Approval Policies and Procedures for Postsecondary CTE* (Aug 2007, hosted by SREB) | The most recent 50-state look at **postsecondary** CTE program approval that turned up | Reference (stale) | [SREB-2007] S |
| LawAtlas / policy surveillance | No CTE, work-based learning or dual-enrollment dataset found | Irrelevant (method reference only; see sibling 03) | S |
| Credential Engine Registry | Credential data under a developer agreement with annual fees ($15,000 basic tier per snippet) | Irrelevant (credentials, not policy instruments) | [CE-DEV] S |
| Advance CTE Career Clusters® | Logo is a registered trademark, commercial use of the logo prohibited (S). Advance CTE states the modernized framework "will guide federal Perkins V reporting beginning with the 2025-26 academic year" ([AC-SOC2025], F); no ED source for that read. Licence for the framework text: **UNVERIFIED** | Reference (candidate tag set, licence to settle) | [AC-SOC2025] F; [AC-CLUSTERS-LOGO] S |

## 2. The federal frame that shapes the corpus

- **Plan law.** A state submits "a State plan for a 4-year period", "may submit such annual revisions", and may
  submit later 4-year plans "not later than 120 days prior to the end of the 4-year period". The plan must be
  "publicly available for public comment for a period of not less than 30 days, by electronic means and in an
  easily accessible format". "The eligible agency may submit a combined plan" meeting WIOA's requirements. The
  Secretary approves "Not later than 120 days" after submission [USC-2342] (F, LII rendering; see gaps).
- **Authorization.** Perkins V authorizes appropriations through "fiscal year 2024" ($1,318,082,266) [PL-115-224]
  (F). Reauthorization status: **UNVERIFIED**. Snippets show ACTE/Advance CTE "Perkins VI" recommendations
  (March 2026) and H.R. 7676 (introduced 2026-02-25, referred to committee) [ACTE-P6][HR7676] (S).
- **Cycles.** FY2026 memo (PM 26-2, 2026-02-04): each state submits either a new 4-year plan with SDPLs and a
  budget, or a revised plan; deadline "Thursday, April 30, 2026", moved to match the WIOA modification timeline.
  It narrows when full amendment procedures (34 CFR 76.140) apply to a change that is "a de facto replacement of
  the existing approved Perkins State Plan" [ED-PM26-2] (F). So one state's "plan in force" can be a 2020 or 2024
  base plan plus annual revisions. The corpus has to record the edition per state.
- **Administration.** "an interagency agreement signed by ED and DOL on May 21, 2025" moved Perkins and AEFLA
  grant processing to DOL systems (PM 25-5, 2025-09-08) [ED-PM25-5] (F). ED and DOL "now co-administer Perkins V";
  "ED retains statutory oversight"; states are encouraged toward a combined plan "in the Program Year 2028-2031
  cycle" (PM 26-3, 2026-03-26) [ED-PM26-3] (F). Hosting has already moved once (`cte.ed.gov` → `octae.ed.gov`)
  [ED-HOME] (F); source URLs for federal files should be expected to move again.

## 3. Open datasets, APIs or MCP servers over full text (Q2)

**Answer: none.** What exists:

| Item | Full text? | Format / access | Licence | Verdict | Evidence |
|---|---|---|---|---|---|
| ED S3 plan PDFs (2019 transition, 2020 plans, approval letters) | Yes, the 2020 edition | Static PDFs at predictable URLs linked from the profile app; no index or API | State works hosted by ED (§1b) | **Reuse** (historical edition) | [ED-APP][ED-OR2020] F |
| ED CAR narrative reports | Yes, annual, all states, field-aligned | PDFs, one per program year | As above | **Reuse** | [ED-CAR2425] F |
| ED Perkins Data Explorer | No (numbers only) | Undocumented JSON endpoints behind the app; Excel export in the UI | Not stated | **Reuse** for data, not text | [ED-EXPL-APP] F |
| DOL WIOA State Plan Portal | Yes, for WIOA plans incl. combined-plan Perkins sections | HTML by section; downloads; search needs an access request | Not stated | **Reuse** (combined-plan states) | [DOL-WIOA][DOL-WIOA-SEARCH] F |
| General 50-state statute corpora and servers (reglab/statecodes, vaquill/open-us-law, Vaquill MCP) | Codified statutes and rules for most states; CTE sections are inside, not sliced or labelled | See the sibling note | See sibling | **Reuse** (statute layer) / **competitor** (Vaquill), as assessed in `OregonAI/states-government-it` `docs/research/01-prior-art.md`; not re-verified on this date | [SIB-01] |
| OregonAI platform corpora | Perkins V (Pub. L. 115-224) full text is already in `federal-reference`; ORS 344.055 (state CTE policy) is in `executive-regulatory-frameworks` | MCP | Platform | **Reuse** (Oregon and federal layers exist) | [OAI-FR][OAI-ERF] F |
| Official MCP registry (`education`, `perkins`, `career`, `workforce`) | Nothing over CTE, Perkins or state education policy text. Nearest: K-12 NCES data servers (`com.olyport/nces-education`, `io.github.pipeworx-io/education-data`) | — | — | Irrelevant | [MCP-REG] F |
| GitHub repo search (`perkins v`, `perkins state plan`, `career technical education`, `career and technical education`, `CTE policy`, `perkins mcp`, `career technical education mcp`, `education policy mcp`, `state education policy mcp`, `workforce mcp state plans`, `WIOA state plan`) | Only this repo and small district or school projects | — | — | Irrelevant | [GH] F |
| Hugging Face dataset search (`perkins`, `career technical`, `career and technical`, `cte-policy`, `state plan`) | No CTE or Perkins datasets | — | — | Irrelevant | [HF] F |

## 4. The open niche, stated narrowly (Q4)

What is taken:

1. **"What did states enact this year"** is covered by the Advance CTE/ACTE Year in Review and tracker, annually since
   2013, director-validated [YIR-2025][AC-TRACKER]. The corpus should not compete on annual trend summaries.
2. **Perkins numbers** (enrollment, performance, SDPLs, allocations) are served by ED with an Excel export [ED-EXPL-APP].
3. **Bill tracking** is NCSL's (State Net), restricted from copying [NCSL-PS][NCSL-TOU].

What nobody does:

1. **Full text of the plan in force.** No one holds each state's *current* Perkins plan edition (2020 base +
   revisions, 2024 new plan, or WIOA combined) as text, with the edition and approval date recorded. ED's links
   stop at 2020 [ED-APP]; current plans sit on each eligible agency's own site (ED's state table lists 52
   jurisdictions: 50 states, DC, Puerto Rico) in mixed formats (Oregon: DOCX) [OR-ODE].
2. **The state law under the plan.** No comparer cites the statutes, rules and board policies behind CTE program
   approval, state CTE funding, programs of study and work-based learning. Advance CTE profiles and the funding
   site carry no citations [AC-OR][AC-K12FUND]; the Year in Review lists actions, not law in force [YIR-2025].
3. **Item-level comparison on the federal structure.** The Plan Guide and the CAR narrative fields give the same
   questions to every state [ED-GUIDE][ED-CAR2425], but no one serves "show me item II.B.2 for every state" with
   the text and source. Advance CTE's 57-element coding of the 2020 plans was never published as data [AC-PV2020].
4. **Postsecondary CTE.** ECS and the Advance CTE funding comparison are secondary-only [AC-ECSLIST][AC-K12FUND];
   the last 50-state look at postsecondary program approval found is from 2007 [SREB-2007] (S). The first user
   (HECC CCWD) is on the postsecondary side.
5. **Openness.** Every existing comparer is "all rights reserved", login-gated or copy-restricted
   [AC-TRACKER][AC-COMPARE][NCSL-TOU]. ACTE's fact sheets are the only item with a reuse grant, and they are fact
   sheets [ACTE-FS].

Stated as one sentence: *an open, full-text corpus of each state's Perkins V plan as in force and the state CTE
statutes, rules and board policies behind it, sliced to the federal plan structure, so one item can be compared
across states with edition, date and official source, and "no provision found" kept apart from "not in corpus".*

## 5. Implications and decisions for the owner

- **Edition rule (decision).** Recommend: the state's own published current plan is the document of record; ED's
  2020 S3 copy enters as the superseded edition in a supersedes chain. Revisions-only states need their 2020 base
  plan plus each revision.
- **Combined WIOA plans (decision).** Nine states today per ED; Advance CTE lists 12 states re-submitting as a
  combined plan in 2026 [ED-PM26-3][AC-KY2026].
  Under the roadmap rule "one document lives in exactly one corpus", the Perkins sections of a combined plan go to
  corpus 1 and the Title II sections to corpus 2. The DOL portal's per-section HTML makes that slicing natural.
- **CAR narratives (decision).** They are self-reported implementation, not law (like `oregon-kpm`), but uniform,
  annual and all-state in one federal PDF. Recommend including them as a distinct report type flagged self-reported.
- **Secondary CTE scope (decision).** The Perkins plan covers both levels; the first user is postsecondary. Decide
  whether K-12 CTE statutes (district CTE funding, graduation pathways) are in, or only the parts the plan cites.
- **Tags.** Build the comparison skeleton from the Plan Guide sections [ED-GUIDE] and CAR fields [ED-CAR2425]
  (federal, reusable). Use the Year in Review categories [YIR-2025] and NCSL's topic definition [NCSL-PS] as vocabulary
  only. Settle the Career Clusters licence before using it as tags.
- **Seed and validation.** Treat the Advance CTE tracker and Year in Review as a hand-read seed list and validation
  set, as the sibling treated NCSL. Nothing from them is copied into the corpus.

## Access problems and gaps

| Item | Status |
|---|---|
| ECS (`ecs.org`) 50-state comparisons and policy tracking | **BLOCKED** (HTTP 403). Content known only from snippets and Advance CTE's listing of the 2020 edition |
| ED copyright status notice (`www.ed.gov`) | **BLOCKED** (403). Snippet only; reuse status of `octae.ed.gov` and S3 files **UNVERIFIED** |
| `uscode.house.gov` for 20 U.S.C. 2342 | Two URL forms returned 404; statute read from Cornell LII's rendering. Re-read from the official site before quoting in the spec |
| Advance CTE Compare States | Redirects to a login page; contents from snippet only |
| Advance CTE Perkins V dashboard and state policy tracker | Power BI / embedded; fields, plan years and export ability not visible to the fetch: **UNVERIFIED** |
| Advance CTE 57-element 2020 plan dataset and 12,000-credential list | Not found published: **UNVERIFIED** |
| ED explorer | Plan-text search described on the page is absent from the shipped client; whether a server-side plan search exists is **UNVERIFIED**. Latest data year served not confirmed |
| ED-published plans after 2020 | None linked in the profile app or pages read. That none exist anywhere on ED's sites is **UNVERIFIED**. A listing of the ED S3 bucket was not attempted (refused by this session's permissions) |
| ED tally of 2024–2026 plan submissions | Not found; only Advance CTE's count [AC-KY2026] |
| CAR narrative reports before PY2024-25 | Linked, not opened; exact jurisdiction count in PY2024-25 not taken (page layout wraps names) |
| DOL WIOA portal search | Requires an access request for anonymous users; not requested |
| Perkins reauthorization status | **UNVERIFIED**; snippets only |
| NCSL Pre-K-12 database topics | Not checked |
| ACTE fact sheet PDFs, ESG ESSA review, NAPE equity profiles, CRS Perkins primer | Not opened |
| `wioaplans.ed.gov` | DNS failure; the live portal is `wioaplans.dol.gov` |

## Sources

| Key | URL |
|---|---|
| ED-HOME | https://octae.ed.gov/ (redirect from https://cte.ed.gov/) |
| ED-SPLAN | https://octae.ed.gov/cte/grants/state-formula-grants/state-plan |
| ED-SFG | https://octae.ed.gov/cte/grants/state-formula-grants |
| ED-EXPL-PAGE | https://octae.ed.gov/resources/perkins-state-plans-and-data-explorer |
| ED-EXPL-APP | https://octae.ed.gov/pcrn/explorer (client bundles `main.12997aac4cda4632.js`, `521.04c349884e5be18e.js`, read 2026-11-19) |
| ED-APP | https://octae.ed.gov/pcrn/main.12997aac4cda4632.js (state table and `getStatePlanRelatedLinks`) |
| ED-OR2020 | https://s3.amazonaws.com/PCRN/docs/stateplan/OR_2020_State_Plan.pdf (HTTP headers only) |
| ED-CAR2425 | https://s3.amazonaws.com/PCRN/docs/CARNarrativeAllStatesReport_2024-2025.pdf |
| ED-GUIDE | https://s3.us-east-1.amazonaws.com/PCRN/docs/FINAL_1830-0029_Perkins_State_Plan_Guide_Revision_Instrument_exp01.31.2028.pdf |
| ED-PM26-2 | https://s3.amazonaws.com/PCRN/docs/OS-26-000555_Final_memo_Perkins_state_plan_revisions_FY26.pdf |
| ED-PM25-5 | https://s3.amazonaws.com/PCRN/docs/Memo_Grants_Transfer_09.08.2025_FINAL.pdf |
| ED-PM26-3 | https://s3.amazonaws.com/PCRN/docs/FINAL_Aligning_WIOA_Perkins_03.26.2026.pdf |
| ED-DISC | https://octae.ed.gov/disclaimer |
| ED-COPY | https://www.ed.gov/about/ed-overview/required-notices/website-policies/copyright-status-notice-us-department-of-education |
| USC-2342 | https://www.law.cornell.edu/uscode/text/20/2342 |
| PL-115-224 | https://www.govinfo.gov/content/pkg/PLAW-115publ224/html/PLAW-115publ224.htm |
| HR7676 | https://www.govinfo.gov/content/pkg/BILLS-119hr7676ih/html/BILLS-119hr7676ih.htm |
| DOL-WIOA | https://wioaplans.dol.gov/ |
| DOL-WIOA-WV | https://wioaplans.dol.gov/node/458716 |
| DOL-WIOA-SEARCH | https://wioaplans.dol.gov/plan-search |
| OR-ODE | https://www.oregon.gov/ode/learning-options/cte/fedfund/pages/oregon-cte-state-plan.aspx |
| ACTE-YIR | https://www.acteonline.org/state-policies-impacting-cte-year-in-review/ |
| YIR-2025 | https://www.acteonline.org/wp-content/uploads/2026/02/ACTE_AdvanceCTE_2025YearInReview-Accessible.pdf |
| ACTE-FS | https://www.acteonline.org/state-fact-sheets/ |
| ACTE-P6 | https://www.acteonline.org/wp-content/uploads/2026/03/Perkins-VI-Recommendations_Final.pdf |
| AC-TRACKER | https://careertech.org/resource/state-policy-tracker/ |
| AC-INSTATE | https://careertech.org/our-vision/cte-in-your-state/ |
| AC-OR | https://careertech.org/state-profile/oregon/ |
| AC-PROFDATA | https://www.careertech.org/state-profile-resources-data |
| AC-COMPARE | https://cte.careertech.org/our-vision/cte-in-your-state/compare-states |
| AC-DASH | https://careertech.org/what-we-do/engaging-policymakers/perkins-v-state-plan-dashboard/ |
| AC-PV2020 | https://careertech.org/wp-content/uploads/2023/01/State_CTE_PerkinsV_2020.pdf |
| AC-SOC2025 | https://careertech.org/wp-content/uploads/2025/05/StateofCTE_2025_FullReport-1.pdf |
| AC-K12FUND | https://ctek12funding.careertech.org/ |
| AC-KY2026 | https://apps.legislature.ky.gov/CommitteeDocuments/10/44392/05%20Advance%20CTE_KY_Leg_OverviewFederal_CTE_Funding_July2026%20%28002%29.pdf |
| AC-ECSLIST | https://careertech.org/resource/50-state-comparison-secondary-cte-policy-programs |
| AC-CLUSTERS-LOGO | https://careertech.org/wp-content/uploads/2024/10/Career_Clusters_Logo_User_Agreement_10_21_2024.pdf |
| ECS-50 | https://www.ecs.org/50-state-comparison-secondary-career-and-technical-education-2023/ |
| NCSL-DBS | https://www.ncsl.org/technology-and-communication/ncsl-50-state-searchable-bill-tracking-databases |
| NCSL-PS | https://www.ncsl.org/education/postsecondary-bill-tracking-database |
| NCSL-TOU | https://www.ncsl.org/terms-of-use |
| CCRC-FUND | https://ccrc.tc.columbia.edu/research-project/equitable-community-college-funding.html |
| ESG-RUNWAY | https://edstrategy.org/esg-featured-work/extending-the-runway-improving-the-quality-of-middle-school-career-exploration/ |
| ESG-ESSA | https://edstrategy.org/resource/career-readiness-the-every-student-succeeds-act/ |
| XED-PERKINS | https://excelined.org/?p=39947 |
| XED-CM | https://credentialsmatter.org/ |
| NA-HSHW | https://www.newamerica.org/education-policy/edcentral/high-skill-high-wage-and-now-high-stakes/ |
| NCES-CTES | https://nces.ed.gov/surveys/ctes/tables/index.asp?LEVEL=SECONDARY |
| SREB-2007 | https://sreb.org/sites/main/files/file-attachments/state_approval_policies-cc_0.pdf |
| CE-DEV | https://credentialengine.org/wp-content/uploads/2022/12/CE-Developer-Agreement-2026.pdf |
| MCP-REG | https://registry.modelcontextprotocol.io/v0/servers?search= (terms: education, perkins, career, workforce; 2026-11-19) |
| GH | `gh search repos` (terms listed in §3; 2026-11-19) |
| HF | https://huggingface.co/api/datasets?search= (terms listed in §3; 2026-11-19) |
| OAI-FR | OregonAI `federal-reference` corpus, document `pl-115-224` (via the OregonAI Corpus MCP) |
| OAI-ERF | OregonAI `executive-regulatory-frameworks` corpus, document `ors-344.055` (via the OregonAI Corpus MCP) |
| SIB-01 | `OregonAI/states-government-it` `docs/research/01-prior-art.md` (researched 2026-11-10) |
