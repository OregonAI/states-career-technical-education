"""Colorado: CCCS's State Board policies and system procedures (cccs.edu), the CTE site's designated-school table
(cteincolorado.org), the Perkins V state plan's blocks cut from the state's one PDF, and the identity checks and printed
dates for them. PDFs (whole) are the shared reader's (`ingest_common`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from corpus_toolkit import html_reader as hr
from src import perkins_pdf
from src.ingest_common import MIN_PDF_WORDS, _squash
from src.states import UNHANDLED


# ---- CCCS policy and procedure pages -------------------------------------------------------

def _between(root, is_start, is_end) -> bool:
    """Cut `root` in place to what the page prints from the first node `is_start` (kept whole) up to the first node
    `is_end` (left out, with everything after it): what comes before the start and after the end is not text of the page.
    True when a start node was found."""
    state = {"started": False, "done": False}

    def walk(node):
        kept = []
        for c in node.children:
            if state["done"]:
                break
            if isinstance(c, str):
                if state["started"]:
                    kept.append(c)
            elif is_end(c):
                state["done"] = True
            elif is_start(c) and not state["started"]:
                state["started"] = True
                kept.append(c)
            else:
                was = state["started"]
                walk(c)
                if was or state["started"]:
                    kept.append(c)
        node.children = kept
    walk(root)
    return state["started"]


def policy_html_to_text(raw: bytes) -> str:
    """The text of a CCCS policy page, read by the shared HTML reader (`html_reader`), from its <h1> (inside <main>) to the
    block that holds the share links: one line per block, a list item as a bullet line (`\u2022 `, indented by its nesting depth).
    The print button and the share block are not text of the instrument."""
    main = hr.find(hr.parse(raw), lambda n: n.tag == "main")
    if main is None:
        raise ValueError("no <main> element: not a CCCS policy page (a challenge page or a different layout)")
    started = _between(main, lambda n: n.tag == "h1",
                       lambda n: n.tag == "div" and "wp-block-cccs-social-share" in n.classes)
    lines = hr.render(main, skip=lambda n: n.tag == "button", marker=hr.dot_bullets) if started else []
    if not lines:
        raise ValueError("the <main> element has no <h1> title and text")
    return "\n".join(lines) + "\n"


# ---- the CTE site's designated-school list --------------------------------------------------

def _link_target(a) -> str | None:
    return f" [{a.attrs['href']}]" if a.attrs.get("href") else None


def dcts_html_to_text(raw: bytes) -> str:
    """The page's <h1>, then the post-content block, read by the shared HTML reader: paragraphs, headings and list items one
    line each (a link's target follows its text in brackets), and the table one line per row with the cells joined by ' | '.
    Menus, the breadcrumb and the footer are outside the block and are not read."""
    tree = hr.parse(raw)
    heading = hr.find(tree, lambda n: n.tag == "h1" and n.attrs.get("id") == "awb-ptb-heading")
    body = hr.find(tree, lambda n: n.tag == "div" and n.attrs.get("class") == "post-content")
    if body is None or hr.find(body, lambda n: n.tag == "table") is None:
        raise ValueError("no table of designated schools on the page")
    lines = ([heading.text()] if heading is not None and heading.text() else []) + hr.render(
        body, marker=lambda lst, text: "", link=_link_target)
    return "\n".join(lines) + "\n"


# ---- the Perkins V state plan: one PDF cut at printed lines ---------------------------------

# CCCS's PDF prints the federal Plan Guide's prompts (the item text of the Guide, with its statutory citation) in bold
# italic above each of the state's answers in section II. They are left out line by line (docs/spec.md, Perkins plans 2).
# The four numbered item titles of block B are the Guide's headings and stay. The reader finds the prompt lines in the
# PDF's own font styling (`pdftohtml -xml`) and removes the same printed lines from `pdftotext -layout`; a prompt line it
# cannot find in the layout text is an error, so the Guide's wording never stays in a document by accident.
_PLAN_IDENTITY = "Colorado Perkins V State Plan"
_ITEM_TITLES = ("State\u2019s Vision for Education and Workforce Development.",
                "Implementing Career and Technical Education Programs and Programs of Study.",
                "Meeting the Needs of Special Populations.", "Preparing Teachers and Faculty.")
_FIRST_APPENDIX = "Appendix A - Colorado\u2019s Work-Based Learning Continuum"
END_OF_FILE = "[end of file]"          # a slice's section_end_before that runs the block to the last page


_key = perkins_pdf.key


def _prompt_keys(raw: bytes) -> list[tuple[int, list[str]]]:
    """(page, keys) for every visual line of the Plan Guide's prompts: a line with a bold-italic element, whose
    elements are all within a few points of its top. The four item titles are not prompts."""
    flagged = lambda e: "<i>" in e.inner and "<b>" in e.inner and bool(e.text.strip())
    out = []
    for number, els in perkins_pdf.by_page(perkins_pdf.elements(perkins_pdf.pdftohtml_xml(raw))).items():
        keys = [_key(line) for line in perkins_pdf.flagged_lines(els, flagged)
                if _squash(re.sub(r"^\d+\.\s*", "", line)) not in map(_squash, _ITEM_TITLES) and _key(line)]
        if keys:
            out.append((number, keys))
    return out


def _plan_pages(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, with the prompt lines removed, after the checks that the
    file is the plan and that no page lacks a text layer."""
    pages = perkins_pdf.layout_pages(raw)
    if empty := [n for n, page in enumerate(pages, 1) if not page.split()]:
        raise ValueError(f"PDF page(s) {', '.join(map(str, empty))} have no text layer (a scan or a figure): needs OCR "
                         f"or a look, not a silent gap")
    if len(" ".join(pages).split()) < MIN_PDF_WORDS:
        raise ValueError("PDF has no text layer (a scan): needs OCR, make the entry a stub")
    if _squash(_PLAN_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the Colorado Perkins V plan: {_PLAN_IDENTITY!r} is not printed in it")
    # The Guide's prompts are in the narrative (section II) only; bold italic in the glossary or an appendix is the
    # state's own text. The narrative begins at the page that prints "Narrative Descriptions" as a line of its own (the
    # table of contents prints it in capitals, with a page number) and ends where the first appendix begins.
    first = next((n for n, page in enumerate(pages, 1)
                  if _squash("Narrative Descriptions") in [_squash(l) for l in page.split("\n")]), None)
    app = next((n for n, page in enumerate(pages, 1)
                if _squash(_FIRST_APPENDIX) in [_squash(l) for l in page.split("\n")]), None)
    prompts = _prompt_keys(raw)
    if (app is None or first is None) and any(n for n, _ in prompts):
        raise ValueError(f"'Narrative Descriptions' or {_FIRST_APPENDIX!r} is not printed as a line of its own: the "
                         f"PDF's layout changed, and the narrative's bounds are not known")
    return perkins_pdf.remove_prompt_lines(
        pages, [(number, keys) for number, keys in prompts
                if not ((first is not None and number < first) or (app is not None and number >= app))])


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it
    (printed lines of `pdftotext -layout`, whole lines compared without regard to spacing, either may span several
    lines), blank edges removed. `section_end_before` of END_OF_FILE runs the block to the end of the file."""
    lines = [l.rstrip() for l in "\n".join(_plan_pages(raw)).split("\n")]
    start, stop = perkins_pdf.cut_lines(lines, slice_, END_OF_FILE)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines[start:stop])).strip("\n") + "\n"


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    if fmt == "html" and host == "cccs.edu" and doc_type in ("policy", "procedure"):
        return policy_html_to_text(raw)
    if fmt == "html" and host == "cteincolorado.org" and doc_type == "procedure":
        return dcts_html_to_text(raw)
    return None


_EFF = re.compile(r"\beff\. (\d{1,2})/(\d{1,2})/(\d{4})\b")


def effective_date(text, doc_type):
    """A rule's History lists `eff. MM/DD/YYYY` lines oldest first; the last one is when its current text took effect.
    Policies and procedures print an `EFFECTIVE:` label, which the shared reader takes."""
    if doc_type != "rule":
        return UNHANDLED
    dates = _EFF.findall(text)
    if not dates:
        return None
    month, day, year = (int(g) for g in dates[-1])
    return f"{year:04d}-{month:02d}-{day:02d}"


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        # The cut is a block of a file whose identity the reader checked; the block must print its own title as a line
        # of its own (the table of contents prints every title, but with a page number after it).
        if _squash(src["title"]) not in [_squash(l) for l in text.splitlines()]:
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['title']!r} "
                             f"is not a line of the block cut from it")
        return True
    if src["doc_type"] == "rule" and re.fullmatch(r"\d+ CCR \d+-\d+", src["citation"]):
        # the shared check then reads the title; the number must be printed whole (1504-2 is not 1504-20)
        if not re.search(r"(?<![\d-])" + re.escape(src["citation"]) + r"(?![\d-])", " ".join(text.split())):
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['citation']} is not printed in it")
    if src["doc_type"] in ("policy", "procedure") and re.fullmatch(r"(?:BP|SP) [\d-]+[a-z]?", src["citation"]):
        # the page prints its number on a line of its own; the shared check then reads the title
        if src["citation"] not in text.splitlines():
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['citation']} is not a line of "
                             f"its text")
    return False


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        end = ("the end of the file" if sl["section_end_before"] == END_OF_FILE
               else f"the line before the first printed '{mark(sl['section_end_before'])}'")
        return (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
                f"'{mark(sl['section_start'])}' to {end}. The federal Plan Guide's prompt wording, which the PDF sets in "
                "bold italic above each answer, is left out line by line (docs/spec.md, Perkins plans 2); the four "
                "numbered item titles of block B stay. Figures and pictures in the PDF have no text and add none here.")
    return ""


def notes(src, fmt, text):
    if fmt != "html":
        return None
    if "cccs.edu" in src["url"]:
        out = ("Text taken from the page's <main> element, from its title (the <h1>) to the block that holds the share "
               "links (the site's menus, breadcrumb, print button, footer and share links are not read), one line per "
               "paragraph or line break; a list item is a line that starts with a bullet character, indented two spaces "
               "for each level of nesting.")
        if any(re.match(r" +[^ \u2022]", line) for line in text.splitlines()):
            out += " A line that a <br> continues inside a list item is written at that item's indent, without a bullet."
        return out
    if "cteincolorado.org" in src["url"]:
        return ("The page's title, then the text of its main content block down to the end of the table, one line per "
                "paragraph, heading or list item (a link's target follows its text in brackets; the application form the "
                "link opens is a blank form and is not read), and the table one line per row with the cells joined by "
                "' | '. The site's menus, sidebar and footer are not read.")
    return None
