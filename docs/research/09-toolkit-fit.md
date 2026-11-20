# 09 — corpus-toolkit fit: difficult hosts, record fields, Word plans

Researched 2026-11-19 for issue #10, a follow-up to 02 and 03. The question: can corpus-toolkit hold this domain
without new shared code, and if not, what toolkit change does it need? The primary sources are the toolkit's own
code and ADRs at the tag states-government-it pins (v1.37.1, commit `9e806be`), the sibling corpus's code (read
only), and live fetches made with the toolkit's own `Fetcher`.

## How to read this

Evidence tags, as in 01-04:

- **F**: fetched, read or run in this pass.
- **S**: seen only in a search-result snippet; the page itself was not opened.
- **UNVERIFIED**: not confirmed.
- **BLOCKED**: the site refused the fetch.

Toolkit claims are cited as `path:line` in `OregonAI/corpus-toolkit` at v1.37.1. Sibling claims are cited as
`states-government-it/path:line` on its local `main` checkout, 2026-11-19.

Method:

- **Toolkit build.** The Python that ran it was the sibling's venv, which has corpus-toolkit 1.37.1 installed.
  `diff -rq` of the installed `corpus_toolkit/` against the v1.37.1 worktree found no difference (F), so the code
  that ran is the tag's code. The sibling's `requirements.txt` pins `corpus-toolkit[mcp,semantic] @ ...@v1.37.1` (F).
- **Fetcher configuration.** It was configured as the sibling's `make_fetcher` configures it
  (`states-government-it/src/ingest.py:294-300`): `Fetcher(config, curl_on_challenge=True)`, with the default
  User-Agent and the default `min_interval` of 2.0 s (`corpus_toolkit/sources/fetch.py:85`). One difference: this repo
  has no `_meta/corpus.yml` yet, so `config=None` was passed. The User-Agent sent was therefore
  `Mozilla/5.0 (compatible; OregonAI-CivicCorpus/1.37.1; +https://github.com/OregonAI/corpus-toolkit)`. With a corpus
  config, the link would name the corpus repository instead (`fetch.py:146-160`). No robots.txt was fetched and no
  TLS supplement was loaded.
- **What was not run.** There was no drift run. Nothing wrote a source manifest, baseline, `DRIFT.md`,
  `drift-state.json`, `access-failures.json` or `source-outcomes.json`. Downloads and outputs went to a scratch
  directory outside every repo.
- **Word path.** The sibling's Word code was imported read-only (`python3 -I -B`, so it wrote no bytecode) and run
  with pandoc 3.11, the release the sibling's CI installs (`states-government-it/.github/workflows/ci.yml`, generated
  job).

## Bottom line

1. **The toolkit's Fetcher got the real document from four of the five hosts, over HTTP/2, without its curl
   fallback.** It got Oregon's rule database (OARD), flrules.org, the WIOA plan portal and ED's PCRN bucket, the last
   at the `stateplan/` path that ED's own explorer uses. rules.ok.gov refused with a plain HTTP 403 that carries no
   challenge header, so by design the curl transport is never tried there. Of the hosts 02 found difficult, only
   rules.ok.gov remains a toolkit-level refusal. fldoe.org, ed.gov and dol.gov were not re-tested.
2. **Domain record fields are stored but are not first-class.** The shared schema does not close its top-level key
   set, so `level`, `combined_plan` and `perkins_provisions` pass validation. `write_document` keeps them, and
   `get_document` serves them when they are listed under `mcp.extra_document_fields`. However, the shared CI does not
   validate them (an ill-typed `level: 7` passes, F), the index does not store them, and `search_corpus`, `compare`
   and `coverage` cannot filter or count by them. Only `tags`, `doc_type`, `jurisdiction` and `issuing_body` are
   filters, and only jurisdiction and tags are counted.
3. **A new `doc_type` can be added from the corpus side alone.** It takes a top-level `schema: doc_types:` block in
   `_meta/corpus.yml` plus a content root. `procedure` is already in the shared enum.
