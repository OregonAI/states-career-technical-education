"""Rhode Island: the General Laws (webserver.rilegislature.gov: one page per section, one index page per chapter) and
the Perkins blocks of the combined plan on the DOL WIOA State Plan Portal. Hooks are described in
src/states/__init__.py; the portal reader is the shared one (`src/dol_portal.py`).

The Rhode Island Department of Education (www.ride.ri.gov) and the Governor's Workforce Board (gwb.ri.gov) refused the
Fetcher (a Cloudflare managed challenge and a 403), so what they publish is a stub in the seed list and nothing here
reads it."""
from __future__ import annotations

import re
import urllib.parse

from src import dol_portal
from corpus_toolkit import html_reader as hr
from src.ingest_common import _squash

LAWS_HOST = "webserver.rilegislature.gov"


# ---- the General Laws: one section page -------------------------------------------------------------------

def section_lines(raw: bytes) -> list[str]:
    """The section a page prints: the `div` after the page banner (Title and Chapter headings) and the citation line.
    Indentation (a style attribute on each paragraph) is not text and is not kept; the labels the page sets in bold
    ((a), (1), (i)) are in the line."""
    tree = hr.parse(raw)
    body = hr.find(tree, lambda n: n.tag == "body")
    divs = [c for c in (body.children if body else []) if not isinstance(c, str) and c.tag == "div"
            and hr.find(c, lambda n: n.tag in ("h1", "h2")) is None]
    if not divs:
        raise ValueError("the page has no section text (a div without a Title or Chapter heading): "
                         "not a General Laws section page, or its layout changed")
    return hr.render(divs[-1])


def cut_section(lines: list[str], slice_: dict) -> list[str]:
    """The heading line, the section's opening lines (those before its first lettered subsection, which say what the
    subsections are: without them a subsection such as '(b) Career and technical education costs ...' has no verb), then
    the lines from the first line that begins with `section_start` to the line before the first later line that begins
    with `section_end_before`. A marker that begins no line is an error."""
    first = next((i for i, l in enumerate(lines) if i and l.startswith(slice_["section_start"])), None)
    if first is None:
        raise ValueError(f"the slice's start {slice_['section_start']!r} is not a line of the page "
                         f"(the layout changed, or the slice is wrong)")
    stop = next((i for i in range(first + 1, len(lines)) if lines[i].startswith(slice_["section_end_before"])), None)
    if stop is None:
        raise ValueError(f"the slice's end {slice_['section_end_before']!r} is not a line of the page after its start: "
                         f"the cut would be a guess")
    lead_end = next((i for i in range(1, len(lines)) if lines[i].startswith("(")), first)
    return lines[:lead_end] + lines[first:stop]


# ---- the General Laws: a whole chapter ---------------------------------------------------------------------

_RECORD = "<!-- ri-record: {url} -->\n"
_RECORD_SPLIT = re.compile(rb"(?m)^<!-- ri-record: (\S+) -->\n")


def _is_index(url: str) -> bool:
    parts = urllib.parse.urlsplit(url)
    return parts.netloc == LAWS_HOST and parts.path.lower().endswith("/index.htm")


def section_links(index_url: str, raw: bytes) -> list[str]:
    """The section pages a chapter's index page links, in its order, as absolute addresses."""
    tree = hr.parse(raw)
    links = [urllib.parse.urljoin(index_url, a.attrs["href"]) for a in hr.find_all(tree, lambda n: n.tag == "a")
             if a.attrs.get("href", "").lower().endswith(".htm") and a.text().startswith("§")]
    if not links:
        raise ValueError(f"{index_url}: the index page links no section (a page of '§ ...' links): "
                         f"not a chapter index, or its layout changed")
    return links


def snapshot(src, fetcher, dest, refetch):
    """The site serves a chapter as an index page and one page per section. A chapter is one document: its snapshot is
    the index page and then each section page the index links, in the index's order, each behind a marker line that
    names its address. A page the site does not serve is an error: a shorter chapter would pass for the whole. A
    source that is a single section page is fetched the ordinary way (None)."""
    if not _is_index(src["url"]):
        return None
    if dest.is_file() and not refetch:
        return dest.read_bytes(), False
    index = fetcher.get(src["url"]).body
    records = [(src["url"], index)] + [(u, fetcher.get(u).body) for u in section_links(src["url"], index)]
    raw = b"".join(_RECORD.format(url=u).encode() + body.rstrip(b"\n") + b"\n" for u, body in records)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)
    return raw, True


