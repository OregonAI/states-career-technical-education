# 06 — Where each state's current Perkins V plan is published

Researched 2026-11-19 for issue #7, by two passes that used one shared table: part A covered Alabama to Missouri (26 jurisdictions, including DC), and part B covered Montana to Wyoming, Puerto Rico and the five outlying areas (31). This file merges them. Text from each pass is kept as written, under headings that name the pass.

## Bottom line

- **No federal copy of current plans.** ED's public store holds the 2019-2020 round only. Every current plan comes from a state site or DOL's WIOA portal.
- **Combined with WIOA:**
  - 15 of the 52 states, DC and Puerto Rico file Perkins inside a WIOA combined plan: AL, DE, FL, GA, ID and MN (part A), and OH, OK, PA, RI, SD, TX, UT, VA and WA (part B).
  - Mississippi is reported combining in 2026 (snippet only). Arkansas has a drafted 2026 combined modification.
  - No outlying area includes Perkins in a WIOA plan.
- **Where current plans are hosted:**
  - Most are on the eligible agency's own site.
  - Combined plans are on the WIOA portal, the state's site, or both.
  - Florida's 2026 combined plan is posted only by its workforce board.
- **Not resolved:**
  - Blocked: AZ, AR, ME, MD, MI, MS (part A) and NH, TN, VT (part B).
  - Snippet only: NM, NY.
  - Not located: NC, PR, WV and the five outlying areas.
