"""Washington: the Legislature's RCW and WAC chapter pages (`full=true`), the SBCTC Policy Manual chapter pages,
the DOL WIOA State Plan Portal's Perkins blocks and OSPI's web pages, with the identity checks and printed dates
for each. PDFs are the shared reader's (`ingest_common`), Word files the toolkit's (`corpus_toolkit.docx_to_text`).
Hooks are described in src/states/__init__.py. Page readers here are Washington's own: the pages are read once
into lines by `_Lines`, a small block-level flattener, and each source then picks its region of the page."""
from __future__ import annotations

import datetime
import html as html_mod
import re
from html.parser import HTMLParser

from src.ingest_common import _squash
from src.states import UNHANDLED


# `_decode` and `_clean` repeat oregon.py's `_decode` and `_clean_line`. Two states need them, so they belong in
# ingest_common (src/CLAUDE.md); they stay state-local while the other state branches are open (shared code is not edited).
def _decode(raw: bytes) -> str:
    m = re.search(rb"charset=([\w-]+)", raw[:4096])
    return raw.decode(m.group(1).decode() if m else "utf-8", errors="replace")


def _clean(s: str) -> str:
    return " ".join(html_mod.unescape(s).replace("\xa0", " ").split())


# ---- one flattener for every page ----------------------------------------------------------------

_BLOCKS = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li", "ul", "ol", "table", "thead", "tbody", "br",
           "hr", "section", "article", "header", "footer", "main", "nav", "form", "dl", "dt", "dd", "blockquote",
           "caption", "pre", "fieldset"}
_SKIP = {"script", "style", "head", "title", "svg", "noscript", "template"}
_VOID = {"br", "hr", "img", "input", "meta", "link", "col", "area", "base", "source", "wbr"}


