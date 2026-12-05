"""The DOL WIOA State Plan Portal (wioaplans.dol.gov): one Perkins block of a combined plan as text. Moved here from
the copies in the state modules (issue #87); a state module calls these and never another state's.

Two readers, because the portal's answer markup was read two ways before it was shared and each keeps its output:

* `portal_to_text` reads the page as a tree (`src.html_reader`) and writes the plan and section names, the block's
  heading and the state's answer one line per paragraph, list item and table row (Alabama, Arkansas, Florida,
  Georgia, Minnesota). The portal prints the federal Plan Guide's prompt apart from the answer (`div.plan-description`),
  and some states pasted it into their answer as well; `prompt` is the state's rule for leaving such text out
  (docs/spec.md, Perkins plans 2), or None to keep every word of the answer (Arkansas).
* `portal_blocks_to_text` reads the answer as a stream of lines, with the page title for its first line
  (Delaware, Idaho)."""
from __future__ import annotations

import difflib
import html as html_mod
import itertools
import re
from dataclasses import dataclass
from html.parser import HTMLParser

from src import html_reader as hr
from src.ingest_common import _squash

PORTAL_HOST = "wioaplans.dol.gov"


def _head(tree) -> list[str]:
    badge = lambda n: "plan-badge" in n.classes
    head = [t.text(badge) for t in hr.find_all(tree, lambda n: n.tag == "h4" and "plan-title" in n.classes)]
    title = hr.find(tree, lambda n: n.tag == "h1" and "page-title" in n.classes)
    if title is not None:
        head.append(title.text())
    if (node_heading := hr.find(tree, lambda n: n.tag == "h3")) is not None:
        head.append(node_heading.text())
    return head


def portal_to_text(raw: bytes, prompt=None) -> str:
    """One node of a plan on the portal: the plan and section names and the node's heading the page prints above it,
    then the state's own narrative (`div.plan-answer__value`). The federal Plan Guide's prompt (`div.plan-description`)
    is printed by the portal apart from the answer and is not read. `prompt(tree, answer)` returns the state's rule for
    prompt text pasted into the answer, as `(skip, trim)` for `html_reader.render`; None keeps every word."""
    tree = hr.parse(raw)
    answer = hr.find(tree, lambda n: "plan-answer__value" in n.classes)
    if answer is None:
        raise ValueError("the page has no plan answer (div.plan-answer__value): not a portal plan node, or its layout changed")
    skip, trim = prompt(tree, answer) if prompt else ((lambda n: False), (lambda line: line))
    return "\n".join(_head(tree) + hr.render(answer, skip, trim)) + "\n"


# ---- the prompt filter: text the state pasted from the portal's own prompt ----------------------------------

# a typed list marker (`1.`, `b.`, `ii.`) or a Guide item code (`II.B.2.c.vi.`: Virginia typed these before its pasted prompts)
_MARKER = re.compile(r"^(?:[iv]{2,3}\.[a-d]\.(?:[a-z0-9]{1,4}\.)*|[iv]\.[a-d]\.(?:[a-z0-9]{1,4}\.)+|(?:\d{1,2}|[a-z]|[ivx]{1,4})\.)\s+", flags=re.I)
_GUIDE_CODE = re.compile(r"^[IV]{1,3}\.[A-D]\.(?:[a-z0-9]{1,4}\.)*\s+")     # `II.B.2.c.vi.`: the Guide's own item code
_LABELLED_NEAR = 0.8    # the Guide's code vouches for a block, so its words need only be most of one of the prompt's blocks
_FOOTNOTE_MARK = re.compile(r"^\d{1,2} (?=[a-z])")   # a footnote's number typed ahead of its text (`7 Based on the context`)
_GAP = "\x00"
_MIN_WORDS = 5          # a shorter block ("Yes.", "Describe") could be the state's own words
_NEAR = 0.95            # the state retyped a prompt and changed a word or two (observed: 0.97 to 0.99)
_LEAD_WORDS = 12        # a run this long at the head of a paragraph is a pasted prompt, not the state's lead-in
_GAP_WORDS = 2          # the state changed up to this many words in a row (a footnote mark's digit, a sub-item number)
_RUN_WORDS = 3          # a run that resumes after such a change is at least this long


