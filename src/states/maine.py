"""Maine: the Legislature's Revised Statutes (section pages and chapter PDFs), the Department of Education rules
(Word files from the Secretary of State's rule index), and the Perkins V state plan cut from the Department of
Education's one PDF at its own blocks. Hooks are described in src/states/__init__.py. PDFs (whole) are the
shared reader's (`ingest_common`), Word files the toolkit's (`corpus_toolkit.docx_to_text`), HTML trees the
shared `html_reader`, plan cuts the shared `perkins_pdf`; this module holds what only Maine's sources need."""
from __future__ import annotations

import re

from corpus_toolkit import html_reader
from src import perkins_pdf
from src.ingest_common import _MONTHS, MIN_PDF_WORDS, _squash
from src.states import UNHANDLED

_LEGISLATURE = "www.mainelegislature.org"


# ---- the Legislature's section pages ---------------------------------------------------------------

def _section_lines(raw: bytes) -> list[str]:
    """The lines of one Revised Statutes section page: the heading (`§4725. Career and technical instruction`), one
    line per paragraph (a subsection's number and headnote open its line, as the page sets them), each paragraph
    followed by the bracketed history the page prints with it, and the section history. The page's menus, header and
    footer are outside the `MRSSection` block and are not read."""
    root = html_reader.parse(raw)
    section = html_reader.find(root, lambda n: n.tag == "div" and "MRSSection" in n.classes)
    if section is None:
        raise ValueError("the page is not a statute section (it has no MRSSection block)")
    return html_reader.render(section)


def section_to_text(raw: bytes, slice_: dict | None) -> str:
    """The whole section, or, with a slice, its heading line and the lines from the first that begins with
    `section_start` to the line before the first later one that begins with `section_end_before` (a subsection's
    number and headnote). A marker the page does not print is an error: the cut would be a guess. A slice leaves
    out the section history, which belongs to the whole section."""
    lines = _section_lines(raw)
    if not slice_:
        return "\n".join(lines) + "\n"
    start = next((i for i, l in enumerate(lines) if i and l.startswith(slice_["section_start"])), None)
    if start is None:
        raise ValueError(f"section_start {slice_['section_start']!r} begins no line of the section page")
    stop = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(slice_["section_end_before"])), None)
    if stop is None:
        raise ValueError(f"section_end_before {slice_['section_end_before']!r} begins no later line of the section page")
    return "\n".join([lines[0]] + lines[start:stop]) + "\n"


# ---- the Perkins V state plan: one PDF, cut at its own blocks -------------------------------------

# The 2024 update's PDF (122 pages) prints the federal Plan Guide's prompts in bold, in the Guide's colours: bold italics
# in #172b3b (block 1) and in #892d12 (block 2), bold in #274f73 (blocks 3 to 5). The seed entries cut the PDF at printed
# lines (`slice`); the prompt wording is left out of every cut (docs/spec.md, Perkins plans 2).
_PLAN_IDENTITY = "Maine State Plan (2024 Update)"
_PROMPT_ITALIC_COLOURS = {"#172b3b", "#892d12"}
_PROMPT_BOLD_COLOUR = "#274f73"
_ITEM_TITLES = ("2.a. State\u2019s Vision for Education and Workforce Development",
                "2.b. Implementing Career and Technical Education Programs and Programs of Study",
                "2.c. Meeting the Needs of Special Populations", "2.d. Preparing Teachers and Faculty")
# PDF pages (of the whole file, viewed 2026-12-04) that carry no text but a page number: the plan outline's contents
# (pages 3 to 8), the Governor's letter (18), and the tables and survey screenshots of appendices B, C, D and E (D is not seeded).
# They are pictures; the corpus has no OCR, so they add no text. Any other page without text is refused.
_PICTURE_PAGES = frozenset({3, 4, 5, 6, 7, 8, 18, 93, 94, 96, 97, 100, 104, 105, 106, 108, 109, 110, 111})
_MIN_PAGE_WORDS = 3


def _is_colour(found: str, wanted: str, tolerance: int = 2) -> bool:
    """A colour is one of the Guide's when each channel is within `tolerance` of it: the fixture's pages were rewritten by
    Ghostscript, which moves a channel by one (#274f73 to #274f72); the original and the rewrite read the same."""
    try:
        a = [int(found[i:i + 2], 16) for i in (1, 3, 5)]
        b = [int(wanted[i:i + 2], 16) for i in (1, 3, 5)]
    except ValueError:
        return False
    return all(abs(x - y) <= tolerance for x, y in zip(a, b))