class _Lines(HTMLParser):
    """HTML to lines: one line per block element or <br>; a table row is one line, its cells joined by ' | ' (empty
    cells at either end of a row are layout and dropped); text of script, style, <head> and <title> (a page's own
    or one embedded in a section) is not text. Links keep their text and lose their address."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = []
        self._cur: list[str] = []
        self._skip = 0
        self._row: list[str] | None = None
        self._cell: list[str] | None = None

    def _flush(self):
        line = _clean("".join(self._cur))
        self._cur = []
        if line:
            self.lines.append(line)

    def handle_starttag(self, tag, attrs):
        if tag in _SKIP:
            if tag not in _VOID:
                self._skip += 1
            return
        if self._skip:
            return
        if tag == "tr":
            self._flush()
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []
        elif tag in _BLOCKS and self._cell is None:
            self._flush()

    def handle_endtag(self, tag):
        if tag in _SKIP:
            self._skip = max(0, self._skip - 1)
            return
        if self._skip:
            return
        if tag in ("td", "th") and self._row is not None and self._cell is not None:
            self._row.append(_clean("".join(self._cell)))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            cells = self._row
            while cells and not cells[-1]:
                cells.pop()
            while cells and not cells[0]:
                cells.pop(0)
            if cells:
                self.lines.append(" | ".join(cells))
            self._row = None
        elif tag in _BLOCKS and self._cell is None:
            self._flush()

    def handle_data(self, data):
        if self._skip:
            return
        (self._cell if self._cell is not None else self._cur).append(data)

    def close(self):
        super().close()
        self._flush()


def _lines(fragment: str) -> list[str]:
    p = _Lines()
    p.feed(fragment)
    p.close()
    return p.lines


def _inline(fragment: str) -> str:
    return " ".join(_lines(fragment))


# ---- the Legislature's RCW and WAC chapter pages -------------------------------------------------

CHAPTER_END = "Legislative questions or comments"       # what the page prints after the last section of a chapter

_REGION_START = "ContentPlaceHolder1_dlSectionContent"
_ANCHOR = re.compile(r"<a name='([^']+)' ></a>")
_H3 = re.compile(r"<h3[^>]*>(.*?)</h3>", flags=re.S | re.I)
_LAST_UPDATE = re.compile(r"Last update:\s*(\d{1,2}/\d{1,2}/\d{2,4})")


def _sections(page: str) -> list[dict]:
    """The page's section region as [{number, caption, group, body}]: `group` is the lines a rule chapter prints
    between sections (a part heading such as `ENROLLMENT`) that precede this section, `body` the lines after the
    caption (paragraphs, the history note in brackets and any NOTES). The contents list at the top of the page
    repeats the numbers and captions and is not read."""
    start = page.find(_REGION_START)
    if start < 0:
        raise ValueError("chapter page has no section region: the page layout changed")
    ends = [i for i in (page.find("block-dark-green", start), page.find("<footer", start)) if i >= 0]
    region = page[start:min(ends) if ends else len(page)]
    marks = list(_ANCHOR.finditer(region))
    out = []
    for n, m in enumerate(marks):
        chunk = region[m.end():marks[n + 1].start() if n + 1 < len(marks) else len(region)]
        heads = list(_H3.finditer(chunk))
        if len(heads) < 2:
            raise ValueError(f"section {m.group(1)} has no number and caption headings: the page layout changed")
        out.append({"number": m.group(1), "caption": _inline(heads[1].group(1)),
                    "group": _lines(chunk[:heads[0].start()]), "body": _lines(chunk[heads[1].end():])})
    return out


def _section_lines(sec: dict, with_group: bool) -> list[str]:
    return (sec["group"] if with_group else []) + [f"{sec['number']} {sec['caption']}".rstrip()] + sec["body"]


def legislature_html_to_text(raw: bytes, slice_: dict | None = None) -> str:
    """A whole chapter (`Chapter N RCW — CAPTION`, then `Last update: ...` where the page prints it, then every
    section), or the sections of a slice: from the heading of `section_start` to the section before `section_end_before`
    (a printed section number, or the text the page prints after the chapter for the last section)."""
    page = _decode(raw)
    secs = _sections(page)
    if slice_:
        start, end = slice_["section_start"], slice_["section_end_before"]
        first = [i for i, s in enumerate(secs) if s["number"] == start]
        if len(first) != 1:
            raise ValueError(f"section {start} is printed {len(first)} times in the chapter page "
                             f"(the layout changed, the section was renumbered, or the slice is wrong)")
        if end == CHAPTER_END:
            stop = len(secs)
        else:
            stop = next((i for i, s in enumerate(secs) if s["number"] == end and i > first[0]), None)
            if stop is None:
                raise ValueError(f"heading {end} does not follow section {start} in the chapter page: "
                                 f"the slice would be a guess")
        chosen = secs[first[0]:stop]
        blocks = [_section_lines(s, with_group=n > 0) for n, s in enumerate(chosen)]
        return "\n\n".join("\n".join(b) for b in blocks) + "\n"
    head_end = page.find(_REGION_START)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, flags=re.S | re.I)
    h2 = re.search(r"<h2[^>]*>(.*?)</h2>", page[h1.end():head_end], flags=re.S | re.I) if h1 else None
    if not h1 or not h2:
        raise ValueError("chapter page has no chapter heading: the page layout changed")
    lines = [f"{_inline(h1.group(1))} — {_inline(h2.group(1))}"]
    if m := _LAST_UPDATE.search(_inline(page[h1.end():head_end])):
        lines.append(f"Last update: {m.group(1)}")
    body = "\n\n".join("\n".join(_section_lines(s, True)) for s in secs)
    return "\n".join(lines) + "\n\n" + body + "\n"


# ---- the SBCTC Policy Manual: one page per chapter, one accordion item per policy -------------------

_ACCORDION = '<div class="accordion my-4"'


def sbctc_policy_to_text(raw: bytes, slice_: dict) -> str:
    """The text of the chapter page's policy accordion (the headings, paragraphs, lists and the policy history
    tables), cut from the line of the `section_start` heading to the line before the `section_end_before` heading.
    The page's navigation, search form and print button sit outside the accordion and are not read. Each marker
    is a whole line (`4.40 Professional-Technical Programs`) that must be printed exactly once."""
    page = _decode(raw)
    start = page.find(_ACCORDION)
    if start < 0:
        raise ValueError("policy page has no accordion of policies: the page layout changed")
    end = page.find("</main>", start)
    lines = _lines(page[start:end if end >= 0 else len(page)])
    first = [i for i, l in enumerate(lines) if l == slice_["section_start"]]
    if len(first) != 1:
        raise ValueError(f"heading {slice_['section_start']!r} is printed {len(first)} times in the policy page "
                         f"(the layout changed, the policy was renumbered, or the slice is wrong)")
    stop = next((i for i, l in enumerate(lines) if l == slice_["section_end_before"] and i > first[0]), None)
    if stop is None:
        raise ValueError(f"heading {slice_['section_end_before']!r} does not follow {slice_['section_start']!r} in the "
                         f"policy page: the slice would be a guess")
    return "\n".join(lines[first[0]:stop]) + "\n"


# ---- the DOL WIOA State Plan Portal: one node per Perkins block ----------------------------------------

_PORTAL_SUFFIX = re.compile(r"\s*\|\s*WIOA State Plan Portal\s*$")


def _element(page: str, open_pattern: str) -> str | None:
    """The inner HTML of the first <div> whose opening tag matches `open_pattern` (balanced against nested divs)."""
    m = re.search(open_pattern, page)
    if not m:
        return None
    depth = 1
    for tag in re.finditer(r"<div\b|</div\s*>", page[m.end():]):
        depth += 1 if tag.group(0).startswith("<div") else -1
        if depth == 0:
            return page[m.end():m.end() + tag.start()]
    return None


_ENUMERATOR = re.compile(r"^(?:(?:\(\s*[A-Za-z0-9]{1,3}\.?\s*\)|\b[A-Za-z0-9]{1,3}\.)\s*)+")
_SHINGLE = 5                        # words
_SENTENCES = re.compile(r"(?<=[.?!])\s+")
_OWN_HEADING = re.compile(r"^(?:\d\.\s+)?[A-Z]\S*(?:\s+\S+){0,9}$")   # "Implementing Career and Technical Education Programs": the state's outline


# Prompts of the Plan Guide that Washington pasted into an answer although that block's own prompt no longer prints them:
# the Guide's item (d)(12), the `e.` item of block II.B's prompt on the same plan (wa-perkins-plan-ii-b), repeated in II.D.
_OTHER_BLOCK_PROMPTS = (
    "Describe how the eligible agency will involve parents, academic and career and technical education teachers, "
    "administrators, faculty, career guidance and academic counselors, local business (including small businesses), "
    "labor organizations, and representatives of Indian Tribes and Tribal organizations, as appropriate, in the "
    "planning, development, implementation, and evaluation of its career and technical education programs.",
)


def _words(s: str) -> list[str]:
    return re.findall(r"[0-9a-z]+", s.casefold())


def _shingles(words: list[str]) -> set[tuple[str, ...]]:
    return {tuple(words[i:i + _SHINGLE]) for i in range(len(words) - _SHINGLE + 1)}


def _is_pasted_prompt(line: str, prompt_words: str, prompt_shingles: set) -> bool:
    """True when the state pasted the Plan Guide's prompt (the page's `div.plan-description`) into its answer: the line is
    a stretch of that prompt, or most of its five-word runs are the prompt's (so a reworded item number such as `(c)(i)` or
    `2.Provide` does not hide it). A short outline heading (`Implementing Career and Technical Education Programs`)
    is the state's own structure and stays; so does anything the state wrote that shares few runs with the prompt, and so does a line that has a sentence of its
    own after or before the prompt's (`... in total. Exiter: Not enrolled in the CTC system ...`)."""
    if (_OWN_HEADING.match(line) and not re.search(r"[.;:,]$", line)
            and (line[:1].isdigit() or not _ENUMERATOR.match(line))):
        return False
    flat = "".join(_words(line))
    if len(flat) >= 30 and flat in prompt_words:
        return True
    runs = _shingles(_words(line))
    if len(runs) < 6:
        return False
    if any((own := _shingles(_words(sentence))) and not own & prompt_shingles for sentence in _SENTENCES.split(line)):
        return False                    # a sentence of five words or more with no run of the prompt is the state's own
    share = sum(r in prompt_shingles for r in runs) / len(runs)
    numbered = bool(_ENUMERATOR.match(line)) or (line.startswith("(") and line[1:2].isupper())
    return share >= (0.35 if numbered else 0.65)


