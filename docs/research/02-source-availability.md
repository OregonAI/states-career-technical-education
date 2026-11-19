# 02 — Source availability: state CTE instruments and Perkins V state plans

Researched 2026-11-19 for issue #2. Not legal advice; the legal section reports what the sources say and where a lawyer is needed.

## Bottom line

1. **The U.S. Department of Education publishes only the 2019-2020 round of state plans, not current ones.** Its Perkins site (`cte.ed.gov`, which now redirects to `octae.ed.gov`) links state plan PDFs at fixed S3 URLs for the FY 2019 transition plans and the FY 2020-23 four-year plans. All 50 states, DC and Puerto Rico answer 200 (F). Nothing in the explorer app links a FY 2024 or later plan (F). ED's own guide says only that it "plans to publish" plans "on its website or through other means available" (F), and the statute obliges states to post the plan for public comment, not ED to publish it (F).
2. **A "current plan" is often several documents, not one.** For FY 2024 each state chose between a new four-year plan (FY 2024-27) and annual revisions to its 2020 plan (F). Oregon adopted a new 2024-2028 plan (F). Washington kept its 2020 plan and filed SDPL-only revisions in 2024 and 2025 (F). The corpus needs a base-plus-revisions version model.
3. **Where Perkins plans live is shifting to the Department of Labor's WIOA portal.** Nine jurisdictions filed WIOA combined plans in the 2020 cycle (F, explorer flags). In 2026, 21 states did, against 9 in 2024 (S; the DOL and ED releases are BLOCKED). The WIOA portal serves plan pages as HTML (F), but its search sits behind a bot-traffic access gate (BLOCKED). Since 2025-05-21 an ED-DOL interagency agreement has moved Perkins grant administration to DOL systems (F).
4. **The four pilot states are Oregon, Washington, Florida and Oklahoma.** They cover four governance models: split K-12 and college agencies (OR), a workforce board as the Perkins eligible agency (WA, "the only state workforce Board administrator of CTE", F), one state board over both levels with CTE built into statute and rule (FL), and a standalone CTE agency with its own board, rules title and technology-center districts (OK).
5. **Fetchability is uneven, and an HTTP 200 does not mean success.** `fldoe.org` refuses both clients tried (403). `flrules.org` and `rules.ok.gov` answer the labelled curl client with Cloudflare 403 challenges. Oregon's rule database returns HTTP 200 with a "Please Contact Us" firewall page to curl but serves the WebFetch client. SBCTC serves a missing PDF as a 200 "404" page. `www.ed.gov` returned 403 to every request tried, robots.txt included, and `www.dol.gov` returned 403 for the release page.
6. **Most operative CTE content sits outside statute and rule, except in Florida.** In Oregon the two program-approval books run to about 108,000 words, against about 11,000 for all of ORS chapter 344 (F, measured). Washington's approval rules are an SBCTC policy manual chapter and OSPI standards (F). Florida's one exception is that it pulls its 19 curriculum frameworks into rule 6A-6.0571 by incorporation by reference (F). All the guidance documents probed were public. The approval applications and decisions sit in login systems: ODE's CTE Information System, HECC Webforms, OSPI EDS and `perkins.ed.gov` (F).
7. **The legal footing is weakest for state plans and state guidance.** A state plan is a state agency's work, not a "work of the United States Government" (17 U.S.C. 101, F), even when ED hosts it. Florida's DOE has statutory authority to hold and enforce copyright in its educational materials (s. 1006.39, F.S., F). At the other end, SBCTC policy puts a CC BY 4.0 licence on all State Board work (F). Counsel is needed on Florida's incorporated frameworks and on Oklahoma's rules-site "content signals".

## How to read this

Evidence tags used throughout:

- **F**: the page or file was fetched and read in this research pass.
- **S**: seen only in a search-result snippet; the page itself was not opened. Treat as a lead.
- **UNVERIFIED**: not confirmed. Anything marked "(memory)" is a recollection, not a finding.
- **BLOCKED**: the site refused the fetch (403, bot challenge, firewall page) or returned only a JavaScript shell.

Method caveats:

- Two clients were used. The first is `curl` with a plain, honest User-Agent: `research-fetcher/1.0 (automated public-document availability check; low rate; curl)`. It does not name the project and carries no contact address. The second is the session's WebFetch tool, which was used once per host where curl was refused. No browser-style User-Agent and no headless browser were used. Where the two clients got different answers, both results are recorded.
- Rate: about two seconds between curl requests; the 163 S3 HEAD requests ran one per second.
- Robots: some single availability probes went to hosts whose robots.txt says `Disallow: /` (`app.leg.wa.gov`, `oscn.net`; a HEAD request to `oklegislature.gov`). Those probes are flagged. A production crawler needs the owner's decision (section 6, question 4).
- An anonymous S3 bucket listing of `PCRN/docs/stateplan/` was refused by this session's permission policy and was not tried another way. The plan sweep in section 2.2 therefore checks only URLs that ED's own explorer app links.
- For Oregon this note only characterises where things are published and whether they fetch. The instrument inventory is ticket #4.
- Shares and risk ratings are this research's judgement, not sourced facts.

---

## 1. Legal footing for mirroring

### 1.1 What carries over from states-government-it 02 section 1

That note's analysis of *Georgia v. Public.Resource.Org* (2020) and the Copyright Office Compendium applies unchanged. Re-checked here:

