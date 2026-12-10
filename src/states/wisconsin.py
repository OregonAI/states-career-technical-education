"""Wisconsin: the Legislature's statute and administrative-code PDFs, the WTCS Board Policy Manual and the Perkins
state plan PDF (all cut by printed text), and the DPI web pages. Other PDFs and Word files are the shared readers'
(`ingest_common`, `corpus_toolkit.docx_to_text`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import datetime
import re
import subprocess
from html.parser import HTMLParser

from src import html_reader as hr
from src import perkins_pdf
from src.ingest_common import _LIGATURES, _squash
from src.states import UNHANDLED

LEGIS_HOST = "docs.legis.wisconsin.gov"
START_OF_FILE = "[start of file]"
END_OF_FILE = "[end of file]"


# ---- reading a PDF -------------------------------------------------------------------------

def _raw_pdf_lines(raw: bytes) -> list[str]:
    """`pdftotext -raw`: the content stream's order. The Legislature's PDFs print two columns, and -layout reads
    across them, mixing the columns line by line; -raw reads one column and then the other. It keeps a hyphen at a
    line end as printed (the default mode removes it, and turns `full-time` into `fulltime`). Trailing spaces removed;
    ligature glyphs written as their letters."""
    text = subprocess.run(["pdftotext", "-raw", "-", "-"], input=raw, capture_output=True,
                          check=True).stdout.decode("utf-8", "replace")
    text = text.translate(str.maketrans(_LIGATURES)).replace("\f", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    if len(" ".join(lines).split()) < 30:
        raise ValueError("PDF has no text layer (a scan): needs OCR, make the entry a stub")
    return lines


# ---- DPI web pages ---------------------------------------------------------------------------

_BLOCKS = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li", "dl", "dt", "dd", "br", "table", "tr",
           "blockquote", "section", "article", "main"}
_SKIPPED = {"script", "style", "noscript", "svg"}      # <img> is a void tag with no text: nothing to skip


# Left private on purpose (issue #108, owner ruling): the shared reader (`html_reader`), given the dot bullet `\u2022 `, would
# change 8 lines of wi-dpi-cte-equivalency: it restores the marker on 3 `<li><h2>` items that this reader writes without
# one, and it indents 5 lines that a `<br>` continues inside a list item (this reader writes them at column 0). Whether
# Wisconsin's bullet is `\u2022 ` or `- `, and whether a lost marker is restored or a continuation indented, is the owner's
# decision; until it is made this reader keeps the document as it is. (wi-dpi-wbl-criteria's one picture is no reason:
# `skip=img`, as California does, reads that page identically.)
class _Body(HTMLParser):
    """The text of a Drupal page's title and body: one line per block element, list items as `• ` (or `1. ` in an
    ordered list; a nested list is indented two spaces a level), links as their text, pictures not read."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = []
        self.buf: list[str] = []
        self.lists: list[list] = []            # [kind, count] per open list
        self.prefix = ""
        self.skip = 0

    def flush(self):
        line = " ".join("".join(self.buf).split())
        self.buf = []
        if line:
            self.lines.append(self.prefix + line)
        self.prefix = ""

    def handle_starttag(self, tag, attrs):
        if tag in _SKIPPED:
            self.skip += 1
            return
        if tag in _BLOCKS:
            self.flush()
        if tag in ("ul", "ol"):
            self.lists.append([tag, 0])
        elif tag == "li" and self.lists:
            kind = self.lists[-1]
            kind[1] += 1
            self.prefix = "  " * (len(self.lists) - 1) + ("• " if kind[0] == "ul" else f"{kind[1]}. ")

    def handle_endtag(self, tag):
        if tag in _SKIPPED:
            self.skip = max(0, self.skip - 1)
            return
        if tag in _BLOCKS:
            self.flush()
        if tag in ("ul", "ol") and self.lists:
            self.lists.pop()

    def handle_data(self, data):
        if not self.skip:
            self.buf.append(data)


