# Spec: states-career-technical-education pilot

Status: agreed in grilling on 2026-11-19. The decisions and their numbers are recorded on issue #6. Work items are GitHub issues. The research behind this spec is `docs/research/01` to `09`.

## Purpose

An MCP server over the full text of how states govern career and technical education (CTE), including their
Perkins V state plans, so that an AI agent can compare how states handle the same problem. It is a research tool,
not a product.

It is corpus 1 of six planned postsecondary corpora (OregonAI/.github#4). Like states-government-it, it must need
a new repo of content and no new shared code.

## User

A policy analyst in Oregon's Higher Education Coordinating Commission (HECC), Office of Community Colleges and
Workforce Development (CCWD), working through an AI agent. They ask questions such as "how do other states approve
new postsecondary CTE programs?" and need passages with citations they can open at the official source.

No staff were consulted. The questions the corpus must answer are inferred from public evidence of what the office
is asked to know, compare or report (`docs/research/05-analyst-questions.md`).

## Scope

**States.** The files in `_meta/sources/`, one per jurisdiction. The owner approves a new jurisdiction by merging its PR (ruling, 2026-12-14);
the seed file is what the merge approves.
- **Pilot:** Oregon, Washington, Wisconsin, Minnesota. Each governs CTE differently:
  - Oregon splits it between the K-12 agency and HECC;
  - in Washington the Perkins agency is a workforce board;
  - Wisconsin has a technical-college-only system;
  - Minnesota has a consolidated college system.
- **After the pilot:** the other 46 states, DC and Puerto Rico. The outlying areas are out.

**Inclusion test.** An instrument is in when both hold:
1. **Obligated party:** a state-level body acting for CTE (including a licensing board issuing CTE licences), or a
   provider bound by a state instrument.
2. **Subject:** CTE as Perkins V section 3(5) defines it.
   - A provision that applies to all programs goes to the corpus that owns its subject (see Boundaries).
   - A provision counts as CTE when it uses one of the terms in the maintained list in `_meta/domain.yml`:
     "career and technical education", "technical education", "vocational", "tiered technical course", and others
     added as states turn them up.
   - In a technical-college-only system (Wisconsin), the statute that sets the system's mission is CTE law, except
     the provisions it names as exceptions.

**Levels.** Secondary, postsecondary, adult and middle-grades CTE are all in. Level is a tag (below), and a document
carries every level it applies to. A Perkins plan carries all of them.

**Tags** (the vocabulary in `_meta/domain.yml`; one or more per document, set in the seed list):

| Tag | Covers |
|---|---|
| `governance` | Who runs CTE: eligible agency, boards, state director, advisory bodies |
| `funding` | State CTE funding and the Perkins split, reserve and allocation |
| `program-approval` | Program approval and award standards |
| `programs-of-study` | Programs of study, career clusters and pathways under CTE authority |
| `work-based-learning` | Work-based learning, youth and pre-apprenticeship, related instruction |
| `credentials` | Industry-recognised credentials and credential lists |
| `credit-transfer` | CTE dual and articulated credit, credit for prior learning in CTE |
| `accountability` | Performance indicators, targets, needs assessments, reporting |
| `educators` | CTE teacher and faculty licensure and qualifications |
| `special-populations` | Perkins special populations and equity provisions |
| `career-advising` | Career exploration and advising under CTE authority |
| `level-secondary`, `level-postsecondary`, `level-adult`, `level-middle-grades` | Level |
| `combined-plan` | The document is part of a WIOA combined state plan |

**Instrument types:**

| Type | What it holds |
|---|---|
| `statute` | |
| `rule` | |
| `executive_order` | |
| `policy` | State or system board policy |
| `perkins_plan` | A new type, declared in `corpus.yml` only |
| `procedure` | The toolkit's existing type: handbooks, manuals, program-approval guides, and CIP or course designation lists when an instrument makes them binding |

- **In force only. Full text, not summaries.**
- **Procedures are mirrored in full.** Oregon's 273-page Policy and Process Book is one, since OAR 589-006 makes it
  the required process.
- **Editions.** A guidebook is held at the newest edition its issuer publishes.

**Out:**
- **Owned by sibling corpora:**
  - general dual credit, transfer and credit for prior learning (corpus 4);
  - academic program approval and applied-baccalaureate authorization (corpus 3);
  - student aid, including CTE scholarships paid to students (corpus 5);
  - adult education under WIOA Title II, including its integrated education and training (corpus 2).
- **In no corpus:**
  - general labour-side apprenticeship law and registration (the college-side rules on related instruction and credit stay in). Apprenticeship scope rule (owner ruling 2026-12-05, recorded in `_meta/domain.yml`): A section is held when it governs apprenticeship as part of a secondary or postsecondary CTE program; general labour-side apprenticeship law is left out. The builder's reading recorded on 2026-12-05 (a section the rule would hold must also pass the term test, the inclusion test above) is superseded by the owner's decision of 2026-12-09, "Sure, apply the apprenticeship rule": the rule is the owner's sentence alone, and the term test does not decide apprenticeship items. The inclusion test is unchanged for every other instrument;
  - WIOA Title I and eligible training provider lists;
  - customized training for employers.
- **General education law:** general K-12 finance, graduation requirements and teacher licensure, except their
  CTE-specific provisions, cut as section slices.
- **Instruments of individual colleges and school districts.**
- **Federal requirements:** Perkins V itself is in federal-reference.
- **Self-reported CAR narrative reports.**
- **Bills not yet enacted.**
- **Kept as stubs:** interagency agreements and memorandums, and forms and blank templates.

## Boundaries

One document lives in exactly one of the six corpora. A document goes where its own focus is, and other corpora
refer to it. The rules are kept in the shared register, OregonAI/.github#11. For this corpus:

| Case | Rule |
|---|---|
| OAR 589-006-0300 (CTE program approval, which also approves Bachelor of Applied Science programs) | Whole, here. Applied-baccalaureate authorization statutes such as ORS 341.013 go to corpus 3 |
| WIOA combined state plans | Perkins sections here. Title II sections go to corpus 2 |
| Dual and articulated credit | CTE-only rules here. General rules go to corpus 4 |
| Workforce Pell program approval | Here |
| Integrated education and training | Goes by the program authority the instrument cites |

## Perkins plans

1. **Document unit.** One document per Plan Guide block (II.A to II.D) where the source marks the blocks. Otherwise
   one document per published file; Oregon's plan has one file for each appendix.
2. **Guide prompts.** The federal Plan Guide's prompt wording is left out of each state's text.
   - **Heading lines.** Where a state prints a heading that joins its own label to a clause of the Guide's prompt
     (New York's `B3a ii. will not be discriminated against ... special population;`), the line is the state's
     heading and is kept exactly as published; the block is a document, and its conversion notes say so. Owner decision
     of 2026-12-09 ("Keep the plan", in answer to keep, strip, or leave as stubs; the supervisor's reading of a short
     answer, to be confirmed). One switch undoes it: `HEADING_LINES_KEPT` in `src/perkins_pdf.py`. A Guide prompt
     the state typed into the body of its answer is not a heading line, and a block that prints one stays a stub.
     The test the code applies to a line is three things together: it is set in the plan's heading type, a label of the plan's
     own (a part and number such as `B3a`, `C2b`, `D3 b`) opens it, and what follows the label is a clause of at least four
     words that closes with a semicolon, a dash or a section citation (`perkins_pdf.heading_guide_lines`).
3. **Versions.** Each year's plan replaces the last under the same ids, and git history is the record. There are no
   separate base-plan and revision documents. Every file is re-fetched each year, because a "no substantive changes"
   year still changed Washington's text.
4. **Source of record.**
   - Combined plans: the DOL WIOA plan portal, where the plan is filed, cut to its Perkins sections.
   - Perkins-only plans: the eligible agency's own posted file.
   - Parts held only in ED's log-in portal (cover page, assurances, budget) are stubs until the exports are obtained
     (#11).
5. **Crosswalk.** `_meta/perkins-crosswalk.yml` maps each Plan Guide item, keyed by its statutory citation in
   Perkins V, to the passage that answers it in each state's plan. This is how questions compare plans item by item.
6. **No duplicates.** A plan appendix that reproduces another instrument (Oregon's Appendix K is the CTE Policy
   Guidebook) points to that instrument's document instead of copying it.

## Corpus rules

1. **Seed list per state.** Every document enters through a seed list that an agent proposes and the owner
   approves. Since the owner's ruling of 2026-12-14 the owner's merge is that approval: an agent may fetch what its
   proposed list names, through `make_fetcher`, and the merge approves the list and the documents together.
   Nothing enters by crawling. A seed entry names:
   - the instrument and its citation;
   - its official URL;
   - its instrument type;
   - its tags, including the level tags.
2. **Official sources.** Text comes from the official state or federal host, never from a third-party copy.
3. **Own copies.** Oregon's ORS and OAR text is fetched here from the official sites, although
   executive-regulatory-frameworks (ERF) also holds it, because `compare` and `coverage` see only this corpus. Each
   such document records the matching ERF id.
4. **Cutting statutes and rules.**
   - A statute chapter is taken whole when the whole chapter is CTE law (ORS 344), and the out-of-scope sections that
     come with it are recorded. CTE provisions in other chapters are section slices.
   - A whole rule division is taken only when every rule in it is CTE (OAR 581-044); otherwise single rules
     (589-006, 581-017).
5. **Tags are per document**, set in the seed list. No per-passage tagging.
6. **Stubs.** A known instrument that is not public, is out by type (agreements, forms), or whose host refuses an
   honest fetch becomes a stub: title, issuer, citation, link and reason. No unofficial copies are used in its place.
7. **Provenance.** Every document carries its source URL, fetch date, content hash, and an effective date where the
   source gives one.
8. **In force only.** A replaced instrument is removed; git history is the record.
9. **Access.**
   - robots.txt is set aside for the pilot, as in states-government-it.
   - Fetches follow states-government-it's toolkit rules (owner decision 2026-11-19, amending decision 8 on
     #6): the toolkit Fetcher's honest User-Agent and rate limit, and its curl transport when a host challenges
     the Python client (ADR-0018), sending the same User-Agent. Nothing else is done to get past a refusal.
   - Content signals are honoured. This corpus uses text for reference and retrieval and never trains on it, so
     "ai-train=no, use=reference" permits it.
   - Florida's frameworks incorporated by rule stay out until counsel answers (#11).
10. **Check the bytes.** An HTTP 200 is not proof: the ingester checks that the bytes are the cited instrument
    (title or number printed in the file), since firewall pages, soft 404s and landing pages answer 200 (06).
11. **Reuse notices (owner ruling, 2026-12-15).** Statutes and rules are held even where the official site prints a
    general reuse notice, and the state's own notice or disclaimer is printed on the document, in its curator notes, as
    the document's own snapshot prints it where it does; otherwise as another page or file of the same site prints it, or as
    the seed file records it, and the note says which (never from another site). Nothing is removed. Done for the Maine
    Legislature's section pages (the State's disclaimer, quoted from the chapter PDFs of the same Title, which
    print it in their text), the Pennsylvania Code and Bulletin and the South Carolina Legislature. Not decided, and not touched
    or written about as if decided: agency documents whose terms forbid copying (South Carolina's ed.sc.gov documents).
    Decided (owner ruling, 2026-12-16): sites that ask not to be scraped are read from the official bulk download they point
    to, and no page of the site is requested again, by a source or a watch entry. Maryland's regulations and executive order
    (regs.maryland.gov prints a CC BY-NC-SA 4.0 licence and "Please do not scrape.") are read from the Division of State
    Documents' XML (github.com/maryland-dsd/law-xml-codified) at the one commit whose `license.md` dedicates the content to the public
    domain under CC0 1.0 180 days after its publication on 2026-06-19, that is from 2026-12-16; later commits are under a licence
    that does not fit this corpus and nothing is held from them. The District of Columbia's code (code.dccouncil.gov prints
    "in the public domain. Please do not scrape. Instead, bulk download the HTML or XML.") is read from the Council's XML
    (github.com/DCCouncil/law-xml-codified), pinned to a commit. Each document's `source_url` is the pinned file and its curator
    note names the repository, the commit, the licence words and the official page's address as text. The two sites' index
    pages are no longer watched: a new publication is checked by hand (their seed files' `left_out`).

## Tools

The same four tools as states-government-it, from corpus-toolkit, with no new tool.

| Tool | Behaviour |
|---|---|
| `search` | Hybrid keyword and semantic search, filtered by state, tag (including level) and instrument type |
| `get_document` | Full text and provenance of one document |
| `compare` | One query run separately per requested state, top passages grouped by state |
| `coverage` | What is loaded per state and tag, stubs counted separately |

Every result carries the document's citation and official source URL. The server is a non-authoritative mirror and
says so. It returns text and the agent reasons; there are no coded per-state answers.

## Architecture

- **This repo.** A corpus-toolkit corpus created from corpus-template and pinned to toolkit v1.41.0. It holds the
  domain pack and the documents, and no search code.
- **Domain pack:**
  - `_meta/domain.yml`: scope, inclusion test, term list, tags;
  - `_meta/sources/<state>.yml`: one seed list per state;
  - `_meta/perkins-crosswalk.yml`;
  - `_meta/eval/`: the test questions and expected documents.
- **Per-state layout,** as states-government-it has used since its PR #53:
  - `src/states/<state>.py` holds the ingester hooks;
  - each content root has a folder per state;
  - `scripts/regen.sh` rebuilds the generated files;
  - `scripts/gates.sh` runs every gate.
- **No toolkit change.** Every attribute that is filtered or counted is a tag (09), and `perkins_plan` is declared in
  corpus config.
- **Word files.** Read by the toolkit's shared reader, `corpus_toolkit.docx_to_text` (pandoc 3.11), since toolkit v1.38.0.
  Owner decision recorded in OregonAI/corpus-toolkit#219 and ADR-0020.
- **Search index.** Built in the image build, not by hand and not mounted: stage `embeddings` of the `Dockerfile`
  fetches the static model `minishlab/potion-retrieval-32M` at the commit `_meta/corpus.yml` names (checked against
  `_meta/semantic-model.manifest.json`) and builds the index from the documents the image holds into `/embeddings`;
  the final image takes only that folder. The model runs on the CPU (model2vec); neither it nor the library is in the
  served image: queries are encoded by the shared encoder named by `CORPUS_SEMANTIC_ENCODER_URL`, which must serve that
  model. The toolkit pin is in `requirements.txt` alone; the build stage derives its install from it. corpus-toolkit#256, #130.
- **Hosting.** One service on the deploy box at `oregonai.morficflux.com/states-career-technical-education/mcp`,
  added to corpus-gateway only after the pilot passes its test.
- **Licence.** CC0-1.0 for the content; MIT for the tooling, structure and metadata.

## Test set

The 24 questions in `docs/research/05-analyst-questions.md` are the test set.
- **Evidence:** a bill that didn't pass counts as evidence of need when another source backs it up, and the
  Statewide CTE Advisory Council's minutes count too.
- **Expected documents:** for each question and pilot state, agents propose them from the approved seed lists, and the
  owner reviews them in the PR.
- **Check:** an automated check confirms the expected documents appear in `compare`'s top results, as in
  states-government-it (`_meta/eval/`, gate `--check`).

## Keeping current

- **Monthly drift run** over every document and each state's watch pages: the plan page, the policy and handbook
  library, and the rule index. A change to a watch page raises a "review the seed list" report, and any addition or
  removal goes through seed-list approval.
- **Annual re-fetch of plans** in the spring revision cycle, whether or not a page changed.

## Done (pilot)

1. Each of the 24 test questions has its expected documents listed per pilot state, and the automated check passes.
2. `coverage` reports the share of each pilot state that is stubbed.
3. The server is live on the deploy box.

No outside baseline is run: note 01 found no comparable tool, and Vaquill covers statutes only.

## Build order

1. Scaffold from corpus-template: the domain pack, corpus config (`perkins_plan` type, tags) and gates. No documents.
2. Oregon end to end: seed list, ingest (including the Word reader), gates, search.
3. Washington, Wisconsin and Minnesota, one PR each.
4. The Perkins crosswalk for the four pilot plans.
5. The test set: expected documents, then the check.
6. Deploy.
7. Rollout: the other 48 jurisdictions in waves of 12, three at a time, one PR per wave, following a playbook issue.
   One ticket per state carries that state's plan location from note 06.
   Ruled 2026-12-14: a PR holds up to five states, one commit per state and a final regenerate commit (see `docs/playbook-add-a-jurisdiction.md`).

## Open

- **Public or private.** Decided: the owner made the repo public on 2026-12-11, before deploy. GitHub Pages publishes its `corpus-index.json`.
- **Outside asks and counsel** (#11):
  - Oregon's federal plan record;
  - ED-portal exports;
  - access for Florida, Oklahoma, Kansas, Texas and Colorado;
  - Florida's copyright statute;
  - whether robots handling changes after the pilot.
