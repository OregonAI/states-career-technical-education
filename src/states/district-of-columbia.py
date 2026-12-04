"""District of Columbia: the D.C. Law Library's section pages (code.dccouncil.gov), the Perkins V state plan cut from
OSSE's one PDF, and the identity checks and printed dates for them. PDFs (whole) are the shared reader's
(`ingest_common`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import html as html_mod
import re
import subprocess
import tempfile
from pathlib import Path

from src.ingest_common import _LIGATURES, _MONTHS as _MONTH_NAMES, MIN_PDF_WORDS, _squash
from src.states import UNHANDLED


def _squash_line(s: str) -> str:
    return " ".join(html_mod.unescape(s).replace("\xa0", " ").split())


# ---- the D.C. Law Library's section pages ------------------------------------------------------

_SECTION_HEAD = re.compile(r"^§ (\d+)[–-](\d+(?:\.\d+)?)\.")


def _code_parts(raw: bytes):
    page = raw.decode("utf-8")
    art = re.search(r'<article\b[^>]*>(.*?)</article>', page, flags=re.S)
    head = re.search(r"<h1\b[^>]*>(.*?)</h1>", art.group(1), flags=re.S) if art else None
    if not head or not _SECTION_HEAD.match(_squash_line(re.sub(r"<[^>]+>", "", head.group(1)))):
        raise ValueError("D.C. Code page has no section heading: the page layout changed or it is not a Code section")
    body = art.group(1)[head.end():]
    aside = re.search(r'<aside\b[^>]*class="annotations"[^>]*>', body)
    main, notes = (body[:aside.start()], body[aside.end():]) if aside else (body, "")
    text = lambda frag: _squash_line(re.sub(r"<[^>]+>", "", frag))
    paragraphs = [t for p in re.findall(r"<p\b[^>]*>(.*?)</p>", main, flags=re.S) if (t := text(p))]
    credit = re.search(r"<p\b[^>]*>(.*?)</p>", notes, flags=re.S)
    return text(head.group(1)), paragraphs, (text(credit.group(1)) if credit else "")


def code_html_to_text(raw: bytes, slice_: dict | None = None) -> str:
    """The section's heading (`<h1>`), its paragraphs (`<p>` of the article, one line each, the numbering spans
    joined to their text as printed) and the credit line, which is the first paragraph of the page's
    `annotations` block. The editors' notes after the credit (section references, effect of amendments, emergency
    and temporary legislation), the menus and the previous/next links are not the section.
    A slice (a paragraph or subsection of a long section) is the heading and the printed paragraphs from the first
    line that begins with `section_start` to the line before the first one after it that begins with
    `section_end_before`; the credit line belongs to the whole section and is left out of a slice."""
    heading, paragraphs, credit = _code_parts(raw)
    if slice_:
        starts = [i for i, l in enumerate(paragraphs) if _squash(l).startswith(_squash(slice_["section_start"]))]
        if not starts:
            raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the section")
        ends = [i for i, l in enumerate(paragraphs) if i > starts[0]
                and _squash(l).startswith(_squash(slice_["section_end_before"]))]
        if not ends:
            raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section "
                             f"start {slice_['section_start']!r}")
        return "\n".join([heading] + paragraphs[starts[0]:ends[0]]) + "\n"
    return "\n".join([heading] + paragraphs + ([credit] if credit else [])) + "\n"


_CITED_SECTION = re.compile(r"D\.C\. Code § (\d+-\d+(?:\.\d+)?)")


def _check_statute(src, text, what_is):
    """The page's heading is the section the entry cites: `§ 38–2612.` is § 38-2612 and not § 38-2612.01."""
    m = _CITED_SECTION.match(src["citation"])
    first = text.splitlines()[0] if text.strip() else ""
    printed = _SECTION_HEAD.match(first)
    if not m or not printed or f"{printed.group(1)}-{printed.group(2)}" != m.group(1):
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: its heading is {first[:60]!r}")
    return False                  # the shared check then needs the title or identity_text in the text


