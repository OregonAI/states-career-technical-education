"""What the states that cut a Perkins V plan out of one PDF share (issue #87): the printed lines of `pdftotext -layout`
by page, the font styling and position `pdftohtml -xml` reports for each piece of text, the removal of the Plan Guide's
prompt lines from the layout text, and the cut between two printed markers. What makes a line a prompt (a colour, bold
italics, an italic run, a cited Guide item) is the state's own rule: each state module passes its predicate in, and
keeps the headings it must not drop. Needs poppler-utils (`pdftotext`, `pdftohtml`)."""
from __future__ import annotations

import html as html_mod
import re
import subprocess
import tempfile
from pathlib import Path
from typing import NamedTuple

from src.ingest_common import _LIGATURES, _squash, tool_text


def key(line: str) -> str:
    """A line's letters and digits, for matching the same line read by pdftotext and by pdftohtml."""
    return re.sub(r"\W+", "", line.translate(str.maketrans(_LIGATURES))).casefold()


def layout_pages(raw: bytes, ligature_glyphs: dict[tuple[str, int], dict[int, int]] | None = None) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, ligature glyphs written as their letters; the empty string
    after the last form feed is not a page. Readers that cut pages from here do not repair a doubled text layer or two
    panels side by side (`src/pdf_pages.py`, which `ingest_common.pdf_to_text` applies): their cuts and checks are tied to the
    lines `pdftotext -layout` prints. A PDF with a page the shared rule would have changed is therefore refused (ValueError,
    so the source becomes a stub) and never published unrepaired. No held document has such a page. A U+FFFD in the text is NOT refused here: the readers that restore it from a proven
    mapping (District of Columbia, Wisconsin's DWD list) read it through this function."""
    text = tool_text(subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True,
                          check=True).stdout, "pdftotext").translate(str.maketrans(_LIGATURES))
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()
    from src.pdf_pages import repair_pages            # imported here: pdf_pages imports ingest_common, as this module does
    changed = [n for n, (page, repaired) in enumerate(zip(pages, repair_pages(raw, pages)), 1) if page != repaired]
    if changed:
        raise ValueError(f"PDF page(s) {', '.join(str(n) for n in changed)} have a doubled text layer or two panels side by side "
                         "that this reader would publish unrepaired: make the entry a stub")
    from src.pdf_ligatures import check_ligature_glyphs
    check_ligature_glyphs(raw, ligature_glyphs)
    return pages


def pdftohtml_xml(raw: bytes, zoom: float | None = None) -> str:
    """`pdftohtml -xml`: every piece of text with its position and font. `zoom=1` makes the units points (poppler's default
    is 1.5)."""
    with tempfile.TemporaryDirectory() as tmp:                 # pdftohtml cannot read standard input
        pdf = Path(tmp) / "plan.pdf"
        pdf.write_bytes(raw)
        return tool_text(subprocess.run(["pdftohtml", "-xml", "-i", *(["-zoom", str(zoom)] if zoom else []), "-stdout", str(pdf)],
                              capture_output=True, check=True).stdout, "pdftohtml")


class Element(NamedTuple):
    """One piece of text of a `pdftohtml -xml` page: its place, its font id, its markup (`<b>`, `<i>`) and its text."""
    page: int
    top: int
    left: int
    width: int
    height: int
    font: str
    inner: str
    text: str


def elements(xml: str) -> list[Element]:
    """Every `<text>` of the XML, in document order, with the number of its page."""
    out, page = [], 0
    for m in re.finditer(r'<page number="(\d+)"|<text ([^>]*)>(.*?)</text>', xml, flags=re.S):
        if m.group(1):
            page = int(m.group(1))
            continue
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(2)))
        out.append(Element(page, int(a["top"]), int(a["left"]), int(a.get("width", 0)), int(a.get("height", 0)),
                           a.get("font", ""), m.group(3), html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(3)))))
    return out


def fontspecs(xml: str) -> dict[str, dict]:
    """{font id: {family, color}} for every font the XML declares."""
    return {m.group(1): {"family": (re.search(r'family="([^"]*)"', m.group(2)) or [None, ""])[1],
                         "color": (re.search(r'color="([^"]*)"', m.group(2)) or [None, ""])[1]}
            for m in re.finditer(r'<fontspec id="(\d+)"([^>]*)/?>', xml)}