def _prompt_lines(raw: bytes) -> list[tuple[int, list[str]]]:
    """(page, keys) for every visual line of the Plan Guide's prompts: a line with an element that is bold and in one of
    the Guide's colours (italic as well, for the first two), the line made of those elements only. The four item titles
    of block 2 are the Guide's headings, not its prompts, and stay."""
    xml = perkins_pdf.pdftohtml_xml(raw)
    colour = {i: f["color"] for i, f in perkins_pdf.fontspecs(xml).items()}

    def flagged(e):
        if not e.text.strip() or "<b>" not in e.inner:
            return False
        c = colour.get(e.font, "")
        return _is_colour(c, _PROMPT_BOLD_COLOUR) or ("<i>" in e.inner and any(_is_colour(c, w) for w in _PROMPT_ITALIC_COLOURS))

    titles = {_squash(t) for t in _ITEM_TITLES}
    out = []
    for number, els in perkins_pdf.by_page(perkins_pdf.elements(xml)).items():
        keys = [perkins_pdf.key(line) for line in perkins_pdf.flagged_lines(els, flagged, tolerance=7, only_flagged=True)
                if _squash(line) not in titles and perkins_pdf.key(line)]
        if keys:
            out.append((number, keys))
    return out


def _plan_layout(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, with the prompt lines removed, after the checks that the file is
    the Maine plan and that every page with no text is a page known to be a picture."""
    pages = perkins_pdf.layout_pages(raw)
    bare = [n for n, page in enumerate(pages, 1) if len(page.split()) < _MIN_PAGE_WORDS]
    if unknown := [n for n in bare if n not in _PICTURE_PAGES]:
        raise ValueError(f"PDF page(s) {', '.join(map(str, unknown))} have no text layer (a scan or a figure the Maine "
                         f"reader does not know): needs OCR or a look, not a silent gap")
    if stale := [n for n in sorted(_PICTURE_PAGES) if n <= len(pages) and n not in bare]:
        raise ValueError(f"PDF page(s) {', '.join(map(str, stale))} are listed as pictures but now print text: the plan was "
                         f"re-posted or the list is wrong; a page of text must not be dropped silently")
    if len(" ".join(pages).split()) < MIN_PDF_WORDS:
        raise ValueError("PDF has no text layer (a scan): needs OCR, make the entry a stub")
    if _squash(_PLAN_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the Maine Perkins V state plan: {_PLAN_IDENTITY!r} is not printed in it")
    return perkins_pdf.remove_prompt_lines(pages, _prompt_lines(raw))


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it (printed
    lines of `pdftotext -layout`), with form feeds, trailing space and runs of blank lines treated as the shared PDF reader
    treats them."""
    text = "\n".join(_plan_layout(raw))
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    start, stop = perkins_pdf.cut_between(text, slice_["section_start"], slice_["section_end_before"])
    return text[start:stop].strip("\n") + "\n"


# ---- hooks (see src/states/__init__.py) ------------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute" and host == _LEGISLATURE:
        return section_to_text(raw, slice_)
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    return None


def check_identity(src, text, what_is):
    """A statute (a section page or a chapter PDF) is the cited one when its first line is the heading the seed entry
    names in `identity_text` (`§4725. Career and technical instruction`, `MRS Title 20-A, Chapter 313. ...`): a body
    that only mentions the heading, or a section number that begins with the same digits, is not it."""
    if src["doc_type"] == "rule":
        return _check_rule(src, text, what_is)
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        return _check_block(src, text, what_is)
    if src["doc_type"] != "statute":
        return False
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a statute entry needs identity_text (the heading its page or PDF prints first)")
    first = next((l for l in text.splitlines() if l.strip()), "")
    if _squash(first) != _squash(src["identity_text"]):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: it opens {first[:80]!r}, not "
                         f"{src['identity_text']!r}")
    return True


_HEAD_LINES = 3      # a rule's agency line, its chapter line, and the blank-separated summary start


def _check_rule(src, text, what_is):
    """A Department of Education rule file is the cited chapter when one of its first lines is the chapter line the seed
    entry names (`Chapter 231: VOCATIONAL PROGRAM APPROVAL PROCEDURE`): another chapter's number, or a title mentioned
    later in a body, is not it."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a rule entry needs identity_text (the chapter line the file prints)")
    head = [_squash(l) for l in [l for l in text.splitlines() if l.strip()][:_HEAD_LINES]]
    if _squash(src["identity_text"]) not in head:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['identity_text']!r} is not one of "
                         f"its first {_HEAD_LINES} lines")
    return True


_PERMANENT = re.compile(rf"^EFFECTIVE DATE OF PERMANENT RULE:\s*({_MONTHS}) (\d{{1,2}}), (\d{{4}})\s*$", flags=re.M)


def effective_date(text, doc_type):
    """A rule file prints `EFFECTIVE DATE OF PERMANENT RULE: August 30, 1979` where it prints one. Its other dates (the
    emergency filing, the electronic conversion, the accessibility check) are not the rule's effective date."""
    if doc_type != "rule":
        return UNHANDLED
    if not (m := _PERMANENT.search(text)):
        return None
    mon = _MONTHS.split("|").index(m.group(1)) + 1
    return f"{m.group(3)}-{mon:02d}-{int(m.group(2)):02d}"


