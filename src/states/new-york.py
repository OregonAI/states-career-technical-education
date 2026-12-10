"""New York: the State Education Department's pages (www.nysed.gov: the Office of Career and Technical Education's guidance
pages and the Part 100 regulation pages), its memos, guides and manuals and its Perkins V plan (PDFs), and the identity checks
and printed dates for them. PDFs (whole) are the shared reader's (`ingest_common`), HTML trees the shared `html_reader`, PDF
cuts the shared `perkins_pdf`. Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re
from collections import Counter

from src import html_reader, perkins_pdf
from src.ingest_common import _squash

_NYSED = "www.nysed.gov"


def _content_column(raw: bytes):
    """The page's content column (`panel-col-last75`: the title, the article, the page's own tables). The menus, the banner, the
    left navigation, 'Popular Topics', 'Quick Links' and the footer are in other columns and are not read."""
    root = html_reader.parse(raw)
    col = html_reader.find(root, lambda n: n.tag == "div" and "panel-col-last75" in n.classes)
    if col is None or html_reader.find(col, lambda n: n.tag == "h1") is None:
        raise ValueError("the bytes are not a NYSED page (no content column with a title): a firewall page, a landing page "
                         "or a changed layout")
    return col


def page_to_text(raw: bytes) -> str:
    return "\n".join(html_reader.render(_content_column(raw))) + "\n"


def rule_page_to_text(raw: bytes, slice_: dict) -> str:
    """A regulation's section of the Part 100 page: the page's lines from the line `section_start` prints to the line before
    `section_end_before`, as `perkins_pdf.cut_lines` reads markers (whole printed lines, spacing and case ignored). A marker that
    is not printed is an error, and so is a `section_start` printed more than once: which one opens the cut would be a guess."""
    lines = html_reader.render(_content_column(raw))
    a, b = perkins_pdf.cut_lines(lines, slice_, what="page")
    try:                                              # the same marker once more after the first one: which opens the cut?
        perkins_pdf.cut_lines(lines[a + 1:], {**slice_, "section_end_before": END_OF_FILE}, END_OF_FILE, what="page")
    except ValueError:
        pass
    else:
        raise ValueError(f"section_start {slice_['section_start']!r} is printed more than once on the page, so which one "
                         f"starts the cut would be a guess")
    return "\n".join(line.strip() if i == 0 else line for i, line in enumerate(lines[a:b])).rstrip() + "\n"


# ---- the Perkins V plan: one PDF, cut at its own block headings -------------------------------------------------------------
# The plan retypes the federal Plan Guide's prompts under each heading, in italic 17-point Calibri (the state's own headings are
# a larger italic, its answers regular type). The same italic is also the state's own: its vision statement, the statutes it
# quotes, its lists of training titles, the Guide's Text Boxes. So the prompts are the italic lines inside the vertical spans
# below, which were chosen by reading each page (page of the PDF -> (top, bottom) of the prompt's printed lines, as `pdftohtml
# -xml` reports them). A span that holds no text is an error, and so is a prompt line the layout text does not print: the PDF
# changed, and the Guide's wording would stay in the document. Only italic pieces of text inside a span are read (a footnote
# number printed on the same line is not a prompt). A third number is the tolerance, in points, for what counts as one line.
_PROMPT_SPANS = {
    4: [(263, 303)], 7: [(149, 290), (506, 526)], 19: [(202, 283)], 24: [(152, 232)], 26: [(308, 469)], 28: [(442, 482)],
    30: [(292, 353)], 31: [(566, 667), (1044, 1104, 0)], 35: [(742, 742)], 38: [(133, 153)], 39: [(390, 490)], 41: [(373, 413)],
    43: [(140, 200)], 44: [(756, 776)], 46: [(933, 974)], 47: [(289, 349)], 48: [(614, 634)], 49: [(865, 905)],
    50: [(201, 282), (565, 605), (757, 818)], 55: [(832, 933)], 56: [(920, 1000)], 58: [(230, 250), (328, 328), (548, 568)],
    59: [(623, 663)], 61: [(140, 241), (525, 605)], 62: [(140, 220), (380, 563), (702, 865)], 64: [(670, 750)],
    66: [(202, 466), (640, 700), (808, 828)], 67: [(138, 198), (318, 338), (413, 434)], 70: [(253, 294), (335, 355)],
    73: [(578, 658), (699, 820)],
}
# Prompts the plan retypes in its regular or bold type, not italic, are read without the italic test: B2 h and C2, the stem of B3 a
# (PDF page 52, regular type), the D3 c prompt (page 68, regular type) and the Guide's bold instruction under A3 (page 9, "You must
# include a summary of the above recommendations ... [Sec. 122(a)(3)]").
_PLAIN_PROMPT_SPANS = {9: [(106, 126)], 50: [(961, 981)], 52: [(119, 139)], 60: [(140, 160)], 68: [(568, 678)]}
END_OF_FILE = "(end of file)"
_PLAN_BLOCKS = {                                    # the markers the plan's blocks are cut at (the seed entries' slices)
    ("The University of the State of New York", "B. PROGRAM ADMINISTRATION AND IMPLEMENTATION"),
    ("B. PROGRAM ADMINISTRATION AND IMPLEMENTATION", "C. FISCAL RESPONSIBILITY"),
    ("C. FISCAL RESPONSIBILITY", "PART D: ACCOUNTABILITY FOR RESULTS"),
    ("PART D: ACCOUNTABILITY FOR RESULTS", "III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS"),
    ("III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS", END_OF_FILE),
}


# Heading lines that carry the Guide's wording (H): the plan sets a clause of a Guide prompt in its heading type behind its own label,
# and a line cut cannot take the words out without the label. Owner decision 2026-12-09 ("Keep the plan"): a block held back only for
# such lines is held as a document with them kept as published (`perkins_pdf.HEADING_LINES_KEPT` is the one switch). The rule that
# finds them is `perkins_pdf.heading_guide_lines`; this table is what was read by eye from the plan, per block, as (PDF page, first
# printed line), and a plan whose lines differ from it is refused: the PDF changed, and what is kept would be a guess.
_KEPT_HEADING_LINES = {
    "B. PROGRAM ADMINISTRATION AND IMPLEMENTATION": [
        (39, "B2c. i-vii Describe how the eligible agency will\u2014"),
        (52, "B3a i. will be provided with equal access to activities assisted under this Act;"),
        (55, "B3a ii. will not be discriminated against on the basis of status as a member of a special"),
        (56, "B3a v. will be provided instruction and work-based learning opportunities in integrated")],
    "C. FISCAL RESPONSIBILITY": [
        (60, "C2a.Secondary: among career and technical education at the secondary level, or career and"),
        (60, "C2b and among any consortia that may be formed among secondary schools and eligible")],
    "PART D: ACCOUNTABILITY FOR RESULTS": [
        (68, "D3 b an explanation for the State determined levels of performance that meet each of the")],
}
# Guide wording in body type (P), which is not the state's text and which no whole-line cut can take out of the page without the
# footnote the state printed with it: a block that prints one is not held (it stays a stub). PDF page 67: the tail of the removed
# D3 a prompt opens the footnote to Text Box 7.
_PROMPT_LEFTOVERS = {
    "PART D: ACCOUNTABILITY FOR RESULTS": [
        "27 statutory requirements for consultation on State determined performance levels under section 113(b)(3)(B) of Perkins V) are:"],
}


def _heading_type(xml: str):
    """The type the plan sets its own headings in: 18 points and up (its prompts and answers are 17)."""
    sizes = perkins_pdf.font_sizes(xml)
    return lambda e: sizes.get(e.font, 0) >= 18 and bool(e.text.strip())


def plan_heading_runs(raw: bytes) -> list[tuple[int, list[str]]]:
    """Every heading line of the plan that carries the Guide's wording (`perkins_pdf.heading_guide_lines`), as (PDF page, its printed
    lines), in page order."""
    xml = perkins_pdf.pdftohtml_xml(raw)
    heading = _heading_type(xml)
    return [(page, run) for page, els in perkins_pdf.by_page(perkins_pdf.elements(xml)).items()
            for run in perkins_pdf.heading_guide_lines(els, heading)]


def _prompt_keys(raw: bytes) -> list[tuple[int, list[str]]]:
    by_page = perkins_pdf.by_page(perkins_pdf.elements(perkins_pdf.pdftohtml_xml(raw)))
    out = []
    for number in sorted(set(_PROMPT_SPANS) | set(_PLAIN_PROMPT_SPANS)):
        keys = []
        for spans, italic in ((_PROMPT_SPANS.get(number, ()), True), (_PLAIN_PROMPT_SPANS.get(number, ()), False)):
            for lo, hi, *tol in spans:
                tolerance = tol[0] if tol else 4          # a footnote number may print a few points off its line
                lines = perkins_pdf.flagged_lines(
                    by_page.get(number, []), lambda e, lo=lo, hi=hi, italic=italic: lo <= e.top <= hi and (not italic or "<i>" in e.inner)
                    and bool(e.text.strip()), tolerance=tolerance, only_flagged=True)
                if not lines:
                    raise ValueError(f"page {number} prints no text at {lo}-{hi}: the PDF is not the plan this reader was written for")
                keys += [perkins_pdf.key(line) for line in lines]
        out.append((number, [k for k in keys if k]))
    return out


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """One block of the plan: its layout text (`pdftotext -layout`), without the Guide's prompt lines, from the first line
    `section_start` prints to the line before `section_end_before` (or the end of the file)."""
    if (slice_["section_start"], slice_["section_end_before"]) not in _PLAN_BLOCKS:
        raise ValueError(f"no cut of the plan from {slice_['section_start']!r} to {slice_['section_end_before']!r}: the Guide's "
                         "prompts are removed for the five blocks this module lists only")
    pages = perkins_pdf.layout_pages(raw)
    if len(pages) < max(_PROMPT_SPANS):
        raise ValueError("the PDF is shorter than the New York plan this reader was written for")
    pages = perkins_pdf.remove_prompt_lines(pages, _prompt_keys(raw))
    lines = [line.rstrip() for line in "\n".join(pages).split("\n")]
    a, b = perkins_pdf.cut_lines(lines, slice_, END_OF_FILE)
    held = {perkins_pdf.key(line) for line in lines[a:b] if line.strip()}
    found = [(page, run[0]) for page, run in plan_heading_runs(raw) if perkins_pdf.key(run[0]) in held]
    named = [(page, line) for page, line in _KEPT_HEADING_LINES.get(slice_["section_start"], [])]
    if [(p, perkins_pdf.key(l)) for p, l in found] != [(p, perkins_pdf.key(l)) for p, l in named]:
        raise ValueError(f"the plan's heading lines that carry the Guide's wording in {slice_['section_start']!r} are "
                         f"{[(p, l[:30]) for p, l in found]}, not the {len(named)} this reader names: the PDF changed")
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines[a:b])).strip("\n") + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    if fmt == "html" and host == _NYSED and doc_type == "rule" and slice_:
        return rule_page_to_text(raw, slice_)
    if fmt == "html" and host == _NYSED and not slice_:
        return page_to_text(raw)
    return None


def check_identity(src, text, what_is):
    """A cut (a subdivision of a regulation, a block of the plan) is the cited one when it opens on the line the entry names in
    `identity_text` (the subdivision's or the block's own heading): the same words printed further down the cut are not it. Pages
    and whole PDFs are checked by the shared check (they print their title)."""
    if not src.get("slice"):
        return False
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a cut entry needs identity_text (the line the cut opens on)")
    opening = _squash(next((line for line in text.splitlines() if line.strip()), ""))
    if not opening.startswith(_squash(src["identity_text"])):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the cut opens {opening[:80]!r}, not "
                         f"{src['identity_text']!r}")
    if src["doc_type"] == "perkins_plan":
        start = src["slice"]["section_start"]
        for line in _PROMPT_LEFTOVERS.get(start, []):
            if any(perkins_pdf.key(l) == perkins_pdf.key(line) for l in text.splitlines()):
                raise ValueError(f"{src['id']}: the block prints Guide prompt wording in body type that is not the state's text "
                                 f"({line[:60]!r}, PDF page 67): it stays a stub")
        if _KEPT_HEADING_LINES.get(start) and not perkins_pdf.HEADING_LINES_KEPT:
            raise ValueError(f"{src['id']}: the block holds heading lines that carry the Plan Guide's wording and the owner's "
                             f"decision of 2026-12-09 to keep them is off: it stays a stub")
    return True


def effective_date(text, doc_type):
    """None for every New York source. A memo prints the date it was sent, a manual or framework the date it was updated, the
    Regents policy its date of submission: none is an effective date, and the shared label reader would take a stray
    'Effective:' in a guide's sample agreement language ('The effective date of this agreement is May 1, 2022') for one."""
    return None


