"""Vermont: the Legislature's Vermont Statutes Online full-chapter pages, the State Board of Education's and the
Standards Board's rules and the Agency of Education's CTE documents (all PDFs), and the identity checks and printed
dates for them. PDFs (whole) are the shared reader's (`ingest_common`), HTML trees the shared `html_reader`, PDF cuts
the shared `perkins_pdf`. Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from corpus_toolkit import html_reader
from src import perkins_pdf
from src.ingest_common import _MONTHS, _squash, pdf_to_text

_LEGISLATURE = "legislature.vermont.gov"
_SECTION_LISTS = {"statutes-list", "statutes-detail"}     # a subchapter's sections; a chapter without subchapters keeps its sections in one detail list


def chapter_to_text(raw: bytes) -> str:
    """A full-chapter page as lines: the title and chapter lines, then for each subchapter its heading and each section
    (heading line, then one line per paragraph, the history note staying on the last paragraph). The site's menus, its
    banner and its footer are outside those blocks and are not read."""
    root = html_reader.parse(raw)
    head = [html_reader.render(n)[0] for n in (
        html_reader.find(root, lambda n: n.tag == "h2" and "statute-title" in n.classes),
        html_reader.find(root, lambda n: n.tag == "h3" and "statute-chapter" in n.classes)) if n is not None]
    lists = html_reader.find_all(root, lambda n: n.tag == "ul" and n.classes & _SECTION_LISTS)
    if len(head) != 2 or not lists:
        raise ValueError("the page is not a Vermont Statutes Online full chapter (no title, chapter or section list)")
    lines = list(head)
    for ul in lists:
        for li in ul.children:
            if isinstance(li, html_reader.Node) and li.tag == "li":
                lines += html_reader.render(li)
    return "\n".join(lines) + "\n"


def rule_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The printed text of `pdftotext -layout` from the first `section_start` to the first `section_end_before` after it
    (a marker that ends in a newline is a whole printed line), with form feeds, trailing space and runs of blank lines
    treated as the shared PDF reader treats them. A rule is a part of a larger file (the Licensing Rules, Series 2000):
    the page furniture the cut crosses stays, as in the whole files."""
    text = "\n".join(perkins_pdf.layout_pages(raw))
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    start, stop = perkins_pdf.cut_between(text, slice_["section_start"], slice_["section_end_before"])
    return text[start:stop].strip("\n").rstrip() + "\n"


END_OF_FILE = "(end of file)"      # a plan's `section_end_before` that means: the rest of the file

# The Plan Guide's prompt wording is left out of a plan's text (spec, Perkins plans 2). Vermont's plan is in its own outline, not
# the Guide's blocks, but where it retypes a Guide prompt as a "Criteria N" line (Required Narrative D [3], section 113(b)(3)) that
# line is the Guide's. Keyed by the entry's `section_start`; each prompt is the run of whole printed lines (as `pdftotext -layout`
# prints them) that is removed, and a prompt the file does not print is an error.
_PROMPTS = {
    "VERMONT STATE PLAN (2020-2024)": (
        ("Criteria 1: Describe the process for public comment under section 113(b)(3)(B) of Perkins V",
         "as part of the development of the State determined levels of performance 53:"),
        ("Criteria 2: [Provide] an explanation for the State determined levels of performance:",),
        ("Criteria 3: Describe how the State determined levels of performance set by the eligible agency",
         "align with the levels, goals, and objectives [of] other Federal and State laws."),
    ),
    "LEADERSHIP | SUPPORT | OVERSIGHT": (
        ("Criteria 1: Describe the process for public comment under section",
         "113(b)(3)(8) of Perkins V as part of the development of the State determined",
         "levels of performance."),
        ("Criteria 2: Provide an explanation for the state determined levels of",
         "performance (SDPLs) in keeping with the requirements of section",
         "113(b)(3)(A)(i)(III) of Perkins V:"),
    ),
}


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """A plan's PDF as the shared PDF reader writes it, from the line that opens on `section_start` (the whole file, as
    `section_end_before` is END_OF_FILE), with the prompt lines this module lists for that start removed."""
    prompts = _PROMPTS.get(slice_["section_start"])
    if prompts is None or slice_["section_end_before"] != END_OF_FILE:
        raise ValueError(f"no prompt list for a plan read from {slice_['section_start']!r} to {slice_['section_end_before']!r}: "
                         "the Guide's prompts would stay in the document unseen")
    text = pdf_to_text(raw)
    start, _ = perkins_pdf.cut_between(text, slice_["section_start"], END_OF_FILE, END_OF_FILE)
    lines = text[text.rfind("\n", 0, start) + 1:].split("\n")
    keys = [perkins_pdf.key(line) for line in lines]
    for prompt in prompts:
        want = [perkins_pdf.key(line) for line in prompt]
        at = next((i for i in range(len(keys) - len(want) + 1) if keys[i:i + len(want)] == want), None)
        if at is None:
            raise ValueError(f"the prompt {prompt[0]!r} is not printed in the PDF: the layout changed, and the Guide's wording "
                             "would stay in the document")
        del lines[at:at + len(want)], keys[at:at + len(want)]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip("\n") + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute" and host == _LEGISLATURE:
        return chapter_to_text(raw)
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    if fmt == "pdf" and doc_type == "rule" and slice_:
        return rule_pdf_to_text(raw, slice_)
    return None


