"""Connecticut: the Perkins V state plan's blocks cut from CSDE's one PDF, and the identity checks and printed
dates for them. Whole PDFs are the shared reader's (`ingest_common`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from src.ingest_common import _squash, pdf_to_text
from src.states import UNHANDLED


# ---- the Perkins V state plan: one PDF cut at its printed headings ------------------------------------

# The title page prints this over four lines; the table of contents' neighbour, the introduction, names the plan again.
PLAN_IDENTITY = "Connecticut Strengthening Career and Technical Education for the 21st Century Act (Perkins V) State Plan 2026-2029"
END_OF_FILE = "(end of file)"      # a `section_end_before` for the file's last block: nothing is printed after it


def _find_line(lines: list[str], marker: str, after: int = -1) -> int | None:
    """The first line after index `after` that is the marker, ignoring case, spacing and typographic marks. A heading's
    table-of-contents line carries a dot leader and a page number, so it is never the marker."""
    want = _squash(marker)
    return next((i for i in range(after + 1, len(lines)) if _squash(lines[i]) == want), None)


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    whole = pdf_to_text(raw)
    if _squash(PLAN_IDENTITY) not in _squash(whole):
        raise ValueError(f"PDF is not the Connecticut Perkins V state plan: {PLAN_IDENTITY!r} is not printed in it")
    lines = whole.splitlines()
    first = _find_line(lines, slice_["section_start"])
    if first is None:
        raise ValueError(f"section_start {slice_['section_start']!r} is not a printed line of the PDF: the layout "
                         f"changed, or the slice is wrong")
    if slice_["section_end_before"] == END_OF_FILE:
        stop = len(lines)
    else:
        stop = _find_line(lines, slice_["section_end_before"], first)
    if stop is None:
        raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not a printed line after "
                         f"{slice_['section_start']!r}: the cut would be a guess")
    return "\n".join(lines[first:stop]).strip("\n") + "\n"


# ---- hooks (see src/states/__init__.py) ----------------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    return None


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        # The file's identity was checked when it was cut. The block must print its own title as a line of its own
        # (the cover's table of contents prints every block title, but with a dot leader and a page number).
        if _squash(src["title"]) not in (_squash(l) for l in text.splitlines()):
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['title']!r} "
                             f"is not a line of the block cut from it")
        return True
    return False


def effective_date(text, doc_type):
    """A plan block prints no effective date of its own; an `Effective Date:` inside it belongs to an instrument the
    appendix reproduces (Appendix L's dual/concurrent enrollment policy), so it is not read as the block's."""
    return None if doc_type == "perkins_plan" else UNHANDLED


_ISSUED = re.compile(r"^\s*Issued: ((?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4})\b", flags=re.M)


def source_version(text, doc_type, fmt):
    """A CTECS board policy prints `Issued: <Month Year>` at the head of its first page, as printed."""
    if doc_type == "policy" and fmt == "pdf" and (m := _ISSUED.search(text)):
        return f"Issued: {m.group(1)}"
    return None


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        end = ("to the end of the file" if sl["section_end_before"] == END_OF_FILE
               else f"to the line before the first later printed line '{sl['section_end_before']}'")
        return (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
                f"'{sl['section_start']}' {end}. Pictures are not transcribed: the file carries handwritten signatures and "
                "the date beside the authorized representative's signature as images (cover page), and a few other small "
                "pictures (PDF pages 1, 43, 76, 81 and 82); the grant system's forms in Appendix K are printed as text, "
                "which is read.")
    return ""


# ---- fetching: the plan is one file, cut into many documents --------------------------------------------

_plan_cache: dict[str, bytes] = {}      # url -> the bytes fetched in this run


def snapshot(src, fetcher, dest, refetch):
    """The plan's twenty-odd entries share one url, and each keeps a snapshot of its own. The file is requested once
    per run and written to each entry's snapshot path; a snapshot already on disk is not fetched again. Any other
    entry is fetched the ordinary way (None)."""
    if not src.get("slice"):
        return None
    if dest.is_file() and not refetch:
        return dest.read_bytes(), False
    if src["url"] not in _plan_cache:
        _plan_cache[src["url"]], _ = fetcher.snapshot(src["url"], dest, refetch=True)
        return _plan_cache[src["url"]], True
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(_plan_cache[src["url"]])
    return _plan_cache[src["url"]], True
