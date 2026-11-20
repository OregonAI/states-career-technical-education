"""Oregon: ORS chapter pages (a whole chapter, or one section of it), OAR rule and division pages, and the
identity checks and printed dates for both. PDFs are the shared reader's (`ingest_common`), Word files the toolkit's
(`corpus_toolkit.docx_to_text`). Hooks are described in src/states/__init__.py. The ORS paragraph reader and the OAR page
reader are adapted from OregonAI/states-government-it `src/ingest_common.py` and `src/states/oregon.py`."""
from __future__ import annotations

import datetime
import html as html_mod
import re

from src.ingest_common import _squash
from src.states import UNHANDLED


def _decode(raw: bytes) -> str:
    m = re.search(rb"charset=([\w-]+)", raw[:4096])
    return raw.decode(m.group(1).decode() if m else "utf-8", errors="replace")


def _clean_line(s: str) -> str:
    return " ".join(html_mod.unescape(s).replace("\xa0", " ").split())


# ---- ORS: the Legislative Counsel's chapter page -------------------------------------------

def ors_html_to_text(raw: bytes) -> str:
    """The Legislative Counsel's ORS chapter page (Word-exported HTML): one source paragraph per <p>, wrapped
    across several HTML lines and indented with &nbsp; runs. Each paragraph becomes one line; empty
    paragraphs (spacing) are dropped. Nothing else is removed."""
    body = _decode(raw)
    body = body[body.lower().find("<body"):]
    lines = []
    for p in re.findall(r"<p[^>]*>(.*?)</p>", body, flags=re.S | re.I):
        line = _clean_line(re.sub(r"<[^>]+>", "", p))
        if line:
            lines.append(line)
    return "\n".join(lines) + "\n"


# The page serves a whole chapter. A document may be one provision: `slice: {section_start, section_end_before}`,
# printed section numbers; the end section is not in it.

_HEADING = re.compile(r"^(\d{1,3}[A-Z]?\.\d{3}[A-Z]?)(?: |$)")


def _body_headings(lines: list[str]) -> list[tuple[int, str]]:
    """(line index, section number) of every heading in the chapter's body. The page prints a contents list
    first, whose entries are `291.034 Title` with nothing after the title; the body prints the same number and
    title, then `.` and the text. A bracketed entry (`291.035 [2014 c.77 ...; renumbered 276A.223 in 2017]`) is
    in the body only, and is a heading too: it ends the section above it."""
    heads = [(i, m.group(1)) for i, line in enumerate(lines) if (m := _HEADING.match(line))]
    return [(i, num) for i, num in heads
            if not any(later.startswith(lines[i] + ".") for later in lines[i + 1:])]


def slice_chapter(text: str, start: str, end_before: str) -> str:
    """The lines from the heading of section `start` to the line before the heading of the first `end_before`
    section after it."""
    lines = text.splitlines()
    heads = _body_headings(lines)
    first = [i for i, num in heads if num == start]
    if len(first) != 1:
        raise ValueError(f"section {start} is printed {len(first)} times as a heading in the chapter page "
                         f"(the layout changed, the section was renumbered, or the slice is wrong)")
    stop = next((i for i, num in heads if num == end_before and i > first[0]), None)
    if stop is None:
        raise ValueError(f"heading {end_before} does not follow section {start} in the chapter page: "
                         f"the slice would be a guess")
    return "\n".join(lines[first[0]:stop]) + "\n"


# ---- OAR: the Secretary of State's rule and division pages ---------------------------------

_BOOKMARK = "Please use this link to bookmark or link to this rule."


def oar_html_to_text(raw: bytes) -> str:
    """The Secretary of State's OAR page, a division or a single rule (`view.action?ruleNumber=`, which redirects
    to viewSingleRule.action). Only the `#content` region is text of the rules: the site navigation, footer and
    scripts around it are not, nor is the line under a single rule that offers a bookmark link. One line per block
    element or <br>; a blank line before each rule of a division."""
    page = _decode(raw)
    start = page.find('id="content"')
    end = page.find("sos-footer-wrapper")
    if start < 0 or end < start:
        raise ValueError("OAR page has no #content region: the page layout changed")
    start = page.index(">", start) + 1               # after the opening tag
    end = page.rindex("<", 0, end)                   # before the footer's opening tag
    region = re.sub(r"<(script|style).*?</\1>", " ", page[start:end], flags=re.S | re.I)
    region = re.sub(r"<div class='rule_div'>", "\n\x00", region)
    region = re.sub(r"<br\s*/?>|</?(p|div|h[1-6])\b[^>]*>", "\n", region, flags=re.I)
    region = re.sub(r"<[^>]+>", "", region)
    out: list[str] = []
    for raw_line in region.split("\n"):
        marked = raw_line.startswith("\x00")
        line = _clean_line(raw_line.replace("\x00", ""))
        if line == _BOOKMARK:
            continue
        if marked and out:
            out.append("")
        if line:
            out.append(line)
    return "\n".join(out) + "\n"