| Point | Source (F) |
|---|---|
| "Copyright protection under this title is not available for any work of the United States Government" | 17 U.S.C. 105(a), https://www.govinfo.gov/content/pkg/USCODE-2023-title17/html/USCODE-2023-title17-chap1-sec105.htm |
| A US Government work "is a work prepared by an officer or employee of the United States Government as part of that person's official duties" | 17 U.S.C. 101, https://www.govinfo.gov/content/pkg/USCODE-2023-title17/html/USCODE-2023-title17-chap1-sec101.htm |
| The Office "will not register a government edict ... including legislative enactments, judicial decisions, administrative rulings, public ordinances, or similar types of official legal materials" | Compendium (Third) 313.6(C)(2), https://www.copyright.gov/comp3/chap300/ch300-copyrightable-authorship.pdf |
| "a work that does not constitute a government edict may be registered, even if it was prepared by an officer or employee of a state ... government while acting within the course of his or her official duties" | Same section |

The point that matters most for this corpus is that **who hosts a document does not decide who wrote it**. A Perkins state plan downloaded from ED's S3 bucket is still a state agency's work. The OCTAE site says as much: it "contains information and resources from public and private organizations" (https://octae.ed.gov/disclaimer, F).

### 1.2 Coverage by CTE instrument type

| Instrument | Author | Position | Basis | Risk |
|---|---|---|---|---|
| Perkins V statute (20 U.S.C. 2301 et seq.); EDGAR (34 CFR 76); Uniform Guidance (2 CFR 200) | Congress, federal agencies | Not copyrightable. | 17 U.S.C. 105; edicts doctrine. | Low |
| ED guidance: State Plan Guide (OMB 1830-0029), program memoranda, FAQs | ED officials (memos are signed by OCTAE staff, F) | US Government works. | 17 U.S.C. 101, 105. | Low on copyright; access is the problem (`ed.gov` BLOCKED, section 3.3) |
| DOL guidance (TEGLs) that OCTAE links for Perkins | DOL officials | US Government works. | Same. | Low on copyright; `dol.gov` BLOCKED |
| **Perkins state plans and revisions**, including the Perkins sections of WIOA combined plans | State eligible agency | **State work, not a federal work, even when ED or DOL hosts it.** Not obviously an edict: it is a plan for a grant, approved by the Secretary, and not legislation or a ruling. Copyright then depends on state law and practice. | 17 U.S.C. 101; Compendium 313.6(C)(2). The statute requires the plan to be "publicly available for public comment ... by electronic means" (Perkins V sec. 122(a)(4), F), but that is a publication duty, not a licence. | Low-medium. No copyright notice was found in the OR, FL, OK or WA plans read. They do embed third-party material: Oregon's 2020 plan carries a map credit "© OpenStreetMap contributors" (F), and Florida's 2020 plan includes a grant template that assigns copyright in grantee work to the Department (F, quoted in 1.3). |
| State CTE statutes | Legislature | Edicts, not copyrightable. | *Georgia*. | As for the code in general: WA's Statute Law Committee "claims copyright for both codes" (F); others are low (table 1.3). |
| Administrative rules (OAR 581/589, WAC 131/392, F.A.C. 6A-6, OAC 780) | State board / agency | Strong position, not a holding: "administrative rulings" sit on the Compendium's non-registrable list. | Compendium 313.6(C)(2). | Low-medium, with two exceptions below. |
| **Material incorporated into a rule by reference** (Florida's 19 CTE curriculum frameworks in rule 6A-6.0571) | FLDOE, adopted by the State Board as part of the rule | Unsettled. The rule says the frameworks "are hereby incorporated by reference in this rule" (F, WebFetch). But s. 1006.39(4), F.S. says FLDOE "shall protect educational materials and products against improper or unlawful use or infringement" (F). | Rule text; s. 1006.39, F.S.; *ASTM v. PRO* (fair use for incorporated standards; see states-government-it 02). | **Medium; lawyer needed.** |
| State board policy (SBCTC Policy Manual) | Board | Board policy, not rule. SBCTC policy 4.10.30: works by State Board employees "will carry a Creative Commons Attribution License version 4.0 or later (CC BY)" (F). | Express licence. | **Low** |
| Program approval handbooks, guidebooks, standards documents (HECC Policy and Process Book, ODE CTE Policy Guidebook, OSPI CTE guidance, CareerTech accreditation guidelines) | Agency staff | **Weakest category.** Copyrightable state works unless the state disclaims, licenses or lacks power to claim. | Compendium 313.6(C)(2). Florida case law (*Microdecisions v. Skinner*, Fla. 2d DCA 2004) is reported to bar copyright claims in public records absent statutory authority (S). For FLDOE, s. 1006.39 may be that authority. | OR, OK, WA: low-medium (no notice found). FL: medium. |
| Curriculum, instructional materials, third-party exam content (College Board material cited in the HECC book, F; industry certifications) | Private parties or agency curriculum units | Copyright survives. | Ordinary copyright. | High: stub or exclude (section 5). |

Separate from copyright, as in the sibling note: robots.txt rules, Cloudflare "content signals", bot walls and terms of use raise contract and access questions. Their enforceability needs counsel.

### 1.3 Notices and terms found on the hosts that matter

| Host | Copyright / terms found | robots.txt (F) | Judgement |
|---|---|---|---|
| `octae.ed.gov` (ED's CTE site) | Disclaimer only (above). No copyright statement. | Drupal default: `Disallow: /core/`, `/profiles/`, `/search/` and similar; `/cte/` and `/pcrn/` are not disallowed. | Low |
| `s3.amazonaws.com/PCRN/` (ED's document bucket, linked from octae.ed.gov) | None (a bucket). | n/a | Low |
| `wioaplans.dol.gov` (DOL WIOA State Plan Portal) | Terms not read. | Drupal default. | Low-medium: state-authored content; search gated |
| Oregon: `oregon.gov` (ODE, HECC) | DMCA notice and trademark terms; no claim over agency content and no scraping clause found. https://www.oregon.gov/pages/terms-and-conditions.aspx (F) | Statewide file; no rule for `/ode/` or `/highered/` found. | Low |
| Oregon: `secure.sos.state.or.us/oard` (rules) | Not re-read; the sibling note found "© 2026 Oregon Secretary of State All Rights Reserved" with no reuse restriction. | `/robots.txt` redirects to the SOS home page (no file served). | Low legally; access problem (3.3) |
| Washington: `app.leg.wa.gov` (RCW, WAC) | The Statute Law Committee "claims copyright for both codes"; sellers are told to contact it. https://leg.wa.gov/disclaimer/ (F). RCW pages: "Copyright 2025. All Rights Reserved." (F) | `User-agent: * Disallow: /` | Medium |
| Washington: `sbctc.edu` | CC BY 4.0 policy (1.2). | Disallows admin and draft paths only. | Low |
| Washington: `ospi.k12.wa.us`, `wtb.wa.gov` | No copyright or licence notice found on the CTE approval page, a CTE guidance PDF, or the workforce plan page (F). | Default CMS rules. | Low-medium |
| Florida: `leg.state.fl.us` | "Copyright © 1995-2026 The Florida Legislature" footer (F); no terms page. | Blocks the Drifter and SemrushBot crawlers; `Disallow: /employees/` for all others. | Low |
| Florida: `flrules.org` | "Copyright @ 2010" footer (WebFetch, F). | Not readable: robots.txt itself returned a Cloudflare 403. | Low-medium; access problem |
| Florida: FLDOE (statute and grant terms) | s. 1006.39, F.S. (above). The 2020 Perkins plan's grant template says grant deliverables "shall be owned exclusively by the Department pursuant to s. 1006.39, F.S." (F, FL 2020 plan, PDF p. 124). | `fldoe.org/robots.txt` returns 403. | **Medium** |
| Oklahoma: `oklahoma.gov` (CareerTech) | DMCA notice routed to Tyler Technologies, the portal operator; no state claim found. https://oklahoma.gov/about/copyright-and-protection-acts.html (F) | `Allow: /` | Low |
| Oklahoma: `oscn.net`, `oklegislature.gov` (statutes) | No terms found. | Both `Disallow: /`. oklegislature.gov also has `Disallow: /*.pdf$`, with named search engines allowed. | Medium (policy call) |
| Oklahoma: `rules.ok.gov` (OAC) | robots.txt: "As a condition of accessing this website, you agree to abide by the following content signals". `User-agent: *` gets `Content-Signal: search=yes,ai-train=no,use=reference` and `Allow: /`. Named AI crawlers are disallowed, and the file calls these "EXPRESS RESERVATIONS OF RIGHTS UNDER ARTICLE 4" of EU Directive 2019/790. (F) | As quoted. | **Medium-high**; lawyer needed on what "use=reference" permits for a retrieval corpus |

---

## 2. Perkins V state plans

### 2.1 What the statute and ED's instruments require

| Point | Source |
|---|---|
| A plan "for a 4-year period ... together with such annual revisions as the eligible agency determines to be necessary" | Perkins V sec. 122(a)(1), 20 U.S.C. 2342. Compilation "As Amended Through P.L. 116-6", https://www.govinfo.gov/content/pkg/COMPS-3096/pdf/COMPS-3096.pdf (F) |
| Public hearings; a summary of the recommendations and the agency's response "shall be included in the State plan" | Sec. 122(a)(3) (F) |
| "shall make the State plan publicly available for public comment for a period of not less than 30 days, by electronic means and in an easily accessible format, prior to submission" | Sec. 122(a)(4) (F) |
| A subsequent four-year plan "not later than 120 days prior to the end" of the preceding one, or else annual revisions to the performance levels | Sec. 122(a)(5) (F) |
| May be submitted as a WIOA combined plan | Sec. 122(b)(1) (F) |
| Eligible agency: "a State board designated or created consistent with State law as the sole State agency responsible for the administration of career and technical education in the State or for the supervision of the administration" | Sec. 3(18) (F) |
| The Secretary must publish the annual **performance reports** "electronically through the Internet". No matching duty to publish **plans** was found. | Sec. 113(b)(4)(C)(iv) (F) |
| Appropriations authorised through FY 2024 | Sec. 9 (F). How funding continued after FY 2024 is UNVERIFIED in this pass; ED issued FY 2025 and FY 2026 awards (memos below, F). |

The plan cycle as ED states it:

| Cycle | What states filed | Source |
|---|---|---|
| FY 2019 | One-year transition plan (July 1, 2019 – June 30, 2020) | Program Memorandum OCTAE-23-3, 2023-06-30, https://s3.amazonaws.com/PCRN/docs/FY_24_PerkinsV_State_Plan_Submissions_FINAL.pdf (F) |
| FY 2020-23 | First four-year plan (July 1, 2020 – June 30, 2024) | Same |
| FY 2024 | **Option 1:** new four-year plan "covering FY 2024-27 (July 1, 2024 – June 30, 2028)". **Option 2:** annual SDPL revisions plus a budget. Due 2024-05-10. | Same |
| FY 2025 | Same two options; the January 2025 guide's numerator and denominator specifications were withdrawn. | OCTAE-25-1, 2025-02-20, https://s3.amazonaws.com/PCRN/docs/FY_25_PerkinsV_State_Plan_Submissions_FINAL.pdf (F) |
| FY 2026 | Same options. Due 2026-04-30, aligned with the WIOA two-year modifications. ED reversed its 2023 reading: the full 34 CFR 76.140 amendment process now applies only to a change that "would rise to the level of being a de facto replacement" of the plan. | Program Memorandum 26-2, 2026-02-04, https://s3.amazonaws.com/PCRN/docs/OS-26-000555_Final_memo_Perkins_state_plan_revisions_FY26.pdf (F) |
| Guide | OMB 1830-0029, exp. 1/31/2028. Submissions go through the Perkins State Plan Portal, https://perkins.ed.gov. "The Department plans to publish Perkins V State plans, including SDPLs on its website or through other means available." | https://s3.us-east-1.amazonaws.com/PCRN/docs/FINAL_1830-0029_Perkins_State_Plan_Guide_Revision_Instrument_exp01.31.2028.pdf (F) |
| Administration | "interagency agreement signed by ED and DOL on May 21, 2025"; Perkins grant awards move to GrantSolutions and DOL's Payment Management System. Annual reports stay in the Perkins Information Management System. | Program Memorandum 25-5, 2025-09-08, https://s3.amazonaws.com/PCRN/docs/Memo_Grants_Transfer_09.08.2025_FINAL.pdf (F) |

**Implication for the corpus:** a state's plan in force is a four-year plan plus any revisions, each with its own consultation record. A state that took Option 2 in 2024 may be running on a 2020 narrative with SDPL tables from 2024 and 2025. Such a state need not have published a consolidated document at all.

### 2.2 What ED publishes, and the 2020-cycle sweep

- The State Plans page links the guide, the FY 2026 memo and the "Perkins State Plans and Data Explorer". It describes the explorer as covering "States' Perkins V State Plans, covering FY 2020-24". https://octae.ed.gov/cte/grants/state-formula-grants/state-plan (F)
- The explorer at https://octae.ed.gov/pcrn/explorer is an Angular app: the HTML is a 1,406-byte shell (BLOCKED for plain HTML fetchers). Its bundle (`main.12997aac4cda4632.js`, F) builds plan links from fixed patterns:
  - `https://s3.amazonaws.com/PCRN/docs/stateplan/{ST}_2019_State_Plan.pdf` (transition plan)
  - `{ST}_2020_State_Plan.pdf` (four-year plan, or the WIOA combined plan)
  - `{ST}_2020_State_Plan_Approval.pdf` (ED approval letter, standalone-plan states only)
  - `RI_2022_State_Plan.pdf` (Rhode Island's combined plan)
  
  No 2024, 2025 or 2026 pattern appears anywhere in the bundle.
- The bundle lists 54 jurisdictions (50 states, DC, PR, Palau, the US Virgin Islands; Guam, American Samoa and the Northern Mariana Islands are absent). It flags 43 as standalone-plan states and 9 as WIOA combined: AL, DE, IN, MN, OH, PA, RI, VA, WA. Palau and the Virgin Islands are flagged as neither.
- HEAD sweep of every linked URL, 2026-11-19 (F):

| File | 200 | 404 |
|---|---|---|
| 2020 four-year or combined plan | 51 (every state, DC and PR except RI); RI_2022 also 200 | PW, VI (not linked by the app), RI_2020 (not linked) |
| 2020 approval letter | 43 (all standalone-plan entries) | the 9 combined-plan states and PW, VI (none linked) |
| 2019 transition plan | 52 | **UT (linked by the app, missing: a broken official link)**, VI |

- Formats: the four 2020 plans opened are text-layer PDFs (F): Oregon 88 pp., Florida 238 pp., Oklahoma 57 pp., and Washington's WIOA combined plan "Washington PYs 2020-2023" at 537 pp. The Oregon approval letter is one page and states that it "will be posted on the Department's website at https://cte.ed.gov" (F).
- ED also posts annual all-state report narratives (`CARNarrativeAllStatesReport_2019-2020` to `_2024-2025`, linked in the bundle, F). These are performance reports, not plans.

**Answer to "is every state's current plan available?":** not from any federal source. ED's public set is complete for the 2020 cycle (one broken transition-plan link) and has nothing later. For current plans the routes are the state's own site, the WIOA portal for combined-plan states, or the state's portal export. Each state has to be checked one by one. Only the four pilot states were checked in this pass (2.3).

### 2.3 Where the pilot states publish their current plans

| State | Current plan as found | Host and format | Fetch |
|---|---|---|---|
| OR | "2024-2028 Adopted CTE State Plan". The page says it was adopted by the State Board of Education on 2024-04-18 and by OCTAE on 2024-07-01. Main DOCX (5.1 MB, about 10,200 words) plus 10 appendix DOCX files. The appendix file names say "24-27" while the plan says "2024-28". | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Oregon-CTE-State-Plan.aspx; plan at `.../Documents/CTE%20State%20Plan%202024-28.docx` | F (200) |
| WA | Option 2. The 2020 combined plan stays the base. "For the 2025/2026 State Plan submission, Washington puts forward changes to SDPL's only." The FY 2024 submission was "non-substantive revisions ... to include establishment of SDPLs for FY 2024-2028". The posted file is a 41-page Perkins State Plan Portal export (PDFsharp) whose checkbox states are lost in text extraction. | https://wtb.wa.gov/wp-content/uploads/2025/10/StatePlan_WA_2025-7.25.25-download.pdf | F (200) |
| WA (combined) | "Washington PYs 2024-2027" WIOA combined plan with a "Program-Specific Requirements" section for Perkins V, served as HTML node pages. | https://wioaplans.dol.gov/node/452151 | F (200); `/plan-search` redirects to `/token-request-verify`: "Due to increased bot traffic, all anonymous users ... must request access" (BLOCKED) |
| FL | Reported as a "NEW 2024-2028 PLAN" with annual renewal, and as combined with the WIOA plan in 2026, hosted by CareerSource Florida (S). The 2020 plan is on ED's S3 (F). | https://www.fldoe.org/academics/career-adult-edu/perkins/ | **BLOCKED**: 403 (Akamai) to curl and 403 to WebFetch |
| OK | Not located. The agency URL that search engines index (`.../careertech/educators/federal-legislation-assistance/perkins/perkins-v-state-plan.pdf`) returns 404 on both `oklahoma.gov` and `www.oklahoma.gov`. The Perkins Administration page links no plan. A 404 is not evidence of withdrawal. | https://oklahoma.gov/careertech/educators/perkins.html | F (404 for the plan; 200 for the page). Current plan UNVERIFIED |

Snippet-only leads for other states, not opened: state-hosted 2024 plans for IN (`in.gov/che`), MA (DOCX), MT, NV, WY and DC (draft). NY was reported as running on revisions to its 2020-24 plan (all S).

---

## 3. Pilot states: CTE law, rules, policy and handbooks

### 3.1 Why these four

| State | Governance model | Evidence |
|---|---|---|
| **Oregon** (fixed) | Split: the K-12 agency and the higher education commission share CTE; programs of study span both. | ED's 2020 approval letter is addressed to ODE's Deputy Superintendent (F). The 2024 plan is by "Oregon Department of Education In partnership with the Oregon Higher Education Coordinating Commission" (F). |
| **Washington** | A workforce board is the eligible agency; two delivery agencies (OSPI for schools, SBCTC for colleges) hold seats on it. Also a WIOA combined-plan state, and Oregon's nearest peer with a similar college system. | "the Washington Workforce Training and Education Coordinating Board is unique among Perkins eligible agencies as the only state workforce Board administrator of CTE" (WA 2020 plan, F). RCW 28C.18.020 makes the board "the successor agency to the state board for vocational education" (F). |
| **Florida** | One State Board of Education over K-12 and the Florida College System; CTE run by an FLDOE division; heavily specified in statute and rule. | FL 2020 plan names the State Board of Education and the Division of Career and Adult Education (F). s. 1003.491 F.S., the Florida Career and Professional Education Act (F). Rule 6A-6.0571 incorporates 19 frameworks (F). |
| **Oklahoma** | A standalone CTE agency with its own board, rules title and technology-center school districts, separate from both the K-12 and higher-education systems. | 70 O.S. 14-101 creates the State Board of Career and Technology Education (F). 14-103 empowers it to "administer programs of, and receive federal funds from, the United States Department of Education" (F). OAC Title 780 (F). |

Runner-up if Oklahoma's access problems make it impractical: Wisconsin, where the technical college system board is, from memory, the Perkins eligible agency (UNVERIFIED).

### 3.2 Where each layer lives

| State | Statute | Rules | Board policy | Program approval manual / handbook | Approval system |
|---|---|---|---|---|---|
| OR | ORS ch. 344, 2025 edition, HTML: https://www.oregonlegislature.gov/bills_laws/ors/ors344.html (F). The page flags 2026 amendments. The chapter also holds vocational rehabilitation (344.5xx), so not all of it is CTE. ORS 341.465 (college program approval) is S. | OAR ch. 589 div. 6 (HECC CTE approval; 589-006-0300 points to the Policy and Process Book, S) and ODE's ch. 581 (division UNVERIFIED; ticket #4) in the OARD database. | Commission and Board act through OAR; no separate CTE policy manual identified (UNVERIFIED). | HECC "Oregon Community College Policy and Process Book", July 2026, 273-page PDF (F). ODE "CTE Policy Guidebook", August 2025, 136-page PDF (F). | ODE "CTE Information System (IS)" for secondary applications (guidebook, F); HECC "Webforms", access granted per user by a college's point of contact (book, F). |
| WA | RCW 28C.18 (Workforce Board), HTML (F). RCW 28A.700.010 (OSPI CTE standards, cited by OSPI, F) and RCW 28B.50.090(7)(c) (SBCTC approval, cited by SBCTC, F) were not opened. RCW 28C.18.060(17) still cites the Perkins IV public law, P.L. 109-270 (F). | WAC 131-16-070 to -095 (college CTE faculty qualifications), HTML (F). An OSPI CTE program-approval WAC was not found (UNVERIFIED). Open directory at https://lawfilesext.leg.wa.gov/law/WAC/ (F). | SBCTC Policy Manual ch. 4, sec. 4.40: "All professional-technical degree and certificate programs must be approved by the SBCTC" (F). | SBCTC Professional-Technical Program Approval (PAR) guidelines (S; the PDF URL soft-404s, 3.3). OSPI course frameworks, criteria forms and annual "Verification Reports" (F links). | OSPI "Course Application process in EDS"; "OSPI will not launch the Educational Data System (EDS) based application for program approval for 2026–27" (F). SBCTC PAR process (S). |
| FL | s. 1003.491 and s. 1006.39, F.S., HTML (F); further sections not opened. | F.A.C. 6A-6.0571, effective 2026-06-17: rule page and Word file (WebFetch F; curl BLOCKED). 19 frameworks at `flrules.org/Gateway/reference.asp?No=Ref-19530` to `-19548`, each served as an adopted ("clean") and a proposed ("coded") PDF (WebFetch F). | The State Board acts through F.A.C. 6A rules. | The frameworks are the program standards and are in rule. The FLDOE Perkins implementation guide is S (fldoe BLOCKED). The rule also names `origin.fldoe.org` as a source of copies; not probed (section 6, question 3). | UNVERIFIED |
| OK | 70 O.S. 14-101 et seq., HTML per section on OSCN (F). Title 70 PDF, 9.2 MB, last modified 2026-11-11 (HEAD F). | OAC Title 780: the official site `rules.ok.gov` is BLOCKED (Cloudflare 403). The agency posts a 69-page "Rules for Career and Technology Education, Title 780", effective 2026-07-11 (F): https://oklahoma.gov/content/dam/ok/en/careertech/about/rules/fy26/2026-rules.pdf | The Board acts through OAC 780; other board policy UNVERIFIED. | "Accreditation Guidelines for All Technology Centers 2026-27", 151-page PDF, standards approved 2015-10-15 (F). A programs-of-study resources page is linked (F, not opened). | CTIMS, CareerTech's grant system (page names only, F); access model UNVERIFIED. |

### 3.3 Fetch log

All curl rows use the labelled client; "WF" is WebFetch. Status is the final status after redirects.

| Host / URL | Client | Result | Note |
|---|---|---|---|
| `cte.ed.gov/` | curl | 200 | Redirects to `octae.ed.gov` |
| `octae.ed.gov/pcrn/explorer` | curl | 200, 1,406 bytes | JavaScript shell |
| `s3.amazonaws.com/PCRN/docs/...` (memos, guide, 6 plans, 163 HEADs) | curl | 200 / 404 as in 2.2 | No throttling seen |
| `perkins.ed.gov/` | curl | 200 | Log-on page |
| `www.ed.gov` (press release, `/sites/ed/files/...pdf`, `/robots.txt`) | curl, WF | **403** | "The request is blocked"; robots.txt also 403 |
| `www.dol.gov/newsroom/releases/eta/eta20260513` | curl | **403** | Akamai "Access Denied" |
| `wioaplans.dol.gov/node/452151`, `/node/461561` | curl | 200 | Plan HTML |
| `wioaplans.dol.gov/plan-search` | curl | 200 at `/token-request-verify` | Bot access gate (BLOCKED for discovery) |
| `uscode.house.gov/view.xhtml?req=granuleid:USC-prelim-title20-section2342...` | curl | 404 | URL form likely wrong; GovInfo used instead |
| `www.govinfo.gov` (COMPS-3096, USCODE title 17) | curl | 200 | |
| `www.copyright.gov` Compendium ch. 300 | curl | 200 | |
| `www.oregon.gov` (ODE, HECC pages, DOCX, PDFs, terms) | curl | 200 | |
| `secure.sos.state.or.us/oard/ruleSearch.action`, `displayDivisionRules.action?selectedDivision=8261` | curl | **200 with a firewall page** | Title "Please Contact Us", with a Support ID (soft block) |
| `secure.sos.state.or.us/oard/ruleSearch.action` | WF | 200 | Rules search served |
| `www.oregonlegislature.gov/bills_laws/ors/ors344.html` | curl | 200 | |
| `app.leg.wa.gov/RCW/...28C.18&full=true`, `/WAC/...131-16&full=true` | curl | 200 | robots `Disallow: /` |
| `leg.wa.gov/disclaimer/`, `lawfilesext.leg.wa.gov/law/WAC/` | curl | 200 | |
| `ospi.k12.wa.us` (approval page, PDF) | curl | 200 | |
| `wtb.wa.gov` (plan page, FY 2025 PDF) | curl | 200 | |
| `www.sbctc.edu/.../policy-manual/chapter-4.aspx` | curl | 200 | |
| `www.sbctc.edu/.../par-guidelines-july-2025.pdf`; `/about/policies-rules/policy-manual` | curl | **200 at `/404-file-not-found.aspx`** | Soft 404 |
| `www.leg.state.fl.us` (1003.491, 1006.39) | curl | 200 | |
| `flrules.org` (robots, `ruleNo.asp?id=6A-6.0571`) | curl | **403** | Cloudflare "Just a moment..." |
| `flrules.org` (rule page, Word file, Ref-19541) | WF | 200 | |
| `www.fldoe.org` (robots, Perkins page) | curl, WF | **403** | Akamai "Access Denied" |
| `www.okcareertech.org/robots.txt` | curl | timeout (60 s) | Home page redirects to `oklahoma.gov/careertech.html` |
| `oklahoma.gov/careertech/...` pages and PDFs | curl | 200 | The plan PDF is 404 (2.3) |
| `www.oscn.net` (index, 14-101, 14-103) | curl | 200 | robots `Disallow: /` |
| `www.oklegislature.gov/OK_Statutes/CompleteTitles/os70.pdf` | curl HEAD | 200 | robots `Disallow: /` and `/*.pdf$`; body not downloaded |
| `rules.ok.gov/code` | curl | **403** | Cloudflare "Attention Required!" |

---

## 4. The sub-statutory layer

Measured on documents fetched in this pass (F). These are word counts of extracted text, so they indicate scale, not precise shares.

| State | Statute and rule measured | Guidance / handbook / policy measured | Reading |
|---|---|---|---|
| OR | All of ORS ch. 344: about 11,000 words (it includes vocational rehabilitation). OAR not measured (OARD blocks curl). | HECC Policy and Process Book about 62,500 words; ODE CTE Policy Guidebook about 46,000 words. | Program approval criteria, size/scope/quality tests and program-of-study elements live in the two books. Statute and rule delegate. |
| WA | RCW 28C.18 (Workforce Board) fetched; approval statutes cited but not opened. No CTE approval WAC found. | SBCTC Policy Manual sec. 4.40 and PAR guidelines; OSPI standards, frameworks and verification reports. | The same pattern as Oregon: statute gives the power, policy and guidance say how. |
| FL | Statute sections are long and prescriptive (s. 1003.491). Rule 6A-6.0571 incorporates 19 framework documents. | The FLDOE Perkins implementation guide and technical assistance are S (BLOCKED). | **The exception.** What would be guidance elsewhere is legally part of the rule. |
| OK | OAC 780 compilation about 39,800 words. | Accreditation guidelines about 37,300 words (one handbook of several). | Roughly even between rule and guidance in what was measured. |

Estimate (judgement): in split, workforce-board and standalone-agency states, about half to three-quarters of the operative CTE text sits in board policy, handbooks and guidance rather than statute or rule. In Florida-type states it is much less, because incorporation by reference moves the content into rule. These documents are public; every one probed was served without login. What is not public is the application and decision layer: individual program applications, reviewer notes and approval records in ODE's CTE IS, HECC Webforms, OSPI EDS and the Perkins State Plan Portal. This research did not check whether lists of approved programs are published (UNVERIFIED).

---

## 5. Instruments that would be stubs, and why

| Instrument | Reason |
|---|---|
| Florida's current Perkins plan, FLDOE Perkins implementation guides, and any FLDOE-hosted CTE guidance | `fldoe.org` refuses both clients (403). The documents exist per snippets (S). |
| Florida rules and frameworks, if the production fetcher behaves like curl | `flrules.org` gives curl a Cloudflare challenge but served WebFetch. Becomes a stub if the toolkit fetcher is refused (not tested). |
| Oklahoma OAC 780 as published on `rules.ok.gov` | Cloudflare 403 and a content-signal reservation. The agency's own 2026 PDF compilation is a usable document, but it is not the official code. |
| Oklahoma's current Perkins plan | Not located; the indexed URL returns 404. The 2020 plan is available from ED. |
| Oregon OARs (581, 589), if the production fetcher behaves like curl | OARD returns a firewall page with HTTP 200 to curl and serves WebFetch. states-government-it seeds OARD URLs, so its fetcher probably passes; not re-tested here. |
| WIOA combined-plan discovery | Plan search is behind an access gate; node pages fetch only when the node id is known. |
| `ed.gov`- and `dol.gov`-only federal items (for example OCTAE Program Memorandum 26-1 at `ed.gov/sites/ed/files/...`, DOL TEGLs, the 2026-05-13 combined-plan releases) | Both hosts return 403. Items also on the PCRN S3 bucket fetch from there. |
| Program applications and approval records (ODE CTE IS, HECC Webforms, OSPI EDS, CareerTech CTIMS, `perkins.ed.gov` submissions) | Login systems; not public on the web. Any route would be a public-records request. |
| WIOA portal-export checkboxes (Washington's FY 2025 plan) | The text layer drops the submission-type checkboxes. The document can be mirrored, but that metadata has to be stated from the narrative. |
| Third-party proprietary content (College Board material cited in the HECC book; industry certification content; any purchased curriculum) | Copyright survives; exclude or stub. |
| Utah's 2019 transition plan and other broken federal links | The official explorer links a file that returns 404. |

---

## 6. Access problems and gaps

Gaps in this pass:

- Only four of 50 states were checked for current plans. Whether every state's current plan is published, and where, is UNVERIFIED for the other 46.
- The count of 21 combined-plan states for 2026 is S only. The primary releases (`dol.gov`, `ed.gov`) are BLOCKED, and the WIOA portal search is gated.
- Florida's current plan, its 2026 combined-plan status and its FLDOE guidance are S only.
- Oklahoma's current plan was not found.
- Oregon OAR divisions and ODE's chapter 581 CTE division are left to ticket #4.
- No Washington OSPI CTE program-approval WAC was found; one may exist.
- The statutory mechanism for Perkins funding after FY 2024 and the status of any reauthorization bill were not checked.
- The toolkit's own fetcher was not run. Several results (OARD, flrules) depend on the client, and the curl results here are the closer proxy for an automated crawler.
- Terms were not read for `wioaplans.dol.gov`, `rules.ok.gov` (blocked), `fldoe.org` (blocked) or the OARD host (not re-read; sibling result cited).
- The *Microdecisions* holding is from snippets; the opinion was not opened.

Questions for the owner:

1. **Version model.** Is a state's "plan" the base four-year plan plus each year's revision submission (each a document), or only the latest file? Washington shows the base-plus-revisions case.
2. **Canonical host and corpus boundary.** For combined-plan states, is the WIOA portal HTML the source of record, or the state's PDF? Combined plans also carry WIOA Title II (corpus 2): how are they sliced under the one-document-one-corpus rule?
3. **Blocked hosts.** fldoe.org, flrules.org, rules.ok.gov, ed.gov, dol.gov, and OARD for curl. Ask each agency for an access route, accept stubs, or use the agency's alternative publication (Oklahoma's PDF)? Florida's rule names `origin.fldoe.org`. Using an origin host to get past a CDN block is a policy call, so it was not probed.
4. **robots.txt and content signals.** Does the project honour `Disallow: /` on `app.leg.wa.gov`, `oscn.net` and `oklegislature.gov`? Does "use=reference" on `rules.ok.gov` allow a retrieval corpus?
5. **Florida frameworks.** Mirror the 19 incorporated frameworks in full (they are part of a rule), or treat them as FLDOE copyright material under s. 1006.39? This needs counsel.
6. **Pilot.** Keep Oklahoma despite its access problems, or swap in a state that fetches cleanly (Wisconsin is a candidate)?
7. **Login-only approval records.** Out of scope, stubs, or a public-records request route?
8. **Secondary scope.** Every pilot plan covers both levels, and each state's approval layer is split by level (ODE/HECC, OSPI/SBCTC). This bears on the open boundary decision in OregonAI/.github#5.
9. **Counsel.** State plans and state guidance rest on inference from the Compendium, not on a holding.

---

## Sources

Federal (all F unless marked):

- Perkins V compilation (COMPS-3096), as amended through P.L. 116-6: https://www.govinfo.gov/content/pkg/COMPS-3096/pdf/COMPS-3096.pdf
- 17 U.S.C. 101 and 105: https://www.govinfo.gov/content/pkg/USCODE-2023-title17/html/USCODE-2023-title17-chap1-sec101.htm, https://www.govinfo.gov/content/pkg/USCODE-2023-title17/html/USCODE-2023-title17-chap1-sec105.htm
- Compendium (Third) ch. 300: https://www.copyright.gov/comp3/chap300/ch300-copyrightable-authorship.pdf
- OCTAE home, state plan page, explorer resource page, disclaimer, announcements: https://octae.ed.gov/, https://octae.ed.gov/cte/grants/state-formula-grants/state-plan, https://octae.ed.gov/resources/perkins-state-plans-and-data-explorer, https://octae.ed.gov/disclaimer, https://octae.ed.gov/announcements
- Explorer app and bundle: https://octae.ed.gov/pcrn/explorer, https://octae.ed.gov/pcrn/main.12997aac4cda4632.js
- State Plan Guide, OMB 1830-0029, exp. 1/31/2028: https://s3.us-east-1.amazonaws.com/PCRN/docs/FINAL_1830-0029_Perkins_State_Plan_Guide_Revision_Instrument_exp01.31.2028.pdf
- OCTAE-23-3 (FY 2024): https://s3.amazonaws.com/PCRN/docs/FY_24_PerkinsV_State_Plan_Submissions_FINAL.pdf
- OCTAE-25-1 (FY 2025): https://s3.amazonaws.com/PCRN/docs/FY_25_PerkinsV_State_Plan_Submissions_FINAL.pdf
- Program Memorandum 26-2 (FY 2026): https://s3.amazonaws.com/PCRN/docs/OS-26-000555_Final_memo_Perkins_state_plan_revisions_FY26.pdf
- Program Memorandum 25-5 (ED-DOL transfer): https://s3.amazonaws.com/PCRN/docs/Memo_Grants_Transfer_09.08.2025_FINAL.pdf
- 2020-cycle plans: `https://s3.amazonaws.com/PCRN/docs/stateplan/{OR,FL,OK,WA}_2020_State_Plan.pdf`, `OR_2020_State_Plan_Approval.pdf`, `OR_2019_State_Plan.pdf`, plus the HEAD sweep in 2.2
- Perkins State Plan Portal (log-on): https://perkins.ed.gov/
- WIOA State Plan Portal: https://wioaplans.dol.gov/, https://wioaplans.dol.gov/node/452151, https://wioaplans.dol.gov/plan-search (BLOCKED)
- ED press release on combined plans (BLOCKED; S for content): https://www.ed.gov/about/news/press-release/us-department-of-education-and-us-department-of-labor-announce-historic-expansion-of-wioa-combined-state-plans
- DOL news release 2026-05-13 (BLOCKED; S for content): https://www.dol.gov/newsroom/releases/eta/eta20260513

Oregon (F):

- ODE CTE State Plan page and 2024-28 plan DOCX: https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Oregon-CTE-State-Plan.aspx
- ODE CTE Policy Guidebook: https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/CTE%20Policy%20Guidebook.pdf
- HECC program approval page and Policy and Process Book: https://www.oregon.gov/highered/about/community-colleges-workforce-development/pages/community-college-program-approval.aspx, https://www.oregon.gov/highered/about/community-colleges-workforce-development/Documents/community-college-program-approval/Oregon_Community_College_Policy_and_Process_Book.pdf
- ORS ch. 344: https://www.oregonlegislature.gov/bills_laws/ors/ors344.html
- OARD: https://secure.sos.state.or.us/oard/ruleSearch.action (curl BLOCKED, WebFetch F)
- oregon.gov terms: https://www.oregon.gov/pages/terms-and-conditions.aspx

Washington (F):

- RCW 28C.18: https://app.leg.wa.gov/RCW/default.aspx?cite=28C.18&full=true
- WAC 131-16: https://app.leg.wa.gov/WAC/default.aspx?cite=131-16&full=true
- Legislature disclaimer: https://leg.wa.gov/disclaimer/
- OSPI CTE course and program approval: https://ospi.k12.wa.us/student-success/career-technical-education-cte/cte-course-and-program-approval
- SBCTC Policy Manual ch. 4: https://www.sbctc.edu/colleges-staff/policies-rules/policy-manual/chapter-4.aspx
- Workforce Board FY 2025 plan export: https://wtb.wa.gov/wp-content/uploads/2025/10/StatePlan_WA_2025-7.25.25-download.pdf

Florida:

- s. 1003.491 and s. 1006.39, F.S. (F): http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=1000-1099/1003/Sections/1003.491.html, http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=1000-1099/1006/Sections/1006.39.html
- Rule 6A-6.0571 and frameworks (WebFetch F; curl BLOCKED): https://www.flrules.org/gateway/ruleNo.asp?id=6A-6.0571, http://www.flrules.org/Gateway/reference.asp?No=Ref-19541
- FLDOE Perkins page (BLOCKED): https://www.fldoe.org/academics/career-adult-edu/perkins/
- *Microdecisions, Inc. v. Skinner*, No. 2D03-3346 (Fla. 2d DCA 2004) (S): https://law.justia.com/cases/florida/second-district-court-of-appeal/2004/2d03-3346.html

Oklahoma (F unless marked):

- 70 O.S. 14-101 and 14-103 on OSCN: https://www.oscn.net/applications/oscn/DeliverDocument.asp?CiteID=90193, https://www.oscn.net/applications/oscn/DeliverDocument.asp?CiteID=90195
- Title 70 PDF (HEAD only): https://www.oklegislature.gov/OK_Statutes/CompleteTitles/os70.pdf
- CareerTech rules page and 2026 Title 780 compilation: https://oklahoma.gov/careertech/about/careertech-administrative-rules.html, https://oklahoma.gov/content/dam/ok/en/careertech/about/rules/fy26/2026-rules.pdf
- Accreditation guidelines: https://oklahoma.gov/content/dam/ok/en/careertech/technology-centers/accreditation/resources/accreditation-guidelines.pdf
- Perkins Administration page: https://oklahoma.gov/careertech/educators/perkins.html
- oklahoma.gov copyright page: https://oklahoma.gov/about/copyright-and-protection-acts.html
- rules.ok.gov robots.txt (F) and code (BLOCKED): https://rules.ok.gov/robots.txt, https://rules.ok.gov/code
