"""Connecticut: the Perkins V state plan's blocks cut from CSDE's one PDF, the sections of the General Statutes cut from
the Legislature's chapter pages, and the identity checks and printed dates for them. Whole PDFs are the shared reader's
(`ingest_common`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from corpus_toolkit import html_reader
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


# ---- the General Statutes: one section cut from the Legislature's chapter page ---------------------------

_PART_HEADING = re.compile(r"^PART [IVXLC]+[a-z]*\*?$")      # the page's `h3.part-no` line, e.g. `PART IVa*`
_HEADING = re.compile(r"^Secs?\. \d+[a-z]*-\d+[a-z]*[ .]")     # a section's heading line (`Sec. 10-95r. ...`, `Secs. 10-95b to 10-95d. ...`)


def statute_page_to_text(raw: bytes, slice_: dict) -> str:
    """A chapter page of www.cga.ct.gov (`chap_164.htm`) holds every section of the chapter, each a `<p>` that opens with
    its `Sec. n. Catchline.` heading, then its paragraphs, its session-law source line and its History note. The page
    prints each heading twice, as a link in its table of contents and as the section; the table of contents lines and
    the navigation tables between sections are not text of the law and are skipped. The cut is the lines from the one
    line that begins `section_start` to the line before the first later line that begins `section_end_before`, or before a Part heading if one comes first.
    The page's last section has no later heading: its `section_end_before` is `(end of file)`, and the cut runs to the end of the page."""
    tree = html_reader.parse(raw)
    if html_reader.find(tree, lambda n: "catchln" in n.classes) is None:
        raise ValueError("no section text (a `catchln` heading) in the page: this is not a General Statutes chapter page, "
                         "or its layout changed")
    lines = html_reader.render(tree, skip=lambda n: bool(n.classes & {"nav_tbl", "toc_catchln"}))
    start, end = slice_["section_start"], slice_["section_end_before"]
    first = [i for i, l in enumerate(lines) if l.startswith(start)]
    if len(first) != 1:
        raise ValueError(f"{start!r} begins {len(first)} lines of the page (expected one): the layout changed or the "
                         f"slice is wrong")
    if end == END_OF_FILE:
        # The last section of a page (the 2026 Supplement's 10-98b) has no heading after it to stop at.
        later = next((l for l in lines[first[0] + 1:] if _HEADING.match(l) or _PART_HEADING.match(l)), None)
        if later is not None:
            raise ValueError(f"{start!r} is not the last section of the page ({later[:40]!r} follows it): "
                             f"'{END_OF_FILE}' would run the cut on into it")
        # What follows the section's last History line (the page's navigation tables are skipped above) must be nothing: a
        # footer or a notice added to the page is not the section's text, and the cut is refused rather than carrying it.
        tail = lines[first[0]:]
        last_history = max((i for i, l in enumerate(tail) if l.startswith("History:")), default=None)
        if last_history is None or last_history != len(tail) - 1:
            extra = tail[-1] if last_history is None else tail[last_history + 1]
            raise ValueError(f"{start!r} ends at '{END_OF_FILE}', but {extra[:40]!r} follows the last History note: the page "
                             f"prints something after the section that is not its text, so the cut would carry it")
        return "\n".join(tail) + "\n"
    stop = next((i for i in range(first[0] + 1, len(lines)) if lines[i].startswith(end)), None)
    if stop is None:
        raise ValueError(f"{end!r} does not begin a line after {start!r}: the cut would be a guess")
    # A section that is last in its Part is followed by the next Part's heading (`PART IVa*`, its name, a front note)
    # before the next section's own heading: those lines are not the section's text.
    part = next((i for i in range(first[0] + 1, stop) if _PART_HEADING.match(lines[i])), None)
    if part is not None:
        stop = part
    return "\n".join(lines[first[0]:stop]) + "\n"


_SECTION_CITE = re.compile(r"Conn\. Gen\. Stat\. Sec\. (\d+[a-z]*-\d+[a-z]*)")


def _check_statute(src, text, what_is):
    m = _SECTION_CITE.fullmatch(src["citation"])
    first = text.splitlines()[0] if text else ""
    if not m or not _squash(first).startswith(_squash(f"Sec. {m.group(1)}.")) or _squash(src["title"]) not in _squash(first):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the cut opens {first[:70]!r}, not section "
                         f"{m.group(1) if m else src['citation']!r} titled {src['title']!r}")
    return True


# ---- hooks (see src/states/__init__.py) ----------------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    if fmt == "html" and doc_type == "statute" and slice_:
        return statute_page_to_text(raw, slice_)
    return None


def notes(src, fmt, text):
    if fmt == "html" and src["doc_type"] == "statute" and src.get("slice"):
        sl = src["slice"]
        supplement = "/sup/" in src.get("url", "")
        page = ("the Connecticut General Assembly's 2026 Supplement chapter page on www.cga.ct.gov (the General Statutes of "
                "Connecticut, 2026 Supplement)" if supplement else
                "the Connecticut General Assembly's chapter page on www.cga.ct.gov prints it (the General Statutes of Connecticut; "
                "the page prints no edition label of its own)")
        if sl["section_end_before"] == END_OF_FILE:
            span = f"the lines from the one that begins '{sl['section_start']}' to the end of the page"
        else:
            span = (f"the lines from the one that begins '{sl['section_start']}' to the line before the first later line "
                    f"that begins '{sl['section_end_before']}'")
        if supplement:
            edition = ("The page's own note says: 'This 2026 Supplement is intended to be used in conjunction with the General "
                       "Statutes of Connecticut, revised to January 1, 2025.' This document is the Supplement's text of the section; "
                       "the chapter page's text of it is older and is not held.")
        else:
            edition = ("The page's own note says readers should refer to the 2026 Supplement, revised to January 1, 2026, for "
                       "statutes amended, repealed or added during the 2025 legislative sessions.")
        return (f"Text of {src['citation']} as {page}, read with the shared HTML reader: one line per paragraph, links read as "
                f"the words they enclose. The chapter page holds many sections; this document is {span}, "
                f"so it carries the section's session-law source line and History note. The page's table of contents lines "
                f"and navigation tables ('Return to Chapter Table of Contents') are not text of the law and are left out. "
                f"{edition}")
    return None


def check_identity(src, text, what_is):
    if src["doc_type"] == "statute" and src.get("slice"):
        return _check_statute(src, text, what_is)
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


_EDITION_SHEET = re.compile(r"^.*\((eff \d{2}-\d{2})\)\s*$")


def source_version(text, doc_type, fmt):
    """A CTECS board policy prints `Issued: <Month Year>` at the head of its first page, as printed. A workbook prints
    its edition in the name of its first sheet (the SCED course list: `Cluster Mappings (eff 26-27)`): `eff 26-27`, as
    printed; a workbook whose first sheet names no edition has none."""
    if doc_type == "policy" and fmt == "pdf" and (m := _ISSUED.search(text)):
        return f"Issued: {m.group(1)}"
    if fmt == "xlsx":
        return m.group(1) if (m := _EDITION_SHEET.match(text.split("\n", 1)[0])) else ""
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