def _segments(node) -> list[str]:
    """The words of each block of `node` for comparing it with the prompt: one string per paragraph or list
    item, case, punctuation and spacing ignored, and a typed list marker (`1.`, `b.`) at the start of a block
    ignored, because the portal numbers the prompt's lists itself and the state typed its own numbers; a one-letter
    word (`a`, `(c)`) is ignored throughout, on both sides, because a state may type the prompt's sub-item letters
    inline."""
    def raw_text(n):
        out = []
        for c in n.children:
            if isinstance(c, str):
                out.append(c)
            elif c.tag not in hr.SKIP and c.tag != "sup":      # a footnote mark (`section 132 <sup>1</sup>`) is not words
                gap = _GAP if c.tag in hr.BLOCK | hr.BREAKS else ""
                out.append(gap + raw_text(c) + gap)
        return "".join(out)
    segs = []
    for seg in raw_text(node).split(_GAP):
        seg = _MARKER.sub("", _squash(seg))
        seg = " ".join(w for w in re.sub(r"[^a-z0-9 ]", " ", seg).split() if len(w) > 1 or w.isdigit())
        if seg:
            segs.append(seg)
    return segs


def _in_prompt(seg: str, prompt_text: str, prompt_segs: list[str]) -> bool:
    """A block's words are a run of the portal's prompt, or (for a block of 40 characters or more) all but a word
    or two of one of the prompt's own blocks."""
    if seg in prompt_text:
        return True
    return len(seg) >= 40 and any(abs(len(seg) - len(p)) <= len(seg) // 10 + 1 and difflib.SequenceMatcher(None, seg, p).ratio() >= _NEAR
                                  for p in prompt_segs)


def _resembles(seg: str, prompt_segs: list[str]) -> bool:
    """All but a fifth of a block's words are one of the prompt's own blocks."""
    return any(difflib.SequenceMatcher(None, seg, p, autojunk=False).ratio() >= _LABELLED_NEAR for p in prompt_segs)


def _words(text: str) -> list[str]:
    """The words of a line as `_segments` counts them."""
    return [w for w in re.sub(r"[^a-z0-9 ]", " ", _squash(text)).split() if len(w) > 1 or w.isdigit()]


def _lead_run(words: list[str], prompt_words: list[str]) -> tuple[int, int]:
    """How many of the leading `words` are the prompt's own, and where in the prompt's words the run ends: the run of
    the prompt's words the paragraph begins with, a change of up to `_GAP_WORDS` words in a row allowed between runs of
    `_RUN_WORDS` or more. (0, 0) when the paragraph does not begin with the prompt."""
    blocks = [b for b in difflib.SequenceMatcher(None, words, prompt_words, autojunk=False).get_matching_blocks() if b.size]
    if not blocks or blocks[0].a > 1:
        return 0, 0
    end, prompt_end = 0, blocks[0].b
    for b in blocks:
        a_gap, b_gap = b.a - end, b.b - prompt_end
        if (a_gap or b_gap) and (a_gap > _GAP_WORDS or b_gap > _GAP_WORDS or b.size < _RUN_WORDS):
            break
        end, prompt_end = b.a + b.size, b.b + b.size
    return end, prompt_end


def _cut_lead(line: str, prompt_words: list[str], block_ends: frozenset) -> str:
    """`line` without the run of the prompt it begins with (the state's own words after it are kept, whole), when the
    run ends where a block of the prompt ends: a pasted prompt is a whole block, and a state's own sentence that opens
    with a dozen words of the Guide's wording and goes on in its own (a bullet of its activities) stops mid-block."""
    tokens = line.split()
    per_token = [_words(t) for t in tokens]
    if tokens and _MARKER.match(tokens[0] + " "):
        per_token[0] = []                                # a typed list marker is not a word (`_segments` drops it)
    counts = [len(w) for w in per_token]
    words = [w for ws in per_token for w in ws]
    if len(words) < _LEAD_WORDS:
        return line
    end, prompt_end = _lead_run(words, prompt_words)
    if end < _LEAD_WORDS or prompt_end not in block_ends:
        return line
    used, i = 0, 0
    while i < len(tokens) and used < end:
        used += counts[i]
        i += 1
    while i < len(tokens) and not counts[i]:             # what closes the prompt's last word: `V)`, `;`
        i += 1
    return " ".join(tokens[i:]).lstrip(" .—–-;:,")


def _all_bold_italic(node) -> bool:
    """True when every word of `node` sits inside both <em> and <strong>."""
    def covered(n, em, strong):
        for c in n.children:
            if isinstance(c, str):
                if c.strip() and not (em and strong):
                    return False
            elif c.tag not in hr.SKIP and not covered(c, em or c.tag == "em", strong or c.tag == "strong"):
                return False
        return True
    return bool(node.text().strip()) and covered(node, False, False)


def _set_in(node, tags) -> bool:
    """True when every word of `node` sits inside one of `tags`."""
    def covered(n, inside):
        for c in n.children:
            if isinstance(c, str):
                if c.strip() and not inside:
                    return False
            elif c.tag not in hr.SKIP and not covered(c, inside or c.tag in tags):
                return False
        return True
    return bool(node.text().strip()) and covered(node, False)


