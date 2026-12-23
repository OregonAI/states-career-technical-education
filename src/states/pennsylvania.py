"""Pennsylvania: the U.S. Department of Labor WIOA State Plan Portal's Perkins blocks, the Pennsylvania Code and
Bulletin's section pages, one slice of a Pennsylvania Code chapter PDF, and the Department of Education's guideline
page, with the identity checks for them. Hooks are described in src/states/__init__.py. Whole PDFs are read by the
shared reader (`ingest_common.pdf_to_text`), Word files by the toolkit (`corpus_toolkit.docx_to_text`), the portal
by the shared portal reader (`src/dol_portal.py`) and the HTML tree by the shared reader (`corpus_toolkit.html_reader`);
this module holds only what is particular to Pennsylvania's sources."""
from __future__ import annotations

import re
import urllib.parse

from corpus_toolkit import html_reader as hr
from src import dol_portal, perkins_pdf
from src.ingest_common import _LONG_DATE, _MONTHS, _squash, pdf_to_text, restored_note
from src.states import UNHANDLED


# ---- a section page of the Pennsylvania Code and Bulletin ------------------------------------------------

PACODE_HOST = "www.pacodeandbulletin.gov"
# The text window ends with the site's own notices (a reproduction notice, a note that the page may differ from the
# printed Code, and the page's Top / Bottom links): they are not the section.
_SITE_NOTICES = ("No part of the information on this site", "This material has been drawn directly from",
                 "Top Bottom")


def pacode_section_to_text(raw: bytes) -> str:
    """The text window of a section page (`div#pacode-text-window`) as the shared HTML reader writes it, one line per
    paragraph: the group heading the Code prints above the section, the section heading, its subsections, and its
    Authority, Source and Cross References notes. The page's menus, breadcrumb and the site notices at the foot of the
    window are not read."""
    window = hr.find(hr.parse(raw), lambda n: n.attrs.get("id") == "pacode-text-window")
    if window is None:
        raise ValueError("the page has no text window (div#pacode-text-window): not a Pennsylvania Code section page, "
                         "or its layout changed")
    lines = hr.render(window)
    while lines and lines[-1].startswith(_SITE_NOTICES):
        lines.pop()
    return "\n".join(lines) + "\n"


_SECTION_HEAD = re.compile(r"^§ (\d+\.\d+[a-z]?)\. ")
_CITED_SECTION = re.compile(r"22 Pa\. Code § (\d+\.\d+[a-z]?)")


def _check_section(src, text, what_is):
    """A section page is the cited section when it prints exactly one section heading and it is the cited number."""
    heads = [m.group(1) for l in text.splitlines() if (m := _SECTION_HEAD.match(l))]
    want = _CITED_SECTION.fullmatch(src["citation"]).group(1)
    if heads != [want]:
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: it prints section headings {heads}")


# ---- a guideline page of the Department of Education's site ---------------------------------------------------

PAGOV_HOST = "www.pa.gov"


def pagov_page_to_text(raw: bytes) -> str:
    """The page's title (the `h1` in `div.cmp-hero__title`) and its content section (`section.agencypage-content`)
    as the shared HTML reader writes them, one line per block. The agency menus, breadcrumb, footer and scripts around
    them are not the guideline."""
    tree = hr.parse(raw)
    hero = hr.find(tree, lambda n: "cmp-hero__title" in n.classes)
    title = hr.find(hero, lambda n: n.tag == "h1") if hero is not None else None
    body = hr.find(tree, lambda n: n.tag == "section" and "agencypage-content" in n.classes)
    if title is None or body is None:
        raise ValueError("the page has no title and content section (div.cmp-hero__title h1, "
                         "section.agencypage-content): not a Department of Education page, or its layout changed")
    return "\n".join([title.text()] + hr.render(body)) + "\n"


# ---- one subchapter of a Pennsylvania Code chapter PDF ------------------------------------------------------