def portal_block_to_text(raw: bytes) -> str:
    """A Perkins block node: the page's title, the `Narrative: x.` label, then the state's own answer
    (`div.plan-answer__value`). The portal's federal prompt (its own element, `div.plan-description`), the link to the
    previous year, the navigation and the footer are not the state's text and are not read. Washington also pasted the
    Plan Guide's prompts into its answer; a line of the answer that repeats the page's prompt is left out too (spec,
    Perkins plans 2), and the state's own words, outline headings and tables stay."""
    page = _decode(raw)
    answer = _element(page, r'<div\s+class="plan-answer__value[^"]*"\s*>')
    body = _lines(answer) if answer is not None else []
    if not body or body == ["Narrative not saved yet."]:
        raise ValueError("portal page has no answer (div.plan-answer__value is missing or says the narrative is not saved)")
    prompt = _lines(_element(page, r'<div\s+class="plan-description[^"]*"\s*>') or "") + list(_OTHER_BLOCK_PROMPTS)
    prompt_words, prompt_shingles = "".join(_words(" ".join(prompt))), _shingles(_words(" ".join(prompt)))
    body = [l for l in body if not _is_pasted_prompt(l, prompt_words, prompt_shingles)]
    if not body:
        raise ValueError("portal page has no answer once the Plan Guide's prompts are left out")
    title = re.search(r"<title>(.*?)</title>", page, flags=re.S | re.I)
    label = re.search(r'<h1[^>]*page-title[^>]*>(.*?)</h1>', page, flags=re.S | re.I)
    if not title or not label:
        raise ValueError("portal page has no title or narrative label: the page layout changed")
    head = _inline(title.group(1))
    return "\n".join([_PORTAL_SUFFIX.sub("", head), _inline(label.group(1))] + body) + "\n"


