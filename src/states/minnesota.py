"""Minnesota: the Revisor's statute and rule pages, the Minnesota State Board policy, procedure and CTE site
pages, and the U.S. Department of Labor WIOA State Plan Portal's Perkins blocks, with their identity checks and
printed dates. Hooks are described in src/states/__init__.py. Word files are the toolkit's
(`corpus_toolkit.docx_to_text`) and PDFs the shared reader's (`ingest_common`); Minnesota seeds none.

All three kinds of page are read by the shared HTML reader (`corpus_toolkit.html_reader`): a tree built with the standard
library's parser, then rendered one line per block (paragraph, heading, list item, table row). What differs is
the region each site's text sits in and the furniture around it."""
from __future__ import annotations

import datetime
import re

from src import dol_portal
from corpus_toolkit.html_reader import Glue, find, parse, render
from src.ingest_common import _squash
from src.states import UNHANDLED


# ---- the reader: the shared HTML tree reader, with the Revisor's label markup glued ---------------------------

# Number labels (Revisor's `Subp. 2.`, `A.`, `(1)`) and the headnote after them are glued to the paragraph that follows.
_GLUE = Glue(labels=frozenset({"subp_no", "subd_no", "item_no", "subitem_no", "unit_no", "subunit_no"}),
             parents=frozenset({"history", "stat_auth", "published"}))


def _render(node, skip=lambda n: False) -> list[str]:
    return render(node, skip, glue=_GLUE)


# ---- Revisor: statute sections and rule parts and chapters ---------------------------------------

def revisor_to_text(raw: bytes, doc_type: str) -> str:
    """A Revisor page: the heading it prints for the edition (`2026 Minnesota Statutes`, `Minnesota Administrative
    Rules`), then the statute or rule region (`#xtend`) one line per paragraph. The resource box, navigation, the
    Authenticate and PDF links and the footer around it are not text of the instrument."""
    tree = parse(raw)
    region = find(tree, lambda n: n.attrs.get("id") == "xtend")
    if region is None:
        what = "statute" if doc_type == "statute" else "rule"
        raise ValueError(f"the page has no {what} region (#xtend): not a Revisor {what} page, or its layout changed")
    header = find(tree, lambda n: n.attrs.get("id") == "header")
    h1 = find(header, lambda n: n.tag == "h1") if header is not None else None
    lines = ([h1.text()] if h1 is not None and h1.text() else []) + _render(region)
    return "\n".join(lines) + "\n"


# ---- Minnesota State: Board policy and procedure pages, and the CTE site -------------------------

def minnstate_to_text(raw: bytes) -> str:
    """A minnstate.edu page: the text of `main#content` (its heading and body). The page-menu dropdown, the
    feedback panel, a banner carousel and the site header, footer and scripts around it are not text of the instrument. A table is
    one line per row (cells joined by ' | '); an image with alternative text is written as `[Image: alt]`."""
    tree = parse(raw)
    main = find(tree, lambda n: n.tag == "main" and n.attrs.get("id") == "content")
    if main is None:
        raise ValueError("the page has no main#content region: not a minnstate.edu page, or its layout changed")
    drop = lambda n: bool(n.classes & {"sideNav", "grayPanel", "carousel"})
    return "\n".join(_render(main, drop)) + "\n"


def slice_lines(text: str, start: str, end_before: str) -> str:
    """The lines from the one line that begins with `start` to the line before the first later line that
    begins with `end_before`."""
    lines = text.splitlines()
    first = [i for i, l in enumerate(lines) if l.startswith(start)]
    if len(first) != 1:
        raise ValueError(f"{start!r} begins {len(first)} lines of the page (the layout changed, or the slice is wrong)")
    stop = next((i for i in range(first[0] + 1, len(lines)) if lines[i].startswith(end_before)), None)
    if stop is None:
        raise ValueError(f"{end_before!r} does not begin a line after {start!r}: the slice would be a guess")
    return "\n".join(lines[first[0]:stop]) + "\n"


# ---- DOL WIOA State Plan Portal: one Perkins block -----------------------------------------------