4. **The toolkit has no Word reader; the sibling has one.** It is pandoc plus its own renderer. It read all ten Word
   files of Oregon's 2024-28 plan. Heading text survived, as did every cell of the 28 tables (621 cells) and every list
   marker. Three things were lost:
   - The renderer flattens heading levels.
   - 8 of the main plan's 35 text-box paragraphs are gone (photo credits and one figure caption).
   - The cover's "2024 – 2028" splits into "2024 – 202" and "8".

   **No Title-style paragraph dropped in Oregon's files.** The drop happens only to a Title-styled paragraph that
   opens a file, which pandoc moves into document metadata and the renderer never reads. That is what happened to 6
   of the sibling's 38 Word snapshots.
5. **Conclusion:** the domain can be built with no new shared code if `level` and `combined_plan` are tags and
   `perkins_provisions` is held as relationship citations. If the owner wants them as record fields, as 03 §6
   recommends, the toolkit needs three changes (section 4). A shared Word reader is recommended either way, because
   copying the sibling's reader makes it a two-repo file.

---

## 1. The Fetcher on the difficult hosts

One request per URL, 2026-11-19, between 12:03:56 and 12:05:50 -0800. "02" is what note 02 recorded with curl
(labelled client) and WebFetch.

| Host | URL fetched | 02 result | Toolkit Fetcher result | Transport | The real document? |
|---|---|---|---|---|---|
| OARD | `https://secure.sos.state.or.us/oard/view.action?ruleNumber=589-006-0300` | curl: 200 with a "Please Contact Us" firewall page; WebFetch: 200 | **200**, 16,177 bytes, redirected to `viewSingleRule.action?ruleVrsnRsn=340848` | httpx, HTTP/2 | **Yes** (F). The `<title>` is the site-wide "Oregon Secretary of State Administrative Rules". The body carries "589-006-0300 Approval of Career and Technical Education Courses, ...", "(1) The Commission delegates to the Office the authority to approve Career and Technical Education (CTE) courses." and the history line "CCWD 1-2026, minor correction filed 10/21/2026, effective 10/21/2026". No firewall markers were found. |
| flrules.org | `https://www.flrules.org/gateway/ruleNo.asp?id=6A-6.0571` | curl: 403 Cloudflare "Just a moment..."; WebFetch: 200 | **200**, 113,127 bytes, `server: cloudflare`, no `cf-mitigated` header; final URL `https://flrules.org/gateway/...` (no `www`) | httpx, HTTP/2 | **Yes** (F). Title "6A-6.0571 : Career and Technical Education and Adult General Education Standards and Industry-Driven Benchmarks - Florida Administrative Rules, ...". The body shows "Effective Date: 6/17/2026", the history notes and the references Ref-19530 to Ref-19548. This is the rule page; the rule's Word file and the framework PDFs it links were not fetched. |
| rules.ok.gov | `https://rules.ok.gov/code` | curl: 403 Cloudflare "Attention Required!" | **`Refused`: "HTTP 403"** | httpx, HTTP/2; curl not tried | **No: BLOCKED.** The message carries no "(Cloudflare managed challenge)", so the response had no `cf-mitigated` header (`fetch.py:429-432`). Only a challenge triggers the curl transport (`fetch.py:418-428`); "a plain 403 ... is not retried" (ADR-0018, `docs/adr/0018-...md:23`). |
| wioaplans.dol.gov | `https://wioaplans.dol.gov/node/452151` | curl: 200 | **200**, 326,370 bytes, `server: nginx/1.30.7` | httpx, HTTP/2 | **Yes, the plan's outline** (F). Title "Washington PYs 2024-2027 \| WIOA State Plan Portal"; h1 "Washington PYs 2024-2027"; about 14,100 visible words. Section "VII. Program-Specific Requirements for Combined State Plan Partner Programs" lists the four Perkins parts as links to child nodes: `/node/543926` "a. Plan Development and Consultation", `/node/544211`, `/node/544496` and `/node/544781`. The Perkins narrative is not on this node: the TANF prompts follow at once. The page also links "Download Plan" at `/node/452151/published_plan` (not fetched). |
| PCRN S3 (URL as given in the ticket) | `https://s3.amazonaws.com/PCRN/docs/OR_2020_State_Plan.pdf` | not tried in 02 | **404**: httpx `HTTPStatusError` (`fetch.py:433`), not a refusal | httpx, HTTP/2 | No file at this path. The path lacks the `stateplan/` segment that ED's explorer bundle builds (02 §2.2). |
| PCRN S3 (explorer path) | `https://s3.amazonaws.com/PCRN/docs/stateplan/OR_2020_State_Plan.pdf` | curl: 200 | **200**, 7,301,802 bytes, `application/pdf`, `server: AmazonS3` | httpx, HTTP/2 | **Yes** (F). pdfinfo Title "2020-2024 Oregon's CTE State Plan", 88 pages. Page 1 reads "2020-2024 OREGON'S CTE STATE PLAN Oregon Department of Education In Partnership with the Oregon Higher Education Coordinating Commission". |
| www.oregon.gov | the ODE plan page and the ten 2024 plan Word files (section 3) | curl: 200 | 200 for all eleven | httpx, HTTP/2 | Yes (F) |

