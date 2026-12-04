"""Hawai'i: the Perkins V State CTE Plan's blocks cut from Hawai'i P-20's one PDF (with the Plan Guide's prompts of
Appendix E left out), a section cut from the teacher licensing rule chapter's PDF, and a UHCC policy page read to
text, with the identity checks and printed dates for them. Whole PDFs are the shared reader's (`ingest_common`).
Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import html as html_mod
import re
from html.parser import HTMLParser
import subprocess
import tempfile
from pathlib import Path

from src.ingest_common import _LIGATURES, _squash
from src.states import UNHANDLED

# Appendix E reproduces the federal Plan Guide's questions, each printed in bold italics above the state's answer
# (Arial, left margin 108). Nothing else on those pages is bold and italic. The docs/spec.md rule (Perkins plans 2)
# leaves the Guide's prompt wording out, so the lines are removed; the Guide's block headings (`A) Plan Development
# and Consultation`) and numbered item titles are not italic and stay. The pages of Appendix E are found by the
# headings printed on their first lines, not by number.
_APPENDIX_E = "Appendix E: Federal Submission Questions"
_APPENDIX_F = "Appendix F:"
_PLAN_IDENTITY = "HAWAI\u2018I STATE CTE PLAN"
END_OF_FILE = "(end of file)"      # a `section_end_before` that means: the rest of the file
_RUNNING_HEADER = "Hawai\u02bbi State CTE Plan (Perkins V)"       # printed at the top of most plan pages


def _key(line: str) -> str:
    """A line's letters and digits, for matching the same line read by pdftotext and by pdftohtml."""
    return re.sub(r"\W+", "", line.translate(str.maketrans(_LIGATURES))).casefold()


def _pdf_pages(raw: bytes) -> list[str]:
    text = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True,
                          check=True).stdout.decode("utf-8", "replace").translate(str.maketrans(_LIGATURES))
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()
    return pages


def _appendix_e_pages(pages: list[str]) -> range:
    """1-based page numbers from the page whose first text line is Appendix E's title to the page before the one
    that opens Appendix F (the last page of the file when F is absent)."""
    def opens(page: str, title: str) -> bool:
        lines = [l for l in page.split("\n") if l.strip()]
        head = [" ".join(l.split()) for l in lines[:3]]
        return any(h.startswith(title) for h in head if h != _RUNNING_HEADER)
    first = next((n for n, p in enumerate(pages, 1) if opens(p, _APPENDIX_E)), None)
    if first is None:
        return range(0)
    last = next((n for n, p in enumerate(pages, 1) if n > first and opens(p, _APPENDIX_F)), len(pages) + 1)
    return range(first, last)


def _prompt_lines(raw: bytes, wanted: range) -> dict[int, list[str]]:
    """{page: [keys]} for every visual line of the pages in `wanted` that has an element in bold italics."""
    with tempfile.TemporaryDirectory() as tmp:                 # pdftohtml cannot read standard input
        pdf = Path(tmp) / "plan.pdf"
        pdf.write_bytes(raw)
        xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], capture_output=True,
                             check=True).stdout.decode("utf-8", "replace")
    pages: dict[int, list[tuple[int, int, bool, str]]] = {}
    page = 0
    for m in re.finditer(r'<page number="(\d+)"|<text top="(\d+)" left="(\d+)"[^>]*>(.*?)</text>', xml, flags=re.S):
        if m.group(1):
            page = int(m.group(1))
            continue
        if page not in wanted:
            continue
        text = html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(4)))
        prompt = "<i>" in m.group(4) and "<b>" in m.group(4) and bool(text.strip())
        pages.setdefault(page, []).append((int(m.group(2)), int(m.group(3)), prompt, text))
    out: dict[int, list[str]] = {}
    for number, elements in pages.items():
        seen: list[int] = []
        for top, _, prompt, _ in elements:
            if not prompt or any(abs(top - t) <= 4 for t in seen):      # one line, however many elements it has
                continue
            seen.append(top)
            line = " ".join(" ".join(t for tp, _, _, t in sorted(elements, key=lambda e: e[1])
                                     if abs(tp - top) <= 4).split())
            if _key(line):
                out.setdefault(number, []).append(_key(line))
    return out


