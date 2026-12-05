"""Michigan: the Legislature's statute pages (one per section, or one per act), the executive orders in the
Legislature's archive, and the identity checks and notes for them. Michigan files Perkins alone and its plan is
a stub (the host refused), so there is no plan hook. Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from src import html_reader
from src.ingest_common import _MONTHS, restored_note
from src.states import UNHANDLED

_WRAPPERS = {"sectionWrapper", "statuteWrapper"}


def statute_html_to_text(raw: bytes) -> str:
    """The act or section as the Legislature's page prints it: each `statuteWrapper` (the act's heading, long title
    and history) and `sectionWrapper` (the act's heading, the section's heading, its paragraphs, its history and
    notes), in page order, one line per paragraph. The page's menus, banner and links are not read."""
    tree = html_reader.parse(raw)
    wrappers = []

    def collect(node):
        for c in node.children:
            if isinstance(c, html_reader.Node):
                if c.classes & _WRAPPERS:
                    wrappers.append(c)
                else:
                    collect(c)

    collect(tree)
    if not wrappers:
        raise ValueError("Michigan statute page has no statute or section text: the page layout changed or it is "
                         "not a statute page")
    lines = [line for w in wrappers for line in html_reader.render(w)]
    return "\n".join(lines) + "\n"


# The archive's pages carry release-date rows and a copyright line, which are not the order.
_ORDER_FURNITURE = re.compile(r"(?:Release Date:|Last Update:|Copyright\s)")


def order_html_to_text(raw: bytes) -> str:
    """The order as the archive's page prints it, one line per paragraph. The files are Windows-1252, some with no
    charset declared, so they are decoded here (UTF-8 first, then Windows-1252) and handed to the shared reader as
    UTF-8. Layout tables are read as blocks, not as one row; the page's release-date rows and copyright line are
    dropped."""
    try:
        page = raw.decode("utf-8")
    except UnicodeDecodeError:
        page = raw.decode("cp1252", errors="replace")
    page = re.sub(r"charset=[\w-]+", "charset=utf-8", page, count=1, flags=re.I)
    lines = [ln for ln in html_reader.render(html_reader.parse(page.encode("utf-8")))
             if not _ORDER_FURNITURE.match(ln.strip())]
    if not lines:
        raise ValueError("Michigan executive order page has no text")
    return "\n".join(lines) + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute" and not slice_:
        return statute_html_to_text(raw)
    if fmt == "html" and doc_type == "executive_order" and not slice_:
        return order_html_to_text(raw)
    return None


_MCL_SECTION = re.compile(r"MCL (\d+\.\d+[a-z]?)")
_ACT = re.compile(r"(Act \d+ of \d{4})(?: \(MCL [\d.a-z]+ to [\d.a-z]+\))?")


def _check_statute(src, text, what_is):
    """A section page's heading line opens on the section number (`388.805 Grants ...`): the number is read whole
    (388.80 is not 388.805). A whole act prints its own `Act N of Y` line under its heading. The shared check then
    needs the seed title in the text."""
    cite = src["citation"]
    if m := _MCL_SECTION.fullmatch(cite):
        number = m.group(1)
        heading = next((ln for ln in text.splitlines() if re.match(r"\d+\.\d+[a-z]? ", ln)), "")
        if heading.split(" ", 1)[0] != number:
            raise ValueError(f"{src['id']}: {what_is} is not MCL {number}: its section heading is {heading[:60]!r}")
    elif m := _ACT.fullmatch(cite):
        if m.group(1) not in text.splitlines():
            raise ValueError(f"{src['id']}: {what_is} is not {m.group(1)}: no line of it prints that act")
    return False


_ORDER_CITE = re.compile(r"Executive Order No\. (\d{4})-(\d+)")
_ORDER_HEAD = re.compile(r"EXECUTIVE ORDER No\.?\s*(\d{4})\s*-\s*(\d+)", flags=re.I)
_ORDER_EFFECTIVE = re.compile(rf"provisions of this Executive Order (?:are|shall be) effective ({_MONTHS})\s+(\d{{1,2}}),\s+(\d{{4}})")


def _check_order(src, text, what_is):
    """The order's first line prints its number (`EXECUTIVE ORDER No.2007 - 4`), read whole (2007-4 is not 2007-40).
    The shared check then needs the seed title in the text."""
    m = _ORDER_CITE.fullmatch(src["citation"])
    first = text.splitlines()[0] if text.strip() else ""
    head = _ORDER_HEAD.fullmatch(first.strip())
    if not m or not head or (head.group(1), head.group(2)) != m.groups():
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: it opens {first[:60]!r}")
    return False


def check_identity(src, text, what_is):
    if src["doc_type"] == "statute":
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "executive_order":
        return _check_order(src, text, what_is)
    return False


def effective_date(text, doc_type):
    """An order prints when it takes effect in its closing paragraph ("the provisions of this Executive Order are
    effective July 1, 2007"); one that takes effect "upon filing" prints no date. A statute never gets one (the
    shared reader)."""
    if doc_type != "executive_order":
        return UNHANDLED
    m = _ORDER_EFFECTIVE.search(" ".join(text.split()))
    if not m:
        return None
    return f"{int(m.group(3)):04d}-{_MONTHS.split('|').index(m.group(1)) + 1:02d}-{int(m.group(2)):02d}"


def extra_notes(src, fmt, text, eff, version):
    """Where a snapshot restored from git history came from."""
    return restored_note(src["id"])


def notes(src, fmt, text):
    if src["doc_type"] == "statute" and fmt == "html":
        return ("Text taken from the Michigan Legislature's page (legislature.mi.gov, Michigan Compiled Laws): the act's "
                "heading and, for a whole act, its long title and history; each section's heading, section number, text, "
                "history and the compiler's notes the page prints under it, one line per paragraph, in page order. The "
                "page's banner, menus, search boxes, previous and next links and footer are not read; tags are removed "
                "and white space is collapsed.")
    if src["doc_type"] == "executive_order" and fmt == "html":
        return ("Text taken from the page the Michigan Legislature's Executive Orders archive (legislature.mi.gov) serves for "
                "the order, one line per paragraph, in page order. The page is a Windows-1252 file (some print no charset) "
                "and is decoded as such. The archive's "
                "release-date and last-update rows and its copyright line are not part of the order and are not read; "
                "tags are removed and white space is collapsed. The signature and attestation lines are the page's own "
                "underscores and names.")
    return None
