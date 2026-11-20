"""Alabama: the U.S. Department of Labor WIOA State Plan Portal's Perkins blocks, and the PDFs of the State Board
of Education, the Department of Education (ALSDE) and the Alabama Community College System (ACCS), with their
identity checks and printed dates. Hooks are described in src/states/__init__.py. PDFs are read by the shared
reader (`ingest_common.pdf_to_text`); this module adds what only Alabama's sources need: the portal reader, the
cut of a PDF that is one section of a procedure (`slice`), and identity checks strict enough that no seeded
document accepts another's text.

The Legislature's Administrative Code and Code of Alabama sites serve a JavaScript shell with no text, so
Alabama's rule and statute are stubs and nothing here reads them.

The portal reader is a copy of Minnesota's (`src/states/minnesota.py`): a state module never imports another
state, and the cleanup is not yet in `ingest_common` (shared code is not edited by a state's change). The two
copies already differ (this one ignores one-letter words when it compares a block with the prompt, cuts a pasted
prompt from the head of a paragraph, and has no bold-italic prompt rule), so a fix to the prompt filter in one
does not reach the other: the move to `ingest_common`, with the prompt rules a state passes in, is for the owner
(issue text in the review hand-off).
"""
from __future__ import annotations

import difflib
import re
from html.parser import HTMLParser

from src.ingest_common import _MONTHS, _squash, pdf_to_text


# ---- the reader: HTML to a tree, a tree to lines -----------------------------------------------

_VOID = {"br", "img", "hr", "meta", "link", "input", "col", "source", "wbr", "area", "base", "embed", "param", "track"}
_SKIP = {"script", "style", "head", "title", "noscript", "template", "svg", "scribe-shadow", "iframe", "select"}
_BLOCK = {"p", "div", "section", "header", "footer", "main", "article", "aside", "nav", "blockquote", "figure",
          "figcaption", "h1", "h2", "h3", "h4", "h5", "h6", "dl", "dt", "dd", "pre", "address", "details", "summary"}
_TABLE_PARTS = {"thead", "tbody", "tfoot"}
_BREAKS = {"br", "ul", "ol", "li", "table", "tr", "td", "th", "caption"}


class _Node:
    __slots__ = ("tag", "attrs", "children")

    def __init__(self, tag, attrs):
        self.tag, self.attrs, self.children = tag, dict(attrs), []

    @property
    def classes(self) -> set:
        return set((self.attrs.get("class") or "").split())

    def text(self, skip=lambda n: False) -> str:
        out = []
        for c in self.children:
            if isinstance(c, str):
                out.append(c)
            elif c.tag not in _SKIP and not skip(c):
                gap = " " if c.tag in _BLOCK | _BREAKS else ""
                out.append(gap + c.text(skip) + gap)
        return " ".join("".join(out).split())


