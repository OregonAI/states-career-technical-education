"""South Carolina's ingester hooks (contract: src/states/__init__.py). The Code of Laws pages are the General Assembly's
(`scstatehouse.gov/code/t59cNNN.php`); the Regulations are one 174-page PDF per chapter (Chapter 43, State Board of
Education), cut at printed rule headings; the Perkins V plan is SCDE's one PDF, cut at its printed block headings.
Whole PDFs and Word files are the shared readers' (`ingest_common`, `corpus_toolkit.docx_to_text`)."""
from __future__ import annotations

import re
import urllib.parse

from corpus_toolkit import html_reader
from src import perkins_pdf
from src.ingest_common import _MONTHS, _squash, restored_note
from src.states import UNHANDLED

_SECTION = re.compile(r"^SECTION (\d+-\d+-[\d.]+)\.")


def _statute_lines(raw: bytes) -> list[str]:
    """The page's `contentsection` block, one line per paragraph: the Title and chapter headings, then each section
    (`SECTION 59-59-10. Title`, its paragraphs, HISTORY and any Editor's Note). The menus, the footer and the scripts
    around it are not the law."""
    tree = html_reader.parse(raw)
    block = html_reader.find(tree, lambda n: n.attrs.get("id") == "contentsection")
    if block is None:
        raise ValueError("South Carolina Code page has no content block: the page layout changed or it is not a "
                         "Code of Laws page")
    lines = html_reader.render(block)
    if not any(_SECTION.match(l) for l in lines):
        raise ValueError("South Carolina Code page has no section heading: the page layout changed or it is not a "
                         "chapter page")
    return lines


def statute_to_text(raw: bytes, slice_: dict | None = None) -> str:
    """The page's lines, or the lines from the first one that begins `section_start` to the line before the first
    one after it that begins `section_end_before`. A marker that is not printed is an error, so a cut is never a
    guess."""
    lines = _statute_lines(raw)
    if slice_:
        start = next((i for i, l in enumerate(lines) if l.startswith(slice_["section_start"])), None)
        if start is None:
            raise ValueError(f"section_start {slice_['section_start']!r} is not printed on the page")
        stop = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(slice_["section_end_before"])), None)
        if stop is None:
            raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section "
                             f"start {slice_['section_start']!r}")
        lines = lines[start:stop]
    return "\n".join(lines) + "\n"


# ---- Code of Regulations chapter PDFs ---------------------------------------------------------

_REGS_IDENTITY = "CHAPTER 43 State Board of Education"
_PLAN_IDENTITY = "Perkins V State Plan Annual Revision 2026"
_END_OF_FILE = "(end of file)"


def _pdf_cut(raw: bytes, slice_: dict, identity: str, what: str) -> str:
    """The printed lines of a PDF (`pdftotext -layout`, pages joined) from the line or lines `section_start` names to the
    line before the ones `section_end_before` names (`(end of file)`: the last line). A marker is whole printed lines
    (spacing, case and dash style ignored), so a contents row or a mention inside other text is not a heading. A page
    with no text layer (a scan) is refused, as is a first page that does not print `identity`: the text must be
    the instrument the entry cites, and complete. Page furniture and line breaks stay as the PDF prints them."""
    pages = perkins_pdf.layout_pages(raw)
    empty = [n for n, page in enumerate(pages, 1) if not page.split()]
    if empty:
        raise ValueError(f"PDF page(s) {empty} have no text layer (a scan): needs OCR, or make the entry a stub")
    if _squash(identity) not in _squash(" ".join(pages[0].split())):
        raise ValueError(f"PDF is not the {what}: its first page does not print {identity!r}")
    lines = [line.rstrip() for line in "\n".join(pages).split("\n")]
    a, b = perkins_pdf.cut_lines(lines, slice_, end_of_file=_END_OF_FILE)
    return "\n".join(lines[a:b]).rstrip("\n") + "\n"


def regulation_slice_to_text(raw: bytes, slice_: dict) -> str:
    return _pdf_cut(raw, slice_, _REGS_IDENTITY, "State Board of Education regulations (Chapter 43)")


def plan_slice_to_text(raw: bytes, slice_: dict) -> str:
    return _pdf_cut(raw, slice_, _PLAN_IDENTITY, "South Carolina Perkins V State Plan Annual Revision 2026")


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute":
        return statute_to_text(raw, slice_)
    if fmt == "pdf" and doc_type == "rule" and slice_:
        return regulation_slice_to_text(raw, slice_)
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_slice_to_text(raw, slice_)
    return None


_CHAPTER_CITE = re.compile(r"S\.C\. Code Ann\. Title (\d+), Chapter (\d+)")
_SECTION_CITE = re.compile(r"S\.C\. Code Ann\. § (\d+-\d+-[\d.]+)")