def subchapter_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The lines of the chapter PDF, as the shared PDF reader writes them (page heads and feet kept), from the printed
    heading `section_start` to the line before the printed heading `section_end_before` (each one or more whole
    printed lines, spacing and case ignored). A marker the PDF does not print is an error."""
    lines = pdf_to_text(raw).splitlines()
    a, b = perkins_pdf.cut_lines(lines, slice_)
    return "\n".join(lines[a:b]).strip("\n") + "\n"


_CITED_RANGE = re.compile(r"22 Pa\. Code Chapter \d+, Subchapter [A-Z] \(§§ (\d+\.\d+)—(\d+\.\d+)\)")


def _section_key(number: str) -> tuple[int, int]:
    chapter, section = number.split(".")
    return int(chapter), int(section)


def _check_subchapter(src, text, what_is):
    """A subchapter cut is the cited one when the section headings it prints begin with the cited first section, end with
    the cited last and all lie between them."""
    first, last = _CITED_RANGE.fullmatch(src["citation"]).groups()
    heads = [m.group(1) for l in text.splitlines() if (m := _SECTION_HEAD.match(l))]
    ok = (bool(heads) and heads[0] == first and heads[-1] == last
          and all(_section_key(first) <= _section_key(h) <= _section_key(last) for h in heads))
    if not ok:
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: its section headings run "
                         f"{heads[:1]}..{heads[-1:]} ({len(heads)} headings)")


# ---- hooks (see src/states/__init__.py) ----------------------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == PAGOV_HOST and doc_type == "procedure":
        return pagov_page_to_text(raw)
    if fmt == "pdf" and slice_ and doc_type == "rule" and host == PACODE_HOST:
        return subchapter_pdf_to_text(raw, slice_)
    if fmt == "html" and host == dol_portal.PORTAL_HOST:
        return dol_portal.portal_to_text(raw, dol_portal.OverlapPrompt())
    if fmt == "html" and host == PACODE_HOST and doc_type == "rule":
        return pacode_section_to_text(raw)
    return None


def _refuse(src, what_is, why):
    raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {why}")


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan line the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: Pennsylvania PYs 2024-2027')")
    lines = [_squash(l) for l in text.splitlines()]
    needs = [("plan", _squash(src["identity_text"])),
             ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {src['title'][:1].lower()}."),
             ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            _refuse(src, what_is, f"it does not print the {what} line {line!r}")


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan":
        _check_dol(src, text, what_is)
        return True
    if src["doc_type"] == "rule" and _CITED_RANGE.fullmatch(src["citation"]):
        _check_subchapter(src, text, what_is)
        return False
    if src["doc_type"] == "rule" and _CITED_SECTION.fullmatch(src["citation"]):
        _check_section(src, text, what_is)
        return False                              # the shared check then needs the title in the text
    return False


_COVER_EFFECTIVE = re.compile(rf"^\s*Effective\s+((?:{_MONTHS})\s+\d{{1,2}},\s+\d{{4}})", re.M)


def effective_date(text, doc_type):
    if doc_type == "rule":
        return None                               # a section prints its amendments in its Source note, not one date
    if doc_type == "procedure" and (m := _COVER_EFFECTIVE.search(text)):
        # PDE's guideline covers print `Effective July 1, 2026 – June 30, 2027`, with no colon: the start is the date.
        d = _LONG_DATE.fullmatch(m.group(1))
        return f"{int(d.group(3)):04d}-{_MONTHS.split('|').index(d.group(1)) + 1:02d}-{int(d.group(2)):02d}"
    return UNHANDLED


def notes(src, fmt, text):
    if fmt != "html":
        return None
    if src["doc_type"] == "perkins_plan":
        return ("Text taken from the plan block's page on the DOL WIOA State Plan Portal: the plan and section names and the "
                "block heading the page prints, then the state's narrative (div.plan-answer__value), one line per paragraph, "
                "list item and table row. The federal Plan Guide's prompt, which the portal prints apart from the answer, is "
                "not read (docs/spec.md, Perkins plans 2), and a paragraph or list item of the narrative that repeats the "
                "block's own prompt is dropped, and so are the prompts of the Guide's other blocks that the state pasted into this one, "
                "as the held portal pages print them (src/plan_guide_prompts.txt). A prompt retyped with changes too large for the "
                "reader to match may remain in the text. A numbered list is numbered as the portal's markup shows it.")
    if src["doc_type"] == "rule":
        return ("Text taken from the section page's text window (div#pacode-text-window) of the Pennsylvania Code and "
                "Bulletin, one line per paragraph: the group heading the Code prints above the section, the section, and its "
                "Authority, Source and Cross References notes. The menus and breadcrumb around the window and the site "
                "notices at its foot (a reproduction notice, a note that the page may differ slightly from the official "
                "printed version, and the Top and Bottom links) are not read. A numeric character reference is read as the "
                "character it names (&#146; as the apostrophe).")
    if src["doc_type"] == "procedure":
        return ("Text taken from the page's title and its content section, one line per paragraph, heading or list item "
                "(a numbered list is numbered as the page shows it); the agency menus, breadcrumb and footer around "
                "them are not read.")
    return None


_REPRODUCTION_NOTICE = "No part of the information on this site may be reproduced for profit or sold for profit"


def _reproduction_notice(src, fmt):
    """Owner ruling 2026-12-15: the Code's rules are held and the site's notice is printed on the document. A section page
    prints it (its own div.disclaimer-hide, as quoted); a chapter PDF prints none, so the seed file's record of the site is
    quoted (without the full stop the record leaves off) and the note says the site's pages print it."""
    if src["doc_type"] != "rule" or urllib.parse.urlsplit(src.get("url") or "").hostname != "www.pacodeandbulletin.gov":
        return ""
    if fmt == "html":
        return f" The page prints this reproduction notice, left out of the text above: '{_REPRODUCTION_NOTICE}.'"
    return (f" The PDF does not print the site's reproduction notice; the site's section pages print it, as the seed file records "
            f"(_meta/sources/pennsylvania.yml): '{_REPRODUCTION_NOTICE}'.")


def extra_notes(src, fmt, text, eff, version):
    if fmt == "pdf" and src.get("slice") and src["doc_type"] == "rule":
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        return (f" The state posts the chapter as one PDF; this document is {src['title']}: the lines from the first printed "
                f"'{mark(sl['section_start'])}' to the line before the first printed '{mark(sl['section_end_before'])}', "
                "with the page heads and feet that fall inside the cut." + _reproduction_notice(src, fmt))
    return restored_note(src["id"]) + _reproduction_notice(src, fmt)