def notes(src, fmt, text):
    if src["doc_type"] == "statute" and fmt == "html":
        return ("Text taken from the Legislature's section page: the `MRSSection` block only (the page's menus, "
                "navigation and footer are not read), one line per paragraph with its subsection number and headnote "
                "or paragraph letter as the page sets them, each followed by the bracketed history the page prints "
                "with it, then the section history. Markup and runs of white space are collapsed to single spaces.")
    return None


# What the plan's PDF prints as pictures, by seed id, from the pages viewed on 2026-12-04 (page numbers of the whole file).
_PICTURES = {
    "me-perkins-plan-cover": "PDF pages 1 (the State Board's seal), 3 to 8 (the plan outline's contents, a picture of the Plan "
                             "Guide's items), 17 and 18 (the Governor's letter of March 11, 2020, a picture)",
    "me-perkins-plan-b": "PDF pages 42 and 57 (diagrams)",
    "me-perkins-plan-sdpl": "PDF pages 87 (the 2020 postsecondary performance levels), 88, 89 and 90 (the 2024 update's "
                            "performance levels and the 2025 adjustments, screenshots of the Perkins web portal's forms)",
}


def _plan_notes(src):
    sl = src["slice"]
    mark = lambda m: " ".join(m.split())
    pictures = _PICTURES.get(src["id"])
    return (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
            f"'{mark(sl['section_start'])}' to the line before the first printed '{mark(sl['section_end_before'])}'. The "
            "federal Plan Guide's prompt wording, which the PDF sets in bold in the Guide's colours above each answer, is left "
            "out line by line (docs/spec.md, Perkins plans 2); the block headings and the four item titles of block 2 stay. "
            + (f"Parts of this block are pictures with no text layer, which the corpus cannot read (it has no OCR) and which add "
               f"no text here: {pictures}." if pictures else "This block has no pictures that carry text."))


# The Legislature's 18 held section pages only link the State's republication disclaimer; the two held chapter PDFs of the
# same Title print it. Owner ruling 2026-12-15: statutes are held and the state's notice is printed on the document, so
# each section page's note quotes it as the chapter PDFs print it and says so.
_DISCLAIMER = ("All copyrights and other rights to statutory text are reserved by the State of Maine. The text included in this "
               "publication reflects changes made through the Second Regular Session of the 132nd Maine Legislature and is current "
               "through October 1, 2026. The text is subject to change without notice. It is a version that has not been officially "
               "certified by the Secretary of State. Refer to the Maine Revised Statutes Annotated and supplements for certified text.")
_DISCLAIMER_NOTE = (f" The State of Maine requires this disclaimer on republished statutes: '{_DISCLAIMER}' This section page links it "
                    "('Maine Law & Disclaimer') and does not print it; it is quoted as the Legislature's PDFs of chapters 229 and 313 "
                    "of the same Title print it (documents me-ms-20a-ch229 and me-ms-20a-ch313).")


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        return _plan_notes(src)
    if src["doc_type"] == "statute" and fmt == "html":
        cut = ""
        if sl := src.get("slice"):
            cut = (f" This document is one part of the section: its heading, then the lines from the first line that begins "
                   f"'{sl['section_start']}' to the line before the first later line that begins '{sl['section_end_before']}'. "
                   "The rest of the section and its section history are not part of it (the section is general law; "
                   "docs/spec.md, Scope: general education law is cut to its CTE-specific provisions).")
        return cut + _DISCLAIMER_NOTE
    return ""


def _check_block(src, text, what_is):
    """A plan block is the cited one when its first line is the heading the seed entry names in `identity_text`; the file
    itself was checked to be the Maine plan when it was read."""
    first = next((l for l in text.splitlines() if l.strip()), "")
    if _squash(first) != _squash(src.get("identity_text") or src["title"]):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the block opens {first[:60]!r}, not "
                         f"{(src.get('identity_text') or src['title'])!r}")
    return True
