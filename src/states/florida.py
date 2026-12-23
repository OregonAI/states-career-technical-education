"""Florida: the Legislature's Online Sunshine section pages of the Florida Statutes, and the Perkins V plan's four blocks
as the DOL WIOA State Plan Portal prints them. Florida's administrative rules (flrules.org) are published only as legacy Word
(.doc) files, so they are stubs and need no reader here. Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re
import urllib.parse

from src import dol_portal
from corpus_toolkit import html_reader as hr
from corpus_toolkit.html_reader import SKIP, Node, find_all
from src.ingest_common import _squash


# ---- the Legislature's section pages ----------------------------------------------------------

def _sections(node) -> list:
    """The page's `<div class="Section">` nodes, outermost only, in page order (a chapter page holds many)."""
    out = []
    for c in node.children:
        if isinstance(c, Node):
            if c.tag == "div" and c.attrs.get("class") == "Section":
                out.append(c)
            else:
                out.extend(_sections(c))
    return out


_SECTION_NUMBER = re.compile(r"\d+\.\d+")


def _begins(line: str, marker: str) -> bool:
    """A line opens on `marker`. A marker that is a bare section number (`1011.803`) must end where the number ends, so
    a neighbouring section whose number only begins with it (`1011.8035`) is not that section."""
    if _SECTION_NUMBER.fullmatch(marker):
        return line == marker or (line.startswith(marker) and line[len(marker)].isspace())
    return line.startswith(marker)


def fs_html_to_text(raw: bytes, slice_: dict | None = None) -> str:
    """The section as lines, read by the shared HTML reader (`html_reader`): a line for the heading, one for each numbered
    paragraph's own text (a nested paragraph starts a new line) and one for the history note. A slice is the lines from the first line that begins with `section_start` to the line
    before the first later line that begins with `section_end_before` (a subsection range of a long section)."""
    lines = [line for section in _sections(hr.parse(raw)) for line in hr.render(section)]
    if not lines:
        raise ValueError("Florida statute page has no section: the page layout changed or it is not a section page")
    if slice_:
        start = next((i for i, l in enumerate(lines) if _begins(l, slice_["section_start"])), None)
        if start is None:
            raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the page")
        stop = next((i for i in range(start + 1, len(lines)) if _begins(lines[i], slice_["section_end_before"])), None)
        if stop is None:
            raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section start")
        lines = lines[start:stop]
    return "\n".join(lines) + "\n"

# ---- the Perkins V plan: one node of the plan on the DOL WIOA State Plan Portal --------------------------------------
# (the HTML tree reader is the shared one, `corpus_toolkit.html_reader`; the portal reader is `src/dol_portal.py`, issue #87)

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
            elif c.tag not in SKIP and bare(c):
                return True
        return False
    return not bare(n)


def _prompt_nodes(answer) -> set[int]:
    """The ids of the answer's top-level paragraphs, and of bold runs that open after a line break inside a paragraph,
    that are Plan Guide prompt text."""
    drop, prev_prompt = set(), False
    for n in answer.children:
        if not isinstance(n, Node) or n.tag in SKIP:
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
    for p in find_all(answer, lambda n: n.tag == "p"):          # a prompt set after the state's text, past a line break
        for prev, n in zip(p.children, p.children[1:]):
            if isinstance(prev, Node) and prev.tag == "br" and isinstance(n, Node) and n.tag in ("strong", "b") \
                    and _ITEM_LABEL.match(n.text()):
                drop.add(id(n))
    return drop


def _prompt_rule(tree, answer):
    """Florida's rule for a prompt pasted into the answer, as `(skip, trim)` for the shared reader."""
    drop = _prompt_nodes(answer)
    return (lambda n: id(n) in drop), (lambda line: line)


def dol_to_text(raw: bytes) -> str:
    """One node of the plan on the portal (the shared reader, `src.dol_portal`): the plan and section names and the node
    heading the page prints, then the state's own narrative (`div.plan-answer__value`) one line per paragraph, list item
    ('- ' or 'n. ') and table row (cells joined by ' | '). The Plan Guide's prompt text, which the state pasted into its
    answer in bold, is left out paragraph by paragraph (docs/spec.md, Perkins plans 2)."""
    return dol_portal.portal_to_text(raw, _prompt_rule)