# ---- the Perkins V state plan: one PDF cut at the Plan Guide's blocks and the plan's appendices ----------------

# OSSE's PDF sets the federal Plan Guide's prompts (the "Describe ..." and "Provide ..." paragraphs above each of the
# state's answers in section II) in dark red (#94122e; one block on page 34 in #980000) and the state's own words in
# black or dark blue-grey. The seed entries cut the PDF at printed lines (`slice`); the prompt wording is left out of
# every cut (docs/spec.md, Perkins plans 2). The Guide's "Text Box" quotations of Perkins V are black, like the state's
# text, so they are cut by their printed heading and shape (`_drop_text_boxes`), not by colour.
_PLAN_IDENTITY = "District of Columbia Career and Technical Education State Plan"
_GUIDE_COLOURS = ("#94122e", "#980000")
END_OF_FILE = "<end of file>"


def _key(line: str) -> str:
    """A line's letters and digits, for matching the same line read by pdftotext and by pdftohtml."""
    return re.sub(r"\W+", "", line.translate(str.maketrans(_LIGATURES))).casefold()


def _prompt_lines(raw: bytes) -> list[tuple[int, list[str]]]:
    """(page, keys) for every visual line of the Plan Guide's prompts."""
    with tempfile.TemporaryDirectory() as tmp:                 # pdftohtml cannot read standard input
        pdf = Path(tmp) / "plan.pdf"
        pdf.write_bytes(raw)
        xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], capture_output=True,
                             check=True).stdout.decode("utf-8", "replace")
    return _prompt_lines_from_xml(xml)


def _prompt_lines_from_xml(xml: str) -> list[tuple[int, list[str]]]:
    """A visual line is a prompt line when any element of it is set in a Guide colour; the whole line is then keyed
    (its Guide-coloured elements within a few points of its top: an element of the state's own text printed on the same
    line, as under Text Box 4 on page 51, is not part of the prompt)."""
    guide = set()
    for m in re.finditer(r'<fontspec id="(\d+)"[^>]*color="([^"]*)"', xml):
        if m.group(2).lower() in _GUIDE_COLOURS:
            guide.add(m.group(1))
    pages: dict[int, list[tuple[int, int, bool, str]]] = {}
    page = 0
    for m in re.finditer(r'<page number="(\d+)"|<text top="(\d+)" left="(\d+)"[^>]*font="(\d+)">(.*?)</text>', xml, flags=re.S):
        if m.group(1):
            page = int(m.group(1))
            continue
        text = html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(5)))
        pages.setdefault(page, []).append((int(m.group(2)), int(m.group(3)), m.group(4) in guide and bool(text.strip()), text))
    out = []
    for number, elements in sorted(pages.items()):
        keys, seen = [], []
        for top, _, is_guide, _ in elements:
            if not is_guide or any(abs(top - t) <= 4 for t in seen):
                continue
            seen.append(top)
            line = " ".join(" ".join(t for tp, _, g, t in sorted(elements, key=lambda e: e[1]) if g and abs(tp - top) <= 4).split())
            if _key(line):
                keys.append(_key(line))
        if keys:
            out.append((number, keys))
    return out


def _raw_page(raw: bytes, number: int) -> str:
    text = subprocess.run(["pdftotext", "-raw", "-f", str(number), "-l", str(number), "-", "-"], input=raw,
                          capture_output=True, check=True).stdout.decode("utf-8", "replace")
    return text.translate(str.maketrans(_LIGATURES)).replace("\f", "")


