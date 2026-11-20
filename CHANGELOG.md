# Changelog — State Career and Technical Education Policy

Keep a Changelog format; ISO dates. Change types: Added, Source-Updated,
Superseded, Repealed, Removed, Verified, Fixed, Security.
Repo-curation dates only — official effective dates live in frontmatter.

## [Unreleased]

### Added
- Oregon: 83 documents, each the full text of an official source fetched through the corpus Fetcher on 2026-11-19. 9 statutes (ORS chapter 344 whole, 8 sections of ORS 327, 341 and 660), 52 rules (OAR 581-044 as a division, single rules of 581-017, 584-230, 584-420, 589-006 and 589-007), 11 Perkins V plan files (the state plan, Appendices A to J except the portal-held parts), 10 procedures (the CTE Policy Guidebook, the Community College Policy and Process Book, the application guide, the work-based learning handbook, four Secondary Career Pathways files, two needs assessment guides, the secondary Integrated Needs Assessment and the postsecondary guide) and 1 policy (the Statewide CTE Advisory Council charter). Two instruments are stubs (the Perkins Web Portal parts of the plan, and the IRC Approved List spreadsheet) and 28 pages are watched. Statute and rule documents record the id of the matching executive-regulatory-frameworks record as `erf_id` (served by the MCP server), a single rule prints the effective date of its latest history entry, and a whole ORS chapter prints its edition as the source version. Five CTE terms were added to `_meta/domain.yml` for the seed list.
- Corpus scaffold from corpus-template, pinned to corpus-toolkit v1.37.1, with zero documents: the domain pack (`_meta/domain.yml`: scope, inclusion test, CTE term list, system-mission rule, 16 tags, 6 instrument types, out list), `corpus.yml` (`perkins_plan` declared, six content roots, `mcp:`), the per-state layout of states-government-it (`src/states/`, `src/ingest.py`, `src/ingest_common.py`, `src/check_seed_list.py`, `scripts/regen.sh`, `scripts/gates.sh`, `changelog.d/`), the Word reader copied from states-government-it, tests and CI.