def dpi_html_to_text(raw: bytes) -> str:
    """A DPI page: from its one <h1> (the page title) to the end of <main>. The site navigation, breadcrumb, footer
    and scripts are outside that. A page without both is refused."""
    page = hr.decode(raw)
    start, end = page.find("<h1"), page.find("</main>")
    if start < 0 or end < start:
        raise ValueError("DPI page has no <h1> title inside its <main>: the page layout changed or the page is not the "
                         "one cited (an access-denied or error page)")
    parser = _Body()
    parser.feed(page[start:end])
    parser.close()
    parser.flush()
    return "\n".join(parser.lines) + "\n"


# ---- the Legislative Reference Bureau's text layer ---------------------------------------------

_TYPOGRAPHIC = re.compile("[\u2018\u2019\u201c\u201d]")


def _restore_quotes(lines: list[str]) -> list[str]:
    """Some of the Bureau's chapter PDFs (TCS 3, TCS 9, PI 20, PI 26) carry a text layer in which the quotation marks and
    apostrophes of one font are the letters X (open), Y (close) and an open bracket (apostrophe): `XBoardY means`,
    `district[s`. They are written as the marks they are drawn as. A chapter whose text has real typographic marks
    is left alone (its X is a roman numeral: `Subchapter XI`). A Y right after the opening X is the capital letter of
    the quoted word (`XYouth options programY`), not the close. An X that opens and is never closed is refused: the
    pairing is how this is known to be a quotation."""
    text = "\n".join(lines)
    if _TYPOGRAPHIC.search(text) or not re.search(r"(?<=[a-z.,;])Y", text):
        return lines
    out, inside, opened = [], False, -1
    for n, ch in enumerate(text):
        prev, nxt = text[n - 1] if n else " ", text[n + 1] if n + 1 < len(text) else " "
        if ch == "X" and not inside and not (prev.isalnum() or prev in "'-") and nxt.isalpha() \
                and not re.match(r"[IVX]+\b", text[n + 1:n + 6]):
            out.append("\u201c")
            inside, opened = True, n
        elif ch == "Y" and inside and n > opened + 1 and (prev.isalnum() or prev in ".,;)"):
            out.append("\u201d")
            inside = False
        elif ch == "[" and prev.isalpha():
            out.append("\u2019")
        else:
            out.append(ch)
    if inside:
        raise ValueError("a quotation opened with X is never closed with Y in the text layer: the quotation marks "
                         "cannot be restored, so the text would be a guess")
    return "".join(out).split("\n")


# ---- the Perkins plan: the federal Plan Guide's prompts --------------------------------------

_PLAN_HEADING = re.compile(r"\((?:[A-D]\.)[^)]*\)\s*:?\s*$")        # `Dual Enrollment (B.2.d.)`: the state's heading for an answer
_PLAN_BLOCK = re.compile(r"^[A-D]\. \S")                              # the Guide's block title that follows it
_PLAN_TITLE = re.compile(r"^\d+\. \S")                               # the Guide's numbered title (`2. Implementing ...`)
_PLAN_LIST_ITEM = re.compile(r"^\s{2,}(?:[a-z]|[ivx]+)\.\s")          # a lettered or roman item of a prompt, indented
_PLAN_PAGE_NUMBER = re.compile(r"^\s+\d{1,3}$")
_PLAN_GUIDE_EXTRA = re.compile(r"^(?:Include any other|Provide the eligible agency|As part of the (?:procedures|written response))")


def _skip_blank(lines: list[str], n: int) -> int:
    while n < len(lines) and (not lines[n].strip() or _PLAN_PAGE_NUMBER.match(lines[n])):
        n += 1
    return n