def dol_to_text(raw: bytes) -> str:
    """One node of a plan on the WIOA State Plan Portal (the shared reader, `src.dol_portal`): the plan and section
    names and the node's heading the page prints above it, then the state's own narrative. The federal Plan Guide's
    prompt (`div.plan-description`) is left out (docs/spec.md, Perkins plans 2), and so is any paragraph or list item
    of the narrative that repeats it, because Minnesota pasted the prompts into its answer in bold italics: a
    paragraph is the prompt when its words are a run of the portal's prompt (or all but a word or two of one of its
    blocks), or when the whole paragraph is bold italic, the state's mark for a pasted prompt (a prompt the portal's
    own block does not print, from another part of the Plan Guide, is found that way)."""
    return dol_portal.portal_to_text(raw, dol_portal.OverlapPrompt(bold_italic=True))


# ---- hooks (see src/states/__init__.py) -----------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt != "html":
        return None
    if host == "www.revisor.mn.gov":
        return revisor_to_text(raw, doc_type)
    if host == "wioaplans.dol.gov":
        return dol_to_text(raw)
    if host == "www.minnstate.edu":
        text = minnstate_to_text(raw)
        if slice_:
            return text.splitlines()[0] + "\n" + slice_lines(text, slice_["section_start"], slice_["section_end_before"])
        return text
    return None


def effective_date(text, doc_type):
    """A Revisor page prints no effective date for a statute or a rule (`Published Electronically` is when the
    Revisor posted it); a Minnesota State policy, procedure or Guide page prints `Date of Implementation`."""
    if doc_type in ("policy", "procedure"):
        return _printed_date(text, "Date of Implementation")
    return None


_EDITION = re.compile(r"^\d{4} Minnesota Statutes$")
_PUBLISHED = re.compile(r"^Published Electronically: (\w+ \d{1,2}, \d{4})$", flags=re.M)


def source_version(text, doc_type, fmt):
    first = text.splitlines()[0] if text.strip() else ""
    if doc_type == "statute" and _EDITION.match(first):
        return first
    if doc_type == "rule":
        printed = _PUBLISHED.findall(text)
        return f"Published Electronically: {printed[0]}" if len(printed) == 1 else None
    if doc_type in ("policy", "procedure") and _printed_date(text, "Date of Last Review"):
        return f"Date of Last Review: {_printed_form(text, 'Date of Last Review')}"
    return None


def _printed_form(text, label):
    m = re.search(rf"^{label}: (\d{{1,2}}/\d{{1,2}}/\d{{2,4}})\b", text, flags=re.M)
    return m.group(1) if m else None


def _printed_date(text, label):
    """An ISO date for `Label: m/d/yy` (or yyyy) as the page prints it; a page that prints `0/0/0` has none.
    A two-digit year is read as 20yy: the policies date from 2005."""
    form = _printed_form(text, label)
    if not form:
        return None
    mon, day, yr = (int(x) for x in form.split("/"))
    if yr < 100:
        yr += 2000
    try:
        return datetime.date(yr, mon, day).isoformat()
    except ValueError:
        return None


# ---- identity -------------------------------------------------------------------------------------

# NOTE: _MONTHS, _OPERATIVE and _not_yet_operative are a verbatim state-local copy of the same block in
# src/states/oregon.py (shared-code edits were out of bounds for this branch). src/CLAUDE.md says cleanup two
# states need belongs in src/ingest_common.py: move all three there once the parallel state branches have merged,
# and delete the copies.
_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"]
_OPERATIVE = re.compile(r"\b(?:operative|effective|takes effect)\b[^.\[\]]{0,40}?\b(" + "|".join(_MONTHS)
                        + r")\s+(\d{1,2}),\s+(\d{4})", flags=re.I)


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


_STATUTE = re.compile(r"Minn\. Stat\. (\d{1,3}[A-Z]?\.\d{1,4}[A-Z]?)")
_RULE_PART = re.compile(r"Minn\. R\. (\d{4}\.\d{4})")
_RULE_CHAPTER = re.compile(r"Minn\. R\. chapter (\d{4})")


def _refuse(src, what_is, why):
    raise ValueError(f"{src['id']}: {what_is} is not the cited instrument {src['citation']}: {why}")


