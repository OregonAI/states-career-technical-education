"""Kansas: the Revisor of Statutes' pages of the Kansas Statutes Annotated, the Board of Regents' site pages (rules,
program alignment) and policy manual slices, and the Perkins V plan's blocks cut from KBOR's one PDF, with the identity
checks and printed dates for them. PDFs (whole) are the shared reader's (`ingest_common`), Word files the toolkit's
(`corpus_toolkit.docx_to_text`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import html as html_mod
import re
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path

from src.ingest_common import _LIGATURES, _squash
from src.states import UNHANDLED


def _squash_line(s: str) -> str:
    return " ".join(html_mod.unescape(s).replace("\xa0", " ").split())


# ---- the Revisor of Statutes' pages: K.S.A. ------------------------------------------------------

_STAT_NUMBER = re.compile(r"(\d+[a-z]?-\d+[a-z]?(?:,\d+[a-z]?)?)\.")


def ksa_html_to_text(raw: bytes) -> str:
    """The section as the page prints it inside `<div id="print">`: the number and caption (two spans, either of which
    may wrap over lines) joined on one line, then one line per paragraph (`ksa_stat`, the History paragraph, and each
    `ksa_8pt` note (Source or Prior Law, Revisor's Note, Attorney General's Opinions, Cross References), whose label
    paragraph is joined to its text). The
    article sub-heading the Revisor prints above the first section of an article (`lm_ksa_art_subhead`), the Previous
    and Next links and the page's menus and side bars are not the section."""
    page = raw.decode("utf-8")
    start = page.find('<div id="print">')
    if start < 0:
        raise ValueError("Revisor page has no section: no print block, the page layout changed or it is not a statute page")
    end = page.find('<div style="float:right', start)
    block = page[start:end if end > start else len(page)]
    number = re.search(r'<span class="stat_number">(.*?)</span>', block, flags=re.S)
    caption = re.search(r'<span class="stat_caption">(.*?)</span>', block, flags=re.S)
    if not number or not caption or not _squash_line(re.sub(r"<[^>]+>", "", number.group(1))):
        raise ValueError("Revisor page has no section: the print block has no section number and caption")
    block = block.replace(number.group(0), "").replace(caption.group(0), "")
    lines = [_squash_line(re.sub(r"<[^>]+>", "", number.group(1))) + " "
             + _squash_line(re.sub(r"<[^>]+>", "", caption.group(1)))]
    label = ""
    for para in re.finditer(r'<p class="([^"]*)">(.*?)</p>', block, flags=re.S):
        if para.group(1) == "lm_ksa_art_subhead":
            continue
        line = _squash_line(re.sub(r"<[^>]+>", "", para.group(2)))
        if para.group(1) == "ksa_8pt_title":      # a note's label and its text are two paragraphs: one line, as History is
            label = line
        elif line:
            lines.append((label + " " + line).strip())
            label = ""
    return "\n".join(lines) + "\n"


def _check_statute(src, text, what_is):
    """The section is the page whose first line starts with the number the citation gives, as a whole number (74-32,41 is
    not 74-32,410), and whose printed caption is the seed title's caption."""
    cite = src["citation"]
    want = cite.removeprefix("K.S.A. ")
    first = text.splitlines()[0]
    m = re.match(r"(\S+)\. (.*)$", first)
    if not m or m.group(1) != want:
        raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints {first[:70]!r}")
    title = re.sub(r"^K\.S\.A\. \S+\. ", "", src["title"])
    if _squash(title) != _squash(m.group(2).rstrip(".")):
        raise ValueError(f"{src['id']}: {what_is} is {cite} but its printed caption is {m.group(2)!r}, not {title!r}")
    return True


# ---- the Board of Regents' site (Joomla): rules and program alignment pages ---------------------------------

_BLOCKS = {"p", "div", "br", "li", "ul", "ol", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "table", "blockquote"}
_SKIP_CLASSES = ("pagenavcounter", "pager")             # "Page 6 of 9" and the Prev/Next links of a paged article


