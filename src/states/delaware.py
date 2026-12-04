"""Delaware: the Perkins V blocks of the WIOA combined plan on the DOL WIOA State Plan Portal, the Delaware Code
chapter pages, and the identity checks and notes for every Delaware source. PDFs are the shared reader's
(`ingest_common`), Word files the toolkit's. Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import html as html_mod
import re
from html.parser import HTMLParser

from src.ingest_common import _squash


def _decode(raw: bytes) -> str:
    m = re.search(rb"charset=([\w-]+)", raw[:4096])
    return raw.decode(m.group(1).decode() if m else "utf-8", errors="replace")


def _clean_line(s: str) -> str:
    return " ".join(html_mod.unescape(s).replace("\xa0", " ").replace("​", "").split())


# ---- the DOL WIOA State Plan Portal: one Perkins V block of the combined plan ------------------------------------

class _Blocks(HTMLParser):
    """The portal's answer markup as lines: one line per paragraph or list item; an `ol` item is numbered and a
    `ul` item bulleted, as the browser shows them."""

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
            start = (dict(attrs).get("start") or "").strip()
            # an `ol start="n"` numbers its first item n (the portal writes each item as its own list)
            self.lists.append([tag, int(start) - 1 if tag == "ol" and start.isdigit() else 0])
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


def portal_html_to_text(raw: bytes) -> str:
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
    parser = _Blocks()
    parser.feed(page[page.index(">", at) + 1:end])
    head = [title] + ([_clean_line(mod.group(1))] if mod else []) + [_clean_line(re.sub(r"<[^>]+>", "", heading.group(1)))]
    return "\n".join(head + parser.text_lines()) + "\n"


# ---- the Delaware Code: delcode.delaware.gov chapter and subchapter pages ----------------------------------------

class _Code(HTMLParser):
    """The `CodeBody` region: one line per section heading (`div.SectionHead`), per paragraph (`p`) and per history
    note (the text and links the page prints after a section's last paragraph). Inline tags (`a`, `span`) add no break."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = [""]

    def _break(self):
        if self.lines[-1].strip():
            self.lines.append("")

    def handle_starttag(self, tag, attrs):
        if tag in ("p", "br") or (tag == "div" and "SectionHead" in (dict(attrs).get("class") or "")):
            self._break()

    def handle_endtag(self, tag):
        if tag in ("p", "div"):
            self._break()

    def handle_data(self, data):
        self.lines[-1] += data

    def text_lines(self) -> list[str]:
        return [l for l in (_clean_line(x) for x in self.lines) if l]


def code_html_to_text(raw: bytes) -> str:
    """A chapter (or subchapter) page of the Delaware Code Online: the chapter heading (`h3`, and the subchapter
    heading `h4` after it when the page has one), then the `CodeBody` region up to the page footer. The site's
    menus, search box, scripts and footer are not text of the law."""
    page = _decode(raw)
    head = page.find('id="TitleHead"')
    body = page.find('id="CodeBody"')
    end = page.find("<footer", body)
    if head < 0 or body < 0 or end < 0 or 'class="Section"' not in page[body:end]:
        raise ValueError("no Delaware Code section text (TitleHead, CodeBody and a Section) in the page: "
                         "the layout changed or this is not a chapter page")
    m = re.search(r"<h3>(.*?)</h3>\s*<h4>(.*?)</h4>", page[head:body], flags=re.S)
    heading = [_clean_line(re.sub(r"<[^>]+>", "", h)) for h in m.groups()] if m else []
    parser = _Code()
    parser.feed(page[page.index(">", body) + 1:end])
    return "\n".join([h for h in heading if h] + parser.text_lines()) + "\n"


END_OF_PAGE = "<end of the page>"      # `section_end_before` of a slice whose last line is the page's last


def slice_text(text: str, sl: dict) -> str:
    """The lines of the page's text from the one line that opens `section_start` to the line before the first line after
    it that opens `section_end_before` (or to the last line for END_OF_PAGE), as the page prints them. The start must
    open exactly one line: a phrase printed twice would make the slice a guess."""
    lines = text.splitlines()
    first = [i for i, l in enumerate(lines) if _norm(l).startswith(_norm(sl["section_start"]))]
    if len(first) != 1:
        raise ValueError(f"{sl['section_start']!r} is printed {len(first)} times at the start of a line "
                         f"(the layout changed or the slice is wrong)")
    stop = len(lines) if sl["section_end_before"] == END_OF_PAGE else next(
        (i for i in range(first[0] + 1, len(lines)) if _norm(lines[i]).startswith(_norm(sl["section_end_before"]))), None)
    if stop is None:
        raise ValueError(f"{sl['section_end_before']!r} does not follow {sl['section_start']!r}: the slice would be a guess")
    return "\n".join(lines[first[0]:stop]) + "\n"


def _norm(s: str) -> str:
    """`_squash`, with a double hyphen (how a seed title may write a dash) read as one."""
    return _squash(s).replace("--", "-")


def _refuse(src, what_is, why):
    raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: {why}")


_PORTAL_CITE = re.compile(r"(.+?), Perkins V State Plan, block ([a-d])\. (.+)")


def _check_portal(src, text, what_is):
    """The first line is `<plan year> - <identity_text>` and the heading line is `<letter>. <block name>`, both
    from the seed citation (`<plan year>, Perkins V State Plan, block <letter>. <block name>`)."""
    m = _PORTAL_CITE.fullmatch(src["citation"])
    lines = text.splitlines()
    if (not m or not src.get("identity_text") or len(lines) < 3
            or _norm(lines[0]) != _norm(f"{m.group(1)} - {src['identity_text']}")
            or _norm(lines[2]) != _norm(f"{m.group(2)}. {m.group(3)}")):
        _refuse(src, what_is, f"its title is {lines[0][:90] if lines else ''!r} and its heading "
                              f"{lines[2][:60] if len(lines) > 2 else ''!r}")
    return True


_CODE_CITE = re.compile(r"(\d+) Del\. C\. (?:ch\. (\d+[A-Z]?)|§§? (\d+[A-Z]?)(?:[(\-].*)?)")


def _check_statute(src, text, what_is, m):
    """A chapter page's first line is its `CHAPTER n. <name>` heading, which the seed title copies. A section slice
    opens at its own `§ n.` heading, the number the citation gives; a paragraph slice opens at the paragraph the
    seed's `section_start` names and must print the seed's `identity_text`."""
    lines = text.splitlines()
    chapter, section = m.group(2), m.group(3)
    sl = src.get("slice")
    if chapter:
        if (not src["title"].startswith(f"Chapter {chapter}. ") or not lines
                or _norm(lines[0]) != _norm(src["title"])):
            _refuse(src, what_is, f"its heading is {lines[0][:70] if lines else ''!r}")
        return True
    if not sl:
        _refuse(src, what_is, "a section of a chapter page is cut with a slice")
    start = sl["section_start"]
    if not lines or not _norm(lines[0]).startswith(_norm(start)):
        _refuse(src, what_is, f"it opens {lines[0][:70] if lines else ''!r}, not the slice's start {start[:50]!r}")
    if start.startswith("§ "):
        if not _norm(start).startswith(_norm(f"§ {section}.")):
            _refuse(src, what_is, f"its slice opens {start[:50]!r}")
        if src["title"].startswith(f"§ {section}.") and not _norm(lines[0]).startswith(_norm(src["title"])):
            _refuse(src, what_is, f"it opens {lines[0][:70]!r}")
        return True
    if not src.get("identity_text") or _norm(src["identity_text"]) not in _norm(text):
        _refuse(src, what_is, f"the paragraph does not print {src.get('identity_text')!r}")
    return True


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan" and _PORTAL_CITE.fullmatch(src["citation"]):
        return _check_portal(src, text, what_is)
    if src["doc_type"] == "statute" and (m := _CODE_CITE.fullmatch(src["citation"])):
        return _check_statute(src, text, what_is, m)
    return False


def notes(src, fmt, text):
    if src["doc_type"] == "statute":
        return ("Text taken from the Delaware Code Online page for the chapter (or subchapter) named in the source url: the "
                "chapter heading (for a whole chapter), then one line per section heading, paragraph and history note "
                "(the citations of the acts that enacted and amended the section, as the page prints them, link text only), "
                "with markup and runs of white space collapsed to one space. The site's menus, search box, scripts and "
                "footer are not read. The page prints no effective date.")
    if src["doc_type"] == "perkins_plan":
        return ("Text taken from the plan-portal page's answer (the state's narrative) for this block of the Perkins V "
                "section of the combined plan on the DOL WIOA State Plan Portal: the page title (plan, section and block), "
                "the plan-modification label, the block heading and the state's answer, one line per paragraph or list "
                "item (a numbered item carries its number, a bulleted item a bullet) and one line per table row with the "
                "cells joined by ' | '. The federal Plan Guide prompt that the portal prints above the answer, the plan "
                "navigation, the link to the earlier plan year's narrative and the page footer are left out (docs/spec.md, "
                "Perkins plans 2). Words the state links (\"found here\") keep their text only: the link targets are not "
                "part of the portal's text and are not read.")
    return None


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "perkins_plan" and host == "wioaplans.dol.gov":
        return portal_html_to_text(raw)
    if fmt == "html" and doc_type == "statute" and host == "delcode.delaware.gov":
        text = code_html_to_text(raw)
        return slice_text(text, slice_) if slice_ else text
    return None


def extra_notes(src, fmt, text, eff, version):
    sl = src.get("slice")
    if src["doc_type"] == "statute" and sl:
        mark = lambda m: " ".join(m.split())
        stop = ("the last line of the page" if sl["section_end_before"] == END_OF_PAGE
                else f"the line before the first printed '{mark(sl['section_end_before'])}'")
        return (f" The state's page holds more than this instrument; this document is the lines from the first printed "
                f"'{mark(sl['section_start'])}' to {stop}.")
    return ""