_FS_CITE = re.compile(r"s\. (\d+\.\d+)((?:\(\w+\))*)(?:-\((\w+)\))?, Florida Statutes \(\d{4}\)")


def _check_statute(src, text, what_is):
    """The first line prints the section's number (`1012.43 Career teachers.`): the cited number exactly, not one it
    begins with. A subsection cut opens on the innermost label of the citation (`(1)(c)` opens on `(c)`)."""
    m = _FS_CITE.fullmatch(src["citation"])
    if not m:
        raise ValueError(f"{src['id']}: citation {src['citation']!r} is not a section of the Florida Statutes")
    number, path = m.group(1), re.findall(r"\(\w+\)", m.group(2))
    first = text.splitlines()[0] if text.strip() else ""
    chapter = number.split(".")[0]
    whole_cut = bool(src.get("slice")) and src["slice"]["section_start"] == number     # the whole section, cut from its chapter's page
    if src.get("url") and not re.search(rf"/Sections/0*{re.escape(number)}\.html$", src["url"]) and not (
            whole_cut and re.search(rf"/0*{re.escape(chapter)}/0*{re.escape(chapter)}\.html$", src["url"])):     # chapter 446 is filed as 0446
        raise ValueError(f"{src['id']}: the url is not s. {number}: {src['url']}")
    if whole_cut:
        if not re.match(rf"{re.escape(number)}\s", first):
            raise ValueError(f"{src['id']}: {what_is} does not open on s. {number}: it opens {first[:60]!r}")
        return False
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


def snapshot(src, fetcher, dest, refetch):
    """flrules.org prints a rule's incorporated list on a reference page (`reference.asp?No=Ref-n`), under 'Adopted
    Document(s)', as a link to the workbook the Board adopted; the 'Proposed Document(s)' beside it are the coded draft
    and are not the list. The snapshot is the adopted workbook's own bytes, read from that link on the page the seed
    entry records. A page with no adopted document is an error: nothing is kept."""
    if (src.get("format") or "") != "xlsx" or not urllib.parse.urlsplit(src["url"]).path.lower().endswith("/reference.asp"):
        return None
    if dest.is_file() and not refetch:
        return dest.read_bytes(), False
    page = fetcher.get(src["url"]).body.decode("utf-8")
    if "Adopted Document(s)" not in page or "Proposed Document(s)" not in page:
        raise ValueError(f"{src['id']}: the reference page has no 'Adopted Document(s)' section: the page layout changed")
    adopted = page.split("Adopted Document(s)", 1)[1].split("Proposed Document(s)", 1)[0]
    link = re.search(r'href="([^"]+\.xlsx)"', adopted, re.I)
    if link is None:
        raise ValueError(f"{src['id']}: the reference page lists no adopted .xlsx document")
    href = urllib.parse.quote(link.group(1), safe="/:?&=%")
    raw = fetcher.get(urllib.parse.urljoin(src["url"], href)).body
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)
    return raw, True


def _is_whole_cut(src) -> bool:
    """The document is a whole section cut from its chapter's page (the slice opens on the section's own number)."""
    sl = src.get("slice")
    return bool(sl) and _SECTION_NUMBER.fullmatch(sl["section_start"]) is not None


def notes(src, fmt, text):
    if src["doc_type"] == "statute":
        page = "" if _is_whole_cut(src) else "the section's page on "      # a whole-section cut says which page in its own sentence
        return (f"Text taken from {page}the Legislature's Online Sunshine site (the 'The 2026 Florida Statutes' "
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
    if src["doc_type"] == "statute" and _is_whole_cut(src):
        return (f" This document is the whole of s. {sl['section_start']}, cut from the chapter's page on the site: the lines from the first line that begins '{sl['section_start']}' to the line before the first line that begins "
                f"'{sl['section_end_before']}'. The chapter's other sections are not mirrored here.")
    if src["doc_type"] == "statute" and sl:
        return (f" This document is part of the section: the lines from the first line that begins '{sl['section_start']}' "
                f"to the line before the first line that begins '{sl['section_end_before']}'. The rest of the section is "
                "general education law and is not mirrored here (docs/spec.md, Out).")
    return ""