def without_plan_prompts(lines: list[str]) -> list[str]:
    """The Plan Guide's prompts are left out of a state's plan text (spec, Perkins plans 2). The plan PDF prints each
    answer under the state's heading that carries the Guide's number (`Dual Enrollment (B.2.d.)`), then the Guide's
    block title (`B. Program Administration and Implementation`), then the prompt, then the answer. The prompt is the
    paragraph after the block title, up to the first blank line, and goes on past a page break that falls inside it
    (its last line before the page number does not end in a full stop, a semicolon or a bracket), past the indented lettered items a line
    ending in a dash or a semicolon introduces, and past the Guide's own further instructions before the answer
    (`Include any other measure(s) ...`, `As part of the written response ...`). A numbered title of the Guide that
    precedes an indented lettered prompt (`2. Implementing ...`) is a title, not a prompt, and stays; so do page
    numbers and blank lines. A block whose heading is not followed by a block title is left as it is."""
    drop: set[int] = set()
    for h, line in enumerate(lines):
        if not _PLAN_HEADING.search(line):
            continue
        n = _skip_blank(lines, h + 1)
        if n >= len(lines) or not _PLAN_BLOCK.match(lines[n]):
            continue
        n = _skip_blank(lines, n + 1)
        after_title = _skip_blank(lines, n + 1)
        if _PLAN_TITLE.match(lines[n]) and after_title < len(lines) and _PLAN_LIST_ITEM.match(lines[after_title]):
            n += 1
        while n < len(lines):
            end = n
            while end < len(lines) and lines[end].strip() and not _PLAN_PAGE_NUMBER.match(lines[end]):
                end += 1
            drop.update(range(n, end))
            last = lines[end - 1].rstrip() if end > n else ""
            after = _skip_blank(lines, end)
            page_break = any(_PLAN_PAGE_NUMBER.match(l) for l in lines[end:after])
            n = after
            if n >= len(lines) or _PLAN_HEADING.search(lines[n]):
                break
            if not ((page_break and not last.endswith((".", ";", ")", "?"))) or last.endswith("\u2014")
                    or (_PLAN_LIST_ITEM.match(lines[n]) and last.endswith(";"))
                    or _PLAN_GUIDE_EXTRA.match(lines[n])):
                break
    return [l for i, l in enumerate(lines) if i not in drop]


# ---- cutting by printed text ---------------------------------------------------------------

_SECTION = re.compile(r"^(?:(?:PI|TCS) )?\d{1,3}\.\d{2,4}[A-Z]?$")     # 38.04, 106.273, PI 34.0374
_LEADER = re.compile(r"\.{4,}")                                          # a contents-list entry: dots, then a page number


def _norm(s: str) -> str:
    """Whitespace collapsed, typographic apostrophes and dashes written plainly; case kept."""
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u2013", "-").replace("\u2014", "-")
    return " ".join(s.split())


def _starts(line: str, marker: str) -> bool:
    """The line opens with `marker`, whole: the next character is not a letter or digit, and a section number is
    followed by a capitalised word (a running header prints `38.12 TECHNICAL COLLEGE SYSTEM`, a cross-reference
    `38.12 (2)`), so `38.12` is not `38.125`."""
    s, m = _norm(line), _norm(marker)
    if not s.startswith(m):
        return False
    rest = s[len(m):]
    if _SECTION.match(m):
        return bool(re.match(r" [A-Z][a-z]", rest))
    return not rest[:1].isalnum()


def cut_range(lines: list[str], start: str, end_before: str) -> tuple[int, int]:
    """(first, stop): the lines from the last line that opens with `start` to the line before the first later line that opens
    with `end_before`. A contents list prints the same headings first (the last is the body's; a contents entry
    with dot leaders is never one). `[start of file]` and `[end of file]` are the file's ends. A start or an end
    that is not printed refuses."""
    if start == START_OF_FILE:
        first = 0
    else:
        hits = [i for i, l in enumerate(lines) if _starts(l, start) and not _LEADER.search(l)]
        if not hits:
            raise ValueError(f"{start!r} is not printed at the start of a line in the PDF "
                             f"(the layout changed, the section was renumbered, or the slice is wrong)")
        first = hits[-1]
    if end_before == END_OF_FILE:
        stop = len(lines)
    else:
        stop = next((i for i in range(first + 1, len(lines))
                     if _starts(lines[i], end_before) and not _LEADER.search(lines[i])), None)
        if stop is None:
            raise ValueError(f"{end_before!r} does not follow {start!r} in the PDF: the slice would be a guess")
    return first, stop


def cut(lines: list[str], start: str, end_before: str) -> list[str]:
    first, stop = cut_range(lines, start, end_before)
    return lines[first:stop]


