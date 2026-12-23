"""New Jersey: the Perkins V state plan cut from NJDOE's one PDF, and the identity checks and printed dates for it.
PDFs (whole) are the shared reader's (`ingest_common`), Word files the toolkit's (`corpus_toolkit.docx_to_text`).
Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from corpus_toolkit import html_reader
from src import perkins_pdf
from src.ingest_common import MIN_PDF_WORDS, _squash, pdf_to_text


# NJDOE's PDF sets the federal Plan Guide's prompts (the lettered and numbered questions, with their cited sections of
# Perkins V) in blue (#2e5395) Cambria, 17 points, from the "Narrative Descriptions" heading on. The state's own text uses
# blue too, and that stays: the headings (larger type), the Governor's quotation and the mission box in the front matter
# (before that heading) and the quotations set inside the narrative, which are indented to 165 or 171 points where a
# prompt starts at 154 or at 181 and further right.
_GUIDE_BLUE = "#2e5395"
_GUIDE_SIZE = "17"
_NARRATIVE = "Narrative Descriptions"
_QUOTE_INDENTS = (165, 171)


_key = perkins_pdf.key
END_OF_FILE = "<end of file>"


def _prompt_lines_from_xml(xml: str) -> list[tuple[int, list[str]]]:
    # perkins_pdf.fontspecs returns family and colour only, not size; the size is read here (shared gap, see the report).
    sizes = dict(re.findall(r'<fontspec id="(\d+)"[^>]*\bsize="(\d+)"', xml))
    blue = {i for i, f in perkins_pdf.fontspecs(xml).items() if f["color"] == _GUIDE_BLUE and sizes.get(i) == _GUIDE_SIZE}
    els = perkins_pdf.elements(xml)
    heading = next((i for i, e in enumerate(els) if e.text.strip() == _NARRATIVE), None)
    if heading is None:
        raise ValueError(f"the plan does not print {_NARRATIVE!r} as a heading: the PDF's layout changed")
    flagged = lambda e: e.font in blue and bool(e.text.strip()) and e.left not in _QUOTE_INDENTS
    out = []
    for number, page in perkins_pdf.by_page(els[heading:]).items():
        keys = [_key(line) for line in perkins_pdf.flagged_lines(page, flagged) if _key(line)]
        if keys:
            out.append((number, keys))
    return out


_PLAN_IDENTITY = "New Jersey State Department of Education Perkins V Plan"
_PLAN_VERSION = re.compile(r"\bUpdated (?:January|February|March|April|May|June|July|August|September|October|November|"
                           r"December) \d{4}\b")


def _plan_pages(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, with the prompt lines removed, after the checks that the file
    has a text layer and is the New Jersey plan (its title page prints the department and the plan's name)."""
    pages = perkins_pdf.layout_pages(raw)
    if len(" ".join(pages).split()) < MIN_PDF_WORDS:
        raise ValueError("PDF has no text layer (a scan): needs OCR, make the entry a stub")
    if _squash(_PLAN_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the New Jersey Perkins V plan: {_PLAN_IDENTITY!r} is not printed in it")
    return perkins_pdf.remove_prompt_lines(pages, _prompt_lines_from_xml(perkins_pdf.pdftohtml_xml(raw)))


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it
    (each one or more whole printed lines of `pdftotext -layout`), with form feeds, trailing space and runs of blank
    lines treated as the shared PDF reader treats them."""
    text = "\n".join(_plan_pages(raw))
    lines = [l.rstrip() for l in text.split("\n")]
    start, stop = perkins_pdf.cut_lines(lines, slice_, END_OF_FILE)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines[start:stop])).strip("\n") + "\n"


# ---- sections of N.J.A.C. 6A:9B: one chapter PDF cut at its section headings -------------------------------------

def rule_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """A section of the chapter PDF: the lines from the first printed `section_start` (the section's heading, and the
    first line of its text, because the table of contents prints every heading too) to the line before the first
    `section_end_before` after it, read as the shared PDF reader reads a whole PDF (page numbers and breaks kept)."""
    lines = pdf_to_text(raw).split("\n")
    start, stop = perkins_pdf.cut_lines(lines, slice_, END_OF_FILE)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines[start:stop])).strip("\n") + "\n"


# ---- NJDOE's web pages -------------------------------------------------------------------------------------------

def page_html_to_text(raw: bytes) -> str:
    """The page's content column (`div.col-xl-7` of `<main>`: the title and the body, one line per block, a table row
    on one line with its cells joined by ' | '), then the page's own `Page Last Updated` line when it prints one (a
    separate region after `<main>`). The department's menus, the side column of contacts and the footer are not read."""
    page = html_reader.decode(raw)
    root = html_reader.parse(raw)
    column = html_reader.find(root, lambda n: n.tag == "div" and "col-xl-7" in n.classes)
    if column is None:
        raise ValueError("NJDOE page has no content column: the page layout changed or it is not a content page")
    lines = html_reader.render(column)
    if updated := re.search(r"Page Last Updated:\s*(\d{1,2}/\d{1,2}/\d{4})", page):
        lines.append(f"Page Last Updated: {updated.group(1)}")
    return "\n".join(lines) + "\n"


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    if fmt == "pdf" and doc_type == "rule" and slice_:
        return rule_pdf_to_text(raw, slice_)
    if fmt == "html" and doc_type == "procedure":
        return page_html_to_text(raw)
    return None