class _KborBody(HTMLParser):
    """The text of `<div class="com-content-article__body">`: one line per block (paragraph, <br>, list item, table
    row), the cells of a row joined by ' | ', and each link's target in brackets after its text."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0                      # divs open inside the body (0: outside it, 1: the body div itself)
        self.skip = 0                       # depth of an ignored subtree (the pager)
        self.parts: list[str] = []
        self.row: list[str] | None = None
        self.cell: list[str] | None = None
        self.link: str | None = None
        self.lists: list[int | None] = []   # open lists: the last number used of an <ol>, None for a <ul>

    def _out(self, s):
        (self.cell if self.cell is not None else self.parts).append(s)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if not self.depth:
            if tag == "div" and "com-content-article__body" in (a.get("class") or "").split():
                self.depth = 1
            return
        if tag == "div":
            self.depth += 1
            if self.skip or any(c in (a.get("class") or "").split() for c in _SKIP_CLASSES):
                self.skip += 1
        if self.skip:
            return
        if tag in ("td", "th"):
            self.cell = []
        elif tag == "tr":
            self.parts.append("\n")
            self.row = []
        elif tag == "a" and a.get("href") and not a["href"].startswith(("#", "javascript:")):
            self.parts.append(None)         # placeholder: the target follows the link text
            self.link = a["href"]
        elif tag in ("ol", "ul"):
            start = (a.get("start") or "").strip()
            self.lists.append(int(start) - 1 if tag == "ol" and start.lstrip("-").isdigit() else 0 if tag == "ol" else None)
            self.parts.append("\n")
        elif tag == "li":
            if self.lists and self.lists[-1] is not None:       # an ordered list prints its numbers
                self.lists[-1] += 1
                self.parts.append(f"\n{self.lists[-1]}. ")
            else:
                self.parts.append("\n- ")
        elif tag in _BLOCKS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if not self.depth:
            return
        if tag == "div":
            if self.skip:
                self.skip -= 1
            self.depth -= 1
            if not self.depth:
                return
        if self.skip:
            return
        if tag in ("td", "th") and self.cell is not None:
            cell = " ".join("".join(self.cell).split())
            self.cell = None
            self.row.append(cell)
        elif tag == "tr" and self.row is not None:
            self.parts.append(" | ".join(self.row) + "\n")
            self.row = None
        elif tag == "a" and self.link:
            self._out(f" [{self.link}]")
            self.link = None
        elif tag in _BLOCKS or tag in ("ol", "ul"):
            if tag in ("ol", "ul") and self.lists:
                self.lists.pop()
            if self.cell is None:
                self.parts.append("\n")

    def handle_data(self, data):
        if self.depth and not self.skip:
            self._out(data)


def kbor_html_to_text(raw: bytes) -> str:
    """The page's heading (`<h1>`) and its article body, one line per block, white space and non-breaking spaces
    collapsed. The menus, breadcrumbs, article table of contents, scripts and footer around them are not read."""
    page = raw.decode("utf-8")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, flags=re.S)
    body = _KborBody()
    body.feed(page)
    if not h1 or "com-content-article__body" not in page or not any(p for p in body.parts if p):
        raise ValueError("Board of Regents page has no article body: the page layout changed or it is not an article page")
    lines = [_squash_line(re.sub(r"<[^>]+>", "", h1.group(1)))]
    for line in "".join(p for p in body.parts if p).split("\n"):
        if line := _squash_line(line):
            lines.append(line)
    return "\n".join(lines) + "\n"


_KAR_NUMBER = re.compile(r"88-\d+-\d+[a-z]?")


def _check_rule(src, text, what_is):
    """The rule is the page that prints `<number>. <caption>.` at the start of its first paragraph, the number the
    citation gives as a whole number, and the seed title's caption."""
    cite = src["citation"]
    want = cite.removeprefix("K.A.R. ")
    heads = [l for l in text.splitlines()[1:] if re.match(r"88-\d+-\d+[a-z]?\. ", l)]
    printed = heads[0].split(". ", 1) if heads else None
    if not printed or printed[0] != want:
        raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints {(heads[0] if heads else text[:60])[:70]!r}")
    caption = re.match(r"(.*?\.) ", printed[1] + " ").group(1)
    title = re.sub(r"^K\.A\.R\. \S+\. ", "", src["title"])
    if _squash(title) != _squash(caption.rstrip(".")):
        raise ValueError(f"{src['id']}: {what_is} is {cite} but its printed caption is {caption!r}, not {title!r}")
    return True


