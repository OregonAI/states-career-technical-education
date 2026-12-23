# Shared fixtures

Real bytes, used only to test the shared flow (PDF, Word, portal pages). They are not corpus content. Both were
copied unchanged from `OregonAI/states-government-it` `tests/fixtures/` at its main:

- `eis-memo-cloud.pdf` (Oregon Enterprise Information Services memo, "Mandatory Cloud Services"), from `oregon/`.
- `wa-metadata-standard-187-10.docx` (WaTech Standard 187.10, "Metadata Standard"), from `washington/`.

State-specific fixtures go in `tests/fixtures/<state>/`.

`dol-portal-mn-a.html` is the committed snapshot of Minnesota's Perkins plan block a on the DOL WIOA State Plan Portal
(`_meta/snapshots/mn-perkins-plan-a.html`, fetched 2026-11-19), copied unchanged, for `tests/test_dol_portal.py`.

The HTML and PDF fixtures of the format readers moved to the toolkit with the readers (corpus-toolkit#267).
