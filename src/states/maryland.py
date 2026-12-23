"""Maryland: the General Assembly's Annotated Code pages (one section per page), the Division of State Documents'
bulk XML for a regulation and an executive order, and the identity checks and printed dates for them. Whole PDFs are the
shared reader's (`ingest_common`), the HTML tree is `corpus_toolkit.html_reader`. Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import datetime
import re

from src import open_law_xml as olx
from corpus_toolkit.html_reader import Node, find, parse, render
from src.ingest_common import pdf_to_text
from src.perkins_pdf import cut_lines

_DASHES = str.maketrans({"–": "-", "—": "-"})


# ---- the General Assembly's statute pages: one section per page -------------------------------------

def _is_button_row(n: Node) -> bool:
    return n.tag == "div" and "row" in n.classes and find(n, lambda c: c.tag == "button") is not None


def statute_html_to_text(raw: bytes, slice_: dict | None = None) -> str:
    """The text inside `<div id="StatuteText">`: the article's name, the section number and its paragraphs, one line
    per paragraph (the page separates paragraphs with <br><br> and indents with non-breaking spaces). The Previous
    and Next buttons around it, the menus and the footer are not the section. A slice (`section_start`,
    `section_end_before`) keeps those two opening lines and then the page's lines from the first one that begins with
    `section_start` to the line before the first later one that begins with `section_end_before`."""
    box = find(parse(raw), lambda n: n.tag == "div" and n.attrs.get("id") == "StatuteText")
    lines = render(box, skip=_is_button_row) if box is not None else []
    if len(lines) < 2 or not lines[0].startswith("Article - ") or not re.match(r"^§\d+[A-Z]?[–-]\d+(?:\.\d+)?\.", lines[1]):
        raise ValueError("Maryland page has no statute text: the page is not a section of the Annotated Code, or its "
                         "layout changed")
    if slice_:
        first = next((i for i in range(2, len(lines)) if lines[i].startswith(slice_["section_start"])), None)
        if first is None:
            raise ValueError(f"section_start {slice_['section_start']!r} does not begin a line of the page: the text "
                             f"changed, or the slice is wrong")
        stop = next((i for i in range(first + 1, len(lines)) if lines[i].startswith(slice_["section_end_before"])), None)
        if stop is None:
            raise ValueError(f"section_end_before {slice_['section_end_before']!r} does not begin a line after "
                             f"{slice_['section_start']!r}: the cut would be a guess")
        lines = lines[:2] + lines[first:stop]
    return "\n".join(lines) + "\n"


_CITED_SECTION = re.compile(r"Annotated Code of Maryland, (.+?) Article, § (\d+[A-Z]?-\d+(?:\.\d+)?)(?:\(([a-z])\))?")


def _check_statute(src, text, what_is):
    m = _CITED_SECTION.fullmatch(src["citation"])
    if not m:
        raise ValueError(f"{src['id']}: citation {src['citation']!r} is not 'Annotated Code of Maryland, <Name> Article, § <n>'")
    lines = text.splitlines()
    head = re.match(r"^§(\d+[A-Z]?[–-]\d+(?:\.\d+)?)\.", lines[1]).group(1).translate(_DASHES) if len(lines) > 1 else ""
    opens = lines[2] if len(lines) > 2 else ""
    if (lines[0] != f"Article - {m.group(1)}" or head != m.group(2)
            or (m.group(3) and not opens.startswith(f"({m.group(3)}) "))):
        raise ValueError(f"{src['id']}: {what_is} is not the cited section {src['citation']}: it prints {lines[0]!r}, "
                         f"{lines[1] if len(lines) > 1 else ''!r}, {opens[:40]!r}")
    return False                          # the shared check then needs `identity_text` in the text


# ---- the General Assembly's Education Article PDF: a run of sections cut from the whole article -------------------

def statute_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """A run of sections of the Education Article PDF: the shared reader's text (`pdf_to_text`, `pdftotext -layout`),
    cut with the shared `cut_lines` from the whole line `section_start` prints (`§18–1801.`) to the whole line
    `section_end_before` prints after it. A marker is a whole line, so a section number that only begins with the
    same digits is not the marker, and one the article does not print is a refusal, not a guess."""
    lines = pdf_to_text(raw).split("\n")
    a, b = cut_lines(lines, slice_)
    return "\n".join(lines[a:b]).strip("\n") + "\n"


_CITED_RUN = re.compile(r"Annotated Code of Maryland, Education Article, §§ (\d+[A-Z]?-\d+(?:\.\d+)?) to (\d+[A-Z]?-\d+(?:\.\d+)?)")
_PDF_HEADING = re.compile(r"^§(\d+[A-Z]?[–-]\d+(?:\.\d+)?)\.\s*$")


def _check_statute_pdf(src, text, what_is):
    m = _CITED_RUN.fullmatch(src["citation"])
    if not m:
        raise ValueError(f"{src['id']}: citation {src['citation']!r} is not 'Annotated Code of Maryland, Education Article, "
                         f"§§ <first> to <last>'")
    heads = [h.group(1).translate(_DASHES) for l in text.splitlines() if (h := _PDF_HEADING.match(l.rstrip()))]
    if not heads or (heads[0], heads[-1]) != (m.group(1), m.group(2)):
        raise ValueError(f"{src['id']}: {what_is} is not the cited run {src['citation']}: its first and last section "
                         f"headings are {heads[:1] + heads[-1:]!r}")
    return False                          # the shared check then needs `identity_text` in the text


# ---- the Division of State Documents' bulk XML: one file per COMAR chapter or per year of executive orders ------

END_OF_FILE = "<end of file>"


def comar_xml_to_text(raw: bytes, slice_: dict | None) -> str:
    """One regulation (or order) of a chapter (or year) file. `slice` names it: `section_start` is its number (`.01`,
    `.22`) and `section_end_before` the number of the section that follows it in the file, or `<end of file>`
    for the last; a file where another section follows is refused, so a cut is never a guess. The text is the
    container's heading (`Chapter 02 ...`, `Executive Orders 2023`), the section's number and heading, its paragraphs
    one per line (`src/open_law_xml.py`) and the section's own Administrative History (and Authority) notes under
    their label."""
    if not slice_:
        raise ValueError("a COMAR file holds many sections: the entry needs a slice naming the regulation or order")
    start, end = slice_["section_start"], slice_["section_end_before"]
    sec = olx.read_section(raw, start)
    following = olx.following_number(raw, start)
    if end != (following or END_OF_FILE):
        raise ValueError(f"section_end_before {end!r} is not what follows {start} in the file ({following or END_OF_FILE!r})")
    head = ([f"{sec.prefix} {sec.number}", sec.heading] if sec.prefix == "Executive Order"
            else [f"{sec.number} {sec.heading}"])
    lines = ([sec.container] if sec.container else []) + head + sec.lines
    shown = {}
    for a in sec.annotations:
        shown.setdefault(a.subtype or a.kind, []).append(a.text)
    for label, texts in shown.items():
        lines += [label] + texts
    return "\n".join(lines) + "\n"


_CITED_REGULATION = re.compile(r"COMAR (\d+[A-Z]?)\.(\d\d)\.(\d\d)\.(\d\d(?:-\d)?)")
_CITED_ORDER = re.compile(r"COMAR (01\.01)\.(\d{4})\.(\d+)")


def _check_comar(src, text, what_is):
    """The file is the chapter (or year) the citation names, by its address in the repository, and the text is the
    regulation (or order) it cites, by the lines the reader wrote."""
    cite, lines, url = src["citation"], text.splitlines(), src.get("url") or ""
    if src["doc_type"] == "executive_order":
        m = _CITED_ORDER.fullmatch(cite)
        ok = bool(m) and url.endswith(f"/comar/01/01/{m.group(2)}.xml") and f"Executive Orders {m.group(2)}" in lines \
            and f"Executive Order .{m.group(3)}" in lines
    else:
        m = _CITED_REGULATION.fullmatch(cite)
        ok = bool(m) and url.endswith(f"/comar/{m.group(1)}/{m.group(2)}/{m.group(3)}.xml") \
            and any(l.startswith(f"Chapter {m.group(3)} ") for l in lines) \
            and any(l.startswith(f".{m.group(4)} ") for l in lines)
    if not ok:
        raise ValueError(f"{src['id']}: {what_is} is not the cited {src['doc_type'].replace('_', ' ')} {cite}: it prints "
                         f"{[l for l in lines[:6]]}")
    return False                          # the shared check then needs the title or `identity_text` in the text


_PINNED = re.compile(r"https://raw\.githubusercontent\.com/maryland-dsd/law-xml-codified/([0-9a-f]{40})/(us/md/exec/comar/.+\.xml)")
_PUBLISHED = {"24036759808448b5626880d37ff6ab49d16b06e8": "2026-06-19"}
# The words of the repository's license.md at that commit, the link markup left out (tests/fixtures/maryland/law-xml-codified-license.md).
_LICENCE = ("The content in this commit is licensed under the CC-BY-SA 4.0 license with copyright held by the State of "
            "Maryland. The content in this commit will be dedicated to the public domain under the CC0 1.0 license 180 days "
            "after publication.")


def _official_address(src) -> str:
    m = _CITED_ORDER.fullmatch(src["citation"]) or _CITED_REGULATION.fullmatch(src["citation"])
    return "https://regs.maryland.gov/us/md/exec/comar/" + src["citation"].removeprefix("COMAR ") if m else ""


def _xml_notes(src) -> str:
    m = _PINNED.fullmatch(src.get("url") or "")
    if not m or m.group(1) not in _PUBLISHED:
        raise ValueError(f"{src['id']}: the url is not a file pinned to a commit of the Division of State Documents' "
                         f"repository that the curator note knows the licence of: {src.get('url')!r}")
    commit, path = m.groups()
    published = _PUBLISHED[commit]
    order = src["doc_type"] == "executive_order"
    unit = "the year's executive orders" if order else "the chapter"
    read = (f"Text read from the Division of State Documents' XML of {unit} in the repository github.com/maryland-dsd/law-xml-codified, "
            f"the file {path} at commit {commit} (published {published}), which is this document's source_url: "
            f"this document is the one {'order' if order else 'regulation'} numbered {src['slice']['section_start']} in that file. "
            "Read with the Open Law XML reader (src/open_law_xml.py): the "
            f"{'year' if order else 'chapter'}'s heading, the section's number and heading, each paragraph one line with its letter "
            "or number first and its words as the file has them (whitespace squashed)"
            + (", and the section's own Administrative History note. The year's file holds no notes at the level of the whole year, "
               "so none is left out of it."
               if order else
               ". The regulation has no note of its own in the file. The file's notes that belong to the whole chapter (its Authority "
               "and administrative history) are not read.")
            + " The lists of cross references that the official page prints are computed by the site and are not in the file."
            + ("" if order else " The title and subtitle names the official page printed above the regulation are not in the "
               "chapter file and are not read."))
    licence = (f" The repository's license.md at that commit says: '{_LICENCE}' (its link markup left out). 180 days after {published} is "
               f"{(datetime.date.fromisoformat(published) + datetime.timedelta(days=180)).isoformat()}, the date from which the text of "
               "that commit is dedicated to the public domain.")
    page = (f" The official page for it is {_official_address(src)} (not requested: the site asks not to be scraped and points to "
            "this bulk download; the address is given as text for a reader to open).")
    if order:
        status = (" The file has changed since that commit (the repository's newest publication branch, publication/2026-12-10, holds a "
                  "different file), so this text is the order as the 2023 file at that commit prints it. In that file the order's own "
                  "section carries no note that this order was rescinded or amended (its only line before the text, '(Rescinds Executive "
                  "Order 01.01.2015.19)', says what it rescinds, and its only note is its effective date); a later year's file, or a "
                  "later version of this one, could say that it was rescinded or amended, and neither was read.")
    else:
        status = (" The file is byte-identical to the same file on the repository's newest publication branch, publication/2026-12-10 "
                  "(compared by the file's hash on 2026-12-16), so this text is also the current text of the regulation as of that branch.")
    return read + licence + page + status


# ---- hooks (see src/states/__init__.py) ----------------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "statute" and slice_:
        return statute_pdf_to_text(raw, slice_)
    if fmt == "html" and doc_type == "statute":
        return statute_html_to_text(raw, slice_)
    if fmt == "xml" and doc_type in ("rule", "executive_order"):
        return comar_xml_to_text(raw, slice_)
    return None


def check_identity(src, text, what_is):
    if src["doc_type"] == "statute" and what_is == "PDF":
        return _check_statute_pdf(src, text, what_is)
    if src["doc_type"] == "statute":
        return _check_statute(src, text, what_is)
    if src["doc_type"] in ("rule", "executive_order"):
        return _check_comar(src, text, what_is)
    return False


def notes(src, fmt, text):
    if fmt == "xml" and src["doc_type"] in ("rule", "executive_order"):
        return _xml_notes(src)
    if fmt != "html":
        return None
    if src["doc_type"] == "statute":
        return ("Text read from the General Assembly's statute page for the one section (the text box with id "
                "StatuteText) and rendered one line per paragraph, the article's name first: the page's indentation "
                "(non-breaking spaces) is collapsed, and the Previous and Next buttons around the text, the "
                "menus and the footer are not read. The page prints no title for the section and no history note, "
                "so the entry's title is its article and number. The address asks for the page's option enactments=false, which the "
                "page's own selector labels 'Show statutes in effect as of January 1st of this year'.")
    return None


def extra_notes(src, fmt, text, eff, version):
    if fmt == "pdf" and src["doc_type"] == "statute" and src.get("slice"):
        sl = src["slice"]
        return (f" The source is the General Assembly's Education Article PDF, the whole article in one file; this document is "
                f"the sections from the line '{sl['section_start']}' to the line before the line '{sl['section_end_before']}', as "
                "extracted. The page numbers the PDF prints between its pages (such as '- 1717 -') fall inside the run and stay.")
    if src["doc_type"] == "statute" and src.get("slice"):
        sl = src["slice"]
        return (f" This document is a slice of the section: its first two lines, then the page's lines from the first one that "
                f"begins '{sl['section_start']}' to the line before the first later one that begins "
                f"'{sl['section_end_before']}'. The rest of the section is not here.")
    return ""