def flagged_lines_at(page_elements: list[Element], flagged, tolerance: int = 4, only_flagged: bool = False) -> list[tuple[int, str]]:
    """The visual lines of one page that have an element for which `flagged(element)` is true, in the order their first
    flagged element appears, each as `(top of that element, text)`: the line's text is every element of the page within
    `tolerance` points of that element's top, left to right (only the flagged ones when `only_flagged`: an element of the
    state's own text printed on the same line is not part of the prompt). A line is read once, however many flagged
    elements it has."""
    out, seen = [], []
    for e in page_elements:
        if not flagged(e) or any(abs(e.top - t) <= tolerance for t in seen):
            continue
        seen.append(e.top)
        parts = [x for x in sorted(page_elements, key=lambda x: x.left)
                 if abs(x.top - e.top) <= tolerance and (flagged(x) or not only_flagged)]
        out.append((e.top, " ".join(" ".join(x.text for x in parts).split())))
    return out


def flagged_lines(page_elements: list[Element], flagged, tolerance: int = 4, only_flagged: bool = False) -> list[str]:
    """`flagged_lines_at` without the tops: the text of each visual line with a flagged element."""
    return [text for _, text in flagged_lines_at(page_elements, flagged, tolerance, only_flagged)]


def remove_prompt_lines(pages: list[str], prompts, ordered: bool = False) -> list[str]:
    """`pages` with the printed line whose key is each of `keys` removed, for each `(page, keys)` of `prompts` (page
    numbers from 1). A prompt line the layout text does not print is an error: the PDF's layout changed, and the Guide's
    wording would stay in the document. With `ordered`, each key is searched for from where the one before was found."""
    for number, keys in prompts:
        lines = pages[number - 1].split("\n")
        at = 0
        for k in keys:
            found = next((i for i in range(at if ordered else 0, len(lines)) if key(lines[i]) == k), None)
            if found is None:
                raise ValueError(f"prompt line {k[:50]!r} (page {number}) is not found in the layout text: the PDF's "
                                 f"layout changed, and the Guide's wording would stay in the document")
            del lines[found]
            at = found
        pages[number - 1] = "\n".join(lines)
    return pages


def cut_between(text: str, section_start: str, section_end_before: str, end_of_file: str | None = None) -> tuple[int, int]:
    """Where a block of printed text begins and ends: the offsets of the first `section_start` and of the first
    `section_end_before` after it (`end_of_file`, the state's spelling of "no marker follows", runs the cut to the last
    character). A marker that is not printed is an error, so a cut is never a guess."""
    start = text.find(section_start)
    if start < 0:
        raise ValueError(f"section_start {section_start!r} is not printed in the PDF")
    if end_of_file is not None and section_end_before == end_of_file:
        return start, len(text)
    stop = text.find(section_end_before, start + len(section_start))
    if stop < 0:
        raise ValueError(f"section_end_before {section_end_before!r} is not printed after the section start "
                         f"{section_start!r}")
    return start, stop


def cut_lines(lines: list[str], slice_: dict, end_of_file: str | None = None, what: str = "PDF") -> tuple[int, int]:
    """Where a block of printed lines begins and ends, as indexes of `lines`: the first line that begins the run of
    lines `slice_["section_start"]` prints and the first line of the run `slice_["section_end_before"]` prints after
    it. A marker is one or more whole printed lines (blank lines between them, spacing and case ignored), so a
    table-of-contents row that only begins with the same words is not a heading. `end_of_file` as the end runs the cut
    to the last line. `what` names the file kind in a refusal ("PDF", "Word file")."""
    used = [i for i, line in enumerate(lines) if line.strip()]
    squashed = [_squash(lines[i]) for i in used]

    def find(marker: str, begin: int) -> int | None:
        want = [_squash(m) for m in marker.split("\n") if m.strip()]
        return next((i for i in range(begin, len(squashed) - len(want) + 1) if squashed[i:i + len(want)] == want), None)

    a = find(slice_["section_start"], 0)
    if a is None:
        raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the {what}")
    if end_of_file is not None and slice_["section_end_before"] == end_of_file:
        return used[a], len(lines)
    b = find(slice_["section_end_before"], a + len([m for m in slice_["section_start"].split("\n") if m.strip()]))
    if b is None:
        raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section start "
                         f"{slice_['section_start']!r}")
    return used[a], used[b]