_HEADING_END = (".", ";", "?", "!")


def _is_heading(n, segs: list[str]) -> bool:
    """A paragraph that is only a heading the state set: one short line, wholly in bold or underline, with no typed
    list marker and no closing full stop. The Guide's pasted item titles carry their label (`2. Implementing ...`) and its
    prompts are sentences, so neither is taken for a heading; whether its words repeat the Guide's title is not asked
    (a state heads its answer with the title it answers)."""
    text = n.text()
    return (n.tag == "p" and len(segs) == 1 and len(text.split()) < _LEAD_WORDS and not _MARKER.match(text)
            and not text.endswith(_HEADING_END) and _set_in(n, {"strong", "b", "u"}))


OVERLAP_NOTES = (" The reader also drops a block that opens with the Guide's own item code (`II.B.2.c.`) and is the Guide's words or most of "
                 "them, one whose footnote number the state typed ahead of the Guide's footnote, and a lead-in line of under five "
                 "words that reads on into a dropped block after it; a run of the prompt at the head of a paragraph is cut only "
                 "where it ends at the end of one of the prompt's blocks, so a bullet of the state's own that opens in the Guide's "
                 "words is kept whole. An image with no alternative text is written as [Image].")


@dataclass(frozen=True)
class OverlapPrompt:
    """The rule for the Plan Guide's prompt pasted into a state's answer: a paragraph or list item is dropped when its
    words are a run of the portal's own prompt (or all but a word or two of one of its blocks), and a paragraph that
    begins with a run of twelve words or more of the prompt that ends where one of the prompt's blocks ends has the run cut and
    the state's words after it kept (a run that stops inside a block is the state's own sentence in the Guide's wording). A
    paragraph with a short line of its own among prompt lines is kept whole, and so is a paragraph that is only a heading
    the state set (`_is_heading`). The one thing the states differ on:
    `bold_italic` also drops a paragraph set wholly in bold italics, the mark Minnesota used for a pasted prompt (60 of
    its 61 such paragraphs repeat the portal's prompt, and the 61st is from another part of the Plan Guide)."""
    bold_italic: bool = False

    def __call__(self, tree, answer):
        prompt = hr.find(tree, lambda n: "plan-description" in n.classes)
        prompt_segs = _segments(prompt) if prompt is not None else []
        prompt_text = " ".join(prompt_segs)
        prompt_words = prompt_text.split()
        block_ends = frozenset(itertools.accumulate(len(seg.split()) for seg in prompt_segs))

        def _pasted(segs):
            # every line of a paragraph is a block of its own: a short one ("Secondary", typed by the state after a line
            # break under a pasted prompt) is the state's own heading, not a run of the prompt, so it keeps the paragraph
            if segs and all(len(seg.split()) >= _MIN_WORDS and _in_prompt(seg, prompt_text, prompt_segs) for seg in segs):
                return True
            words = " ".join(segs).split()
            return len(words) >= _LEAD_WORDS and _lead_run(words, prompt_words)[0] == len(words)

        def is_prompt(n):
            if n.tag not in ("p", "li"):
                return False
            segs = _segments(n)
            if self.bold_italic and n.tag == "p" and segs and _all_bold_italic(n):
                return True
            if _is_heading(n, segs):
                return False
            if _GUIDE_CODE.match(n.text()) and segs and all(_in_prompt(seg, prompt_text, prompt_segs) or _resembles(seg, prompt_segs)
                                                              for seg in segs):
                return True           # a typed Guide item code and the Guide's words (the state changed some: `its` for `the eligible agency's`)
            return _pasted(segs) or (bool(segs) and _FOOTNOTE_MARK.match(segs[0]) is not None and _pasted([_FOOTNOTE_MARK.sub("", segs[0])] + segs[1:]))

        # a short block (`PUBLIC COMMENT.—`, under the five words a state's own line could be) that reads on into the
        # pasted block after it, in the prompt's own order, is that block's lead-in
        blocks = [n for n in hr.find_all(answer, lambda n: n.tag in ("p", "li")) if n.text().strip()]
        verdict = [is_prompt(n) for n in blocks]
        printed = _squash(prompt.text()).lower() if prompt is not None else ""

        def _own_label(n):
            # the state's own outline label: a typed marker the Guide does not print before these words (Ohio's `j.`, the
            # Guide's is `4.`), or a list item set in bold (its number is the state's list: Texas's `3.`); not the Guide's
            # own title pasted ahead of its prompt (`4. Preparing Teachers and Faculty`, which the Guide prints)
            text = _squash(n.text())
            if _MARKER.match(text):
                return text.lower() not in printed
            return n.tag == "li" and _set_in(n, {"strong", "b", "u"})

        lead_ins = set()
        for i in range(len(blocks) - 1):
            segs, after = _segments(blocks[i]), _segments(blocks[i + 1])
            if (not verdict[i] and verdict[i + 1] and segs and after and len(segs) == 1 and 0 < len(segs[0].split()) < _MIN_WORDS
                    and not _is_heading(blocks[i], segs) and not _own_label(blocks[i])
                    and segs[0] + " " + " ".join(after[0].split()[:_RUN_WORDS]) in prompt_text):
                lead_ins.add(id(blocks[i]))

        return (lambda n: id(n) in lead_ins or is_prompt(n)), (lambda line: _cut_lead(line, prompt_words, block_ends))


