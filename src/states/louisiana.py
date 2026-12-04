"""Louisiana: the Perkins V state plan and one LCTCS policy cut from PDFs at printed lines. Word files (the Louisiana
Administrative Code's Parts) and whole PDFs are the shared readers' (`corpus_toolkit.docx_to_text`, `ingest_common`).
Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from src import perkins_pdf

# LCTCS's plan PDF prints the federal Plan Guide's prompts in italics, as whole printed lines (the number or letter
# that opens a prompt, and the full stop that closes one, are set upright), above each of the state's answers in
# sections I to III. The state's own italics in those sections are a few words inside upright lines (kept: the line has
# other words) and the lines listed in _STATE_ITALIC_LINES (kept). From section IV (the budget form) on nothing is
# a prompt, and the form sets one cell label in italics.
_UPRIGHT_ENUMERATOR = re.compile(r"^(?:\(?[0-9]{1,2}[.)]?|\(?[A-Za-z][.)]|\(?[ivx]{1,4}[.)]|[.,;:)–\-]+)$")
_STATE_ITALIC_LINES = (
    "D, §463.34",
    "Subpart D, §463.34).",
    "Beginning in fiscal year 2021-2022, Perkins funds will only be utilized for Perkins",
    "Eligible CTE Programs of Study included in the regionally identified clusters.",
    "Louisiana will continue to allow for career exploration and professional development",
    "activities to be funded regardless of the CTE cluster alignment. Louisiana will also",
    "continue to allow reallocated carryover funds to be spent outside of the three clusters",
    "for Perkins Eligible CTE Programs of Study.",
    "d. Louisiana requirement: each eligible recipient will demonstrate knowledge of federal",
    "fiscal requirements.",
)
# From item 1 of block II.D (accountability) on, the PDF sets the Guide's prompts in the same upright type as the
# state's answers, so each is named by its first and last printed line (spaces collapsed): all the lines from the first
# through the last are removed, except a tail of the last line that is the state's own words (the third field).
_UPRIGHT_PROMPTS = (
    ("1. Identify and include at least one (1) of the following indicators of career and technical",
     "denominator for each of the quality indicator(s) the eligible agency selects to use.", ""),
    ("3. Describe the procedure the eligible agency adopted for determining State determined", "include:", ""),
    ("i. a description of the process for public comment under section 113(b)(3)(B) of", "performance;", ""),
    ("ii. an explanation for the State determined levels of performance that meet each of",
     "the statutory requirements:", ""),
    ("4. Provide a written response; include a description of any changes made to the State",
     "determined performance levels as a result of stakeholder feedback. Appendix A", "Appendix A"),
    ("5. Describe how the eligible agency will address disparities or gaps in performance as",
     "(Section 122(d)(11) of Perkins V).", ""),
)
_PAGE_FOOTER = re.compile(r"^Page \d+ of \d+$")
_BUDGET_HEADING = "IV. BUDGET"
_END_OF_FILE = "[end of file]"       # a section_end_before for the last block of a file, which no printed line follows
_PLAN_IDENTITY = ("PERKINS V STATE PLAN", "LOUISIANA")      # printed on the title page of the plan


def _norm(line: str) -> str:
    return " ".join(line.split())


_key = perkins_pdf.key


def _pdf_pages(raw: bytes) -> list[list[str]]:
    """The PDF as `pdftotext -layout` prints it: for each page its printed lines, trailing space removed and ligature
    glyphs written as their letters."""
    return [[line.rstrip() for line in page.split("\n")] for page in perkins_pdf.layout_pages(raw)]


def _prompt_keys(raw: bytes) -> dict[int, list[str]]:
    """{page: keys of the visual lines the PDF sets as the Guide's prompts}: a line that has an italic element and
    whose upright elements are only an enumerator or punctuation, and is not one of the state's own italic lines."""
    keep = {_key(l) for l in _STATE_ITALIC_LINES}
    out: dict[int, list[str]] = {}
    for number, page_els in perkins_pdf.by_page(perkins_pdf.elements(perkins_pdf.pdftohtml_xml(raw))).items():
        els = [(e.top + e.height / 2, e.left, "<i>" in e.inner, e.text.strip()) for e in page_els if e.text.strip()]
        centres: list[float] = []
        for centre, _, _, _ in sorted(els):
            if not any(abs(centre - c) <= 7 for c in centres):         # one printed line is within half a line's height
                centres.append(centre)
        for centre in centres:
            row = sorted((left, ital, text) for c, left, ital, text in els if abs(c - centre) <= 7)
            if not any(ital for _, ital, _ in row):
                continue
            if any(not ital and not _UPRIGHT_ENUMERATOR.match(text) for _, ital, text in row):
                continue
            line = " ".join(text for _, _, text in row)
            if _key(line) and _key(line) not in keep:
                out.setdefault(number, []).append(_key(line))
    return out


def _without_prompts(raw: bytes, pages: list[list[str]]) -> list[list[str]]:
    budget = next((n for n, page in enumerate(pages, 1) if any(_norm(l) == _BUDGET_HEADING for l in page)), None)
    texts = ["\n".join(page) for page in pages]
    perkins_pdf.remove_prompt_lines(texts, [(number, keys) for number, keys in _prompt_keys(raw).items()
                                            if budget is None or number < budget])
    return [text.split("\n") for text in texts]


def _find(lines: list[str], marker: str, after: int = 0) -> int:
    """The index of the first printed line, at or after `after`, where the marker's lines (one or more, split at
    newlines) are the next non-blank lines with their spaces collapsed; -1 when there is none."""
    want = [_norm(m) for m in marker.split("\n") if m.strip()]
    seen = [(i, _norm(l)) for i, l in enumerate(lines) if i >= after and l.strip()]
    for k in range(len(seen) - len(want) + 1):
        if [s for _, s in seen[k:k + len(want)]] == want:
            return seen[k][0]
    return -1


def _without_upright_prompts(lines: list[str]) -> list[str]:
    """`lines` with each _UPRIGHT_PROMPTS span removed. A prompt that is not printed, or whose span would take a page
    footer with it, is an error: the PDF changed, and the Guide's wording would stay or the state's would go."""
    for first, last, kept in _UPRIGHT_PROMPTS:
        start = _find(lines, first)
        stop = _find(lines, last, start) if start >= 0 else -1
        if start < 0 or stop < 0:
            raise ValueError(f"upright prompt {first!r} .. {last!r} is not printed in the PDF: the layout changed")
        if any(_PAGE_FOOTER.match(_norm(l)) for l in lines[start:stop + 1]):
            raise ValueError(f"upright prompt {first!r} .. {last!r} runs over a page break")
        tail = ([lines[stop][: len(lines[stop]) - len(lines[stop].lstrip())] + kept] if kept else [])
        if kept and not _norm(lines[stop]).endswith(kept):
            raise ValueError(f"the last prompt line {last!r} does not end with {kept!r}")
        lines = lines[:start] + tail + lines[stop + 1:]
    return lines


def pdf_slice(raw: bytes, slice_: dict, doc_type: str) -> str:
    pages = _pdf_pages(raw)
    if doc_type == "perkins_plan":
        whole = _key(" ".join(" ".join(page) for page in pages))
        if not all(_key(phrase) in whole for phrase in _PLAN_IDENTITY):
            raise ValueError(f"PDF is not the Louisiana Perkins V state plan: {' and '.join(_PLAN_IDENTITY)} are not "
                             f"both printed in it")
        pages = _without_prompts(raw, pages)
    lines = [l for page in pages for l in page + [""]]
    if doc_type == "perkins_plan":
        lines = _without_upright_prompts(lines)
    start, stop = perkins_pdf.cut_lines(lines, slice_, _END_OF_FILE)
    block = "\n".join(lines[start:stop])
    return re.sub(r"\n{3,}", "\n\n", block).strip("\n") + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and slice_:
        return pdf_slice(raw, slice_, doc_type)
    return None


_LAST_REVISION = re.compile(r"^\s*Last Revision:\s*(\d{1,2}/\d{1,2}/\d{4})\s*$", re.M)


def source_version(text, doc_type, fmt):
    """An LCTCS policy prints `Last Revision: mm/dd/yyyy` in its header block; it is recorded as printed."""
    if doc_type == "policy" and (m := _LAST_REVISION.search(text)):
        return m.group(1)
    return None


_IMAGE_PAGE_NOTES = {
    "la-perkins-plan-app-g": " PDF page 165 of the plan, headed 'Appendix E: Star Rating Methodology' inside this appendix, is a single "
                             "image with no text layer: only its printed heading and page footer are in the text.",
}


def extra_notes(src, fmt, text, eff, version):
    if not src.get("slice"):
        return ""
    return _slice_notes(src) + _IMAGE_PAGE_NOTES.get(src["id"], "")


def _slice_notes(src):
    sl = src["slice"]
    where = (f" The state posts this as part of one PDF; this document is {src['title']}, the lines from the first printed "
             f"'{_norm(sl['section_start'])}' to ")
    where += ("the end of the file." if sl["section_end_before"] == _END_OF_FILE else
              f"the line before the first printed '{_norm(sl['section_end_before'])}'.")
    if src["doc_type"] != "perkins_plan":
        return where
    return (where + " The federal Plan Guide's prompt wording, which the PDF sets in italics above the state's answers in "
            "sections I to III (and, from item 1 of the accountability block on, in the same upright type as the answers, "
            "so those prompts are named by their printed lines), is left out line by line (docs/spec.md, Perkins plans 2); "
            "block headings and numbered item titles stay, and so do the state's own italic passages and any words of the "
            "state on a prompt's last line.")
