"""Seam: `src.states.to_text` and the ingest flow for an .xlsx source, over the toolkit's shared reader
(`corpus_toolkit.xlsx_to_text`, whose own behaviour the toolkit tests). Real-bytes tests read the committed snapshots in _meta/snapshots/."""
import io
import shutil
from pathlib import Path

import openpyxl
import pytest
from corpus_toolkit import xlsx_to_text as xlsx_reader
from corpus_toolkit.repo import parse_frontmatter

from seedutil import make_corpus, make_fetcher
from src import ingest as ing
from src.states import to_text


def book(build) -> bytes:
    wb = openpyxl.Workbook()
    build(wb)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def test_the_corpus_reads_workbooks_with_the_toolkits_reader_and_keeps_no_copy_of_its_own():
    import corpus_toolkit.xlsx_to_text as shared
    from src import states
    assert states.xlsx_to_text is shared.xlsx_to_text
    assert not (Path(__file__).resolve().parent.parent / "src" / "xlsx_reader.py").exists()


def test_a_workbook_the_reader_refuses_raises_the_toolkits_error_which_is_still_a_value_error():
    from corpus_toolkit.xlsx_to_text import XlsxReaderError
    with pytest.raises(XlsxReaderError, match="not an .xlsx workbook") as e:
        to_text(b"<html>not a workbook</html>", "xlsx", "procedure", jurisdiction="texas")
    assert isinstance(e.value, ValueError)


def test_to_text_reads_an_xlsx_source_whole_and_refuses_a_slice_it_cannot_cut():
    def build(wb):
        wb.active.title = "One"
        wb.active.append(["a"])
        wb.create_sheet("Two").append(["b"])
    raw = book(build)
    assert to_text(raw, "xlsx", "procedure", jurisdiction="texas") == "One\na\n\nTwo\nb\n"
    with pytest.raises(ValueError, match="no slice for an Excel workbook"):
        to_text(raw, "xlsx", "procedure", jurisdiction="texas", slice_={"section_start": "a", "section_end_before": "b"})


# ---- the ingest flow for a workbook ------------------------------------------------------------------

URL = "https://example.gov/files/credentials.xlsx"
SRC = {"id": "tx-credential-list", "format": "xlsx", "doc_type": "procedure", "jurisdiction": "texas", "url": URL,
       "citation": "Agency, Credential list", "title": "Credential list", "issuing_body": "Agency",
       "tags": ["program-approval", "level-secondary"], "why_relevant": "The approved credential list."}


def credentials() -> bytes:
    def build(wb):
        ws = wb.active
        ws.title = "Credential list"
        ws.append(["Credential list"])
        ws.append(["Code", "Credential"])
        ws.append(["A1", "Welder"])
    return book(build)


def test_derive_reads_a_workbook_and_checks_its_text_names_the_instrument():
    fmt, text = ing.derive(SRC, credentials())
    assert (fmt, text) == ("xlsx", "Credential list\nCredential list\nCode | Credential\nA1 | Welder\n")
    with pytest.raises(ValueError, match="Excel workbook is not the cited instrument"):
        ing.derive(dict(SRC, title="Course codes"), credentials())


def test_a_workbook_is_ingested_into_a_document_whose_notes_say_how_it_was_read(tmp_path):
    cfg = make_corpus(tmp_path, [SRC])
    with make_fetcher(cfg, {URL: (200, credentials())}) as f:
        out = ing.ingest(SRC, f, False, cfg)
    fm, body = parse_frontmatter(out)
    assert fm["source_format"] == "xlsx"
    assert "A1 | Welder" in body
    assert "src/xlsx_reader" not in fm["conversion_notes"] and "corpus_toolkit.xlsx_to_text" in fm["conversion_notes"]
    for want in ("Excel workbook", "visible sheet", "hidden", "' | '", "cached", "ISO", "merged"):
        assert want in fm["conversion_notes"]
    assert ing.check([SRC], cfg) == []


def test_check_reports_a_workbook_text_that_was_edited_by_hand(tmp_path):
    cfg = make_corpus(tmp_path, [SRC])
    with make_fetcher(cfg, {URL: (200, credentials())}) as f:
        ing.ingest(SRC, f, False, cfg)
    txt = cfg.snapshot_dir / f"{SRC['id']}.txt"
    txt.write_text(txt.read_text().replace("Welder", "Welding"))
    assert any("differs from to_text" in p for p in ing.check([SRC], cfg))