# ---- OSPI's web pages -----------------------------------------------------------------------------------

_NEWSLETTER = "Sign up for our email newsletters"


def ospi_page_to_text(raw: bytes) -> str:
    """From the page heading (`<h1 class="title">`) to the end of `<main>`: the callout, the body and its tables. The
    newsletter sign-up link at the top of some pages is furniture and is not read."""
    page = _decode(raw)
    start = page.find('<h1 class="title">')
    if start < 0:
        raise ValueError("OSPI page has no heading: the page layout changed")
    end = page.find("</main>", start)
    return "\n".join(l for l in _lines(page[start:end if end >= 0 else len(page)]) if l != _NEWSLETTER) + "\n"


# ---- identity: is this the cited chapter or section? ----------------------------------------------

_NUM = r"\d{1,3}[A-Z]?\.\d{1,3}[A-Z]?\.\d{3}[A-Z]?|\d{1,3}[A-Z]?-\d{1,3}[A-Z]?-\d{3,4}[A-Z]?"       # RCW 28A.700.010, WAC 392-121-138
_CHAPTER_CITE = re.compile(r"(RCW|WAC) chapter (\d{1,3}[A-Z]?\.\d{1,3}[A-Z]?|\d{1,3}[A-Z]?-\d{1,3}[A-Z]?)")
_SECTION_CITE = re.compile(rf"(RCW|WAC) ({_NUM})(?: to ({_NUM}))?")
_HEADING = re.compile(rf"^({_NUM}) ?(.*)$")
_NOT_IN_FORCE = re.compile(r"^(?:Repealed|Decodified|Recodified|Expired|Reenacted)\b", flags=re.I)


def _headings(lines: list[str]) -> list[tuple[int, str, str]]:
    """(line index, number, caption) of each section heading of a slice: a line that opens on a section number,
    after a blank line, the start, or a part heading in capitals."""
    out = []
    for i, line in enumerate(lines):
        m = _HEADING.match(line)
        if m and (i == 0 or not lines[i - 1].strip() or lines[i - 1].isupper()):
            out.append((i, m.group(1), m.group(2)))
    return out


def _check_leg_chapter(src, text, what_is, chapter):
    first = text.splitlines()[0] if text.strip() else ""
    if (not re.match(rf"Chapter {re.escape(chapter.group(2))} {chapter.group(1)} — ", first)
            or _squash(first) != _squash(src["title"])):
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: its first line is {first[:70]!r}")
    return True


def _check_leg_slice(src, text, what_is, cite):
    lines = text.splitlines()
    first, last = cite.group(2), cite.group(3) or cite.group(2)
    heads = _headings(lines)
    sl = src.get("slice") or {}
    if (not lines or sl.get("section_start") != first or not heads or heads[0][:2] != (0, first)
            or heads[-1][1] != last):
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: the slice opens on "
                         f"{lines[0].split(' ')[0] if lines else None!r} and its last section is "
                         f"{heads[-1][1] if heads else None!r}")
    caption = heads[0][2]
    if _NOT_IN_FORCE.match(caption):
        raise ValueError(f"{src['id']}: {src['citation']} is printed as repealed or decodified ({caption!r}): not in force")
    if caption and _squash(caption) not in _squash(src["title"]):
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: its caption {caption!r} "
                         f"is not in the seed title")
    return True


_POLICY_CITE = re.compile(r"SBCTC Policy Manual (\d\.\d\d(?:\.\d\d)?)(?: to (\d\.\d\d(?:\.\d\d)?))?")
_POLICY_TITLE = re.compile(r"(\d\.\d\d(?:\.\d\d)?) ([^;()]+)")
_PLAN_TITLE = re.compile(r"(Washington PYs [\d-]+ \([^)]*\)): (.+), ([a-z])\. (.+)")


