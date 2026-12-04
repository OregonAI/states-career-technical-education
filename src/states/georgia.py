"""Georgia: the U.S. Department of Labor WIOA State Plan Portal's Perkins blocks of the combined plan 'Georgia PYs
2024-2027', and the Georgia Secretary of State's Rules and Regulations site (rules.sos.ga.gov), with their identity
checks. Hooks are described in src/states/__init__.py. PDFs are read by the shared reader
(`ingest_common.pdf_to_text`); this module adds what only Georgia's sources need: the portal reader, the rules reader
(a subject page, or one rule or paragraph of it cut by `slice`) and identity checks strict enough that no seeded
document accepts another's text.

The portal reader is a copy of Alabama's (`src/states/alabama.py`), itself a copy of Minnesota's: a state module never
imports another state, and the cleanup is not yet in `ingest_common` (shared code is not edited by a state's change).
The copies can drift apart, so a fix to the prompt filter in one does not reach the others (see the build report).

The statute site (Lexis) and the TCSG policy manual (Confluence) serve a JavaScript application with no text, so
Georgia's statutes and TCSG policies are stubs and nothing here reads them.
"""
from __future__ import annotations

import difflib
import re
from html.parser import HTMLParser

from src.ingest_common import _squash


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
        # every line of a paragraph is a block of its own: a short one ("Secondary", typed by the state after a line
        # break under a pasted prompt) is the state's own heading, not a run of the prompt, so it keeps the paragraph
        if all(len(seg.split()) >= _MIN_WORDS for seg in segs) and all(_in_prompt(seg, prompt_text, prompt_segs) for seg in segs):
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



# ---- Rules and Regulations of the State of Georgia (rules.sos.ga.gov) ------------------------------------

_HEADINGS = {"h1", "h2", "h3"}


def _is_marker_table(t: _Node) -> bool:
    """The site lays a rule out as one table per item: a narrow first cell holding the item's number (`(1)`, `a.`) and a
    second cell holding its text and the tables of its sub-items. Any other table is the rule's own data."""
    rows = [tr for part in t.children if isinstance(part, _Node)
            for tr in ([part] if part.tag == "tr" else part.children if part.tag in _TABLE_PARTS else [])
            if isinstance(tr, _Node) and tr.tag == "tr"]
    return bool(rows) and all(
        len(cells := [c for c in tr.children if isinstance(c, _Node) and c.tag in ("td", "th")]) == 2
        and cells[0].attrs.get("width") == "1%" for tr in rows)


def _rule_lines(node, depth: int) -> list[tuple[int, str, str]]:
    """(depth, text, kind) lines of a node: kind is "head" for a heading, "row" for an item of a rule's layout or
    data table and "text" for running text. An item's number is written in front of the first line of its text."""
    out: list[tuple[int, str, str]] = []
    buf: list[str] = []

    def flush():
        text = " ".join("".join(buf).split())
        buf.clear()
        if text:
            out.append((depth, text, "text"))

    def table(t):
        flush()
        marker = _is_marker_table(t)
        for part in t.children:
            if not isinstance(part, _Node):
                continue
            for tr in ([part] if part.tag == "tr" else part.children if part.tag in _TABLE_PARTS else []):
                if not isinstance(tr, _Node) or tr.tag != "tr":
                    continue
                cells = [c for c in tr.children if isinstance(c, _Node) and c.tag in ("td", "th")]
                if marker:
                    label = cells[0].text()
                    inner = _rule_lines(cells[1], depth + 1)
                    if inner and inner[0][2] == "text" and inner[0][0] == depth + 1:
                        out.append((depth, f"{label} {inner[0][1]}", "row"))
                        out.extend(inner[1:])
                    else:
                        out.append((depth, label, "row"))
                        out.extend(inner)
                else:
                    out.append((depth, " | ".join(c.text() for c in cells), "row"))

    def walk(n):
        for c in n.children:
            if isinstance(c, str):
                buf.append(c)
            elif c.tag in _SKIP:
                continue
            elif c.tag == "table":
                table(c)
            elif c.tag in _HEADINGS:
                flush()
                if text := c.text():
                    out.append((depth, text, "head"))
            elif c.tag == "br" or c.tag in _BLOCK | {"ul", "ol", "li"}:
                flush()
                walk(c)
                flush()
            else:                                          # a, b, i, span, ...: running text, spaced as printed
                walk(c)

    walk(node)
    flush()
    return out


def _begins(line: str, marker: str) -> bool:
    return line.strip().startswith(marker)


