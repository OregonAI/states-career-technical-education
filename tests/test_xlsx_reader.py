"""Seam: src.xlsx_reader (`xlsx_to_text`) and `src.states.to_text` for an .xlsx source. Workbooks are built with
openpyxl in the tests (the shared reader has no state of its own); real-bytes tests read the committed snapshots in _meta/snapshots/."""
import datetime
import io

import openpyxl
import pytest

from src import xlsx_reader
from src.states import to_text


def book(build) -> bytes:
    wb = openpyxl.Workbook()
    build(wb)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def test_each_sheet_is_a_line_naming_it_then_its_rows_with_cells_joined_by_bars():
    def build(wb):
        ws = wb.active
        ws.title = "State Focus List"
        ws.append(["Code", "Credential"])
        ws.append(["A1", "Welder"])
        wb.create_sheet("Bundles").append(["x", "y"])
    assert xlsx_reader.xlsx_to_text(book(build)) == (
        "State Focus List\nCode | Credential\nA1 | Welder\n\nBundles\nx | y\n")


def test_empty_rows_and_trailing_empty_cells_are_dropped_but_inner_gaps_keep_their_columns():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append(["a", None, "c", None, None])
        ws.append([None, None])
        ws.append([None, "b"])
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\na |  | c\n | b\n"


def test_whitespace_inside_a_cell_is_one_space_so_a_row_stays_one_line():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append(["Line one\nline  two ", "  x "])
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\nLine one line two | x\n"


def test_a_merged_cell_is_written_once_where_it_starts():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append(["Heading", None, None, "tail"])
        ws.append(["r1", "v", "w", "z"])
        ws.merge_cells("A1:C1")
        ws.append(["tall", "p"])
        ws.append([None, "q"])
        ws.merge_cells("A3:A4")
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\nHeading | tail\nr1 | v | w | z\ntall | p\nq\n"


def test_a_hidden_sheet_with_text_is_mirrored_after_the_visible_sheets_under_a_line_that_marks_it_hidden():
    def build(wb):
        ws = wb.active
        ws.title = "Shown"
        ws.append(["a"])
        wb.create_sheet("Hidden").append(["SECRET-SHEET", "x"])
        wb["Hidden"].sheet_state = "hidden"
        wb.create_sheet("VeryHidden").append(["SECRET-VH"])
        wb["VeryHidden"].sheet_state = "veryHidden"
        wb.create_sheet("Late").append(["b"])
        wb.create_sheet("EmptyHidden")
        wb["EmptyHidden"].sheet_state = "hidden"
    assert xlsx_reader.xlsx_to_text(book(build)) == (
        "Shown\na\n\nLate\nb\n\nSheet (hidden in the workbook): Hidden\nSECRET-SHEET | x\n\n"
        "Sheet (hidden in the workbook): VeryHidden\nSECRET-VH\n")


def test_hidden_rows_and_columns_are_skipped_and_counted_when_they_hold_text():
    def build(wb):
        ws = wb.active
        ws.title = "Shown"
        ws.append(["a", "SECRET-COL", "c"])
        ws.append(["SECRET-ROW", "x", "y"])
        ws.append(["d", "e", "f"])
        ws.column_dimensions["B"].hidden = True
        ws.row_dimensions[2].hidden = True
    assert xlsx_reader.xlsx_to_text(book(build)) == (
        "Shown\na | c\nd | f\n\nHidden rows and columns with text, not mirrored: 1 row, 1 column\n")


def test_hidden_rows_and_columns_with_no_text_add_nothing():
    def build(wb):
        ws = wb.active
        ws.title = "Shown"
        ws.append(["a", None, "c"])
        ws.append([None, None, None])
        ws.column_dimensions["B"].hidden = True
        ws.row_dimensions[2].hidden = True
    assert xlsx_reader.xlsx_to_text(book(build)) == "Shown\na | c\n"


