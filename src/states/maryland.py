"""Maryland: the General Assembly's Annotated Code pages (one section per page), the Library of Maryland Regulations'
pages for a regulation and an executive order, and the identity checks and printed dates for them. Whole PDFs are the
shared reader's (`ingest_common`), the HTML tree is `src/html_reader.py`. Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from src.html_reader import Node, find, parse, render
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


# ---- the Library of Maryland Regulations: a regulation or an executive order per page --------------------

def _is_toc(n: Node) -> bool:
    return n.tag == "nav" and "toc" in n.classes


def comar_html_to_text(raw: bytes) -> str:
    """The titles the page lists above the document (its breadcrumb, from the Code down to the document's parent; its
    last entry is the document's own heading, which the article prints), then the
    `<article>`: the heading, the paragraphs (one line each, the paragraph's letter or number first) and the page's
    own notes (cross references, administrative history). The menus, the previous and next links and the footer
    are not the regulation. A chapter or title page, whose article is a table of contents, holds no regulation."""
    tree = parse(raw)
    article = find(tree, lambda n: n.tag == "article" and "content" in n.classes)
    if (article is None or find(article, _is_toc) is not None
            or find(article, lambda n: n.tag == "p") is None):
        raise ValueError("Maryland page has no regulation text: the page is not a regulation or an executive order "
                         "of the Code of Maryland Regulations, or its layout changed")
    trail = find(tree, lambda n: n.tag == "ul" and "ancestors" in n.classes)
    crumbs = [li.text() for li in trail.children if isinstance(li, Node) and li.tag == "li"][1:-1] if trail else []
    lines = crumbs + render(article)
    return "\n".join(lines) + "\n"


_CITED_REGULATION = re.compile(r"COMAR (\d+[A-Z]?)\.(\d\d)\.(\d\d)\.(\d\d(?:-\d)?)")
_CITED_ORDER = re.compile(r"COMAR (01\.01\.\d{4}\.\d+)")


def _check_comar(src, text, what_is):
    cite, lines = src["citation"], text.splitlines()
    if src["doc_type"] == "executive_order":
        m = _CITED_ORDER.fullmatch(cite)
        ok = bool(m) and f"Executive Order {m.group(1)}" in lines
    else:
        m = _CITED_REGULATION.fullmatch(cite)
        ok = bool(m) and any(l.startswith(f"Title {m.group(1)} ") for l in lines) \
            and any(l.startswith(f"Subtitle {m.group(2)} ") for l in lines) \
            and any(l.startswith(f"Chapter {m.group(3)} ") for l in lines) \
            and any(l.startswith(f".{m.group(4)} ") for l in lines)
    if not ok:
        raise ValueError(f"{src['id']}: {what_is} is not the cited {src['doc_type'].replace('_', ' ')} {cite}: it prints "
                         f"{[l for l in lines[:6]]}")
    return False                          # the shared check then needs the title or `identity_text` in the text


# ---- hooks (see src/states/__init__.py) ----------------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "statute" and slice_:
        return statute_pdf_to_text(raw, slice_)
    if fmt == "html" and doc_type == "statute":
        return statute_html_to_text(raw, slice_)
    if fmt == "html" and doc_type in ("rule", "executive_order"):
        return comar_html_to_text(raw)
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
    if fmt != "html":
        return None
    if src["doc_type"] == "statute":
        return ("Text read from the General Assembly's statute page for the one section (the text box with id "
                "StatuteText) and rendered one line per paragraph, the article's name first: the page's indentation "
                "(non-breaking spaces) is collapsed, and the Previous and Next buttons around the text, the "
                "menus and the footer are not read. The page prints no title for the section and no history note, "
                "so the entry's title is its article and number. The address asks for the page's option enactments=false, which the "
                "page's own selector labels 'Show statutes in effect as of January 1st of this year'.")
    if src["doc_type"] in ("rule", "executive_order"):
        return ("Text read from the Library of Maryland Regulations page for the one regulation or order and "
                "rendered one line per paragraph: first the titles the page lists above the document (the Code, the "
                "title, subtitle and chapter, as the page's navigation prints them), then the page's article (its "
                "heading, each paragraph with its letter or number, and the page's own notes: cross references and "
                "administrative history). The menus, the previous and next links and the footer are not read.")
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