_NJAC_SECTION = re.compile(r"N\.J\.A\.C\. (6A:\d+[A-Z]?-\d+\.\d+)")


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        return _check_plan_block(src, text, what_is)
    if src["doc_type"] == "rule" and src.get("slice") and (m := _NJAC_SECTION.fullmatch(src["citation"])):
        return _check_rule_section(src, text, what_is, m.group(1))
    if src.get("format") == "html":
        first = text.splitlines()[0] if text.strip() else ""
        if _squash(first) != _squash(src["title"]):          # the title in the body is not enough: the page opens on it
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: it opens {first[:60]!r}, not "
                             f"{src['title']!r}")
        return True
    return False


def _check_rule_section(src, text, what_is, number):
    """A section opens on its heading, `6A:9B-7.4 <title>` (the heading may wrap onto a second line): the number and the
    title the entry cites, so the right title under another number, or another section's text, is refused."""
    head = _squash(" ".join([l for l in text.splitlines() if l.strip()][:3]))
    if not head.startswith(_squash(f"{number} {src['title']}")):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the section does not open on "
                         f"'{number} {src['title']}'")
    return True


def _check_plan_block(src, text, what_is):
    """The cut opens on the line the entry cuts at and prints its own title as a line of its own (the front matter's
    table of contents prints every block title, but with a dot leader and a page number, so it is not a line of its
    own). An entry whose title is not a printed line (the front matter, the appendices) gives its `identity_text`."""
    lines = [_squash(l) for l in text.splitlines()]
    opens = _squash(src["slice"]["section_start"].split("\n")[0])
    if not lines or lines[0] != opens:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the block does not open on {opens!r}")
    if src.get("identity_text"):
        found, what = _squash(src["identity_text"]) in " ".join(lines), src["identity_text"]
    else:
        found, what = _squash(src["title"]) in lines, src["title"]
    if not found:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {what!r} is not printed in the block "
                         f"cut from it")
    return True


_PAGE_UPDATED = re.compile(r"^Page Last Updated: \d{1,2}/\d{1,2}/\d{4}$", flags=re.M)


def source_version(text, doc_type, fmt):
    """Every page of the plan prints `Updated April 2020` in its footer; an NJDOE web page may print `Page Last Updated`."""
    if doc_type == "perkins_plan" and (m := _PLAN_VERSION.search(text)):
        return m.group(0)
    if fmt == "html" and (m := _PAGE_UPDATED.search(text)):
        return m.group(0)
    return None


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " / ".join(" ".join(l.split()) for l in m.splitlines() if l.strip())
        stop = ("to the end of the file" if sl["section_end_before"] == END_OF_FILE
                else f"to the line before the first printed '{mark(sl['section_end_before'])}'")
        return (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
                f"'{mark(sl['section_start'])}' {stop}. The "
                "federal Plan Guide's prompt wording, which the PDF sets in blue 17-point type (the lettered and numbered "
                "questions with their cited sections of Perkins V), is left out line by line (docs/spec.md, Perkins plans 2); "
                "headings, the page footers and the state's own blue quotations stay.")
    return ""


def notes(src, fmt, text):
    if fmt == "html":
        return ("Text taken from the page's content column (its title and body, one line per paragraph, heading or list "
                "item; a table row is one line with its cells joined by ' | ', and a list inside a cell is joined on the "
                "row's line with ' - '), then the `Page Last Updated` line the page prints in a region of its own. The "
                "department's menus, the side column of contacts and the footer are not read. Link addresses are not "
                "part of the text.")
    return None