def _check_policy(src, text, what_is, cite):
    """The slice opens on the first cited policy's heading, a heading for each policy the seed title names is a line of
    it, and the last cited number is a heading of it."""
    lines = text.splitlines()
    first, last = cite.group(1), cite.group(2) or cite.group(1)
    named = [f"{n} {c.strip()}" for n, c in _POLICY_TITLE.findall(src["title"].partition(": ")[2])]
    if (not lines or not lines[0].startswith(first + " ") or not named
            or not any(l.startswith(last + " ") for l in lines)
            or [h for h in named if _squash(h) not in {_squash(l) for l in lines}]):
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: it opens on "
                         f"{lines[0][:60] if lines else None!r} and a heading the seed title names is missing")
    return True


def _check_plan_block(src, text, what_is):
    """The node's title line is `<plan> - <section> - <block> - <uuid>` and its label is `Narrative: <letter>.`: the
    seed title names plan, section, letter and block, and all four must be printed."""
    m = _PLAN_TITLE.fullmatch(src["title"])
    lines = text.splitlines()
    if not m or len(lines) < 2:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the seed title is not "
                         f"'<plan>: <section>, <letter>. <block>'")
    plan, section, letter, block = m.groups()
    head = _squash(lines[0])
    if not (head.startswith(_squash(f"{plan} - {section} - {block} - ")) and _squash(lines[1]) == _squash(f"Narrative: {letter}.")):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the page prints {lines[0][:100]!r} "
                         f"and {lines[1][:20]!r}, the seed title names {plan!r}, {section!r}, {letter!r}. {block!r}")
    return True


def check_identity(src, text, what_is):
    cite = src["citation"]
    if src["doc_type"] == "policy" and (m := _POLICY_CITE.fullmatch(cite)):
        return _check_policy(src, text, what_is, m)
    if src["doc_type"] == "perkins_plan" and cite.startswith("Washington WIOA Combined State Plan"):
        return _check_plan_block(src, text, what_is)
    if src["doc_type"] in ("statute", "rule"):
        if m := _CHAPTER_CITE.fullmatch(cite):
            return _check_leg_chapter(src, text, what_is, m)
        if m := _SECTION_CITE.fullmatch(cite):
            return _check_leg_slice(src, text, what_is, m)
    return False                                  # any other citation: the shared title check


# ---- printed dates ---------------------------------------------------------------------------------

_WSR_ENTRY = re.compile(r"WSR \d{2}-\d{2}-\d{3}")
_EFFECTIVE = re.compile(r"\beffective (\d{1,2})/(\d{1,2})/(\d{2}|\d{4})\b")


def _rule_effective_date(text):
    """A single rule's history note lists its filings newest first (`WSR 20-03-162, § 180-18-010, filed 1/21/20,
    effective 2/21/20.`); the newest entry's `effective` date is the day its current text took effect. An entry that
    prints none gives none (an older entry's date would be the wrong text's). A chapter or a range has no one date."""
    lines = text.splitlines()
    if len([l for l in lines if _HEADING.match(l) and re.match(_NUM, l)]) != 1:
        return None
    history = next((l for l in reversed(lines) if l.startswith("[")), "")
    entries = list(_WSR_ENTRY.finditer(history))
    if not entries:
        return None
    entry = history[entries[0].start():entries[1].start() if len(entries) > 1 else len(history)]
    m = _EFFECTIVE.search(entry)
    if not m:
        return None
    month, day, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
    year = y if y > 99 else (2000 + y if y < 70 else 1900 + y)
    try:
        return datetime.date(year, month, day).isoformat()
    except ValueError:
        return None


def effective_date(text, doc_type):
    if doc_type in ("policy", "perkins_plan"):
        return None                                # a policy history prints revision dates, a plan block none
    if doc_type == "rule":
        return _rule_effective_date(text)          # never the label reader: rule text says "effective date" in prose
    return UNHANDLED


_MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
_PAR_HEADER = re.compile(rf"Effective ({_MONTH} \d{{4}})\s+Last revision ({_MONTH} \d{{4}})")