def rules_to_text(raw: bytes, slice_: dict | None = None) -> str:
    """A subject page (or chapter page) of the Rules and Regulations of the State of Georgia as the page prints it:
    its heading, then each rule's heading and items, an item's sub-items indented under it. The page's table of
    contents (`div#toc`, after the rules) is left out. With a slice, the subject heading, the heading of the rule the
    cut is in (unless the cut starts at it), then the lines from the first line that begins with `section_start` up to
    the first later line that begins with `section_end_before`, without their common indent."""
    doc = _find(_parse(raw), lambda n: n.attrs.get("id") == "doc-content")
    if doc is None:
        raise ValueError("the page has no rules content (div#doc-content): not a Rules and Regulations page, or its layout changed")
    lines = _rule_lines(doc, 0)
    if slice_:
        first = next((i for i, l in enumerate(lines) if _begins(l[1], slice_["section_start"])), None)
        if first is None:
            raise ValueError(f"the slice's start {slice_['section_start']!r} begins no line of the page (the layout changed, or the slice is wrong)")
        stop = next((i for i in range(first + 1, len(lines)) if _begins(lines[i][1], slice_["section_end_before"])), None)
        if stop is None:
            raise ValueError(f"the slice's end {slice_['section_end_before']!r} begins no line after {slice_['section_start']!r}: the slice would be a guess")
        cut = lines[first:stop]
        indent = min(d for d, _, _ in cut)
        cut = [(d - indent, t, k) for d, t, k in cut]
        head = [l for l in lines[:first] if l[2] == "head"]
        context = [head[0]] if head else []
        if lines[first][2] != "head" and (rule := [l for l in head if l[1].startswith("Rule ")]):
            context.append(rule[-1])
        lines = [(0, t, k) for _, t, k in context] + cut
    return "\n".join("  " * d + t for d, t, _ in lines) + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == "wioaplans.dol.gov":
        return dol_to_text(raw)
    if fmt == "html" and host == "rules.sos.ga.gov":
        return rules_to_text(raw, slice_)
    return None


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan name the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: Georgia PYs 2024-2027')")
    lines = [_squash(l) for l in text.splitlines()]
    letter = src["title"][:1]
    needs = [("plan", _squash(src["identity_text"])),
             ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {letter.lower()}."),
             ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: it does not print the {what} line {line!r}")


def _check_rules(src, text, what_is):
    """A rules page is the cited one when the heading line it prints for the subject (or rule) is the seed entry's
    `identity_text` (else its title), as a whole line: a title only mentioned inside a rule is not its heading."""
    want = _squash(src.get("identity_text") or src["title"])
    if want not in [_squash(l) for l in text.splitlines()]:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {want!r} is not a heading line of its text")


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan":
        _check_dol(src, text, what_is)
        return True
    if src["doc_type"] == "rule" and src["format"] == "html":
        _check_rules(src, text, what_is)
        return True
    return False


# ---- curator notes --------------------------------------------------------------------------------

def notes(src, fmt, text):
    host = src["url"].split("/")[2]
    if fmt == "html" and host == "wioaplans.dol.gov":
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
                "prints, then the state's narrative (the node's current answer), one line per paragraph, list item "
                "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal prints "
                "apart from the answer, is left out, and so is each paragraph or list item of the narrative that repeats it "
                "(Georgia pasted many of the prompts, and the statutory text boxes, into its answer, with its own item numbers "
                "and sub-item letters): a block whose words, ignoring case, punctuation, a leading item number and any one-letter "
                "word, are a run of the prompt, or all but a word or two of one of the prompt's own blocks (a change of up to two "
                "words in a row inside the run, such as a footnote mark's digit, is tolerated). A paragraph that begins with a run of "
                "twelve or more of the prompt's words and goes on with the state's own has the run cut and the state's own words kept "
                "whole. Images are written as [Image: alternative text].")
    if fmt == "html" and host == "rules.sos.ga.gov":
        read = ("Text taken from the Rules and Regulations of the State of Georgia page: the page's heading, then each rule's heading "
                "and items in page order, one line per item, with an item's number written in front of its text and its sub-items "
                "indented under it (two spaces for each level); a repealed or reserved rule is a heading alone. The page's table of "
                "contents list of rules, which the site prints after the rules, is left out.")
        if sl := src.get("slice"):
            read += (f" The document is a cut of that page: the subject (or chapter) heading, the heading of the rule the cut is in "
                     f"(when the cut does not start at it), then the lines from the first that begins {sl['section_start']!r} up to the "
                     f"first later line that begins {sl['section_end_before']!r}, with the page's own indent removed from the cut. "
                     "The cut is under the page's own subject heading and rule heading, which are the page's words.")
        return read
    return None
