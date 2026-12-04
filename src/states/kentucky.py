"""Kentucky: the Legislative Research Commission's Administrative Regulation pages (KAR), the statute PDFs (one per
section), the Perkins V state plan's blocks cut from KDE's one PDF, and the identity checks and notes for them.
Whole PDFs are the shared reader's (`ingest_common`), Word files the toolkit's. Hooks are described in
src/states/__init__.py."""
from __future__ import annotations

import html as html_mod
import re
import subprocess
import tempfile
from pathlib import Path

from src.ingest_common import _LIGATURES, MIN_PDF_WORDS, _squash


def _squash_line(s: str) -> str:
    return " ".join(html_mod.unescape(s).replace("\xa0", " ").split())


def _text(fragment: str) -> str:
    return _squash_line(re.sub(r"<[^>]+>", "", fragment))


# ---- the LRC's regulation pages ---------------------------------------------------------------

# Under the history the page prints the signature lines, the filing items (filed with the Commission, hearing notice,
# contact person) and the agency's regulatory impact analysis (a question and its response, one line each).
_ADDENDUM = re.compile(
    r'<div class="signature">(?P<sig>.*?)</div>'
    r'|<span class="simple-form-heading">(?P<head>.*?)</span>\s*<span class="simple-form-content">(?P<body>.*?)</span>'
    r'|<div class="form-header[^"]*">(?P<title>.*?)</div>'
    r'|<div class="form-question">(?P<ask>.*?)</div><div class="form-response">(?P<answer>.*?)</div>', flags=re.S)


def kar_html_to_text(raw: bytes) -> str:
    """The regulation as the page's `regular-content` block prints it: citation, the Commission's technical-amendment
    label when the page prints one, the metadata items, one line per section (its header, then its text), the history
    and what the page prints under it (signature lines, filing items, the agency's impact analysis). The page also
    carries a hidden `alternate-content` copy (the text before it was engrossed), the site menus and download links;
    none of that is the regulation."""
    page = raw.decode("utf-8")
    start = page.find('<div id="regular-content">')
    if start < 0:
        raise ValueError("Kentucky regulation page has no regular-content block: the page layout changed or it is not "
                         "a regulation page")
    end = page.find('<div id="alternate-content"', start)
    block = page[start:end if end >= 0 else len(page)]
    cite = re.search(r'<h1 class="citation"[^>]*><span class="citation-header">(.*?)</span>'
                     r'<span class="citation-text">(.*?)</span></h1>', block, flags=re.S)
    if not cite:
        raise ValueError("Kentucky regulation page has no citation heading: the page layout changed")
    lines = [f"{_text(cite.group(1))} {_text(cite.group(2))}"]
    if tech := re.search(r'<div class="technical-content[^"]*">(.*?)</div>', block[:cite.start()], flags=re.S):
        if body := _text(tech.group(1)):       # the Commission's own label, printed above the regulation
            lines.append(body)
    for m in re.finditer(r'<h2 class="metadata-item-header">(.*?)</h2><span class="metadata-item-text">(.*?)</span>',
                         block, flags=re.S):
        if body := _text(m.group(2)):
            lines.append(f"{_text(m.group(1))} {body}")
    for chunk in re.split(r'(?=<section class="section")', block)[1:]:
        chunk = chunk.split("</section>", 1)[0]        # a section's text span is sometimes left unclosed: cut at the section
        head = re.match(r'<section[^>]*>\s*<h2 class="headers"[^>]*>(.*?)</h2>', chunk, flags=re.S)
        if not head:
            continue
        rest = chunk[head.end():]
        rest, _, figures = rest.partition('<div class="figures">')
        lines.append(f"{_text(head.group(1))} {_text(rest)}".strip())
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", figures, flags=re.S):
            lines.append(" | ".join(_text(cell) for cell in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, flags=re.S)))
    if hist := re.search(r'<span class="history-header[^"]*">(.*?)</span><span class="history-body">(.*?)</span>',
                         block, flags=re.S):
        lines.append(f"{_text(hist.group(1))} {_text(hist.group(2))}")
        for m in _ADDENDUM.finditer(block[hist.end():]):    # what the page prints under the history, in source order
            if m.group("sig") is not None:
                lines.append(_text(m.group("sig")))
            elif m.group("head") is not None:
                lines.append(f"{_text(m.group('head'))} {_text(m.group('body'))}".strip())
            elif m.group("title") is not None:
                lines.append(_text(m.group("title")))
            else:
                lines.append(f"{_text(m.group('ask'))} {_text(m.group('answer'))}".strip())
    return "\n".join(lines) + "\n"


