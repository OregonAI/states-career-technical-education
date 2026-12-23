"""Nevada: the Legislature's chapter pages of the Nevada Revised Statutes and the Nevada Administrative Code cut to a
section range, and the Perkins V state plan cut from the Department of Education's one PDF at the Plan Guide's blocks.
PDFs (whole) are the shared reader's (`ingest_common`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from corpus_toolkit import html_reader as hr
from src import perkins_pdf
from src.ingest_common import _squash
from src.states import UNHANDLED

# ---- the Legislature's chapter pages: NRS and NAC ---------------------------------------------------

# The chapter pages print a table of contents before the body: NRS rows are `COLeadline` paragraphs under `COHead2` and
# `COHead4` headings, NAC rows are `MsoToc1` to `MsoToc3`. The rows repeat the number and leadline of each section, so a
# slice that began at "NRS 388.340" would begin in the contents. They are not read.
_END_OF_FILE = "(end of file)"       # as the end of a slice: the last section of the page, nothing follows it
_CONTENTS = {"COLeadline", "COHead2", "COHead4", "MsoToc1", "MsoToc2", "MsoToc3"}


def _is_contents(node) -> bool:
    return bool(node.classes & _CONTENTS)


def leg_html_to_text(raw: bytes, slice_: dict | None = None) -> str:
    """The page's body as lines, one per paragraph, the contents rows left out. With a slice: the page's first lines (the
    revision stamp and the chapter heading) and the lines from the first that begins with `section_start` up to the first
    later line that begins with `section_end_before` (`(end of file)`: to the last line)."""
    body = hr.find(hr.parse(raw), lambda n: n.tag == "body")
    if body is None:
        raise ValueError("the page has no body: not a Legislature chapter page")
    lines = hr.render(body, skip=_is_contents)
    if slice_:
        first = next((i for i, l in enumerate(lines) if l.startswith(slice_["section_start"])), None)
        if first is None:
            raise ValueError(f"section_start {slice_['section_start']!r} begins no line of the page")
        stop = (len(lines) if slice_["section_end_before"] == _END_OF_FILE else
                next((i for i in range(first + 1, len(lines)) if lines[i].startswith(slice_["section_end_before"])), None))
        if stop is None:
            raise ValueError(f"section_end_before {slice_['section_end_before']!r} begins no line after "
                             f"{slice_['section_start']!r}")
        head = [l for l in lines[:first] if l.startswith("[Rev.") or l.startswith("CHAPTER ")]
        lines = head + lines[first:stop]
    return "\n".join(lines) + "\n"


_HEADING = re.compile(r"^(NRS|NAC) (\d+[A-Z]?\.\d+[A-Z]?)(?:\s|$)")
_CITE = re.compile(r"(NRS|NAC) (\d+[A-Z]?\.\d+[A-Z]?)(?: - (\d+[A-Z]?\.\d+[A-Z]?))?")


def _check_sections(src, text, what_is):
    """A section is the text with that one `NRS n.n` (or `NAC n.n`) heading line; a range opens on its first section and
    its last heading is its last. The shared check then needs the title or `identity_text` in the text as well."""
    cite = src["citation"]
    found = [m.groups() for l in text.splitlines() if (m := _HEADING.match(l))]
    heads = [number for _, number in found]
    if not heads:
        raise ValueError(f"{src['id']}: {what_is} prints no section heading (`NRS n.n` or `NAC n.n`): the page layout "
                         f"changed or it is not a Legislature chapter page")
    kind, first, last = _CITE.fullmatch(cite).groups()
    if (heads[0] != first or heads[-1] != (last or first) or (last is None and len(heads) != 1)
            or any(k != kind for k, _ in found)):
        raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints sections {heads[0]}..{heads[-1]} "
                         f"({len(heads)} headings)")


# ---- the Perkins V state plan: one PDF cut at the Plan Guide's blocks ------------------------------------

# The Department's PDF prints the federal Plan Guide's prompts in section II (the narrative) in bold, in the same black as
# the state's answers, so a colour does not tell them apart as it does in Alaska's. A prompt is a run of bold lines: a line
# that opens on a list marker (`1.`, `a.`, `iv.`) or on one of the unnumbered Guide sentences below, and every line after it
# that is bold and directly under the one before (a blank line between paragraphs is more than `_PROMPT_GAP` points; a page
# number between two pages is not a line, and a page break continues a run only where the next page opens in the middle of
# a sentence, on a lowercase letter). The state's own bold lines are never the start of a run: its labels ("Nevada's CTE
# Vision:") are bold only up to the colon, and its dates, table headings and exhibit titles do not open on a list marker. The
# Guide's four numbered item titles of block B are headings, not prompts, and stay (as in Alaska's cut).
_PLAN_IDENTITY = "Nevada\u2019s State Plan"
_MARKER = re.compile(r"^(?:\d{1,2}|[a-z]|[ivx]{1,4})\.\s*\S")
_GUIDE_SENTENCES = ("Also indicate if this is a waiver request", "Include any other measure(s) of student success",
                    "Provide the eligible agency\u2019s measurement definition", "As part of the procedures for determining",
                    "As part of the written response")
_ITEM_TITLES = ("1. State\u2019s Vision for Education and Workforce Development",
                "2. Implementing Career and Technical Education Programs and Programs of Study",
                "3. Meeting the Needs of Special Populations", "4. Preparing Teachers and Faculty")
_PROMPT_GAP = 26
_NARRATIVE_FROM = perkins_pdf.key("II. NARRATIVE DESCRIPTIONS")
_NARRATIVE_TO = perkins_pdf.key("III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS")
_PAGE_NUMBER = re.compile(r"\d{1,3}")


def _is_bold(e) -> bool:
    return bool(re.fullmatch(r"\s*<b>.*</b>\s*", e.inner, flags=re.S))


def _visual_lines(page_elements):
    """(top, elements left to right) for each visual line of a page: elements within four points of the line's first."""
    lines = []
    for e in sorted((e for e in page_elements if e.text.strip()), key=lambda e: (e.top, e.left)):
        if lines and abs(e.top - lines[-1][0]) <= 4:
            lines[-1][1].append(e)
        else:
            lines.append([e.top, [e]])
    return [(top, sorted(els, key=lambda e: e.left)) for top, els in lines]


