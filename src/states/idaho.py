"""Idaho: the Legislature's Idaho Code section pages, and the identity checks and printed dates for every
Idaho source. PDFs are the shared reader's (`ingest_common`), Word files the toolkit's; the pages and the slices
that need Idaho's own reading are here. Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import html as html_mod
import json
import re
from html.parser import HTMLParser

from src.ingest_common import _EFFECTIVE_LABEL, _MONTHS, _squash, pdf_to_text
from src.states import UNHANDLED


def _decode(raw: bytes) -> str:
    m = re.search(rb"charset=([\w-]+)", raw[:4096])
    return raw.decode(m.group(1).decode() if m else "utf-8", errors="replace")


def _clean_line(s: str) -> str:
    return " ".join(html_mod.unescape(s).replace("\xa0", " ").split())


def _norm(s: str) -> str:
    """`_squash`, with a double hyphen (how the seed titles write a dash) read as one."""
    return _squash(s).replace("--", "-")


# ---- Idaho Code: the Legislature's section pages ---------------------------------------------

_PAGE_FURNITURE = re.compile(r"<(?:script|footer|form|nav|header|style)\b", re.I)


def idc_html_to_text(raw: bytes) -> str:
    """A section page of legislature.idaho.gov: the statute is the `pgbrk` region (Title and Chapter headings,
    the section, its History line), one <div> per source paragraph. The site's navigation, the legislator
    finder, scripts and footer around it are not text of the law."""
    page = _decode(raw)
    start = page.find('class="pgbrk"')
    end = page.find("</body>", start)
    if start < 0 or end < 0:
        raise ValueError("no statute region (class pgbrk) in the page: the layout changed or this is not a section page")
    region = page[page.index(">", start) + 1:end]
    if _PAGE_FURNITURE.search(region):
        raise ValueError("page furniture (a script, footer, form or navigation element) inside the statute region: the region "
                         "did not stop at the `</body>` the page embeds after the statute, or the layout changed")
    lines = []
    for div in re.findall(r"<div[^>]*>(.*?)</div>", region, flags=re.S | re.I):
        line = _clean_line(re.sub(r"<[^>]+>", "", div))
        if line:
            lines.append(line)
    return "\n".join(lines) + "\n"


# ---- the DOL WIOA State Plan Portal: one Perkins V block of the combined plan ------------------------------------------------

class _Blocks(HTMLParser):
    """The portal's answer markup (`p`, `ul`, `ol`, `li`, `br`, inline `u`/`strong`/`em`/`a`) as lines: one line per
    paragraph or list item; an `ol` item is numbered and a `ul` item bulleted, as the browser shows them."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = [""]
        self.lists: list[list] = []
        self.marker = ""

    def _break(self):
        if self.lines[-1] != "":
            self.lines.append("")

    def handle_starttag(self, tag, attrs):
        if tag in ("ul", "ol"):
            self._break()
            self.lists.append([tag, 0])
        elif tag == "li":
            self._break()
            kind = self.lists[-1] if self.lists else ["ul", 0]
            kind[1] += 1
            self.marker = f"{kind[1]}. " if kind[0] == "ol" else "\u2022 "
            self.lines[-1] = self.marker
        elif tag in ("p", "div", "br", "tr", "table"):
            self._break()

    def handle_endtag(self, tag):
        if tag in ("ul", "ol") and self.lists:
            self.lists.pop()
        if tag == "li" and self.lines[-1].replace("\xa0", " ").strip() == self.marker.strip():      # an empty list item: its marker is ours, not the source's
            self.lines[-1] = ""
        if tag in ("p", "li", "div", "tr", "ul", "ol", "table"):
            self._break()

    def handle_data(self, data):
        self.lines[-1] += data

    def text_lines(self) -> list[str]:
        return [l for l in (_clean_line(x) for x in self.lines) if l]


# ---- the Assignment Credential Manual: knitted HTML whose tables are data widgets --------------------------------------------