def _check_statute(src, text, what_is):
    """A chapter page prints `CHAPTER n` and only sections numbered `title-n-`; a section is the slice with that one
    heading. The shared check then needs the seed's title or identity_text in the text."""
    cite = src["citation"]
    heads = [m.group(1) for l in text.splitlines() if (m := _SECTION.match(l))]
    if m := _CHAPTER_CITE.fullmatch(cite):
        prefix = f"{m.group(1)}-{m.group(2)}-"
        printed = {l for l in text.splitlines()}
        ok = f"CHAPTER {m.group(2)}" in printed and bool(heads) and all(h.startswith(prefix) for h in heads)
    elif m := _SECTION_CITE.fullmatch(cite):
        ok = heads == [m.group(1)]
    else:
        raise ValueError(f"{src['id']}: cannot check {what_is} against the citation {cite!r}: not a chapter or "
                         f"section form this state's hook knows")
    if not ok:
        raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints sections {heads[:1]}..{heads[-1:]} "
                         f"({len(heads)} headings)")
    return False


_RULE_CITE = re.compile(r"S\.C\. Code Regs\. (\d+-[\d.]+)(\([A-Za-z0-9]+\))*")
_RULE_HEAD = re.compile(r"^\s*(\d+)[\u2013-](\d+(?:\.\d+)?)\.\s+\S")


def _check_rule(src, text, what_is):
    """A rule is the slice with that one heading (`43-63.`, printed with an en dash). A citation that names a subdivision
    (`43-64(H)`) is a slice inside a rule: it prints no rule heading of its own, and none of another rule."""
    cite = src["citation"]
    m = _RULE_CITE.fullmatch(cite)
    if not m:
        raise ValueError(f"{src['id']}: cannot check {what_is} against the citation {cite!r}: not a rule form this "
                         f"state's hook knows")
    heads = [f"{h.group(1)}-{h.group(2)}" for l in text.splitlines() if (h := _RULE_HEAD.match(l))]
    expected = [] if cite != f"S.C. Code Regs. {m.group(1)}" else [m.group(1)]
    if heads != expected:
        raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints rules {heads[:1]}..{heads[-1:]} "
                         f"({len(heads)} headings)")
    return False


def check_identity(src, text, what_is):
    if src["doc_type"] == "statute":
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "rule":
        return _check_rule(src, text, what_is)
    return False


_MONTH_YEAR = rf"(?:{_MONTHS})\s+\d{{4}}"
_REVISION = re.compile(rf"^\s*(Revision\s+\d+(?:\.\d+)*\s*[\u2013-]\s*{_MONTH_YEAR})\s*$", flags=re.M)
_UPDATED = re.compile(rf"^\s*Updated\s+({_MONTH_YEAR})\s*$", flags=re.M)
_ALONE = re.compile(rf"^\s*((?:{_MONTHS}),?\s+\d{{4}})\s*$", flags=re.M)
_FULL_DATE_ALONE = re.compile(rf"^\s*((?:{_MONTHS})\s+\d{{1,2}},\s+\d{{4}})\s*$", flags=re.M)
_FOOTER = re.compile(rf"\|\s*({_MONTH_YEAR})\s*$", flags=re.M)


def source_version(text, doc_type, fmt):
    """The month a PDF prints about itself, as printed: a guide's `Updated June 2026` or `Revision 1.4 - November 2026`
    (the first in the file), the plan's `April 2026` under each page, a handbook's `April, 2026` cover line, a notice's
    `| May 2022` footer, and last of all a cover that prints only a full date (`January 30, 2025`). A page of the Code
    and a rule print none (None: the shared reader answers)."""
    if fmt not in ("pdf", "docx") or doc_type not in ("procedure", "perkins_plan"):
        return None
    for pattern in (_REVISION, _UPDATED, _ALONE, _FOOTER, _FULL_DATE_ALONE):
        if m := pattern.search(text):
            return " ".join(m.group(1).split())
    return None


def notes(src, fmt, text):
    if fmt == "html" and src["doc_type"] == "statute":
        return ("Text taken from the page's content block (the Title and chapter headings and the sections under them); "
                "the General Assembly's menus, footer and scripts around it are not read. One line per paragraph, "
                "heading or table row (a row's cells are joined by ' | '); markup and spacing are removed. "
                "HISTORY lines, Editor's Notes, Code Commissioner's Notes and Effect of Amendment notes are printed under "
                "their sections and are kept.")
    return None