class _TreeBuilder(HTMLParser):
    """A forgiving tree: a stray end tag is ignored, an end tag closes everything open inside it, and a new
    <p>, <li>, <td>, <th> or <tr> closes the open one of its kind (HTML's implied end tags). A fragment (a cut
    out of a page) parses too: what is still open at the end is closed there."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = _Node("#root", {})
        self.stack = [self.root]

    def _close_open(self, tag, boundary):
        for i in range(len(self.stack) - 1, 0, -1):
            t = self.stack[i].tag
            if t == tag:
                del self.stack[i:]
                return
            if t in boundary:
                return

    def handle_starttag(self, tag, attrs):
        if tag == "li":
            self._close_open("li", {"ul", "ol"})
        elif tag in ("td", "th"):
            self._close_open("td", {"table", "tr"})
            self._close_open("th", {"table", "tr"})
        elif tag == "tr":
            self._close_open("tr", {"table"})
        elif tag == "p" or tag in _BLOCK | {"ul", "ol", "table"}:
            if self.stack[-1].tag == "p":
                self.stack.pop()
        node = _Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in _VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        node = _Node(tag, attrs)
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def _parse(raw: bytes) -> _Node:
    m = re.search(rb"charset=[\"']?([\w-]+)", raw[:4096])
    tb = _TreeBuilder()
    tb.feed(raw.decode(m.group(1).decode() if m else "utf-8", errors="replace"))
    tb.close()
    return tb.root


def _find(node, pred):
    """The first node, in document order, for which `pred` is true."""
    for c in node.children:
        if isinstance(c, _Node):
            if pred(c):
                return c
            if (found := _find(c, pred)) is not None:
                return found
    return None


def _find_all(node, pred):
    out = []
    for c in node.children:
        if isinstance(c, _Node):
            if pred(c):
                out.append(c)
            out.extend(_find_all(c, pred))
    return out


class _Writer:
    """Renders a tree to lines, one per block (paragraph, heading, list item, table row). `skip(node)` drops a
    node and what is in it. A list item's marker is written at the start of its first line (`- ` in a bullet
    list, `n. ` in a numbered one); a table row is one line, its cells joined by ` | `. `trim(line)` rewrites
    each line of the main writer before its marker is added (a table cell is not trimmed)."""

    def __init__(self, skip=lambda n: False, trim=lambda line: line):
        self.skip, self.trim, self.lines, self.cur = skip, trim, [], []
        self.marker, self.depth = None, 0

    def flush(self):
        line = self.trim(" ".join("".join(self.cur).split()))
        self.cur = []
        if line:
            if self.marker:
                line = self.marker + line
                self.marker = None
            self.lines.append("  " * max(self.depth - 1, 0) + line)

    def walk(self, node):
        for c in node.children:
            if isinstance(c, str):
                self.cur.append(c)
            elif c.tag in _SKIP or self.skip(c):
                continue
            else:
                self.element(c)

    def element(self, n):
        tag = n.tag
        if tag == "br":
            self.flush()
        elif tag == "img":
            if (n.attrs.get("alt") or "").strip():
                self.flush()
                self.cur.append("[Image: " + n.attrs["alt"].strip() + "]")
                self.flush()
        elif tag == "table":
            self.flush()
            self.table(n)
        elif tag in ("ul", "ol"):
            self.flush()
            self.depth += 1
            counter = 0
            for li in n.children:
                if isinstance(li, _Node) and li.tag == "li" and not self.skip(li):
                    counter += 1
                    self.flush()
                    self.marker = f"{counter}. " if tag == "ol" else "- "
                    self.walk(li)
                    self.flush()
                    self.marker = None
                elif isinstance(li, _Node) and li.tag not in _SKIP and not self.skip(li):
                    self.element(li)
            self.depth -= 1
            self.flush()
        elif tag == "li":                              # a list item outside any list: a bullet
            self.flush()
            self.marker = "- "
            self.walk(n)
            self.flush()
        elif tag in _BLOCK:
            self.flush()
            self.walk(n)
            self.flush()
        else:
            self.walk(n)

    def table(self, t):
        for part in t.children:
            if not isinstance(part, _Node) or part.tag in _SKIP or self.skip(part):
                continue
            if part.tag == "caption":
                self.flush()
                self.walk(part)
                self.flush()
            elif part.tag == "tr":
                self.row(part)
            elif part.tag in _TABLE_PARTS:
                for tr in part.children:
                    if isinstance(tr, _Node) and tr.tag == "tr" and not self.skip(tr):
                        self.row(tr)

    def row(self, tr):
        cells = []
        for cell in tr.children:
            if isinstance(cell, _Node) and cell.tag in ("td", "th") and not self.skip(cell):
                w = _Writer(self.skip)
                w.walk(cell)
                w.flush()
                cells.append(" ".join(w.lines))
        if any(cells):
            self.lines.append(" | ".join(cells))


def _render(node, skip=lambda n: False, trim=lambda line: line) -> list[str]:
    w = _Writer(skip, trim)
    w.walk(node)
    w.flush()
    return w.lines

# ---- DOL WIOA State Plan Portal: one Perkins block -----------------------------------------------

_MARKER = re.compile(r"^(?:\d{1,2}|[a-z]|[ivx]{1,4})\.\s+", flags=re.I)
_GAP = "\x00"


def _segments(node) -> list[str]:
    """The words of each block of `node` for comparing it with the prompt: one string per paragraph or list
    item, case, punctuation and spacing ignored, and a typed list marker (`1.`, `b.`) at the start of a block
    ignored, because the portal numbers the prompt's lists itself and the state typed its own numbers; a one-letter
    word (`a`, `(c)`) is ignored throughout, on both sides, because the state typed the prompt's sub-item letters
    inline."""
    def raw_text(n):
        out = []
        for c in n.children:
            if isinstance(c, str):
                out.append(c)
            elif c.tag not in _SKIP and c.tag != "sup":      # a footnote mark (`section 132 <sup>1</sup>`) is not words
                gap = _GAP if c.tag in _BLOCK | _BREAKS else ""
                out.append(gap + raw_text(c) + gap)
        return "".join(out)
    segs = []
    for seg in raw_text(node).split(_GAP):
        seg = _MARKER.sub("", _squash(seg))
        seg = " ".join(w for w in re.sub(r"[^a-z0-9 ]", " ", seg).split() if len(w) > 1 or w.isdigit())
        if seg:
            segs.append(seg)
    return segs


_MIN_WORDS = 5          # a shorter block ("Yes.", "Describe") could be the state's own words
_NEAR = 0.95            # the state retyped a prompt and changed a word or two (observed: 0.97 to 0.99)


def _in_prompt(seg: str, prompt_text: str, prompt_segs: list[str]) -> bool:
    """A block's words are a run of the portal's prompt, or (for a block of 40 characters or more) all but a word
    or two of one of the prompt's own blocks."""
    if seg in prompt_text:
        return True
    return len(seg) >= 40 and any(abs(len(seg) - len(p)) <= len(seg) // 10 + 1 and difflib.SequenceMatcher(None, seg, p).ratio() >= _NEAR
                                  for p in prompt_segs)