_KAR_CITE = re.compile(r"\d+ KAR \d+:\d+")


def _check_rule(src, text, what_is):
    """The page opens on `<title> KAR <chapter>:<number>.`; the entry's citation is exactly that number (a prefix
    such as 705 KAR 4:04 is not 705 KAR 4:041). The shared check then needs the title in the text."""
    cite = src["citation"]
    first = text.splitlines()[0] if text.strip() else ""
    if not first.startswith(cite + ". "):
        raise ValueError(f"{src['id']}: {what_is} is not {cite}: it opens {first[:60]!r}")
    return False


_KRS_CITE = re.compile(r"KRS (\d+[A-Z]?\.\d+[A-Z]?)")


def _check_statute(src, text, what_is):
    """A statute PDF is one section and opens on its number, then the caption (`156.802 Office of Career...`).
    The number is read whole (156.80 is not 156.802, 151.138 is not 151B.138). The shared check then needs the
    caption (the seed title) in the text."""
    number = _KRS_CITE.fullmatch(src["citation"]).group(1)
    first = text.split(None, 1)[0] if text.strip() else ""
    if first != number:
        raise ValueError(f"{src['id']}: {what_is} is not KRS {number}: it opens on {first[:30]!r}")
    return False


# ---- the Perkins V state plan: one PDF cut at the Plan Guide's blocks -------------------------

# KDE's PDF prints the federal Plan Guide's prompts in bold above each of the state's answers in section II (the state's
# answers are in the regular face). The seed entries cut the PDF at printed lines (`slice`); the prompt wording is left out
# of every cut (docs/spec.md, Perkins plans 2). A prompt is a run of bold lines that opens on a numbered or lettered
# line and runs on while each next line is bold and directly under the one before (a blank line between is the state's
# own text starting), also across a page break. Block headings, the numbered item titles of block B and the state's own
# bold labels ("Quality:", "SECONDARY") are not prompts and stay.
_LABELED = re.compile(r"^\(?[0-9A-Za-z]{1,4}[.)]\s*\S")
_LABEL = re.compile(r"^\(?[0-9A-Za-z]{1,4}[.)]$")
_BLOCK_HEADING = re.compile(r"^(?:[A-D]\.\s*\S|II\.\s)")
_ITEM_TITLES = ("State\u2019s Vision for Education and Workforce Development",
                "Implementing Career and Technical Education Programs and Programs of", "Study",
                "Meeting the Needs of Special Populations", "Preparing Teachers and Faculty")
_PLAN_IDENTITY = "Kentucky State Plan"
_PROMPT_GAP = 31            # points between the tops of two lines of one paragraph (the line pitch is 21 to 28 with the
                            # faces the PDF mixes; the blank line that ends a paragraph makes it at least 40)


def _key(line: str) -> str:
    """A line's letters and digits, for matching the same line read by pdftotext and by pdftohtml."""
    return re.sub(r"\W+", "", line.translate(str.maketrans(_LIGATURES))).casefold()


