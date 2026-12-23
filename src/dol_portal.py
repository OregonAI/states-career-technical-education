"""The DOL WIOA State Plan Portal (wioaplans.dol.gov): one Perkins block of a combined plan as text. Moved here from
the copies in the state modules (issue #87); a state module calls these and never another state's.

Two readers, because the portal's answer markup was read two ways before it was shared and each keeps its output:

* `portal_to_text` reads the page as a tree (`corpus_toolkit.html_reader`) and writes the plan and section names, the block's
  heading and the state's answer one line per paragraph, list item and table row (Alabama, Arkansas, Florida,
  Georgia, Minnesota). The portal prints the federal Plan Guide's prompt apart from the answer (`div.plan-description`),
  and some states pasted it into their answer as well; `prompt` is the state's rule for leaving such text out
  (docs/spec.md, Perkins plans 2), or None to keep every word of the answer (Arkansas).
* `portal_blocks_to_text` reads the answer with the same tree reader, with the page title for its first line; a bulleted item
  opens with a dot (`html_reader.dot_bullets`), as Delaware's and Idaho's blocks have always printed it (Delaware, Idaho)."""
from __future__ import annotations

import difflib
import html as html_mod
import itertools
import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from corpus_toolkit import html_reader as hr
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
_NEXT_WORDS = 40        # the next block of a paste starts at most this many words of the held prompts on from where the last dropped one ends
_RUN_BLOCKS = 3         # a pasted prompt of another block is this many blocks in a row, at least
_RUN_WORDS = 3          # a run that resumes after such a change is at least this long


_SENTENCE_END = re.compile(r"(?<=[.?!])\s+(?=[A-Z0-9(])")
_MIN_SENTENCE_WORDS = 8         # a shorter sentence is too little to tell a retyped prompt from the state's own words
_SENTENCE_NEAR = 0.9            # and `Text Box 3` for `Text Box 5` is the state's change


def _segments(node, sentences: bool = False) -> list[str]:
    """The words of each block of `node` for comparing it with the prompt: one string per paragraph or list
    item, case, punctuation and spacing ignored, and a typed list marker (`1.`, `b.`) at the start of a block
    ignored, because the portal numbers the prompt's lists itself and the state typed its own numbers; a one-letter
    word (`a`, `(c)`) is ignored throughout, on both sides, because a state may type the prompt's sub-item letters
    inline. With `sentences`, each block is cut into its sentences first."""
    def raw_text(n):
        out = []
        for c in n.children:
            if isinstance(c, str):
                out.append(c)
            elif c.tag not in hr.SKIP and c.tag != "sup":      # a footnote mark (`section 132 <sup>1</sup>`) is not words
                gap = _GAP if c.tag in hr.BLOCK | hr.BREAKS else ""
                out.append(gap + raw_text(c) + gap)
        return "".join(out)
    blocks = raw_text(node).split(_GAP)
    if sentences:
        blocks = [part for block in blocks for part in _SENTENCE_END.split(" ".join(block.split()))]
    return [seg for seg in map(_seg, blocks) if seg]


def _seg(text: str) -> str:
    """One block's words as `_segments` counts them."""
    text = _MARKER.sub("", _squash(text))
    return " ".join(w for w in re.sub(r"[^a-z0-9 ]", " ", text).split() if len(w) > 1 or w.isdigit())


_CTE = re.compile(r"\bcareer (?:and )?technical education\b")


def _canon(seg: str) -> str:
    """A block of twelve words or more with the Guide's term `career and technical education` and a state's `career-technical
    education` both written as the Guide's short form `CTE`: a state that retyped a prompt spelled the term out. A shorter
    block is left as it is, because too little is left of it to tell a retyped prompt from the state's own heading
    (Georgia's `ii. expand access to career-technical education for special populations;`)."""
    return _CTE.sub("cte", seg) if len(seg.split()) >= _LEAD_WORDS else seg


# ---- the Guide's prompts as every held portal page prints them ----------------------------------------------------

GUIDE_PROMPTS_FILE = Path(__file__).with_name("plan_guide_prompts.txt")


def guide_prompts_from(pages: Iterable[bytes]) -> list[str]:
    """Every block of 5 words or more of the Plan Guide's prompt that these portal pages print apart from the answer
    (`div.plan-description`), as `_segments` reads it, each once, in the order the pages (as given) print them, so that blocks
    that follow one another in a prompt follow one another here. The portal prints only the prompt of the block a page is; a
    state may paste the prompt of another block into its answer, which the page it was pasted into cannot match alone."""
    found: dict[str, None] = {}
    for raw in pages:
        tree = hr.parse(raw)
        for prompt in hr.find_all(tree, lambda n: "plan-description" in n.classes):
            found.update(dict.fromkeys(seg for seg in _segments(prompt) if len(seg.split()) >= _MIN_WORDS))
    return list(found)


