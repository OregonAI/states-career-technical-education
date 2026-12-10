# src: this domain's ingester and checks

- **Test first.** Write the failing test in `tests/`, watch it fail, then write the code. Tests fake the
  network. The `unit-tests` job in `.github/workflows/ci.yml` already runs them.
- **Use the toolkit's primitives:** `Fetcher` for fetching, `record_snapshot` for snapshots and hashes,
  `write_document` for documents. `ingest.py` shows the shared flow.
- **One module per state: `src/states/<state>.py`**, found by name (no registry to edit). It defines only the
  hooks the state needs (the contract is in `src/states/__init__.py`). It imports from the shared modules and
  the toolkit (`corpus_toolkit.docx_to_text` for Word), never from another state or `ingest.py`; cleanup two states need moves to
  a shared module beside `ingest_common.py`. PDFs, Word files and Excel workbooks are shared; there is no OCR yet, so a scanned PDF is a stub.
- **Shared readers (#87), one copy each; a state passes in only what its source differs on:**
  `ingest_common.py` (whole PDFs, dates, identity text); `html_reader.py` (the HTML tree: `decode` and `parse` for bytes, `parse_text` for a page or cut that is already text, `find`, `render` with its `skip`, `trim`, `glue`, `marker` ("" writes no marker; `dot_bullets` writes `• ` for a bullet, as Colorado, Delaware and Idaho print it) and `link` options; a table row ends at its last pipe, with no space after it when the last cell is empty; bytes the charset cannot decode raise `UndecodableBytes`, never U+FFFD);
  `dol_portal.py` (a Perkins block on the DOL WIOA State Plan Portal: `portal_to_text` with the state's prompt rule,
  `portal_blocks_to_text`); `perkins_pdf.py` (a Perkins plan cut from one PDF: layout pages, `pdftohtml` elements,
  `remove_prompt_lines`, `cut_between`, `cut_lines`, `font_sizes`, `heading_type`, `flagged_lines_at`; `heading_guide_lines` is the rule for heading lines that carry Plan Guide wording behind the plan's own label, kept as published under the owner decision of 2026-12-09, and `HEADING_LINES_KEPT` is its one switch, read by the state module; the state keeps its rule for which line is a Guide prompt).
  A fix to one of these reaches every state that uses it, so re-derive them all (compare every document with its
  committed `.txt`) and list each document whose text changes.
- **Fetch honestly, with states-government-it's toolkit rules:** the toolkit's User-Agent and per-host rate
  limit, as shipped, plus its curl transport on a challenge (ADR-0018), all through `ingest.make_fetcher`.
  A host that still refuses is an error to report, and the entry becomes a stub.
- **Per-source cleanup lives in the state's `to_text` hook**, one function per source format, each with a
  test built from a real snapshot in `tests/<state>/` (fixtures in `tests/fixtures/<state>/`; tests of the
  shared flow stay in `tests/`). `tests/seedutil.py` writes a temp seed directory.
- **Every generated file has a `--check` mode** and a step in both `scripts/gates.sh` and the `generated`
  job in `ci.yml` (`tests/test_gates_parity.py` fails if they differ), and is rebuilt by `scripts/regen.sh`.
- **A check must be able to fail.** Prove it by running it once against a broken input, and keep that
  proof as a test.
- **Pin every dependency exactly** in `requirements.txt`, with the reason.
- **Shared tests do not pin today's counts.** A state's PR adds files only (CLAUDE.md, Workflow).
- Search, filters, `compare` and `coverage` are toolkit features: build them in `OregonAI/corpus-toolkit`
  and move this repo's pin.
