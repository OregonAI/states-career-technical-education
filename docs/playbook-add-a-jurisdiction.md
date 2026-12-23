# Playbook: adding one jurisdiction

How a state, DC or territory is added to this corpus, as the rollout waves actually did it. It replaces the
procedure text of issue #23 (spec, Build order step 7), which was written before the pilot and never updated.
Each step can be checked. Evidence is cited by PR and issue number; where practice and #23 differ, the
difference is listed at the end, with the owner's ruling of 2026-12-14 where there is one.

The rules this repo holds as rules are in `../CLAUDE.md` (Hard rules), `../src/CLAUDE.md`, `../_meta/CLAUDE.md`
and `spec.md` (Perkins plans, Corpus rules). This file does not restate them; it says in what order they are
applied and what the waves learned. A step marked **PROPOSAL** is not a rule until the owner says so; the three
rulings of 2026-12-14 (PR size, approval, done) are rules.

State of the rollout, measured on `main`: 51 seed files in `_meta/sources/` (every jurisdiction but Puerto Rico,
which has none because no fetched page printed an official address, #94). Nothing else is left to "start":
every later change to a jurisdiction is a follow-up to its ticket, built the same way.

## 1. Before any fetch

- [ ] **The ticket exists** (`Add <jurisdiction>: seed list and ingest`) and carries the leads from
  `research/06-current-plan-sweep.md`. Leads are for discovery; no title, citation, date or URL is copied from them (#23, #84).
- [ ] **The owner's merge approves the seed list and the documents together (ruling, 2026-12-14).** Hard rule 2;
  `_meta/CLAUDE.md`. An agent may fetch what its proposed seed list names, through `make_fetcher`; nothing
  enters by crawling, and a refusal becomes a stub. Where the owner approves a host or a route in a comment or a ruling, the seed file's header records the
  approval and the date (Montana's two hosts, #125; Connecticut and Illinois, #111).
  - Wave 1 (#84) was fetched "on the owner's instruction to run the wave
    overnight, with approval to happen here", and says so. The ruling of 2026-12-14 makes that the rule. See "Differs from #23 as written".
- [ ] **An address that no fetched page prints is not requested.** Two waves had agents request addresses
  they had built or remembered (#93 and #94 say so; #93 says of its other states that none did): Michigan, Mississippi and Massachusetts (#93), Pennsylvania's mistyped PDF
  names (#94). Each was disclosed and some were dropped. A state that prints none gets no seed file and no
  request (Puerto Rico, #94); ask the owner for the address (#125 did, and the owner approved two hosts).

## 2. Layout: new files only

One jurisdiction adds, and edits nothing else (`../CLAUDE.md`, Workflow):

| What | Where |
|---|---|
| Seed list | `_meta/sources/<jurisdiction>.yml`; file name is the `jurisdiction`; ids start with the USPS code, `watch-<code>-` for an index page (#83) |
| State hooks | `src/states/<jurisdiction>.py`, only the hooks the state needs (contract: `src/states/__init__.py`); never imports another state or `ingest.py`. A state whose sources need no cleanup has none (New Hampshire, New Mexico) |
| Tests and fixtures | `tests/<jurisdiction>/`, `tests/fixtures/<jurisdiction>/`; fixtures cut from real snapshot bytes |
| Documents and snapshots | under `<type>/<jurisdiction>/` and `_meta/snapshots/` |
| Changelog | `changelog.d/<jurisdiction>-<slug>.md`, first line `type: <Type>` |

- [ ] Shared files are not edited. Two exceptions, each owner-approved in the PR review: new terms in `cte_terms`
  (`_meta/domain.yml`, #79, #93, #94), and the first state's `source_manifest_path`. A term from one state
  applies to every state, so list each new term in the PR body (#93 Maryland, #94 Ohio).
- [ ] Generated files (`_meta/graph.json`, `STATUS.md`, `llms.txt`, `CHANGELOG.md`) are rebuilt by
  `scripts/regen.sh`, never edited.

## 3. Find the instruments

Apply the inclusion test and term list in `_meta/domain.yml`, in the order given in `_meta/CLAUDE.md`: current
Perkins plan, CTE statutes, CTE rules, executive orders in force, board policy, binding procedures, binding
designation lists, then the index page for each as `watch_only`.

- [ ] **Every official index row ends as a document, a stub with a true reason, or a `left_out:` item.**
  `check_seed_list.py` requires the record.
- [ ] **Bytes, not summaries.** Every title, citation, date and URL is copied from bytes the Fetcher returned in
  that run. Maryland's statute addresses built from a page's own script were each confirmed from a snapshot (#93).
- [ ] **A 200 is not proof** (spec, Corpus rules 10). The ingester refuses bytes that do not print the cited
  instrument (`identity_text` where the file prints a different title).
- [ ] **In force only.** Read the status column; a replaced instrument leaves with its document (spec, Corpus rules 8).
- [ ] **Perkins plan source.** A combined plan comes from the DOL WIOA portal, cut to its Perkins sections; a
  Perkins-only plan comes from the agency's own file. Plan Guide prompt wording is not mirrored: a block that
  still carries it stays a stub, with the lines named (#94 Pennsylvania, #95 South Dakota and Texas, #132).
- [ ] **Text that is not the page's words is not mirrored as if it were.** OCR under screenshots, ligature code
  points and unlabelled scans are open as #120; a document carrying one is reported, not silently cleaned.
- [ ] **A reader gap is not patched in the state.** See step 6.

## 4. Fetch

- [ ] **Only through `src/ingest.py` `make_fetcher`** (Hard rule 7): the toolkit's User-Agent, rate limit and
  curl transport on a challenge. In wave 1 a build agent tried a raw `curl`; the permission system denied it
  and nothing was sent (#84). That is the shape of the incident to report, not to repeat.
- [ ] **One GET per address, one at a time.** #107 records "70 requests through the repo fetcher, one at a time"
  and one refusal not retried; #125 and #131 name each address fetched.
- [ ] **Content signals are honoured.** Maryland's `regs.maryland.gov` printed "Please do not scrape" and
  `ai-train=no, use=reference` was met by reading about 80 pages one at a time; the owner was asked to rule
  rather than the agent deciding (#93). The owner's ruling of 2026-12-16: a site that asks not to be scraped is read from the
  official bulk download it points to, one request per file, pinned to a commit, and no page of the site is requested again
  (spec, Corpus rules 11; Maryland's regulations and the D.C. Code are held that way, through `src/open_law_xml.py`).
- [ ] **No drift runs, no API endpoints, no unofficial copies** (Hard rule 8; spec, Corpus rules 2).

## 5. Stubs and left-out items

A stub is a seed entry with `stub: true`, `stub_reason` and a non-empty `issuing_body`, and no document.

- [ ] **Blocked hosts are recorded, never worked around.** The first wave's table of host, what was seen
  (403 and a Cloudflare challenge, an incomplete TLS chain, a captcha page served as 200, a 500) and what is
  missing because of it is the model (#84). A remedy goes to the owner as a decision: TLS chain supplements for
  Arkansas, Connecticut and Illinois hosts were approved and built (#90), as New York's was (#106; #101, the
  first PR for it, was closed unmerged).
- [ ] **Other true reasons seen in the waves:** script-loaded shell with no text (Alabama and Indiana codes,
  Montana's rules host, #125, #121); scanned PDF with no OCR (#121 Alaska); copy-protected file; blank form or
  template (out by type); `.doc` with no reader (25 stubs, #133); the ED portal, held only in ED's log-in portal (#11).
- [ ] **A reason is re-checked when the snapshot is kept.** Stubs were lifted later without a fetch once a reader
  could read the kept snapshot (#106, #132, #133). A stub whose snapshot was not kept needs a fetch, and
  is listed for one (#97, #103).
- [ ] **A 404 is not a withdrawal.** Arizona's A.R.S. 15-781.01 answered 404; it was left out only because the
  Title 15 index of record lists no such row (`_meta/sources/arizona.yml`, `left_out`). Illinois's ICCB site
  answered 404 on the one request made to it; the entry is a stub that says the site appears to have moved
  (`_meta/sources/illinois.yml`). Before a document is removed or a source declared gone, read the listing of
  record and the number; a replacement is checked for what it says it replaces. (The last clause is
  **PROPOSAL**; the repo's rules say only "in force only".)
- [ ] **`last_verified` and `verified_by` stay empty** (Hard rule 5); the owner fills them at review.
- [ ] **Names are committed as published** (Hard rule 6).

## 6. Shared code: reader fixes go in the shared reader

State agents were told to stub the affected source and report, never to patch shared code (#97, #103), and the
first fix path was a separate PR on shared code.

- [ ] **A reader defect is fixed once, in the shared reader, test first,** with a fixture cut from a snapshot
  already in the repo: `dol_portal.py`, `perkins_pdf.py`, `ingest_common.py`; the PDF,
  HTML, Word and Excel readers are the toolkit's and are fixed there (toolkit ADR-0020). Never in a state hook: issues #100, #108 and #116 (#116 is still open) each asked for private parsers, decodes and regex flatteners to move onto the shared readers (done in PRs #109, #115, #118 and #123), because a private copy does not
  receive the next fix and a replacing decode can write U+FFFD.
- [ ] **A fix lists every document whose text changes, and the reason.** A document may change only where the new
  text is more faithful to the snapshot bytes: #135 changed 314 rows in nine documents, each a single leading space;
  #132 and #133 changed none and lifted four stubs.
- [ ] **Re-measure the issue's counts on `main` first.** #132 found the second half of #97 already fixed; #133
  found two of four #103 items already on `main`.
- [ ] **A change to one pilot document's text or a pinned hash is held for the owner** (#135 held Oregon's
  `or-perkins-plan-app-h` because `_meta/perkins-crosswalk.yml` pins its hash).

## 7. Build, review, gate

- [ ] **Test first.** Failing test, then code (`../src/CLAUDE.md`). A check must be able to fail.
- [ ] **A review separate from the build** read the seed list and re-derived documents from snapshot bytes (#79,
  #84, #93 to #96, #107: Opus reviewers under the code-review skill; #79 used three, Standards, Spec and Records). A fix pass followed and, as the PR bodies say, was usually not
  reviewed again; say so in the PR.
- [ ] **Regen is the last commit.** `env -u PYTHONPATH scripts/regen.sh`, then `git add -A`. After every rebase run
  it again; it is the whole resolution of a conflict in a generated file (`../CLAUDE.md`).
- [ ] **`env -u PYTHONPATH scripts/gates.sh` on a clean tree prints `ALL GATES PASSED`,** run by the person opening
  the PR and quoted as printed, failures included. It takes minutes; CI also runs a link check the script does not.
  Shared tests do not pin counts, so a new state does not break another's test.

## 8. The PR

- [ ] **One PR per group of at most five jurisdictions (ruling, 2026-12-14), off `main`, one commit per state of only that state's files, then
  one regen commit** (#84). **One PR at a time:** open the next group only off `main`, not off an open PR. Rebase to update; the org squash-merges, so do not stack PRs. The owner merges.
- [ ] **The PR body gives:** counts per jurisdiction by type; every stub with its reason, grouped; every
  left-out item the owner must rule on; blocked hosts; process incidents; new terms; what was checked and what
  was not (#84, #93, #94, #95, #96).
- [ ] **`Refs`, not `Closes`, while a ticket has stubs or owner decisions** (#84 onward; see "Done" below).

## 9. Pins and releases belong to the owner

- [ ] **The corpus-toolkit pin moves in its own PR** (#91, #112, #113, #124, #136) with its pin test and, when
  the keyword leg changes, the eval baseline (`--write-baseline`, never by hand). A state PR does not move it.
- [ ] **`_meta/ligature-clearances.yml`, a crosswalk hash and the eval baseline** are not edited to make a gate
  pass; each needs the examination or the owner's say recorded in the file.

## Done

What #23 says: "`scripts/gates.sh` passes on a clean tree after the wave is combined."

What the waves show: that line was met by every wave PR, and six tickets were closed on it (#79 closed #17, #18,
#36 and #38; #81 closed #24 and #25; pilot #77 closed #19). Issue #121 measured it
on 2026-12-11 and found four of them with remaining work: Minnesota #19, Alabama #24, Alaska #25 and Indiana #38 each had stubs that were not blank forms,
or one of the four things (Perkins plan blocks A to D, statutes, rules, agency policy or procedure) not held. From
wave 1 on (#84) the wave PRs say `Refs` (#84: "not closed by this PR"; #94 to #96: "each stays open").

**Rule (owner ruling, 2026-12-14; it was this file's proposal): a jurisdiction is done when**

1. the gate prints `ALL GATES PASSED` on the clean tree (as now); and
2. for each of the four things, the seed file holds a document or says why none is held (a stub, or a `left_out:` item
   naming the instrument and the reason); and
3. every stub is one of: a blank form or template (out by type), the ED portal stub (#11), or a stub whose true
   reason names what would lift it (a host to ask about, a reader gap with its issue number, an owner decision);
   and
4. the ticket's closing comment lists, per stub, that reason, as #121's list does; and
5. a ticket with an owner decision outstanding stays open.

The ticket is closed by the owner, not by the PR that merges it.

## Differs from #23 as written

| #23 says | Practice was | Evidence |
|---|---|---|
| "Starts when the pilot is done: #16-#22 closed" | Waves started while the pilot's test set, crosswalk and deploy (#20 to #22) were open; the pilot's test set merged 2026-12-11 (#118), after nine waves | #79 to #96, #118 |
| "Before wave A starts, update this playbook" | Never done; this file is that update, written after all waves | #23 has no comments |
| Four waves of 12 jurisdictions, A to D, by the lists in #23 | Eight first-pass PRs of 2 to 15 states, not in the alphabetical lists: 4 (#79, two pilot), 2 (#81), 5 (#84), 10 (#88), 15 (#93), 5 (#94), 5 (#95), 4 (#96); then single-state or small follow-ups (#107 New York, #111, #125, #131) | PR titles and bodies |
| "Three at a time" | The PR bodies do not record concurrency; what they record is one worktree per state off `main` | #84 |
| "One PR per wave", branches "combined" | Matches, with a PR that replaced others (#88 replaced #85 and #86; #93 replaced #92) | #88, #93 |
| `CLAUDE.md`: "One state = one PR" | Wave PRs hold several states, one commit each plus one regen commit. Ruled 2026-12-14: a PR may hold several states, one commit per state plus a final regenerate commit, capped at five states; `../CLAUDE.md` now says so | #84, `../CLAUDE.md` |
| "`scripts/regen.sh` runs after combining" | Matches; it is also the last commit and rerun after each rebase | #84, `../CLAUDE.md` |
| "Owner approves the seed list before any fetch" (Hard rule 2) | Wave 1 was fetched on a standing overnight instruction, approval at the PR; the PR says so. Later wave bodies do not state when the approval was given. Ruled 2026-12-14: the owner's merge is the approval; an agent may fetch what its proposed list names, through `make_fetcher`; the merge approves the list and the documents together | #84 |
| "Done when `gates.sh` passes" | Not enough. Ruled 2026-12-14: the five-part rule in "Done" | #121 |
| "Each jurisdiction has its own ticket ... closes" | Wave PRs used `Closes` for the first two (#79, #81), then `Refs` | #79, #81, #84 |
| "Blocked hosts become stubs, with no workarounds" | Matches, and the owner then approved remedies case by case: chain supplements (#90, #106), the Excel reader (#106), Montana's hosts (#125) | cited |
| Not in #23: shared reader fixes, the owner's rulings, the toolkit pin | Each became its own PR (#89, #106, #109, #115, #118, #123, #132, #133, #135; pins #91, #112, #113, #124, #136) | cited |
| Spec Build order step 7: "following a playbook issue" | The playbook is a file here (the sibling's playbook is its issue #13). `docs/CLAUDE.md` says "work items are GitHub issues, not files here": a procedure is not a work item, so the file is in `docs/`, named like the spec's own word for it | `docs/CLAUDE.md` |