_MONTHS = ("January|February|March|April|May|June|July|August|September|October|November|December")
_HEADING_LINES = 25                  # a memo prints its date in its heading; a date further down is the body's
_VERSION = re.compile(
    r"^\s*(?:Date|DATE):[ \t]*(\S.*?)[ \t]*$"                                                  # a memo's heading block
    rf"|^\s{{10,}}((?:{_MONTHS}) \d{{1,2}}, \d{{4}})\s*$"                                       # a memo's date line, set on its own
    r"|^\s*(UPDATED (?:[A-Z]+ \d{4}|\d{1,2}-\d{4}))\s*$"                                        # a manual's or framework's cover
    r"|^Date of Submission:[ \t]*(\S.*?)[ \t]*$"                                                # the Regents policy page
    r"|^(Active Programs as of \S+)\s*$",                                                       # the approved-program list
    flags=re.M)


def source_version(text, doc_type, fmt):
    """The date the source prints about itself, as printed, in the first lines of the document (a memo's heading, a cover)."""
    head = "\n".join(text.split("\n")[:_HEADING_LINES])
    if m := _VERSION.search(head):
        return next(g for g in m.groups() if g)
    return None


def notes(src, fmt, text):
    if fmt != "html":
        return None
    if src["doc_type"] == "rule" and src.get("slice"):
        sl = src["slice"]
        return (f"Text taken from the Department's Part 100 page for the section (its own unofficial copy of 8 NYCRR; the page's "
                f"disclaimer says the official text is Title 8 of the Official Compilation of Codes, Rules and Regulations of the "
                f"State of New York and the State Register): the lines from '{sl['section_start']}' to the line before "
                f"'{sl['section_end_before']}', one line per paragraph or list item, as the page prints them. The page's menus, "
                f"its contents list and its disclaimer are outside the cut.")
    return ("Text taken from the content column of the Department's page (www.nysed.gov): the page title and everything under it, one "
            "line per paragraph, heading, list item and table row (a table row's cells are joined by ' | '; a picture is written "
            "as an [Image: ...] line from its alternative text). The site's menus, its banner, the left navigation, the "
            "'Popular Topics' and 'Quick Links' lists and the footer are not read. Links print as their text; the addresses they "
            "lead to are not part of the text.")


