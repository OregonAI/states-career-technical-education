"""Arkansas: the U.S. Department of Labor WIOA State Plan Portal's Perkins blocks and the Code of Arkansas Rules (the
Secretary of State's official codification, read one section page at a time and bundled by part, with the PDF
appendices a part links), and the identity checks for them. Hooks are described in src/states/__init__.py. PDFs are
read by the shared reader (`ingest_common.pdf_to_text`).

The portal reader began as a copy of Alabama's (`src/states/alabama.py`): a state module never imports another state, and
the cleanup is not yet in `ingest_common` (shared code is not edited by a state's change; see the fix report).
"""
from __future__ import annotations

import base64
import json
import re
import urllib.parse
from html.parser import HTMLParser

from src.ingest_common import _squash, pdf_to_text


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

def dol_to_text(raw: bytes) -> str:
    """One node of a plan on the WIOA State Plan Portal: the plan and section names and the node's heading
    the page prints above it, then the state's own narrative (`div.plan-answer__value`). The federal Plan Guide's
    prompt (`div.plan-description`) is printed by the portal apart from the answer and is left out (docs/spec.md,
    Perkins plans 2); every word of the answer is kept, including any the state typed from the prompt."""
    tree = _parse(raw)
    answer = _find(tree, lambda n: "plan-answer__value" in n.classes)
    if answer is None:
        raise ValueError("the page has no plan answer (div.plan-answer__value): not a portal plan node, or its layout changed")
    badge = lambda n: "plan-badge" in n.classes

    head = [t.text(badge) for t in _find_all(tree, lambda n: n.tag == "h4" and "plan-title" in n.classes)]
    title = _find(tree, lambda n: n.tag == "h1" and "page-title" in n.classes)
    if title is not None:
        head.append(title.text())
    if (node_heading := _find(tree, lambda n: n.tag == "h3")) is not None:
        head.append(node_heading.text())
    return "\n".join(head + _render(answer)) + "\n"



# ---- the Code of Arkansas Rules: a part is the site's pages, bundled --------------------------------------------

CAR_HOST = "codeofarrules.arkansas.gov"
_RECORD = "<!-- car-record: {url} -->\n"


def _ids(url: str) -> dict:
    q = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
    return {k: q[k][0] for k in ("titleID", "chapterID", "subChapterID", "partID") if q.get(k)}


def _tree_url(level: str, ids: dict, subpart: str = "") -> str:
    return (f"https://{CAR_HOST}/Home/GetRulesTreeViewData?levelType={level}&titleID={ids['titleID']}"
            f"&chapterID={ids['chapterID']}&subchapterID={ids['subChapterID']}&partID={ids['partID']}&subpartID={subpart}")


def _section_url(ids: dict, subpart, section) -> str:
    return (f"https://{CAR_HOST}/Rules/Rule?levelType=section&titleID={ids['titleID']}&chapterID={ids['chapterID']}"
            f"&subChapterID={ids['subChapterID']}&partID={ids['partID']}&subPartID={subpart}&sectionID={section}")


def _appendix_url(ids: dict, appendix) -> str:
    return f"https://{CAR_HOST}/Rules/AppendixDocument?appendixID={appendix}&partID={ids['partID']}"


def snapshot(src, fetcher, dest, refetch):
    """The Code of Arkansas Rules serves one section per page and its tree of parts as data (the same data its own menu
    loads). A part is one document: its page, the data listing its subparts, and for each subpart the data listing its
    sections and every section page, in the order the site lists them, each record behind a marker line that names its
    url. A part's appendices follow its last section: the site serves each as an attached PDF (the link its appendix page
    prints, `/Rules/AppendixDocument?appendixID=..&partID=..`), whose bytes are kept in the bundle as base64 behind the
    same kind of marker line. Any page or file that is not served is an error: a shorter part would pass for the whole."""
    if urllib.parse.urlsplit(src["url"]).netloc != CAR_HOST:
        return None
    if dest.is_file() and not refetch:
        return dest.read_bytes(), False
    ids = _ids(src["url"])
    records = [(src["url"], fetcher.get(src["url"]).body)]
    subparts_url = _tree_url("SUBPART", ids)
    subparts = fetcher.get(subparts_url).body
    records.append((subparts_url, subparts))
    appendices = []
    for node in json.loads(subparts):
        if node["nodeType"] == "APPENDIX":
            appendices.append(node)
            continue
        if node["nodeType"] != "SUBPART":
            raise ValueError(f"{src['id']}: unexpected {node['nodeType']} node {node['nodeCitation']} in the subpart list")
        sections_url = _tree_url("SECTION", ids, node["subpartID"])
        sections = fetcher.get(sections_url).body
        records.append((sections_url, sections))
        for sec in json.loads(sections):
            url = _section_url(ids, node["subpartID"], sec["sectionID"])
            records.append((url, fetcher.get(url).body))
    for node in appendices:
        url = _appendix_url(ids, node["appendixID"])
        records.append((url, base64.b64encode(fetcher.get(url).body)))
    raw = b"\n".join(_RECORD.format(url=u).encode() + b for u, b in records) + b"\n"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)
    return raw, True


_RECORD_SPLIT = re.compile(rb"(?m)^<!-- car-record: (\S+) -->\n")