class _Manual(_Blocks):
    """The manual's page as lines: headings and paragraphs as `_Blocks` reads them, and in place of each
    `datatables` widget <div> the table its JSON holds (a header row of the column names, then one row per record,
    cells joined by ' | ' as the toolkit's Word reader joins a table row). Scripts and styles are not text."""

    def __init__(self, widgets: dict[str, list[str]]):
        super().__init__()
        self.widgets = widgets
        self.skip = 0
        self.used: set[str] = set()

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
            return
        a = dict(attrs)
        if tag == "div" and (a.get("id") or "").startswith("htmlwidget-") and "datatables" in (a.get("class") or ""):
            if a["id"] not in self.widgets:
                raise ValueError(f"no data for the table widget {a['id']} (its JSON <script> is missing)")
            self._break()
            self.lines.extend(self.widgets[a["id"]])
            self.lines.append("")
            self.used.add(a["id"])
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._break()
            return
        super().handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._break()
            return
        super().handle_endtag(tag)

    def handle_data(self, data):
        if not self.skip:
            super().handle_data(data)


def _cell_text(value) -> str:
    """A widget cell: a string, an empty (null) cell, or a small HTML table (the endorsements of an assignment,
    one `code | name` row each), which is written as its rows joined by '; '."""
    if value is None:
        return ""
    value = str(value)
    if "<table" in value:
        rows = [" ".join(_clean_line(re.sub(r"<[^>]+>", "", td)) for td in re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S))
                for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", value, flags=re.S)]
        return "; ".join(r for r in rows if r)
    return _clean_line(re.sub(r"<[^>]+>", "", value))


def _widget_rows(blob: str) -> list[str]:
    x = json.loads(blob)["x"]
    columns = [_clean_line(re.sub(r"<[^>]+>", "", th)) for th in re.findall(r"<th[^>]*>(.*?)</th>", x["container"], flags=re.S)]
    data = x["data"]
    if not columns or len(columns) != len(data) or len({len(c) for c in data}) > 1:
        raise ValueError(f"a table widget has {len(columns)} column names and {len(data)} data columns: the layout changed")
    return [" | ".join(columns)] + [" | ".join(_cell_text(v) for v in row) for row in zip(*data)]


def manual_html_to_text(raw: bytes) -> str:
    """The Assignment Credential Manual (a knitted R Markdown page): its body with every table widget replaced by
    the table its JSON holds. The scripts that draw the widgets, the logo image and the page's styles are not text."""
    page = _decode(raw)
    start = page.find("<body")
    if start < 0:
        raise ValueError("no <body> in the page")
    if not (re.search(r'<meta name="generator" content="pandoc', page)
            and re.search(r'<div\b(?=[^>]*\bid="htmlwidget-)(?=[^>]*\bclass="[^"]*\bdatatables\b)', page)):
        raise ValueError("not the knitted Assignment Credential Manual: the page lacks the pandoc generator meta or a "
                         "datatables widget, and any other page would be read whole, navigation and all")
    widgets = {m.group(1): _widget_rows(m.group(2)) for m in re.finditer(
        r'<script type="application/json" data-for="(htmlwidget-[0-9a-f]+)">(.*?)</script>', page, flags=re.S)}
    parser = _Manual(widgets)
    parser.feed(page[start:])
    unused = set(widgets) - parser.used
    if unused:
        raise ValueError(f"table data with no widget in the page: {', '.join(sorted(unused))}")
    return "\n".join(parser.text_lines()) + "\n"


_PORTAL_TITLE_TAIL = re.compile(r" - [0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12} \| WIOA State Plan Portal$")


def portal_html_to_text(raw: bytes) -> str:
    """One Perkins block of a combined plan on wioaplans.dol.gov: the page title (the plan year, the section and the
    block, without the node's UUID and the site name), the plan-modification label, the block's heading, and the
    state's answer (`plan-answer__value`). The federal prompt (`plan-description`), the plan navigation, the link to
    the earlier year's narrative and the rest of the portal's page are not the state's text."""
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