def _plan_pages(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, with the prompt lines removed, after the checks that the
    file is the plan and has a text layer."""
    text = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True,
                          check=True).stdout.decode("utf-8", "replace").translate(str.maketrans(_LIGATURES))
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()
    if len(" ".join(pages).split()) < MIN_PDF_WORDS:
        raise ValueError("PDF has no text layer (a scan): needs OCR, make the entry a stub")
    if _squash(_PLAN_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the District of Columbia Perkins V plan: {_PLAN_IDENTITY!r} is not printed in it")
    for number, keys in _prompt_lines(raw):
        lines = pages[number - 1].split("\n")
        if any(next((i for i, l in enumerate(lines) if _key(l) == key), None) is None for key in keys):
            # A prompt printed on the same lines as a text box (PDF page 51, under Text Box 4) is interleaved with the
            # box's lines by the layout reading: that page is read in content-stream order, where the prompt is a line
            # of its own.
            lines = _raw_page(raw, number).split("\n")
        for key in keys:
            at = next((i for i, l in enumerate(lines) if _key(l) == key), None)
            if at is None:
                raise ValueError(f"prompt line {key[:50]!r} (page {number}) is not found in the layout text: the "
                                 f"PDF's layout changed, and the Guide's wording would stay in the document")
            del lines[at]
        pages[number - 1] = "\n".join(lines)
    return pages


def _find_marker(lines: list[str], marker: str, begin: int) -> int | None:
    """The index of the first line at or after `begin` where the marker's printed lines (blank lines between them
    ignored) are the lines of the text, spacing and case ignored: a whole line, so a table-of-contents row that begins
    with the same words is not a heading."""
    want = [_squash(l) for l in marker.split("\n") if l.strip()]
    for i in range(begin, len(lines)):
        if _squash(lines[i]) != want[0]:
            continue
        j, ok = i, True
        for w in want[1:]:
            j += 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j >= len(lines) or _squash(lines[j]) != w:
                ok = False
                break
        if ok:
            return i
    return None


_BOX_HEAD = re.compile(r"^Text Box \d+: \S")
_PAGE_NUMBER = re.compile(r"^page\d+of\d+$")
_RUNNING_HEADER = "districtofcolumbiacareerandtechnicaleducationstateplan|"      # the PDF letter-spaces it on most pages


def _is_furniture(line: str) -> bool:
    """The page furniture the PDF reader keeps: the page number line and the running header."""
    sq = "".join(line.split()).casefold()
    return bool(_PAGE_NUMBER.match(sq)) or sq.startswith(_RUNNING_HEADER)


def _drop_text_boxes(lines: list[str]) -> list[str]:
    """Leave out the Plan Guide's 'Text Box N: ...' quotations of Perkins V (docs/spec.md, Perkins plans 2). A box
    opens on its printed heading, a whole line. It runs over the lines that follow with no gap, and over lines after a
    gap (blank lines, a page's number and running header) only when they are indented, as the layout reading prints a
    box's lines; it ends at the last such line. The page furniture inside the span stays, as everywhere else in the
    document. A box whose last line does not close like a statute quotation (a citation, a footnote or a sentence end)
    was cut wrong, and is refused: it would otherwise take the state's own text with it."""
    out, i = [], 0
    while i < len(lines):
        if not _BOX_HEAD.match(" ".join(lines[i].split())):
            out.append(lines[i])
            i += 1
            continue
        last, k, furniture = i, i + 1, []
        while k < len(lines):
            line = lines[k]
            if not line.strip() or _is_furniture(line):
                k += 1
                continue
            if k > last + 1 and not line[0].isspace():          # after a gap, the state's own text starts at column 0
                break
            last = k
            k += 1
        closing = lines[last].rstrip()
        if last == i or not (closing.endswith(")") or closing.endswith(".")):
            raise ValueError(f"{' '.join(lines[i].split())!r}: the Guide's text box is not closed by a line that ends "
                             f"like a statute quotation (last line {closing[-60:]!r}): the cut would take the state's "
                             "own text")
        out.extend(l for l in lines[i + 1:last + 1] if _is_furniture(l))
        i = last + 1
    return out


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it
    (each one or more whole printed lines of `pdftotext -layout`; `<end of file>` as the end means the last line),
    with form feeds, trailing space and runs of blank lines treated as the shared PDF reader treats them."""
    text = "\n".join(_plan_pages(raw))
    lines = [l.rstrip() for l in text.split("\n")]
    start = _find_marker(lines, slice_["section_start"], 0)
    if start is None:
        raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the PDF as a whole line")
    if slice_["section_end_before"] == END_OF_FILE:
        stop = len(lines)
    else:
        stop = _find_marker(lines, slice_["section_end_before"], start + 1)
        if stop is None:
            raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section "
                             f"start {slice_['section_start']!r}")
    block = re.sub(r"\n{3,}", "\n\n", "\n".join(_drop_text_boxes(lines[start:stop]))).strip("\n")
    return block + "\n"


_DATE_LINE = re.compile(r"^\s*((?:" + _MONTH_NAMES + r") \d{1,2}, \d{4})\s*$", flags=re.M)


def _plan_source_version(text):
    """The title page prints the plan's date (`May 10, 2024`) on a line of its own, and the Secretary of Education's
    approval letter prints its own date the same way; no other block is a file with a date of its own."""
    first = _squash(text.split("\n", 1)[0]) if text.strip() else ""
    if first in ("district of columbia", "the secretary of education") and (m := _DATE_LINE.search(text)):
        return m.group(1)
    return None


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute":
        return code_html_to_text(raw, slice_)
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    return None


def check_identity(src, text, what_is):
    if src["doc_type"] == "statute" and _CITED_SECTION.match(src["citation"]):
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        return _check_plan_block(src, text, what_is)
    return False


def _check_plan_block(src, text, what_is):
    """The cut opens on the line the entry cuts at, and prints its own title: as a line of its own, or, for an entry
    whose title page prints something else (an appendix), the entry's `identity_text`."""
    lines = [_squash(l) for l in text.splitlines()]
    opens = _squash(src["slice"]["section_start"].split("\n")[0])
    if not lines or lines[0] != opens:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the block does not open on {opens!r}")
    if src.get("identity_text"):
        found = _squash(src["identity_text"]) in " ".join(lines)
        what = src["identity_text"]
    else:
        found, what = _squash(src["title"]) in lines, src["title"]
    if not found:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {what!r} is not printed in the block "
                         f"cut from it")
    return True