_LEAD_WORDS = 12        # a run this long at the head of a paragraph is a pasted prompt, not the state's lead-in
_GAP_WORDS = 2          # the state changed up to this many words in a row (a footnote mark's digit, a sub-item number)
_RUN_WORDS = 3          # a run that resumes after such a change is at least this long


def _words(text: str) -> list[str]:
    """The words of a line as `_segments` counts them: case, punctuation and one-letter words ignored."""
    return [w for w in re.sub(r"[^a-z0-9 ]", " ", _squash(text)).split() if len(w) > 1 or w.isdigit()]


def _lead_run(words: list[str], prompt_words: list[str]) -> int:
    """How many of the leading `words` are the prompt's own: the run of the prompt's words the paragraph begins
    with, a change of up to `_GAP_WORDS` words in a row allowed between runs of `_RUN_WORDS` or more. 0 when
    the paragraph does not begin with the prompt."""
    blocks = [b for b in difflib.SequenceMatcher(None, words, prompt_words, autojunk=False).get_matching_blocks() if b.size]
    if not blocks or blocks[0].a > 1:
        return 0
    end, prompt_end = 0, blocks[0].b
    for b in blocks:
        a_gap, b_gap = b.a - end, b.b - prompt_end
        if (a_gap or b_gap) and (a_gap > _GAP_WORDS or b_gap > _GAP_WORDS or b.size < _RUN_WORDS):
            break
        end, prompt_end = b.a + b.size, b.b + b.size
    return end


def _cut_lead(line: str, prompt_words: list[str]) -> str:
    """`line` without the run of the prompt it begins with (the state's own words after it are kept, whole)."""
    tokens = line.split()
    per_token = [_words(t) for t in tokens]
    if tokens and _MARKER.match(tokens[0] + " "):
        per_token[0] = []                                # a typed list marker is not a word (`_segments` drops it)
    counts = [len(w) for w in per_token]
    words = [w for ws in per_token for w in ws]
    if len(words) < _LEAD_WORDS:
        return line
    end = _lead_run(words, prompt_words)
    if end < _LEAD_WORDS:
        return line
    used, i = 0, 0
    while i < len(tokens) and used < end:
        used += counts[i]
        i += 1
    while i < len(tokens) and not counts[i]:             # what closes the prompt's last word: `V)`, `;`
        i += 1
    return " ".join(tokens[i:]).lstrip(" .—–-;:,")