_SECTION_CITE = re.compile(r"Idaho Code section (\d{1,2}-\d{3,4}[A-Z]?)")
_CHAPTER_CITE = re.compile(r"Idaho Code, Title (\d{1,2}), Chapter (\d{1,2})")


def _check_section(src, text, what_is, number):
    """The page prints `<number>. <TITLE>.` at the head of the section's first paragraph, and the seed title is
    `<number>: <title>` (the page prints the title in capitals)."""
    want_title = src["title"].partition(": ")[2]
    heading = next((l for l in text.splitlines() if l.startswith(f"{number}. ")), None)
    if (not want_title or src["title"].partition(": ")[0] != number or heading is None
            or not _norm(heading).startswith(_norm(f"{number}. {want_title}."))):
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: its number and title "
                         f"({want_title!r}) are not printed together as a section heading")
    return True


def _check_chapter(src, text, what_is, title_no, chapter):
    """A chapter PDF opens `TITLE n`, the title's name, `CHAPTER m` and the chapter's name; the seed title is
    `Chapter m: <name>`."""
    head = _norm(" ".join(text.splitlines()[:6]))
    name = src["title"].partition(": ")[2]
    if (not name or src["title"].partition(": ")[0] != f"Chapter {chapter}"
            or f"title {title_no} " not in head or f"chapter {chapter} {_norm(name)}" not in head):
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: its heading is "
                         f"{' / '.join(text.splitlines()[:5])!r}")
    return True


# ---- PDFs that are part of a larger PDF: IDAPA 08.02.02 section 015.04, Board Policy III.G sections 4 and 8 ---------

# The one rule chapter and section this corpus cuts a subsection from: (chapter, name the chapter prints, section).
_RULE_SLICE = ("08.02.02", "Rules Governing Uniformity", "015")
# The Board policies this corpus cuts sections from, by the SUBSECTION line each prints in its first lines.
_POLICY_SLICE_HEADERS = ("SUBSECTION: G. Postsecondary Program Review and Approval",
                         "SUBSECTION: Q. Admission Standards", "SUBSECTION: Y. Advanced Opportunities")
END_OF_PDF = "<end of the PDF>"       # `section_end_before` of a slice whose section is the last in the PDF
_RULE_SECTION_HEADING = re.compile(r"^\d{3}\.\s+\S")


def slice_text(text: str, doc_type: str, sl: dict) -> str:
    """The lines of the PDF's text from the line that opens `section_start` to the line before the first line that
    opens `section_end_before` (or to the end of the PDF's text for `END_OF_PDF`), as extracted. The start must be printed once (the policy's and the rule's headings
    are each printed once; a phrase quoted in running text does not start a line), the PDF must be the chapter or
    policy this state cuts from, and for a rule the subsection must sit under section 015 of its chapter."""
    lines = text.splitlines()
    head = _norm(" ".join(lines[:6]))
    if doc_type == "rule":
        chapter, name, section = _RULE_SLICE
        if _norm(f"{chapter} \u2013 {name}") not in head:
            raise ValueError(f"the PDF's heading is not IDAPA {chapter} ({name}): the slice would be a guess")
    elif doc_type == "policy":
        if not any(_norm(h) in head for h in _POLICY_SLICE_HEADERS):
            raise ValueError("the PDF is not Board Policy III.G, III.Q or III.Y (its SUBSECTION line is missing): the slice "
                             "would be a guess")
    else:
        raise ValueError(f"no PDF slice for doc_type {doc_type!r}")
    first = [i for i, l in enumerate(lines) if _norm(l).startswith(_norm(sl["section_start"]))]
    if len(first) != 1:
        raise ValueError(f"{sl['section_start']!r} is printed {len(first)} times at the start of a line "
                         f"(the layout changed or the slice is wrong)")
    if doc_type == "rule":
        above = next((l for l in reversed(lines[:first[0]]) if _RULE_SECTION_HEADING.match(l)), "")
        if not above.startswith(f"{section}."):
            raise ValueError(f"{sl['section_start']!r} is not under section {section} of IDAPA {chapter}: "
                             f"the nearest section heading above it is {above[:40]!r}")
    stop = len(lines) if sl["section_end_before"] == END_OF_PDF else next(
        (i for i in range(first[0] + 1, len(lines)) if _norm(lines[i]).startswith(_norm(sl["section_end_before"]))), None)
    if stop is None:
        raise ValueError(f"{sl['section_end_before']!r} does not follow {sl['section_start']!r}: the slice would be a guess")
    return "\n".join(l.rstrip() for l in lines[first[0]:stop]).rstrip("\n") + "\n"