def _layout_pages(raw: bytes) -> list[list[str]]:
    """The lines of each page of the shared reader's `layout_pages` (`src.perkins_pdf`), trailing spaces removed."""
    return [[l.rstrip() for l in page.split("\n")] for page in perkins_pdf.layout_pages(raw)]


def _cut_pages(raw: bytes, start: str, end_before: str) -> list[str]:
    """`cut` over a single-column PDF. A page with no text (a picture page, like the Perkins plan's cover) that lies
    inside the cut is refused, because the document would silently lack it; one before the cut's first text or after
    its last is not in the cut."""
    pages = _layout_pages(raw)
    lines = [l for page in pages for l in page]
    first, stop = cut_range(lines, start, end_before)
    inside = _empty_pages_inside(pages, first, stop)
    if inside:
        raise ValueError(f"PDF page(s) {', '.join(map(str, inside))} have no text layer inside the cut: the document "
                         f"would silently lack them (a scan, or a figure page)")
    return lines[first:stop]


def _empty_pages_inside(pages: list[list[str]], first: int, stop: int) -> list[int]:
    """Numbers of the pages with no text that lie between the first and the last page that has text in the cut,
    where `first` and `stop` are line positions over all pages' lines joined."""
    owner = [n for n, page in enumerate(pages) for _ in page]
    lines = [l for page in pages for l in page]
    text_pages = sorted({owner[i] for i in range(first, stop) if lines[i].strip()})
    if not text_pages:
        return []
    return [n + 1 for n in range(text_pages[0], text_pages[-1] + 1) if not any(l.strip() for l in pages[n])]


def _text(lines: list[str]) -> str:
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip("\n") + "\n"


# ---- hooks (see src/states/__init__.py) ----------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == "dpi.wi.gov" and not slice_:
        return dpi_html_to_text(raw)
    if fmt == "pdf" and slice_:
        if host == LEGIS_HOST:
            lines = _raw_pdf_lines(raw)
            if doc_type == "rule":
                lines = _restore_quotes(lines)
            return _text(cut(lines, slice_["section_start"], slice_["section_end_before"]))
        lines = _cut_pages(raw, slice_["section_start"], slice_["section_end_before"])
        if doc_type == "perkins_plan":
            lines = without_plan_prompts(lines)
        if doc_type == "policy":
            lines = _without_trailing_category(lines, _policy_categories(raw))
        return _text(_repair_ligature_holes(lines))
    return None


_LIGATURE_HOLES = {"Certi\ufffdications": "Certifications", "Certi\ufffdicates": "Certificates"}


def _repair_ligature_holes(lines: list[str]) -> list[str]:
    """The DWD certification list's font has no Unicode mapping for its `fi` ligature, and pdftotext writes a replacement
    character: `Certi\ufffdications`. The two words it breaks are written as the words they are drawn as; any other
    replacement character is refused, because what it stands for is not known."""
    text = "\n".join(lines)
    for hole, word in _LIGATURE_HOLES.items():
        text = text.replace(hole, word)
    if "\ufffd" in text:
        at = text.index("\ufffd")
        raise ValueError(f"the PDF's text layer has an unreadable character (U+FFFD) near {text[max(0, at - 20):at + 20]!r}: "
                         f"the word cannot be restored")
    return text.split("\n")


def _policy_categories(raw: bytes) -> set[str]:
    """The Board Policy Manual's category headings (Governance, Programs, Finance ...): the contents-list entries that
    have dot leaders and are not policies."""
    return {m.group(1) for page in _layout_pages(raw) for l in page
            if (m := re.match(r"^(\S.*?)\s*\.{4,}\s*\d+$", l.rstrip())) and not m.group(1).startswith("Policy #")
            and m.group(1) != "PREFACE"}


def _without_trailing_category(lines: list[str], categories: set[str]) -> list[str]:
    """A policy's text ends where the next policy begins, but the manual prints a category heading (`Finance`) between
    the last policy of one category and the first of the next; it belongs to the next. It is dropped with the blank
    lines before it."""
    end = len(lines)
    while end and not lines[end - 1].strip():
        end -= 1
    if end and lines[end - 1].strip() in categories:
        end -= 1
    return lines[:end]


# ---- identity ------------------------------------------------------------------------------

