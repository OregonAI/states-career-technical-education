"""Iowa: the Perkins V state plan's blocks cut from the Department of Education's one PDF, and section slices of the
Legislature's Iowa Code and Administrative Code PDFs. Whole PDFs are the shared reader's (`ingest_common`). Hooks are
described in src/states/__init__.py."""
from __future__ import annotations

import html as html_mod
import re
import subprocess
import tempfile
from pathlib import Path

from src.ingest_common import _LIGATURES, _squash
from src.ingest_common import _MONTHS
from src.states import UNHANDLED


def _pages(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, ligature glyphs written as their letters."""
    text = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True,
                          check=True).stdout.decode("utf-8", "replace").translate(str.maketrans(_LIGATURES))
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()
    return pages


def _join(pages: list[str]) -> str:
    text = "\n".join(line.rstrip() for line in "\n".join(pages).split("\n"))
    return re.sub(r"\n{3,}", "\n\n", text)


def _layout(raw: bytes) -> str:
    return _join(_pages(raw))


END_OF_FILE = "[end of file]"      # a `section_end_before` that means the cut runs to the last line of the file


def _cut(text: str, slice_: dict) -> str:
    start = text.find(slice_["section_start"])
    if start < 0:
        raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the PDF")
    if slice_["section_end_before"] == END_OF_FILE:
        return text[start:].strip() + "\n"
    stop = text.find(slice_["section_end_before"], start + len(slice_["section_start"]))
    if stop < 0:
        raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section start "
                         f"{slice_['section_start']!r}")
    return text[start:stop].rstrip() + "\n"


_PLAN_HEADER = "Iowa\u2019s State Plan for Perkins V (2025-2029) \u2013 Updated"


def _drop_trailing_header(block: str) -> str:
    """A block that ends where the next block opens a page also ends on that page's running header, which is printed
    above the next block's heading. It is the next page's furniture, not this block's text."""
    lines = block.rstrip("\n").split("\n")
    while lines and (not lines[-1].strip() or lines[-1].strip() == _PLAN_HEADER):
        lines.pop()
    return "\n".join(lines) + "\n"


# The Department's PDF prints the federal Plan Guide's wording in bold above each answer, in two ways: the prompts in the colour
# #575757, and the Guide's sub-items and text-box lines (the statute's purposes (A) to (D) under B.1.d, the sub-items under
# B.2.b (i to iii), B.2.c (i to vii) and B.3.a (i to iv), the Guide's "As part of the written response" notes) in the Guide's own embedded copy of Arial, FQWRUN+Arial,
# which the state's text does not use. The answers, the block headings and the state's own bold lead-ins are in other fonts or
# in regular type. The seed entries cut the PDF at printed lines (`slice`); the Guide's wording is left out of every cut
# (docs/spec.md, Perkins plans 2).
_PROMPT_COLOR = "#575757"
_GUIDE_FAMILY = "FQWRUN+Arial"
_LEFT_BEHIND = re.compile(r"\(Section \d+\([a-z]\)[^)\n]*\) of Perkins V\)|\bSee Text Box \d")


def _key(line: str) -> str:
    """A line's letters and digits, for matching the same line read by pdftotext and by pdftohtml."""
    return re.sub(r"\W+", "", line.translate(str.maketrans(_LIGATURES))).casefold()


def _prompt_lines(raw: bytes) -> list[tuple[int, list[str]]]:
    """(page, keys) for every visual line that has a bold element in the Plan Guide's prompt colour, the whole line
    (a prompt's number may be a separate element of the same line)."""
    with tempfile.TemporaryDirectory() as tmp:                 # pdftohtml cannot read standard input
        pdf = Path(tmp) / "plan.pdf"
        pdf.write_bytes(raw)
        xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], capture_output=True,
                             check=True).stdout.decode("utf-8", "replace")
    return _prompt_lines_from_xml(xml)


