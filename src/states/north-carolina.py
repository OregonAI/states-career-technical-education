"""North Carolina's ingester hooks (contract: src/states/__init__.py). Every source but one is a whole PDF (a statute article from
the General Assembly's site, a DPI guide, a NCCCS handbook) that the shared PDF reader takes as it is; the one cut is a rule of the
State Board of Community Colleges Code, which the System posts as a single 546-page PDF."""
from __future__ import annotations

import re

from src import perkins_pdf
from src.ingest_common import _LONG_DATE, _MONTHS, _squash
from src.states import UNHANDLED

_CODE_IDENTITY = "State Board of Community Colleges Code"
_HISTORY_NOTE = re.compile(r"History Note:.*", flags=re.S)
_COVER_MONTH = re.compile(rf"^\s*((?:{_MONTHS})\s+\d{{4}})\s*$", flags=re.M)
_CHANGE_ROW = re.compile(rf"^\s*(\d+\.\d+)\s{{2,}}((?:{_MONTHS})\s+\d{{4}})\s{{2,}}", flags=re.M)

# A page of the Fiscal and Policy Guide that is a picture of text: the PDF has no text layer for it (pdf_to_text sees the heading
# above the picture, so its no-text check does not list it).
_IMAGE_PAGES = {"nc-cte-fiscal-policy-guide": (
    " PDF page 93 (printed page 91, Appendix N) is an image of a Memorandum of Understanding between SparkNC and the NCDPI Office of "
    "Career and Technical Education (signed 4/22/2025 and 4/28/2025): the PDF has no text layer for it, so this document holds only "
    "the heading 'Appendix N' for it. No OCR is used.")}


def code_slice_to_text(raw: bytes, slice_: dict) -> str:
    """The lines of the Code from the first printed `section_start` to the line before the first `section_end_before` after
    it (a page's footer inside the cut stays as extracted). A marker is the exact text, newlines included, so the contents
    row `1D SBCCC 300.10 Work-Based Learning ....... 176` is not the heading."""
    pages = perkins_pdf.layout_pages(raw)
    if _squash(_CODE_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the State Board of Community Colleges Code: {_CODE_IDENTITY!r} is not printed in it")
    text = "\n".join(line.rstrip() for line in "\n".join(pages).split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    start, stop = perkins_pdf.cut_between(text, slice_["section_start"], slice_["section_end_before"])
    return text[start:stop].strip("\n").rstrip() + "\n"


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "rule" and slice_:
        return code_slice_to_text(raw, slice_)
    return None


def effective_date(text, doc_type):
    """A Code rule's History Note prints `Eff. September 1, 2018.` (the last date there, when it also lists amendments)."""
    if doc_type == "rule":
        notes = _HISTORY_NOTE.findall(text)
        dates = _LONG_DATE.findall(notes[-1]) if notes else []
        if not dates:
            return None
        mon, day, year = dates[-1]
        return f"{int(year):04d}-{_MONTHS.split('|').index(mon) + 1:02d}-{int(day):02d}"
    return UNHANDLED


def source_version(text, doc_type, fmt):
    """The handbook's last Publication Change History row (`2.0  October 2026`), else the month a guide prints alone on a line
    in its first lines (the Fiscal and Policy Guide's cover)."""
    if doc_type != "procedure" or fmt != "pdf":
        return None
    if rows := _CHANGE_ROW.findall(text):
        return " ".join(rows[-1])
    if m := _COVER_MONTH.search("\n".join(text.splitlines()[:15])):
        return m.group(1)
    return None


def extra_notes(src, fmt, text, eff, version):
    if src.get("id") in _IMAGE_PAGES:
        return _IMAGE_PAGES[src["id"]]
    if fmt == "pdf" and src.get("slice") and src["doc_type"] == "rule":
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        return (f" The System posts the whole Code as one PDF; this document is the lines from the first printed "
                f"'{mark(sl['section_start'])}' to the line before the first printed '{mark(sl['section_end_before'])}'. "
                f"A page's header and footer lines inside the cut stay as extracted.")
    return ""