def _dehyphenated(s: str) -> list[str]:
    """The text as a title would be matched: a line-end hyphen kept (`school-to-\nwork`) or removed (`tech-\nnical`),
    since the page does not say which it is."""
    return [_squash(s.replace("-\n", "-")), _squash(s.replace("-\n", ""))]


def _title_in(title: str, text: str) -> bool:
    return any(_squash(title) in v for v in _dehyphenated(text))


def check_identity(src, text, what_is):
    sl = src.get("slice")
    if not sl or src["doc_type"] not in ("statute", "rule", "policy", "perkins_plan"):
        return False
    lines = [l for l in text.splitlines() if l.strip()]
    first = _norm(lines[0]) if lines else ""
    start = sl["section_start"]
    if start != START_OF_FILE and not first.startswith(_norm(start)):
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: it opens on {first[:60]!r}, "
                         f"not on {start!r}")
    if src.get("identity_text") and _squash(src["identity_text"]) not in _squash(text):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['identity_text']!r} "
                         f"does not appear in its text")
    block = src["doc_type"] == "perkins_plan" or (src["doc_type"] in ("statute", "rule") and start != START_OF_FILE
                                                  and not _SECTION.match(start))
    if block:
        # A plan block, or a paragraph or subsection of a section: the first line (checked above) is the marker the cut
        # began at, so it cannot fail here. The identity is the phrase the seed names, or else the printed title.
        if not src.get("identity_text") and not _title_in(src["title"], text):
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['title']!r} does not appear in "
                             f"its text (and the entry names no identity_text)")
        return True
    if src["doc_type"] in ("statute", "rule") and start != START_OF_FILE:
        heads = [m.group(1) for l in lines if (m := re.match(r"^((?:(?:PI|TCS) )?\d{1,3}\.\d{2,4}[A-Z]?) [A-Z][a-z]", l))]
        last_cited = re.findall(r"(?:(?:PI|TCS) )?\d{1,3}\.\d{2,4}[A-Z]?", src["citation"])[-1]
        if not heads or heads[0] != start or heads[-1] != last_cited:
            raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: it opens on section "
                             f"{heads[0] if heads else None!r} and its last section heading is "
                             f"{heads[-1] if heads else None!r}")
    chapter = re.search(r"\bch\. ((?:PI|TCS) \d+)$", src["citation"])
    if chapter and f"Chapter {chapter.group(1)}" not in {_norm(l) for l in lines[:8]}:
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: its header is {lines[:3]!r}")
    title = src["title"]
    parts = re.split(r" and (?=\d)", title)                 # `38.01 Definitions. and 38.02 Establishment.`
    if not all(_title_in(p, text) for p in parts):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {title!r} does not appear in its text")
    return True


# ---- printed dates ---------------------------------------------------------------------------

_REGISTER = re.compile(r"^Register ((?:January|February|March|April|May|June|July|August|September|October|November|"
                       r"December) \d{4}) No\. (\d+)$", flags=re.M)
_EFF = re.compile(r"\beff\. (\d{1,2})-(\d{1,2})-(\d{2})\b")


def effective_date(text, doc_type):
    if doc_type == "policy":
        # The manual prints `Adopted <date>` and `Current Revision <date>` under a policy's heading; a few print
        # `Effective <date>` there instead. Only the last is an effective date.
        head = "\n".join(text.splitlines()[:4])
        if m := re.search(r"^Effective ((?:\w+) (\d{1,2}), (\d{4}))$", head, flags=re.M):
            return datetime.datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
        return None
    if doc_type != "rule":
        return UNHANDLED
    # A section's History lists its amendments oldest first; a date can wrap (`eff. 8-` / `1-24`). The date its
    # current text took effect is the last `eff.` date the History prints.
    if len(re.findall(r"^(?:(?:PI|TCS) )?\d{1,3}\.\d{2,4}[A-Z]? [A-Z][a-z]", text, flags=re.M)) != 1:
        return None                                    # a chapter is many rules, each with its own History
    flat = re.sub(r"(\d)-\n(\d)", r"\1-\2", text)
    last = flat.rfind("\nHistory: ")
    dates = _EFF.findall(flat[last:]) if last >= 0 else []
    if not dates:
        return None
    month, day, yy = (int(g) for g in dates[-1])
    return f"{2000 + yy if yy < 70 else 1900 + yy:04d}-{month:02d}-{day:02d}"