def test_a_column_range_hidden_in_one_dimension_entry_hides_every_column_in_it():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append(["a", "b", "c", "d"])
        ws.column_dimensions.group("B", "C", hidden=True)
    assert xlsx_reader.xlsx_to_text(book(build)).startswith("S\na | d\n")


def with_cached(raw: bytes, values: dict) -> bytes:
    """Excel stores a formula's last result beside it; openpyxl cannot write one, so put `<v>` in by hand
    ({cell: result}, numeric results only), as a workbook saved by Excel carries it."""
    import zipfile
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw)) as src, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "xl/worksheets/sheet1.xml":
                xml = data.decode()
                for ref, v in values.items():
                    start = xml.index(f'<c r="{ref}">')
                    end = xml.index("</c>", start)
                    xml = xml[:start] + xml[start:end].replace("<v />", f"<v>{v}</v>") + xml[end:]
                data = xml.encode()
            dst.writestr(item, data)
    return out.getvalue()


def test_a_formula_is_read_as_the_result_the_workbook_cached_never_as_the_formula():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append([1, 2, "=SUM(A1:B1)"])
    raw = with_cached(book(build), {"C1": 3})
    assert xlsx_reader.xlsx_to_text(raw) == "S\n1 | 2 | 3\n"


def test_a_formula_with_no_cached_result_refuses_the_workbook():
    def build(wb):
        ws = wb.active
        ws.append([1, 2, "=SUM(A1:B1)"])
    with pytest.raises(ValueError, match="C1 is a formula with no cached value"):
        xlsx_reader.xlsx_to_text(book(build))


def test_numbers_booleans_and_text_are_written_as_the_workbook_shows_them():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append([7, 7.0, 2.5, True, False, "007", 1234567, 0.1 + 0.2])
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\n7 | 7 | 2.5 | TRUE | FALSE | 007 | 1234567 | 0.3\n"


def test_a_number_format_that_shows_a_percent_decimals_or_separators_is_applied():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append([0.85, 0.125, 1234.5, 1234567, 12.3456, 3.0])
        for cell, fmt in zip(ws[1], ["0%", "0.0%", "#,##0.00", "#,##0", "0.00", "0.0"]):
            cell.number_format = fmt
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\n85% | 12.5% | 1,234.50 | 1,234,567 | 12.35 | 3.0\n"


def test_a_dollar_format_writes_the_dollar_sign():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append([1234.5, 12])
        ws["A1"].number_format = "$#,##0.00"
        ws["B1"].number_format = '"$"#,##0'
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\n$1,234.50 | $12\n"


def test_dates_are_written_as_iso_and_a_time_of_day_only_when_the_cell_has_one():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append([datetime.datetime(2026, 5, 21), datetime.datetime(2026, 5, 21, 14, 30), datetime.time(9, 5)])
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\n2026-05-21 | 2026-05-21 14:30:00 | 09:05:00\n"


def test_a_cell_error_is_written_as_the_workbook_shows_it():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws["A1"] = "#N/A"
        ws["A1"].data_type = "e"
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\n#N/A\n"


def test_a_macro_workbook_is_refused():
    import zipfile
    raw = book(lambda wb: wb.active.append(["a"]))
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw)) as src, zipfile.ZipFile(out, "w") as dst:
        for item in src.infolist():
            dst.writestr(item, src.read(item.filename))
        dst.writestr("xl/vbaProject.bin", b"\xd0\xcf\x11\xe0")
    with pytest.raises(ValueError, match="macro"):
        xlsx_reader.xlsx_to_text(out.getvalue())


def test_a_workbook_whose_content_types_say_macro_enabled_is_refused():
    import zipfile
    raw = book(lambda wb: wb.active.append(["a"]))
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw)) as src, zipfile.ZipFile(out, "w") as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "[Content_Types].xml":
                data = data.replace(b"spreadsheetml.sheet.main+xml", b"ms-excel.sheet.macroEnabled.main+xml")
            dst.writestr(item, data)
    with pytest.raises(ValueError, match="macro"):
        xlsx_reader.xlsx_to_text(out.getvalue())


