"""Illinois: the Perkins V state plan (ISBE's one PDF, cut at the Plan Guide's blocks) and the plan's appendices file
(one PDF, cut at the appendix title pages), with the identity checks and notes for them. Everything else Illinois seeds
is a whole PDF, which the shared reader handles (`ingest_common`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import html as html_mod
import re
import subprocess
import tempfile
from pathlib import Path

from src.ingest_common import _LIGATURES

_PLAN_FILE = "Illinois Perkins V State Plan"
END_OF_FILE = "[end of the file]"      # a slice's section_end_before for a block that runs to the last page


def _pages(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them (ligature glyphs written as their letters)."""
    text = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True,
                          check=True).stdout.decode("utf-8", "replace").translate(str.maketrans(_LIGATURES))
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()
    return pages


# ISBE's PDF prints the federal Plan Guide's prompts in italic (TimesNewRomanPS-ItalicMT, not bold) above each of the
# state's answers; the state's own "Activity" lines are bold italic. A line of the page whose every element is italic
# and not bold is a prompt line. The prompt wording is left out of every cut (docs/spec.md, Perkins plans 2).
# A list marker (a bullet glyph, `o`, `1.`, `(a)`) is set in the body font even where the item is a prompt's.
_MARKER = re.compile(r"[^\w\s]{1,3}|o|\(?[a-z]{1,3}[.)]|\(?\d{1,2}[.)]|\([ivx]{1,4}\)")


def _key(line: str) -> str:
    """A line's letters and digits, for matching the same line read by pdftotext and by pdftohtml."""
    return re.sub(r"\W+", "", line.translate(str.maketrans(_LIGATURES))).casefold()


def _prompt_lines(raw: bytes) -> list[tuple[int, list[str]]]:
    """(page, keys) for every visual line of the page whose elements are all italic and none bold."""
    with tempfile.TemporaryDirectory() as tmp:                 # pdftohtml cannot read standard input
        pdf = Path(tmp) / "plan.pdf"
        pdf.write_bytes(raw)
        xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], capture_output=True,
                             check=True).stdout.decode("utf-8", "replace")
    out, page, elements = [], 0, {}

    def flush():
        """Two kinds of prompt. (1) A cluster of italic lines with no line of the state's own text between them,
        which cites a Guide item (`State Plan Guide II.A.1.`): italic lines that cite none (the state's own bulleted
        indicator definitions) are the state's text and stay. (2) Two prompts are set in the body font: the paragraph
        (consecutive lines at one left edge) that ends in a Guide citation."""
        lines = []          # (top, left edge of the words, line, key, every word italic, starts a bulleted item)
        pending = None      # top of a marker the page sets a few points above its item's line
        for top in sorted(elements):
            cells = [c for c in elements[top] if c[1].strip()]
            words = [c for c in cells if not _MARKER.fullmatch(c[1].strip())]
            if not words:
                pending = top if cells else pending
                continue
            line = " ".join(" ".join(c[1] for c in sorted(cells)).split())
            marked = len(words) < len(cells) or (pending is not None and top - pending <= 8)
            pending = None
            lines.append((top, min(c[0] for c in words), line, _key(line), all(c[2] for c in words), marked))
        keys, cluster = [], []

        def close():
            if re.search(r"Guide\s+II\b", " ".join(line for line, _ in cluster)):
                keys.extend(key for _, key in cluster)
            cluster.clear()

        for top, left, line, key, italic, _ in lines:
            if italic and key:
                cluster.append((line, key))
            else:
                close()
        close()
        for n, (top, left, line, key, italic, marked) in enumerate(lines):
            if italic or key in keys or not re.search(r"\(State Plan\s+Guide\s+II\b.*\)\W*$|\(State Plan$", line):
                continue
            para = [key]
            for pt, pl, pline, pkey, pitalic, pmarked in reversed(lines[:n] if not marked else []):
                if pitalic or pkey in keys or abs(pl - left) > 3 or top - pt > 23:
                    break
                para.append(pkey)
                top = pt
                if pmarked:                                # the first line of a bulleted item
                    break
            keys.extend(para)
        if keys:
            out.append((page, keys))
        elements.clear()

    for m in re.finditer(r'<page number="(\d+)"|<text top="(\d+)" left="(\d+)"[^>]*>(.*?)</text>', xml, flags=re.S):
        if m.group(1):
            flush()
            page = int(m.group(1))
            continue
        top, left, inner = int(m.group(2)), int(m.group(3)), m.group(4)
        text = html_mod.unescape(re.sub(r"<[^>]+>", "", inner))
        at = next((t for t in elements if abs(t - top) <= 4), top)
        elements.setdefault(at, []).append((left, text, "<i>" in inner and "<b>" not in inner))
    flush()
    return out


def _without_prompts(raw: bytes, pages: list[str]) -> list[str]:
    for number, keys in _prompt_lines(raw):
        lines = pages[number - 1].split("\n")
        for key in keys:
            at = next((i for i, l in enumerate(lines) if _key(l) == key), None)
            if at is None:
                raise ValueError(f"prompt line {key[:50]!r} (page {number}) is not found in the layout text: the "
                                 f"PDF's layout changed, and the Guide's wording would stay in the document")
            del lines[at]
        pages[number - 1] = "\n".join(lines)
    if left := [" ".join(l.split()) for page in pages for l in page.split("\n") if re.search(r"Guide\s+II\b", l)]:
        raise ValueError(f"the Plan Guide's citation {left[0][:60]!r} is still printed after the prompts were taken out "
                         f"({len(left)} line(s)): the PDF's styling changed, and the Guide's wording would stay in the document")
    return pages