Readings:

- **A 200 is not a verdict, and the Fetcher does not judge one.** It raises only for 401/403/429, for a challenge
  (`cf-mitigated: challenge`, or a 307 with no `Location`) and for other non-2xx codes (`fetch.py:101-119`,
  `436-445`). A firewall page served with HTTP 200, which OARD gave 02's curl client, would come back as a document
  body. The sibling catches that in its own identity check: a rule page must carry the seed title
  (`states-government-it/src/states/__init__.py:155-175`). This corpus needs the same check, and it is corpus code
  under ADR-0016 (`docs/adr/0016-...md:46-49`). OARD's `<title>` reads the same on a real rule page, so it cannot
  serve as the identity.
- **Why flrules.org served the Fetcher but challenged 02's curl is UNVERIFIED** on one request each. Three things
  differed: the User-Agent (02's `research-fetcher/1.0 (...)` against the Fetcher's `Mozilla/5.0 (compatible; ...)`
  form, ADR-0019), the client (curl 8.5 against httpx over HTTP/2) and the time. A whole Florida ingest has not been
  tried: the rule page, its Word file and 19 frameworks with two PDFs each.
- **The WIOA portal needs per-node assembly.** One combined-plan Perkins section is four child nodes, or one
  `published_plan` export. Which nodes make up a document, and how they are joined, is ingest orchestration in the
  corpus (ADR-0016). It needs no toolkit change.
- **rules.ok.gov stays unavailable under the toolkit's identity rule.** "If a future host is reachable only by
  looking like a browser, the answer under this ADR is the one it already was: unavailable"
  (`docs/adr/0018-...md:49`). The route is a stub (ADR-0017) or the agency's own 2026 Title 780 PDF (02 §3.2).
- **Two of the mechanisms this corpus would rely on are not yet settled decisions.** ADR-0017 (stubs) and ADR-0018
  (the curl transport) are both "proposed, awaiting the owner's confirmation" (`docs/adr/0017-...md:3`,
  `docs/adr/0018-...md:3`). The curl transport was switched on in this pass but was never triggered.
- One success per host shows access existed at that moment. It is not a guarantee of steady access.

## 2. Record fields and doc types

### 2.1 What the toolkit does with a frontmatter key it does not define