def _prompt_lines_from_xml(xml: str) -> list[tuple[int, list[str]]]:
    colored = {m.group(1) for m in re.finditer(r'<fontspec id="(\d+)" [^>]*family="([^"]*)" color="([^"]*)"', xml)
               if m.group(3) == _PROMPT_COLOR or m.group(2) == _GUIDE_FAMILY}
    pages: dict[int, list[tuple[int, int, bool, str]]] = {}
    page = 0
    for m in re.finditer(r'<page number="(\d+)"|<text top="(\d+)" left="(\d+)"[^>]*font="(\d+)">(.*?)</text>', xml, flags=re.S):
        if m.group(1):
            page = int(m.group(1))
            continue
        text = html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(5)))
        pages.setdefault(page, []).append((int(m.group(2)), int(m.group(3)),
                                           m.group(4) in colored and "<b>" in m.group(5) and bool(text.strip()), text))
    out = []
    for number, elements in sorted(pages.items()):
        keys, seen = [], []
        for top, _, is_prompt, _ in elements:
            if not is_prompt or any(abs(top - t) <= 4 for t in seen):
                continue
            line = " ".join(" ".join(t for tp, _, _, t in sorted(elements, key=lambda e: e[1]) if abs(tp - top) <= 4).split())
            seen.append(top)
            if _key(line):
                keys.append(_key(line))
        if keys:
            out.append((number, keys))
    return out


def _plan_layout(raw: bytes) -> str:
    """The plan's layout text with every prompt line removed."""
    pages = _pages(raw)
    for number, keys in _prompt_lines(raw):
        lines = pages[number - 1].split("\n")
        for key in keys:
            at = next((i for i, l in enumerate(lines) if _key(l) == key), None)
            if at is None:
                raise ValueError(f"prompt line {key[:50]!r} (page {number}) is not found in the layout text: the PDF's "
                                 f"layout changed, and the Guide's wording would stay in the document")
            del lines[at]
        pages[number - 1] = "\n".join(lines)
    return _join(pages)


