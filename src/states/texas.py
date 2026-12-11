"""Texas: the Perkins blocks of the WIOA combined plan on the DOL WIOA State Plan Portal, the Texas Education Agency's
and the Coordinating Board's PDFs (rules, guidelines, programs of study), and the identity checks and printed dates for
them. Hooks are described in src/states/__init__.py. Whole PDFs and Word files are the shared reader's
(`ingest_common`, `corpus_toolkit.docx_to_text`); the portal reader is the shared one (`src/dol_portal.py`)."""
from __future__ import annotations

import re

from src import dol_portal, perkins_pdf
from src.ingest_common import _MONTHS, pdf_to_text
from src.states import UNHANDLED


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == dol_portal.PORTAL_HOST:
        return dol_portal.portal_to_text(raw, dol_portal.OverlapPrompt())
    if fmt == "pdf" and slice_ and doc_type == "rule":
        return _cut_rule_sections(raw, slice_)
    return None


def _cut_rule_sections(raw, slice_):
    """Sections of the Commissioner's rules file (one PDF per subchapter): the printed lines from the heading of the
    first section to the line before the heading that ends the slice (`perkins_pdf.cut_lines` matches whole printed
    lines, so a table-of-contents row or a cross-reference that begins with the same words is not a heading)."""
    lines = pdf_to_text(raw).split("\n")
    start, stop = perkins_pdf.cut_lines(lines, slice_)
    return "\n".join(lines[start:stop]).rstrip() + "\n"


def _plan_block_heading(text):
    """The portal block's heading is the fourth line (plan, section, 'Narrative: x.', then the heading)."""
    lines = text.splitlines()
    return lines[3] if len(lines) > 3 else ""


def check_identity(src, text, what_is):
    """A portal block prints the plan name on every block of the plan, so the plan name alone cannot tell block a
    from block d: the block's own heading, as the page prints it, must be the entry's title."""
    if src.get("format") == "html" and text.startswith("Plan: "):
        if _plan_block_heading(text) != src["title"]:
            raise ValueError(f"{src['id']}: {what_is} is not the cited block: its heading is "
                             f"{_plan_block_heading(text)!r}, not {src['title']!r}")
    if src.get("doc_type") == "rule":
        _check_rule(src, text, what_is)
    return False                                   # the shared check then needs the identity_text in the text


_SECTION_HEAD = re.compile(r"^§(\d+\.\d+)\. ", flags=re.M)
_RULE_SECTION = re.compile(r"19 TAC §(\d+\.\d+)")
_RULE_SUBCHAPTER = re.compile(r"19 TAC Chapter (\d+), Subchapter ([A-Z]+)")


def _check_rule(src, text, what_is):
    """A section is the file with that one section heading; a subchapter is the file whose own `Subchapter X.` line
    and chapter heading are the cited ones and whose every section heading is in the cited chapter."""
    cite, heads = src["citation"], _SECTION_HEAD.findall(text)
    if m := _RULE_SECTION.fullmatch(cite):
        if heads != [m.group(1)]:
            raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints the section headings {heads[:3]} "
                             f"({len(heads)} in all)")
    elif m := _RULE_SUBCHAPTER.fullmatch(cite):
        chapter, sub = m.groups()
        lines = [" ".join(l.split()) for l in text.splitlines()]
        if not any(l.startswith(f"Chapter {chapter}. ") for l in lines):
            raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints no 'Chapter {chapter}.' heading")
        if not any(l.startswith(f"Subchapter {sub}. ") for l in lines):
            raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints no 'Subchapter {sub}.' heading")
        if not heads or any(h.split(".")[0] != chapter for h in heads):
            raise ValueError(f"{src['id']}: {what_is} is not {cite}: its section headings {heads[:3]} are not all in "
                             f"Chapter {chapter}")
    else:
        raise ValueError(f"{src['id']}: no identity check for the rule citation {cite!r}")


def notes(src, fmt, text):
    if fmt == "html" and src["url"].split("/")[2] == dol_portal.PORTAL_HOST:
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
                "prints, then Texas's narrative (the node's current answer), one line per paragraph, list item "
                "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal prints "
                "apart from the answer, is left out, and so is each paragraph or list item of the narrative that repeats it "
                "(a block whose words, ignoring case, punctuation, a leading item number and any one-letter word, are a run "
                "of the prompt, or all but a word or two of one of the prompt's own blocks). A paragraph that begins with a run "
                "of twelve or more of the prompt's words and goes on with the state's own has the run cut and the state's own "
                "words kept whole. Images are written as [Image: alternative text]." + dol_portal.OVERLAP_NOTES)
    return None


def extra_notes(src, fmt, text, eff, version):
    """The Workforce Pell occupations workbook holds the pairs Appendix B of the Guidelines prints: said on the document."""
    if src["id"] == "tx-thecb-wfp-eligible-occupations":
        return (" Its 363 SOC/CIP pairs equal, pair for pair, the 363 pairs of Appendix B of tx-thecb-wfp-guidelines (checked "
                "2026-12-11, nothing missing on either side), so the corpus holds the same list twice (docs/spec.md, Perkins "
                "plans, rule 6: an appendix that reproduces another instrument points to that instrument). The workbook is "
                "the THECB's own file of the list. Whether to hold both is put to the owner.")
    return ""


# ---- printed dates ------------------------------------------------------------------------------------------

_SOURCE_NOTE = re.compile(r"^Source: (.*?)(?:\n\s*\n|\Z)", flags=re.M | re.S)
_EFFECTIVE_ON = re.compile(rf"effective ({_MONTHS}) (\d{{1,2}}), (\d{{4}})")


def effective_date(text, doc_type):
    """A rule section prints its history in a `Source:` note ("adopted to be effective ..., amended to be effective
    ..."); the date of the text in force is the last one. A file of many sections (a subchapter) prints many such
    notes and gets none. The shared reader's `Effective:` label is not used for a rule: rule prose says "effective
    date" about other things."""
    if doc_type == "rule":
        notes_ = _SOURCE_NOTE.findall(text)
        if len(notes_) != 1:
            return None
        dates = _EFFECTIVE_ON.findall(" ".join(notes_[0].split()))
        if not dates:
            return None
        return _iso(*dates[-1])
    if doc_type == "procedure" and (m := _GUIDELINES_EFFECTIVE.search(" ".join(text.split()))):
        return _iso(*m.groups())
    return UNHANDLED


_GUIDELINES_EFFECTIVE = re.compile(rf"Guidelines are effective ({_MONTHS}) (\d{{1,2}}), (\d{{4}})")


def _iso(month, day, year):
    return f"{int(year):04d}-{_MONTHS.split('|').index(month) + 1:02d}-{int(day):02d}"