# Pictures that carry content and have no text layer (pdfimages -list and page images viewed 2026-12-04). Every other PDF
# here has only a logo, a seal or a page banner.
_SCREENSHOT_PAGES = {"sc-scde-cte-student-reporting-procedures-2026-27": (10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 26)}


_EXTRA_NOTES = {"sc-scde-school-counseling-career-guidance-model-2026": (
    " Held whole on the owner's decision of 2026-12-05. It is the state's pre-K-12 school counseling and career guidance "
    "framework for all students (academic, career and character domains, with the SC Character Education Act), not a CTE-only "
    "instrument. Measured on its 47-page text, as whole words or phrases ('CTE' case-sensitive, the rest ignoring case): "
    "'CTE' 3 (all on PDF page 20), 'career and technical education' 1 (a staff title in the acknowledgements), 'vocational' 1 "
    "and 'work-based learning' 10 (12 counting a hyphen broken across a line). It cites S.C. Code Ann. 59-59-70, 59-59-100 "
    "and 59-59-120 and does not cite 59-59-40."),
    "sc-scde-perkins-v-nontraditional-programs": (
    " The page is two lists side by side, programs nontraditional for females on the left and for males on the right, each under "
    "its own 'CIP Code | Program Title' header and set on its own line grid, under a full-width title. pdftotext -layout prints them "
    "interleaved line by line, so the shared PDF reader (the toolkit's corpus_toolkit.pdf_pages) reads the strip of the page that holds the two lists as "
    "two panels, the left list top to bottom and then the right list top to bottom, one after the other, each as pdftotext -layout "
    "prints that half of the page; the title above is read across the page. The note under the male list is in the right panel. "
    "The letters and digits of the result are those of the page as pdftotext prints it, in another order. Two titles wrap onto a "
    "second line and the page prints their code between the title's two lines, as pdftotext -layout reads a two-line cell and as "
    "this document keeps it: 'Computer and Information Systems' / '111003' / 'Security/Information Assurance' and "
    "'Environmental and Natural Resources' / '030101' / 'Management'. Nothing is moved: each code stays where the page prints it.")}


def _legislature_notice(src, fmt):
    """Owner ruling 2026-12-15: statutes and rules are held and the state's notice is printed on the document. The
    Legislature's disclaimer page (read 2026-12-15) prints the sentence; the held code pages only link that page
    ('Disclaimer' in the footer) and the regulations PDF prints nothing of it. Only the Legislature's own site: the
    Department of Education's documents (ed.sc.gov) are not decided and get no sentence."""
    if urllib.parse.urlsplit(src.get("url") or "").hostname != "www.scstatehouse.gov":
        return ""
    own = ("its footer links the disclaimer page and the page does not print the sentence" if fmt == "html"
           else "the PDF does not print the sentence")
    return (" The Legislature's disclaimer page (https://www.scstatehouse.gov/disclaimer.php, read 2026-12-15) prints: "
            f"'This information is intended for personal, not commercial, uses.' In this document's source, {own}.")


def extra_notes(src, fmt, text, eff, version):
    """For a slice: the two printed markers it was cut between, and that what is outside them is not part of the document.
    For a PDF with screenshots: the pages they are on. For the Legislature's pages: its disclaimer sentence."""
    out = _EXTRA_NOTES.get(src["id"], "") + restored_note(src["id"])
    if pages := _SCREENSHOT_PAGES.get(src["id"]):
        out += (f" PDF pages {', '.join(str(p) for p in pages[:-1])} and {pages[-1]} hold screenshots of the PowerSchool "
                f"CTE page (dropdown lists and a Quick Export dialog); the pictures have no text layer and add no text here.")
    sl = src.get("slice")
    if sl:
        end = ("the end of the file" if sl["section_end_before"] == _END_OF_FILE
               else f"the line before {sl['section_end_before']!r}")
        out += (f" Cut from the first line that begins {sl['section_start']!r} to {end}; the rest of the file at the source "
                f"url is not part of this document.")
    return out + _legislature_notice(src, fmt)


def effective_date(text, doc_type):
    """A rule's HISTORY note ends `eff July 26, 2002.`: the last such date after the last `HISTORY:`. A statute gets none
    (the shared rule: a chapter's `eff` dates belong to its amending acts)."""
    if doc_type == "rule":
        note = text[text.rfind("HISTORY:"):] if "HISTORY:" in text else ""
        dates = re.findall(rf"\beff\.?\s+({_MONTHS})\s+(\d{{1,2}}),\s+(\d{{4}})", " ".join(note.split()))
        if not dates:
            return None
        mon, day, year = dates[-1]
        return f"{int(year):04d}-{_MONTHS.split('|').index(mon) + 1:02d}-{int(day):02d}"
    return UNHANDLED