| Step | What happens | Where |
|---|---|---|
| Shared schema | The root object has no `additionalProperties: false`, so an unknown key passes unvalidated. Only `relationships` closes its key set. `tags` is a free array of strings with no enum. | `corpus_toolkit/schemas/document.frontmatter.v1.schema.json:6-12, 53-63 (62), 77` |
| Run, F | Frontmatter with `doc_type: perkins_plan` (declared), `level: [secondary, postsecondary]`, `combined_plan: false` and `perkins_provisions: [...]` gives no errors. With `level: 7`, `combined_plan: "maybe"` and `perkins_provisions: "none"` it **also gives no errors**. | bundled schema plus `schema_with_extensions`, run with the venv's jsonschema |
| Shared CI | The reusable workflow runs `corpus-validate-frontmatter --config _meta/corpus.yml` with no `--schema`, so it checks the bundled schema plus the declared doc types. | `.github/workflows/validate-frontmatter.yml:44-57`; `corpus_toolkit/validate/frontmatter.py:644-645` |
| Corpus-side validation, option 1 | `--schema <file>` exists. A corpus job can run the command against an extended copy of the schema, and declared doc types are still merged in. The cost is a forked schema to keep in step with each toolkit release. | `frontmatter.py:576, 644-645` |
| Corpus-side validation, option 2 | A corpus check script in its own `generated` CI job. This is how the sibling checks `tags` against `domain.yml`, at the seed-list level. | `states-government-it/src/check_seed_list.py:62-67, 120-129`; its `ci.yml` generated job |
| Not an option | `plugins.extra_schema_checks` loads each matched file whole as YAML or JSON (`frontmatter.py:500-528`, the load at line 525). A document's `---` frontmatter plus body fails with "expected a single document in the stream" (F, tested), and only `FileNotFoundError` is caught (line 527). | |
| Writing | `write_document` keeps unknown keys, placed after the canonical ones. | `corpus_toolkit/documents.py:73-86` |
| Index | `docs` has fixed columns (id, path, doc_type, issuing_body, issuing_body_slug, citation, title, status, source_url, retrieved, effective_date, content_mode, content_exception, size, body_chars, jurisdiction). `doc_tags` holds one row per tag. The FTS indexes id, citation, title, tags, glance and body. No other key reaches the index. | `corpus_toolkit/mcp/backends.py:572-584, 589-615` |
| `search_corpus` | Filters: `doc_type`, `issuing_body`, `jurisdiction`, `tags` ("keeps only documents carrying EVERY tag listed"). | `corpus_toolkit/mcp/server.py:164-186`; `backends.py:672-699, 770-786` |
| `compare` | The same filters, with `jurisdiction` as the grouping key. | `server.py:254-264`; `corpus_toolkit/mcp/framework.py:855-870` |
| `coverage` | Counts documents and stubs per jurisdiction and per tag, and nothing else. | `backends.py:870-907`; `server.py:269-274` |
| `get_document` | Serves an extra key only if it is listed in `mcp.extra_document_fields`. | `corpus_toolkit/config.py:160-165, 1523, 1580`; `backends.py:958-960` |

### 2.2 A defect found in the sibling

states-government-it declares `extra_document_fields: [text_source]` under `plugins:`
(`states-government-it/_meta/corpus.yml:76-77`), but the toolkit reads the key only from `mcp:` (`config.py:1523,
1580`). Loading the sibling's config gives `mcp_extra_document_fields = []` (F). The live States IT MCP
`get_document("wy-eo-2023-02")` response carries no `text_source` (F), although the file says `text_source: ocr` on
line 40. 22 documents carry the field. The config comment says "Without this line the server drops the field and a
caller cannot see that the text is a machine reading", and in fact the server does drop it. The fix is to move the
key under `mcp:`. It was not filed, because this ticket allows no GitHub writes. The lesson for this corpus: declare
served fields under `mcp:`.

### 2.3 The three fields, one by one