# ---- real workbooks (bytes fetched 2026-12-05 through the corpus Fetcher, unchanged) -----------------------------

XLSX_FIX = Path(__file__).resolve().parent.parent / "_meta" / "snapshots"   # the committed snapshots, read directly


def test_real_njdoe_credential_list_keeps_cip_leading_zeros_and_mirrors_its_hidden_sheet_last():
    """NJDOE's Industry Valued Credential List: CIP columns are a 000000 number format, the workbook's second sheet
    ('Credential Change Tracker') is hidden, and rows 141 and 145-148 and column O are hidden but empty."""
    text = xlsx_reader.xlsx_to_text((XLSX_FIX / "nj-ivc-list.xlsx").read_bytes())
    lines = text.splitlines()
    assert lines[0] == "Approved Credential List"
    assert ("Approved Veterinary Associate | National Association of Veterinary Technicians in America | "
            "Agriculture, Food & Natural Resources | Tier II | New 2025 | 018301") in lines
    marker = lines.index("Sheet (hidden in the workbook): Credential Change Tracker")
    assert marker > lines.index("End of worksheet")
    assert any(l.startswith("Preparation for Refinish | I-Car | ") and l.endswith("| 2/1/2025") for l in lines[marker:])
    assert any("R410A Refrigerant Safety Certification" in l for l in lines[marker:])
    assert "Hidden rows and columns" not in text


def test_real_njdoe_chart_is_one_sheet_with_a_title_line_a_header_and_rows():
    text = xlsx_reader.xlsx_to_text((XLSX_FIX / "nj-cip-code-deletion-chart.xlsx").read_bytes())
    lines = text.splitlines()
    assert lines[0] == "CIPs deleting"
    assert lines[2] == "CIP Codes Deleting as of the 2023-2024 Academic Year"
    assert lines[3] == "CIP Code | Career Cluster | Program Name | Reason"
    assert lines[4] == "110101 | Information Technology | Computer & Information Sciences, General | CIP code is too general."


def test_real_ode_list_reads_its_visible_sheets_and_then_the_hidden_start_here_sheet():
    text = xlsx_reader.xlsx_to_text((XLSX_FIX / "or-ode-irc-list.xlsx").read_bytes())
    lines = text.splitlines()
    assert lines[0] == "Approved CTE IRC List"
    assert "Arts, Information & Communications | 0CREDAC003 | CompTIA A+ | CompTIA | CompTIA Website" in lines
    assert "Removed or Denied IRCs" in lines
    assert lines[-2:] == ["Sheet (hidden in the workbook): Start Here!", "S"]


def test_built_in_date_format_14_is_written_as_excel_shows_it_in_en_us_not_as_openpyxls_mm_dd_yy():
    """The real Kentucky version-history dates are built-in format 14: Excel (en-US) shows 10/28/2026."""
    text = xlsx_reader.xlsx_to_text((XLSX_FIX / "ky-valid-industry-certifications-2026-27.xlsx").read_bytes())
    dates = [l.split(" | ")[2] for l in text.splitlines() if l.startswith(("1.2 | ", "1.1 | ", "1.0 | "))]
    assert dates == ["10/28/2026", "10/20/2026", "7/15/2026"]


def test_the_notes_say_how_hidden_sheets_rows_and_columns_were_handled_and_how_many_held_text():
    def build(wb):
        ws = wb.active
        ws.title = "Credential list"
        ws.append(["Credential list"])
        ws.append(["x", "SECRET-COL"])
        ws.append(["SECRET-ROW"])
        ws.column_dimensions["B"].hidden = True
        ws.row_dimensions[3].hidden = True
        wb.create_sheet("Tracker").append(["t"])
        wb["Tracker"].sheet_state = "hidden"
    notes = ing.conversion_notes(SRC, "xlsx", xlsx_reader.xlsx_to_text(book(build)))
    assert "Sheet (hidden in the workbook): <name>" in notes
    assert "1 hidden row and 1 hidden column held text and were not mirrored" in notes
    plain = ing.conversion_notes(SRC, "xlsx", xlsx_reader.xlsx_to_text(credentials()))
    assert "No hidden row or column held text" in plain