def chapter_lines(raw: bytes) -> list[str]:
    """A bundled chapter: the chapter heading its index page prints (the Title heading is left out), then each
    section as `section_lines` reads it."""
    parts = _RECORD_SPLIT.split(raw)
    records = [(parts[i].decode(), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]
    if len(records) < 2:
        raise ValueError("no section in the snapshot: it is not a bundled chapter (an index page and its sections)")
    heading = hr.find(hr.parse(records[0][1]), lambda n: n.tag == "h2")
    if heading is None:
        raise ValueError("the chapter's index page prints no chapter heading (h2): its layout changed")
    lines = hr.render(heading)
    for _, body in records[1:]:
        lines += section_lines(body)
    return lines


# ---- the Perkins block on the DOL WIOA State Plan Portal ------------------------------------------------

PORTAL_HOST = dol_portal.PORTAL_HOST

# Rhode Island pasted the federal Plan Guide's prompts into its answer, retyped, in two marks: a paragraph or list item set wholly in
# bold italics (blocks b, c and d), or a long paragraph that opens with the prompt's own label (`II.A.2. Consistent with ...`, set in
# plain bold, block a). The shared overlap rule (`dol_portal.OverlapPrompt`) is not used: it also takes the state's own sentences that
# restate a prompt's words ('RIDE will include the opportunity for secondary school students ...', the 5S3 description) for the prompt, and
# cuts or drops them. One bold-italic paragraph is the state's own words (a lead-in to a list of credentials that the plan does not
# print); it is kept.
_OWN_BOLD_ITALIC = {_squash("The following are the list of credentials that count toward the Postsecondary Success")}
_PROMPT_LABEL = re.compile(r"^I{1,2}\.[A-D]\.\d")     # `II.B.2.c.iv`, and the state's typo `I.C.7`
_PROMPT_WORDS = 12                                       # a label heading the state set (`II.B.2. Implementing ...`) is shorter


def _is_prompt(n) -> bool:
    if n.tag not in ("p", "li"):
        return False
    text = n.text()
    if _squash(text) in _OWN_BOLD_ITALIC:
        return False
    return dol_portal._all_bold_italic(n) or (bool(_PROMPT_LABEL.match(text)) and len(text.split()) >= _PROMPT_WORDS)


def _prompt_rule(tree, answer):
    return _is_prompt, (lambda line: line)


def dol_to_text(raw: bytes) -> str:
    """One node of a plan on the WIOA State Plan Portal (the shared reader, `src.dol_portal`): the plan and section
    names and the node's heading the page prints, then the state's own narrative, without the Plan Guide's prompt."""
    return dol_portal.portal_to_text(raw, _prompt_rule)


# ---- hooks (see src/states/__init__.py) -----------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == PORTAL_HOST:
        return dol_to_text(raw)
    if fmt == "html" and host == LAWS_HOST and doc_type == "statute":
        if raw.startswith(b"<!-- ri-record:"):
            return "\n".join(chapter_lines(raw)) + "\n"
        lines = section_lines(raw)
        return "\n".join(cut_section(lines, slice_) if slice_ else lines) + "\n"
    return None


# ---- identity: the bytes must be the cited instrument -----------------------------------------------------

_CHAPTER_CITE = re.compile(r"ch\. (\d+)-(\d+(?:\.\d+)?)$")
_SECTION_CITE = re.compile(r"§ (\d+)-(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)(?:\([a-z0-9]+\))*$")
_SECTION_HEAD = re.compile(r"^§ (\d+)-(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)\.")


def _refuse(src, what_is, why):
    raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {why}")


def _check_statute(src, text, what_is):
    """A bundled chapter is the cited one when its first line is `Chapter <number>` for the number the citation names,
    its next line begins with the title's name, and every section it holds is a section of that chapter; a section is
    the cited one when its first line is that section's heading."""
    lines = text.splitlines()
    if (m := _CHAPTER_CITE.search(src["citation"])):
        title_no, chapter = m.groups()
        name = re.sub(rf"^Chapter {title_no}-{re.escape(chapter)}\s+", "", src["title"])
        if len(lines) < 2 or _squash(lines[0]) != _squash(f"Chapter {chapter}") or not _squash(lines[1]).startswith(_squash(name)):
            _refuse(src, what_is, f"it opens on {lines[:2]!r}, not 'Chapter {chapter}' and {name!r}")
        heads = [h.groups() for l in lines if (h := _SECTION_HEAD.match(l))]
        stray = sorted({"-".join(h) for h in heads if h[:2] != (title_no, chapter)})
        if not heads or stray:
            _refuse(src, what_is, f"it holds no section, or a section of another chapter: {stray}")
    elif (m := _SECTION_CITE.search(src["citation"])):
        head = _SECTION_HEAD.match(lines[0]) if lines else None
        if head is None or head.groups() != m.groups():
            _refuse(src, what_is, f"its first line is {(lines or [''])[0][:60]!r}, not the heading of § {'-'.join(m.groups())}")
    else:
        raise ValueError(f"{src['id']}: the citation {src['citation']!r} names neither a chapter ('ch. 16-45.1') "
                         f"nor a section ('§ 16-7.2-6')")


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan name the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: Rhode Island PYs 2024-2027')")
    lines = [_squash(l) for l in text.splitlines()]
    needs = [("plan", _squash(src["identity_text"])),
             ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {src['title'][:1].lower()}."),
             ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            _refuse(src, what_is, f"it does not print the {what} line {line!r}")


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan":
        _check_dol(src, text, what_is)
        return True
    if src["doc_type"] == "statute":
        _check_statute(src, text, what_is)
        return True
    return False


# ---- curator notes ------------------------------------------------------------------------------------

def notes(src, fmt, text):
    host = urllib.parse.urlsplit(src["url"]).netloc
    if fmt == "html" and host == PORTAL_HOST:
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
                "prints, then the state's narrative (the node's current answer), one line per paragraph, list item "
                "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal prints "
                "apart from the answer, is left out. Rhode Island also pasted the prompts into its answer, retyped, so every paragraph "
                "or list item set wholly in bold italics is left out, and so is every paragraph of twelve words or more that opens "
                "with a Plan Guide item label (such as 'II.A.2.'); one bold-italic sentence is the state's own words and is kept "
                "('The following are the list of credentials that count toward the Postsecondary Success'). A sentence of the state's "
                "that repeats words of a prompt is kept whole. "
                "Images are written as [Image: alternative text].")
    if fmt == "html" and host == LAWS_HOST and src["doc_type"] == "statute":
        if src.get("slice"):
            sl = src["slice"]
            return ("Text taken from the Rhode Island General Laws pages of the Legislature, one line per paragraph. The page "
                    "banner (the Title and Chapter headings and the citation line) is not read and the indentation each paragraph "
                    "carries as a style is not kept; the labels the pages set in bold ((a), (1), (i)) are in the line. "
                    f"The file is one section page; this document is its heading line, the section's opening line (before subsection "
                    f"(a)), and the lines from the first "
                    f"line that begins '{sl['section_start']}' to the line before the first later line that begins "
                    f"'{sl['section_end_before']}'. Subsection (j), which says how the "
                    f"subsections are funded, and the section's History of Section note are not in the slice.")
        return ("Text taken from the Rhode Island General Laws pages of the Legislature: the chapter's index page and each "
                "section page it links, in the index's order (the snapshot holds each page behind a marker line naming its "
                "address). The text is the chapter heading the index page prints, then each section, one line per paragraph. "
                "The Title and Chapter headings and the citation line each section page repeats are not read and the "
                "indentation each paragraph carries as a style is not kept; the labels the pages set in bold ((a), (1), (i)) "
                "are in the line, and each section's History of Section note is kept.")
    return None