_PRIVATE_USE = re.compile("[\ue000-\uf8ff]")


def _private_use(text: str) -> str:
    """The sentence on private-use characters (code points with no assigned meaning, which pdftotext writes for a symbol-font
    glyph such as a list bullet): each by code point and count, kept as extracted. Empty when the text has none."""
    found = sorted(Counter(_PRIVATE_USE.findall(text)).items())
    if not found:
        return ""
    return (" The text holds private-use characters, written as pdftotext extracted them from the PDF's symbol-font glyphs and not "
            "changed here (the words around them are intact): " + ", ".join(f"U+{ord(c):04X} x{n}" for c, n in found) + ".")


def _plan_notes(sl: dict) -> str:
    mark = lambda m: " ".join(m.split())
    out = (f" This document is one block of the plan's PDF: the printed lines from '{mark(sl['section_start'])}' to the line "
           + ("at the end of the file." if sl["section_end_before"] == END_OF_FILE else f"before '{mark(sl['section_end_before'])}'."))
    if sl["section_end_before"] == END_OF_FILE:
        return (out + " No prompt line is left out of this block: the Statutory Assurances and the EDGAR certifications are text the "
                      "eligible agency certifies and are mirrored with the budget, the performance levels and the attachments. "
                      "Pages 81 to 85 of the PDF hold screenshots of the public-hearing announcements; the PDF carries an OCR text "
                      "layer over them, which is read as the file gives it, misreadings included (such as 'PERKINS V STATE P LAN "
                      "PUB,LIC').")
    out += (" The federal Plan Guide's prompt wording, which the plan retypes under its headings, is not mirrored (spec, Perkins plans "
            "2): the lines were chosen by their place and type on each PDF page (src/states/new-york.py), most in italic type and a "
            "few in regular type. The plan's own headings, its answers, the Guide's statutory text boxes and the statutes it quotes stay.")
    if sl["section_start"] == "The University of the State of New York":
        out += (" One line the plan sets in bold, the Guide's instruction under A3 ('You must include a summary of the above "
                "recommendations and the eligible agency's response to such recommendations in the State plan', PDF page 9), is "
                "left out with them.")
    elif kept := _KEPT_HEADING_LINES.get(sl["section_start"]):
        pages = [p for p, _ in kept]
        where = ("PDF page " + str(pages[0]) if len(set(pages)) == 1
                 else "PDF pages " + ", ".join(str(p) for p in sorted(set(pages))[:-1]) + " and " + str(sorted(set(pages))[-1]))
        out += (" The plan sets a clause of the Guide's prompt in its heading type, on the same printed line as its own label, and a "
                "line cut cannot separate the two. These heading lines carry the federal Plan Guide's wording as the state published "
                "them, and are kept exactly as printed (owner decision of 2026-12-09, \"Keep the plan\"): "
                + "; ".join(f"'{line}'" for _, line in kept) + f" ({where}; a line that wraps is kept whole).")
    return out


def extra_notes(src, fmt, text, eff, version):
    out = ""
    if src["doc_type"] == "perkins_plan" and (sl := src.get("slice")):
        out += _plan_notes(sl)
    if src.get("currency_note"):
        out += " " + src["currency_note"].strip()
    return out + _private_use(text)
