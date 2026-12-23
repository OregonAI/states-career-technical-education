# states-career-technical-education

Full-text mirror of how state governments govern career and technical education (CTE), including
their Perkins V state plans, served to AI agents for cross-state comparison. Non-authoritative: every
document cites its official source. The states held are the files in `_meta/sources/` (listed in `llms.txt`).

- **What and why:** `docs/spec.md`. Its Corpus rules and Perkins plans sections are what every seed
  list and ingester follows; read them before seeding or fetching. Scope, inclusion test, CTE term list and tags:
  `_meta/domain.yml`. The owner's decisions behind the spec: issue #6.
- **Adding a jurisdiction:** `docs/playbook-add-a-jurisdiction.md` (the procedure, step by step).
- **Work queue:** GitHub issues on `OregonAI/states-career-technical-education` (`docs/agents/issue-tracker.md`).
- **Folder rules** load when you work there: `_meta/`, `src/`, `docs/`, and
  `.claude/rules/documents.md` for the six content folders.

## Workflow

Seed list proposed → ingest (only what the list names) → `env -u PYTHONPATH scripts/gates.sh` green → PR → owner review.
Branch off `main`, one PR per issue, rebase to update (the org squash-merges). The owner merges, and the merge is the approval.

**A PR holds one state, or up to five (owner ruling, 2026-12-14).** Each state is one commit of new files:
`_meta/sources/<state>.yml`, `src/states/<state>.py`, `tests/<state>/`, `tests/fixtures/<state>/`, the documents
and snapshots, `changelog.d/<state>-*.md`; a final commit regenerates the generated files. No other shared file is edited, with two exceptions: a state PR may add terms to the CTE term list in
`_meta/domain.yml` when its seed list relies on one (the owner approves that in the PR review), and the
first state's PR sets `source_manifest_path: "_meta/sources"` in `_meta/corpus.yml` (it is `null` while
there is no state file; a test fails if it is not set then). Then run `scripts/regen.sh`: it rebuilds the
generated files (`_meta/graph.json`, `STATUS.md`, `llms.txt`, `CHANGELOG.md`). Commit them last, and after
every rebase run it again: it is the whole resolution of a conflict in any of them (`scripts/regen.sh`,
`git add -A`, `git rebase --continue`), and git may also merge them cleanly into stale content, which
`scripts/gates.sh` catches.

## Hard rules

1. **Source or stop.** Every word of a document comes from the fetched official source.
   When a source is unreachable or unparseable, make the entry a stub and say so.
2. **The owner's merge approves the seed list and its documents together (ruling, 2026-12-14).** An agent may
   fetch what its proposed seed list names, through `make_fetcher`. Nothing enters by crawling; refusals become stubs.
3. **This repo holds content, not shared code.** A feature another policy domain would
   need belongs in `OregonAI/corpus-toolkit`. Code here is this domain's ingester and checks.
   `perkins_plan` is declared in `corpus.yml`; no toolkit change.
4. **Gates are scripts.** `scripts/gates.sh` is the gate. Report its output as it printed,
   failures included.
5. **Leave `last_verified` and `verified_by` empty.** The owner fills them at review.
6. **Names in mirrored records are public record.** Commit them as published.
7. **Fetch only through `src/ingest.py` `make_fetcher`.** It follows states-government-it's toolkit
   fetch rules (spec, Corpus rules 9). Nothing else is done to get past a refusal.
8. **No drift runs** from a build or review task (`corpus-detect-changes` writes `DRIFT.md` and state files).
9. **Word, PDF and HTML files are read by the toolkit** (`corpus_toolkit.docx_to_text`, ADR-0020;
   `pdf_to_text`, `pdf_pages`, `pdf_ligatures` and `html_reader`, corpus-toolkit#267). A change to how
   they are read is a toolkit change; nothing here copies the readers.
10. **Extra document fields go under `mcp:` in `corpus.yml`, never `plugins:`** (states-government-it#68).

## Found a defect? Fix it in the change you are making.

A defect is anything that gives a wrong answer: a check that checks nothing, a documented
command that fails, a stale claim, wrong or incomplete data, a workaround.

Open an issue only when one of these holds:

1. It needs a decision that is the owner's to make. Label it `ready-for-human`.
2. The fix would make this change's diff hard to review.
3. The fix is in a file this change does not touch, or in another repo. File it in the
   repo that owns the fix (toolkit defects go to `OregonAI/corpus-toolkit`).

An issue states what is wrong, how it was found (the command or the data), what it breaks,
what would fix it, and its **trigger**: the condition under which it starts to matter. With
no trigger, write a comment at the site instead. At most two issues per task: more than two
findings is one issue naming the pattern. A review finding fixed in the same change is
already tracked. If you cannot file, hand the owner the issue text in your final message.

## Commands

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # once
env -u PYTHONPATH scripts/gates.sh                                     # before every commit
```

Word files need pandoc 3.11 (3.1.3 drops text); PDFs need poppler-utils 24.02 (Ubuntu 24.04).
Commit identity is repo-local (`git config user.email`); keep it.
