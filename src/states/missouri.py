"""Missouri: the Revisor of Missouri's section pages of the Revised Statutes of Missouri (RSMo). Every other Missouri
source in the seed list is a PDF (read whole by the shared reader in `ingest_common`) or a stub. Hooks are described
in src/states/__init__.py."""
from __future__ import annotations

import re
from typing import NamedTuple

from src import html_reader
from src.ingest_common import _squash
from src.pdf_pages import ColumnsPage, RunningFrame, read_running_columns
from src.perkins_pdf import cut_lines


# ---- the Revisor's section page: one section of the RSMo -------------------------------------------

def _is_section_block(node) -> bool:
    return node.tag == "div" and "norm" in node.classes


def statute_html_to_text(raw: bytes) -> str:
    """One line per paragraph of the section's text block (`<div class="norm">`: the heading paragraph, the
    subdivisions and the history footnote that follows its separator). The Revisor's menus, search form, version
    table and footer around it are not the section. The separator is two soft hyphens (not text) and eight hyphens (kept)."""
    block = html_reader.find(html_reader.parse(raw), _is_section_block)
    if block is None:
        raise ValueError("Revisor page has no section text block (div class=norm): the page layout changed or it "
                         "is not a section page")
    lines = html_reader.render(block, trim=lambda line: line.replace("\xad", ""))
    return "\n".join(lines) + "\n"


_CITE = re.compile(r"RSMo (\d+\.\d+)")


def _check_statute(src, text, what_is):
    """The section's text opens on its own number (`178.420.`), which the entry's citation (`RSMo 178.420`) names:
    a page of another section, or a search or error page that has no section block, is not the instrument. The
    shared check then needs the entry's title or identity_text in the text."""
    m = _CITE.fullmatch(src["citation"])
    if not m:
        raise ValueError(f"{src['id']}: citation {src['citation']!r} is not of the form 'RSMo NNN.NNN'")
    first = text.split(None, 1)[0] if text.strip() else ""
    if first != m.group(1) + ".":
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: it opens on {first!r}")
    return False


# ---- the Secretary of State's Code of State Regulations: one rule cut from a chapter PDF in two columns ----------------------

# The chapter files are InDesign running text in two columns (src/CLAUDE.md, "Running-text columns"). Their running header ends at
# 59.9 points and the body starts at 82.7 at the earliest; the body ends at 749.0 and the footer starts at 753.2 on every page of
# both held files, so the frame below sits in the free strips between them. A page that does not fit it is refused.
FRAME = RunningFrame(header_bottom=72, footer_top=751)

_ANNOTATION = re.compile(r"Op\. Atty\. Gen\.")      # what the chapter prints after a rule's notes: not part of the rule
_ORIGINAL = "*Original authority:"
# A sentence of the history note that opens a line at the top of a column goes on the paragraph the column before ended:
_HISTORY_OPENS = re.compile(r"(Amended|Moved to|Rescinded|Emergency|Original rule filed|This rule previously filed)\b")


class _Row(NamedTuple):
    line: str
    page: int
    seg: str            # "header", "left", "right", "footer" or "refused" (one row for a page the columns rule refuses)
    reason: str = ""


def _rows(raw: bytes) -> list[_Row]:
    """Every line of every page in reading order (header, left column, right column, footer); a page the columns rule refuses is
    one row of its own that says why."""
    out: list[_Row] = []
    for page in read_running_columns(raw, FRAME):
        if isinstance(page, ColumnsPage):
            for seg in ("header", "left", "right", "footer"):
                if getattr(page, seg):
                    out += [_Row(l, page.page, seg) for l in getattr(page, seg).split("\n")]
        else:
            out.append(_Row("", page.page, "refused", f"{page.reason} [{page.condition}]"))
    return out


def _paragraph_end(rows: list[_Row], body: list[int], first: int, history: bool) -> int:
    """The index into `body` of the last line of the paragraph that opens at body[first]. A paragraph ends at the blank line the
    page prints, or before a line that opens `*Original authority:` or an annotation (the layout does not always print the gap).
    It goes on across the foot of a column or a page only where that is plain: the line before the break does not end with a full
    stop, or (a history note, `history`) the next column opens with another sentence of the history. A line that ends with a full
    stop at the foot of a column, followed by anything else, is refused: whether the paragraph goes on would be a guess."""
    i = first
    while i + 1 < len(body):
        a, b = rows[body[i]], rows[body[i + 1]]
        if not b.line.strip() or b.line.startswith(_ORIGINAL) or _ANNOTATION.match(b.line):
            return i
        if (a.page, a.seg) != (b.page, b.seg) and a.line.rstrip().endswith(".") and not (history and _HISTORY_OPENS.match(b.line)):
            raise ValueError(f"a line ends with a full stop at the foot of a column (page {a.page}, {a.seg}) and the next column "
                             f"opens {b.line.strip()[:40]!r}: whether the paragraph goes on is not certain")
        i += 1
    return i