_PLAN_IDENTITY = "Iowa\u2019s State Plan for Perkins V (2025-2029)"


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` of the plan's
    layout text with the Guide's prompts removed, after the check that the file is Iowa's plan."""
    layout = _plan_layout(raw)
    if _squash(_PLAN_IDENTITY) not in _squash(layout):
        raise ValueError(f"PDF is not the Iowa Perkins V plan: {_PLAN_IDENTITY!r} is not printed in it")
    block = _cut(layout, slice_)
    if left := _LEFT_BEHIND.search(block):
        raise ValueError(f"Plan Guide wording is left in the cut ({left.group(0)!r}): the PDF's prompt fonts changed")
    return _drop_trailing_header(block)


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    if fmt == "pdf" and slice_:
        return _cut(_layout(raw), slice_)
    return None


# ---- identity ---------------------------------------------------------------------------------------

_CODE_NUM = r"\d+[A-Z]?\.\d+[A-Z]?"
_CODE_SECTION = re.compile(rf"Iowa Code ({_CODE_NUM})")
_CODE_RANGE = re.compile(rf"Iowa Code ({_CODE_NUM}) - ({_CODE_NUM})")
_CODE_PART = re.compile(rf"Iowa Code ({_CODE_NUM})(\(.+\))")
_STAT_HEAD = re.compile(rf"^\s{{0,4}}({_CODE_NUM})\s+[A-Z][^\n]*\.\s*$")
_IAC_CITE = re.compile(r"281 IAC (\d+\.\d+)")
_IAC_CHAPTER = re.compile(r"281 IAC chapter (\d+)")
_IAC_HEAD = re.compile(r"\n[ \t]*\n281\u2014(\d+\.\d+)\(\w+\)\s")


def _check_statute(src, text, what_is):
    """The Legislature's section PDFs and chapter PDF print each section as a line `256.125 Definitions.`. A whole section
    is the file with that one heading, a range opens on its first section and closes on its last. A cut inside one section
    (`Iowa Code 256.11(5)(h)`) opens on the words its seed entry names and comes from that section's own file."""
    cite = src["citation"]
    heads = [m.group(1) for l in text.splitlines() if (m := _STAT_HEAD.match(l))]
    if m := _CODE_RANGE.fullmatch(cite):
        ok = bool(heads) and heads[0] == m.group(1) and heads[-1] == m.group(2)
    elif m := _CODE_SECTION.fullmatch(cite):
        ok = heads == [m.group(1)]
    elif m := _CODE_PART.fullmatch(cite):
        ok = (src["url"].endswith(f"/{m.group(1)}.pdf") and bool(src.get("identity_text"))
              and text.startswith(src["slice"]["section_start"]))
    else:
        return False
    if not ok:
        raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints sections {heads[:1]}..{heads[-1:]} "
                         f"({len(heads)} headings)")
    return False                                # the shared check then needs the title or identity_text in the text


def _check_rule(src, text, what_is):
    """A rule is the file whose only heading line is `281\u201446.6(256) Title.`."""
    cite = src["citation"]
    heads = [m.group(1) for m in _IAC_HEAD.finditer("\n\n" + text)]       # a heading follows a blank line; a wrapped reference does not
    if heads != [_IAC_CITE.fullmatch(cite).group(1)]:
        raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints rules {heads}")
    return False


def _check_chapter(src, text, what_is):
    """A chapter file is every rule of the chapter, `281\u201446.1(256)` onward, and no rule of another chapter."""
    cite = src["citation"]
    number = _IAC_CHAPTER.fullmatch(cite).group(1)
    heads = [m.group(1) for m in _IAC_HEAD.finditer("\n\n" + text)]
    if not heads or heads[0] != f"{number}.1" or any(not h.startswith(f"{number}.") for h in heads):
        raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints rules {heads}")
    return False


def check_identity(src, text, what_is):
    cite = src["citation"]
    if src["doc_type"] == "rule" and _IAC_CHAPTER.fullmatch(cite):
        return _check_chapter(src, text, what_is)
    if src["doc_type"] == "statute":
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "rule" and _IAC_CITE.fullmatch(cite):
        return _check_rule(src, text, what_is)
    if src["doc_type"] == "perkins_plan" and src.get("slice") and not src.get("identity_text"):
        # the block must print its own title as a line of its own (the contents page prints every title, but with a dot
        # leader and a page number)
        if _squash(src["title"]) not in [_squash(l) for l in text.splitlines()]:
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['title']!r} "
                             f"is not a line of the block cut from it")
        return True
    return False


# ---- dates ------------------------------------------------------------------------------------------

_HISTORY = re.compile(r"\[ARC [^\]]*\]")
_RULE_EFFECTIVE = re.compile(r"effective (\d{1,2})/(\d{1,2})/(\d{2})\b")


def effective_date(text, doc_type):
    """A rule ends with a history line `[ARC 7795C, IAB 4/17/24, effective 5/22/24; ARC 9103C, IAB 4/16/25, effective
    5/21/25]` that may wrap onto a second line; the date its last amendment took effect is the rule's current text's date,
    transcribed with its two-digit year read as 20yy. A chapter's date is the latest of its rules' dates. A rule that prints
    no history has none."""
    if doc_type != "rule":
        return UNHANDLED
    last = []                                   # each history line's last date; a chapter holds one history line per rule
    for history in _HISTORY.findall(" ".join(text.split())):
        if dates := _RULE_EFFECTIVE.findall(history):
            mon, day, yy = (int(x) for x in dates[-1])
            last.append(f"{2000 + yy:04d}-{mon:02d}-{day:02d}")
    return max(last) if last else None


_PLAN_VERSION = re.compile(rf"^\s*(Updated (?:{_MONTHS}) \d{{4}})\s*$", flags=re.M)


def source_version(text, doc_type, fmt):
    """The title page prints `Updated March 2026` on a line of its own; no other block does."""
    if doc_type == "perkins_plan" and (m := _PLAN_VERSION.search(text)):
        return m.group(1)
    return None


# ---- notes ------------------------------------------------------------------------------------------

def _mark(marker: str) -> str:
    return " ".join(marker.split())


def extra_notes(src, fmt, text, eff, version):
    sl = src.get("slice")
    cut = ""
    if sl:
        end = ("the end of the file" if sl["section_end_before"] == END_OF_FILE
               else f"the line before the first printed '{_mark(sl['section_end_before'])}'")
        cut = (f" This document is {src['title']}, the lines from the first printed '{_mark(sl['section_start'])}' to {end}.")
    if src["doc_type"] == "perkins_plan":
        return (cut + " The state posts its plan as one PDF. The federal Plan Guide's prompt wording, which the PDF sets in bold "
                "type above each answer (the prompts in grey, #575757; the Guide's sub-items, such as the statute's purposes (A) to "
                "(D) under B.1.d and the sub-items under B.2.b (i to iii), B.2.c (i to vii) and B.3.a (i to iv), and its notes "
                "beginning 'As part of the written "
                "response', in the Guide's own embedded copy of Arial), is left out line by line, with a prompt's number "
                "(docs/spec.md, Perkins plans 2); block headings and the state's own bold lead-ins stay. A block that ends where "
                "the next opens a page does not carry that page's running header.")
    if src["doc_type"] in ("statute", "rule"):
        return (cut + " The Legislature's PDF prints a header and footer on each page (the printing date, the edition or "
                "chapter and the page); they are kept as extracted."
                + (" effective_date is the latest date an amendment in the history lines the text prints took effect, as printed "
                   "(two-digit year read as 20yy)." if src["doc_type"] == "rule" and eff else ""))
    return cut