# ---- identity of the PDFs and guides -----------------------------------------------------------------------------

_RULE_CITE = re.compile(r"IDAPA (\d\d\.\d\d\.\d\d)")
_RULE_SLICE_CITE = re.compile(r"IDAPA (\d\d\.\d\d\.\d\d)\.(\d{3})\.(\d\d)")
_POLICY_TITLE = re.compile(r"Governing Policies and Procedures, Section ([IVX]+)\.([A-Z])\. (.+?)"
                           r"(?:: Section (\d+)(?:\(([a-z])\))?, (.+))?")
_EO_CITE = re.compile(r"Executive Order No\. (\d{4}-\d{2})")


def _refuse(src, what_is, why):
    raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: {why}")


def _check_rule(src, text, what_is):
    head = _norm(" ".join(text.splitlines()[:6]))
    if m := _RULE_SLICE_CITE.fullmatch(src["citation"]):
        chapter, section, sub = m.groups()
        name = re.sub(r"\s*\(.*\)$", "", src["title"].partition(" \u2013 ")[2])
        first = text.splitlines()[0] if text.strip() else ""
        sl = src.get("slice") or {}
        if ((chapter, section) != (_RULE_SLICE[0], _RULE_SLICE[2]) or not name
                or not src["title"].startswith(f"{chapter}.{section}.{sub} \u2013 ")
                or not _norm(first).startswith(_norm(f"{sub}. {name}."))
                or not _norm(sl.get("section_start", "")).startswith(f"{sub}. ")):
            _refuse(src, what_is, f"it opens {first[:60]!r}")
        return True
    chapter = _RULE_CITE.fullmatch(src["citation"]).group(1)
    if not src["title"].startswith(f"{chapter} \u2013 ") or _norm(src["title"]) not in head:
        _refuse(src, what_is, f"its heading is {head[:90]!r}")
    return True


def _check_policy(src, text, what_is):
    m = _POLICY_TITLE.fullmatch(src["title"])
    roman, letter, name, number, para, sub = m.groups()
    cited = f"Section {roman}.{letter}" + (f", section {number}" + (f"({para})" if para else "") if number else "")
    if not src["citation"].endswith(cited):
        _refuse(src, what_is, "the seed title and citation do not agree")
    if number:
        first = text.splitlines()[0] if text.strip() else ""
        if _norm(first) != _norm(f"{para or number}. {sub}"):
            _refuse(src, what_is, f"the slice opens {first[:60]!r}")
        return True
    head = _norm(" ".join(text.splitlines()[:6]))
    if _norm(f"SECTION: {roman}.") not in head or _norm(f"Subsection: {letter}. {name}") not in head:
        _refuse(src, what_is, f"its heading is {head[:90]!r}")
    return True


def _check_order(src, text, what_is, number):
    lines = text.splitlines()[:16]
    name = src["title"].partition(": ")[2]
    at = next((i for i, l in enumerate(lines) if _norm(l) == _norm(f"EXECUTIVE ORDER No. {number}")), None)
    if (at is None or src["title"].partition(": ")[0] != f"Executive Order No. {number}" or not name
            or _norm(name) not in _norm(" ".join(lines[at + 1:at + 5]))):
        _refuse(src, what_is, f"its number and title ({name!r}) are not printed together at its head")
    return True


