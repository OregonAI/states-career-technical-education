"""Florida: the Legislature's Online Sunshine section pages of the Florida Statutes, and the Perkins V plan's four blocks
as the DOL WIOA State Plan Portal prints them. Florida's administrative rules (flrules.org) are published only as legacy Word
(.doc) files, so they are stubs and need no reader here. Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import html as html_mod
import re
from html.parser import HTMLParser

from src.ingest_common import _squash


# ---- the Legislature's section pages ----------------------------------------------------------

def _squash_line(s: str) -> str:
    return " ".join(html_mod.unescape(s).replace("\xa0", " ").replace(" ", " ").split())


class _SectionParser(HTMLParser):
    """Walks the page's `<div class="Section">`: a line for the heading, one for each numbered paragraph's own text
    (a nested paragraph starts a new line) and one for the history note."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = []
        self.cur: list[str] = []
        self.stack: list[tuple[str, bool]] = []     # (tag, is_block) for every open tag inside the section
        self.in_section = False

    def flush(self):
        line = _squash_line("".join(self.cur))
        if line:
            self.lines.append(line)
        self.cur = []

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class") or ""
        if tag == "div" and cls == "Section":
            self.in_section = True
        if not self.in_section:
            return
        block = tag in ("div", "p")
        if block:
            self.flush()
        self.stack.append((tag, block))

    def handle_endtag(self, tag):
        if not self.in_section:
            return
        while self.stack:
            t, block = self.stack.pop()
            if block:
                self.flush()
            if t == tag:
                break
        if not self.stack:
            self.in_section = False

    def handle_data(self, data):
        if self.in_section:
            self.cur.append(data)


def fs_html_to_text(raw: bytes, slice_: dict | None = None) -> str:
    """The section as lines. A slice is the lines from the first line that begins with `section_start` to the line
    before the first later line that begins with `section_end_before` (a subsection range of a long section)."""
    parser = _SectionParser()
    parser.feed(raw.decode("utf-8"))
    parser.flush()
    lines = parser.lines
    if not lines:
        raise ValueError("Florida statute page has no section: the page layout changed or it is not a section page")
    if slice_:
        start = next((i for i, l in enumerate(lines) if l.startswith(slice_["section_start"])), None)
        if start is None:
            raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the page")
        stop = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(slice_["section_end_before"])), None)
        if stop is None:
            raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section start")
        lines = lines[start:stop]
    return "\n".join(lines) + "\n"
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


# ---- the Perkins V plan: one node of the plan on the DOL WIOA State Plan Portal --------------------------------------
# (the reader above is the HTML tree and writer the Alabama module also needs; a state module may not import another)

# Florida pastes the federal Plan Guide's prompts into its answer, each a paragraph set wholly in bold and opening with
# the item's label (`A.1.`, `B.2.c.iv.`); a sub-item of a prompt (`a. each eligible recipient ...`, `ii. will not ...`)
# follows in bold with a lower-case label. The state's own bold headings carry no label. The Guide's numbered item
# titles (B.1, B.2, B.4) are headings of the plan and stay.
_ITEM_LABEL = re.compile(r"[A-D]\.\d+(\.[A-Za-z0-9]+)*\.?\s*")
_PROMPT_SENTENCE = 12                    # words: a bold run this long after a prompt is the prompt, not a heading
_SUB_LABEL = re.compile(r"(?:[a-z]|[ivx]{1,4})\.\s")
_ITEM_TITLES = ("B.1. State\u2019s Vision for Education and Workforce Development",
                "B.2. Implementing Career and Technical Education Programs and Programs of Study",
                "B.4. Preparing Teachers and Faculty")


def _wholly_bold(n) -> bool:
    """A paragraph whose every word is inside a <strong> or <b> (an image's alt text is not a word)."""
    if not n.text():
        return False

    def bare(node) -> bool:
        for c in node.children:
            if isinstance(c, str):
                if c.strip():
                    return True
            elif c.tag in ("strong", "b"):
                continue
            elif c.tag not in _SKIP and bare(c):
                return True
        return False
    return not bare(n)


def _prompt_nodes(answer) -> set[int]:
    """The ids of the answer's top-level paragraphs, and of bold runs that open after a line break inside a paragraph,
    that are Plan Guide prompt text."""
    drop, prev_prompt = set(), False
    for n in answer.children:
        if not isinstance(n, _Node) or n.tag in _SKIP:
            continue
        txt = n.text()
        hit = False
        if n.tag == "p" and txt and _wholly_bold(n):
            if _ITEM_LABEL.match(txt) and not any(txt.startswith(t) for t in _ITEM_TITLES):
                hit = True
            elif prev_prompt and (_SUB_LABEL.match(txt) or len(txt.split()) >= _PROMPT_SENTENCE):
                hit = True                              # a sub-item, or a sentence of the prompt that runs on in bold
        if hit:
            drop.add(id(n))
        if txt:
            prev_prompt = hit
    for p in _find_all(answer, lambda n: n.tag == "p"):          # a prompt set after the state's text, past a line break
        for prev, n in zip(p.children, p.children[1:]):
            if isinstance(prev, _Node) and prev.tag == "br" and isinstance(n, _Node) and n.tag in ("strong", "b") \
                    and _ITEM_LABEL.match(n.text()):
                drop.add(id(n))
    return drop