- **Always check the title page.** Several 200 responses were not the plan (firewall pages, soft 404s, landing pages). The WIOA portal's partner-program block alone can mislead; use the plan's Perkins section (section VII).
- **Oregon's federal record not found.** Neither the approval letter for the 2024 plan nor the FY2026 submission is public. North Dakota's posted portal export shows what that record looks like. Next step: a records request (see part B's Oregon section).

## How to read this

### Part A

Researched 2026-11-19 for issue #7, part A (26 jurisdictions, Alabama to Missouri in the ticket's order). Part B covers
the rest and is merged with this file. Background is in 01 §1b and 02 §2: ED publishes only the 2019 and 2020 plans
(`s3.amazonaws.com/PCRN/docs/stateplan/{ST}_2020_State_Plan.pdf`). A current plan is a base plan plus annual
revisions, on a state site or in DOL's WIOA portal.

Evidence tags (as in 01-04): **F** = the plan document, or the page that links it, was fetched and read on the
research date. **S** = search-result snippet only. **UNVERIFIED** = not confirmed. **BLOCKED** = the host refused both
clients (403, bot challenge, firewall page, TLS failure). The row's tag is for the current plan. Facts in a row that
rest on a weaker source carry their own tag in brackets. An edition or year not read in a fetched document is marked
(S) or UNVERIFIED.

Method:

- **Clients.** `curl` with the User-Agent `research-fetcher/1.0 (automated public-document availability check; low
  rate; curl)`, which names no project and gives no contact. Where curl was refused, WebFetch was tried once per host.
  No browser User-Agent, no headless browser, no origin-host or CDN-host workaround. About one request per second
  per host; the WIOA portal had about 50 requests in all.
- **Identity check.** A 200 counts only when the title page or first heading was read (`pdftotext`, or the DOCX
  `word/document.xml`). Three 200s were not the plan: Alaska's F5 "Request Rejected" page, Minnesota State's
  "Error 404" page, and Missouri's HTML landing pages for PDFs. They are recorded as such.
- **WIOA portal.** The portal's advanced search is gated (02 §2.3), but its public home page embeds a JSON map
  (`drupalSettings.sp_display.download_plan_form.state_plans`). It lists, for every state and year, the plan's node
  URL and its download file. Each plan node page (HTML) shows the plan type, the partner programs, and an outline
  linking one node per section. "Combined with Perkins" is read from the **Perkins program-specific section** with
  the state's own narrative, not from the partner list (see Patterns).
- **Eligible agency.** Taken from the current plan's cover where it was read. Otherwise from ED's 2020 or 2019 plan
  cover on S3 (F for that edition), marked "(2020 cover)" or "(2019 cover)".

### Part B

Evidence tags:

- **F**: the plan document, or the official page that links it, was fetched and read in this pass. A plan
  edition or year is given only if it was read on a title page, cover page or first heading. Where a state's own
  site failed but the plan's text is on the WIOA portal, F refers to the portal pages.
- **S**: seen only in a search-result snippet. Treat it as a lead.
- **UNVERIFIED**: no current plan was located. Any edition named in the row comes from a file name or a snippet.
- **BLOCKED**: the state's site refused both clients (403, bot challenge).

Method:

- Two clients were used. The first was `curl` with the same honest User-Agent as in 02:
  `research-fetcher/1.0 (automated public-document availability check; low rate; curl)`. Requests ran one at a
  time with 1.2 seconds between them. The second was the session's WebFetch tool, tried once on most hosts that
  refused curl (not on RI, VA, `news.mt.gov` or `oese.ed.gov`). No browser User-Agent, no headless browser, no origin-host or cache tricks.
- **WIOA portal sweep.** The portal home page (`wioaplans.dol.gov`) has a JSON map of every state's plan nodes
  and download files by year. For every part-B jurisdiction, the 2024 node and any 2026 node were fetched (44
  pages, all HTTP 200). Each was read for its H1, its plan type (Unified or Combined), its "Combined Plan Partner
  Program(s)" block, and whether section "VII. Program-Specific Requirements for Combined State Plan Partner
  Programs" has a Perkins entry. A plan is counted as **WIOA combined (Perkins)** only when the Perkins entry
  appears in both the partner block and section VII. The partner block alone misleads (see Patterns, item 7).
  For Virginia 2024, Utah 2026 and Ohio 2026, the Perkins "a. Plan Development and Consultation" subsection node
  was also opened. Each holds narrative (2,168 to 3,449 words on the page, prompts included).
- Text extraction loses Perkins portal checkboxes (02 saw the same for Washington). For North Dakota and Texas
  the cover page was rendered to an image and the selected boxes were read from it.
- Large PDFs were deleted once their title pages were read. Downloads stayed outside the repo.
- "Not found" means not found on the pages and searches listed here. That is weaker than "does not exist".

## Main table

| Jurisdiction | Eligible agency | Current plan (edition; base plan and revisions in force) | Perkins-only or WIOA combined | Official URL | Format | Fetch result | Evidence | Notes |
|---|---|---|---|---|---|---|---|---|
| Alabama | Alabama State Board of Education (2019 cover); ALSDE administers | Perkins part of the WIOA Combined Plan "Alabama PYs 2024-2027" (DOCX last saved 2024-10-17) plus "Alabama PYs 2026-2027 (Mod)", which keeps a Perkins section (consultation, administration, fiscal, accountability). 2026 approval status not shown | WIOA combined (also combined in 2020) | https://wioaplans.dol.gov/node/585171 (2026 Mod); https://wioaplans.dol.gov/node/451886 and `.../pdfs/state-plan/2024/Alabama_PYs_2024-2027.docx` (2024) | HTML per section; DOCX for 2024 (2026 has no download file in the portal map) | 200. Node title "Alabama PYs 2026-2027 (Mod)", type "Combined Plan", Perkins V listed; Perkins section node 688056 holds Alabama's narrative. 2024 DOCX 200, core title "Alabama PYs 2024-2027", 155,000 words | F | ALSDE CTE page (alabamaachieves.org/cte/, 200) links no state plan |
| Alaska | Alaska Department of Education & Early Development (2020 cover) | 2020 four-year plan (ED approval letter dated 6-30-2020 by file name) plus revisions "for submission May 2024": minimum award $15,000 to $20,000, combined CLNA and 4-year form, SFY2025 budget, new SDPLs. Revisions after 2024: UNVERIFIED | Perkins-only (2024 WIOA plan lists no Perkins; no 2026 portal entry) | Page https://education.alaska.gov/cte/perkins-state-plan; revisions https://education.alaska.gov/Media/Default/akreads/2025%20Perkins%20CTE%20Plan%20REVISIONS%20Call%20For%20Public%20Comment.pdf; base https://education.alaska.gov/tls/CTE/docs/cteplan/Approved%202020%20AK%20Perkins%20V%20State%20Plan.pdf | PDF | curl: 200 with a 247-byte F5 "Request Rejected" page (not the plan), page and PDF. WebFetch: page read; revisions PDF read, heading "Proposed Revisions to Alaska's Perkins V State Plan for submission May 2024", 4 pp | F | The page labels this file "2025 State 4-year Perkins Plan (public comment requested)". The bytes are the April 2024 revision notice (comment window April 9 to May 9, 2024) |
| Arizona | Arizona State Board of Education and Arizona State Board of Vocational and Technical Education (2020 cover) | UNVERIFIED. (S): azed.gov posts "2024-2027 Perkins Plan Final Public Comment Version" (uploaded 2025/02) and "2025-2028 Perkins Plan Final" (2025/05). (S): the State Board adopted the Perkins V State Plan on 2025-04-28; its agenda calls it "2026-2028" | Perkins-only (2024 WIOA plan lists no Perkins; the 2026 Mod's plan-type field is blank) | https://www.azed.gov/sites/default/files/2025/05/2025-2028-Perkins-Plan-Final.pdf (S); https://www.azed.gov/cte/grants | PDF (S) | 403 Cloudflare "Just a moment..." challenge to curl (page and PDF). WebFetch 403. Board host azsbe.az.gov also 403 | BLOCKED | Sources disagree on the edition label (2024-27, 2025-28, 2026-28) |
| Arkansas | Arkansas State Board of Education (2020 cover); Division of Career and Technical Education (DCTE) administers | Per minutes in the Arkansas Workforce Development Board packet of 2026-05-21: "As of July 1, 2025, the State of Arkansas entered into a new Perkins V plan" (F). 2024 SDPL revision with comment to 2024-05-20 (F, ADE memo CTE-24-006). A 2026 WIOA modification that "incorporates the full integration of the Perkins V Career and Technical Education State Plan" opened for comment 2026-04-17; submission extension pending (F, same packet). The plan document itself was not read | Perkins-only through 2025 (2024 WIOA plan lists no Perkins); combined 2026 modification drafted, not on the portal, so submission and approval UNVERIFIED | https://dcte.ade.arkansas.gov/Page/PerkinsAndAccountability | Not read | TLS failure on both clients: curl "unable to get local issuer certificate", WebFetch "unable to verify the first certificate". No bytes. ADE memo host and dws.arkansas.gov fetched fine | BLOCKED | The edition facts are F from the memo and the board packet; only the plan file is unreached |
| California | California State Board of Education, "in collaboration with the Board of Governors of the California Community Colleges"; CDE posts | "Federal Perkins V State Plan", new plan for FY 2024-27, "Posted by the California Department of Education, April 2024". The linked copy shows Governor's signature "TBD", so it is the pre-submission draft. An approved final copy was not found | Perkins-only (cover: WIOA combined "No") | https://www.cde.ca.gov/ci/ct/gi/documents/cwpjacapr24item01att01.docx (linked as "Federal Perkins V State Plan (DOCX)" from https://www.cde.ca.gov/ci/ct/pk/) | DOCX, about 54,000 words | 200. Core title "CWPJAC April Item 01 Att 01"; first heading "Federal Perkins V State Plan ... April 2024" | F | The 2024 WIOA portal plan lists Perkins as a partner program but has no Perkins section (see Patterns) |
| Colorado | State Board for Community Colleges and Occupational Education (SBCCOE), staffed by CCCS (plan text) | 2024-28 Colorado State Perkins Plan per the link text. The file is "2Draft-Plan-Edits-CA-6March.pdf", saved 2024-03-06, 185 pp; title page "Colorado Perkins V State Plan" with no years; appendices define Perkins FY 2024-25 metrics. (S): SBCCOE approval was recommended at its 2024-03-13 meeting. Revisions since: UNVERIFIED | Perkins-only (2024 WIOA plan lists no Perkins; no 2026 portal entry) | https://cteincolorado.org/wp-content/uploads/2024/03/2Draft-Plan-Edits-CA-6March.pdf (from https://cteincolorado.org/cte-vision/) | PDF | 200 (copy fetched from coloradostateplan.com; new-host URL HEAD 200, same 7,112,961 bytes). Title page read | F | coloradostateplan.com says it has not been updated since 2026-01-05 and points to cteincolorado.org; the old `/administrator/perkins/perkins-v-information/` path is 404 on the new host |
| Connecticut | Connecticut State Board of Education; Connecticut State Department of Education delegated (cover) | New "4-Year State Plan, covering [2026-2029]"; PDF created 2026-07-28. Federal approval: UNVERIFIED (the page links it as "Connecticut's approved Perkins State Plan") | Perkins-only (cover G: "No"; the 2026 Mod's plan-type field is blank) | https://portal.ct.gov/-/media/sde/cte/connecticut-perkins-state-plan-2026-2029.pdf (from https://portal.ct.gov/sde/career-and-technical-education/career-and-technical-education/perkins-v) | PDF, 128 pp | 200. Title "Connecticut Strengthening Career and Technical Education for the 21st Century Act (Perkins V) State Plan 2026-2029" | F | A "Preliminary DRAFT" (`perkins-v-26-29-state-plan-draft.pdf`) is also indexed (S). Any revisions between the 2020 plan and this one: UNVERIFIED |
| Delaware | Delaware State Board of Education ("the Eligible Agency: SBE"), with the Delaware Department of Education (portal Perkins section) | Perkins part of the WIOA Combined Plan "Delaware PYs 2024-2027" (portal DOCX revised 2025-08-04) plus "Delaware PYs 2026-2027 (Mod)" with a Perkins section. 2026 approval status not shown | WIOA combined (also combined in 2020) | https://wioaplans.dol.gov/node/585211 (2026 Mod); https://wioaplans.dol.gov/node/451926 (2024) | HTML per section; DOCX for 2024 | 200. Type "Combined Plan", Perkins V listed; Perkins section node 688096 holds Delaware's narrative. 2024 DOCX 200, core title "Delaware PYs 2024-2027" | F | education.delaware.gov CTE page: 403 to curl and WebFetch |
| District of Columbia | Office of the State Superintendent of Education (OSSE) (cover) | "New State Plan (FY 2024-27)", dated May 10, 2024, running header "2024-2028"; final file "CTE State Plan Final 7.9.24.pdf" | Perkins-only (cover F: "No") | https://osse.dc.gov/sites/default/files/dc/sites/osse/publication/attachments/CTE%20State%20Plan%20Final%207.9.24.pdf (from https://osse.dc.gov/publication/cte-state-plan) | PDF, 233 pp, 10.2 MB | 200. Title page "District of Columbia Career and Technical Education State Plan, May 10, 2024" | F | The 2024 WIOA portal plan lists Perkins as a partner program but has no Perkins section |
| Florida | Florida State Board of Education (2019 cover); FLDOE Division of Career and Adult Education administers (named in the 2026 plan) | Perkins V section (pp. 283-471: consultation, administration, fiscal, accountability, SDPLs, budget) of "WIOA 2024–2027 Combined Plan 2 Year Modification". PDF saved 2026-04-29; (S): submitted to DOL April 28. Not yet on the WIOA portal. Before this: 2020 plan with 2024 revisions; (S) FLDOE RFA text says "A revised state plan was approved in 2024 for 2024-2028" | WIOA combined from 2026 (state-posted; approval UNVERIFIED); 2024 WIOA plan lists no Perkins | https://careersourceflorida.com/wp-content/uploads/2026/01/WIOA-Combined-Plan-Two-Year-Modification.pdf (from https://careersourceflorida.com/about-us/reports-and-publications/); FLDOE page https://www.fldoe.org/academics/career-adult-edu/perkins/ | PDF, 697 pp, 13.9 MB | CareerSource Florida 200; title "WIOA 2024–2027 Combined Plan 2 Year Modification"; Perkins section in the contents. FLDOE: 403 Akamai "Access Denied" to curl (and to both clients in 02) | F | Hosted by the state workforce board, not the eligible agency. Its exec summary (F) says the modification adds "CTE programs authorized under Perkins V" |
| Georgia | Georgia State Board of Education; funds to GaDOE CTAE and the Technical College System of Georgia (combined plan text) | Perkins part of the WIOA Combined Plan "Georgia PYs 2024-2027". The Perkins part is a "revised plan ... approved at the Board's May 8, 2025, meeting" (portal DOCX revised 2025-07-14). No 2026 portal entry | WIOA combined (new in the 2024 cycle; standalone in 2020) | https://wioaplans.dol.gov/node/451941; DOCX https://wioaplans.dol.gov/sites/default/files/pdfs/state-plan/2025/Georgia_PYs_2024-2027_01.docx | HTML per section; DOCX, 4.9 MB | 200. Type "Combined Plan", Perkins V listed; Perkins section node 543716 holds Georgia's narrative; DOCX core title "Georgia PYs 2024-2027" | F | GaDOE CTAE page (gadoe.org/ctae/, 200) links no plan |
| Hawaii | State Board for Career and Technical Education; Hawaiʻi P-20 Partnerships for Education is its administrative office (plan text) | New "Hawaiʻi State CTE Plan", endorsed by the Governor in a letter of 2025-04-30 ("updated ... new plan"), final 5.9.25; SDPLs for 2025-2029. Federal approval: UNVERIFIED | Perkins-only (2024 WIOA plan lists no Perkins; the 2026 Mod's plan-type field is blank) | https://www.hawaiip20.org/wp-content/uploads/2025/05/Hawai%CA%BBi-State-CTE-Plan-Final-5.9.25.pdf (from https://www.hawaiip20.org/career-and-technical-education/hawaii-state-cte-plan/) | PDF, 95 pp | 200. Title "HAWAIʻI STATE CTE PLAN: An integration of state and federal priorities into an implementation plan for Perkins V" | F | hawaii.edu/cte/ (200) now says "We've moved!" to hawaiip20.org. The file name carries a ʻokina, so the URL needs percent-encoding |
| Idaho | Idaho State Board for Career Technical Education; Idaho Division of Career Technical Education (plan text) | "Idaho Perkins V State Plan, Approved by the State Board of Career Technical Education April 18, 2024" (PDF saved 2024-05-08, re-posted under 2026/07) plus a "2026 State Plan Modification" dated 8-24-26, filed as the Perkins section of "Idaho PYs 2026-2027 (Mod)" | 2024: Perkins-only (2024 WIOA plan lists no Perkins). 2026: WIOA combined | https://cte.idaho.gov/wp-content/uploads/2026/07/Perkins-V-State-Plan.pdf (from https://cte.idaho.gov/find-funding/perkins-v/); https://wioaplans.dol.gov/node/585241; https://wdc.idaho.gov/wp-content/uploads/2026/08/2026-Section-Perkins-V-ada-update.pdf | PDF; HTML | All 200. Plan title page read (38 pp). Section PDF title "Idaho PYs 2026-2027 (Mod)", heading "2026 State Plan Modification 8-24-26, Pages: 373 - 405". Portal Perkins node 688126 holds Idaho's narrative | F | The indexed URL `.../uploads/2023/04/Perkins-V-State-Plan.pdf` is now 404, and so are `cte.idaho.gov/?p=150` and the old category page |
| Illinois | Illinois State Board of Education and Illinois Community College Board (title page); which one is the section 3(18) sole agency: UNVERIFIED | "Illinois Perkins V State Plan, State Fiscal Years 2025-28" (July 1, 2024 to June 30, 2028); PDF saved 2024-06-05. ISBE also posts "revised state-determined level of performance, secondary" for public comment (link, F; contents not read) | Perkins-only (plan: the WIOA Unified Plan is filed separately) | https://www.isbe.net/Documents/Perkins-Plan-FY2025-2028.pdf (linked as "Approved Illinois Perkins State Plan for CTE" from https://www.isbe.net/perkins) | PDF, 89 pp | 200. Title page read | F | ICCB's resources page links the plan to a personal SharePoint (`ilgov-my.sharepoint.com/personal/...`), which answers 401. `isbe.net/Documents/Perkins-Plan.pdf` is the SFY 2020-24 plan. The 2024 WIOA portal plan lists Perkins as a partner program but has no Perkins section |
| Indiana | Indiana Commission for Higher Education, since July 2023 (HEA 1002-2023; plan text) | New "Indiana Perkins State Plan FY 2024-2027", approved by the Commission in May 2024 (page); linked PDF saved 2024-07-26. (S): ED approval July 2024 | Perkins-only (plan: the Governor's Workforce Cabinet "decided to submit a unified plan for WIOA rather than a combined plan"; combined in 2020) | https://www.in.gov/dA/cad9867cf1/Perkins-CTE-State-Plan_FY-24-27-.pdf (from https://www.in.gov/che/cte/about-cte/) | PDF, 50 pp | 200. Title "Indiana Perkins State Plan FY 2024-2027" | F | A second copy, saved 2024-03-08 (the public-comment date), still answers 200 at `in.gov/che/cte/files/CTE-Perkins-State-Plan_FY-24-27.pdf`. The 2024 and 2026 portal entries have a blank plan type and no Perkins |
| Iowa | Iowa Department of Education; State Board of Education on the title page | "Iowa's State Plan for Perkins V (2025-2029) – Updated", "Updated March 2026"; PDF saved 2026-06-11 | Perkins-only (2024 WIOA plan lists no Perkins; the 2026 Mod's plan-type field is blank) | https://educate.iowa.gov/media/5786/download?inline (linked as "Iowa 4-year Perkins State Plan" from https://educate.iowa.gov/higher-ed/cte/perkins-v) | PDF, 55 pp | 200. Title page read | F | Iowa's four-year plan starts a year later than most (2025-2029) |
| Kansas | Kansas Board of Regents (2019 cover); KBOR and KSDE share | "Kansas State Plan for Career Technical Education (2020-2023)", still the only plan on the Perkins page, plus annual SDPL revisions. The latest is "the State's proposed annual revision of performance for 2026-2027" (PDF dated 2026-02-20, revised 2026-04-09) | Perkins-only (2024 and 2026 WIOA combined plans list no Perkins) | https://www.kansasregents.org/resources/Kansas_State_Plan_for_Career_Technical_Education_2020-2023.pdf (from https://kansasregents.gov/workforce_development/perkins_grants/perkins-v); https://www.kansasregents.gov/resources/Kansas_SDPLs_Proposed_for_Public_Comment_2026-2027.pdf | PDF | curl 406 (ModSecurity). WebFetch: page read; SDPL PDF read. The plan PDF was not opened from the state host; ED's copy was read ("KANSAS STATE PLAN for CAREER TECHNICAL EDUCATION (2020-2023)") | F | A clean revisions-only case: 2020 base plus yearly SDPL tables |
| Kentucky | Kentucky State Board of Education; KDE Office of Career and Technical Education (cover) | "Perkins V Kentucky State Plan", FY2024-27 cycle; authorized representative's signature dated 2026-04-08; PDF saved 2026-06-05, 78 pp. Whether this is a new plan or a revision is UNVERIFIED (the checkbox is lost in text extraction). (S): SDPL amendments out for comment in January 2026 | Perkins-only (cover G and H: "No") | https://education.ky.gov/CTE/perkins/Documents/KY_Perkins_V_State_Plan.pdf (from https://education.ky.gov/CTE/perkins/Pages/default.aspx) | PDF | curl 403 (page and PDF, after a redirect to www.education.ky.gov). WebFetch: page read; PDF saved and read, title "Perkins V Kentucky State Plan" | F | The file name carries no year, so the URL may be overwritten by each year's submission |
| Louisiana | LCTCS Board of Supervisors (2019 cover) | "Perkins V State Plan 2020-2023 Louisiana" (LCTCS copy saved 2020-07-22) plus (S) FY24-25 updates (SDPLs, revised CLNA templates), comment 2024-04-29 to 2024-05-29. Later revisions: UNVERIFIED | Perkins-only (2024 WIOA plan lists no Perkins; no 2026 portal entry) | https://www.lctcs.edu/cte/files/documents/Louisiana%20Perkins%20V%20State%20Plan.pdf (redirects to campussuite-storage.s3.amazonaws.com); indexed page https://lctcs.edu/perkins-v | PDF, 194 pp | Plan 200 after redirect; title page read. Page: `lctcs.edu` has no DNS answer (curl and WebFetch); `www.lctcs.edu/perkins-v` is 404 | F | The base plan is F; the 2024 revisions are S only, and no consolidated current edition was found |
| Maine | Maine State Board of Education (2020 cover) | (S): "CTE - 2024 Perkins State Plan - 10.6.2025.pdf", an update of the 2020 plan for July 1, 2024 to June 30, 2028, "submitted May 17, 2024"; also a non-substantive SDPL revision ("Performance Levels for Maine's 4-Year Perkins State Plan (2024 Revision)") | Perkins-only (2024 WIOA plan lists no Perkins; no 2026 portal entry) | https://www.maine.gov/doe/learning/cte/perkinsv; https://www.maine.gov/doe/sites/maine.gov.doe/files/inline-files/CTE%20-%202024%20Perkins%20State%20Plan%20-%2010.6.2025.pdf (S) | PDF (S) | 403 to curl (page, `apps.web.maine.gov/.../stateplan`, PDF). WebFetch 403 | BLOCKED | File dated 2025-10-06 by name: probably a re-post of the 2024 update; UNVERIFIED |
| Maryland | State Board of Education for Maryland (2019 cover); MSDE | UNVERIFIED. (S): the four-year plan was approved April 2020; the MSDE page says "the 2024 State Plan was released in Winter 2024"; SDPLs for 2024-2027 posted | Perkins-only (2024 WIOA plan lists no Perkins; no 2026 portal entry) | https://marylandpublicschools.org/programs/pages/cte/perkinsv/perkins-v_general.aspx (301 to msde.maryland.gov); plan `.../programs/Documents/CTE/PerkinsV/Resources/MD_PerkinsV_4yrStatePlan.pdf` (S) | PDF (S) | 403 to curl after the redirect (page and PDF). WebFetch 403 on msde.maryland.gov | BLOCKED | Whether the 2024 document is a new plan or a revision: UNVERIFIED |
| Massachusetts | Massachusetts Board of Elementary and Secondary Education; DESE delegated (cover) | "New State Plan (FY 2024-27)" (DOCX titled "FY2024-2027 Perkins State Plan Submitted", saved 2024-06-13). The page says ED approved it "As of July 2024" and that DESE is implementing it for "SY25 – SY28" | Perkins-only (cover: "No") | https://www.doe.mass.edu/ccte/policies/perkins-v/state-plan-fy2024-2027.docx (from https://www.doe.mass.edu/ccte/policies/perkins-v/) | DOCX, about 19,000 words | 200. Cover page read | F | The page says the approval letter and plan "will be posted" on PCRN, but ED's explorer links nothing after 2020 (01 §1b). The page says both SY25–SY28 and SY26–SY28 |
| Michigan | Michigan State Board of Education (2019 cover); MDE OCTE (secondary), LEO (postsecondary) | UNVERIFIED. (S): the FY2020-23 plan approved 2020-05-28; a "StatePlan_MI_2021" portal export; an SDPL revision in 2021. No 2024 or later plan found | Perkins-only (2024 WIOA plan lists no Perkins; no 2026 portal entry) | https://www.michigan.gov/mde/services/octe/educators/funding-monitoring/perkins-v | Not read | 403 to curl (page and `michigan.gov/documents/...` PDF). WebFetch 403 | BLOCKED | The least-known current edition in part A |
| Minnesota | Minnesota State Colleges and Universities (Minnesota State), "the eligible agency for the administration of Career and Technical Education" (combined plan text; Minn. Stat. 136F.79) | Perkins part of the WIOA Combined State Plan "Minnesota PYs 2024-2027" (portal DOCX revised 2025-07-16). (S): a 2025 annual update "submitted 5-9-2025". No 2026 portal entry; DEED's WIOA page lists no 2026 modification | WIOA combined (also combined in 2020) | https://wioaplans.dol.gov/node/452011; DEED https://mn.gov/deed/gwdb/priorities/wioa/ (links the 2024-2027 combined plan PDF) | HTML per section; DOCX; PDF | Portal 200; Perkins section node 543786 holds Minnesota State's narrative. The indexed update `minnstate.edu/system/cte/2025-minnesota-state-plan-update-submitted-5-9-2025.pdf` returns 200 with an "Error 404: Page Not Found" HTML page | F | Minnesota State's CTE page links no plan |
| Mississippi | Mississippi Board of Education (2020 cover); MDE Office of Career and Technical Education | UNVERIFIED. (S): the 2020 plan (July 2020 to June 2024) plus a one-year revision for 2024-25 (board vote 2024-02-15). (S): the DOL release of 2026-05-13 names Mississippi as integrating Perkins V into its WIOA Combined State Plan | 2024 WIOA plan lists no Perkins (F); 2026 combined (S, not on the portal) | https://www.mdek12.org/OCTE | Not read | 403 to curl (179-byte body). WebFetch 403 | BLOCKED | The dol.gov release is BLOCKED (02); Mississippi and Florida are the two states it highlights (S) |
| Missouri | Missouri State Board of Education; DESE Office of College and Career Readiness (cover) | "State Plan (FY 2020-23)" (cover checkbox), re-posted as an accessible PDF under 2026/08, plus SDPL revisions: "Proposed State Determined Performance Level (SDPL)" for FY2024-FY2027 (PDF of 2026-11-06). The "Current" SDPL file is FY21-FY24, revised 2021-05-21 | Perkins-only (cover: "No"; 2024 and 2026 WIOA combined plans list no Perkins) | https://dese.mo.gov/sites/g/files/zuston521/files/media/pdf/2026/08/Perkins-V-Plan_AOD.pdf (via https://dese.mo.gov/media/pdf/Perkins-V-Plan, linked from https://dese.mo.gov/college-career-readiness/career-education/perkins-act) | PDF, 65 pp (doubled text layer) | 200. Cover read. The `/media/pdf/...` links answer 200 with an HTML landing page, not the PDF | F | DESE's "State Plan" page still describes the Perkins IV plan of 2018 |
| Montana | "Montana Board of Regents of Higher Education". Duties delegated to the Office of the Commissioner of Higher Education (cover, F) | New four-year plan, header "MONTANA MULTI-YEAR STATE PLAN 2024-2027". Cover box checked: "New State Plan (FY 2024-27)". Signed 5/9/2024. No FY2025 or FY2026 revision found | Perkins-only. Cover item F: WIOA combined "No" (F). WIOA 2024 is combined without Perkins; no 2026 node | https://www.mus.edu/Perkins/documents/state-plan-docs/2024-2027%20Montana%20Perkins%20State%20Plan%20Final.pdf (linked from https://www.mus.edu/Perkins/state-plan.html) | PDF (52 pp., Word export) | 200, `Last-Modified` 2024-07-23. Bytes are the plan: OCTAE cover page, "I. COVER PAGE … State Name: Montana" | F | The 2024 process page (`/Perkins/2024-Perkins-State-Plan.html`) does not link the plan; the committee page does. Committee page lists meetings on January 13, 2026 and before the State Workforce Innovation Board on April 27, 2026. A snippet says 2025 HB 823 gives the workforce board a role in the next plan (S) |
| Nebraska | Not read. Snippet: "The Nebraska State Board of Education is designated as the sole state agency" (S) | The page links a file named `Nebraska-Perkins-V-State-Plan_UPDATED_May-2024.pdf`. The file did not load, so its edition is UNVERIFIED. Local applications are labelled "2024-2028" (S) | Perkins-only. WIOA 2024 is combined without Perkins; no 2026 node (F) | Page: https://www.education.ne.gov/nce/perkins-v-state-plan/. Linked file: https://www.education.ne.gov/wp-content/uploads/2024/09/Nebraska-Perkins-V-State-Plan_UPDATED_May-2024.pdf | PDF (per link) | Page 200. Plan link: 301 to `/?dest=wp-content…` then 404, for curl and for WebFetch. The `cdn.education.ne.gov` path redirects to the same 404 | F (page only) | Broken official link. Plan text not read |
| Nevada | Not named on the pages read. The plan calls the Nevada Department of Education "the designee for the eligible agency" (F) | New four-year plan: "Nevada's State Plan … Effective: July 1, 2024, through June 30, 2028". "Approved by the Nevada State Board of Education on March 27, 2024". No later revision posted | Perkins-only. WIOA 2024 and 2026 are both Unified plans (F) | https://webapp-strapi-paas-prod-nde-001.azurewebsites.net/uploads/2024_nevada_perkins_v_four_year_state_plan_f94aed29bb.pdf (linked from https://doe.nv.gov/offices/craleo/cte/perkins-v) | PDF (69 pp.) | Page 200; plan 200, `Last-Modified` 2024-07-29. Bytes are the plan (title page read) | F | NDE's file store is an Azure-hosted CMS, not a `nv.gov` host. A second copy (`a_2024_…_41c6628b39.pdf`) appears in search (S) |
| New Hampshire | UNVERIFIED | UNVERIFIED. Snippets show FY24 SDPLs on `education.nh.gov` and a "NEW HAMPSHIRE STATE PLAN 2020-2023" copy on `carsey.unh.edu` (S) | Perkins-only. WIOA 2024 and 2026 are combined without Perkins (F). A snippet says the state's own 2024-2027 WIOA PDF lists Perkins as a partner (S). The portal's selection does not | https://www.education.nh.gov/who-we-are/division-of-learner-support/bureau-of-career-development/perkins-v | Unknown | 403 "Access Denied" (Akamai) to curl; 403 to WebFetch | BLOCKED | |
| New Jersey | Not named on the cover. Issuer: "New Jersey State Department of Education", Office of Career Readiness (F) | 2020 base plan, "Perkins V Plan … Updated April 2020", plus annual SDPL revisions. The FY26 SDPL table is posted. A revisions page proposes SDPLs for PY 2026-2027 under "(Option 2)", due April 30, 2026 | Perkins-only. WIOA 2024 is combined without Perkins; no 2026 node (F) | https://www.nj.gov/education/cte/perkins/docs/FinalPerkinsVStatePlan_April2020.pdf; https://www.nj.gov/education/cte/perkins/docs/NJ%20FY26%20SDPLTargetpage.docx; https://www.nj.gov/education/cte/perkins/publiccomment.shtml | PDF (138 pp.) + DOCX + HTML | Perkins index page 200; plan 200 (cover read; `Last-Modified` 2021-03-04); SDPL DOCX 200 (an SDPL table, created 2025-07-09); revisions page 200 | F | A plain case of base plan plus revisions: the narrative in force is the 2020 text |
| New Mexico | UNVERIFIED. The PED College and Career Readiness Bureau administers CTE (S) | UNVERIFIED. The snippet's file name is `NM-Perkins-V-4-Year-State-Plan_2024-2028_FinalApproved_9.23.24.pdf` (S). Snippets also mention an SDPL revision after OCTAE feedback (S) | Perkins-only. WIOA 2024 is combined without Perkins; no 2026 node (F) | https://webnew.ped.state.nm.us/wp-content/uploads/2024/09/NM-Perkins-V-4-Year-State-Plan_2024-2028_FinalApproved_9.23.24.pdf (S) | PDF (per snippet) | Host unreachable. curl connect timeout after 143 s (twice); WebFetch `ECONNREFUSED`. No bot challenge was seen | S | Possibly an outage. Retry before marking it blocked |
| New York | UNVERIFIED | UNVERIFIED. Snippets show the 2020-21 to 2023-24 plan, then a "New York State Perkins V Plan: 2025 Revised Edition" set for submission "no later than May 1, 2025", and a file named `final-revised-perkins-v-new-york-states-four-year-plan.pdf` (S) | Perkins-only. WIOA 2024 is combined without Perkins; no 2026 node (F) | https://www.nysed.gov/career-technical-education/perkins-overview (S) | PDF (per snippet) | TLS failure. curl: "unable to get local issuer certificate"; WebFetch: "unable to verify the first certificate". Same on `www.regents.nysed.gov` | S | Not a refusal: the server sends an incomplete certificate chain. Certificate checks were not turned off |
| North Carolina | UNVERIFIED | UNVERIFIED. A DPI release of 2024-01-31 says "A new State Plan must be established for the second four-year cycle beginning with the 2024-2025 school year" and proposes SDPLs (F). No plan document located | Perkins-only. WIOA 2024 is a Unified plan; no 2026 node (F) | https://www.dpi.nc.gov/news/press-releases/2024/01/31/public-comments-proposed-update-career-and-technical-education-cte-state-determined-levels (release only) | — | DPI CTE page 200, no plan link; release 200 | UNVERIFIED | Snippets point to a March 2020 plan on `ncperkins.org` (S, not opened) |
| North Dakota | "ND State Board for Career and Technical Education" (cover, F) | 2020 base plan (cover: "Date Governor was sent State Plan for signature: 01/16/2020"). 2024 SDPL revision for FY2025-FY2028 (F). FY2026 annual revision: "PERKINS V STATE PLAN FOR YEAR 1 FY 2026 (July 1, 2026 – September 30, 2027) REVIEW FORM". Each of the eight parts is marked approved by an ED reviewer on 04/16/2026; the branch-chief and division-director lines are blank. Rendered cover: "Annual Revisions, covering PY 2026-27 – Narrative Items" selected | Perkins-only. Cover item G "No" (rendered). WIOA 2024 and 2026 are Unified (F) | https://www.cte.nd.gov/sites/www/files/documents/Perkins/ND_State_Perkins_Plan.pdf (linked from https://www.cte.nd.gov/PerkinsStatePlan) | PDF (43 pp., Perkins portal export, PDFsharp) | Page 200 (301 from `/node/145`); plan 200, `Last-Modified` 2026-05-19, review form and cover read; SDPL PDF 200; 2024 release 200 | F | The only part-B state found posting the FY2026 portal export with ED's review dates. A model for the federal record (see Oregon section) |
| Ohio | Not read. The SDPL notice is issued by the Ohio Department of Education and Workforce "along with the Ohio Department of Higher Education" (F) | "Ohio Perkins V Plan 2024" (state PDF) plus PY 2025-2026 SDPL annual revisions. Also the Perkins section of "Ohio PYs 2024-2027" and "Ohio PYs 2026-2027 (Mod)" on the WIOA portal | WIOA combined (Perkins) in 2024 and 2026 (F) | https://education.ohio.gov/getattachment/Topics/Career-Tech/CTE-Data-and-Accountability/Perkins-V-State-Plan/Ohio-Perkins-V-Plan.pdf.aspx?lang=en-US; https://wioaplans.dol.gov/node/452076; https://wioaplans.dol.gov/node/585361 | PDF (104 pp.) + HTML (portal) | Page 200; plan 200 (title read; created 2024-03-27, `Last-Modified` 2025-04-16); SDPL notice 200; both portal nodes 200 | F | The state PDF still mentions hearings on the "four-year (FY2020-2023)" plan. Which text is authoritative, the state PDF or the portal section, is a question for the owner |
| Oklahoma | Not read in this pass. 02: a standalone CTE agency (CareerTech) with its own board | Latest found: the Perkins section of "Oklahoma PYs 2026-2027 (Mod)" on the WIOA portal. Its 2024 WIOA plan did not include Perkins. The 2024-25 standalone plan was not found (02) | WIOA combined (Perkins), new in 2026 (F) | https://wioaplans.dol.gov/node/585366 | HTML (portal) | Portal node 200. CareerTech Perkins page 200 with no plan link | F | 02 found the agency's indexed plan URL returns 404. Treat the portal as the only copy found |
| Oregon | Oregon Department of Education (04 §4, F) | "2024-2028 Adopted CTE State Plan", a new four-year plan. ODE page: adopted by the State Board "on April 18, 2024" and "by … OCTAE on July 1, 2024". No FY2025 or FY2026 revision posted | Perkins-only. WIOA 2024 is combined without Perkins; no 2026 node (F) | https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/CTE%20State%20Plan%202024-28.docx (page: https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Oregon-CTE-State-Plan.aspx) | DOCX + 10 appendix DOCX | Page 200, same links as in 04. Plan DOCX read in 04 (F), not re-read | F | Federal record: see the next section |
| Pennsylvania | "The Pennsylvania State Board for Career and Technical Education" (plan text, F) | State site: "Pennsylvania 4-Year State Plan March 2020". Latest found: the Perkins section of the WIOA "Pennsylvania PYs 2024-2027" combined plan. No 2026 node on the portal | WIOA combined (Perkins) (F) | https://wioaplans.dol.gov/node/452096; https://www.pa.gov/content/dam/copapwp-pagov/en/education/documents/instruction/career-and-technical-education/perkins/pennsylvania%20perkins%20v%204%20-year%20plan.pdf | HTML (portal) + PDF (116 pp.) | Portal 200. PDE page 200 after three 301s. PDF 200 (cover read; `Last-Modified` 2024-07-25) | F | The state page's "4-Year State Plan" is the 2020 edition. A snippet shows 2024 SDPL changes approved by the State Board (S) |
| Puerto Rico | UNVERIFIED | UNVERIFIED. No current plan found. Snippets show only the FY2019-23 draft and a 2020-06-30 ED approval letter on a 2020 transition-report site (S) | Perkins-only. WIOA 2024 and 2026 are Unified (F) | — | — | No plan URL found | UNVERIFIED | ED's S3 copy `PR_2020_State_Plan.pdf` answered 200 in 02's sweep |
| Rhode Island | UNVERIFIED | Latest found: the Perkins section of the WIOA "Rhode Island PYs 2024-2027" combined plan. No 2026 node. A snippet names a state file "RI Perkins V State Plan v18 FINAL APPROVED_FY22 Modification" (S) | WIOA combined (Perkins) (F) | https://wioaplans.dol.gov/node/452106 | HTML (portal) | Portal 200. `ride.ri.gov/CTE`: 403 "Just a moment..." (Cloudflare challenge) to curl. WebFetch not tried | F | State site blocked; the portal copy is the only one read |
| South Carolina | Not named on the pages read. Issuer: South Carolina Department of Education (F) | "Perkins V State Plan Annual Revision 2026", April 2026, OMB 1830-0029, sections A-D plus budget form. Base plan UNVERIFIED (ED's S3 holds the 2020 plan, 02) | Perkins-only. WIOA 2024 is combined without Perkins; no 2026 node (F). A snippet says the state's WIOA PDF lists Perkins as a partner (S); the portal does not | https://www.ed.sc.gov/instruction/career-and-technical-education/cte-administration/perkins-v/perkins-v-state-plan/ | PDF (24 pp.) | curl: 200 with a 247-byte "Request Rejected" page (not the plan). WebFetch: the same URL returned the PDF (title page read; created 2026-05-04) | F | The 200 from curl is a refusal. Only the second client got the plan |
| South Dakota | Not read. Author: SD Department of Education (F) | 2020 base "approved in May 2020". "Non-substantive updates … in May 2024": "South Dakota … State Plan under Perkins V … May 10, 2024". Latest: the Perkins section of "South Dakota PYs 2026-2027 (Mod)" | WIOA combined (Perkins), new in 2026 (F). WIOA 2024 did not include Perkins | https://doe.sd.gov/CTE/documents/StatePlan-24.pdf (page: https://doe.sd.gov/CTE/PerkinsV.aspx); https://wioaplans.dol.gov/node/585401 | PDF (56 pp.) + HTML (portal) | Page 200; PDF 200 (title read; `Last-Modified` 2024-05-10); portal 200 | F | The state labour department also posts `wioa_sd_combined_state_plan_2026.pdf` (S) |
| Tennessee | UNVERIFIED. Snippet: TDOE "in partnership with TBR" (S) | UNVERIFIED. Snippets show a draft `FY24_Perkins_V_State_Plan_2-2.pdf` (comment January 29 to March 29, 2024; "revised … for 2024-2028") (S) | Perkins-only. WIOA 2024 is combined without Perkins; no 2026 node (F) | https://www.tn.gov/content/dam/tn/education/ccte/FY24_Perkins_V_State_Plan_2-2.pdf (S) | PDF (per snippet) | `tn.gov` CTE page: 403 to curl and to WebFetch | BLOCKED | |
| Texas | "Texas Education Agency" (cover item B, F) | "TEXAS STATE PLAN … (PERKINS V) 2024-2028". Rendered cover: "New State Plan (FY2024-27)" selected. The page labels it "Perkins V State Plan 2024-2028 (Updated Oct 2024)". Latest: the Perkins section of "Texas PYs 2026-2027 (Mod)" | 2024 plan standalone (cover F: "No"). WIOA combined (Perkins) from 2026 (F) | https://tea.texas.gov/student-readiness-and-high-school/college-career-and-military-prep/career-and-technical-education/perkins-state-plan-2024.pdf; https://wioaplans.dol.gov/node/585411 | PDF (231 pp.) + HTML (portal) | Page 200 (301); PDF 200 (cover read; created 2024-07-03, `Last-Modified` 2026-05-24); portal 200 | F | The plan is labelled 2024-2028 but the box reads FY2024-27 (Patterns, item 4) |
| Utah | "The Utah State Board of Education (USBE) is designated as the eligible agency" (F) | 2020 base: "Submitted: April 2020 Updated: Performance Targets 2024". "The plan submitted in May 2024 will be a continuation of the state plan with no substantive changes." Latest: the Perkins section of "Utah PYs 2026-2027 (Mod)" | WIOA combined (Perkins), new in 2026 (F). WIOA 2024 did not include Perkins | https://www.schools.utah.gov/cte/_cte/perkins/PerkinsVPlan.pdf (page: https://schools.utah.gov/cte/perkinsv); https://wioaplans.dol.gov/node/585416 | PDF (69 pp.) + HTML (portal) | Page 200; PDF 200 (title read; PDF modified 2025-10-28, `Last-Modified` 2026-09-09); portal 200 | F | The state PDF has been edited in place since 2020 under one URL |
| Vermont | UNVERIFIED. Agency of Education administers CTE (S) | UNVERIFIED. Snippets: proposed revisions to update the SDPLs, comment March 1 to April 1, 2024 (S) | Perkins-only. WIOA 2024 is combined without Perkins; no 2026 node (F) | https://education.vermont.gov/documents/perkins-v-state-plan-public-comment-2024 (S) | Unknown | 403 (CloudFront) to curl; 403 to WebFetch | BLOCKED | |
| Virginia | UNVERIFIED | Latest found: the Perkins section of the WIOA "Virginia PYs 2024-2027" combined plan. No 2026 node. Snippets show an April 2025 public-comment notice on the "Perkins V Four-Year State Plan" (CTE memo 274-25) (S) | WIOA combined (Perkins) (F) | https://wioaplans.dol.gov/node/452146 (Perkins section: https://wioaplans.dol.gov/node/543921) | HTML (portal) | Portal plan and Perkins section 200 (section title "Virginia PYs 2024-2027 - Perkins Career and Technical Education Program - Plan Development and Consultation"). `doe.virginia.gov`: 403 "Access Denied" (Akamai) to curl. WebFetch not tried | F | |
| Washington | Workforce Training and Education Coordinating Board (02, F) | 2020 combined base; SDPL-only revisions for FY2024 and FY2025 (02). Latest: "Perkins V State Plan Program Year 2026-2027 Washington August 2026", headed "2026-27 Perkins State Plan submitted under the federal WIOA Combined State Plan". Board page: "The 2026 Perkins State Plan was approved by the Office of Career and Technical Education" | WIOA combined (Perkins) in 2024 and 2026 (F) | https://wtb.wa.gov/wp-content/uploads/2026/08/26.27-State-Plan-formatted-8.25.26.pdf (page: https://wtb.wa.gov/about-us/carl-perkins-cte/); https://wioaplans.dol.gov/node/585436 | PDF (76 pp.) + HTML (portal) | Page 200 (301); PDF 200 (title read; `Last-Modified` 2026-08-31); portal 200 | F | The state posts both the federal export (2025) and a formatted 2026-27 plan |
| West Virginia | S: the 2020 plan names the "West Virginia Council for Community and Technical College Education" | UNVERIFIED. No plan after 2020 found | Perkins-only. WIOA 2024 and 2026 are combined without Perkins (F) | — | — | `wvctcs.org/perkins` 302 to the `wvctcs.edu` home page (200), which has no plan link | UNVERIFIED | ED's S3 copy `WV_2020_State_Plan.pdf` answered 200 in 02's sweep |
| Wisconsin | "Wisconsin Technical College System Board" (cover, F) | 2024 plan (S: signed May 3, 2024, posted on DPI). Latest: an April 2026 submission with the cover box "X State Plan Revisions", signed 4/21/2026. The PDF's internal title is "Final Perkins V 2024 State of Wisconsin Plan" | Perkins-only. Cover "X No" for WIOA (F). WIOA 2024 is combined without Perkins; no 2026 node | https://www.wtcsystem.edu/assets/Perkins-V-State-of-Wisconsin-Plan-April-2026.pdf (page: https://www.wtcsystem.edu/impact/priorities/perkins-state-plan/) | PDF (91 pp.) | Page 200; PDF 200 (cover read; `Last-Modified` 2026-06-16) | F | Hosted by the eligible agency (WTCS), not DPI |
| Wyoming | Not named on the pages read. The State Board of Career and Technical Education reviewed the plan (F) | 2024 plan with "substantial changes … in 2024" (narrative, sections A to C). The file at the 2024 URL was regenerated on 2026-01-22. FY2026 SDPL update: "WDE Seeks Public Comment on 2026 WY State Performance Indicators for CTE" (March 9, 2026; comment March 12 to April 11) | Perkins-only. WIOA 2024 and 2026 are Unified (F) | https://edu.wyoming.gov/wp-content/uploads/2024/07/Perkins-V-State-Plan.pdf; https://edu.wyoming.gov/wde-seeks-public-comment-on-2026-wy-state-performance-indicators-for-cte/ | PDF (15 pp., InDesign) + HTML | PDF 200 (first page read; `Last-Modified` 2026-01-22); notice 200 | F | The proposed 2026 goals sit on Google Drive (linked, not opened). A 15-page narrative is short for a full plan; whether assurances and budget are posted elsewhere is UNVERIFIED |
| Guam | S: Guam Community College is "the State Agency for Career and Technical Education" (GCC Board Policy 325) | UNVERIFIED. The latest state plan seen on GCC's site is a 2008-2013 five-year plan (S) | Not in WIOA: the 2024 plan is combined without Perkins; no 2026 node (F). May take Perkins through the insular consolidated grant (S; see Patterns, item 8) | — | — | No plan URL found | UNVERIFIED | Perkins V sec. 115 grants Guam $660,000 (F) |
| U.S. Virgin Islands | UNVERIFIED. Snippet: the territory's CTE board is "the fiduciary for all federal funds" for CTE (S) | UNVERIFIED | Not in WIOA: 2024 is a Unified plan; no 2026 node (F) | — | — | No plan URL found | UNVERIFIED | An outlying area under Perkins V sec. 3(34), but not one of the four sec. 115 grantees (F). 02: ED's explorer lists VI with no plan file |
| American Samoa | UNVERIFIED. The 2026 WIOA modification says "AS-DCTE is the primary entity responsible for … postsecondary career and technical educational activities" (F) | UNVERIFIED | Not in WIOA. The 2026 modification states "This is a unified plan" with Perkins marked "No" (F). The 2024 portal node is inconsistent (Patterns, item 7) | — | — | `americansamoa.gov` WIOA 2026 modification PDF 200 (301 pp., `Last-Modified` 2026-04-21); portal nodes 200 | UNVERIFIED | Sec. 115 grants American Samoa $350,000 (F) |
| Northern Mariana Islands | UNVERIFIED | UNVERIFIED | Not in WIOA: 2024 is a Unified plan; no 2026 node (F) | — | — | No plan URL found | UNVERIFIED | Sec. 115 grants the CNMI $350,000 (F) |
| Republic of Palau | UNVERIFIED | UNVERIFIED | Not in WIOA: 2024 is a Unified plan; no 2026 node (F) | — | — | No plan URL found | UNVERIFIED | Sec. 115: $160,000, which ends once Palau enters a Compact extension agreement unless that agreement provides otherwise (F). Whether Palau still receives Perkins funds is UNVERIFIED |

Part B table notes:

Outlying areas file Perkins plans in law. Perkins V defines "outlying area" as "the United States Virgin Islands, Guam,
American Samoa, the Commonwealth of the Northern Mariana Islands, and the Republic of Palau" (sec. 3(34)). It
defines "State" to include "each outlying area" (sec. 3(49)) [COMPS-3096] (F). No outlying area's current Perkins
plan was found published.

## Oregon's federal record (part B)

| Item | Finding | Evidence |
|---|---|---|
| Approval of the 2024-2028 plan | **Not found.** ODE states only that the plan "was adopted by the U.S. Department of Education's Office of Career Technical and Adult Education (OCTAE) on July 1, 2024" (State Plan page and Perkins V page). No letter is linked from ODE's State Plan, Perkins V or Grant Awards pages | F (pages) |
| ED's file store | HEAD requests to `s3.amazonaws.com/PCRN/docs/stateplan/` for `OR_2024_State_Plan_Approval.pdf`, `OR_2024_Approval.pdf`, `OR_2025_State_Plan.pdf`, `OR_2026_State_Plan.pdf` and `OR_2026_State_Plan_Approval.pdf` all returned 404. So did `NV_2024_State_Plan.pdf` as a control. 04 had found `OR_2024_State_Plan.pdf` 404. These names are guesses: ED's explorer code links only 2019, 2020 and RI 2022 names (02) | F (404s) |
| ODE news release | ODE's "Oregon CTE Plan Approved by USED" PDF is the **May 29, 2020** release on the 2020 plan ("approved today by the U.S. Department of Education"), not a 2024 approval. Its `Last-Modified` is 2026-04-07 | F |
| OCTAE announcements | `octae.ed.gov/announcements` lists no plan approvals. The FY2026 instructions page names no approved states | F |
| FY2026 submission or revision | **Not found.** Program Memorandum 26-2 required every state to file a new plan or revisions by April 30, 2026 (02, F). Oregon has no 2026 WIOA node, and its 2024 WIOA plan does not include Perkins (F). Oregon's FY2026 filing would therefore have gone only through the Perkins State Plan Portal (`perkins.ed.gov`, which needs a log-on). ODE's pages show 2025-2026 preliminary awards and nothing for 2026-27. The workforce board's copy `2024-2027 CTE State Plan.docx` returns 404 | F (absence on pages read) |
| What the record looks like elsewhere | North Dakota posts its FY2026 portal export, which carries ED's review form with each part marked approved on 04/16/2026 (F). Washington's board says its 2026 plan "was approved" (F). Oregon has posted neither kind of document | F |

**Route for the owner:** ask ODE's CTE office, or file a public-records request, for (1) OCTAE's 2024 approval
letter or e-mail and (2) the FY2026 Perkins State Plan Portal submission with its review form. If ODE does not
hold them, ask ED for the same under FOIA. A search on the HECC Commission's and the State Board's 2026 agendas was
not done in this pass.

## Patterns

### Part A (Alabama to Missouri)

**Where plans live.** 20 of the 26 rows were resolved to a document (F).

- In 4 states the current plan is published only as the Perkins section of a WIOA combined plan on DOL's portal:
  Alabama, Delaware, Georgia and Minnesota. Their eligible-agency sites link no plan.
- Idaho has both: a 2024 standalone plan on its own site and a 2026 Perkins section in the portal's combined plan.
- Florida's 2026 combined plan is posted by its state workforce board (CareerSource Florida). It is not yet on the
  portal, and FLDOE's site is BLOCKED.
- The other 20 are on the eligible agency's own site, 14 fetched and 6 BLOCKED (AZ, AR, ME, MD, MI, MS).
- Formats of the documents read: 14 PDF (Florida's included), 2 DOCX (CA, MA), and the portal's per-section HTML
  with DOCX downloads for 2024 (none for 2026 modifications so far).
- Nothing current is on ED's site (01 §1b, 02 §2.2). Massachusetts' page still says its approved plan "will be
  posted" on PCRN.

**Hosting is unstable.** Six states have moved or broken their own links since 2024:

- Colorado moved hosts (coloradostateplan.com to cteincolorado.org).
- Hawaii's CTE site moved from hawaii.edu to hawaiip20.org.
- Idaho re-posted its plan under a new path; the indexed path is 404.
- Louisiana's indexed page is unreachable (no DNS answer for the apex domain; 404 on www).
- Illinois' ICCB links its plan to a personal SharePoint (401).
- Minnesota State's update PDF is a soft 404.

Missouri and Minnesota show why an identity check is needed: their URLs return 200 for things that are not the plan.

**Edition and revision practice.** The FY 2024 choice (02 §2.1) splits part A roughly in half.

| Choice | States | Count |
|---|---|---|
| New plan, 2024 | CA, CO, DC, ID, IL, IN, MA | 7 |
| New plan, 2025 | HI, IA, AR | 3 |
| New plan, 2026 | CT | 1 |
| New plan, uncertain cycle | KY (FY2024-27 cycle, document signed 2026) | 1 |
| 2020 base plan plus revisions | AK, KS, LA, MO | 4 |
| 2020 base plan plus revisions (S) | ME, MS, MI, MD | 4 |
| New plan reported, document unread (BLOCKED) | AZ (2025) | 1 |
| Combined-plan states | AL, DE, GA, MN | 4 |
| Combined-plan states, 2026 | FL (a revised 2020-based plan until 2026) | 1 |

Notes on the table:

- Arkansas' 2025 plan is F from board minutes; the plan file itself was not read.
- A "2020 base plus revisions" state rarely publishes a consolidated edition. Kansas and Missouri post the 2020 plan
  next to separate SDPL tables. Alaska posts a 4-page revision notice. Missouri's "current" SDPL file is from 2021
  while its proposed FY2024-27 levels went up in November 2026.
- Even new plans carry state-chosen periods: "2024-2028", "SFY 2025-28", "2025-2029", "2026-2029", "SY25–SY28".
  Several posted files are drafts or pre-signature copies (California's "TBD" signature, Colorado's "Draft-Plan-Edits"
  file name, Indiana's duplicate March copy).
- The corpus should record the file as posted, and its own edition label, rather than infer approval.

**Combined plans.**

- Six part-A states have the Perkins plan inside a WIOA combined plan as of this sweep: AL, DE and MN (combined since
  2020), GA (from 2024), ID (from the 2026 modification) and FL (from 2026, state-posted).
- Arkansas has drafted a 2026 combined modification (F). Mississippi is named in the DOL release (S).
- Indiana left the combined route in 2024, when the eligible agency moved to the Commission for Higher Education.
- Of the 10 part-A states with a 2026 modification on the portal, 3 include Perkins (AL, DE, ID). KS and MO filed
  combined plans without Perkins. AZ, CT, HI, IN and IA show a blank plan-type field.
- **The portal's partner-program list is not a reliable flag.** California, DC and Illinois 2024 plans list Perkins
  V among "Partner Program(s)", but have no Perkins program-specific section. Each state's own plan says it is not
  combined (CA and DC covers: "No"; Illinois: WIOA Unified Plan filed separately). Use the Perkins section as the test.

### Part B (Montana to Wyoming, outlying areas)

1. **Three publishing routes.** Of the 31 jurisdictions, the current plan text was found:
   - on the state's site only: 9 (MT, NE, NV, NJ, ND, OR, SC, WI, WY; NE's link is broken);
   - on both the state's site and the WIOA portal: 6 (OH, PA, SD, TX, UT, WA);
   - on the WIOA portal only: 3 (OK, RI, VA; RI and VA because their state sites refused the fetch);
   - not reachable, with the state site named only by snippet: 5 (NH, NM, NY, TN, VT);
   - not located: 8 (NC, PR, WV and the five outlying areas).
2. **WIOA combined plans with Perkins are growing.** Nine of the 27 part-B jurisdictions outside the outlying areas (26
   states and Puerto Rico) include Perkins in a WIOA combined plan: OH, PA, RI, VA, WA (2024) and OK, SD, TX, UT (new in 2026). OH and WA also have 2026
   modifications with Perkins. PA, RI and VA have no 2026 node on the portal as of 2026-11-19. None of the five
   outlying areas includes Perkins in its WIOA plan.
3. **A plan is a chain, not a file.** ND is a 2020 base plus a 2024 SDPL revision plus a FY2026 narrative
   revision. NJ is a 2020 base plus annual SDPLs. UT and SD are 2020 bases with 2024 updates and a 2026 WIOA
   section. WI and SC posted 2026 revision documents. WY posted a 2026 SDPL update. TX moved from a standalone 2024
   plan to a 2026 WIOA section. Each link in a chain is a separate document with its own date.
4. **Edition labels disagree.** The same cycle is called "2024-2027" (MT, WIOA), "FY 2024-27" (the federal
   checkbox, also on TX's cover) and "2024-2028" or "July 1, 2024, through June 30, 2028" (NV, TX title, OR).
   Record the dates printed on the cover, not the label.
5. **URLs and file dates are not edition dates.** WY's file sits under a `2024/07` upload path but was created on
   2026-01-22. UT's PDF has been edited in place since 2020. NE's link points to a `2024/09` path that 404s. Record
   `Last-Modified` and the title page.
6. **Federal portal exports lose meaning in text.** The ND export (PDFsharp) drops its radio-button states in
   text extraction. They were read only by rendering the page. A pipeline that ingests these files needs that
   step, or it will misreport the submission type.
7. **The WIOA partner block can mislead.** American Samoa's 2024 node is headed "Unified Plan", but its partner
   block prints the Perkins line, and it has no Perkins section VII. Snippets for NH and SC say the states' own
   WIOA PDFs "list" Perkins as a partner, which the portal's selection does not show. These documents print the
   whole option list. Section VII is the test. The 2026 nodes have no download file yet, only HTML; the 2024
   entries list DOCX downloads (not opened).
8. **The outlying areas may not file separate plans at all.** Perkins V treats them as States (F). 48 U.S.C.
   1469a lets ED consolidate grants to the Virgin Islands, Guam, American Samoa and the CNMI [USC48-1469a] (F).
   Snippets say the Perkins basic state grant is one of the programs consolidated in the insular-area Consolidated
   Grant (S; `oese.ed.gov` returned 403). If so, their Perkins "plan" may be part of a Consolidated Grant
   application, not a Perkins plan. That was not verified.

## Access problems and gaps

### Part A (Alabama to Missouri)

| Item | Status |
|---|---|
| Arizona (azed.gov, azsbe.az.gov) | **BLOCKED**: Cloudflare challenge (403) to curl and WebFetch. Edition known only from snippets, which disagree (2024-27, 2025-28, 2026-28) |
| Arkansas DCTE (dcte.ade.arkansas.gov) | **BLOCKED** by TLS: incomplete certificate chain on both clients. Not worked around (no `-k`, no manual intermediate). Facts come from the ADE memo host and the workforce board packet |
| Maine (maine.gov, apps.web.maine.gov) | **BLOCKED**: 403 to both clients, pages and PDFs |
| Maryland (msde.maryland.gov) | **BLOCKED**: 403 to both clients after the 301 from marylandpublicschools.org |
| Michigan (michigan.gov) | **BLOCKED**: 403 to both clients, pages and `/documents/` PDFs. No post-2020 Michigan plan was seen even in snippets |
| Mississippi (mdek12.org) | **BLOCKED**: 403 to both clients |
| Florida (fldoe.org) | **BLOCKED** (Akamai 403), as in 02. `cdn.fldoe.org` and `origin.fldoe.org` appear in search results; using them to get past the CDN block is a policy call (02 §6 q3) and was not tried |
| Delaware DOE (education.delaware.gov) | 403 to both clients; the plan itself was read from the WIOA portal |
| Alaska (education.alaska.gov) | curl gets a 200 F5 "Request Rejected" page; WebFetch is served. A crawler that trusts a 200 would store the rejection page |
| Kentucky (education.ky.gov) | curl 403; WebFetch served. Kansas (kansasregents.gov): curl 406 (ModSecurity); WebFetch served. Their content signals and terms were not read |
| Louisiana (lctcs.edu) | The indexed Perkins page is unreachable; the 2024 revisions are S only |
| Illinois ICCB plan link | 401 (personal SharePoint). ISBE's copy is the working source |
| 2026 WIOA modifications | Not yet on the portal for AR, FL, GA, MN or MS, all of which are combined or reported as combining. Approval status of every 2026 modification on the portal (AL, DE, ID) is not shown. The DOL release that lists the 21 combined states is BLOCKED (02), so the 2026 combined set for part A is incomplete |
| Approval letters | None of the 2024-2026 approval letters for part-A states was found online. "Approved" statements come from state pages (MA, IN, CT link text) or snippets (IL, IN). ED's explorer links only 2020 letters |
| Submission type for KY and CO | Kentucky's new-plan or revision checkbox and Colorado's plan years are not legible in the posted files |
| WIOA portal JSON map | The home page's embedded plan map was used to find the nodes. It is public page data, not the gated search. Whether the portal's terms allow bulk retrieval was not read |
| Eligible agencies from 2019 or 2020 covers | AL, AK, AZ, AR, FL, KS, LA, ME, MD, MI, MS. These may have changed since; Indiana's did, in 2023 |

### Part B (Montana to Wyoming, outlying areas)

| Item | Status |
|---|---|
| `education.nh.gov` (NH) | **BLOCKED**: 403 "Access Denied" (Akamai) to curl and 403 to WebFetch |
| `tn.gov` (TN) | **BLOCKED**: 403 to curl and to WebFetch |
| `education.vermont.gov` (VT) | **BLOCKED**: 403 (CloudFront) to curl and to WebFetch |
| `ride.ri.gov` (RI) | Cloudflare "Just a moment..." challenge (403) to curl. WebFetch was not tried. The plan was read on the WIOA portal instead |
| `doe.virginia.gov` (VA) | 403 "Access Denied" (Akamai) to curl. WebFetch was not tried. The plan was read on the WIOA portal instead |
| `ed.sc.gov` (SC) | curl got HTTP 200 carrying a "Request Rejected" page; WebFetch got the PDF. An example of a 200 that is not the document |
| `news.mt.gov`, `oese.ed.gov` | "Request Rejected" (200) and 403 respectively; leads not followed |
| `www.nysed.gov`, `www.regents.nysed.gov` (NY) | TLS chain incomplete; both clients refuse the certificate. Certificate checks were not disabled. NY's current plan is S only |
| `webnew.ped.state.nm.us` (NM) | Unreachable: curl timeouts (two tries), WebFetch connection refused. NM is S only |
| Nebraska plan link | Broken official link (301 to a 404) for both clients |
| Not located | Current plans for NC, PR and WV, and for all five outlying areas |
| Eligible agency | Read on the cover or in the plan for MT, ND, PA, TX, UT and WI, and taken from 02/04 for OK, OR and WA. Not read for the rest (marked in the table) |
| WIOA 2026 status | The portal shows 2026 nodes, but approval of the 2026 modifications was not checked. PA, RI and VA 2026 modifications are absent from the portal, and whether they keep Perkins is UNVERIFIED |
| Not opened | WIOA portal DOCX downloads; WY's 2026 goals (Google Drive); SD's DLR 2026 combined plan PDF; NH, SC state WIOA PDFs; HECC and Oregon State Board 2026 agendas |
| Oregon | 2024 approval letter and FY2026 submission not found (section above) |

## Sources

### Part A (Alabama to Missouri)

All fetched 2026-11-19 unless marked (S). The plan URLs are in the main table.

| Key | URL |
|---|---|
| WIOA-HOME | https://wioaplans.dol.gov/ (plan map in `drupalSettings`); node pages `https://wioaplans.dol.gov/node/{id}` for the 2024 nodes 451886-452021 and the 2026 nodes listed in the table |
| WIOA-PERKINS-SEC | Perkins "Plan Development and Consultation" nodes: AL 543661 and 688056; DE 543701 and 688096; GA 543716; MN 543786; ID 688126 |
| ED-2019/2020 covers | `https://s3.amazonaws.com/PCRN/docs/stateplan/{ST}_2020_State_Plan.pdf` for AK, AZ, AR, FL, KS, ME, MD, MI, MS, CO; `{ST}_2019_State_Plan.pdf` for AL, KS, MD, FL, LA, MI |
| AR-MEMO | https://adecm.ade.arkansas.gov/ViewApprovedMemo.aspx?Id=5602 (CTE-24-006, 2024-04-24) |
| AR-AWDB | https://dws.arkansas.gov/wp-content/uploads/AWDB-Full-Board-Meeting-Packet-5-21-26-Special-Called-Meeting.pdf |
| FL-CSF | https://careersourceflorida.com/about-us/reports-and-publications/; https://careersourceflorida.com/wp-content/uploads/2026/05/2026-WIOA-Exec-Summary.pdf |
| FL-RFA (S) | https://www.fldoe.org/file/20830/2526-Secondary-RFA.docx; https://cdn.fldoe.org/file/20911/27B004SecondaryRFA.docx |
| AZ (S) | https://www.azed.gov/sites/default/files/2025/05/2025-2028-Perkins-Plan-Final.pdf; https://azed.gov/sites/default/files/2025/02/2024-2027-Perkins-Plan-Final-Public-Comment-Version.pdf; https://azsbe.az.gov/sites/default/files/2025-05/Highlights%20of%20Recent%20State%20Board%20Action%20April%2028%2C%202025.pdf; https://azsbe.az.gov/sites/default/files/2025-04/04-28-2025%20Agenda%20v1.pdf |
| ME (S) | https://www.maine.gov/doe/sites/maine.gov.doe/files/inline-files/CTE%20-%202024%20Perkins%20State%20Plan%20-%2010.6.2025.pdf; https://apps.web.maine.gov/doe/learning/cte/perkinsv/stateplan |
| MD (S) | https://marylandpublicschools.org/programs/pages/cte/perkinsv/perkins-v_general.aspx; https://www.marylandpublicschools.org/programs/Documents/CTE/PerkinsV/Resources/State-Determined-Performance-Levels-a.pdf |
| MI (S) | https://www.michigan.gov/documents/mde/Michigan_Perkins_State_Plan_Approval_Ltr_-_5-28-2020_694906_7.pdf; https://www.michigan.gov/documents/mde/StatePlan_MI_2021_741094_7.pdf; https://www.michigan.gov/documents/mde/Infopage_-_SDLPs_Revision_710250_7.pdf |
| MS (S) | https://cpo.soar.com/articles/7131764/Mississippi/State-board-approves-one-year-Perkins-V-revision-for-30-day-public-comment; https://www.newamerica.org/insights/combined-wioa-perkins-plans-will-this-lead-to-systems-change/; https://www.dol.gov/newsroom/releases/eta/eta20260513 (BLOCKED in 02) |
| LA (S) | https://lctcs.edu/perkins-v (unreachable; snippet) |
| CO (S) | https://public.onboardmeetings.com/ (SBCCOE agenda, 2024-03-13; snippet) |
| KY (S) | https://content.govdelivery.com/attachments/KYDE/2026/01/16/file_attachments/3525209/Perkins%20V%20Performance%20Measures%20Rev%2025-26%201.13.26.docx |
| MN | https://www.minnstate.edu/system/cte/strengthening-cte/index.html; https://www.minnstate.edu/system/cte/operational-guide/section-3-program-planning-and-operation.html; https://mn.gov/deed/gwdb/priorities/wioa/ |
| IN | https://www.in.gov/che/cte/about-cte/; https://www.in.gov/che/cte/ |
| IL | https://www.isbe.net/perkins; https://www.iccb.org/divisions/career-and-tech-education/resources/ |
| MO | https://dese.mo.gov/college-career-readiness/career-education/perkins-act; https://dese.mo.gov/college-career-readiness/career-education/perkins-act/state-plan; https://dese.mo.gov/sites/g/files/zuston521/files/media/pdf/2026/11/PerkinsV-Proposed_State_Determined_Performance_Levels_FY24-FY27_AOD.pdf |
| CO | https://coloradostateplan.com/administrator/perkins/perkins-v-information/; https://cteincolorado.org/cte-vision/; https://cteincolorado.org/funding/perkins/ |
| HI | https://www.hawaii.edu/cte/; https://www.hawaiip20.org/career-and-technical-education/perkins-v/ |

### Part B (Montana to Wyoming, outlying areas)

All fetched 2026-11-19 unless marked S.

Federal:

- WIOA State Plan Portal home page and its plan map: https://wioaplans.dol.gov/
- WIOA plan nodes, 2024: `https://wioaplans.dol.gov/node/` + 452026 (MT), 452031 (NE), 452036 (NV), 452041 (NH),
  452046 (NJ), 452051 (NM), 452056 (NY), 452061 (NC), 452066 (ND), 452076 (OH), 452081 (OK), 452086 (OR), 452096
  (PA), 452101 (PR), 452106 (RI), 452111 (SC), 452116 (SD), 452121 (TN), 452126 (TX), 452131 (UT), 452136 (VT),
  452146 (VA), 452151 (WA), 452156 (WV), 452161 (WI), 452166 (WY), 451946 (GU), 452141 (VI), 451896 (AS), 452071
  (MP), 452091 (PW)
- WIOA plan nodes, 2026: 585321 (NV), 585326 (NH), 585351 (ND), 585361 (OH), 585366 (OK), 585386 (PR), 585401
  (SD), 585411 (TX), 585416 (UT), 585436 (WA), 585441 (WV), 585451 (WY), 585181 (AS)
- WIOA Perkins section nodes: 543921 (VA 2024), 688301 (UT 2026), 688246 (OH 2026)
- ED S3 HEAD probes: `https://s3.amazonaws.com/PCRN/docs/stateplan/` + the five Oregon names and `NV_2024_State_Plan.pdf` (all 404)
- OCTAE announcements: https://octae.ed.gov/announcements; FY2026 instructions: https://octae.ed.gov/announcements/requirements-and-instructions-submission-perkins-v-state-plan-revisions-and-budgets-0
- [COMPS-3096] Perkins V as amended through P.L. 116-6, secs. 3(34), 3(49), 115: https://www.govinfo.gov/content/pkg/COMPS-3096/pdf/COMPS-3096.pdf
- [USC48-1469a] 48 U.S.C. 1469a: https://www.govinfo.gov/content/pkg/USCODE-2022-title48/html/USCODE-2022-title48-chap10-sec1469a.htm
- Insular Consolidated Grant monitoring report (403): https://oese.ed.gov/files/2024/01/2023-ASDOE-Monitoring-Report-FY22-CGA-final.pdf

States (plan and page URLs are in the table; additional pages):

- MT: https://www.mus.edu/Perkins/2024-Perkins-State-Plan.html, https://www.mus.edu/Perkins/state-plan.html
- NJ: https://www.nj.gov/education/cte/perkins/
- ND: https://www.cte.nd.gov/sites/default/files/documents/Perkins/ND_Proposed_SDPL.pdf, https://www.cte.nd.gov/sites/default/files/documents/News/ND_Perkins_V_%20State_Plan_Press_Release_Public_Comment.pdf
- OH: https://education.ohio.gov/Topics/Career-Tech/CTE-Data-and-Accountability/Perkins-V-State-Plan, https://education.ohio.gov/getattachment/Topics/Career-Tech/CTE-Data-and-Accountability/Perkins-V-State-Plan/Annual-Revisions-to-the-State-Determined-Levels-of-Performance.pdf.aspx?lang=en-US
- OK: https://oklahoma.gov/careertech/educators/perkins.html
- OR: https://www.oregon.gov/ode/learning-options/CTE/FedFund/Pages/Perkins-V.aspx, https://www.oregon.gov/ode/learning-options/cte/fedfund/pages/perkins-v---grant-awards.aspx, https://www.oregon.gov/ode/about-us/Documents/News%20Release%20Oregon%20CTE%20Plan%20Approved%20by%20USED.pdf, https://www.oregon.gov/workforceboard/about/Documents/2024-2027%20CTE%20State%20Plan.docx (404)
- PA: https://www.pa.gov/agencies/education/programs-and-services/instruction/career-and-technical-education/perkins
- NC: https://www.dpi.nc.gov/districts-schools/classroom-resources/career-and-technical-education
- TX: https://tea.texas.gov/student-readiness-and-high-school/college-career-and-military-prep/career-and-technical-education/perkins-v
- WA: https://wtb.wa.gov/about-us/carl-perkins-cte/
- WV: https://www.wvctcs.org/perkins (302 to https://wvctcs.edu/)
- AS: https://www.americansamoa.gov/_files/ugd/4bfff9_d8d9c0342553473b993e943fa1ca2607.pdf

Earlier notes relied on: `docs/research/01-prior-art.md`, `02-source-availability.md` §2 (ED S3 sweep, WA and OK
findings), `04-oregon-inventory.md` §4.
