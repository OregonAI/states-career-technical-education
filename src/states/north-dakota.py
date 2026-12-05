"""North Dakota: the Perkins V state plan's blocks cut from the State Board's one PDF (a Perkins portal export),
and section slices of the Legislature's Century Code chapter PDFs. Whole PDFs are the shared reader's
(`ingest_common`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from src import perkins_pdf
from src.ingest_common import _MONTHS, MIN_PDF_WORDS, _squash, pdf_to_text
from src.states import UNHANDLED

# ---- the Perkins V state plan: one PDF cut at the portal export's own section headings ---------------------------

# The portal export prints the federal Plan Guide's prompts in bold Arial, 17 point, black (the state's answers are in
# italic or regular type, its headings in 22-point bold). The narrative sections are pages 4 to 35 of the file; pages 2 and
# 3 (the cover page's form labels) set their labels in the same bold face and are the portal's form, not the Guide's prompts.
# The Department's responses to the 2019 and 2024 public comments (pages 8 to 12 and 35) are also set in that bold face,
# after a `Response` label, until the next regular-type line or the next numbered prompt: they are the state's words.
_NARRATIVE_PAGES = range(4, 36)
_MARKER_ONLY = re.compile(r"^\s*(?:\d+|[a-z]|[ivx]+)\.\s*$")
_NUMBERED = re.compile(r"^\s*\d+\.\s")
_ITEM_TITLES = ("1. State’s Vision for Education and Workforce Development",
                "2. Implementing Career and Technical Education Programs and Programs of Study",
                "3. Meeting the Needs of Special Populations", "4. Preparing Teachers and Faculty")


def _prompt_lines(raw: bytes) -> list[tuple[int, list[str]]]:
    xml = perkins_pdf.pdftohtml_xml(raw)
    guide = {i for i, f in perkins_pdf.fontspecs(xml).items() if f["family"] == "ArialBold" and f["color"] == "#000000"}
    guide = {i for i in guide if re.search(rf'<fontspec id="{i}" size="17"', xml)}
    out = []
    for number, els in perkins_pdf.by_page(perkins_pdf.elements(xml)).items():
        if number not in _NARRATIVE_PAGES:
            continue
        in_response, state_words = False, set()
        for e in els:
            if not e.text.strip():
                continue
            if e.font in guide and e.text.strip() == "Response":
                in_response = True
            elif in_response and (e.font not in guide or _NUMBERED.match(e.text)):
                in_response = False
            if in_response:
                state_words.add(id(e))
        flagged = lambda e: e.font in guide and bool(e.text.strip()) and id(e) not in state_words and not _MARKER_ONLY.match(e.text)
        keys = [perkins_pdf.key(line) for line in perkins_pdf.flagged_lines(els, flagged)
                if _squash(line) not in map(_squash, _ITEM_TITLES) and perkins_pdf.key(line)]
        if keys:
            out.append((number, keys))
    return out


# Page 36 of the file has no text and no picture (a rendering of it is white throughout, checked 2026-12-04): it is the one
# page without a text layer this reader knows. A page without text that is not listed is a scan or a figure needing a look.
_PLAN_BLANK_PAGES = (36,)
_PLAN_IDENTITY = "PERKINS V STATE PLAN FOR YEAR 1"


def _plan_layout(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, after the checks that the file is the plan and that every page
    without a text layer is a page this reader knows is blank."""
    pages = perkins_pdf.layout_pages(raw)
    empty = [n for n, page in enumerate(pages, 1) if not page.split()]
    if unknown := [n for n in empty if n not in _PLAN_BLANK_PAGES]:
        raise ValueError(f"PDF page(s) {', '.join(map(str, unknown))} have no text layer (a scan or a figure the North "
                         f"Dakota reader does not know): needs OCR or a look, not a silent gap")
    if listed := [n for n in _PLAN_BLANK_PAGES if n <= len(pages) and n not in empty]:
        raise ValueError(f"the North Dakota reader lists page(s) {', '.join(map(str, listed))} as blank but the PDF has "
                         f"text there")
    if len(" ".join(pages).split()) < MIN_PDF_WORDS:
        raise ValueError("PDF has no text layer (a scan): needs OCR, make the entry a stub")
    if _squash(_PLAN_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the North Dakota Perkins V plan: {_PLAN_IDENTITY!r} is not printed in it")
    return pages


def _lines(raw: bytes) -> list[str]:
    pages = perkins_pdf.remove_prompt_lines(_plan_layout(raw), _prompt_lines(raw))
    return [line.rstrip() for line in "\n".join(pages).split("\n")]


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    lines = _lines(raw)
    start, stop = perkins_pdf.cut_lines(lines, slice_)
    return "\n".join(lines[start:stop]).strip("\n") + "\n"


# ---- the Century Code: section slices of the Legislature's chapter PDFs -----------------------------------------------

END_OF_FILE = "[end of file]"      # a `section_end_before` that means the cut runs to the last line of the file


def statute_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The chapter PDF as the shared PDF reader prints it (`ingest_common.pdf_to_text`, with its refusals of a page without a
    text layer and of a PDF with too few words), from the first printed `section_start` to the first printed
    `section_end_before` after it."""
    text = pdf_to_text(raw)
    start, stop = perkins_pdf.cut_between(text, slice_["section_start"], slice_["section_end_before"], END_OF_FILE)
    return text[start:stop].strip() + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    if fmt == "pdf" and doc_type == "statute" and slice_:
        return statute_pdf_to_text(raw, slice_)
    return None


# ---- identity -----------------------------------------------------------------------------------------------

_NUM = r"\d+(?:\.\d+)?-\d+(?:\.\d+)?-\d+(?:\.\d+)?"            # 15-20.1-02, 15.1-14-23, 15-10-57, 12-46-25
_CHAPTER = re.compile(r"N\.D\.C\.C\. ch\. (\d+(?:\.\d+)?-\d+(?:\.\d+)?)")
_SECTION = re.compile(rf"N\.D\.C\.C\. \u00a7 ({_NUM})")
_RANGE = re.compile(rf"N\.D\.C\.C\. \u00a7\u00a7 ({_NUM}) to ({_NUM})")
_HEADING = re.compile(rf"^\s*({_NUM})\.\s")
_CHAPTER_HEADING = re.compile(r"^\s*CHAPTER (\d+(?:\.\d+)?-\d+(?:\.\d+)?)\s*$")


def _check_statute(src, text, what_is):
    """The Legislature's chapter PDF opens on `CHAPTER 15-20.1` and prints each section as a line `15-20.1-02. Title.` (a
    long title wraps, so a heading may end its line on a hyphen). A whole chapter prints that heading first and only sections
    of that chapter; a range opens on its first section and its last heading is its last; one section is a one-heading cut."""
    cite = src["citation"]
    lines = text.splitlines()
    heads = [m.group(1) for line in lines if (m := _HEADING.match(line))]
    first = next((line for line in lines if line.strip()), "")
    bad = ValueError(f"{src['id']}: {what_is} is not {cite}: it opens {first.strip()[:50]!r} and prints sections "
                     f"{heads[:1]}..{heads[-1:]} ({len(heads)} headings)")
    if m := _CHAPTER.fullmatch(cite):
        opens = _CHAPTER_HEADING.match(first)
        ok = bool(opens) and opens.group(1) == m.group(1) and bool(heads) and all(h.startswith(m.group(1) + "-") for h in heads)
    elif m := _RANGE.fullmatch(cite):
        ok = bool(heads) and heads[0] == m.group(1) and heads[-1] == m.group(2)
    elif m := _SECTION.fullmatch(cite):
        ok = heads == [m.group(1)]
    else:
        raise AssertionError(cite)           # unreachable: check_identity routes only these forms
    if not ok:
        raise bad
    return False                              # the shared check then needs the title or identity_text in the text


def check_identity(src, text, what_is):
    cite = src["citation"]
    if src["doc_type"] == "statute" and any(r.fullmatch(cite) for r in (_CHAPTER, _SECTION, _RANGE)):
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        # The cut is a block of a file whose identity `_plan_layout` already checked; the block must print its own title as a
        # line of its own (the review form on page 1 prints "Cover Page:" and the others with a colon and a name).
        if _squash(src["title"]) not in [_squash(line) for line in text.splitlines()]:
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['title']!r} "
                             f"is not a line of the block cut from it")
        return True
    return False


# ---- dates --------------------------------------------------------------------------------------------------

# The review form on the file's first page prints the plan year on a line of its own, `FY 2026 (July 1, 2026 – September 30,
# 2027)`, under `PERKINS V STATE PLAN FOR YEAR 1`; no other block prints it.
_PLAN_VERSION = re.compile(r"^\s*(FY \d{4} \([^)\n]*\))\s*$", flags=re.M)
# A Board policy prints `Approved Date: February 24, 2025` (the licensing policy `Approved Date: 4/28/2025 (Updated: 8/1/2025)`)
# on a line of its own, and may print `Effective Date: July 1, 2026` or, on the 2018 equipment policy, `Effective October 15, 2018`.
_APPROVED = re.compile(r"^\s*(Approved Date:\s*\S.*?)\s*$", flags=re.M)
_EFFECTIVE = re.compile(rf"^\s*Effective(?: Date)?:?\s+({_MONTHS}) (\d{{1,2}}), (\d{{4}})\s*$", flags=re.M | re.I)


# A procedure prints its revision on a line of its own (`Revised 11/5/2020`, `(Revised June 2026)`, `February 15, 2006/Revised June
# 23, 2026`) or in the footer every page carries (`North Dakota Department of Career and Technical Education  [www.cte.nd.gov]
# 5/22/2020  Page 1`, or `August 2025`); a footer date counts only when every footer prints the same one.
_NUMERIC_DATE = r"\d{1,2}/\d{1,2}/\d{4}"
_REVISED_LINE = re.compile(rf"^\s*\(?(Revised (?:{_NUMERIC_DATE}|(?:{_MONTHS})(?: \d{{1,2}},)? \d{{4}}))\)?\s*$", flags=re.M)
_REVISED_SPAN = re.compile(rf"^\s*((?:{_MONTHS}) \d{{1,2}}, \d{{4}}/Revised (?:{_MONTHS}) \d{{1,2}}, \d{{4}})\s*$", flags=re.M)
_FOOTER = re.compile(rf"^\s*North Dakota Department of Career and Technical Education\s+(?:www\.cte\.nd\.gov\s+)?"
                     rf"({_NUMERIC_DATE}|(?:{_MONTHS}) \d{{4}})\s+Page \d+\s*$", flags=re.M)


def effective_date(text, doc_type):
    if doc_type == "policy":
        if m := _EFFECTIVE.search(text):
            month = [x.lower() for x in _MONTHS.split("|")].index(m.group(1).lower()) + 1
            return f"{int(m.group(3)):04d}-{month:02d}-{int(m.group(2)):02d}"
        return None
    return UNHANDLED


def source_version(text, doc_type, fmt):
    if doc_type == "perkins_plan" and (m := _PLAN_VERSION.search(text)):
        return " ".join(m.group(1).split())
    if doc_type == "policy" and (m := _APPROVED.search(text)):
        return " ".join(m.group(1).split())
    if doc_type == "procedure":
        if m := (_REVISED_SPAN.search(text) or _REVISED_LINE.search(text)):
            return " ".join(m.group(1).split())
        footers = set(_FOOTER.findall(text))
        return footers.pop() if len(footers) == 1 else ""
    return None


# ---- notes --------------------------------------------------------------------------------------------------

def _mark(marker: str) -> str:
    return " ".join(marker.split())


def extra_notes(src, fmt, text, eff, version):
    sl = src.get("slice")
    cut = ""
    if sl:
        end = ("the end of the file" if sl["section_end_before"] == END_OF_FILE
               else f"the line before the first printed '{_mark(sl['section_end_before'])}'")
        cut = f" This document is {src['title']}, the lines from the first printed '{_mark(sl['section_start'])}' to {end}."
    if src["doc_type"] == "perkins_plan":
        return (cut + " The State Board posts its plan as one 43-page PDF, a Perkins portal export. The federal Plan Guide's "
                "prompt wording, which the export sets in bold type above each answer on pages 4 to 35, is left out line by "
                "line (docs/spec.md, Perkins plans 2); the portal's own form labels on the cover page, the section headings, "
                "the four numbered item titles of the Program Administration section and the Department's responses to public "
                "comments (set in the same bold type, after a 'Response' label) stay."
                + (" Page 36 of the file, which lies in this section, has no text." if "Accountability" in src["title"] else "")
                + " Check boxes and radio buttons the portal draws are not text and do not survive.")
    if src["doc_type"] == "statute":
        return (cut + " The Legislature's chapter PDF prints a page footer (`Page No. N`) after each page; it is kept as "
                "extracted, as it falls inside the text of a section that runs over a page.")
    return cut
