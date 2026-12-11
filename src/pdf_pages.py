"""Pages of a PDF that `pdftotext -layout` cannot read in order, and how they are read instead (issue #103).

The defect repaired here is read only where the file itself shows it, and is checked before it is trusted. When a page
shows the defect but the check is not met, the PDF is refused (`ValueError`) so the source stays a stub; a page that shows
neither defect is left exactly as `pdftotext -layout` printed it, so no other document changes.

A doubled text layer: a second copy of a line of text, drawn over the first in a font whose opacity is 0 (`pdftohtml -xml`
   reports `opacity="0.000000"` for the font). `pdftotext` reads both, offset, so every word comes out twice and mixed
   ("Thisisis the thePrevious"). The rule: an invisible text element is the second copy only when the visible text elements
   inside its box spell, letter for letter (letters and digits, case ignored), the same text. Only then are both read as the
   visible copy, one line per invisible element, in the words the visible copy prints (curly quotes and dashes stay as the
   visible layer has them). An invisible element with no visible twin is not a copy: when it is on a page with no twin at
   all (a scan's recognised text, the only text there is) the page is left alone, and when it is on a page that also has
   twins the page is refused.

A page is rewritten as bands from top to bottom. A band that is neither defect is `pdftotext -layout` over that strip of the
page (`-x -y -W -H`; a character belongs to a strip by its baseline, so every strip edge is put where no text is). The result
is checked against the page as `pdftotext -layout` read it: every letter and digit of the page is in the result, no more
and no fewer, except the invisible copies. Needs poppler-utils (`pdftotext`, `pdftohtml`)."""
from __future__ import annotations

import html as html_mod
import re
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from typing import NamedTuple

from src.ingest_common import _LIGATURES

_EDGE = 1.0           # points added to each side of a band so that the whole line is inside it
_TWIN_SLACK = 3.0     # points a visible element may stick out of the invisible element's box and still be its twin


def _key(text: str) -> str:
    """Letters and digits only, case ignored: what "the same text" means for a visible line and its invisible copy."""
    return re.sub(r"[\W_]+", "", text.translate(str.maketrans(_LIGATURES))).casefold()


def _letters(text: str) -> Counter:
    return Counter(_key(text))


class Element(NamedTuple):
    """One text element of `pdftohtml -xml -zoom 1` (so its units are points, y down): a run of one line in one font."""
    top: float
    left: float
    width: float
    height: float
    text: str
    invisible: bool

    @property
    def bottom(self) -> float:
        return self.top + self.height

    @property
    def right(self) -> float:
        return self.left + self.width


def _xml_pages(raw: bytes) -> list[list[Element]]:
    """The text elements of every page. A font is invisible when its fontspec has an opacity of 0."""
    with tempfile.TemporaryDirectory() as tmp:               # pdftohtml cannot read standard input
        pdf = Path(tmp) / "in.pdf"
        pdf.write_bytes(raw)
        xml = subprocess.run(["pdftohtml", "-xml", "-i", "-zoom", "1", "-stdout", str(pdf)], capture_output=True,
                             check=True).stdout.decode("utf-8", "replace")
    pages: list[list[Element]] = []
    invisible: set[str] = set()
    for m in re.finditer(r'<page number="\d+"|<fontspec ([^>]*)/?>|<text ([^>]*)>(.*?)</text>', xml, flags=re.S):
        if m.group(0).startswith("<page"):
            pages.append([])             # font ids are the document's: a page uses the fontspecs of an earlier page
        elif m.group(1) is not None:
            a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
            if "opacity" in a and float(a["opacity"]) == 0.0:
                invisible.add(a["id"])
            else:
                invisible.discard(a["id"])
        else:
            a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(2)))
            text = html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(3)))
            pages[-1].append(Element(float(a["top"]), float(a["left"]), float(a["width"]), float(a["height"]), text,
                                     a.get("font") in invisible))
    return pages


def _join(pieces: list[Element]) -> str:
    """The pieces of one line, left to right, as the visible layer prints them: a space where a piece ends or begins with
    one, or where there is a gap between two pieces."""
    out = ""
    last = None
    for p in sorted(pieces, key=lambda e: e.left):
        if last is not None and not out.endswith(" ") and not p.text.startswith(" ") and p.left - last.right >= 2.0:
            out += " "
        out += p.text
        last = p
    return " ".join(out.split())


class _Band(NamedTuple):
    top: float
    bottom: float
    lines: list[str]          # the text of the band, one line each