def _notes_lines(tree) -> list[str]:
    """The lines of a page's Notes tab: a label and its value (`Authorities:` and the Code sections after it) are one
    line; the placeholder the site prints when there are no notes is not text."""
    node = _find(tree, lambda n: n.attrs.get("id") == "rules-tabs-notes")
    lines = [l for l in (_render(node) if node is not None else []) if l != "No notes are currently available."]
    out = []
    for line in lines:
        if out and re.fullmatch(r"Authorit(?:y|ies):", out[-1]):
            out[-1] += " " + line
        else:
            out.append(line)
    return out


def car_to_text(raw: bytes) -> str:
    """A bundled part (see `snapshot`): the part's title and notes, then each subpart's heading and, for each of its
    sections, the paragraphs of the section page and what its Notes tab prints (the authority). The page's style
    sheet, its hidden copy of the text, its menus and its footer are not read."""
    parts = _RECORD_SPLIT.split(raw)
    records = [(parts[i].decode(), parts[i + 1].decode("utf-8")) for i in range(1, len(parts) - 1, 2)]
    if not records:
        raise ValueError("no Code of Arkansas Rules records in the snapshot: it is not a bundled part")
    part_page = _parse(records[0][1].encode())
    title = _find(part_page, lambda n: n.tag == "h1")
    if title is None or not title.text():
        raise ValueError("no Code of Arkansas Rules part title (h1) on the part page: the layout changed or it is not a rule page")
    lines = [title.text()] + _notes_lines(part_page)
    names, appendix_names, heading = {}, {}, None
    for url, body in records[1:]:
        if "GetRulesTreeViewData" in url:
            if "levelType=SUBPART" in url:
                nodes = json.loads(body)
                names = {str(n["subpartID"]): n["nodeTextFull"] for n in nodes if n.get("subpartID")}
                appendix_names = {str(n["appendixID"]): n["nodeTextFull"] for n in nodes if n["nodeType"] == "APPENDIX"}
            continue
        if "/Rules/AppendixDocument" in url:
            appendix = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)["appendixID"][0]
            lines += [appendix_names[appendix]] + pdf_to_text(base64.b64decode(body)).splitlines()
            continue
        subpart = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query).get("subPartID", [""])[0]
        if subpart != heading:
            heading = subpart
            if subpart in names:
                lines.append(names[subpart])
        page = _parse(body.encode())
        content = _find(page, lambda n: n.attrs.get("id") == "docxContent")
        if content is None:
            raise ValueError(f"no rule text (div#docxContent) on {url}: the layout changed")
        lines += _render(content) + _notes_lines(page)
    return "\n".join(lines) + "\n"


# ---- hooks (see src/states/__init__.py) -----------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == "wioaplans.dol.gov":
        return dol_to_text(raw)
    if fmt == "html" and host == CAR_HOST and doc_type == "rule":
        return car_to_text(raw)
    return None


def _refuse(src, what_is, why):
    raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {why}")


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan name the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: Arkansas PYs 2026-2027 (Mod)')")
    lines = [_squash(l) for l in text.splitlines()]
    letter = src["title"][:1]
    needs = [("plan", _squash(src["identity_text"])),
             ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {letter.lower()}."),
             ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            _refuse(src, what_is, f"it does not print the {what} line {line!r}")


_CAR_SECTION = re.compile(r"^6 CAR § (\d+)-\d+\.")


def _check_car(src, text, what_is):
    """A bundled part is the cited one when it opens on the title the seed entry gives and every section it holds is a
    section of that part (the part number is the one the title and the citation print)."""
    lines = text.splitlines()
    if not lines or _squash(lines[0]) != _squash(src["title"]):
        _refuse(src, what_is, f"its first line is {(lines or [''])[0][:60]!r}, not {src['title']!r}")
    number = re.match(r"Part (\d+)\.", src["title"])
    if not number or src["citation"] != f"6 CAR pt. {number.group(1)}":
        raise ValueError(f"{src['id']}: the title {src['title']!r} and the citation {src['citation']!r} name different parts")
    heads = [m.group(1) for l in lines if (m := _CAR_SECTION.match(l))]
    if not heads or any(h != number.group(1) for h in heads):
        _refuse(src, what_is, f"it holds a section that is not a section of part {number.group(1)} (or none): {sorted(set(heads))}")


def check_identity(src, text, what_is):
    if src["doc_type"] == "rule":
        _check_car(src, text, what_is)
        return True
    if src["doc_type"] == "perkins_plan":
        _check_dol(src, text, what_is)
        return True
    return False


def notes(src, fmt, text):
    if src["doc_type"] == "rule" and src["url"].split("/")[2] == CAR_HOST:
        return ("Text taken from the Code of Arkansas Rules, the Secretary of State's official codification, which serves one section per "
                "page. The snapshot bundles the part's page, the data its own menu loads for the subparts and sections, and every "
                "section page in the order the site lists them. The document is the part's title and codification notes, then each "
                "subpart's heading and, for each section, the paragraphs of its page followed by the authority its Notes tab prints "
                "(a line `Authority:` or `Authorities:`), one line per paragraph, list item and table row. The page's style sheet, "
                "its hidden copy of the same text, its menus and footer, and the placeholder `No notes are currently available` are "
                "not read. A part's appendices follow its last section: the site serves each as a PDF, kept in the snapshot as base64, "
                "and the document gives the appendix's heading and then the text of the PDF as the shared PDF reader writes it.")
    if fmt == "html" and src["url"].split("/")[2] == "wioaplans.dol.gov":
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
                "prints, then the state's narrative (the node's current answer), one line per paragraph, list item "
                "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal prints "
                "apart from the answer, is left out; the answer is kept whole, including any words the state typed from the prompt. "
                "Images are written as [Image: alternative text].")
    return None
