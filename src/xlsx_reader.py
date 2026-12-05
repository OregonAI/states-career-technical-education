"""The shared Excel reader: an .xlsx workbook to the text committed as `<id>.txt`. Nothing here is one state's."""
from __future__ import annotations

import datetime
import io
import re
import zipfile
from decimal import ROUND_HALF_UP, Decimal

import openpyxl


def _covered(ws) -> set[tuple[int, int]]:
    """(row, column) of every merged cell except the one the merge starts at: a merged cell is written once."""
    covered = set()
    for rng in ws.merged_cells.ranges:
        for r in range(rng.min_row, rng.max_row + 1):
            for c in range(rng.min_col, rng.max_col + 1):
                if (r, c) != (rng.min_row, rng.min_col):
                    covered.add((r, c))
    return covered


def _hidden_columns(ws) -> set[int]:
    """Column numbers hidden by a column-dimension entry (one entry may span a range of columns)."""
    hidden = set()
    for dim in ws.column_dimensions.values():
        if dim.hidden and dim.min and dim.max:
            hidden.update(range(dim.min, dim.max + 1))
    return hidden


# The number formats that are applied: an optional dollar sign, an optional thousands separator, an integer part and
# decimal places, an optional percent sign. Any other format (a fraction, a scientific number, a negative-number
# section, a unit suffix) is not guessed at: the stored number is written as General would show it.
_SIMPLE_FORMAT = re.compile(r'^(?P<cur>"?\$"?)?(?P<sep>#,##)?(?P<int>0+)(?:\.(?P<dec>0+))?(?P<pct>%)?$')

# A date format that is only year, month and day tokens with separators: written as the cell shows it. A format with
# a time, a weekday, a locale prefix, a quoted literal or an era is not guessed at: the date is written in ISO form.
_DATE_TOKENS = re.compile(r"yyyy|yy|mmmm|mmm|mm|m|dd|d")
_DATE_FORMAT = re.compile(r"^(?:yyyy|yy|mmmm|mmm|mm|m|dd|d|[-/. ,])+$")
_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"]


def _date(v: datetime.datetime, fmt: str) -> str | None:
    """The date as `fmt` shows it, or None when the format is not a plain date format."""
    plain = fmt.split(";")[0].replace("\\", "")
    if not _DATE_FORMAT.match(plain.lower()):
        return None
    parts = {"yyyy": f"{v.year:04d}", "yy": f"{v.year % 100:02d}", "mmmm": _MONTHS[v.month - 1],
             "mmm": _MONTHS[v.month - 1][:3], "mm": f"{v.month:02d}", "m": str(v.month),
             "dd": f"{v.day:02d}", "d": str(v.day)}
    return _DATE_TOKENS.sub(lambda m: parts[m.group()], plain.lower())


def _general(v: float | int) -> str:
    """A number as the General format shows it: no trailing `.0`, and no binary noise past 15 digits."""
    if isinstance(v, float):
        v = float(f"{v:.15g}")
        if v == int(v) and abs(v) < 1e15:
            return str(int(v))
    return str(v)


def _number(value, fmt: str) -> str:
    m = _SIMPLE_FORMAT.match(fmt)
    if not m:
        return _general(value)
    d = Decimal(f"{float(value):.15g}")
    if m["pct"]:
        d *= 100
    places = len(m["dec"] or "")
    d = d.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    shown = f"{abs(d):,.{places}f}" if m["sep"] else f"{abs(d):.{places}f}"
    width = len(m["int"]) + (places + 1 if places else 0)    # leading zeros of a `000000` format
    shown = shown.zfill(width) if not m["sep"] else shown
    return ("-" if d < 0 else "") + (("$" if m["cur"] else "") + shown) + ("%" if m["pct"] else "")


def _cell_text(cell) -> str:
    v = cell.value
    if v is None:
        return ""
    if isinstance(v, bool):
        shown = "TRUE" if v else "FALSE"
    elif isinstance(v, datetime.datetime) and (plain := _date(v, cell.number_format)) is not None:
        shown = plain
    elif isinstance(v, datetime.datetime):
        shown = v.date().isoformat() if v.time() == datetime.time(0) else v.isoformat(sep=" ")
    elif isinstance(v, (datetime.date, datetime.time)):
        shown = v.isoformat()
    elif isinstance(v, (int, float)):
        shown = _number(v, cell.number_format)
    else:
        shown = str(v)
    return " ".join(shown.split())


def _rows(ws) -> list[str]:
    covered, hidden = _covered(ws), _hidden_columns(ws)
    lines = []
    for r, row in enumerate(ws.iter_rows(), 1):
        if ws.row_dimensions[r].hidden:
            continue
        cells = [_cell_text(c) for c in row if (r, c.column) not in covered and c.column not in hidden]
        while cells and not cells[-1]:
            cells.pop()
        if cells:
            lines.append(" | ".join(cells))
    return lines


def _check_cached(raw: bytes, wb) -> None:
    """A formula whose result the workbook did not save would be read as an empty cell: refuse the workbook."""
    formulas = openpyxl.load_workbook(io.BytesIO(raw))
    for ws in formulas.worksheets:
        if ws.sheet_state != "visible":
            continue
        for row in ws.iter_rows():
            for c in row:
                if c.data_type == "f" and wb[ws.title][c.coordinate].value is None:
                    raise ValueError(f"sheet {ws.title!r} cell {c.coordinate} is a formula with no cached value "
                                     f"(the workbook was not saved by a spreadsheet program): its result is unknown")


def _open(raw: bytes) -> None:
    """Refuse what cannot be mirrored faithfully: not a workbook, an encrypted one, a macro workbook."""
    if raw.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
        raise ValueError("password-protected (or a legacy .xls) workbook: an encrypted .xlsx is an OLE file and cannot be read")
    try:
        names = zipfile.ZipFile(io.BytesIO(raw)).namelist()
        content_types = zipfile.ZipFile(io.BytesIO(raw)).read("[Content_Types].xml")
    except (zipfile.BadZipFile, KeyError):
        raise ValueError("not an .xlsx workbook (not a zip with a [Content_Types].xml)") from None
    if "xl/workbook.xml" not in names:
        raise ValueError("not an .xlsx workbook (no xl/workbook.xml)")
    if "xl/vbaProject.bin" in names or b"macroEnabled" in content_types:
        raise ValueError("a macro-enabled workbook (.xlsm) is not read")


def xlsx_to_text(raw: bytes, sheets: list[str] | None = None) -> str:
    """The text of every visible sheet in workbook order (only `sheets`, in workbook order, when given): a line
    with the sheet's name, then each row that has text with its cells joined by ' | '."""
    _open(raw)
    wb = openpyxl.load_workbook(io.BytesIO(raw), data_only=True)
    _check_cached(raw, wb)
    if sheets:
        missing = [n for n in sheets if n not in wb.sheetnames]
        if missing:
            raise ValueError(f"the workbook has no sheet {', '.join(map(repr, missing))} "
                             f"(it has {', '.join(map(repr, wb.sheetnames))})")
    blocks, rows = [], 0
    for ws in wb.worksheets:
        if ws.sheet_state != "visible" or (sheets and ws.title not in sheets):
            continue
        lines = _rows(ws)
        rows += len(lines)
        blocks.append("\n".join([ws.title, *lines]))
    if not rows:
        raise ValueError("the workbook has no text in any visible sheet")
    return "\n\n".join(blocks) + "\n"
