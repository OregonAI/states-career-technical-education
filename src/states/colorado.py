"""Colorado: CCCS's State Board policies and system procedures (cccs.edu), the CTE site's designated-school table
(cteincolorado.org), the Perkins V state plan's blocks cut from the state's one PDF, and the identity checks and printed
dates for them. PDFs (whole) are the shared reader's (`ingest_common`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import html as html_mod
import re
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path

from src.ingest_common import _LIGATURES, MIN_PDF_WORDS, _squash
from src.states import UNHANDLED


# ---- CCCS policy and procedure pages -------------------------------------------------------

_BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "li", "ul", "ol", "header", "hr", "button"}


class _PolicyReader(HTMLParser):
    """The text of a policy page from its <h1> (inside the header block) to the block that holds the share links: one
    line per paragraph or <br>, a list item as a bullet line indented by its nesting depth. The print button and
    the share block are not text of the instrument."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = []
        self.cur: list[str] = []
        self.started = False
        self.done = False
        self.indent = ""              # nesting indent of the list item being read
        self.skip = 0                 # depth inside a <button>
        self.depth = 0                # list nesting
        self.share_depth = 0
        self.div_stack: list[bool] = []

    def _flush(self):
        line = " ".join("".join(self.cur).replace("\xa0", " ").split())
        indent, self.indent = self.indent, ""
        self.cur = []
        if line:
            self.lines.append(indent + line)

    def handle_starttag(self, tag, attrs):
        if self.done:
            return
        cls = dict(attrs).get("class") or ""
        if tag == "div":
            is_share = "wp-block-cccs-social-share" in cls
            self.div_stack.append(is_share)
            if is_share:
                self._flush()
                self.done = True
                return
        if tag == "h1":
            self.started = True
        if not self.started:
            return
        if tag == "button":
            self.skip += 1
        if tag == "br":
            self._flush()
        elif tag in _BLOCK:
            self._flush()
        if tag == "ul":
            self.depth += 1
        if tag == "li":
            self.indent = "  " * (self.depth - 1)
            self.cur.append("• ")

    def handle_endtag(self, tag):
        if self.done or not self.started:
            return
        if tag == "button":
            self.skip -= 1
        if tag == "ul":
            self.depth -= 1
        if tag in _BLOCK:
            self._flush()

    def handle_data(self, data):
        if self.started and not self.done and not self.skip:
            self.cur.append(data)


def policy_html_to_text(raw: bytes) -> str:
    page = raw.decode("utf-8")
    m = re.search(r"<main\b.*?</main>", page, flags=re.S)
    if not m:
        raise ValueError("no <main> element: not a CCCS policy page (a challenge page or a different layout)")
    reader = _PolicyReader()
    reader.feed(m.group(0))
    reader._flush()
    if not reader.lines:
        raise ValueError("the <main> element has no <h1> title and text")
    return "\n".join(reader.lines) + "\n"


# ---- the CTE site's designated-school list --------------------------------------------------

class _DctsReader(HTMLParser):
    """The page's <h1>, then the post-content block: paragraphs, headings and list items one line each (a link's target
    follows its text in brackets), and the table one line per row with the cells joined by ' | '. Menus, the breadcrumb
    and the footer are outside the block and are not read."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = []
        self.cur: list[str] = []
        self.cells: list[str] = []
        self.in_h1 = self.in_content = self.in_cell = False
        self.href = None
        self.tables = 0
        self.div_depth = 0

    def _flush(self):
        line = " ".join("".join(self.cur).replace("\xa0", " ").split())
        self.cur = []
        if line:
            self.lines.append(line)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1" and a.get("id") == "awb-ptb-heading":
            self.in_h1 = True
        if tag == "div" and a.get("class") == "post-content":
            self.in_content, self.div_depth = True, 0
        if not self.in_content:
            return
        if tag == "div":
            self.div_depth += 1
        if tag == "table":
            self.tables += 1
        if tag in ("td", "th"):
            self._flush()
            self.in_cell, self.cur = True, []
        elif tag in ("p", "li", "h2", "h3", "tr", "br"):
            self._flush()
        if tag == "a":
            self.href = a.get("href")

    def handle_endtag(self, tag):
        if tag == "h1" and self.in_h1:
            self.in_h1 = False
            self._flush()
        if not self.in_content:
            return
        if tag in ("td", "th"):
            self.cells.append(" ".join("".join(self.cur).replace("\xa0", " ").split()))
            self.cur, self.in_cell = [], False
        elif tag == "tr":
            if self.cells:
                self.lines.append(" | ".join(self.cells))
            self.cells = []
        elif tag in ("p", "li", "h2", "h3"):
            self._flush()
        if tag == "a" and self.href and not self.in_cell:
            self.cur.append(f" [{self.href}]")
            self.href = None
        if tag == "div":
            self.div_depth -= 1
            if self.div_depth < 0:
                self.in_content = False

    def handle_data(self, data):
        if self.in_h1 or self.in_content:
            self.cur.append(data)


def dcts_html_to_text(raw: bytes) -> str:
    reader = _DctsReader()
    reader.feed(raw.decode("utf-8"))
    reader._flush()
    if not reader.tables:
        raise ValueError("no table of designated schools on the page")
    return "\n".join(reader.lines) + "\n"


# ---- the Perkins V state plan: one PDF cut at printed lines ---------------------------------

# CCCS's PDF prints the federal Plan Guide's prompts (the item text of the Guide, with its statutory citation) in bold
# italic above each of the state's answers in section II. They are left out line by line (docs/spec.md, Perkins plans 2).
# The four numbered item titles of block B are the Guide's headings and stay. The reader finds the prompt lines in the
# PDF's own font styling (`pdftohtml -xml`) and removes the same printed lines from `pdftotext -layout`; a prompt line it
# cannot find in the layout text is an error, so the Guide's wording never stays in a document by accident.
_PLAN_IDENTITY = "Colorado Perkins V State Plan"
_ITEM_TITLES = ("State\u2019s Vision for Education and Workforce Development.",
                "Implementing Career and Technical Education Programs and Programs of Study.",
                "Meeting the Needs of Special Populations.", "Preparing Teachers and Faculty.")
_FIRST_APPENDIX = "Appendix A - Colorado\u2019s Work-Based Learning Continuum"
END_OF_FILE = "[end of file]"          # a slice's section_end_before that runs the block to the last page


def _key(line: str) -> str:
    """A line's letters and digits, for matching the same line read by pdftotext and by pdftohtml."""
    return re.sub(r"\W+", "", line.translate(str.maketrans(_LIGATURES))).casefold()