# ---- the Perkins V state plan: one PDF cut at its printed block headings ---------------------------------

# The federal Plan Guide's prompts are printed in bold italic above each of the state's answers; the state's own text is
# never bold italic. A prompt line is a line with a bold-italic element of real words (a few letters are a marker) whose
# other elements are only list markers (`1.`, `a.`, `(A)`), which the PDF sets in plain bold or on a slightly different
# baseline. The line is found again in the layout text by its letters and digits and removed.
_PLAN_IDENTITY = "KANSAS STATE PLAN"
_MARKER = re.compile(r"\(?[0-9A-Za-z]{1,3}[.)]?")


def _key(line: str) -> str:
    return re.sub(r"\W+", "", line.translate(str.maketrans(_LIGATURES))).casefold()


def _prompt_lines(raw: bytes) -> dict[int, list[str]]:
    """{page: [key of each prompt line]} read from `pdftohtml -xml`."""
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
        text = html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(4)))
        if text.strip():
            bold_italic = "<i><b>" in m.group(4) or "<b><i>" in m.group(4)
            pages.setdefault(page, []).append((int(m.group(2)), int(m.group(3)), bold_italic, text.strip()))
    out: dict[int, list[str]] = {}
    for number, elements in pages.items():
        done: list[int] = []
        for top, _, _, _ in sorted(elements):
            if any(abs(top - t) <= 4 for t in done):
                continue
            line = sorted((e for e in elements if abs(e[0] - top) <= 4), key=lambda e: e[1])
            done.append(top)
            words = [e for e in line if e[2] and sum(c.isalpha() for c in e[3]) > 3]
            if words and all(e[2] or _MARKER.fullmatch(e[3]) for e in line):
                out.setdefault(number, []).append(_key(" ".join(e[3] for e in line)))
    return out


def _layout(raw: bytes, doc_type: str) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them (ligature glyphs written as letters). A plan has the Guide's
    prompt lines removed."""
    text = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True,
                          check=True).stdout.decode("utf-8", "replace").translate(str.maketrans(_LIGATURES))
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()
    for number, keys in (_prompt_lines(raw).items() if doc_type == "perkins_plan" else ()):
        lines = pages[number - 1].split("\n")
        for key in keys:
            at = next((i for i, l in enumerate(lines) if _key(l) == key), None)
            if at is None:
                raise ValueError(f"prompt line {key[:50]!r} (page {number}) is not found in the layout text: the PDF's "
                                 f"layout changed, and the Guide's wording would stay in the document")
            del lines[at]
        pages[number - 1] = "\n".join(lines)
    return pages


_PDF_IDENTITY = {"perkins_plan": ("Kansas Perkins V state plan", _PLAN_IDENTITY),
                 "policy": ("Kansas Board of Regents Policy Manual", "Policy Manual (Rev.")}


def pdf_slice_to_text(raw: bytes, slice_: dict, doc_type: str) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it, of
    a plan or of the Board's Policy Manual (a page's header and footer lines inside the cut stay as extracted)."""
    pages = _layout(raw, doc_type)
    what, phrase = _PDF_IDENTITY[doc_type]
    if _squash(phrase) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the {what}: {phrase!r} is not printed in it")
    text = "\n".join(line.rstrip() for line in "\n".join(pages).split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    start = text.find(slice_["section_start"])
    if start < 0:
        raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the PDF")
    stop = text.find(slice_["section_end_before"], start + len(slice_["section_start"]))
    if stop < 0:
        raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section start "
                         f"{slice_['section_start']!r}")
    return text[start:stop].strip("\n").rstrip() + "\n"      # the next heading's indentation is not this section's


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type in _PDF_IDENTITY and slice_:
        return pdf_slice_to_text(raw, slice_, doc_type)
    if fmt == "html" and doc_type == "statute":
        return ksa_html_to_text(raw)
    if fmt == "html" and doc_type in ("rule", "procedure"):
        return kbor_html_to_text(raw)
    return None