def _visual_lines(page_xml: str) -> list[tuple[int, list[tuple[bool, str]]]]:
    """(top, [(is_bold, text)] left to right) for each visual line of a pdftohtml page. Elements are one line when their
    vertical extents overlap by more than half of the smaller (a label set in a smaller face sits a few points lower
    than the text beside it)."""
    elements = []
    for m in re.finditer(r'<text top="(\d+)" left="(\d+)" width="\d+" height="(\d+)"[^>]*>(.*?)</text>', page_xml, flags=re.S):
        text = html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(4)))
        if text.strip():
            elements.append((int(m.group(1)), int(m.group(2)), int(m.group(3)),
                             bool(re.fullmatch(r"\s*<b>.*</b>\s*", m.group(4), flags=re.S)), text))
    rows: list[list] = []
    for e in sorted(elements):
        if rows:
            top, bottom = rows[-1][0], rows[-1][2]
            overlap = min(bottom, e[0] + e[2]) - max(top, e[0])
            if overlap > min(bottom - top, e[2]) / 2:
                rows[-1][1].append(e)
                rows[-1][2] = max(bottom, e[0] + e[2])
                continue
        rows.append([e[0], [e], e[0] + e[2]])
    return [(top, [(e[3], e[4]) for e in sorted(es, key=lambda e: e[1])]) for top, es, _ in rows]


def _is_heading(text: str, after_title: bool) -> bool:
    if _BLOCK_HEADING.match(text):
        return True
    bare = _squash(re.sub(r"^\d\.\s*", "", text))
    return bare in map(_squash, _ITEM_TITLES) and (bare != "study" or after_title)


def _prompt_lines_from_xml(xml: str, first_page: int, last_page: int) -> list[tuple[int, list[str]]]:
    """(page, keys of the prompt lines) for the pages first_page..last_page (1-based)."""
    parts = re.split(r'<page number="(\d+)"', xml)[1:]
    out, run_open, after_title = [], False, False
    for i in range(0, len(parts), 2):
        number = int(parts[i])
        if not first_page <= number <= last_page:
            continue
        rows = []
        for top, els in _visual_lines(parts[i + 1]):
            text = " ".join("".join(t for _, t in els).split())
            if re.fullmatch(r"\d{1,3}", text) or not _key(text):   # the printed page number; a stray dash that
                continue                                              # pdftohtml sets on a row of its own
            all_bold = all(b for b, _ in els) or (len(els) > 1 and _LABEL.match(els[0][1].strip())
                                                  and all(b for b, _ in els[1:]))
            rows.append((top, text, bool(all_bold)))
        keys, last_top = [], None                    # a page break does not end a run: last_top None allows its first line
        for n, (top, text, all_bold) in enumerate(rows):
            heading = _is_heading(text, after_title)
            after_title = heading and _squash(re.sub(r"^\d\.\s*", "", text)) == _squash(_ITEM_TITLES[1])
            near = last_top is None or top - last_top <= _PROMPT_GAP
            if heading:
                run_open = False
                continue
            continues = run_open and all_bold and (near or _paragraph_of_bold(rows, n) >= 2)
            if all_bold and (continues or _LABELED.match(text)):
                keys.append(_key(text))
                run_open, last_top = True, top
            else:
                run_open = False
        if keys:
            out.append((number, keys))
    return out


def _paragraph_of_bold(rows, n: int) -> int:
    """How many lines from rows[n] on are bold and each directly under the one before: a prompt's own paragraph runs to
    several lines, while a label the state set in bold ("SECONDARY", "Quality:") is one."""
    count, last = 0, None
    for top, text, all_bold in rows[n:]:
        if not all_bold or _is_heading(text, False) or (last is not None and top - last > _PROMPT_GAP):
            break
        count, last = count + 1, top
    return count