def _prompt_keys(raw: bytes) -> list[tuple[int, list[str]]]:
    """(page, keys) for every visual line of the Plan Guide's prompts: a line with a bold-italic element, whose
    elements are all within a few points of its top. The four item titles are not prompts."""
    with tempfile.TemporaryDirectory() as tmp:                 # pdftohtml cannot read standard input
        pdf = Path(tmp) / "plan.pdf"
        pdf.write_bytes(raw)
        xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], capture_output=True,
                             check=True).stdout.decode("utf-8", "replace")
    out = []
    page = 0
    pages: dict[int, list[tuple[int, int, bool, str]]] = {}
    for m in re.finditer(r'<page number="(\d+)"|<text top="(\d+)" left="(\d+)"[^>]*>(.*?)</text>', xml, flags=re.S):
        if m.group(1):
            page = int(m.group(1))
            continue
        inner = m.group(4)
        text = html_mod.unescape(re.sub(r"<[^>]+>", "", inner))
        pages.setdefault(page, []).append((int(m.group(2)), int(m.group(3)),
                                           "<i>" in inner and "<b>" in inner and bool(text.strip()), text))
    for number, elements in sorted(pages.items()):
        keys, seen = [], []
        for top, _, styled, _ in elements:
            if not styled or any(abs(top - t) <= 4 for t in seen):
                continue
            seen.append(top)
            line = " ".join(" ".join(t for tp, _, _, t in sorted(elements, key=lambda e: e[1]) if abs(tp - top) <= 4).split())
            if _squash(re.sub(r"^\d+\.\s*", "", line)) in map(_squash, _ITEM_TITLES):
                continue
            if _key(line):
                keys.append(_key(line))
        if keys:
            out.append((number, keys))
    return out