def dol_to_text(raw: bytes) -> str:
    """One node of a plan on the WIOA State Plan Portal: the plan and section names and the node's heading
    the page prints above it, then the state's own narrative (`div.plan-answer__value`). The federal Plan Guide's
    prompt (`div.plan-description`) is left out (docs/spec.md, Perkins plans 2), and so is any paragraph or list
    item of the narrative that repeats it: a block whose words are a run of the portal's prompt, or all but a word
    or two of one of the prompt's own blocks. A paragraph that begins with such a run (twelve words or more) and goes
    on with the state's own words has the run cut and the rest kept."""
    tree = _parse(raw)
    answer = _find(tree, lambda n: "plan-answer__value" in n.classes)
    if answer is None:
        raise ValueError("the page has no plan answer (div.plan-answer__value): not a portal plan node, or its layout changed")
    prompt = _find(tree, lambda n: "plan-description" in n.classes)
    prompt_segs = _segments(prompt) if prompt is not None else []
    prompt_text = " ".join(prompt_segs)
    prompt_words = prompt_text.split()
    badge = lambda n: "plan-badge" in n.classes

    def is_prompt(n):
        if n.tag not in ("p", "li"):
            return False
        segs = _segments(n)
        if len(" ".join(segs).split()) >= _MIN_WORDS and all(_in_prompt(seg, prompt_text, prompt_segs) for seg in segs):
            return True
        words = " ".join(segs).split()
        return len(words) >= _LEAD_WORDS and _lead_run(words, prompt_words) == len(words)

    head = [t.text(badge) for t in _find_all(tree, lambda n: n.tag == "h4" and "plan-title" in n.classes)]
    title = _find(tree, lambda n: n.tag == "h1" and "page-title" in n.classes)
    if title is not None:
        head.append(title.text())
    if (node_heading := _find(tree, lambda n: n.tag == "h3")) is not None:
        head.append(node_heading.text())
    return "\n".join(head + _render(answer, is_prompt, lambda line: _cut_lead(line, prompt_words))) + "\n"


# ---- a PDF that is one section of a procedure ----------------------------------------------------------

def _title_block(text: str) -> list[str]:
    """The first run of non-blank lines of a PDF's text (its title lines), stripped: the page centres them."""
    lines = text.splitlines()
    first = next((i for i, l in enumerate(lines) if l.strip()), None)
    if first is None:
        return []
    block = []
    for l in lines[first:]:
        if not l.strip():
            break
        block.append(l.strip())
    return block


_ITEM_NUMBER = re.compile(r"^\d+\.\s+")


def _label(line: str) -> str:
    """A line without the item number a numbered heading has, stripped."""
    return _ITEM_NUMBER.sub("", line.strip())


def _find_line(lines: list[str], label: str, after: int = -1) -> int | None:
    """The first line after `after` that is the label alone, else the first that begins with it: a chart's
    heading (`Associate in Applied Science (AAS) Degree`) is told from a definition (`... Degree: An undergraduate
    award`) that begins with the same words by the colon the label leaves out or keeps."""
    rest = range(after + 1, len(lines))
    for same in (lambda l: _label(l) == label, lambda l: _label(l).startswith(label)):
        if (i := next((i for i in rest if same(lines[i])), None)) is not None:
            return i
    return None


def slice_pdf(text: str, start: str, end_before: str) -> str:
    """A Chancellor's procedure's title lines, a blank line, then the lines from the first line that is `start`
    (else begins with it) to the line before the first later line that is `end_before` (else begins with it); a
    numbered heading's number is not part of its label. A start or an end that is not on the page is an error: the cut would be a guess."""
    lines = text.splitlines()
    first = _find_line(lines, start)
    if first is None:
        raise ValueError(f"the slice's start {start!r} begins no line of the PDF (the layout changed, or the slice is wrong)")
    stop = _find_line(lines, end_before, first)
    if stop is None:
        raise ValueError(f"the slice's end {end_before!r} begins no line after {start!r}: the slice would be a guess")
    cut = [l.rstrip() for l in lines[first:stop]]
    while cut and not cut[-1]:
        cut.pop()
    return "\n".join(_title_block(text) + [""] + cut) + "\n"