def write_guide_prompts(snapshot_dir: Path | None = None) -> None:
    """Write `plan_guide_prompts.txt` from the portal pages held in `_meta/snapshots/` (run again after a page is re-fetched)."""
    folder = snapshot_dir or Path(__file__).resolve().parent.parent / "_meta" / "snapshots"
    pages = [raw for raw in (p.read_bytes() for p in sorted(folder.glob("*.html"))) if b"plan-description" in raw]
    GUIDE_PROMPTS_FILE.write_text("\n".join(guide_prompts_from(pages)) + "\n", encoding="utf-8")


GUIDE_PROMPTS = GUIDE_PROMPTS_FILE.read_text(encoding="utf-8").splitlines() if GUIDE_PROMPTS_FILE.is_file() else []


def _in_prompt(seg: str, prompt_text: str, prompt_segs: list[str]) -> bool:
    """A block's words are a run of the portal's prompt, or (for a block of 40 characters or more) all but a word
    or two of one of the prompt's own blocks. A block that spells `CTE` out is compared with the prompt as `_canon` reads it."""
    canon = _canon(seg)
    if canon != seg:
        return _in_prompt(canon, " ".join(_canon(p) for p in prompt_segs), [_canon(p) for p in prompt_segs])
    if seg in prompt_text:
        return True
    return len(seg) >= 40 and any(abs(len(seg) - len(p)) <= len(seg) // 10 + 1 and difflib.SequenceMatcher(None, seg, p).ratio() >= _NEAR
                                  for p in prompt_segs)