def _plan_layout(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, with the Plan Guide's prompt lines removed from section II."""
    text = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True,
                          check=True).stdout.decode("utf-8", "replace").translate(str.maketrans(_LIGATURES))
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()
    if empty := [n for n, page in enumerate(pages, 1) if not page.split()]:
        raise ValueError(f"PDF page(s) {', '.join(map(str, empty))} have no text layer (a scan or a figure): needs OCR "
                         f"or a look, not a silent gap")
    if len(" ".join(pages).split()) < MIN_PDF_WORDS:
        raise ValueError("PDF has no text layer (a scan): needs OCR, make the entry a stub")
    if _squash(_PLAN_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the Kentucky Perkins V plan: {_PLAN_IDENTITY!r} is not printed in it")
    first = next((n for n, page in enumerate(pages, 1) if re.search(r"^\s*II\. NARRATIVE DESCRIPTIONS\s*$", page, flags=re.M)), None)
    if first is None:                                 # the cover block of a file with no section II in it
        return pages
    last = next((n - 1 for n, page in enumerate(pages, 1) if n > first and re.search(r"^\s*III\.\s+ASSURANCES", page, flags=re.M)),
                len(pages))
    with tempfile.TemporaryDirectory() as tmp:        # pdftohtml cannot read standard input
        pdf = Path(tmp) / "plan.pdf"
        pdf.write_bytes(raw)
        xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], capture_output=True,
                             check=True).stdout.decode("utf-8", "replace")
    for number, keys in _prompt_lines_from_xml(xml, first, last):
        page_lines = pages[number - 1].split("\n")
        at = 0
        for key in keys:
            found = next((i for i in range(at, len(page_lines)) if _key(page_lines[i]) == key), None)
            if found is None:
                raise ValueError(f"prompt line {key[:50]!r} (page {number}) is not found in the layout text: the "
                                 f"PDF's layout changed, and the Guide's wording would stay in the document")
            del page_lines[found]
            at = found
        pages[number - 1] = "\n".join(page_lines)
    return pages


# Shared defect (reported, not fixed here: this state's PR holds new files only): `_key`, `_plan_layout`, `_prompt_lines_from_xml`,
# the pdftohtml call and `plan_pdf_to_text` repeat src/states/alaska.py's Perkins plan PDF cutter (only Alaska's _GUIDE_TABLES
# cut differs). src/CLAUDE.md puts cleanup two states need in ingest_common.py; that move needs its own PR.
def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it
    (both printed in `pdftotext -layout`), with form feeds, trailing space and runs of blank lines treated as the
    shared PDF reader treats them."""
    text = "\n".join(_plan_layout(raw))
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    start = text.find(slice_["section_start"])
    if start < 0:
        raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the PDF")
    stop = text.find(slice_["section_end_before"], start + len(slice_["section_start"]))
    if stop < 0:
        raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section start "
                         f"{slice_['section_start']!r}")
    return text[start:stop].strip("\n") + "\n"


# ---- hooks (see src/states/__init__.py) ----------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    if fmt == "html" and doc_type == "rule":
        return kar_html_to_text(raw)
    return None


def check_identity(src, text, what_is):
    if src["doc_type"] == "rule" and _KAR_CITE.fullmatch(src["citation"]):
        return _check_rule(src, text, what_is)
    if src["doc_type"] == "statute" and _KRS_CITE.fullmatch(src["citation"]):
        return _check_statute(src, text, what_is)
    return False


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        return (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
                f"'{mark(sl['section_start'])}' to the line before the first printed '{mark(sl['section_end_before'])}'. The "
                "federal Plan Guide's prompt wording, which the PDF sets in bold above each answer in section II, is left out "
                "line by line (docs/spec.md, Perkins plans 2); the block headings, the four numbered item titles of block B "
                "and the state's own bold labels stay.")
    return ""


def notes(src, fmt, text):
    if src["doc_type"] == "rule" and fmt == "html":
        return ("Text taken from the regulation block of the Legislative Research Commission's page for the regulation: its "
                "citation, the technical amendment label when the page prints one, the metadata items (relates to, statutory "
                "authority, necessity, function, and conformity) that have text, one line per section (the header, then its "
                "text; a lettered or numbered item is a line of its own, in source order; a table row is a line, its cells joined "
                "by ' | '), the history and what the page prints "
                "under it: the signature lines, the items filed with the Commission (filed with LRC, hearing notice, contact "
                "person) and the agency's regulatory impact analysis, a question and its response to a line. The page's menus, download and markup links and the hidden copy of "
                "the text as it stood before it was engrossed are not read; tags are removed and superscript ordinals are "
                "read inline.")
    return None