def _cut(pages: list[str], slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it
    (both printed lines of `pdftotext -layout`, which may span two lines), or to the end of the file when the end is
    END_OF_FILE. Trailing space and runs of blank lines are treated as the shared PDF reader treats them. A page of the
    cut that has no text layer is refused: the text would silently lack it (the pages outside the cut may be scans)."""
    clean = ["\n".join(line.rstrip() for line in page.split("\n")) for page in pages]
    text = "\n".join(clean)
    starts = [sum(len(p) + 1 for p in clean[:i]) for i in range(len(clean))]      # offset of each page in `text`
    start = text.find(slice_["section_start"])
    if start < 0:
        raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the PDF")
    if slice_["section_end_before"] == END_OF_FILE:
        stop = len(text)
    else:
        stop = text.find(slice_["section_end_before"], start + len(slice_["section_start"]))
        if stop < 0:
            raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the "
                             f"section start {slice_['section_start']!r}")
    first = max(i for i, at in enumerate(starts) if at <= start)
    last = max(i for i, at in enumerate(starts) if at <= max(stop - 1, start))
    if empty := [i + 1 for i in range(first, last + 1) if not clean[i].split()]:
        raise ValueError(f"PDF page(s) {', '.join(map(str, empty))} of the cut have no text layer (a scan): needs OCR, "
                         f"make the entry a stub")
    return re.sub(r"\n{3,}", "\n\n", text[start:stop]).strip("\n") + "\n"


_APPENDIX_TITLE = re.compile(r"^Appendix [A-R]: ", flags=re.M)


def _kind(pages: list[str]) -> str:
    """Which of ISBE's two files this is: `plan` (it prints its title on its first page) or `appendices` (it prints
    appendix title pages). Anything else is refused: an HTTP 200 is not proof."""
    if _PLAN_FILE in " ".join(pages[0].split()):
        return "plan"
    if _APPENDIX_TITLE.search("\n".join(pages)):
        return "appendices"
    raise ValueError(f"PDF is not the Illinois Perkins V state plan or its appendices: {_PLAN_FILE!r} is not on its "
                     f"first page and it prints no appendix title page")


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and slice_ and doc_type in ("perkins_plan", "procedure"):
        pages = _pages(raw)
        if _kind(pages) == "plan":
            pages = _without_prompts(raw, pages)
        return _cut(pages, slice_)
    return None


def check_identity(src, text, what_is):
    """A slice is the cited block when the cut opens on the seed entry's `identity_text` (the heading the file prints
    there). A whole file is checked by the shared reader (title or identity_text printed anywhere in it)."""
    if src.get("slice"):
        want = " ".join((src.get("identity_text") or src["title"]).split()).casefold()
        if not " ".join(text.split()).casefold().startswith(want):
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the cut does not open on "
                             f"{(src.get('identity_text') or src['title'])!r} (it opens {' '.join(text.split())[:60]!r})")
        return True
    return False


_MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
_UPDATED = re.compile(r"\bUpdated (\d{1,2}/\d{1,2}/\d{2,4})\b")
_MONTH_YEAR = re.compile(rf"^[ \t]*((?:{_MONTHS}) 20\d\d)[ \t]*$", flags=re.M)
_PLAN_TERM = re.compile(r"\(July 1, 2024-June 30, 2028\)")
_MATRIX_YEAR = re.compile(r"Career Program \((\d{4}-\d{4})\)")


def source_version(text, doc_type, fmt):
    """The edition label a file prints, as printed: an `Updated m/d/yy` line, else a month and year on a line of its own
    (the title page's), else the plan's own term `(July 1, 2024-June 30, 2028)` on its title page. A file that prints
    none has none."""
    if m := _UPDATED.search(text):
        return f"Updated {m.group(1)}"
    if m := _MONTH_YEAR.search(text):
        return m.group(1)
    if doc_type == "perkins_plan" and (m := _PLAN_TERM.search(" ".join(text.split()))):
        return m.group(0)[1:-1]
    return None


def extra_notes(src, fmt, text, eff, version):
    sl = src.get("slice")
    if not sl:
        if "/SY25-" in src["url"] and (m := _MATRIX_YEAR.search(text)) and m.group(1) != "2024-2025":
            return (f" ISBE serves this file at its SY 2025 address, but the file prints the {m.group(1)} program year "
                    f"on its pages ({version}), not 2024-2025.")
        return ""
    mark = lambda m: " ".join(m.split())
    end = ("to the last page of the file" if sl["section_end_before"] == END_OF_FILE
           else f"to the line before the first printed '{mark(sl['section_end_before'])}'")
    cut = (f" ISBE posts this as part of one PDF; this document is the lines from the first printed "
           f"'{mark(sl['section_start'])}' {end}.")
    if fmt == "pdf" and src["doc_type"] == "perkins_plan" and "Appendix" not in sl["section_start"]:
        cut += (" The federal Plan Guide's prompt wording, which the PDF sets in italics above each of the state's answers "
                "(two prompts elsewhere in the file are set in the body font and end in their citation; they are left out too), "
                "is left out line by line (docs/spec.md, Perkins plans 2); the state's own italic sub-headings and bulleted "
                "definitions stay.")
    return cut