# ---- hooks (see src/states/__init__.py) -----------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == "wioaplans.dol.gov":
        return dol_to_text(raw)
    if fmt == "pdf" and slice_ and doc_type == "procedure" and host == "www.accs.edu":
        return slice_pdf(pdf_to_text(raw), slice_["section_start"], slice_["section_end_before"])
    return None


_DATE = rf"(?:{_MONTHS})\s+\d{{1,2}},\s+\d{{4}}"
_REVISED = re.compile(rf"^\s*Revised ({_DATE})\s*$", flags=re.M)


def source_version(text, doc_type, fmt):
    """What a PDF prints about its own revision, as printed: a Chancellor's procedure's date above its title line
    (`June 10, 2024`), or the `Revised <date>` line every page of an ALSDE guide carries when they all agree."""
    if fmt != "pdf":
        return None
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if len(lines) > 1 and re.fullmatch(_DATE, lines[0]) and lines[1].startswith("CHANCELLOR"):
        return lines[0]
    if len(dates := {m.group(1) for m in _REVISED.finditer(text)}) == 1:
        return f"Revised {dates.pop()}"
    return None


_HEAD_LINES = 60       # the cover, heading or title block: a document that only mentions another's title later is not it


def _refuse(src, what_is, why):
    raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {why}")


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan name the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: Alabama PYs 2026-2027 (Mod)')")
    lines = [_squash(l) for l in text.splitlines()]
    letter = src["title"][:1]
    needs = [("plan", _squash(src["identity_text"])),
             ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {letter.lower()}."),
             ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            _refuse(src, what_is, f"it does not print the {what} line {line!r}")


def _check_heading(src, text, what_is):
    """A policy, procedure, resolution or Course of Study is the cited one when its identity phrase (else its title)
    is printed in the first lines of the file."""
    want = src.get("identity_text") or src["title"]
    first = "\n".join([l for l in text.splitlines() if l.strip()][:_HEAD_LINES])
    if _squash(want) not in _squash(first):
        _refuse(src, what_is, f"{want!r} does not appear in the first {_HEAD_LINES} lines of its text")


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan":
        _check_dol(src, text, what_is)
        return True
    if src["doc_type"] in ("policy", "procedure") and (src.get("format") or "pdf") == "pdf":
        _check_heading(src, text, what_is)
        return True
    return False


# ---- curator notes --------------------------------------------------------------------------------

def notes(src, fmt, text):
    if fmt == "html" and src["url"].split("/")[2] == "wioaplans.dol.gov":
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
                "prints, then the state's narrative (the node's current answer), one line per paragraph, list item "
                "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal prints "
                "apart from the answer, is left out, and so is each paragraph or list item of the narrative that repeats it "
                "(Alabama pasted many of the prompts into its answer, with its own item numbers and sub-item letters): a block "
                "whose words, ignoring case, punctuation, a leading item number and any one-letter word, are a run of the "
                "prompt, or all but a word or two of one of the prompt's own blocks (a change of up to two words in a row inside "
                "the run, such as a footnote mark's digit, is tolerated). A paragraph that begins with a run of twelve or more of "
                "the prompt's words and goes on with the state's own has the run cut and the state's own words kept whole. Images are written as [Image: alternative text].")
    return None


def extra_notes(src, fmt, text, eff, version):
    out = ""
    if src.get("slice"):
        sl = src["slice"]
        out += (f" The file is a whole Chancellor's procedure; this document is its title lines (as the page centres them, "
                f"stripped) and the lines from the first line that is '{sl['section_start']}' (else begins with it) to the line "
                f"before the first later line that is '{sl['section_end_before']}' (else begins with it); a numbered "
                f"heading's number is not part of its label.")
    if src.get("id") == "al-perkins-operational-handbook" and 34 in (src.get("no_text_pages") or ()):
        out += (" Page 34 is a screenshot of the student information system's declared-program screen; the one-sentence "
                "caption under it is set in the image, not in the text layer, so it is not transcribed.")
    return out