def rule_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """One rule of a chapter file: from the line `section_start` prints (the rule's heading) to the end of its history note,
    the `AUTHORITY:` paragraph and the `*Original authority:` paragraph after it, as printed; the annotations the chapter
    prints after the note (`Op. Atty. Gen. ...`) and the next rule's heading (`section_end_before`, which must be printed
    after the note) are not in it. The page furniture between the lines of the rule (the running header and footer of
    the pages it crosses) stays, as for every PDF this corpus reads. Every page from the heading to the end of the note
    must pass the columns rule: a page it refused is named, with the condition that failed."""
    rows = _rows(raw)
    refused = "; ".join(r.reason for r in rows if r.seg == "refused") or "none"
    try:
        a, b = cut_lines([r.line for r in rows], slice_, what="chapter PDF (the pages the columns rule reads)")
    except ValueError as e:
        raise ValueError(f"{e}. Pages the columns rule refused: {refused}") from None
    want = [_squash(m) for m in slice_["section_start"].split("\n") if m.strip()]
    used = [_squash(r.line) for r in rows if r.line.strip()]
    if sum(used[i:i + len(want)] == want for i in range(len(used) - len(want) + 1)) > 1:
        raise ValueError(f"section_start {slice_['section_start']!r} is printed more than once in the chapter: "
                         "which one starts the rule would be a guess")
    stop = next((i for i in range(a, b) if rows[i].seg == "refused"), b)      # the rule is read only up to a refused page
    body = [i for i in range(a, stop) if rows[i].seg in ("left", "right")]

    def fail(what: str) -> ValueError:
        return ValueError(f"the rule's pages are not all read: {rows[stop].reason}; the rule needs {what}" if stop < b
                          else f"{rows[a].line.strip()}: {what} is not printed before the next heading, so its history note is not certain")
    authority = [k for k, i in enumerate(body) if rows[i].line.startswith("AUTHORITY:")]
    if len(authority) != 1:
        raise fail(f"one 'AUTHORITY:' paragraph (found {len(authority)})")
    note = _paragraph_end(rows, body, authority[0], history=True)
    nxt = note + 1 + (note + 1 < len(body) and not rows[body[note + 1]].line.strip())       # past the blank line, if any
    if nxt >= len(body) or not rows[body[nxt]].line.startswith(_ORIGINAL):
        raise fail(f"a '{_ORIGINAL}' paragraph after the AUTHORITY paragraph")
    last = _paragraph_end(rows, body, nxt, history=False)
    if last == len(body) - 1 and stop < b:
        raise fail("the end of the '*Original authority:' paragraph")
    text = "\n".join(r.line for r in rows[a:body[last] + 1] if r.seg != "refused")
    return re.sub(r"\n{3,}", "\n\n", text).strip("\n") + "\n"


_FURNITURE = re.compile(r"^\s*(5 CSR 20-\d+—DEPARTMENT OF ELEMENTARY|DIVISION 20—DIVISION OF LEARNING|AND SECONDARY EDUCATION\b|SERVICES\s*$|"
                        r"Secretary of State\s*$|.*CODE OF STATE REGULATIONS)")
_MONTH = {m[:3].lower(): i for i, m in enumerate(("January", "February", "March", "April", "May", "June", "July", "August",
                                                  "September", "October", "November", "December"), 1)}
_EFFECTIVE = re.compile(r"effective\s+([A-Z][a-z]+)\.?\s+(\d{1,2}),\s+(\d{4})")


def _paragraphs(text: str) -> list[str]:
    """The paragraphs of a rule's text: runs of lines between blank lines, the running header and footer lines of a page the rule
    crosses left out (they are in the text, between the lines of a paragraph that goes over the page)."""
    out, cur = [], []
    for line in text.splitlines():
        if _FURNITURE.match(line):
            continue
        if line.startswith(_ORIGINAL) and cur:          # the layout does not always print the gap before this note
            out.append(" ".join(cur))
            cur = []
        if line.strip():
            cur.append(line.strip())
        elif cur:
            out.append(" ".join(cur))
            cur = []
    return out + ([" ".join(cur)] if cur else [])


def _history(text: str) -> str | None:
    """The `AUTHORITY:` paragraph of a rule's text, with the lines of its notes: None when it prints none."""
    return next((p for p in _paragraphs(text) if p.startswith("AUTHORITY:")), None)


