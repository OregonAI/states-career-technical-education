"""Alaska: the Legislature's print pages of the Alaska Statutes and the Administrative Code, the Governor's
administrative order page, DEED's TSA list table, the Perkins V plan's blocks cut from DEED's one PDF, and the
identity checks and printed dates for them. PDFs (whole) are the shared reader's (`ingest_common`), Word files the
toolkit's (`corpus_toolkit.docx_to_text`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import html as html_mod
import re
import subprocess
import tempfile
from pathlib import Path

from src.ingest_common import _LIGATURES, _MONTHS as _MONTH_NAMES, MIN_PDF_WORDS, _squash
from src.states import UNHANDLED


def _decode(raw: bytes) -> str:
    """The Legislature's print pages declare no charset. The statute pages are Windows-1252 (curly quotes are
    0x93 and 0x94, the section sign 0xa7), the Administrative Code pages are UTF-8: UTF-8 first, and a byte
    that is neither is an error, not a replacement character."""
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252")


def _squash_line(s: str) -> str:
    return " ".join(html_mod.unescape(s).replace("\xa0", " ").split())


# ---- the Legislature's print pages: AS and AAC ----------------------------------------------

_MONTHS = _MONTH_NAMES.split("|")
_ARTICLE = "\x00ARTICLE "
_STAT_HEAD = re.compile(r"^Sec\. (\d+\.\d+\.\d+[A-Z]?)\.(?:\s|$)")
_RULE_HEAD = re.compile(r"^(\d+) AAC (\d+\.\d+)\.(?:\s|$)")


def akleg_html_to_text(raw: bytes) -> str:
    """One line per source paragraph. The statute print page separates paragraphs with <BR>, the Code's with
    newlines inside <p>; markup, spacing and non-breaking spaces are removed and runs of white space (the
    indentation of a subparagraph) collapse to one space. The print page of a statute ends with the heading of
    the next article (`<h7>`); that heading is not part of the section and is dropped, one inside a range is kept."""
    page = _decode(raw)
    page = re.sub(r"<h7[^>]*>(.*?)</h7>", lambda m: "\n" + _ARTICLE + m.group(1) + "\n", page, flags=re.S | re.I)
    page = re.sub(r"<br\s*/?>|</?(?:p|div|h[1-6])\b[^>]*>", "\n", page, flags=re.I)
    page = re.sub(r"<[^>]+>", "", page)
    lines = []
    for line in page.split("\n"):
        marked = line.startswith(_ARTICLE)
        line = _squash_line(line.replace(_ARTICLE, ""))
        if line:
            lines.append(_ARTICLE + line if marked else line)
    while lines and lines[-1].startswith(_ARTICLE):
        lines.pop()
    lines = [l.replace(_ARTICLE, "") for l in lines]
    if not any(_STAT_HEAD.match(l) or _RULE_HEAD.match(l) for l in lines):
        raise ValueError("Alaska print page has no section heading: the page layout changed or it is not a "
                         "statute or rule page")
    return "\n".join(lines) + "\n"


_AS_CHAPTER = re.compile(r"AS (\d+\.\d+)")
_AS_SECTION = re.compile(r"AS (\d+\.\d+\.\d+[A-Z]?)")
_AS_RANGE = re.compile(r"AS (\d+\.\d+\.\d+[A-Z]?) - (\d+\.\d+\.\d+[A-Z]?)")


def _check_statute(src, text, what_is):
    """The page prints `Sec. N.` headings. A section is the page with that one heading; a range opens on its
    first section and its last heading is its last; a chapter prints only sections of that chapter, opening on the
    section the entry's url asks for (`secStart`)."""
    cite = src["citation"]
    heads = [m.group(1) for l in text.splitlines() if (m := _STAT_HEAD.match(l))]
    bad = ValueError(f"{src['id']}: {what_is} is not {cite}: it prints sections {heads[:1]}..{heads[-1:]} "
                     f"({len(heads)} headings)")
    if m := _AS_SECTION.fullmatch(cite):
        ok = heads == [m.group(1)]
    elif m := _AS_RANGE.fullmatch(cite):
        ok = bool(heads) and heads[0] == m.group(1) and heads[-1] == m.group(2)
    elif m := _AS_CHAPTER.fullmatch(cite):
        start = re.search(r"secStart=([\w.]+)", src.get("url") or "")
        ok = (bool(heads) and all(h.startswith(m.group(1) + ".") for h in heads)
              and (not start or heads[0] == start.group(1)))
    else:
        raise AssertionError(cite)           # unreachable: check_identity routes only by a full match of these forms
    if not ok:
        raise bad
    return False                              # the shared check then needs the title or identity_text in the text


_AAC_RULE = re.compile(r"(\d+) AAC (\d+\.\d+)")
_AAC_RANGE = re.compile(r"(\d+) AAC (\d+\.\d+) - (\d+) AAC (\d+\.\d+)")