def font_sizes(xml: str) -> dict[str, int]:
    """{font id: size in points} for every font the XML declares."""
    return {m.group(1): int(m.group(2)) for m in re.finditer(r'<fontspec id="(\d+)"[^>]*? size="(\d+)"', xml)}


def heading_type(xml: str, points: int):
    """The test for the type a plan sets its own headings in: a non-empty element whose font is `points` or larger."""
    sizes = font_sizes(xml)
    return lambda e: sizes.get(e.font, 0) >= points and bool(e.text.strip())


# ---- heading lines that carry the Plan Guide's wording --------------------------------------------------------------
# Some plans set a clause of the Guide's prompt in the type they set their own headings in, behind the plan's own label
# (New York: `B3a ii. will not be discriminated against ... special population;`). The reader removes whole prompt lines, so
# it cannot take the Guide's words out of such a line without taking the plan's label with them.
# OWNER DECISION 2026-12-09 ("Keep the plan", the supervisor's reading of a short answer to "keep, strip, or leave as stubs"):
# a block that is held back only for such heading lines is held as a document, the heading lines kept exactly as the state
# published them. This is the one switch: False refuses a block that holds any such line (it becomes a stub again). The switch is
# read by the state module (today only `src/states/new-york.py` `check_identity`); `heading_guide_lines` itself never reads it.
HEADING_LINES_KEPT = True

# the plan's own label ahead of the clause: a part and number (`B3`, `C2b`, `D3 b`), then an optional roman item or range
# (`i.`, `ii.`, `i-vii`); a full stop may follow with or without a space
_STATE_LABEL = re.compile(r"^[A-D]\d{1,2}(?: ?[a-z](?![a-z]))?\.?[ \t]*(?:(?:[ivx]+)(?:-[ivx]+)?\.?(?=\s))?[ \t]*")
# the Guide's clauses close with a semicolon, a dash or the citation of the section of Perkins V; a title closes with none of them
_CLAUSE_END = re.compile(r"(?:[;\u2014]|\(Section [^)]*(?:\([^)]*\))*[^)]*of Perkins V\))\s*$")
_MIN_CLAUSE_WORDS = 4
_RUN_PITCH = 30        # a heading's next printed line is this many points below the one before, at most


def heading_guide_lines(page_elements: list[Element], heading, tolerance: int = 4) -> list[list[str]]:
    """The plan's heading lines of one page that carry the Plan Guide's wording (H, see HEADING_LINES_KEPT), each as the run of
    printed lines it wraps over. `heading(element)` is the state's test for the type its own headings are set in. A run opens
    with the state's own label, and the words after the label are a clause: at least four words, closing with a semicolon, a
    dash or a section citation. A title that opens with a label (`B3a iii-iv Special population programming`) closes with none
    of those, and a prompt in body type is not set in the heading type: neither is one. The state's rule for which body lines are
    prompts stays its own."""
    lines = sorted(flagged_lines_at(page_elements, heading, tolerance, only_flagged=True))
    runs: list[list[tuple[int, str]]] = []
    for top, text in lines:
        if runs and top - runs[-1][-1][0] <= _RUN_PITCH:
            runs[-1].append((top, text))
        else:
            runs.append([(top, text)])
    found = []
    for run in runs:
        first = run[0][1]
        if not (m := _STATE_LABEL.match(first)):
            continue
        # a label-less line after the first belongs to the run only while the clause is still open
        used = []
        for _, text in run:
            used.append(text)
            if _CLAUSE_END.search(text):
                break
        clause = " ".join(used)[m.end():]
        if len(clause.split()) >= _MIN_CLAUSE_WORDS and _CLAUSE_END.search(clause):
            found.append(used)
    return found


def by_page(els: list[Element]) -> dict[int, list[Element]]:
    """The elements grouped by page number, pages in ascending order, each page's elements in document order."""
    pages: dict[int, list[Element]] = {}
    for e in els:
        pages.setdefault(e.page, []).append(e)
    return dict(sorted(pages.items()))
