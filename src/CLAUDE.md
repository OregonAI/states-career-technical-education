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
  `ingest_common.py` (whole PDFs, dates, identity text); `html_reader.py` (the HTML tree: `decode` and `parse` for bytes, `parse_text` for a page or cut that is already text, `find`, `render` with its `skip`, `trim`, `glue`, `marker` ("" writes no marker; `dot_bullets` writes `• ` for a bullet, as Colorado, Delaware and Idaho print it) and `link` options; a table row is one line, its cells joined by ` | `, and an empty first or last cell leaves its pipe with no space outside it (`| b`, `a |`); bytes the charset cannot decode raise `UndecodableBytes`, never U+FFFD). **What the reader writes that is not literal page bytes,** each a rule of the markup and nothing else: a list item's marker is what a browser shows for it, from the `type` attribute of its `ol` or the `list-style-type` of its `style` (`a.`, `i.`, `A.`, `I.`, none for `none`), counted from `start` and from an item's own `value` (read only when it is plain digits, which is stricter than a browser: `value="3."` or `"3a"` is ignored here and a browser reads 3; no held page has one) (so `c.` for a third item); these markers are what the browser shows, not bytes of the page; the stylesheet and class names are not read, so a state whose page styles a list only that way passes `marker`. A table is read as the blocks in its cells, not as rows, only when the markup says so: `role="presentation"` or `none`, a `summary` that says "for layout", "layout only" or "layout table", one cell in every row with no `th` and no `caption`, or (`border="0"`, no `th`) a cell spanning columns that holds three paragraphs or more. Where none of these holds the table stays rows, however much it looks like layout (a bordered table of contents with no `summary` is rows); a list in a cell of a table that stays rows is written inline with its markers and its indentation (a nested item is set off by more spaces than a top-level one; the cell is not flattened, so the nesting stays readable). Caution: a one-column table is read as blocks, so a one-column table of multi-line records (`name<br>street` in each row) would lose the line that ends one record and starts the next; none is held (every multi-row one-cell table with multi-line cells is a box or wrapper), so give such a page its own rule. A `td` or `th` with no `tr` before it is read in an implied row, as a browser reads it;
  `pdf_pages.py` (pages `pdftotext -layout` cannot read in order, repaired inside `ingest_common.pdf_to_text`, #103: a text layer doubled by an invisible copy (a font with opacity 0 whose text the visible text beside it spells letter for letter) is read once, in the visible copy's own words; two panels side by side (a gutter, six lines on each side, a repeated header, independent baselines) are read one panel after the other. A page that shows either defect and fails the check raises `ValueError`, so the source stays a stub; every other page is left exactly as `pdftotext -layout` printed it. Columns of running text that share one baseline grid, and invisible copies of links inside table cells, are not read: those sources stay stubs);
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
