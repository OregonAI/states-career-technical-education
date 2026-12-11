"""Pages of a PDF that `pdftotext -layout` cannot read in order, and how they are read instead (issue #103).

Two defects are repaired here, each only where the file itself shows it and each checked before it is trusted. When a page
shows the defect but the check is not met, the PDF is refused (`ValueError`) so the source stays a stub; a page that shows
neither defect is left exactly as `pdftotext -layout` printed it, so no other document changes.

1. A doubled text layer: a second copy of a line of text, drawn over the first in a font whose opacity is 0 (`pdftohtml -xml`
   reports `opacity="0.000000"` for the font). `pdftotext` reads both, offset, so every word comes out twice and mixed
   ("Thisisis the thePrevious"). The rule: an invisible text element is the second copy only when the visible text elements
   inside its box spell, letter for letter (letters and digits, case ignored), the same text. Only then are both read as the
   visible copy, one line per invisible element, in the words the visible copy prints (curly quotes and dashes stay as the
   visible layer has them). An invisible element with no visible twin is not a copy: when it is on a page with no twin at
   all (a scan's recognised text, the only text there is) the page is left alone, and when it is on a page that also has
   twins the page is refused.
2. Side-by-side panels (two-column pages): see `_panel_bands`.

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


class _Word(NamedTuple):
    x0: float
    y0: float
    x1: float
    y1: float
    text: str


def _bbox_pages(raw: bytes) -> list[tuple[float, list[_Word]]]:
    """(page width, words with their boxes in points, y down) of every page, from `pdftotext -bbox`."""
    out = subprocess.run(["pdftotext", "-bbox", "-", "-"], input=raw, capture_output=True,
                         check=True).stdout.decode("utf-8", "replace")
    pages: list[tuple[float, list[_Word]]] = []
    for m in re.finditer(r'<page width="([\d.]+)"|<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', out):
        if m.group(1):
            pages.append((float(m.group(1)), []))
        else:
            pages[-1][1].append(_Word(float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5)),
                                      html_mod.unescape(m.group(6))))
    return pages


GUTTER_MIN = 8.0        # points of free vertical strip between two panels
PANEL_LINES_MIN = 6     # lines each panel of a band must have
HEADER_APART = 8.0      # points: the repeated header of the two panels is this close in height, or it is a coincidence
ALIGNED = 1.0           # points: two lines this close share a baseline
MAX_ALIGNED = 0.25      # at most this share of the shorter panel's lines may share a baseline with the other panel
_LINE_TOLERANCE = 3.0   # points: words whose centres are this close are on one line


class _Panels(NamedTuple):
    top: float
    bottom: float
    left: float            # the strip's left edge in points: the page's left edge
    middle: float          # the middle of the gutter
    right: float


def _lines(words: list[_Word]) -> list[list[_Word]]:
    """Words grouped into lines by the height of their centres, top to bottom."""
    out: list[list[_Word]] = []
    for w in sorted(words, key=lambda w: (w.y0 + w.y1) / 2):
        c = (w.y0 + w.y1) / 2
        if out and abs(c - sum((v.y0 + v.y1) / 2 for v in out[-1]) / len(out[-1])) <= _LINE_TOLERANCE:
            out[-1].append(w)
        else:
            out.append([w])
    return out


def _panel_bands(width: float, words: list[_Word]) -> list[_Panels]:
    """The strips of a page that are two panels side by side, [] when it has none.

    The rule, all of which must hold for a strip. (1) Gutter: pick a vertical line x in the middle half of the page that at
    most 3 words plus 5% of the page's lines touch (the full-width heading lines and notes: each has one word on the
    line). Those words cut the page's height into stretches, and a stretch is a candidate strip. In it, no word touches x,
    and the free space around x between the strip's own words is at least GUTTER_MIN points wide: that is the gutter. A
    full-width heading above or a note below is in no strip and is read across the page. (2) Each side of the gutter has at
    least PANEL_LINES_MIN lines in the strip. (3) The panels repeat a header: one of the first two lines of the left panel
    has the same words (at least two DISTINCT words: a header of one word repeated, "Column Column Column", is a table's) as one of the first two lines of the right panel, no more than HEADER_APART points higher or lower (`CIP Code | Program Title` twice). Rule 3 is what
    tells two panels of one list from one table whose rows run across the page (a row's left cell and its right cell are
    related, and reading the left column first would separate them): a strip with no repeated header is not split. (4) The
    panels are independent: each is at least a quarter of the page wide, and at most MAX_ALIGNED of the shorter panel's lines
    sit on a baseline of the other panel (ALIGNED points). A table, a contents list with its page numbers and columns
    set on one baseline grid all share baselines row by row; two lists set independently (here 15.9 and 20.2 points apart)
    do not. Columns of running text that share one leading are therefore not split: that source stays a stub. Where
    several x give strips that overlap, the one with the most words in it is the page's."""
    if len(words) < 2 * PANEL_LINES_MIN:
        return []
    lo, hi = int(width * 0.25), int(width * 0.75)
    allowed = 3 + 0.05 * len(_lines(words))
    found: dict[tuple[float, float, float, float], tuple[int, _Panels]] = {}
    covered = [0] * (hi + 2)                 # covered[x]: words that touch the vertical line x (one point resolution)
    for w in words:
        for x in range(max(lo, int(w.x0 - 0.5) + 1), min(hi, int(w.x1 + 0.5)) + 1):
            if w.x0 < x + 0.5 and w.x1 > x - 0.5:
                covered[x] += 1
    for x in range(lo, hi + 1):
        if covered[x] > allowed:
            continue
        crossing = sorted((w for w in words if w.x0 < x + 0.5 and w.x1 > x - 0.5), key=lambda w: w.y0)
        stretches, y = [], 0.0
        for w in crossing:
            if w.y0 > y:
                stretches.append((y, w.y0))
            y = max(y, w.y1)
        stretches.append((y, 1_000_000.0))
        for top, bottom in stretches:
            inside = [w for w in words if w.y0 >= top and w.y1 <= bottom and w not in crossing]
            if len(inside) < 2 * PANEL_LINES_MIN:
                continue
            a = max([w.x1 for w in inside if w.x1 <= x] or [0.0])
            b = min([w.x0 for w in inside if w.x0 >= x] or [width])
            if b - a < GUTTER_MIN or any(w.x0 < b and w.x1 > a for w in inside):
                continue
            left = [w for w in inside if w.x1 <= a]
            right = [w for w in inside if w.x0 >= b]
            if len(_lines(left)) < PANEL_LINES_MIN or len(_lines(right)) < PANEL_LINES_MIN:
                continue
            head = lambda side: [([_key(w.text) for w in sorted(line, key=lambda w: w.x0)], sum(w.y0 for w in line) / len(line))
                                 for line in _lines(side)[:2]]
            if not any(len(set(h)) >= 2 and any(h == g and abs(y - z) <= HEADER_APART for g, z in head(right))
                       for h, y in head(left)):
                continue
            if min(max(w.x1 for w in side) - min(w.x0 for w in side) for side in (left, right)) < 0.25 * width:
                continue
            centre = lambda line: sum((w.y0 + w.y1) / 2 for w in line) / len(line)
            ys = sorted((centre(line) for line in _lines(left))), sorted((centre(line) for line in _lines(right)))
            few, many = sorted(ys, key=len)
            if sum(1 for y in few if any(abs(y - z) <= ALIGNED for z in many)) > MAX_ALIGNED * len(few):
                continue
            y0, y1 = min(w.y0 for w in inside), max(w.y1 for w in inside)
            above = max([w.y1 for w in words if w.y1 <= top + 0.001] or [0.0])
            below = min([w.y0 for w in words if w.y0 >= bottom - 0.001] or [y1 + 2 * _EDGE])
            found[(top, bottom, a, b)] = len(inside), _Panels((above + y0) / 2 if above else 0.0, (y1 + below) / 2, 0.0, (a + b) / 2, width)
    chosen: list[_Panels] = []
    for (_, _, a, b), (count, panel) in sorted(found.items(), key=lambda kv: (-kv[1][0], kv[0][2] - kv[0][3])):
        if all(panel.bottom <= c.top or panel.top >= c.bottom for c in chosen):
            chosen.append(panel)
    return sorted(chosen, key=lambda c: c.top)


def repair_pages(raw: bytes, pages: list[str]) -> list[str]:
    """`pages` are the pages of `pdftotext -layout` (ligatures already written as letters). Returns them with each page
    that has a doubled layer or two panels rewritten as its bands; every other page is the same string. Raises ValueError
    for a page whose repair is not certain."""
    try:
        xml_pages = _xml_pages(raw)
        bbox_pages = _bbox_pages(raw)
    except subprocess.CalledProcessError:       # a file poppler's other tools cannot open: read as pdftotext -layout read it
        return pages
    result = list(pages)
    for n, elements in enumerate(xml_pages, 1):
        bands = _doubled_bands(elements)
        width, words = bbox_pages[n - 1] if n <= len(bbox_pages) else (0.0, [])
        panels = _panel_bands(width, words) if not bands else []
        if not bands and not panels:
            continue
        if len(xml_pages) != len(pages) or len(bbox_pages) != len(pages):
            raise ValueError(f"the PDF has {len(xml_pages)} pages for pdftohtml, {len(bbox_pages)} for the word boxes and "
                             f"{len(pages)} for pdftotext: a page cannot be matched to its text, make the entry a stub")
        # items: (top, bottom, kind, payload) in page order
        items = [(b.top, b.bottom, "lines", b.lines) for b in bands] + [(p.top, p.bottom, "panels", p) for p in panels]
        items.sort(key=lambda i: i[0])
        if any(items[i][1] > items[i + 1][0] for i in range(len(items) - 1)):
            raise ValueError(f"page {n}: two defects overlap, make the entry a stub")
        segments: list[str] = []
        y = 0.0
        for top, bottom, kind, payload in items + [(1_000_000.0, 1_000_000.0, "end", None)]:
            if top > y and (seg := _crop(raw, n, y, top, 0.0, width)):
                segments.append(seg)
            if kind == "lines":
                segments.append("\n".join(payload))
            elif kind == "panels":
                for x0, x1 in ((payload.left, payload.middle), (payload.middle, payload.right)):
                    if seg := _crop(raw, n, top, bottom, x0, x1):
                        segments.append(seg)
            y = bottom
        repaired = "\n".join(segments) + "\n"
        ghost_letters = _letters("".join(e.text for e in elements if e.invisible)) if bands else Counter()
        if _letters(repaired) != _letters(pages[n - 1]) - ghost_letters:
            raise ValueError(f"page {n}: the letters of the repaired page are not those of the page as pdftotext read it"
                             f"{', less the invisible copy' if bands else ''}: make the entry a stub")
        result[n - 1] = repaired
    return result