def _check_heading(src, text, what_is, edition_ok, number):
    """A Revisor page is the instrument when its first line is the edition heading, its second line is the
    heading the seed entry names (`identity_text`: the number and title as the Revisor prints them), and that
    heading begins with the cited number. A repealed section prints `[Repealed, ...]` in place of its title."""
    lines = text.splitlines()
    if len(lines) < 2 or not edition_ok(lines[0]):
        _refuse(src, what_is, f"its first line is {lines[0][:60]!r}" if lines else "it has no text")
    want = src.get("identity_text") or src["title"]
    if _squash(lines[1]) != _squash(want) or not lines[1].startswith(number):
        _refuse(src, what_is, f"its heading is {lines[1][:80]!r}, not {want!r}")
    if later := _not_yet_operative(text):
        raise ValueError(f"{src['id']}: {what_is} prints a date after today as the day it becomes operative "
                         f"({', '.join(sorted(set(later)))}): its text is not shown to be the law in force")


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan name the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: Minnesota PYs 2024-2027')")
    lines = [_squash(l) for l in text.splitlines()]
    letter = src["title"][:1]
    needs = [("plan", _squash(src["identity_text"])),
             ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {letter.lower()}."),
             ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            _refuse(src, what_is, f"it does not print the {what} line {line!r}")


def check_identity(src, text, what_is):
    cite, kind = src["citation"], src["doc_type"]
    if kind == "statute" and (m := _STATUTE.fullmatch(cite)):
        _check_heading(src, text, what_is, lambda l: bool(_EDITION.match(l)), m.group(1))
        return True
    if kind == "rule" and (m := _RULE_PART.fullmatch(cite)):
        _check_heading(src, text, what_is, lambda l: l == "Minnesota Administrative Rules", m.group(1))
        return True
    if kind == "rule" and (m := _RULE_CHAPTER.fullmatch(cite)):
        _check_heading(src, text, what_is, lambda l: l == "Minnesota Administrative Rules", f"CHAPTER {m.group(1)},")
        if not _PUBLISHED.search(text):
            # The Revisor's chapter index (/rules/<n>/) prints the same two heading lines but only the table of
            # parts; the whole chapter (/full) prints a `Published Electronically:` line under every part.
            _refuse(src, what_is, "it has no part text (no 'Published Electronically:' line): the chapter's table of "
                                  "parts, not the whole chapter")
        return True
    if kind == "perkins_plan":
        _check_dol(src, text, what_is)
        return True
    if kind in ("policy", "procedure"):
        first = text.splitlines()[0] if text.strip() else ""
        want = src.get("identity_text") or src["title"]
        if _squash(first) != _squash(want):
            _refuse(src, what_is, f"its heading is {first[:80]!r}, not {want!r}")
        return True
    return False


# ---- curator notes --------------------------------------------------------------------------------

def notes(src, fmt, text):
    if fmt != "html":
        return None
    host = src["url"].split("/")[2]
    if host == "www.revisor.mn.gov":
        what = "statute section" if src["doc_type"] == "statute" else "rule"
        scope = ("whole chapter, as one page" if src["url"].endswith("/full") else f"one {what} page")
        return (f"Text taken from the Revisor's page for the {what} ({scope}): the edition heading the page prints, then the "
                "statute or rule region, one line per paragraph, with a number label and its headnote joined to the "
                "paragraph that follows, a table row on one line (cells joined by ' | '), and the history, statutory "
                "authority and 'Published Electronically' lines as printed. The resource box, navigation, Authenticate and PDF "
                "links, permalink marks and footer are removed.")
    if host == "wioaplans.dol.gov":
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
                "prints, then the state's narrative (the node's current answer), one line per paragraph, list item "
                "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal prints "
                "apart from the answer, is left out, and so is each paragraph or list item of the narrative that repeats it "
                "word for word or with a word or two changed (Minnesota pasted the prompts into its answer in bold italics), "
                "and so is each paragraph that is wholly bold italic, the state's mark for a pasted prompt, as the spec requires.")
    if host == "www.minnstate.edu":
        base = ("Text taken from the page's main content region: its heading and body, one line per paragraph, heading, "
                "list item ('- ' for a bullet; an ordered item carries the marker the page prints for it: 1., a., A., i. or I.) "
                "and table row (cells joined by ' | '); an image that has alternative text is written "
                "as [Image: alt text]. The site header, page-menu dropdown, feedback panel, banner carousel, footer and scripts are removed.")
        if src.get("slice"):
            sl = src["slice"]
            return (base + f" The page serves the whole procedure; this document is its first line (the page heading) and the lines "
                    f"from the line beginning '{sl['section_start']}' to the line before the one beginning "
                    f"'{sl['section_end_before']}'.")
        return base
    return None