def source_version(text, doc_type, fmt):
    """A rule chapter page prints `Last update: 1/22/10` in its header, the SBCTC PAR Guidelines print `Effective
    February 2012 / Last revision September 2026` on every page; each is kept as the source prints it (no day is
    printed, so none is an effective date)."""
    if doc_type == "procedure":
        if m := _PAR_HEADER.search(text):
            return f"Effective {m.group(1)} / Last revision {m.group(2)}"
        return None
    lines = text.splitlines()
    if doc_type == "rule" and len(lines) > 1 and lines[1].startswith("Last update: "):
        return lines[1]
    if doc_type == "perkins_plan" and lines and (m := re.match(r"Washington (PYs \d{4}-\d{4}(?: \([^)]*\))?)", lines[0])):
        return m.group(1)                          # the portal prints the plan's program years and its kind
    return None


# ---- hooks (see src/states/__init__.py) ----------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt != "html":
        return None
    if host == "app.leg.wa.gov" and doc_type in ("statute", "rule"):
        return legislature_html_to_text(raw, slice_)
    if host == "www.sbctc.edu" and doc_type == "policy" and slice_:
        return sbctc_policy_to_text(raw, slice_)
    if host == "wioaplans.dol.gov" and doc_type == "perkins_plan":
        return portal_block_to_text(raw)
    if host == "ospi.k12.wa.us" and doc_type == "procedure":
        return ospi_page_to_text(raw)
    return None


_LEG_READING = ("HTML paragraphs unwrapped to one line per source paragraph, a table row to one line with its cells joined by ' | '; "
                "markup, spacing, the page's navigation, scripts and footer, and the contents list at the top of the page "
                "(which repeats each section's number and caption, and for a rule chapter lists the sections formerly codified there: "
                "repealed or recodified, not in force) removed. Each section is its number and caption, its text, "
                "its history note in brackets and any notes the page prints under it, with a blank line between sections.")


def notes(src, fmt, text):
    sl = src.get("slice")
    if src["doc_type"] in ("statute", "rule"):
        if sl and sl["section_end_before"] == CHAPTER_END:
            cut = (f"The source serves the whole chapter as one page; this document is the provision {src['citation']}, from the "
                   f"heading of section {sl['section_start']} to the last section of the chapter. ")
        elif sl:
            cut = (f"The source serves the whole chapter as one page; this document is the provision {src['citation']}, from the "
                   f"heading of section {sl['section_start']} to the line before the heading of section {sl['section_end_before']}. ")
        else:
            cut = (f"The source serves the whole chapter as one page, so this document is the whole chapter, "
                   f"{src['citation']}. ")
        extra = (" The first lines are the chapter heading and, for a rule chapter, the page's `Last update:` line (kept as the "
                 "source version)." if not sl else "")
        if src["doc_type"] == "rule" and sl:
            extra = (" A single rule's effective date is the `effective` date of the newest filing in its history note; a range "
                     "of rules has none.")
        if sl:
            extra += (" A part heading in capitals that a rule chapter prints between sections (such as `ENROLLMENT`) is kept "
                      "above the section it precedes; the one printed before the first section of this document is not part of it."
                      if src["doc_type"] == "rule" else "")
        return cut + _LEG_READING + extra
    if src["doc_type"] == "policy":
        return (f"The source serves each chapter of the Policy Manual as one page; this document is the policy text from the "
                f"line '{sl['section_start']}' to the line before '{sl['section_end_before']}', as the page's policy accordion "
                "prints it: headings, paragraphs, lists and the policy history table that follows the policies. One line per "
                "block element or list item, a table row on one line with its cells joined by ' | '; links keep their text and "
                "lose their address; the page's navigation, search form and print button are not read. The policy history "
                "table is the page's table for the whole section it ends, so a row can concern a neighbouring policy outside the "
                "slice; it prints revision dates, not an effective date, so none is recorded.")
    if src["doc_type"] == "perkins_plan":
        return ("Read from the Department of Labor WIOA State Plan Portal node for this block of the plan: the page title, the "
                "`Narrative:` label, then the state's own answer, the page's `div.plan-answer__value`, one line per paragraph, "
                "list item or table row (cells joined by ' | '). The portal's federal prompt (its own element of the page), "
                "the link to the previous year's narrative, the navigation and the footer are not read; the Plan Guide's prompts that the state "
                "pasted into its own answer are left out too, recognised by their wording against the page's prompt (the state's "
                "outline headings stay). List numbers and bullets that the browser draws "
                "are not in the source and are not written; links keep their text and lose their address.")
    if src["doc_type"] == "procedure":
        return ("Text of the page's main region from its heading: the callout, the body and its tables, one line per block "
                "element or list item, a table row on one line with its cells joined by ' | '. Links keep their text and lose "
                "their address; the newsletter sign-up link, the site navigation and the footer are not read.")
    return None
