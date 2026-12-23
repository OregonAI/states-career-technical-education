"""Virginia: the U.S. Department of Labor WIOA State Plan Portal's Perkins block of the combined plan 'Virginia PYs
2024-2027', the Code of Virginia and the Virginia Administrative Code as the Virginia Law portal prints them
(law.lis.virginia.gov), and the Board of Education's guidelines that the Career and Technical Education rule
incorporates (a PDF read by the shared reader). Hooks are described in src/states/__init__.py. The portal reader is
the shared one (`src/dol_portal.py`, issue #87), with the Overlap prompt rule passed in.
"""
from __future__ import annotations

import datetime
import re
import urllib.parse

from src import dol_portal
from corpus_toolkit.html_reader import find, parse, render
from src.ingest_common import _MONTHS, _squash
from src.states import UNHANDLED

PORTAL = "wioaplans.dol.gov"
LAW = "law.lis.virginia.gov"


def dol_to_text(raw: bytes) -> str:
    """One node of the plan on the WIOA State Plan Portal: the plan and section names and the node's heading the page
    prints above it, then the state's own narrative. The federal Plan Guide's prompt (`div.plan-description`) is left
    out (docs/spec.md, Perkins plans 2), and so is any paragraph or list item of the narrative that repeats it."""
    return dol_portal.portal_to_text(raw, dol_portal.OverlapPrompt())


def _cut(lines: list[str], start: str, end_before: str) -> list[str]:
    """The section's heading line, an empty line, then the lines from the first line that begins with `start` to the
    line before the first later line that begins with `end_before`. A marker that is not on the page is an error:
    the cut would be a guess."""
    first = next((i for i, l in enumerate(lines) if i and l.startswith(start)), None)
    if first is None:
        raise ValueError(f"the slice's start {start!r} begins no line of the section (the page changed, or the slice is wrong)")
    stop = next((i for i in range(first + 1, len(lines)) if lines[i].startswith(end_before)), None)
    if stop is None:
        raise ValueError(f"the slice's end {end_before!r} begins no line after {start!r}: the slice would be a guess")
    return [lines[0], ""] + lines[first:stop]


def code_to_text(raw: bytes, slice_: dict | None = None) -> str:
    """A section page of the Code of Virginia: the section's heading, its text and its history note (`span#va_code`),
    one line per paragraph by the shared HTML reader; with a slice, the heading and the lines it names. The page's print header (title and chapter names) and its print
    date, which is the day of the fetch, sit beside that span and are not the statute."""
    node = find(parse(raw), lambda n: n.tag == "span" and n.attrs.get("id") == "va_code")
    if node is None:
        raise ValueError("the page has no Code of Virginia section (span#va_code): not a section page of the Virginia Law "
                         "portal, or its layout changed")
    lines = render(node)
    if slice_:
        lines = _cut(lines, slice_["section_start"], slice_["section_end_before"])
    return "\n".join(lines) + "\n"


def admincode_to_text(raw: bytes) -> str:
    """A rule page or a whole-chapter page of the Virginia Administrative Code (`article#admincode`): the chapter or
    rule heading, every part, rule, authority line and history note in the order printed, one line per paragraph by the
    shared HTML reader. The page's navigation, print header and print date sit outside that article."""
    node = find(parse(raw), lambda n: n.tag == "article" and n.attrs.get("id") == "admincode")
    if node is None:
        raise ValueError("the page has no Virginia Administrative Code text (article#admincode): not a rule or chapter page "
                         "of the Virginia Law portal, or its layout changed")
    return "\n".join(render(node)) + "\n"


# ---- printed dates ---------------------------------------------------------------------------------

_RULE_HEAD = re.compile(r"8VAC\d+-\d+-\d+\.")
_EFF = re.compile(rf"\beff\. ({_MONTHS}) (\d{{1,2}}), (\d{{4}})")
_ADOPTED = re.compile(r"Adopted by the\s+Virginia Board of Education\s+on\s+((?:[A-Z][a-z]+) \d{1,2}, \d{4})")


def effective_date(text, doc_type):
    """A single rule's historical note lists its Register entries oldest first (`Derived from Virginia Register Volume
    34, Issue 24, eff. August 23, 2018; amended, ... eff. October 24, 2024.`); the newest `eff.` date is the day its
    current text took effect. A whole chapter has no one date, and a statute's notes belong to its amending acts."""
    if doc_type != "rule":
        return UNHANDLED
    lines = text.splitlines()
    if not lines or not _RULE_HEAD.match(lines[0]):
        return None
    dates = []
    for m in _EFF.finditer(lines[-1]):
        try:
            dates.append(datetime.date(int(m.group(3)), _MONTHS.split("|").index(m.group(1)) + 1, int(m.group(2))))
        except ValueError:
            return None
    return max(dates).isoformat() if dates else None