def _check_rule(src, text, what_is):
    """A rule is the page with that one heading; a range opens on its first rule and its last heading is its
    last, every heading in the same title of the Code."""
    cite = src["citation"]
    heads = [f"{m.group(1)} AAC {m.group(2)}" for l in text.splitlines() if (m := _RULE_HEAD.match(l))]
    if m := _AAC_RULE.fullmatch(cite):
        ok = heads == [cite]
    elif m := _AAC_RANGE.fullmatch(cite):
        first, last = f"{m.group(1)} AAC {m.group(2)}", f"{m.group(3)} AAC {m.group(4)}"
        ok = (bool(heads) and heads[0] == first and heads[-1] == last
              and all(h.startswith(f"{m.group(1)} AAC ") for h in heads))     # one title, read from the bytes
    else:
        raise AssertionError(cite)           # unreachable: check_identity routes only these forms
    if not ok:
        raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints {heads[:1]}..{heads[-1:]} "
                         f"({len(heads)} headings)")
    return False                              # the shared check then needs the title or identity_text in the text


# ---- the Governor's administrative order page -------------------------------------------------

def order_html_to_text(raw: bytes) -> str:
    """The page's title (`<h1 class="entry-title">`) and its content block (`et_pb_post_content`, up to the sidebar
    column): one line per paragraph or <br>. The menus, the footer, scripts and the sidebar list of governors
    around them are not the order."""
    page = _decode(raw)
    title = re.search(r'<h1 class="entry-title">(.*?)</h1>', page, flags=re.S)
    body = re.search(r'class="[^"]*\bet_pb_post_content\b[^"]*"[^>]*>', page)
    if not title or not body:
        raise ValueError("Alaska order page has no title and content block: the page layout changed")
    region = page[body.end():]
    end = region.find('<div class="et_pb_column')
    region = region[:end] if end >= 0 else region
    region = re.sub(r"<br\s*/?>|</?(?:p|div)\b[^>]*>", "\n", region, flags=re.I)
    region = re.sub(r"<[^>]+>", "", region)
    lines = [_squash_line(re.sub(r"<[^>]+>", "", title.group(1)))]
    lines += [l for l in map(_squash_line, region.split("\n")) if l]
    return "\n".join(lines) + "\n"


_TAKES_EFFECT = re.compile(rf"\bThis order takes effect on ({_MONTH_NAMES}) (\d{{1,2}}), (\d{{4}})\b")


def _order_effective_date(text):
    if m := _TAKES_EFFECT.search(text):
        return f"{int(m.group(3)):04d}-{_MONTHS.index(m.group(1)) + 1:02d}-{int(m.group(2)):02d}"
    return None


# ---- DEED's Complete TSAs List: one HTML table -----------------------------------------------

def tsa_html_to_text(raw: bytes) -> str:
    """The list's legend, then its table, one line per row with the cells joined by ' | '. The last column's link
    text is a placeholder (the header says the full url is in the downloadable file), so the link's target follows
    it in brackets. The portal's menus, buttons and footer around the form are not the list."""
    page = _decode(raw)
    legend = re.search(r"<legend>(.*?)</legend>", page, flags=re.S)
    table = re.search(r"<table\b[^>]*>(.*?)</table>", page, flags=re.S)
    if not legend or not table:
        raise ValueError("Alaska TSA page has no TSA table: the page layout changed or it is a log-in page")
    lines = [_squash_line(re.sub(r"<[^>]+>", "", legend.group(1)))]
    for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", table.group(1), flags=re.S):
        cells = re.findall(r"<t[hd]\b[^>]*>(.*?)</t[hd]>", row, flags=re.S)
        if len(cells) != 5:
            raise ValueError(f"Alaska TSA row has {len(cells)} cells, not 5: {_squash_line(row)[:60]!r}")
        out = []
        for cell in cells:
            text = _squash_line(re.sub(r"<[^>]+>", "", cell))
            if href := re.search(r'<a\b[^>]*\bhref="([^"]*)"', cell):
                text += f" [{html_mod.unescape(href.group(1))}]"
            out.append(text)
        lines.append(" | ".join(out))
    return "\n".join(lines) + "\n"


# ---- the Perkins V state plan: one PDF cut at the Plan Guide's blocks ----------------------------