_RULE_NUMBER = re.compile(r"OAR (\d{3}-\d{3}-\d{4})")
_DIVISION = re.compile(r"OAR chapter (\d{3}), division (\d{1,3})")


def _check_rule(src, text, what_is):
    """A single rule page prints the rule number on a line of its own, then its title as the next line (the seed
    title is `OAR <number>: <title>`); a division page prints `Chapter N` and `Division N` in its header, and the
    division's title (or `identity_text`) is then checked by the shared title check."""
    lines = text.splitlines()
    single = _RULE_NUMBER.fullmatch(src["citation"])
    if single:
        number = single.group(1)
        title = src["title"].partition(": ")[2]
        at = next((i for i, l in enumerate(lines) if l == number), None)
        if at is None or not title or at + 1 >= len(lines) or _squash(lines[at + 1]) != _squash(title):
            raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: its number and title "
                             f"({title!r}) are not printed together")
        return True
    division = _DIVISION.fullmatch(src["citation"])
    if division:
        chapter, number = division.groups()
        if f"Chapter {int(chapter)}" not in lines[:6] or f"Division {int(number)}" not in lines[:6]:
            raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: its header is "
                             f"{' / '.join(lines[:4])!r}")
        return False
    raise AssertionError(src["citation"])         # unreachable: check_identity routes only these two forms


_ENTRY_DATE = re.compile(r"\bef\. (\d{1,2})-(\d{1,2})-(\d{2})\b")                 # ODE 50-2016, f. & cert. ef. 11-1-16
_ENTRY_DATE_LONG = re.compile(r"\beffective (\d{1,2})/(\d{1,2})/(\d{4})\b")        # TSPC 19-2023, amend filed 10/23/2023, effective 11/01/2023


def _rule_effective_date(text):
    """A single rule page lists its history newest first under `History:`; the first entry's `ef.` date is the
    date the rule's current text took effect. A division page has one History per rule: no single date."""
    lines = text.splitlines()
    marks = [i for i, l in enumerate(lines) if l == "History:"]
    if len(marks) != 1 or marks[0] + 1 >= len(lines):
        return None
    entry = lines[marks[0] + 1]
    if m := _ENTRY_DATE_LONG.search(entry):
        month, day, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
    elif m := _ENTRY_DATE.search(entry):
        month, day, yy = int(m.group(1)), int(m.group(2)), int(m.group(3))
        year = 2000 + yy if yy < 70 else 1900 + yy
    else:
        return None
    try:
        return datetime.date(year, month, day).isoformat()
    except ValueError:
        return None


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute":
        text = ors_html_to_text(raw)
        return slice_chapter(text, slice_["section_start"], slice_["section_end_before"]) if slice_ else text
    if fmt == "html" and doc_type == "rule":
        return oar_html_to_text(raw)
    return None


def effective_date(text, doc_type):
    if doc_type == "rule":
        return _rule_effective_date(text)          # never the label reader: rule text says "effective date" in prose
    return UNHANDLED


_EDITION = re.compile(r"^(\d{4} EDITION)$", flags=re.M)


def source_version(text, doc_type, fmt):
    """A whole ORS chapter page prints its edition on a line of its own ("2025 EDITION"); a slice starts at its
    section and prints none."""
    if doc_type == "statute" and (m := _EDITION.search(text)):
        return m.group(1)
    return None


_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"]
_OPERATIVE = re.compile(r"\b(?:operative|effective|takes effect)\b[^.\[\]]{0,40}?\b(" + "|".join(_MONTHS)
                        + r")\s+(\d{1,2}),\s+(\d{4})", flags=re.I)
_ORS_CITATION = re.compile(r"ORS (\d{1,3}[A-Z]?\.\d{3}[A-Z]?)(?: to (\d{1,3}[A-Z]?\.\d{3}[A-Z]?))?")
_ORS_CHAPTER = re.compile(r"ORS chapter (\d{1,3}[A-Z]?)")