def dol_to_text(raw: bytes) -> str:
    """One node of the plan on the portal: the plan and section names and the node heading the page prints, then the
    state's own narrative (`div.plan-answer__value`) one line per paragraph, list item ('- ' or 'n. ') and table row
    (cells joined by ' | '). The Plan Guide's prompt text, which the state pasted into its answer in bold, is left out
    paragraph by paragraph (docs/spec.md, Perkins plans 2)."""
    tree = _parse(raw)
    answer = _find(tree, lambda n: "plan-answer__value" in n.classes)
    if answer is None:
        raise ValueError("the page has no plan answer (div.plan-answer__value): not a portal plan node, or its layout changed")
    drop = _prompt_nodes(answer)
    badge = lambda n: "plan-badge" in n.classes
    head = [t.text(badge) for t in _find_all(tree, lambda n: n.tag == "h4" and "plan-title" in n.classes)]
    title = _find(tree, lambda n: n.tag == "h1" and "page-title" in n.classes)
    if title is not None:
        head.append(title.text())
    if (node_heading := _find(tree, lambda n: n.tag == "h3")) is not None:
        head.append(node_heading.text())
    return "\n".join(head + _render(answer, lambda n: id(n) in drop)) + "\n"


_FS_CITE = re.compile(r"s\. (\d+\.\d+)((?:\(\w+\))*)(?:-\((\w+)\))?, Florida Statutes \(\d{4}\)")


def _check_statute(src, text, what_is):
    """The first line prints the section's number (`1012.43 Career teachers.`): the cited number exactly, not one it
    begins with. A subsection cut opens on the innermost label of the citation (`(1)(c)` opens on `(c)`)."""
    m = _FS_CITE.fullmatch(src["citation"])
    if not m:
        raise ValueError(f"{src['id']}: citation {src['citation']!r} is not a section of the Florida Statutes")
    number, path = m.group(1), re.findall(r"\(\w+\)", m.group(2))
    first = text.splitlines()[0] if text.strip() else ""
    if src.get("url") and not re.search(rf"/Sections/0*{re.escape(number)}\.html$", src["url"]):     # chapter 446 is filed as 0446
        raise ValueError(f"{src['id']}: the url is not s. {number}: {src['url']}")
    if src.get("slice"):
        # a cut is a part of a section whose number the whole page printed: the hook checks the cut's own first line
        want = path[-1] if path else None
        if not want or not re.match(rf"{re.escape(want)}(\s|\d)", first):
            raise ValueError(f"{src['id']}: {what_is} does not open on {want or 'a subsection'} of s. {number}: it opens "
                             f"{first[:60]!r}")
        return False
    if not re.match(rf"{re.escape(number)}\s", first):
        raise ValueError(f"{src['id']}: {what_is} is not s. {number}: it opens {first[:60]!r}")
    return False                              # the shared check then needs the title or identity_text in the text


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan name the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the node heading (the title)."""
    lines = [_squash(l) for l in text.splitlines()]
    letter = src["title"][:1].lower()
    needs = [("plan", _squash(src["identity_text"])), ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {letter}."), ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            raise ValueError(f"{src['id']}: {what_is} is not the cited block: it does not print the {what} line {line!r}")
    return True


def check_identity(src, text, what_is):
    if src["doc_type"] == "statute":
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "perkins_plan" and src["url"].split("/")[2] == "wioaplans.dol.gov":
        return _check_dol(src, text, what_is)
    return False


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "perkins_plan" and host == "wioaplans.dol.gov":
        return dol_to_text(raw)
    if fmt == "html" and doc_type == "statute":
        return fs_html_to_text(raw, slice_)
    return None


def notes(src, fmt, text):
    if src["doc_type"] == "statute":
        return ("Text taken from the section's page on the Legislature's Online Sunshine site (the 'The 2026 Florida Statutes' "
                "edition the page names above the text): the heading (number and catchline, with the dash the page prints), "
                "one line per numbered or lettered paragraph or unnumbered continuation paragraph, each nested level on "
                "its own line, and the history note. Links are read as their text. The site's menus, year selector, "
                "footer and navigation are not read.")
    if src["doc_type"] == "perkins_plan":
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
                "prints, then the state's narrative (the node's current answer), one line per paragraph, list item "
                "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompts, which the state "
                "pasted into its answer as paragraphs set wholly in bold and opening with an item label (A.1., B.2.c.iv. ...) "
                "or, below such a prompt, a lower-case sub-item label, are left out paragraph by paragraph (docs/spec.md, "
                "Perkins plans 2); the state's own bold headings and the Guide's numbered item titles stay. Images are "
                "written as [Image: alternative text].")
    return None


def extra_notes(src, fmt, text, eff, version):
    sl = src.get("slice")
    if src["doc_type"] == "statute" and sl:
        return (f" This document is part of the section: the lines from the first line that begins '{sl['section_start']}' "
                f"to the line before the first line that begins '{sl['section_end_before']}'. The rest of the section is "
                "general education law and is not mirrored here (docs/spec.md, Out).")
    return ""