_CITED_DATE = re.compile(rf"\b(?:{_MONTHS})\s+(?:\d{{1,2}},\s+)?\d{{4}}\b|\b\d{{4}}-\d{{4}}\b")
_DATE_LINES = 80          # a cited date must be printed within the first lines (a cover, a heading block, a first page)


def _dateless(s):
    return _norm(s).replace("-", "").replace("\u2013", "")      # a school year prints as `20262027` in the manual


def _check_edition(src, text, what_is):
    """A citation that names a date (a TAC `effective July 1, 2026`, a handbook's cover date, a quick sheet's month,
    a manual's school year) names an edition: the text must print that date near its head, so an older edition served
    at the URL is refused and the citation stays true."""
    head = _dateless(" ".join(text.splitlines()[:_DATE_LINES]))
    for m in _CITED_DATE.finditer(src["citation"]):
        if _dateless(m.group(0)) not in head:
            raise ValueError(f"{src['id']}: {what_is} is not the cited edition of {src['title']!r}: the citation names "
                             f"{m.group(0)!r} and the text does not print it in its first {_DATE_LINES} lines")


def _check_title_at_head(src, text, what_is):
    """A plan PDF, a guide or a handbook prints its own title as a heading in its first lines, on one line or wrapped
    over up to three: the seed title (or `identity_text`) must be exactly such a heading, not a phrase inside a
    sentence or anywhere in a long text that may only cite it."""
    want = _norm(src.get("identity_text") or src["title"])
    lines = [_norm(l) for l in text.splitlines()[:12] if l.strip()]
    if not any(" ".join(lines[i:i + n]) == want for i in range(len(lines)) for n in (1, 2, 3)):
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {want!r} is not printed as a heading "
                         f"in its first lines")
    _check_edition(src, text, what_is)
    return True


# ---- dates the sources print ----------------------------------------------------------------------------------------

_MONTH_YEAR = re.compile(rf"\b((?:{_MONTHS})\s+\d{{4}})\s*$")
_LONE_MONTH_YEAR = re.compile(rf"^\s*((?:{_MONTHS})\s+\d{{4}})\s*$")
_UPDATED_HEADER = re.compile(r"\|\s*(Updated \d{1,2}/\d{1,2}/\d{4})\s+P\s?a\s?g\s?e\b")
_COVER_DATE = re.compile(rf"^\s*((?:{_MONTHS.upper()})\s+\d{{1,2}},\s+\d{{4}})\s*$")


def _subsection_months(lines):
    months = []
    for i, line in enumerate(lines):
        if re.match(r"(?i)subsection:", line.strip()):
            for cand in (line, lines[i + 1] if i + 1 < len(lines) else ""):
                if m := _MONTH_YEAR.search(cand):
                    months.append(m.group(1))
                    break
    return months


def _policy_month(lines):
    """A Board policy prints its month on the `Subsection:` line, or alone on the line below it. A whole policy prints it
    at its head; a slice starts below the head, so it takes the month its running page header prints, when every
    header in the slice prints the same one."""
    if months := _subsection_months(lines[:8]):
        return months[0]
    months = set(_subsection_months(lines))
    return months.pop() if len(months) == 1 else None


def _unanimous(found):
    found = set(found)
    return found.pop() if len(found) == 1 else None


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute" and not slice_:
        return idc_html_to_text(raw)
    if fmt == "html" and doc_type == "procedure" and not slice_:
        return manual_html_to_text(raw)
    if fmt == "html" and doc_type == "perkins_plan" and not slice_:
        return portal_html_to_text(raw)
    if fmt == "pdf" and slice_ and doc_type in ("rule", "policy"):
        return slice_text(pdf_to_text(raw), doc_type, slice_)
    return None


