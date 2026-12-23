---
paths:
  - "statutes/**"
  - "rules/**"
  - "executive-orders/**"
  - "policies/**"
  - "perkins-plans/**"
  - "procedures/**"
---

# Documents

One instrument per file at `<type>/<state>/<id>.md`, written by the ingester from an approved seed entry
(`_meta/sources/<state>.yml`). Start from `_meta/templates/document.md` (its `corpus:` is this corpus's id).

- **`## Full text` is verbatim** from the committed snapshot, complete, in source order. The provenance gate
  diffs it. Your own words go only in `## At a glance`, `## Curator notes` and `## Cross-references`.
- **Regenerate, don't hand-edit.** To change a document's text, fix the ingester and run it again, so the text
  and its hash stay tied to the snapshot.
- **`jurisdiction` is the state**, the name of its file in `_meta/sources/`, and matches the folder. `tags` come
  from the same file. `doc_type` matches the content folder.
- **`source_url` is the official page** the text was fetched from. `source_sha256` comes from
  `corpus_toolkit.repo.hash_snapshot`.
- **Dates are transcribed** from the source. A date the source does not print stays empty.
- **A stub has no document file.** It lives only in the seed list.
- **Word files** (`.docx`) are read with pandoc 3.11 by the toolkit reader (`corpus_toolkit.docx_to_text`). A form or blank template stays a stub.
  A legacy `.doc` stays a stub. A scanned PDF (no text layer) is a stub until OCR is wired in (`src/ingest.py` has none yet).
- **PDFs** are read by `pdftotext -layout`. Where a page has an invisible second copy of its text, or two panels side by side that the
  layout would interleave, `corpus_toolkit.pdf_pages` reads the page as its rule says (and the curator note of that document says so); a state may also opt in to the
  running-text columns rule (`src/CLAUDE.md`: Missouri's rule slices do). Where
  that is not certain the PDF is refused and the entry stays a stub.
  Readers that cut pages themselves (`perkins_pdf.layout_pages`, 21 state modules) do not repair such a page: they run the same detection and
  refuse the PDF, so an unrepaired doubled or two-panel page is never published.
  A PDF that draws a glyph its font reads as one of t f i l h yet sets at least 1.3 times as wide as the narrowest code the PDF draws for that letter in that font (a "tt" ligature
  read as "t": "Commitee") is refused by both shared readers and by Wisconsin's Legislature reader (`corpus_toolkit.pdf_ligatures`) unless the state module proves the glyph and restores the
  words it proved, or `_meta/ligature-clearances.yml` records that its glyphs were examined and decode to intact words.
- **Excel workbooks** (`.xlsx`) are read by the toolkit's reader (`corpus_toolkit.xlsx_to_text`, openpyxl 3.1.5 from the `[xlsx]` extra). Every visible sheet is read, then any hidden sheet that holds text
  under a line marking it hidden; hidden rows and columns are skipped and counted; dates show as Excel (en-US) shows them. A blank form or
  template stays a stub, and a macro workbook (`.xlsm`), a password-protected file or a legacy `.xls` is refused.
- **Perkins plans:** the federal Plan Guide's prompt wording is left out; an appendix that reproduces another
  instrument points to that instrument's document.
- The file name equals `id`: lowercase letters, digits and hyphens.
- Only documents live in these folders: every `.md` here is validated as one.