# DEED's PDF prints the federal Plan Guide's prompts in blue italics (#2e5395) above each of the state's answers in
# sections II and III. The seed entries cut the PDF at printed lines (`slice`); the prompt wording is left out of every
# cut (docs/spec.md, Perkins plans 2). Pages 57 and 58 print the blank CTEPS form as a picture: they are the only
# pages of this PDF without a text layer (page images viewed 2026-11-20). The shared to_text does not hand a seed entry's
# `no_text_pages` or `identity_text` to a PDF-slice hook, so the reader holds both here, checks them both ways (a listed
# page that has text is refused, as in ingest_common.pdf_to_text) and a test ties every slice entry's seed values to them.
_PLAN_BLANK_PAGES = (57, 58)
_PLAN_IDENTITY = "Alaska Perkins V Plan"
_GUIDE_BLUE = "#2e5395"
_BLOCK_HEADING = re.compile(r"[A-D]\. \S")                  # A. Plan Development and Consultation, D. Accountability...
_ITEM_TITLES = ("1. State\u2019s Vision for Education and Workforce Development",
                "2. Implementing Career and Technical Education Programs and Programs of Study",
                "3. Meeting the Needs of Special Populations", "4. Preparing Teachers and Faculty")
_GUIDE_TABLES = "Table 1: Checklist of Items Required in Perkins V State Plans"


def _key(line: str) -> str:
    """A line's letters and digits, for matching the same line read by pdftotext and by pdftohtml."""
    return re.sub(r"\W+", "", line.translate(str.maketrans(_LIGATURES))).casefold()


def _prompt_lines(raw: bytes) -> list[tuple[int, list[str]]]:
    """(page, keys) for every visual line of the Plan Guide's prompts: a line that has an element in the guide's blue
    and italic, with every element of the page within a few points of its top. A block heading (`A. Plan
    Development and Consultation`) and the four numbered item titles of block B are the guide's headings, not its
    prompts, and stay."""
    with tempfile.TemporaryDirectory() as tmp:                 # pdftohtml cannot read standard input
        pdf = Path(tmp) / "plan.pdf"
        pdf.write_bytes(raw)
        xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], capture_output=True,
                             check=True).stdout.decode("utf-8", "replace")
    return _prompt_lines_from_xml(xml)


def _prompt_lines_from_xml(xml: str) -> list[tuple[int, list[str]]]:
    blue = set(re.findall(r'<fontspec id="(\d+)"[^>]*color="' + _GUIDE_BLUE + '"', xml))
    pages: dict[int, list[tuple[int, int, bool, str]]] = {}
    page = 0
    for m in re.finditer(r'<page number="(\d+)"|<text top="(\d+)" left="(\d+)"[^>]*font="(\d+)">(.*?)</text>', xml, flags=re.S):
        if m.group(1):
            page = int(m.group(1))
            continue
        text = html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(5)))
        pages.setdefault(page, []).append((int(m.group(2)), int(m.group(3)),
                                           m.group(4) in blue and "<i>" in m.group(5) and bool(text.strip()), text))
    out = []
    for number, elements in sorted(pages.items()):
        keys, seen = [], []
        for top, _, is_blue, _ in elements:
            if not is_blue or any(abs(top - t) <= 4 for t in seen):       # one line, however many blue elements
                continue
            line = " ".join(" ".join(t for tp, _, _, t in sorted(elements, key=lambda e: e[1]) if abs(tp - top) <= 4).split())
            seen.append(top)
            if _BLOCK_HEADING.match(line) or _squash(line) in map(_squash, _ITEM_TITLES):
                continue
            if _key(line):
                keys.append(_key(line))
        if keys:
            out.append((number, keys))
    return out