def source_version(text, doc_type, fmt):
    """The Guidelines for Academic and Career Plans print the date the Board adopted them on their cover. It is kept as
    printed: an adoption date is not an effective date."""
    if doc_type == "procedure" and fmt == "pdf" and (m := _ADOPTED.search(text)):
        return f"Adopted by the Virginia Board of Education on {m.group(1)}"
    return None


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == PORTAL:
        return dol_to_text(raw)
    if fmt == "html" and host == LAW and doc_type == "statute":
        return code_to_text(raw, slice_)
    if fmt == "html" and host == LAW and doc_type == "rule":
        return admincode_to_text(raw)
    return None


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan name the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: Virginia PYs 2024-2027')")
    lines = [_squash(l) for l in text.splitlines()]
    letter = src["title"][:1].lower()
    needs = [("plan", _squash(src["identity_text"])),
             ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {letter}."),
             ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: it does not print the {what} line {line!r}")


def _check_first_line(src, text, what_is):
    """A section or rule is the cited one when the first line of its text is the identity phrase (`§ 22.1-227.01`,
    `8VAC20-23-220`), alone or followed by a period, a space and the heading: `§ 22.1-227.01` is neither `§ 22.1-227.011` nor `§ 22.1-227`."""
    want = _squash(src["identity_text"])
    first = next((_squash(l) for l in text.splitlines() if l.strip()), "")
    if first != want and not first.startswith(want + ". "):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: its first line is {first[:80]!r}, "
                         f"not {src['identity_text']!r}")


_HEAD_LINES = 40       # a guideline names itself on its cover page: a text that only mentions it later is not it


def _check_heading(src, text, what_is):
    """A guideline PDF is the cited one when its identity phrase (else its title) is printed in the first lines."""
    want = src.get("identity_text") or src["title"]
    first = "\n".join([l for l in text.splitlines() if l.strip()][:_HEAD_LINES])
    if _squash(want) not in _squash(first):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {want!r} does not appear in the first "
                         f"{_HEAD_LINES} lines of its text")


def check_identity(src, text, what_is):
    host = urllib.parse.urlsplit(src.get("url") or "").hostname
    if src["doc_type"] == "perkins_plan" and host == PORTAL:
        _check_dol(src, text, what_is)
        return True
    if host == LAW and src["doc_type"] in ("statute", "rule"):
        if not src.get("identity_text"):
            raise ValueError(f"{src['id']}: a Code or Administrative Code entry needs identity_text (the section number "
                             "the page prints first, e.g. '§ 22.1-227.01')")
        _check_first_line(src, text, what_is)
        return True
    if src["doc_type"] == "procedure" and (src.get("format") or "pdf") == "pdf":
        _check_heading(src, text, what_is)
        return True
    return False


def notes(src, fmt, text):
    host = urllib.parse.urlsplit(src["url"]).hostname
    if fmt != "html":
        return None
    if host == PORTAL:
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
                "prints, then the state's narrative (the node's current answer), one line per paragraph, list item "
                "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal prints "
                "apart from the answer, is left out, and so is each paragraph or list item of the narrative that repeats it "
                "(Virginia pasted many of the prompts into its answer, with the Guide's item numbers): a block whose words, "
                "ignoring case, punctuation, a leading item number and any one-letter word, are a run of the prompt, or all but "
                "a word or two of one of the prompt's own blocks (a change of up to two words in a row inside the run, such as a "
                "footnote mark's digit, is tolerated). A paragraph that begins with a run of twelve or more of the prompt's words "
                "and goes on with the state's own has the run cut and the state's own words kept whole. Images are written as "
                "[Image: alternative text]." + dol_portal.OVERLAP_NOTES)
    if host == LAW and src["doc_type"] == "statute":
        out = ("Text taken from the section page of the Virginia Law portal (law.lis.virginia.gov): the section's heading, its "
               "text and its history note (the acts that enacted and amended it), one line per paragraph. Left out: the page's "
               "navigation, its print header (the title and chapter names) and its print date, which is the day the page was "
               "fetched and not part of the statute.")
        if src.get("slice"):
            sl = src["slice"]
            out += (f" The page is a whole section of general education law; this document is its heading, an empty line and "
                    f"the lines from the first line that begins '{sl['section_start']}' to the line before the first later line "
                    f"that begins '{sl['section_end_before']}'. The rest of the section is not part of this document.")
        return out
    if host == LAW and src["doc_type"] == "rule":
        return ("Text taken from the page of the Virginia Law portal (law.lis.virginia.gov) that prints the Virginia "
                "Administrative Code text: the heading, each part and rule, the statutory authority line and the historical "
                "notes in the order printed, one line per paragraph. Left out: the page's navigation, its print header and its "
                "print date, which is the day the page was fetched and not part of the rule. A single rule's effective_date is "
                "the newest `eff.` date its historical note prints; a whole chapter has none.")
    return None