def _prompt_lines(raw: bytes) -> list[tuple[int, list[str]]]:
    """(page, keys) for every visual line of the Plan Guide's prompts in section II."""
    out, in_narrative, run, previous = [], False, False, None
    titles = [perkins_pdf.key(t) for t in _ITEM_TITLES]
    for number, els in perkins_pdf.by_page(perkins_pdf.elements(perkins_pdf.pdftohtml_xml(raw))).items():
        keys, previous = [], None
        for top, line in _visual_lines(els):
            text = " ".join("".join(e.text for e in line).split())
            if _PAGE_NUMBER.fullmatch(text):
                continue
            if perkins_pdf.key(text) == _NARRATIVE_FROM:
                in_narrative = True
            elif perkins_pdf.key(text) == _NARRATIVE_TO:
                in_narrative = False
            core = line[1:] if len(line) > 1 and not _is_bold(line[0]) and _MARKER.match(line[0].text.strip() + "x") else line
            bold = in_narrative and all(_is_bold(e) for e in core)
            if previous is None and not text[:1].islower():
                run = False                                      # a new page does not continue a run unless mid-sentence
            gap = 0 if previous is None else top - previous
            previous = top
            if not bold:
                run = False
            elif _MARKER.match(text) or text.startswith(_GUIDE_SENTENCES):
                run = True
            elif run and gap > _PROMPT_GAP:
                run = False
            if run and perkins_pdf.key(text) in titles:
                run = False                                      # a heading of the Guide that stays
            elif run:
                keys.append(perkins_pdf.key(text))
        if keys:
            out.append((number, keys))
    return out