def effective_date(text, doc_type):
    """Only a label in the document's own first lines is its date (TAC guidance: `Effective: July 1, 2026`); the same
    words deep in a rule, a policy or a handbook are prose about something else."""
    return UNHANDLED if _EFFECTIVE_LABEL.search("\n".join(text.splitlines()[:20])) else None


def source_version(text, doc_type, fmt):
    lines = text.splitlines()
    if doc_type == "policy":
        return _policy_month(lines)
    if doc_type == "procedure" and fmt == "html":
        return next((l for l in lines[:6] if re.fullmatch(r"Updated: \d{4}-\d{2}-\d{2}", l)), None)
    if doc_type == "procedure" and fmt == "pdf":
        for line in lines[:5]:
            if m := _COVER_DATE.match(line):
                return m.group(1).title()
        # a running header that prints `Updated m/d/yyyy` on every page, or the month alone on a line in the first page
        return (_unanimous(m.group(1) for l in lines if (m := _UPDATED_HEADER.search(l)))
                or _unanimous(m.group(1) for l in lines[:_DATE_LINES] if (m := _LONE_MONTH_YEAR.match(l))))
    return None


def check_identity(src, text, what_is):
    cite, kind = src["citation"], src["doc_type"]
    if kind == "statute":
        if m := _SECTION_CITE.fullmatch(cite):
            return _check_section(src, text, what_is, m.group(1))
        if m := _CHAPTER_CITE.fullmatch(cite):
            return _check_chapter(src, text, what_is, *m.groups())
    if kind == "rule" and (_RULE_SLICE_CITE.fullmatch(cite) or _RULE_CITE.fullmatch(cite)):
        return _check_rule(src, text, what_is)
    if kind == "policy" and _POLICY_TITLE.fullmatch(src["title"]):
        return _check_policy(src, text, what_is)
    if kind == "executive_order" and (m := _EO_CITE.fullmatch(cite)):
        return _check_order(src, text, what_is, m.group(1))
    if kind == "perkins_plan" and _PORTAL_CITE.fullmatch(cite):
        return _check_portal(src, text, what_is)
    if kind in ("perkins_plan", "procedure") and (src.get("format") or "html") in ("pdf", "html"):
        return _check_title_at_head(src, text, what_is)
    return False


def extra_notes(src, fmt, text, eff, version):
    """A sliced PDF says which lines of the PDF it is; the shared note only says how the text was extracted."""
    sl = src.get("slice")
    if not sl:
        return ""
    end = ("to the end of the PDF" if sl["section_end_before"] == END_OF_PDF
           else f"to the line before {sl['section_end_before']!r}")
    return (f" This document is part of the PDF's text: from the line that opens {sl['section_start']!r} {end}; the rest "
            f"of the PDF is not here.")


def notes(src, fmt, text):
    if src["doc_type"] == "statute":
        return ("The Legislature serves one Idaho Code section per page; this document is that section as the page "
                "prints it: the Title and Chapter headings, the section, and its History line. One line per "
                "source paragraph (a table cell is a paragraph of its own, so a table reads one cell per line); markup, scripts, "
                "navigation and the page footer removed.")
    if src["doc_type"] == "perkins_plan":
        return ("One Perkins V block of the combined plan as the DOL WIOA State Plan Portal serves it: the page title "
                "(without the node's id and the site name), the plan-modification label, the block heading and the "
                "state's answer, one line per paragraph or list item (bullets and numbers as the page shows them). "
                "The federal Plan Guide prompt, the plan navigation, the link to the earlier plan year's narrative "
                "and the rest of the portal's page are left out (docs/spec.md, Perkins plans).")
    if src["doc_type"] == "procedure":
        return ("The manual is a knitted web page whose tables are data widgets (JSON in the page, drawn by script). "
                "Headings and paragraphs are one line each; each table is its column names, then one line per row "
                "with cells joined by ' | ', and the endorsements cell of a row (a small table in the source) written "
                "as its rows joined by '; '. Scripts, styles and the logo image are not read.")
    return None
