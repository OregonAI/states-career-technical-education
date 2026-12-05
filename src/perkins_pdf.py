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

from src.ingest_common import _LIGATURES, _squash


def key(line: str) -> str:
    """A line's letters and digits, for matching the same line read by pdftotext and by pdftohtml."""
    return re.sub(r"\W+", "", line.translate(str.maketrans(_LIGATURES))).casefold()


def layout_pages(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, ligature glyphs written as their letters; the empty string
    after the last form feed is not a page."""
    text = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True,
                          check=True).stdout.decode("utf-8", "replace").translate(str.maketrans(_LIGATURES))
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()
    return pages


def pdftohtml_xml(raw: bytes) -> str:
    """`pdftohtml -xml`: every piece of text with its position and font."""
    with tempfile.TemporaryDirectory() as tmp:                 # pdftohtml cannot read standard input
        pdf = Path(tmp) / "plan.pdf"
        pdf.write_bytes(raw)
        return subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], capture_output=True,
                              check=True).stdout.decode("utf-8", "replace")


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


def flagged_lines(page_elements: list[Element], flagged, tolerance: int = 4, only_flagged: bool = False) -> list[str]:
    """The visual lines of one page that have an element for which `flagged(element)` is true, in the order their first
    flagged element appears: the line's text is every element of the page within `tolerance` points of that element's top,
    left to right (only the flagged ones when `only_flagged`: an element of the state's own text printed on the same line
    is not part of the prompt). A line is read once, however many flagged elements it has."""
    out, seen = [], []
    for e in page_elements:
        if not flagged(e) or any(abs(e.top - t) <= tolerance for t in seen):
            continue
        seen.append(e.top)
        parts = [x for x in sorted(page_elements, key=lambda x: x.left)
                 if abs(x.top - e.top) <= tolerance and (flagged(x) or not only_flagged)]
        out.append(" ".join(" ".join(x.text for x in parts).split()))
    return out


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


def by_page(els: list[Element]) -> dict[int, list[Element]]:
    """The elements grouped by page number, pages in ascending order, each page's elements in document order."""
    pages: dict[int, list[Element]] = {}
    for e in els:
        pages.setdefault(e.page, []).append(e)
    return dict(sorted(pages.items()))