def check_identity(src, text, what_is):
    if src["doc_type"] in _PDF_IDENTITY and src.get("slice"):
        # The cut is a block of a file whose identity to_text checked; the block must print its own title (or the
        # entry's identity_text) as a line of its own, as the plan's headings are printed.
        want = _squash(src.get("identity_text") or src["title"])
        if not any(l == want or (src["doc_type"] == "policy" and l.endswith(" " + want))     # `10   DEFINITION OF ...`
                   for l in map(_squash, text.splitlines())):
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: "
                             f"{src.get('identity_text') or src['title']!r} is not a line of the block cut from it")
        return True
    if src["doc_type"] == "statute" and re.fullmatch(r"K\.S\.A\. \S+", src["citation"]):
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "rule" and re.fullmatch(r"K\.A\.R\. 88-\S+", src["citation"]):
        return _check_rule(src, text, what_is)
    if src["doc_type"] == "procedure" and src.get("format") == "html" and src.get("identity_text"):
        lines = text.splitlines()
        if _squash(lines[0]) != _squash(src["identity_text"]) or not (len(lines) > 1 and lines[1].startswith("Information on the")):
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: its heading is {lines[0][:60]!r}, "
                             f"not {src['identity_text']!r}")
        return True
    return False


def effective_date(text, doc_type):
    if doc_type in ("statute", "rule"):
        return None                           # a rule's print says `effective ...` after its authority, not as a label
    return UNHANDLED


def source_version(text, doc_type, fmt):
    """A rule's print ends with its authority and history: `(Authorized by ...; effective Oct. 29, 2004; amended
    April 10, 2015.)`. The version is the `effective` clause as printed."""
    if doc_type == "policy" and (m := re.search(r"Policy Manual \((Rev\. [0-9/]+)\)", text)):
        return m.group(1)
    if doc_type == "rule" and (m := re.search(r"; (effective [^;()]*(?:; amended [^;()]*?)*)\.\)\s*$", text, flags=re.S)):
        return m.group(1)
    return None


def notes(src, fmt, text):
    if src["doc_type"] == "statute":
        return ("Text taken from the print block (`<div id=\"print\">`) of the Revisor of Statutes' page for the section: the "
                "number and caption on one line, then one line per paragraph, the History paragraph and each note (Source or "
                "Prior Law, Revisor's Note, Attorney General's Opinions, Cross References) with its label joined to its text. "
                "Markup and non-breaking spaces are removed and runs of white space collapse to one space. The article "
                "sub-heading the page prints above the first section of an article, the Previous and Next links and the "
                "page's menus and side bars are not read.")
    if src["doc_type"] in ("rule", "procedure") and fmt == "html":
        return ("Text taken from the page's heading and its article body (`com-content-article__body`) on the Board of "
                "Regents' site: one line per paragraph, <br> or list item, a table row on one line with its cells joined by "
                "' | ', and each link's target in brackets after its text. Menus, breadcrumbs, the page counter and the "
                "Previous and Next links of a paged article, scripts and the footer are not read.")
    return None


def extra_notes(src, fmt, text, eff, version):
    if fmt == "pdf" and src.get("slice") and src["doc_type"] in _PDF_IDENTITY:
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        cut = (f" The state posts this as one PDF; this document is the lines from the first printed "
               f"'{mark(sl['section_start'])}' to the line before the first printed '{mark(sl['section_end_before'])}'.")
        if src["doc_type"] == "perkins_plan":
            note = cut + (" The federal Plan Guide's prompt wording, which the PDF sets in bold italic above each of the "
                          "state's answers, is left out line by line (docs/spec.md, Perkins plans 2); block headings and "
                          "the state's own subheadings stay.")
            if src["id"].endswith("-sdlp"):
                note += (" The levels on this form cover FY 2020 to FY 2023 only. The State's annual revisions of its levels "
                         "are filed in ED's log-in portal and are not held here (see the seed list's stub for them).")
            return note
        return cut + " A page's header and footer lines inside the cut stay as extracted."
    return ""