# ---- the page title and the answer as a stream of lines ---------------------------------------------------

def _decode(raw: bytes) -> str:
    m = re.search(rb"charset=([\w-]+)", raw[:4096])
    return raw.decode(m.group(1).decode() if m else "utf-8", errors="replace")


def _clean_line(s: str) -> str:
    return " ".join(html_mod.unescape(s).replace("\xa0", " ").replace("​", "").split())


class BlockLines(HTMLParser):
    """The portal's answer markup as lines: one line per paragraph or list item; an `ol` item is numbered (from its
    list's `start`, which the portal writes as `<ol start="n">` for each item) and a `ul` item bulleted, as the browser
    shows them; a table row is one line, its cells joined by a bar."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = [""]
        self.lists: list[list] = []
        self.marker = ""
        self.cells = 0

    def _break(self):
        if self.lines[-1] != "":
            self.lines.append("")

    def handle_starttag(self, tag, attrs):
        if tag in ("ul", "ol"):
            self._break()
            # an `ol start="n"` numbers its first item n (the portal writes each item as its own list)
            self.lists.append([tag, hr.list_start(dict(attrs).get("start")) - 1 if tag == "ol" else 0])
        elif tag == "li":
            self._break()
            kind = self.lists[-1] if self.lists else ["ul", 0]
            kind[1] += 1
            self.marker = f"{kind[1]}. " if kind[0] == "ol" else "• "
            self.lines[-1] = self.marker
        elif tag in ("td", "th"):
            if self.cells:
                self.lines[-1] += " | "      # a table row is one line, its cells joined by a bar
            self.cells += 1
        elif tag in ("p", "div", "br", "tr", "table"):
            self.cells = 0
            self._break()

    def handle_endtag(self, tag):
        if tag in ("ul", "ol") and self.lists:
            self.lists.pop()
        if tag == "li" and self.lines[-1].replace("\xa0", " ").strip() == self.marker.strip():
            self.lines[-1] = ""          # an empty list item: its marker is ours, not the source's
        if tag in ("p", "li", "div", "tr", "ul", "ol", "table"):
            self._break()

    def handle_data(self, data):
        self.lines[-1] += data

    def text_lines(self) -> list[str]:
        return [l for l in (_clean_line(x) for x in self.lines) if l]


_PORTAL_TITLE_TAIL = re.compile(r" - [0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12} \| WIOA State Plan Portal$")


def portal_blocks_to_text(raw: bytes) -> str:
    """One Perkins V block of a combined plan on wioaplans.dol.gov: the page title (plan, section and block,
    without the node's UUID and the site name), the plan-modification label, the block's heading, and the state's
    answer (`plan-answer__value`). The federal prompt (`plan-description`), the plan navigation, the link to the
    earlier year's narrative and the rest of the page are not the state's text."""
    page = _decode(raw)
    t = re.search(r"<title>(.*?)</title>", page, flags=re.S)
    title = _clean_line(t.group(1)) if t else ""
    if not _PORTAL_TITLE_TAIL.search(title):
        raise ValueError("not a plan-portal block: the page title does not end with a node id and the portal's name")
    title = _PORTAL_TITLE_TAIL.sub("", title)
    mod = re.search(r'<span class="plan-mod-year">(.*?)</span>', page, flags=re.S)
    heading = re.search(r"<h3>(.*?)</h3>", page, flags=re.S)
    at = page.find('class="plan-answer__value')
    if at < 0 or not heading:
        raise ValueError("no answer (plan-answer__value) or block heading in the plan-portal page")
    end = page.find("</div>", at)
    parser = BlockLines()
    parser.feed(page[page.index(">", at) + 1:end])
    head = [title] + ([_clean_line(mod.group(1))] if mod else []) + [_clean_line(re.sub(r"<[^>]+>", "", heading.group(1)))]
    return "\n".join(head + parser.text_lines()) + "\n"