def _plan_layout(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, with the prompt lines removed, after the checks that the file
    has a text layer throughout and is the plan."""
    pages = perkins_pdf.layout_pages(raw)
    if not pages or any(not page.split() for page in pages):
        raise ValueError("PDF has a page with no text layer (a scan or a picture): needs OCR or a look, make the entry a stub")
    if _squash(_PLAN_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the Nevada Perkins V plan: {_PLAN_IDENTITY!r} is not printed in it")
    return perkins_pdf.remove_prompt_lines(pages, _prompt_lines(raw))


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The lines of `pdftotext -layout`, prompts removed, from the first printed line `section_start` to the line before
    the first printed `section_end_before` after it (both whole lines, spacing and case ignored; `(end of file)` as the end
    runs to the last line)."""
    lines = [l.rstrip() for l in "\n".join(_plan_layout(raw)).split("\n")]
    a, b = perkins_pdf.cut_lines(lines, slice_, end_of_file="(end of file)")
    return "\n".join(lines[a:b]).strip("\n") + "\n"


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    if fmt == "html" and doc_type in ("statute", "rule"):
        return leg_html_to_text(raw, slice_)
    return None


def check_identity(src, text, what_is):
    if src["doc_type"] in ("statute", "rule") and _CITE.fullmatch(src["citation"]):
        _check_sections(src, text, what_is)
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        # The cut is a block of a file whose identity to_text already checked; the block must print its own title as a line
        # of its own (the cover's table of contents prints every block title, but with a page number after it).
        if _squash(src["title"]) not in [_squash(l) for l in text.splitlines()]:
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['title']!r} is not a line of the "
                             f"block cut from it")
        return True
    return False                              # the shared check then needs the title or identity_text in the text


_REVISION = re.compile(r"^\[(Rev\. [^\]]+)\]$")


def effective_date(text, doc_type):
    if doc_type in ("statute", "rule"):
        return None                           # the history line prints the `eff.` dates of amendments, not the section's
    return UNHANDLED


_PLAN_APPROVAL = re.compile(r"^\s*(Approved by the Nevada State Board of Education on [A-Z][a-z]+ \d{1,2}, \d{4})\s*$", flags=re.M)


def source_version(text, doc_type, fmt):
    """A Legislature chapter page's revision stamp on its first line, as printed; the plan's title page prints the State
    Board's approval date on a line of its own, and no other block does."""
    if doc_type == "perkins_plan" and (m := _PLAN_APPROVAL.search(text)):
        return m.group(1)
    if doc_type in ("statute", "rule") and (m := _REVISION.match(text.splitlines()[0] if text.strip() else "")):
        return m.group(1)
    return None


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        return (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
                f"'{mark(sl['section_start'])}' to the line before the first printed '{mark(sl['section_end_before'])}'. The "
                "federal Plan Guide's prompt wording, which the PDF sets in bold above each answer in section II (in the same "
                "black as the answers), is left out line by line (docs/spec.md, Perkins plans 2); the block headings, the four "
                "numbered item titles of block B and the state's own bold labels and dates stay.")
    return ""


def notes(src, fmt, text):
    if src["doc_type"] in ("statute", "rule"):
        return ("Text taken from the Nevada Legislature's chapter page, cut to the section range the seed entry names: the "
                "revision stamp and chapter heading the page prints first, then the lines from the first line that begins with "
                "the entry's section_start to the line before the first that begins with its section_end_before. One line per "
                "paragraph; markup and links removed, runs of white space collapsed. The page's table-of-contents rows are "
                "not read. The page declares Windows-1252 and is read as such. The revision stamp is the page's own (the page "
                "prints it in white on white); it is held as source_version. No effective date is read: a section's history "
                "line prints the dates of its amendments.")
    return None