def check_identity(src, text, what_is):
    """A statute chapter is the cited one when the chapter line the page prints under the title line (`Chapter 037: Career
    Technical Education`) is the seed entry's `identity_text`: a body that only mentions another chapter is not it."""
    if src["doc_type"] == "rule" and src.get("slice"):
        return _check_cut(src, text, what_is)
    if src["doc_type"] != "statute":
        return False
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a statute entry needs identity_text (the chapter line the page prints)")
    lines = text.splitlines()
    chapter_line = lines[1] if len(lines) > 1 else ""
    if _squash(chapter_line) != _squash(src["identity_text"]):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: its chapter line is {chapter_line[:80]!r}, "
                         f"not {src['identity_text']!r}")
    return True


_OPENING_LINES = 4      # a rule's heading may wrap over a few printed lines


def _check_cut(src, text, what_is):
    """A rule cut out of a larger file is the cited one when the cut opens on the heading the entry names in `identity_text`
    (the heading may wrap over printed lines): the heading's words printed later in the body are not the rule."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a cut rule needs identity_text (the heading the cut opens on)")
    opening = _squash(" ".join([l for l in text.splitlines() if l.strip()][:_OPENING_LINES]))
    if not opening.startswith(_squash(src["identity_text"])):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the cut opens {opening[:80]!r}, not "
                         f"{src['identity_text']!r}")
    return True


def effective_date(text, doc_type):
    """None for every Vermont source. Series 2370 prints `Effective Date: [original effective date not provided]` above its
    amendment dates, and the shared label reader would take the first amendment as the effective date; the plans, guides and
    lists print an issue date, not an effective one (that is `source_version`). The Licensing Rules print their effective date
    ('LICENSING RULES Effective date: September 25, 2024') once, on the first page of the 223-page file, which no cut of one
    rule contains, and a hook sees only the cut's text: the entries' currency_note says so instead."""
    return None


_DATE = rf"(?:{_MONTHS}) (?:\d{{1,2}}, )?\d{{4}}"
_VERSION = re.compile(
    rf"^\s*(Issued Date: {_DATE}; Revised Date: {_DATE})\s*$"          # the resource sheet's header line
    rf"|^\s*(Issue Date: (?:{_MONTHS}|Mar\.) \d{{1,2}}, \d{{4}})\s*$"   # a guide's or a notice's header block
    rf"|^\s*\((Adopted {_DATE})\)\s*$"                                 # the plan's footer
    rf"|^\s*\(((?:Issued|Updated): {_DATE})\)\s*$"                     # a proficiency summary's footer
    rf"|^\s*\(({_DATE})\)\s*$"                                         # the older summaries' footer: (July 2022)
    r"|^DATE:[ \t]+(\S.*?)[ \t]*$",                                       # a memo's heading block: DATE:  October 21, 2022
    flags=re.M)


def source_version(text, doc_type, fmt):
    """The date the source prints about itself, as printed: the first of the header lines and footers above."""
    if m := _VERSION.search(text):
        return next(g for g in m.groups() if g)
    return None


def notes(src, fmt, text):
    if src["doc_type"] == "statute" and fmt == "html":
        return ("Text taken from the Legislature's full-chapter page (Vermont Statutes Online): the title line, the chapter line, "
                "each subchapter heading and each section, one line per paragraph, the history note staying on the last paragraph "
                "of its section. The site's menus, its banner (which says the page is an unofficial copy of the Vermont Statutes "
                "Annotated provided as a convenience and that it includes the actions of the latest session), the breadcrumb and "
                "the footer are not read.")
    return None


def extra_notes(src, fmt, text, eff, version):
    out = ""
    if (sl := src.get("slice")) and sl["section_end_before"] == END_OF_FILE:
        out += (" The whole file is held, read as the shared PDF reader reads a whole file, except that the lines in which the plan "
                "retypes the federal Plan Guide's prompts for the state determined levels of performance (the 'Criteria' lines "
                "of that section, with the bracketed edits the plan makes to them) are removed: the Guide's prompt wording is "
                "left out of a plan's text (spec, Perkins plans 2). The plan's headings and its own answers beside them stay.")
    elif sl:
        mark = lambda m: " ".join(m.split())
        out += (f" This document is a cut of the PDF: the text from the first printed '{mark(sl['section_start'])}' to the "
                f"text before the first printed '{mark(sl['section_end_before'])}' after it. The page headers and footers the "
                "cut crosses stay, as in the whole file.")
    if src.get("currency_note"):
        out += " " + src["currency_note"].strip()
    return out