def test_a_password_protected_workbook_is_refused():
    # An encrypted .xlsx is an OLE compound file (the same magic as a legacy .xls), not a zip.
    with pytest.raises(ValueError, match="password-protected"):
        xlsx_reader.xlsx_to_text(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 600)


def test_bytes_that_are_not_a_workbook_are_refused():
    with pytest.raises(ValueError, match="not an .xlsx workbook"):
        xlsx_reader.xlsx_to_text(b"<html>not a workbook</html>")


def test_a_workbook_with_nothing_to_read_is_refused():
    with pytest.raises(ValueError, match="no text"):
        xlsx_reader.xlsx_to_text(book(lambda wb: None))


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

import shutil
from pathlib import Path

from corpus_toolkit.repo import parse_frontmatter

from seedutil import make_corpus, make_fetcher
from src import ingest as ing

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


def test_the_workbook_reader_and_its_dependency_are_pinned_exactly_in_requirements():
    """CI installs `requirements.txt` in every job that imports src.ingest; an unpinned or missing reader would
    turn every workbook text into a CI failure (or a silent change) without a line of this repo changing."""
    root = Path(__file__).resolve().parent.parent
    lines = [l.strip() for l in (root / "requirements.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]
    assert f"openpyxl=={openpyxl.__version__}" in lines
    assert "openpyxl==3.1.5" in lines and "et_xmlfile==2.0.0" in lines


def test_a_zero_padded_format_keeps_its_leading_zeros_as_a_cip_code_column_shows_them():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append([18301, 460101, 7])
        for cell, fmt in zip(ws[1], ["000000", "000000", "00"]):
            cell.number_format = fmt
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\n018301 | 460101 | 07\n"


def test_a_plain_date_format_is_written_as_the_cell_shows_it():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        d = datetime.datetime(2026, 10, 8)
        ws.append([d] * 8)
        for cell, fmt in zip(ws[1], ["mm-dd-yy", "m/d/yyyy;@", "m\\-yyyy", "d-mmm-yy", "mmmm d, yyyy", "yyyy-mm-dd", "dd/mm/yyyy", "mmm yyyy"]):
            cell.number_format = fmt
    assert xlsx_reader.xlsx_to_text(book(build)) == (
        "S\n10/8/2026 | 10/8/2026 | 10-2026 | 8-Oct-26 | October 8, 2026 | 2026-10-08 | 08/10/2026 | Oct 2026\n")


def test_a_date_format_with_a_time_or_anything_else_unusual_falls_back_to_iso():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append([datetime.datetime(2026, 10, 8, 14, 30), datetime.datetime(2026, 10, 8)])
        ws["A1"].number_format = "h:mm AM/PM"
        ws["B1"].number_format = "[$-409]dddd"
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\n2026-10-08 14:30:00 | 2026-10-08\n"


def test_a_sheet_name_is_written_without_the_spaces_around_it():
    def build(wb):
        wb.active.title = " Padded name "
        wb.active.append(["a"])
    assert xlsx_reader.xlsx_to_text(book(build)) == "Padded name\na\n"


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


def test_built_in_date_format_22_is_month_day_year_with_a_24_hour_clock():
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append([datetime.datetime(2026, 7, 5, 9, 4)])
        ws["A1"].number_format = "m/d/yyyy h:mm"
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\n7/5/2026 9:04\n"


@pytest.mark.parametrize("fmt", ["dddd, mmmm d, yyyy", "ddd d-mmm", "mmmmm", "dddd", "mmmmmm yyyy"])
def test_a_date_format_the_reader_cannot_render_exactly_falls_back_to_iso(fmt):
    def build(wb):
        ws = wb.active
        ws.title = "S"
        ws.append([datetime.datetime(2026, 10, 8)])
        ws["A1"].number_format = fmt
    assert xlsx_reader.xlsx_to_text(book(build)) == "S\n2026-10-08\n"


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