_ADOPTED = re.compile(r"^Adopted (\w+ \d{1,2}, \d{4})$", flags=re.M)
_REVISION = re.compile(r"^Current Revision (\w+(?: \d{1,2},)? \d{4})$", flags=re.M)


_REVISED = re.compile(r"\b(This process was revised as of (?:\w+ \d{1,2}, \d{4}))")


def source_version(text, doc_type, fmt):
    if fmt == "html" and (m := _REVISED.search(text)):
        return m.group(1)
    if doc_type == "policy":
        adopted, revised = _ADOPTED.search(text), _REVISION.search(text)
        printed = [s for s in (adopted and f"Adopted {adopted.group(1)}", revised and f"Current Revision {revised.group(1)}") if s]
        return "; ".join(printed) or None
    if doc_type == "rule" and (m := _REGISTER.search(text)):
        return f"Register {m.group(1)} No. {m.group(2)}"
    return None


def notes(src, fmt, text):
    if fmt == "html":
        return ("Text of the page from its <h1> title to the end of its <main> element: one line per paragraph, heading "
                "and list item (a bullet character, or the number in an ordered list; a nested list indented two "
                "spaces); links are read as their text and their addresses are not kept; pictures, the site navigation, "
                "breadcrumb and footer are not read. Documents the page links (forms, templates, handouts) are not part "
                "of this document.")
    return None


def extra_notes(src, fmt, text, eff, version):
    if fmt != "pdf" or not src.get("slice"):
        return ""
    sl = src["slice"]
    start = "the first line" if sl["section_start"] == START_OF_FILE else f"the line that begins {sl['section_start']!r}"
    end = "the last line" if sl["section_end_before"] == END_OF_FILE else \
        f"the line before the line that begins {sl['section_end_before']!r}"
    out = (f" The source is a whole {'chapter' if src['doc_type'] in ('statute', 'rule') else 'document'} PDF; this document "
           f"is its text from {start} to {end}, as extracted, with the page headers and footers that fall inside it.")
    if src["doc_type"] == "perkins_plan":
        out += (" The federal Plan Guide's prompts are left out (spec, Perkins plans 2): where the file prints a state heading that "
                "carries the Guide's number (such as `Dual Enrollment (B.2.d.)`), the Guide's block title stays, and the prompt that follows it "
                "(with the Guide's further instructions printed before the answer) is dropped; the answer, the page numbers and every other line stay as extracted.")
    if src["url"].startswith("https://docs.legis.wisconsin.gov/"):
        out += (" Because the Legislature's PDFs print two columns, they are read with pdftotext -raw (one column and then the "
                "other, line-end hyphens kept as printed) and not with -layout as the sentence above says for other PDFs; "
                "a word wrapped at a line end keeps its hyphen.")
        if src["doc_type"] == "rule":
            out += (" Where a chapter's text layer gives its quotation marks as the letters X and Y and its apostrophes as an "
                    "open bracket (the Bureau's TCS 3, TCS 9, PI 20 and PI 26 chapters), they are written as the marks they are drawn as; "
                    "each quotation opened with X is closed with Y, or the document is refused.")
            if eff:
                out += " effective_date is the last `eff.` date the section's History prints."
            if version:
                out += " source_version is the Register date printed on the page footer inside this document."
    elif src["url"].startswith("https://dwd.wisconsin.gov/") and "\ufffd" not in text and "Certifications" in text:
        out += (" The PDF's font has no Unicode mapping for its fi ligature, which the text layer gives as a replacement "
                "character in the two words Certifications and Certificates (title and heading); they are written as the words.")
    elif src["doc_type"] == "policy":
        out += (" A category heading the manual prints between two policies (such as Finance) is not part of the policy before "
                "it. source_version is the adoption and revision dates the manual prints under the policy's heading.")
        if eff:
            out += " The policy prints `Effective` instead of `Adopted`, and that is its effective date."
    return out
