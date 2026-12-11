"""Indiana: Indiana Code title files (iga.in.gov/ic/2026/Title_<n>.html) cut into sections, and the Perkins State
Plan PDF cut by its printed block headings with the federal Plan Guide's prompts left out. The other PDFs are the
shared reader's (`ingest_common`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from src import html_reader as hr
from src.ingest_common import pdf_to_text

# ---- Indiana Code: one title per file, headings and paragraphs in source order ------------------

_HEADING = re.compile(r'<div class="(section|chapter|article|title)" id="([^"]+)"[^>]*>(.*?)<div style="clear: both;"></div></div>',
                      re.S)
_PARAGRAPH = re.compile(r"<p[^>]*>(.*?)</p>", re.S)
_BLOCK = re.compile(_HEADING.pattern + "|" + _PARAGRAPH.pattern, re.S)
_SPAN = re.compile(r'<span id="(ic_number|shortdescription)"[^>]*>(.*?)</span>', re.S)


def _line(markup: str) -> str:
    """One block's words on one line, read by the shared tree reader (#116)."""
    return " ".join(" ".join(hr.render(hr.parse_text(markup))).split())


def _blocks(raw: bytes) -> list[tuple[str, str, str]]:
    """(kind, id, line) of every heading and paragraph of a title file, in order. The contents lists the file
    prints under each article and chapter are neither (they repeat the headings), and are not read. A kind is
    section, chapter, article, title or `p`; a heading's line is `IC <number> <title>`."""
    page = hr.decode(raw)
    page = page[page.lower().find("<body"):]
    out = []
    for m in _BLOCK.finditer(page):
        if m.group(1):
            parts = {k: _line(v) for k, v in _SPAN.findall(m.group(3))}
            out.append((m.group(1), m.group(2), f"{parts.get('ic_number', '')} {parts.get('shortdescription', '')}".strip()))
        elif line := _line(m.group(4)):
            out.append(("p", "", line))
    return out


def statute_html_to_text(raw: bytes, slice_: dict | None) -> str:
    """The sections from `section_start` to the line before `section_end_before` (printed section numbers: the
    file prints each section under a heading `IC <number> <title>`, and a section amended twice in one session
    under two headings with the same number). The slice ends at the first chapter or article heading after its
    start if that comes before `section_end_before`: a repealed chapter or the next chapter's heading is not part of it. A whole title is never a document."""
    if not slice_:
        raise ValueError("an Indiana Code title file is 8 MB of every chapter: a seed entry must slice it "
                         "(section_start, section_end_before)")
    blocks = _blocks(raw)
    start, end = slice_["section_start"], slice_["section_end_before"]
    first = [i for i, (kind, ident, _) in enumerate(blocks) if kind == "section" and ident == start]
    if len(first) != 1:
        raise ValueError(f"section {start} is printed {len(first)} times as a heading in the title file "
                         f"(the layout changed, the section was renumbered, or the slice is wrong)")
    stop = next((i for i, (kind, ident, _) in enumerate(blocks) if i > first[0] and kind == "section" and ident == end), None)
    if stop is None:
        raise ValueError(f"heading {end} does not follow section {start} in the title file: the slice would be a guess")
    taken = blocks[first[0]:stop]
    for i, (kind, _, _) in enumerate(taken[1:], 1):
        if kind in ("chapter", "article", "title"):          # a chapter's end: what follows (a repealed chapter's
            taken = taken[:i]                                # heading and note, the next chapter's heading) is not its text
            break
    lines: list[str] = []
    for kind, _, line in taken:
        if kind != "p" and lines:
            lines.append("")
        lines.append(line)
    return "\n".join(lines) + "\n"


# ---- Perkins State Plan: one PDF, blocks A to D and the budget table ----------------------------

_PROMPT_START = re.compile(r"^ {3,12}(\(\d+\)|[a-z]\)|[ivx]+\.) ")
_FURNITURE = re.compile(r"^\s*(Indiana Perkins State Plan|FY 2024-2027|IN\.gov/CHE/CTE\s*\d*)\s*$")


def _norm(line: str) -> str:
    return " ".join(line.split())


def _is_heading(line: str, heading: str) -> bool:
    """A flush-left line that is the heading (a heading ending in a colon may be followed by a table's columns)."""
    return (bool(line) and not line[0].isspace()
            and (_norm(line) == heading or (heading.endswith(":") and _norm(line).startswith(heading))))


_GUIDE_WORDING = re.compile(r"\(Section \d+|Text Box \d|\bPerkins (?:V|IV)\b|Carl D\. Perkins|\beligible agency\b|\bsection \d{3}\(|\bState determined levels of performance\b")


_STATE_VOICE = re.compile(r"\b(?:We|Indiana|Indiana's|Commission)\b")      # a prompt the state has written into is kept whole


_RUNNING_HEADER = re.compile(r"^\s*(Indiana Perkins State Plan|FY 2024-2027)\s*$")