| Field | As a frontmatter field today | As a tag today | Fit with no toolkit change |
|---|---|---|---|
| `level` (secondary / postsecondary / adult / middle_grades, a list) | Stored and servable. Not validated by the shared CI, not indexed, not filterable, not counted. | Tags such as `level-secondary` and `level-postsecondary`. Whole-tag filter in `search_corpus` and `compare`; counted per jurisdiction by `coverage`; checked against `domain.yml` by a corpus script. Limits: AND only, so "secondary or postsecondary" takes two calls, and level counts sit among the subject tags. | **Tags.** |
| `combined_plan` (bool, plans only) | Same as `level`. | A `combined-plan` tag on plans filed in a WIOA combined plan. Its absence cannot be filtered (no negation). Combined with `doc_type=perkins_plan`, it answers "which states file combined". | **Tag.** |
| `perkins_provisions` (20 U.S.C. sections) | Same as `level`. The shared `legal_authority` array (schema line 28) is not indexed either. | One tag per section would swamp the tag vocabulary. | **`relationships.implements` or `references_external` with citation strings** such as "20 U.S.C. 2342(d)(4)(B)". The validator accepts a citation-shaped target as a forward reference, with a warning (`frontmatter.py:118-137`). `authority_chain` walks `implements`, plus any relation named in `mcp.authority_relations` (`config.py:166-182`). Nothing resolves these citations yet: `resolve_citation("20 U.S.C. 2342")` resolved in none of the eight gateway corpora, and federal-reference holds Perkins V as one document, `pl-115-224` (Pub. L. 115-224) (F, OregonAI Corpus gateway, 2026-11-19, `complete: true`). |

The other fields proposed in 03 §6 sit in the same place: `issuer_role`, `responsible_official`, `plan_years`,
`plan_submission`, `funding_source`, `approval_authority` and `binding_status`. Each can be stored, can be served
through `mcp.extra_document_fields`, can be validated only by corpus code, and cannot be filtered or counted.
`effective_date` and `relationships.supersedes` are already shared fields. `effective_date` is indexed
(`backends.py:572-577`) but is not a filter.

### 2.4 New doc types (`perkins_plan`, `procedures`)

