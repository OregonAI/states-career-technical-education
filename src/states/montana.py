"""Montana: the Perkins V state plan's blocks cut from OCHE's one PDF, and the Montana Code Annotated's section pages
(mca.legmt.gov). The Regents' policies, the Perkins guidance PDFs and the Word procedure are read whole by the shared
readers (`ingest_common` for PDFs, the toolkit's `corpus_toolkit.docx_to_text` for Word; the HTML tree is the shared
`html_reader`), so this module holds only what is particular to the plan file and the Code's pages. Hooks are
described in src/states/__init__.py."""
from __future__ import annotations

import re

from corpus_toolkit import html_reader as hr
from src import perkins_pdf
from src.ingest_common import _squash


END_OF_FILE = "(end of file)"      # a `section_end_before` that means: the rest of the file
_RUNNING_HEADER = "MONTANA MULTI-YEAR STATE PLAN 2024-2027"     # printed at the top of every page after the first, and what identifies the file


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """From the first printed `section_start` to the first `section_end_before` after it, as `pdftotext -layout`
    prints them. A cut that ends at the top of a page ends before that page's running header too: the header belongs
    to the page the next block opens on."""
    pages = perkins_pdf.layout_pages(raw)
    if empty := [n for n, page in enumerate(pages, 1) if not page.split()]:
        raise ValueError(f"PDF page(s) {', '.join(map(str, empty))} have no text layer (a scan or a picture): needs "
                         f"OCR or a look, not a silent gap")
    if _squash(_RUNNING_HEADER) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the Montana Perkins V plan: {_RUNNING_HEADER!r} is not printed in it")
    text = "\n".join(line.rstrip() for line in "\n".join(pages).split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    start, stop = perkins_pdf.cut_between(text, slice_["section_start"], slice_["section_end_before"], END_OF_FILE)
    lines = text[start:stop].strip().split("\n")
    if " ".join(lines[-1].split()) == _RUNNING_HEADER:        # the next block opens at the top of a page
        lines.pop()
    return "\n".join(lines).strip("\n") + "\n"


MCA_HOST = "mca.legmt.gov"      # archive.legmt.gov/bills/mca/ (the owner-approved address) redirects here


def mca_section_to_text(raw: bytes) -> str:
    """A Code section's page: the section text (`div.section-content`: the catchline and the paragraphs) and its
    History (`div.history-content`), one line per paragraph. The navigation bar, the breadcrumb, the title, chapter and
    part headings above the section, the disclaimer footer and the scripts are not the section."""
    tree = hr.parse(raw)
    section = hr.find(tree, lambda n: "section-content" in n.classes)
    history = hr.find(tree, lambda n: "history-content" in n.classes)
    if section is None or history is None:
        raise ValueError("the page has no section text (section-content) and history (history-content): not a "
                         "Montana Code Annotated section page, or its layout changed")
    lines = hr.render(section) + hr.render(history)
    if not any(line.strip() for line in lines):
        raise ValueError("the page has no section text: its section-content block is empty")
    return "\n".join(lines) + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and slice_ and doc_type == "perkins_plan":
        return plan_pdf_to_text(raw, slice_)
    if fmt == "html" and doc_type == "statute" and host == MCA_HOST:
        return mca_section_to_text(raw)
    return None


def check_identity(src, text, what_is):
    """The file's identity was checked when it was read; a plan block must open on the heading the entry names (the
    cover block's table of contents prints every block's title as a row, so a mention is not the block)."""
    if src["doc_type"] == "statute" and src.get("format") == "html":
        # The section's page opens on its number and catchline ("20-7-328. Legislative intent."); a page for a section
        # whose number only begins with the cited one has a longer number, so the full stop after it settles that.
        want = src.get("identity_text")
        if not want:
            raise ValueError(f"{src['id']}: a statute entry needs identity_text (the number and catchline the page "
                             "opens on, e.g. '20-7-328. Legislative intent.')")
        first = text.splitlines()[0] if text.strip() else ""
        if not _squash(first).startswith(_squash(want)):
            raise ValueError(f"{src['id']}: {what_is} is not the cited section: it opens {first[:70]!r}, not {want!r}")
        return True
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        want = src.get("identity_text") or src["title"]
        first = text.splitlines()[0] if text.strip() else ""
        if _squash(first) != _squash(want):
            raise ValueError(f"{src['id']}: {what_is} is not {want!r}: the cut opens on {first[:60]!r}")
        return True
    return False


# Pictures the text layer does not hold, by entry id (pages viewed as images on 2026-12-04).
_PICTURES = {
    "mt-perkins-plan-cover": " The authorized representative's handwritten signature (page 2) and the Great Seal of the State "
                             "of Montana (page 3) are pictures without a text layer and are not in this text.",
    "mt-oche-perkins-local-application-guide-2026-27":
        " Appendix 1 (page 18), the state employee travel tables of per diem, lodging and mileage rates, is one "
        "page-sized picture without a text layer: only its heading is in the PDF's text, and the tables are not in this text.",
}


def extra_notes(src, fmt, text, eff, version):
    out = _PICTURES.get(src.get("id"), "")
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        end = ("to the end of the file" if sl["section_end_before"] == END_OF_FILE
               else f"to the line before the first printed '{mark(sl['section_end_before'])}'")
        return (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
                f"'{mark(sl['section_start'])}' {end}. A page's running header ('{_RUNNING_HEADER}') that would end the "
                "cut, because the next block opens at the top of that page, is not part of it. Montana's file prints none "
                "of the federal Plan Guide's prompt wording (it answers in the state's own headings), so no prompt line "
                "was removed (docs/spec.md, Perkins plans 2)." + out)
    return out


def notes(src, fmt, text):
    if fmt == "html" and src["doc_type"] == "statute":
        return ("Text taken from the section page on mca.legmt.gov, the Legislature's Montana Code Annotated: the section's "
                "catchline and paragraphs, then its History line, one line per paragraph, spacing as the reader sets it. "
                "The menus, the breadcrumb, the title, chapter and part headings, the disclaimer footer and the scripts "
                "are not read. The page prints no effective date for the section, so none is given.")
    return None