def _plan_pages(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, with the prompt lines removed, after the checks that the
    file is the plan and that no page lacks a text layer."""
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
        raise ValueError(f"PDF is not the Colorado Perkins V plan: {_PLAN_IDENTITY!r} is not printed in it")
    # The Guide's prompts are in the narrative (section II) only; bold italic in the glossary or an appendix is the
    # state's own text. The narrative begins at the page that prints "Narrative Descriptions" as a line of its own (the
    # table of contents prints it in capitals, with a page number) and ends where the first appendix begins.
    first = next((n for n, page in enumerate(pages, 1)
                  if _squash("Narrative Descriptions") in [_squash(l) for l in page.split("\n")]), None)
    app = next((n for n, page in enumerate(pages, 1)
                if _squash(_FIRST_APPENDIX) in [_squash(l) for l in page.split("\n")]), None)
    if (app is None or first is None) and any(n for n, _ in _prompt_keys(raw)):
        raise ValueError(f"'Narrative Descriptions' or {_FIRST_APPENDIX!r} is not printed as a line of its own: the "
                         f"PDF's layout changed, and the narrative's bounds are not known")
    for number, keys in _prompt_keys(raw):
        if (first is not None and number < first) or (app is not None and number >= app):
            continue
        plines = pages[number - 1].split("\n")
        for key in keys:
            at = next((i for i, l in enumerate(plines) if _key(l) == key), None)
            if at is None:
                raise ValueError(f"prompt line {key[:50]!r} (page {number}) is not found in the layout text: the "
                                 f"PDF's layout changed, and the Guide's wording would stay in the document")
            del plines[at]
        pages[number - 1] = "\n".join(plines)
    return pages


def _find(squashed: list[str], marker: str, start: int) -> int | None:
    """Index of the first run of consecutive non-empty lines from `start` that equals the marker's lines, comparing
    whitespace-insensitively (a marker may span several printed lines)."""
    want = [_squash(l) for l in marker.split("\n") if l.strip()]
    for i in range(start, len(squashed) - len(want) + 1):
        if squashed[i:i + len(want)] == want:
            return i
    return None


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it
    (printed lines of `pdftotext -layout`, whole lines compared without regard to spacing, either may span several
    lines), blank edges removed. `section_end_before` of END_OF_FILE runs the block to the end of the file."""
    text = "\n".join(_plan_pages(raw))
    lines = [l.rstrip() for l in text.split("\n")]
    idx = [i for i, l in enumerate(lines) if l.strip()]            # positions of non-empty lines
    squashed = [_squash(lines[i]) for i in idx]
    a = _find(squashed, slice_["section_start"], 0)
    if a is None:
        raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the PDF")
    if slice_["section_end_before"] == END_OF_FILE:
        stop = len(lines)
    else:
        b = _find(squashed, slice_["section_end_before"], a + len([l for l in slice_["section_start"].split("\n") if l.strip()]))
        if b is None:
            raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section "
                             f"start {slice_['section_start']!r}")
        stop = idx[b]
    block = "\n".join(lines[idx[a]:stop])
    return re.sub(r"\n{3,}", "\n\n", block).strip("\n") + "\n"


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    if fmt == "html" and host == "cccs.edu" and doc_type in ("policy", "procedure"):
        return policy_html_to_text(raw)
    if fmt == "html" and host == "cteincolorado.org" and doc_type == "procedure":
        return dcts_html_to_text(raw)
    return None


_EFF = re.compile(r"\beff\. (\d{1,2})/(\d{1,2})/(\d{4})\b")


def effective_date(text, doc_type):
    """A rule's History lists `eff. MM/DD/YYYY` lines oldest first; the last one is when its current text took effect.
    Policies and procedures print an `EFFECTIVE:` label, which the shared reader takes."""
    if doc_type != "rule":
        return UNHANDLED
    dates = _EFF.findall(text)
    if not dates:
        return None
    month, day, year = (int(g) for g in dates[-1])
    return f"{year:04d}-{month:02d}-{day:02d}"


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        # The cut is a block of a file whose identity the reader checked; the block must print its own title as a line
        # of its own (the table of contents prints every title, but with a page number after it).
        if _squash(src["title"]) not in [_squash(l) for l in text.splitlines()]:
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['title']!r} "
                             f"is not a line of the block cut from it")
        return True
    if src["doc_type"] == "rule" and re.fullmatch(r"\d+ CCR \d+-\d+", src["citation"]):
        # the shared check then reads the title; the number must be printed whole (1504-2 is not 1504-20)
        if not re.search(r"(?<![\d-])" + re.escape(src["citation"]) + r"(?![\d-])", " ".join(text.split())):
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['citation']} is not printed in it")
    if src["doc_type"] in ("policy", "procedure") and re.fullmatch(r"(?:BP|SP) [\d-]+[a-z]?", src["citation"]):
        # the page prints its number on a line of its own; the shared check then reads the title
        if src["citation"] not in text.splitlines():
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['citation']} is not a line of "
                             f"its text")
    return False


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        end = ("the end of the file" if sl["section_end_before"] == END_OF_FILE
               else f"the line before the first printed '{mark(sl['section_end_before'])}'")
        return (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
                f"'{mark(sl['section_start'])}' to {end}. The federal Plan Guide's prompt wording, which the PDF sets in "
                "bold italic above each answer, is left out line by line (docs/spec.md, Perkins plans 2); the four "
                "numbered item titles of block B stay. Figures and pictures in the PDF have no text and add none here.")
    return ""


def notes(src, fmt, text):
    if fmt != "html":
        return None
    if "cccs.edu" in src["url"]:
        return ("Text taken from the page's <main> element, from its title (the <h1>) to the block that holds the share "
                "links (the site's menus, breadcrumb, print button, footer and share links are not read), one line per "
                "paragraph or line break; a list item is a line that starts with a bullet character, indented two spaces "
                "for each level of nesting.")
    if "cteincolorado.org" in src["url"]:
        return ("The page's title, then the text of its main content block down to the end of the table, one line per "
                "paragraph, heading or list item (a link's target follows its text in brackets; the application form the "
                "link opens is a blank form and is not read), and the table one line per row with the cells joined by "
                "' | '. The site's menus, sidebar and footer are not read.")
    return None
