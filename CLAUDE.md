# states-career-technical-education

Full-text mirror of how state governments govern career and technical education (CTE), including
their Perkins V state plans, served to AI agents for cross-state comparison. Non-authoritative: every
document cites its official source. The states held are the files in `_meta/sources/` (listed in `llms.txt`).
A research tool for a policy analyst, not a product.

- **What and why:** `docs/spec.md` (once its PR is merged; until then the research notes in `docs/research/`).
  Scope, inclusion test, CTE term list and tags: `_meta/domain.yml`.
- **Work queue:** GitHub issues on `OregonAI/states-career-technical-education`.
- **Folder rules** load when you work there: `src/` (coding standards), `_meta/`, and `.claude/rules/documents.md` for the six
  content folders (`statutes/`, `rules/`, `executive-orders/`, `policies/`, `perkins-plans/`, `procedures/`).

## Workflow

Seed list approved by the owner, then ingest, then `env -u PYTHONPATH scripts/gates.sh` green, then PR,
then owner review. Branch off `main`, one PR per issue, rebase to update (the org squash-merges). The
owner merges.

**One state = one PR of new files:** `_meta/sources/<state>.yml`, `src/states/<state>.py`, `tests/<state>/`,
`tests/fixtures/<state>/`, the documents and snapshots, `changelog.d/<state>-*.md`. A state PR may also add
terms to the CTE term list in `_meta/domain.yml` when its seed list relies on one; the owner approves
that in the PR review. No other shared file is edited. Then run `scripts/regen.sh` (it rebuilds `_meta/graph.json`, `STATUS.md`, `llms.txt`, `CHANGELOG.md`),
and run it again after every rebase. The first state's PR also sets `source_manifest_path: "_meta/sources"`
in `_meta/corpus.yml` (it is `null` while there is no state file; a test fails if it is not set then).

## Corpus rules (docs/spec.md, Corpus rules)

1. **Seed list per state.** Every document enters through a seed list an agent proposes and the owner
   approves. Nothing enters by crawling. An entry names the instrument and citation, its official URL,
   its instrument type, and its tags, including the level tags (`level-*`): at least one, and all four for a Perkins plan.
2. **Official sources only.** Text comes from the official state or federal host, never a third-party copy.
3. **Oregon's ORS and OAR are fetched here** from the official sites even though
   executive-regulatory-frameworks (ERF) holds them; each such document records the matching ERF id.
4. **Cutting.** A statute chapter is whole only when the whole chapter is CTE law (ORS 344), and the
   out-of-scope sections that come with it are recorded; CTE provisions elsewhere are section slices.
   A rule division is whole only when every rule in it is CTE (OAR 581-044); otherwise single rules.
5. **Tags are per document**, set in the seed list. No per-passage tagging.
6. **Stubs.** A known instrument that is not public, is out by type (agreements, forms), or whose host
   refuses an honest fetch is a stub: title, issuer, citation, link and reason. No unofficial copy.
7. **Provenance.** Source URL, fetch date, content hash and, where the source gives one, the effective date.
8. **In force only.** A replaced instrument is removed; git history is the record.
9. **Access.** Fetches follow states-government-it's toolkit rules: the toolkit Fetcher's honest User-Agent
   (no browser User-Agent), its rate limit, and its curl transport on a challenge (ADR-0018), which sends the
   same User-Agent. Nothing else is done to get past a refusal. Content signals are honoured: this corpus uses text
   for reference and retrieval and never trains on it, so `ai-train=no, use=reference` permits it.
   robots.txt is set aside for the pilot, as in states-government-it.
   **Florida's frameworks incorporated by rule stay out until counsel answers (#11):** do not seed them.
10. **Check the bytes.** An HTTP 200 is not proof: the ingester checks that the bytes are the cited
    instrument (title or number printed in the file).
11. **Perkins plans.** One document per Plan Guide block where the source marks them, else one per
    published file. The federal Plan Guide's prompt wording is left out. Each year's plan replaces the
    last under the same ids. Combined plans come from the DOL WIOA portal, cut to the Perkins sections.

## Hard rules

1. **Source or stop.** Every word of a document comes from the fetched official source. When a source is
   unreachable or unparseable, make the entry a stub and say so.
2. **The owner approves the seed list before any fetch.**
3. **This repo holds content, not shared code.** A feature another policy domain would need belongs in
   `OregonAI/corpus-toolkit`. Code here is this domain's ingester and checks. `perkins_plan` is declared in
   `corpus.yml`; no toolkit change.
4. **Gates are scripts.** `scripts/gates.sh` is the gate. Report its output as it printed, failures included.
5. **Leave `last_verified` and `verified_by` empty.** The owner fills them at review.
6. **Names in mirrored records are public record.** Commit them as published.
7. **No drift runs** from a build or review task (`corpus-detect-changes` writes `DRIFT.md` and state files).
8. **`src/ingest_docx.py` is a copy** of the one in states-government-it (header names the commit). Change it
   there first; OregonAI/corpus-toolkit#219 replaces both.
9. **Extra document fields go under `mcp:` in `corpus.yml`, never `plugins:`** (states-government-it#68).

## Found a defect? Fix it in the change you are making.

A defect is anything that gives a wrong answer: a check that checks nothing, a documented command that
fails, a stale claim, wrong or incomplete data, a workaround. Open an issue only when it needs an owner
decision (label `ready-for-human`), the fix would make this diff hard to review, or the fix is in a file
this change does not touch or in another repo (toolkit defects go to `OregonAI/corpus-toolkit`). An issue
states what is wrong, how it was found, what it breaks, what would fix it, and its trigger. If you cannot
file, hand the owner the issue text in your final message.

## Commands

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # once
env -u PYTHONPATH scripts/gates.sh                                     # before every commit
```

Word files need pandoc 3.11 (3.1.3 drops text); PDFs need poppler-utils 24.02 (Ubuntu 24.04).
Commit identity is repo-local (`git config user.email`); keep it.