def _check_rule(src, text, what_is):
    """A rule cut from a chapter file is the cited rule when its first paragraph is the heading the entry names (its citation and
    its title, as the chapter prints them over one line or two), it has one history note (`AUTHORITY:`, with the filing and the
    effective date of the rule) and ends with the `*Original authority:` paragraph."""
    paragraphs = _paragraphs(text)
    want = _squash(f"{src['citation']} {src['title']}")
    if not paragraphs or _squash(paragraphs[0]) != want:
        raise ValueError(f"{src['id']}: {what_is} is not the cited rule: it opens {paragraphs[0][:80] if paragraphs else ''!r}, not the "
                         f"heading {src['citation']} {src['title']!r}")
    history = _history(text)
    if history is None or "Original rule filed" not in history or not _EFFECTIVE.search(history):
        raise ValueError(f"{src['id']}: {what_is} has no AUTHORITY paragraph that prints the rule's original filing and an "
                         "effective date: its history is not certain")
    if sum(p.startswith("AUTHORITY:") for p in paragraphs) != 1 or not paragraphs[-1].startswith(_ORIGINAL):
        raise ValueError(f"{src['id']}: {what_is} does not end with its single AUTHORITY paragraph and the 'Original authority' "
                         "note after it")


def check_identity(src, text, what_is):
    if src["doc_type"] == "statute":
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "rule" and src.get("slice"):
        _check_rule(src, text, what_is)
        return True
    return False


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute":
        return statute_html_to_text(raw)
    if fmt == "pdf" and doc_type == "rule" and slice_:
        return rule_pdf_to_text(raw, slice_)
    return None


def effective_date(text, doc_type):
    """A rule of the Code of State Regulations: the last `effective <date>` of its history note, when the note prints them in
    date order (a note that does not is not read, so no date is guessed). Everything else: the shared reader."""
    from src.states import UNHANDLED
    if doc_type != "rule" or (history := _history(text)) is None:
        return UNHANDLED
    dates = [(int(y), _MONTH[m[:3].lower()], int(d)) for m, d, y in _EFFECTIVE.findall(history) if m[:3].lower() in _MONTH]
    if not dates or dates != sorted(dates):
        return None
    y, m, d = dates[-1]
    return f"{y:04d}-{m:02d}-{d:02d}"


def source_version(text, doc_type, fmt):
    """The date each page of a chapter file prints beside the Secretary of State's name, as printed (`10/31/24`), for the pages
    of the rule whose footer is in the cut: each date once, in the order the pages print them."""
    if doc_type != "rule" or fmt != "pdf":
        return None
    dates = []
    for line in text.splitlines():
        if "CODE OF STATE REGULATIONS" in line and (m := re.search(r"\((\d{1,2}/\d{1,2}/\d{2})\)", line)) and m.group(1) not in dates:
            dates.append(m.group(1))
    return "; ".join(dates) or None


def notes(src, fmt, text):
    if src["doc_type"] == "statute":
        return ("Text taken from the section text block of the Revisor's page (the section's heading paragraph, its "
                "subdivisions and the history footnote that follows the separator line), one line per paragraph. The "
                "page's menus, search form, version table and footer are not read, and neither is the banner above "
                "the text that prints the version's effective date. The separator line is two soft hyphens "
                "followed by eight hyphens: the soft hyphens are dropped and the line stays as \"--------\". The seed url is the bookmark link the section's own page prints for it.")
    return None


# The Perkins IV plan's budget table and Appendices D to I (signed certifications and assurances) are pictures:
# the text layer holds only their page numbers, so the PDF check cannot list them as pages without text.
_PLAN_IMAGE_PAGES = (75, 134, 136, 138, 139, 141, 143, 145)


def extra_notes(src, fmt, text, eff, version):
    if src["id"] == "mo-state-plan-career-education":
        return (f" Pages {', '.join(str(n) for n in _PLAN_IMAGE_PAGES)} of the PDF are images (the Part B budget table "
                "and Appendices D to I, the signed certifications and assurances): the text layer holds only their page "
                "numbers, so this text lacks them. The cover prints a 6-year full plan for FY 2007 to FY 2013 under "
                "the Perkins IV Plan Guide, whose prompts the text keeps.")
    if src["doc_type"] == "rule" and src.get("slice"):
        sl = src["slice"]
        out = (" The Secretary of State publishes the chapter as one PDF in two printed columns, and this document is one rule of it. "
               "The columns are not read line by line as the sentence above says: each page is read as its running header across "
               "the page, the left column top to bottom, the right column top to bottom, and its footer across the page "
               "(src/pdf_pages.py, the running-text columns rule), and only where the order of the two columns by the word "
               "boxes equals, character for character, the order the text is stored in the file; a rule with a page that "
               "fails that is not published. Line breaks, hyphenation at the end of a line and the gaps between paragraphs are "
               f"as the page prints them. The text runs from the heading '{sl['section_start'].splitlines()[0]}' to the end of the "
               "rule's history note (its AUTHORITY paragraph and the '*Original authority:' paragraph after it); "
               "whatever the chapter prints after the note, such as an Attorney General opinion, and the next rule are not in it. "
               "The running header and footer of a page the rule crosses stay between its lines, where they print. "
               "effective_date is the last effective date the history note prints; ")
        out += (f"source_version is the date the footer of the page prints beside the Secretary of State's name ({version}), as printed."
                if version else "source_version is empty because the rule ends above the footer of its page, so the cut holds no page date line.")
        return out
    return ""