def _similar(a: str, b: str, ratio: float) -> bool:
    """`a` and `b` are at least `ratio` alike (the cheap upper bounds first: it is asked of every sentence of a long page)."""
    if abs(len(a) - len(b)) > len(a) * (1 - ratio) * 2:
        return False
    m = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return m.real_quick_ratio() >= ratio and m.quick_ratio() >= ratio and m.ratio() >= ratio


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
    paragraph with a short line of its own among prompt lines is kept whole, except that a line of it that is wholly a block of
    the prompt (and closes like a sentence) is dropped, and so is a paragraph that is only a heading the state set
    (`_is_heading`). Four rules read what a state retyped (#97): a block of twelve words or more that spells `career-technical
    education` where the Guide has `CTE` (`_canon`); a paragraph of two sentences or more of which every sentence of eight words
    or more is one of the prompt's, as near as the retyping left it (`_sentences_pasted`: Pennsylvania's item G with a sentence
    of its own making inserted); and, for a prompt of ANOTHER block, the held portal pages' prompts as a whole
    (`plan_guide_prompts.txt`, `GUIDE_PROMPTS`): a block of twelve words or more that is one of them is dropped when it is one of
    three or more such blocks in a row (a pasted prompt is several blocks; one alone is the state quoting the statute in its own
    table or list), and so is a block that is the next words of those prompts after one dropped, within a few lines (the state
    answers each pasted item under it). The one thing the states differ on:
    `bold_italic` also drops a paragraph set wholly in bold italics, the mark Minnesota used for a pasted prompt (60 of
    its 61 such paragraphs repeat the portal's prompt, and the 61st is from another part of the Plan Guide)."""
    bold_italic: bool = False

    def __call__(self, tree, answer):
        prompt = hr.find(tree, lambda n: "plan-description" in n.classes)
        prompt_segs = _segments(prompt) if prompt is not None else []
        prompt_text = " ".join(prompt_segs)
        prompt_words = prompt_text.split()
        block_ends = frozenset(itertools.accumulate(len(seg.split()) for seg in prompt_segs))
        guide_text = " ".join(GUIDE_PROMPTS)
        guide_words = guide_text.split()

        def _pasted(segs):
            # every line of a paragraph is a block of its own: a short one ("Secondary", typed by the state after a line
            # break under a pasted prompt) is the state's own heading, not a run of the prompt, so it keeps the paragraph
            if segs and all(len(seg.split()) >= _MIN_WORDS and _in_prompt(seg, prompt_text, prompt_segs) for seg in segs):
                return True
            words = " ".join(segs).split()
            return len(words) >= _LEAD_WORDS and _lead_run(words, prompt_words)[0] == len(words)

        prompt_sentences = _segments(prompt, sentences=True) if prompt is not None else []

        def _sentences_pasted(n):
            # every sentence of the paragraph is a sentence of the prompt, within the state's retyping (`Text Box 3` for `Text Box 5`),
            # and the paragraph has more than one: a state's sentence of its own, or a short one, keeps it
            sents = _segments(n, sentences=True)
            return len(sents) > 1 and all(len(sent.split()) >= _MIN_SENTENCE_WORDS and (sent in prompt_text or any(
                _similar(sent, p, _SENTENCE_NEAR) for p in prompt_sentences)) for sent in sents)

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
            return _pasted(segs) or _sentences_pasted(n) or (bool(segs) and _FOOTNOTE_MARK.match(segs[0]) is not None and _pasted([_FOOTNOTE_MARK.sub("", segs[0])] + segs[1:]))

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

        # a state may paste the prompt of another block (Pennsylvania's block c pastes block d's), which this page's prompt does not
        # print. A block of twelve words or more that is a block of a prompt some held portal page prints is dropped when it is one
        # of a run of three or more such blocks (or blocks dropped already) in a row: a pasted prompt is several blocks, while one
        # such block alone is the state quoting the statute in its own table or list (Texas's block d, Washington's block d)
        def _guide_block(n):
            segs = _segments(n)
            if not segs:
                return False
            if all(len(seg.split()) >= _LEAD_WORDS and _in_prompt(seg, guide_text, GUIDE_PROMPTS) for seg in segs):
                return True
            words = " ".join(segs).split()          # or one paragraph that runs on through several blocks of a prompt in their order
            if words[0].isdigit():                  # (a typed `(8)` is not stripped like `8.`: it is a number the state typed, not a word)
                words = words[1:]
            return len(words) >= _LEAD_WORDS and _lead_run(words, guide_words)[0] == len(words)

        def _guide_span(n):
            """Where in the held prompts' words the block starts and ends."""
            words = " ".join(_segments(n)).split()
            found = [b for b in difflib.SequenceMatcher(None, words, guide_words, autojunk=False).get_matching_blocks() if b.size >= _RUN_WORDS]
            if not found:
                return None
            return min(b.b for b in found), max(b.b + b.size for b in found)

        guide_hit = [not v and _guide_block(n) for n, v in zip(blocks, verdict)]
        run_dropped, at = set(), 0
        while at < len(blocks):
            end = at
            while end < len(blocks) and (guide_hit[end] or verdict[end]):
                end += 1
            if sum(guide_hit[at:end]) >= _RUN_BLOCKS:
                run_dropped.update(id(n) for n, hit in zip(blocks[at:end], guide_hit[at:end]) if hit)
            at = max(end, at + 1)
        # the state keeps the Guide's order, and what it wrote between the pasted blocks answers them: a block that is the next
        # words of the held prompts after one dropped (within a few lines) belongs to the same paste (Pennsylvania's `(7)`, `(8)`)
        last = None
        for n, hit in zip(blocks, guide_hit):
            if not hit:
                continue
            span = _guide_span(n)
            if span is None:
                continue
            start, here = span
            if id(n) in run_dropped:
                last = here
            elif last is not None and 0 <= start - last <= _NEXT_WORDS:
                run_dropped.add(id(n))
                last = here
        verdict = [v or id(n) in run_dropped for n, v in zip(blocks, verdict)]

        lead_ins = set()
        for i in range(len(blocks) - 1):
            segs, after = _segments(blocks[i]), _segments(blocks[i + 1])
            if (not verdict[i] and verdict[i + 1] and segs and after and len(segs) == 1 and 0 < len(segs[0].split()) < _MIN_WORDS
                    and not _is_heading(blocks[i], segs) and not _own_label(blocks[i])
                    and segs[0] + " " + " ".join(after[0].split()[:_RUN_WORDS]) in prompt_text):
                lead_ins.add(id(blocks[i]))

        dropped = lambda n: id(n) in lead_ins or id(n) in run_dropped or is_prompt(n)

        # a paragraph kept whole because one of its lines is the state's own (`Secondary`, or a sentence of its own before a line
        # break) can still hold a line that is wholly a block of the prompt, as a paragraph of its own would be dropped: that line, as
        # the reader prints it, is dropped too. A line that does not close with a full stop, a semicolon, a question or exclamation
        # mark is a heading the state set (`_is_heading`) and stays.
        pasted_lines = set()
        for n, gone in zip(blocks, verdict):
            if not gone and n.tag == "p" and len(_segments(n)) > 1:
                for line in hr.render(n):
                    seg = _seg(line)
                    if line.endswith(_HEADING_END) and len(seg.split()) >= _MIN_WORDS and _in_prompt(seg, prompt_text, prompt_segs):
                        pasted_lines.add(" ".join(line.split()))

        def trim(line):
            return "" if line in pasted_lines else _cut_lead(line, prompt_words, block_ends)
        return dropped, trim


# ---- the page title and the answer as a stream of lines ---------------------------------------------------

def _text_line(s: str) -> str:
    """A line of the parsed tree: its entities are already decoded, so they are not decoded a second time."""
    return " ".join(s.replace("\xa0", " ").replace("​", "").split())


def _clean_line(s: str) -> str:
    """A string cut from the page source by a regular expression (the title, the heading): decode its entities once."""
    return _text_line(html_mod.unescape(s))


_PORTAL_TITLE_TAIL = re.compile(r" - [0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12} \| WIOA State Plan Portal$")


def portal_blocks_to_text(raw: bytes) -> str:
    """One Perkins V block of a combined plan on wioaplans.dol.gov: the page title (plan, section and block,
    without the node's UUID and the site name), the plan-modification label, the block's heading, and the state's
    answer (`plan-answer__value`). The federal prompt (`plan-description`), the plan navigation, the link to the
    earlier year's narrative and the rest of the page are not the state's text."""
    page = hr.decode(raw)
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
    lines = hr.render(hr.parse_text(page[page.index(">", at) + 1:end]), marker=hr.dot_bullets, trim=_text_line)
    head = [title] + ([_clean_line(mod.group(1))] if mod else []) + [_clean_line(re.sub(r"<[^>]+>", "", heading.group(1)))]
    return "\n".join(head + lines) + "\n"