def _plan_pages(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, after the checks that every page has a text layer and that
    the file is the plan, with the Guide's prompt lines of Appendix E removed."""
    pages = _pdf_pages(raw)
    if empty := [n for n, page in enumerate(pages, 1) if not page.split()]:
        raise ValueError(f"PDF page(s) {', '.join(map(str, empty))} have no text layer (a scan or a picture): needs "
                         f"OCR or a look, not a silent gap")
    if _squash(_PLAN_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the Hawai\u02bbi State CTE Plan: {_PLAN_IDENTITY!r} is not printed in it")
    for number, keys in _prompt_lines(raw, _appendix_e_pages(pages)).items():
        lines = pages[number - 1].split("\n")
        for key in keys:
            at = next((i for i, l in enumerate(lines) if _key(l) == key), None)
            if at is None:
                raise ValueError(f"prompt line {key[:50]!r} (page {number}) is not found in the layout text: the "
                                 f"PDF's layout changed, and the Guide's wording would stay in the document")
            del lines[at]
        pages[number - 1] = "\n".join(lines)
    return pages


_RULE_IDENTITY = "Amendment and Compilation of Chapter 8-54"


def rule_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """A section of the rule chapter: the lines from the first printed `section_start` to the line before the first
    printed `section_end_before` after it, with page numbers and headers as the file prints them. The file is the
    chapter (its title page prints the amendment), and no page the cut spans is without a text layer (the chapter
    has blank pages of its own, which a section may not span unseen)."""
    pages = _pdf_pages(raw)
    if _squash(_RULE_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not Hawai\u02bbi Administrative Rules chapter 8-54: {_RULE_IDENTITY!r} is not printed in it")
    return _cut(pages, slice_, spanned_pages_need_text=True)


def _cut(pages: list[str], slice_: dict, spanned_pages_need_text: bool = False) -> str:
    text = "\n".join(pages)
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
    if spanned_pages_need_text:
        offsets = [sum(len(p) + 1 for p in pages[:n]) for n in range(len(pages) + 1)]
        first = max(n for n in range(len(pages)) if offsets[n] <= start)
        last = max(n for n in range(len(pages)) if offsets[n] <= max(stop - 1, start))
        if empty := [n + 1 for n in range(first, last + 1) if not pages[n].split()]:
            raise ValueError(f"the cut spans PDF page(s) {', '.join(map(str, empty))} with no text layer (a blank or "
                             f"scanned page): needs a look, not a silent gap")
    lines = text[start:stop].rstrip().split("\n")
    if " ".join(lines[-1].split()) == _RUNNING_HEADER:
        lines.pop()
    return "\n".join(line.rstrip() for line in lines).strip("\n") + "\n"


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """From the first `section_start` to the first `section_end_before` after it (printed text of `pdftotext
    -layout`). A cut that ends at the top of a page ends before that page's running header too: the header belongs
    to the page the next block opens on."""
    return _cut(_plan_pages(raw), slice_)


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and slice_ and doc_type == "perkins_plan":
        return plan_pdf_to_text(raw, slice_)
    if fmt == "pdf" and slice_ and doc_type == "rule":
        return rule_pdf_to_text(raw, slice_)
    if fmt == "html" and doc_type == "policy" and host == "uhcc.hawaii.edu":
        return policy_html_to_text(raw)
    return None


# ---- UHCC policy pages ----------------------------------------------------------------------

_ROMAN = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]


def _roman(n: int) -> str:
    out = ""
    for value, sym in _ROMAN:
        while n >= value:
            out, n = out + sym, n - value
    return out


def _marker(kind: str, css: str, n: int) -> str:
    """The marker a browser prints for the n-th item of an ordered list (`type` attribute and the page's css class)."""
    text = {"I": _roman(n).upper(), "i": _roman(n), "A": chr(64 + n), "a": chr(96 + n)}.get(kind, str(n))
    return f"({text})" if css.startswith("paren-") else f"{text}."


class _PolicyPage(HTMLParser):
    """Collects the text of the page's policy: from the `<h2 class="text-gold-600">` heading to the end of `<main>`.
    One line per paragraph, <br> or list item; an ordered list's items carry their marker and every list level is
    indented two spaces. Menus, header and footer are outside it."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = []
        self.buf: list[str] = []
        self.on = False
        self.done = False
        self.lists: list[list] = []          # [type, css class, count] per open <ol>; ["*", "", 0] for <ul>
        self.prefix = ""

    def _flush(self):
        text = " ".join("".join(self.buf).split())
        self.buf = []
        if text and self.on and not self.done:
            self.lines.append(self.prefix + text)
        self.prefix = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h2" and "text-gold-600" in (a.get("class") or "") and not self.on:
            self.on = True
        elif tag in ("ol", "ul"):
            self._flush()
            self.lists.append([a.get("type", "1"), a.get("class") or "", 0] if tag == "ol" else ["*", "", 0])
        elif tag == "li" and self.lists:
            self._flush()
            top = self.lists[-1]
            top[2] += 1
            mark = "\u2022" if top[0] == "*" else _marker(top[0], top[1], top[2])
            self.prefix = "  " * (len(self.lists) - 1) + mark + " "
        elif tag in ("p", "div", "br", "h1", "h2", "h3", "h4", "tr", "table"):
            self._flush()

    def handle_endtag(self, tag):
        if tag in ("ol", "ul") and self.lists:
            self._flush()
            self.lists.pop()
        elif tag == "main" and self.on:
            self._flush()
            self.done = True
        elif tag in ("p", "div", "h2", "li", "h1", "h3", "h4", "tr", "table"):
            self._flush()

    def handle_data(self, data):
        if self.on and not self.done:
            self.buf.append(data)


def policy_html_to_text(raw: bytes) -> str:
    page = _PolicyPage()
    page.feed(raw.decode("utf-8"))
    page.close()
    if not page.lines:
        raise ValueError("Hawai\u02bbi policy page has no policy heading (`h2.text-gold-600`): the page layout "
                         "changed or it is not a policy page")
    return "\n".join(page.lines) + "\n"


def check_identity(src, text, what_is):
    if src["doc_type"] == "rule" and src.get("slice"):
        # The chapter's identity was checked when the file was read; the cut must open on the heading the entry names.
        first = text.splitlines()[0] if text.strip() else ""
        want = src.get("identity_text") or src["title"]
        if not _squash(first).startswith(_squash(want)):
            raise ValueError(f"{src['id']}: {what_is} is not {want!r}: the cut opens on {first[:60]!r}")
        return True
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        # The file's identity was checked when it was read; the cut must open on the heading the entry names.
        first = text.splitlines()[0] if text.strip() else ""
        if _squash(first) != _squash(src.get("identity_text") or src["title"]):
            raise ValueError(f"{src['id']}: {what_is} is not {src.get('identity_text') or src['title']!r}: the "
                             f"cut opens on {first[:60]!r}")
        return True
    return False


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "rule" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        return (f" The Board of Education's rules page links chapter 8-54 as one PDF; this document is the section "
                f"{src['citation']}, the lines from the first printed '{mark(sl['section_start'])}' to the line before the "
                f"first printed '{mark(sl['section_end_before'])}'. The PDF's text layer is as the file prints it, including "
                "the running section headings and page numbers between pages and the stray spaces in its section "
                "numbers ('8-54-9. 6').")
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        end = ("to the end of the file" if sl["section_end_before"] == END_OF_FILE
               else f"to the line before the first printed '{mark(sl['section_end_before'])}'")
        out = (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
               f"'{mark(sl['section_start'])}' {end}. A page's running header ('Hawaiʻi State CTE Plan (Perkins V)') "
               "that would end the cut, because the next block opens at the top of that page, is not part of it.")
        if re.match(r"(Appendix E|[A-D]\) )", sl["section_start"]):
            out += (" The federal Plan Guide's prompt wording, which the PDF prints in bold italics above each of the state's "
                    "answers in Appendix E, is left out line by line (docs/spec.md, Perkins plans 2); the Guide's block "
                    "headings and numbered item titles stay.")
        return out
    return ""


_UHCC_DATES = re.compile(r"^(Effective Date: .+|Review Date: .+)$", flags=re.M)


_MOA_TAKES_EFFECT = re.compile(r"will take effect on (January|February|March|April|May|June|July|August|September|October|"
                               r"November|December) (\d{1,2}), (\d{4})")
_MONTHS = ("January February March April May June July August September October November December").split()
_BOARD_HISTORY = re.compile(r"\[(Approved: [^\]]*)\]")


def effective_date(text, doc_type):
    """Appendix F prints `This Hawai`i MOA Plan will take effect on July 1, 2025.` No other plan block says when it
    takes effect, so the shared `Effective:` label reader decides for the rest."""
    if doc_type == "perkins_plan" and (m := _MOA_TAKES_EFFECT.search(" ".join(text.split()))):
        return f"{int(m.group(3)):04d}-{_MONTHS.index(m.group(1)) + 1:02d}-{int(m.group(2)):02d}"
    return UNHANDLED


def source_version(text, doc_type, fmt):
    """A UHCC policy page prints `Effective Date: November 2017` and `Review Date: February 2021` (month and year
    only, so neither is an ISO effective date): both are kept as printed. A Board of Education policy prints
    `[Approved: 05/03/2016 ...; amended: 06/21/2016 ...]` under its text: approval is not taking effect, so that
    bracket is kept as printed (line breaks joined) and no effective date is read from it."""
    if doc_type == "policy" and fmt == "pdf" and (m := _BOARD_HISTORY.search(text)):
        return " ".join(m.group(1).split())
    if doc_type == "policy" and fmt == "html":
        dates = [m.group(1).strip() for m in _UHCC_DATES.finditer(text)]
        if dates:
            return "; ".join(dates)
    return None


def notes(src, fmt, text):
    if src["doc_type"] == "policy" and fmt == "html":
        return ("Text taken from the policy page's heading and body (the part of <main> from its `h2` heading on; the "
                "site's menus and footer are not read), one line per paragraph, <br> or list item. An ordered list's "
                "items carry the list marker a browser prints for them (I., A., 1., a.) and each list level is indented "
                "two spaces. Links are read as their text.")
    return None