def _plan_layout(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, with the prompt lines removed, after the checks that the
    file is the plan and that every page without a text layer is a page this entry knows is a picture."""
    text = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True,
                          check=True).stdout.decode("utf-8", "replace").translate(str.maketrans(_LIGATURES))
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()
    empty = [n for n, page in enumerate(pages, 1) if not page.split()]
    if unknown := [n for n in empty if n not in _PLAN_BLANK_PAGES]:
        raise ValueError(f"PDF page(s) {', '.join(map(str, unknown))} have no text layer (a scan or a figure the "
                         f"Alaska reader does not know): needs OCR or a look, not a silent gap")
    if listed := [n for n in _PLAN_BLANK_PAGES if n <= len(pages) and n not in empty]:
        raise ValueError(f"the Alaska reader lists page(s) {', '.join(map(str, listed))} as having no text layer but the "
                         f"PDF has text there")
    if len(" ".join(pages).split()) < MIN_PDF_WORDS:
        raise ValueError("PDF has no text layer (a scan): needs OCR, make the entry a stub")
    if _squash(_PLAN_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the Alaska Perkins V plan: {_PLAN_IDENTITY!r} is not printed in it")
    for number, keys in _prompt_lines(raw):
        lines = pages[number - 1].split("\n")
        for key in keys:
            at = next((i for i, l in enumerate(lines) if _key(l) == key), None)
            if at is None:
                raise ValueError(f"prompt line {key[:50]!r} (page {number}) is not found in the layout text: the "
                                 f"PDF's layout changed, and the Guide's wording would stay in the document")
            del lines[at]
        pages[number - 1] = "\n".join(lines)
    return pages


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it
    (both printed lines of `pdftotext -layout`, which may span two lines), with form feeds, trailing space and runs of
    blank lines treated as the shared PDF reader treats them. The cover block also stops before the Plan Guide's two
    checklist tables, which are the guide's, not the state's."""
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
    block = text[start:stop]
    if (tables := block.find(_GUIDE_TABLES)) >= 0:
        block = block[:tables]
    return block.strip("\n") + "\n"


_PLAN_VERSION = re.compile(r"^\s*(Approved (?:" + _MONTH_NAMES + r") \d{1,2}, \d{4})\s*$", flags=re.M)


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    if fmt == "html" and doc_type in ("statute", "rule"):
        return akleg_html_to_text(raw)
    if fmt == "html" and doc_type == "executive_order":
        return order_html_to_text(raw)
    if fmt == "html" and doc_type == "procedure":
        return tsa_html_to_text(raw)
    return None


def check_identity(src, text, what_is):
    cite = src["citation"]
    if src["doc_type"] == "statute" and any(r.fullmatch(cite) for r in (_AS_SECTION, _AS_RANGE, _AS_CHAPTER)):
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "rule" and (_AAC_RULE.fullmatch(cite) or _AAC_RANGE.fullmatch(cite)):
        return _check_rule(src, text, what_is)
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        # The cut is a block of a file whose identity to_text already checked; the block must print its own title as a
        # line of its own (the cover's table of contents prints every block title, but with a dot leader and a page).
        title, lines, start = _squash(src["title"]), [_squash(l) for l in text.splitlines()], _squash(src["slice"]["section_start"])
        # an appendix's title wraps over lines: it extends the printed heading the cut opens on
        if title not in lines and not (title.startswith(start) and lines and lines[0] == start):
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['title']!r} "
                             f"is not a line of the block cut from it")
        return True
    if src["doc_type"] == "policy" and (src.get("identity_text") or "").startswith("RESOLUTION NUMBER "):
        # The 2010 CTE plan reprints resolution 10-03 whole, so the number alone is not the resolution's identity: the
        # resolution is the file that opens on its number.
        first = text.splitlines()[0] if text.strip() else ""
        if _squash(first) != _squash(src["identity_text"]):
            raise ValueError(f"{src['id']}: {what_is} is not {src['identity_text']}: it opens {first[:60]!r}")
        return False
    if src["doc_type"] == "executive_order":
        first = text.splitlines()[0] if text.strip() else ""
        if _squash(first) != _squash(src["title"]):          # a substring check would let "No. 9" match "No. 96"
            raise ValueError(f"{src['id']}: {what_is} is not {src['title']}: its title is {first[:60]!r}")
        return False
    return False


def effective_date(text, doc_type):
    if doc_type == "rule":
        return None                           # the print page prints no history; its prose says "effective date"
    if doc_type == "executive_order":
        return _order_effective_date(text)
    return UNHANDLED


def source_version(text, doc_type, fmt):
    """The plan's title page prints `Approved July 1, 2020` on a line of its own; no other block does."""
    if doc_type == "perkins_plan" and (m := _PLAN_VERSION.search(text)):
        return m.group(1)
    return None


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        return (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
                f"'{mark(sl['section_start'])}' to the line before the first printed '{mark(sl['section_end_before'])}'. The "
                "federal Plan Guide's prompt wording, which the PDF sets in blue italics above each answer, is left out "
                "line by line (docs/spec.md, Perkins plans 2); block headings and the four numbered item titles of "
                "block B stay. The Guide's two checklist tables (Tables 1 and 2) printed after the cover page are left "
                "out of the cover block.")
    return ""


def notes(src, fmt, text):
    if src["doc_type"] in ("statute", "rule"):
        return ("Text taken from the Legislature's print page for the section range in the source url (the ordinary page is a "
                "script-loaded shell with no text). One line per source paragraph or <br>; markup, spacing and non-breaking "
                "spaces removed, runs of white space (a subparagraph's indentation) collapsed to one space. The page "
                "declares no charset: it is read as UTF-8, or as Windows-1252 where it is not UTF-8 (the Statutes' curly "
                "quotes and section signs). A heading of the next article that the page prints after the last section is "
                "dropped.")
    if src["doc_type"] == "executive_order":
        return ("Text taken from the page's title and content block (the menus, footer and sidebar list of governors "
                "are not read), one line per paragraph or <br>.")
    if src["doc_type"] == "procedure":
        return ("The list's legend and table, one line per row with the cells joined by ' | '. The last column's link text is "
                "a placeholder (its header says the full url is in the downloadable file), so the link's target follows it "
                "in brackets. The portal's menus, download button and footer are not read.")
    return None