def _not_yet_operative(text: str, today: datetime.date | None = None) -> list[str]:
    """ISO dates after `today` that the text prints as the day a provision becomes operative or effective."""
    today = today or datetime.date.today()
    out = []
    for mon, day, year in _OPERATIVE.findall(" ".join(text.split())):
        try:
            d = datetime.date(int(year), _MONTHS.index(mon.capitalize()) + 1, int(day))
        except ValueError:
            continue
        if d > today:
            out.append(d.isoformat())
    return out


def _check_statute_slice(src, text, what_is):
    """A slice is the cited provision when it opens on the heading of the first cited section, its last heading is
    the last cited section (bracketed entries for renumbered or repealed sections are not sections), the first
    heading is not a repeal or renumbering entry, and no date after today is printed as the day it becomes
    operative."""
    cite = _ORS_CITATION.fullmatch(src["citation"])
    lines = text.splitlines()
    if not cite or not lines:
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: no usable citation or no text")
    first, last = cite.group(1), cite.group(2) or cite.group(1)
    if lines[0].startswith(first + " ["):
        raise ValueError(f"{src['id']}: {src['citation']} is printed as repealed or renumbered: not in force")
    heads = [(i, n) for i, n in _body_headings(lines) if not re.match(rf"^{re.escape(n)} \[", lines[i])]
    sl = src.get("slice") or {}
    if sl.get("section_start") != first or not lines[0].startswith(first + " ") or not heads or heads[-1][1] != last:
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: the slice opens on "
                         f"{lines[0].split(' ')[0]!r} and its last section is {heads[-1][1] if heads else None!r}")
    if later := _not_yet_operative(text):
        raise ValueError(f"{src['id']}: {what_is} prints a date after today as the day it becomes operative "
                         f"({', '.join(sorted(set(later)))}): its text is not shown to be the law in force")
    return True


def _check_statute_chapter(src, text, what_is):
    """A whole chapter page opens on its own heading line, `Chapter 344 — Title`, and the seed title is that
    line followed by the edition in parentheses (the shared title check would not find the edition, which the page
    prints on a line of its own)."""
    chapter = _ORS_CHAPTER.fullmatch(src["citation"])
    first = text.splitlines()[0] if text.strip() else ""
    if (not chapter or not re.match(rf"Chapter {chapter.group(1)} — ", first)
            or not _squash(src["title"]).startswith(_squash(first))):
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: its first line is {first[:60]!r}")
    in_title = re.search(r"\((\d{4} Edition)\)\s*$", src["title"])
    printed = _EDITION.search(text)
    if not in_title or not printed or in_title.group(1).upper() != printed.group(1):
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']} as titled: the seed title names edition "
                         f"{in_title.group(1) if in_title else None!r}, the page prints "
                         f"{printed.group(1) if printed else None!r} (edition mismatch)")
    return True


def check_identity(src, text, what_is):
    cite = src["citation"]
    if src["doc_type"] == "statute" and (_ORS_CITATION.fullmatch(cite) or _ORS_CHAPTER.fullmatch(cite)):
        return _check_statute_slice(src, text, what_is) if src.get("slice") else _check_statute_chapter(src, text, what_is)
    if src["doc_type"] == "rule" and (_RULE_NUMBER.fullmatch(cite) or _DIVISION.fullmatch(cite)):
        return _check_rule(src, text, what_is)
    return False                                  # any other citation: the shared title check


def notes(src, fmt, text):
    if src["doc_type"] == "statute" and src.get("slice"):
        sl = src["slice"]
        return (f"The source serves the whole chapter as one page; this document is the provision {src['citation']}, "
                f"the lines from the heading of section {sl['section_start']} to the line before the heading of section "
                f"{sl['section_end_before']}, as the page prints them: heading, text, history note and any Note lines under it. "
                "HTML paragraphs unwrapped to one line per source paragraph; markup, spacing paragraphs and non-breaking "
                "spaces removed.")
    if src["doc_type"] == "statute":
        return ("HTML paragraphs unwrapped to one line per source paragraph; markup, spacing "
                "paragraphs and non-breaking spaces removed. The source serves the whole "
                "chapter as one page, so this document is the whole chapter.")
    if src["doc_type"] == "rule":
        return ("Rule text taken from the page's rule region; site navigation, footer and scripts, and the line under a "
                "single rule that offers a bookmark link, removed. One line per source line; on a division page a blank "
                "line before each rule number.")
    return None