def drop_guide_prompts(text: str) -> str:
    """Leaves out the federal Plan Guide's prompts (docs/spec.md, Perkins plans 2). The plan prints each prompt as an
    indented item (`   (1) Describe ...`, `       a) ...`, `           i. ...`) with its continuation lines indented
    further, where the state's own answer is flush left or a bullet. A prompt runs from its first line to the next
    blank line. A prompt that a page break cuts leaves its continuation after the page header as an indented paragraph
    of its own, which `_drop_indented_guide_paragraphs` takes. Page headers and footers and blank lines are kept."""
    lines = text.split("\n")
    out: list[str] = []
    in_prompt = False
    for line in lines:
        if _PROMPT_START.match(line):
            in_prompt = True
        elif not line.strip():
            in_prompt = False
        elif _FURNITURE.match(line):
            pass                                             # furniture stays and does not end a prompt
        elif in_prompt and not re.match(r"^ {5,}\S", line):
            in_prompt = False                                # an answer line: the prompt ended
        if not in_prompt or _FURNITURE.match(line) or not line.strip():
            out.append(line)
    return _drop_indented_guide_paragraphs("\n".join(out))


def _drop_indented_guide_paragraphs(text: str) -> str:
    """A prompt without a label (a bulleted one, a rider such as `Also indicate if ...`, a prompt cut by a page whose
    first half carried the label, a prompt printed indented three spaces with no label): an indented paragraph, every
    line indented three or more spaces and none a table row, that uses the
    Guide's own wording (a Section citation, a Text Box, Perkins V, the eligible agency) and none of the state's
    (`We`, `Indiana`, `Commission`): a prompt the state has written an answer into is kept whole, so no state word is lost."""
    kept = []
    for para in re.split(r"(\n\s*\n)", text):
        lines = [l for l in para.split("\n") if l.strip()]
        if (lines and all(re.match(r"^ {3,}\S", l) for l in lines)
                and not any(re.search(r"\S {3,}\S", l.strip().lstrip("•▪").strip()) for l in lines)
                and not all(_FURNITURE.match(l) for l in lines) and _GUIDE_WORDING.search(" ".join(lines))
                and not _STATE_VOICE.search(" ".join(lines))):
            continue
        kept.append(para)
    return re.sub(r"\n{3,}", "\n\n", "".join(kept)).strip("\n") + "\n"


def slice_plan(text: str, start: str, end_before: str) -> str:
    """The lines from the flush-left heading `start` to the line before the first flush-left `end_before`
    heading after it."""
    lines = text.split("\n")
    first = [i for i, l in enumerate(lines) if _is_heading(l, start)]
    if len(first) != 1:
        raise ValueError(f"{start!r} is printed {len(first)} times as a heading in the plan "
                         f"(the layout changed or the slice is wrong)")
    stop = next((i for i in range(first[0] + 1, len(lines)) if _is_heading(lines[i], end_before)), None)
    if stop is None:
        raise ValueError(f"{end_before!r} does not follow {start!r} in the plan: the slice would be a guess")
    taken = lines[first[0]:stop]
    while taken and (not taken[-1].strip() or _RUNNING_HEADER.match(taken[-1])):
        taken.pop()                    # the next page's running header, which the next block's heading follows
    return "\n".join(taken) + "\n"


_NUM = r"\d+(?:\.\d+)?"
_CHAPTER = re.compile(rf"IC ({_NUM}-{_NUM}-{_NUM})")
_SECTION = re.compile(rf"IC ({_NUM}-{_NUM}-{_NUM}-{_NUM})")
_RANGE = re.compile(rf"IC ({_NUM}-{_NUM}-{_NUM}-{_NUM}) to IC ({_NUM}-{_NUM}-{_NUM}-{_NUM})")
_SECTION_HEADING = re.compile(rf"IC ({_NUM}-{_NUM}-{_NUM}-{_NUM}) (.*)")


def _section_headings(text: str) -> list[tuple[str, str]]:
    """(number, title) of each section the text prints: the first line of each blank-line separated group."""
    return [m.groups() for g in text.split("\n\n") if (m := _SECTION_HEADING.match(g.split("\n", 1)[0]))]