- **Mechanism.** A top-level `schema:` block in `_meta/corpus.yml`:

  ```yaml
  schema:
    doc_types:
      - name: perkins_plan
        verbatim: true
  ```

  It is parsed and checked loudly (`config.py:183-189, 1318-1343`, loaded at line 1581). It extends the `doc_type`
  enum and the conditional that requires provenance fields (`frontmatter.py:196-216`). A `verbatim: true` type also
  joins the provenance gate's full-text set (`corpus_toolkit/validate/provenance.py:196-202`). Each type needs a
  content root of its own (the placement check, `frontmatter.py:70-81`; `documents.py:119-128`). Names must be
  lower_snake (`config.py:1338-1339`). Search headings per type are optional (`config.py:106-111`). The mechanism was
  added so that "every new corpus vertical" would no longer cost a toolkit release (`config.py:183-188`,
  corpus-toolkit#40).
- **Run, F.** `perkins_plan` fails the bundled schema ("is not one of ...") and passes once declared. Declared
  `verbatim: true`, a plan without `source_sha256` fails with "'source_sha256' is a required property".
- **`procedure` already exists** in the shared enum (schema lines 20-21, next to `manual`) and in the verbatim set
  (`provenance.py:58`). Use `procedure` rather than a new `procedures`, so that a `doc_type` filter means the same
  thing across corpora behind the gateway. `perkins_plan`, `board_policy`, `credential_list` and `agreement` need
  declaring.
- The sibling declares no extra doc type: its config loads with `extra_doc_types = {}` (F).

## 3. Word files

### 3.1 Where the Word reader lives

- **Toolkit: there is none.** `docx` is in `UNSUPPORTED` (`fetch.py:93`). `sniff` recognises it (`fetch.py:193-197`),
  and the repo helpers hash a docx's raw bytes (`corpus_toolkit/repo.py:447, 563`). ADR-0016 puts "how to turn bytes
  into text" in the corpus (`docs/adr/0016-...md:46-49`).
- **Sibling: `src/ingest_docx.py`.** It runs `pandoc -f docx -t json --track-changes=accept` and renders the syntax
  tree itself (`states-government-it/src/ingest_docx.py:164-178`). Its ingester removes `docx` from `UNSUPPORTED`
  (`states-government-it/src/ingest.py:114`).

### 3.2 The run

`docx_to_text` was run on every Word file of the 2024-28 plan linked from
`https://www.oregon.gov/ode/learning-options/cte/fedfund/pages/oregon-cte-state-plan.aspx`: the main plan and
Appendices A-F, H, I and J. The page links no 2024 file for Appendix G or K, although the plan's appendix list names
both. The output was then compared paragraph by paragraph with the Word XML (`word/document.xml`, `numbering.xml`,
`styles.xml`), ignoring the VML fallback copies of text boxes. A footnote marker `[n]` inside a paragraph was not
counted as a loss.

| File | Words out | Word paragraphs | Headings (pandoc) | Tables / rows / cells | Lost |
|---|---|---|---|---|---|
| Main plan, `CTE State Plan 2024-28.docx` (5.1 MB) | 9,320 | 240 | 19 (15 with text, 4 empty) | 0 | 8 text-box paragraphs; cover year split |
| A Community Partner Engagement | 2,507 | 67 | 10 | 0 | none |
| B CTE Needs Assessment | 287 | 17 | 4 | 0 | none |
| C Proposed Partner Actions | 957 | 42 | 1 | 0 | none |
| D CTE Without Limits Action Plan | 2,101 | 79 | 15 | 0 | none |
| E CTE Program Approval Process | 824 | 31 | 1 | 0 | none |
| F Program Size, Scope, and Quality | 825 | 33 | 1 | 3 / 14 / 28 | none |
| H Perkins Budget | 215 | 80 | 3 | 1 / 19 / 75 | none |
| I Performance Targets | 5,030 | 660 | 15 | 24 / 134 / 518 | none |
| J Glossary | 2,978 | 79 | 2 | 0 | none |

### 3.3 What survives

- **Headings: the text survives, the level does not.** All 15 headings of the main plan (9 Heading 1, 6 Heading 2)
  and all appendix headings are in the output. pandoc's tree keeps the levels, but the renderer writes a heading as
  a plain line (`ingest_docx.py:124-125`); the conversion notes say "Headings carry no markup". This matters for
  navigation. The toolkit pages a document over 50 KiB by its `### ` headings (`backends.py:63, 464-484`). The main
  plan renders to 64,891 bytes, so `get_document` would offer only the at-a-glance and chunk routes, with no sections.
  A renderer that wrote Header blocks as `###` lines would make the plans navigable by section.
- **Tables: every cell survives.** All 621 cells with text in the 28 tables (Appendices F, H and I) appear in the
  output, one row per line with cells joined by " | ". Examples: "2 \| State Administration \| 5% \| $865,436" and
  "1S1: Four-Year Graduation Rate \| >95% \| 93.25% \| 93.50% \| 93.75% \| 94.00%". The main plan has no Word tables;
  its eight " | " lines are pull-quote attributions.
- **Numbered items: they survive as Word numbers them.** The plan's only numbered list (format "%1)", three items) is
  rendered "1) ... 2) ... 3) ...". All 54 bulleted paragraphs of the main plan and all 16 of Appendix E come out as
  "• " lines. These files hold no multi-level numbering and no auto-numbered headings, so those cases are untested.
- **Footnotes survive**, after the body as `[n] text`: 11 in the main plan and 4 in Appendix I.
- **Title-style paragraphs: none dropped here, and the cause of the sibling's drop is now known.**
  - In Oregon's files, Title and Subtitle paragraphs sit mid-document and are kept. The main plan has 4 Title
    paragraphs, chart captions such as "Chart A: High school graduation and CTE", and 24 Subtitle paragraphs such as
    "APPENDIX H: PERKINS BUDGET". pandoc's document metadata was empty for all ten files.
  - The drop applies to a Title-styled paragraph that opens a file. pandoc's docx reader moves it into the
    document's metadata. The Utah DTS policies, for example, open with a Title paragraph ("Generative AI Policy"),
    and pandoc returns it as `meta.title`. The renderer reads `tree["blocks"]` only (`ingest_docx.py:152-161`), so the
    title is lost from the text.
  - 6 of the sibling's 38 Word snapshots lose a title this way (F): `or-eis-ai-attachment-a` ("Template and
    Instructions"), `ut-dts-1000-0003`, `ut-dts-1000-0019`, `ut-dts-2000-0014`, `ut-dts-4000-0008` and
    `ut-dts-5000-0002`. In `or-eis-ai-attachment-a` and `ut-dts-4000-0008`, the title string appears nowhere in the
    committed `.txt`. The sibling's notes blame a text box for Attachment A's missing title; the metadata route
    accounts for at least part of that loss.
  - The fix is to render the metadata title, subtitle, author, date and abstract ahead of the blocks.
- **Text boxes: most are read.** The main plan has 35 text-box paragraphs, and 27 are in the output: pull quotes and
  sidebars such as "Youth Corrections" and "Accelerated Learning". The 8 lost are seven photo credits and the caption
  "Figure 2: Oregon Career Connected Learning Framework". The sibling's note that text in text boxes is "not read" is
  too strong for pandoc 3.11 on this file. Why those 8 are lost was not traced (UNVERIFIED).
- **The cover year is split.** "2024 – 2028" is one Word paragraph with a text-box drawing anchored inside the year.
  The output gives "2024 – 202" and "8" on separate lines, so a word is changed and a search for "2028" misses the
  cover.

## 4. Conclusion: can this domain be built with no new shared code?

**Yes, on three conditions:**

1. `level` and `combined_plan` are tags, which settles 03 §9 decision 2 in favour of tags. A corpus script in the
   `generated` job checks them against `domain.yml`.
2. `perkins_provisions` is held as relationship citations. They remain forward-reference warnings until
   federal-reference holds Perkins V by section.
3. The Word reader is copied from the sibling into this repo's `src/`, with this corpus's fixes (render pandoc's
   metadata ahead of the blocks, and write headings as `###`). ADR-0016 allows the copy, since bytes-to-text is local.
   But it makes `ingest_docx.py` a two-repo file, and the sibling's own rule says "A feature another policy domain
   would need belongs in `OregonAI/corpus-toolkit`" (`states-government-it/CLAUDE.md`, Hard rules 3).

Nothing in the Fetcher needs to change. The soft-200 check is the corpus's identity check, and rules.ok.gov is a stub
or the agency's PDF.

**If the owner wants `level` and the other 03 §6 values as record fields, these toolkit changes are needed:**

1. Declared domain fields: a `schema.fields` block in `corpus.yml` (name, type, allowed values), merged into the
   frontmatter schema by `schema_with_extensions`, so that CI and `write_document` validate them
   (`frontmatter.py:196-216`, `config.py:1318-1343`).
2. Index the declared fields (a `doc_fields` table beside `doc_tags`) and accept them as filters in `search_corpus`
   and `compare` (`backends.py:572-615, 672-699`; `server.py:164, 254`).
3. Count the declared fields in `coverage` (`backends.py:870-907`).

**Recommended either way:**

4. A shared Word reader in the toolkit, lifted from the sibling's pandoc renderer, with the leading-Title fix and a
   heading mode. This changes `fetch.py:93`'s "unsupported" status for docx and needs an ADR-0016 amendment.

`get_document` already serves extra fields through `mcp.extra_document_fields`, so serving them needs no change.

## Access problems and gaps

| Item | Status |
|---|---|
| fldoe.org, www.ed.gov, www.dol.gov with the toolkit Fetcher | Not re-tested (outside this ticket's list) |
| flrules.org rule Word file and the 19 frameworks | Not fetched; only the rule page was |
| WIOA child nodes and `/node/452151/published_plan` | Not fetched |
| robots.txt for the five hosts | Not fetched by the Fetcher (`Fetcher.robots` not called); 02's readings stand |
| Repeat access (more than one request per host) | Not tested |
| Why 8 text-box paragraphs are lost | Not traced; UNVERIFIED |
| Multi-level and heading auto-numbering through the Word path | Not present in Oregon's files; untested |
| The sibling's `plugins.extra_document_fields` defect (2.2) | Found, not filed |
| ADR-0017 and ADR-0018 | Both still "proposed", awaiting the owner |

## Questions for the owner

1. `level` and `combined_plan`: tags (no toolkit change) or record fields (toolkit changes 1-3)?
2. The Word reader: copy it into this repo, or lift it into the toolkit first?
3. rules.ok.gov: stubs, or the agency's 2026 Title 780 compilation (as in 02, question 3)?
4. The sibling defect in 2.2: file it on `OregonAI/states-government-it`? Suggested text: "`_meta/corpus.yml` declares
   `extra_document_fields: [text_source]` under `plugins:`; the toolkit reads `mcp.extra_document_fields` only
   (`config.py:1523, 1580`), so `get_document` omits `text_source` on the 22 OCR documents (checked live on
   `wy-eo-2023-02`). Fix: move the key under `mcp:`. Trigger: any agent reading OCR text through the server."

## Sources

Toolkit, `OregonAI/corpus-toolkit` at v1.37.1 (`9e806be`), all F:

- `CONTEXT.md` (ingest primitives, stub); `docs/adr/0016-ingest-primitives-are-shared-orchestration-is-local.md`,
  `0017-a-stub-is-a-document-with-content-mode-stub.md`,
  `0018-a-challenged-host-may-be-fetched-with-curl-under-the-same-user-agent.md`,
  `0019-the-default-user-agent-is-the-conventional-crawler-form.md`
- `corpus_toolkit/schemas/document.frontmatter.v1.schema.json`; `corpus_toolkit/config.py`;
  `corpus_toolkit/validate/frontmatter.py`; `corpus_toolkit/validate/provenance.py`; `corpus_toolkit/documents.py`;
  `corpus_toolkit/repo.py`
- `corpus_toolkit/sources/fetch.py`; `corpus_toolkit/mcp/backends.py`, `server.py`, `framework.py`
- `.github/workflows/validate-frontmatter.yml`

Sibling, `OregonAI/states-government-it` (local `main`, read only), all F:

- `_meta/corpus.yml`, `_meta/domain.yml`, `requirements.txt`, `CLAUDE.md`, `.github/workflows/ci.yml`
- `src/ingest.py`, `src/ingest_common.py`, `src/ingest_docx.py`, `src/check_seed_list.py`, `src/states/__init__.py`
- `docs/research/06-california-curl-transport.md`, `docs/research/08-word-files-and-scans.md`
- `_meta/snapshots/*.docx` (38 files, read with pandoc 3.11) and their `.txt`; `executive-orders/wyoming/wy-eo-2023-02.md`
- Live: States IT MCP `get_document("wy-eo-2023-02")`, 2026-11-19

Fetched with the toolkit Fetcher, 2026-11-19 (sha256 of the bytes received):

- https://secure.sos.state.or.us/oard/view.action?ruleNumber=589-006-0300 — 200, `d74001ba...6811a3`
- https://www.flrules.org/gateway/ruleNo.asp?id=6A-6.0571 — 200, `4a0820d0...d0d6ed`
- https://rules.ok.gov/code — Refused, HTTP 403 (BLOCKED)
- https://wioaplans.dol.gov/node/452151 — 200, `a158a56b...6b5208`
- https://s3.amazonaws.com/PCRN/docs/OR_2020_State_Plan.pdf — 404
- https://s3.amazonaws.com/PCRN/docs/stateplan/OR_2020_State_Plan.pdf — 200, `17c078db...1b826f`
- https://www.oregon.gov/ode/learning-options/cte/fedfund/pages/oregon-cte-state-plan.aspx — 200
- https://www.oregon.gov/ode/learning-options/CTE/FedFund/Documents/CTE%20State%20Plan%202024-28.docx — 200,
  `0b06239e...8308d6`; and the nine appendix files linked from the same page (A-F, H, I, J), each 200

Platform lookups (OregonAI Corpus gateway, 2026-11-19, `_gateway.complete: true`), F:

- `resolve_citation("20 U.S.C. 2342")`: resolved in no corpus
- `search` in federal-reference for Perkins: `pl-115-224`, "Strengthening Career and Technical Education for the
  21st Century Act (Perkins V)", Pub. L. 115-224