def _doubled_bands(elements: list[Element]) -> list[_Band]:
    """The bands of a page whose text has an invisible second copy, [] when it has none (or only invisible text that is
    nobody's copy). Raises ValueError when the page has copies and something it cannot account for."""
    ghosts = [e for e in elements if e.invisible and _key(e.text)]
    if not ghosts:
        return []
    seen = [e for e in elements if not e.invisible and e.text.strip()]
    twins: dict[int, list[Element]] = {i: [] for i in range(len(ghosts))}
    for v in seen:
        best, best_overlap = None, 0.0
        for i, g in enumerate(ghosts):
            if v.left < g.left - _TWIN_SLACK or v.right > g.right + _TWIN_SLACK:
                continue
            overlap = min(v.bottom, g.bottom) - max(v.top, g.top)
            if overlap >= 0.5 * v.height and overlap > best_overlap:
                best, best_overlap = i, overlap
        if best is not None:
            twins[best].append(v)
    matched = [i for i, g in enumerate(ghosts) if twins[i] and _key("".join(t.text for t in sorted(twins[i], key=lambda e: e.left))) == _key(g.text)]
    if not matched:
        return []
    if len(matched) != len(ghosts):
        raise ValueError("a page has an invisible text layer that copies some of its visible lines and not others: "
                         "which text is the document's is not certain, make the entry a stub")
    spans = sorted((min(g.top, *(t.top for t in twins[i])) - _EDGE, max(g.bottom, *(t.bottom for t in twins[i])) + _EDGE, i)
                   for i, g in enumerate(ghosts))
    bands: list[list] = []
    for top, bottom, i in spans:
        if bands and top <= bands[-1][1]:
            bands[-1][1] = max(bands[-1][1], bottom)
            bands[-1][2].append(i)
        else:
            bands.append([top, bottom, [i]])
    taken = {id(t) for ts in twins.values() for t in ts}
    for v in seen:
        if id(v) not in taken and any(v.bottom > top and v.top < bottom for top, bottom, _ in bands):
            raise ValueError(f"visible text {v.text.strip()!r} lies in the strip of a doubled line and is not its copy: "
                             "its place in the page is not certain, make the entry a stub")
    out = []
    for top, bottom, members in bands:
        order = sorted(members, key=lambda i: (ghosts[i].top, ghosts[i].left))
        out.append(_Band(top, bottom, [_join(twins[i]) for i in order]))
    return out


def _crop(raw: bytes, page: int, top: float, bottom: float, left: float, right: float) -> str:
    """`pdftotext -layout` over one rectangle of one page, ligature glyphs written as their letters, no trailing space."""
    top_i, bottom_i = int(top), int(bottom) + (0 if bottom == int(bottom) else 1)
    left_i, right_i = int(left), int(right) + (0 if right == int(right) else 1)
    text = subprocess.run(["pdftotext", "-layout", "-f", str(page), "-l", str(page), "-x", str(left_i), "-y", str(top_i),
                           "-W", str(right_i - left_i), "-H", str(bottom_i - top_i), "-", "-"], input=raw,
                          capture_output=True, check=True).stdout.decode("utf-8", "replace")
    text = text.translate(str.maketrans(_LIGATURES)).replace("\f", "")
    return "\n".join(line.rstrip() for line in text.split("\n")).strip("\n")


def _page_width(raw: bytes, page: int) -> float:
    out = subprocess.run(["pdfinfo", "-f", str(page), "-l", str(page), "-"], input=raw, capture_output=True,
                         check=True).stdout.decode("utf-8", "replace")
    m = re.search(rf"Page\s+{page} size:\s+([\d.]+) x ([\d.]+)", out)
    return float(m.group(1)) if m else 0.0


def repair_pages(raw: bytes, pages: list[str]) -> list[str]:
    """`pages` are the pages of `pdftotext -layout` (ligatures already written as letters). Returns them with each page
    that has a doubled layer rewritten as its bands; every other page is the same string. Raises ValueError for a page
    whose repair is not certain."""
    try:
        xml_pages = _xml_pages(raw)
    except subprocess.CalledProcessError:       # a file poppler's other tools cannot open: read as pdftotext -layout read it
        return pages
    result = list(pages)
    for n, elements in enumerate(xml_pages, 1):
        bands = _doubled_bands(elements)
        if not bands:
            continue
        if len(xml_pages) != len(pages):
            raise ValueError(f"the PDF has {len(xml_pages)} pages for pdftohtml and {len(pages)} for pdftotext: "
                             "a page cannot be matched to its text, make the entry a stub")
        width = _page_width(raw, n) or max(e.right for e in elements)
        segments: list[str] = []
        y = 0.0
        for band in bands + [_Band(1_000_000.0, 1_000_000.0, [])]:
            if band.top > y and (seg := _crop(raw, n, y, band.top, 0.0, width)):
                segments.append(seg)
            if band.lines:
                segments.append("\n".join(band.lines))
            y = band.bottom
        repaired = "\n".join(segments) + "\n"
        ghost_letters = _letters("".join(e.text for e in elements if e.invisible))
        if _letters(repaired) != _letters(pages[n - 1]) - ghost_letters:
            raise ValueError(f"page {n}: the letters of the page read without its invisible copy are not those of the "
                             "page as pdftotext read it, less the copy: make the entry a stub")
        result[n - 1] = repaired
    return result