def _check_statute(src, text, what_is):
    """The slice is the cited provision: a chapter citation (`IC 20-37-3`) when every section it prints is in that
    chapter, a section (`IC 20-34-3-19`) when it prints only that section (twice if the file prints two versions), a range
    (`IC 20-19-2-17 to IC 20-19-2-19`) when it opens on the first and ends on the last section. A slice of nothing but
    repealed or expired sections is not in force."""
    cite = src["citation"]
    heads = _section_headings(text)
    nums = [n for n, _ in heads]
    wrong = f"{src['id']}: {what_is} is not {cite}"
    if (m := _RANGE.fullmatch(cite)):
        first, last = m.groups()
        ok = bool(nums) and nums[0] == first and nums[-1] == last
    elif _SECTION.fullmatch(cite):
        ok = bool(nums) and set(nums) == {_SECTION.fullmatch(cite).group(1)}
    elif _CHAPTER.fullmatch(cite):
        chapter = _CHAPTER.fullmatch(cite).group(1)
        ok = bool(nums) and all(n.startswith(chapter + "-") for n in nums) and \
            (src.get("slice") or {}).get("section_start", "").startswith(chapter + "-")
    else:
        raise ValueError(f"{wrong}: its citation is not an Indiana Code chapter, section or range of sections")
    if not ok:
        raise ValueError(f"{wrong}: it prints sections {', '.join(nums[:3]) or 'none'}"
                         f"{' ...' if len(nums) > 3 else ''} (last {nums[-1] if nums else None})")
    if all(title in ("Repealed", "Expired") for _, title in heads):
        raise ValueError(f"{wrong}: every section it prints is repealed or expired, so it is not in force")
    return False                       # the shared check then finds the seed entry's identity_text in the text


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute":
        return statute_html_to_text(raw, slice_)
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return drop_guide_prompts(slice_plan(pdf_to_text(raw), slice_["section_start"], slice_["section_end_before"]))
    return None


_PLAN_MARK = "Indiana Perkins State Plan"         # printed in the running header of every block, and not by another state's plan
_PLAN_MARKS = {"in-perkins-plan-budget": "$32,438,160"}   # the budget page has no header: Indiana's total Perkins V allocation


def _check_plan_slice(src, text, what_is):
    """A sliced Perkins plan entry is the cited cut of Indiana's plan: the text begins at the entry's heading, and
    prints something only Indiana's plan prints. The shared check finds `identity_text` in the text, which for a block
    is its heading (the Plan Guide's own block name) and for the budget is a line item every state's form prints; Word
    bytes (another state's Appendix H) are cut by the shared reader's Word slice first, which refuses a text that does not print
    the heading; the identity check behind it, and the mark below, refuse it too."""
    start = src["slice"]["section_start"]
    first = next((l for l in text.split("\n") if l.strip()), "")
    if not first.startswith(start):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: its text begins {first.strip()[:60]!r}, "
                         f"not at the heading {start!r}")
    mark = _PLAN_MARKS.get(src["id"], _PLAN_MARK)
    if mark not in text:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {mark!r} does not appear in its text")
    return False


def check_identity(src, text, what_is):
    if src["doc_type"] == "statute":
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        return _check_plan_slice(src, text, what_is)
    return False


def notes(src, fmt, text):
    if src["doc_type"] == "statute" and fmt == "html":
        sl = src["slice"]
        out = (f"The source serves the whole of an Indiana Code title as one page; this document is {src['citation']}, the sections from the "
               f"heading of section {sl['section_start']} to the section before {sl['section_end_before']}, as the file prints "
               "them: heading, text, history line and any Note lines. HTML paragraphs unwrapped to one line per source "
               "paragraph, with a blank line before each section heading; markup, the contents list the file prints under "
               "each chapter, spacing paragraphs and non-breaking spaces removed.")
        numbers = [n for n, _ in _section_headings(text)]
        if len(numbers) != len(set(numbers)):
            out += (" The file prints at least one section twice, as two versions with a Note line each (one in force "
                    "until a later date, or amended by two acts of the same session); both are kept as printed.")
        return out
    return None


def extra_notes(src, fmt, text, eff, version):
    sl = src.get("slice")
    if fmt == "pdf" and src["doc_type"] == "perkins_plan" and sl:
        return (f" The plan is one PDF; this document is the lines from the heading {sl['section_start']!r} to the line before "
                f"the heading {sl['section_end_before']!r}. The federal Plan Guide's prompt wording, which the plan prints "
                "as indented numbered and lettered items before each answer, is left out (spec, Perkins plans 2); the "
                "state's answers, its page headers and footers and its tables are as extracted.")
    return ""


_MONTH = "January|February|March|April|May|June|July|August|September|October|November|December"
_HEADER_DATE = re.compile(rf"^\s*(Date:\s+(?:{_MONTH}) \d{{1,2}}, \d{{4}})\s*$", flags=re.M)
_UPDATED = re.compile(rf"^\s*(Updated (?:{_MONTH}) \d{{1,2}}, \d{{4}})\b", flags=re.M)


def source_version(text, doc_type, fmt):
    """A memo prints `Date: <date>` in its header block and a guidance file `Updated <date>` on its pages; each is the
    version the file prints about itself, as printed (not an effective date). Only the first 15 lines are read for the
    header date, so a date in the body is not taken for it."""
    if fmt != "pdf":
        return None
    if m := _HEADER_DATE.search("\n".join(text.splitlines()[:15])):
        return " ".join(m.group(1).split())
    if m := _UPDATED.search(text):
        return m.group(1)
    return None