def effective_date(text, doc_type):
    return UNHANDLED


def source_version(text, doc_type, fmt):
    if doc_type == "perkins_plan":
        return _plan_source_version(text)
    return None


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        end = ("to the end of the file" if sl["section_end_before"] == END_OF_FILE else
               f"to the line before the first printed '{mark(sl['section_end_before'])}'")
        return (f" OSSE posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
                f"'{mark(sl['section_start'])}' {end}. The federal Plan Guide's prompt wording, which the PDF sets in dark red "
                "above each answer in section II, is left out line by line (docs/spec.md, Perkins plans 2). The Guide's "
                "'Text Box' quotations of Perkins V are left out, from the printed 'Text Box N:' heading to the box's "
                "closing line (federal-reference owns the statute); the page's number and running header stay."
                + (" The Guide's prompt before the comprehensive local needs assessment template is printed on the same lines as "
                   "Text Box 4 (PDF page 51; the page is the one whose running header is printed unspaced), where the layout reading interleaves the two, so that one page is read in "
                   "content-stream order (pdftotext -raw) and its layout is not kept." if "Education State Plan | 2024-2028" in text else ""))
    return ""


def notes(src, fmt, text):
    if src["doc_type"] != "statute":
        return None
    read = ("Text taken from the section's page in the D.C. Law Library (code.dccouncil.gov, the Council's official "
            "publication of the Code): the section heading, one line per paragraph, with the numbering joined to its text as "
            "the page prints it")
    left_out = ("The editors' annotations the page prints after the credit line (Section References, Effect of Amendments, "
                "Emergency Legislation, Temporary Legislation and the like), the menus and the previous and next links are "
                "not read.")
    if src.get("slice"):
        sl = src["slice"]
        return (f"{read}, here only the heading and the printed lines from the first printed paragraph beginning "
                f"'{sl['section_start']}' to the line before the first beginning '{sl['section_end_before']}'. The rest "
                "of the section is not this instrument's CTE provision, and the credit line (the session-law history in "
                f"parentheses), which belongs to the whole section, is left out. {left_out}")
    return (f"{read}, and the credit line (the session-law history in parentheses) that follows the text. {left_out}")
