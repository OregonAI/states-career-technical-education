"""Montana: the Perkins V state plan's blocks cut from OCHE's one PDF. The Regents' policies, the Perkins guidance
PDFs and the Word procedure are read whole by the shared readers (`ingest_common` for PDFs, the toolkit's
`corpus_toolkit.docx_to_text` for Word), so this module holds only what is particular to the plan file. Hooks are
described in src/states/__init__.py."""
from __future__ import annotations

import re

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


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and slice_ and doc_type == "perkins_plan":
        return plan_pdf_to_text(raw, slice_)
    return None


def check_identity(src, text, what_is):
    """The file's identity was checked when it was read; a plan block must open on the heading the entry names (the
    cover block's table of contents prints every block's title as a row, so a mention is not the block)."""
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
