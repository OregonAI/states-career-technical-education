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

# What the chapter prints after a rule's notes (an Attorney General opinion): it is kept as part of the rule (the supervisor's ruling,
# reversible, put to the owner); here it only ends the paragraph before it. The vocabulary is the two held chapters' (Chapter 200
# prints it after 5 CSR 20-200.160 and .170; no other rule of the nine is followed by one).
_ANNOTATION = re.compile(r"Op\. Atty\. Gen\.")
_ORIGINAL = "*Original authority:"
# A sentence of the history note that opens a line at the top of a column goes on the paragraph the column before ended. The words are
# the openers of the Code's history notes as printed in the two held chapters (filing, amendment, move, rescission, emergency):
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
    """One rule of a chapter file: from the line `section_start` prints (the rule's heading) to just before the next rule's heading
    (`section_end_before`), so it holds the `AUTHORITY:` paragraph, the `*Original authority:` paragraph and whatever annotation the
    chapter prints after them (`Op. Atty. Gen. ...`), as printed; blank lines and the next page's running header and footer that
    fall between the last line and the next heading are not part of the rule. The page furniture between the lines of the rule (the running header and footer of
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
    _paragraph_end(rows, body, nxt, history=False)       # refuses an '*Original authority:' paragraph whose end at a column foot is not plain
    if stop < b:
        raise fail("the annotations the chapter may print after its notes, which are not all read")
    end = max(i for i in range(a, b) if rows[i].seg in ("left", "right") and rows[i].line.strip())
    text = "\n".join(r.line for r in rows[a:end + 1] if r.seg != "refused")
    text = re.sub(r"\n{3,}", "\n\n", text).strip("\n") + "\n"
    pages = {r.page for r in rows[a:end + 1]}
    dates = []
    for r in rows:             # the footer of every page the cut touches, also where the cut ends above it
        if r.seg == "footer" and r.page in pages and "CODE OF STATE REGULATIONS" in r.line and (m := _PAGE_DATE.search(r.line)) and m.group(1) not in dates:
            dates.append(m.group(1))
    _PAGE_DATES[text] = "; ".join(dates)
    return text


_PAGE_DATE = re.compile(r"\((\d{1,2}/\d{1,2}/\d{2})\)")
# The footer dates of the pages a cut touches, by the cut's text: `source_version` gets only the text, and a rule that ends above its
# page's footer holds no date line in it. Filled by `rule_pdf_to_text`, which every derivation of a rule's text goes through first.
_PAGE_DATES: dict[str, str] = {}

_FURNITURE = re.compile(r"^\s*(5 CSR 20-\d+—DEPARTMENT OF ELEMENTARY|DIVISION 20—DIVISION OF LEARNING|AND SECONDARY EDUCATION\b|"
                        r"SERVICES\s+AND SECONDARY EDUCATION\s*$|SERVICES\s*$|"
                        r"Secretary of State\s*$|.*CODE OF STATE REGULATIONS)")
_MONTH = {m[:3].lower(): i for i, m in enumerate(("January", "February", "March", "April", "May", "June", "July", "August",
                                                  "September", "October", "November", "December"), 1)}
_EFFECTIVE = re.compile(r"effective\s+([A-Z][a-z]+)\.?\s+(\d{1,2}),\s+(\d{4})")


def _paragraphs(text: str) -> list[str]:
    """The paragraphs of a rule's text: runs of lines between blank lines, the running header and footer lines of a page the rule
    crosses left out (they are in the text, between the lines of a paragraph that goes over the page). A verso page prints its second
    header line as 'SERVICES', a gap, 'AND SECONDARY EDUCATION'; a recto page prints the two halves in the other order."""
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
    effective date of the rule) and has one `*Original authority:` paragraph after it (an annotation the chapter prints after it is kept)."""
    paragraphs = _paragraphs(text)
    want = _squash(f"{src['citation']} {src['title']}")
    if not paragraphs or _squash(paragraphs[0]) != want:
        raise ValueError(f"{src['id']}: {what_is} is not the cited rule: it opens {paragraphs[0][:80] if paragraphs else ''!r}, not the "
                         f"heading {src['citation']} {src['title']!r}")
    history = _history(text)
    if history is None or "Original rule filed" not in history or not _EFFECTIVE.search(history):
        raise ValueError(f"{src['id']}: {what_is} has no AUTHORITY paragraph that prints the rule's original filing and an "
                         "effective date: its history is not certain")
    kinds = [p.startswith("AUTHORITY:") for p in paragraphs]
    originals = [i for i, p in enumerate(paragraphs) if p.startswith(_ORIGINAL)]
    if sum(kinds) != 1 or len(originals) != 1 or originals[0] < kinds.index(True):
        raise ValueError(f"{src['id']}: {what_is} does not have its single AUTHORITY paragraph and the 'Original authority' "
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
    """The date each page of a chapter file prints beside the Secretary of State's name, as printed (`10/31/24`), for every page the
    cut touches, also where the cut ends above the page's footer: each date once, in the order the pages print them (`_PAGE_DATES`,
    filled when the rule was cut). A text this module did not cut falls back to the footer lines it holds."""
    if doc_type != "rule" or fmt != "pdf":
        return None
    if text in _PAGE_DATES:
        return _PAGE_DATES[text] or None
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
    if src["doc_type"] == "rule" and fmt == "pdf" and src.get("slice"):
        out = ("Text read from one rule of the Secretary of State's chapter PDF, which prints two columns of running text on each page. "
               "Each page is read as its running header across the page, the left column top to bottom, the right column top to "
               "bottom, and its footer across the page (src/pdf_pages.py, the running-text columns rule: each part is "
               "`pdftotext -layout` over its rectangle), and only where the order of the two columns by the word boxes equals, "
               "character for character, the order the text is stored in the file; a rule with a page that fails that is not "
               "published. Line breaks, hyphenation at the end of a line and the gaps between paragraphs are as the page prints "
               "them; trailing spaces and form feeds are removed and ligature glyphs such as fi and fl are written as their "
               "letters. The text runs from the rule's heading to just before the next rule's heading: its AUTHORITY paragraph and "
               "the '*Original authority:' paragraph, and any annotation the chapter prints after them. The running header and "
               "footer of a page the rule crosses stay between its lines, where they print.")
        if any(l.startswith("Op. Atty. Gen.") for l in text.splitlines()):
            out += (" The Attorney General opinion the chapter prints after this rule's notes ('Op. Atty. Gen. ...') is kept as part of "
                    "the rule, as Kansas's Attorney General's Opinions notes are in this corpus. That is a supervisor's ruling, "
                    "reversible, and it is put to the owner to confirm.")
        return out
    return None


# The Perkins IV plan's budget table and Appendices D to I (signed certifications and assurances) are pictures:
# the text layer holds only their page numbers, so the PDF check cannot list them as pages without text.
_PLAN_IMAGE_PAGES = (75, 134, 136, 138, 139, 141, 143, 145)


# The two DESE guidance PDFs: pages whose invisible text is not whole copied lines, read with that text left out of the file
# (src/pdf_pages.py rule 3). The pages are the ones the band rule refuses; tests/missouri checks the list against the snapshots.
_INVISIBLE_PAGES = {"mo-irc-guidance-2026-27": (15, 16, 17, 18, 19, 20, 43, 47), "mo-irc-guidance-previous": (8, 9, 24)}


def _page_list(pages):
    runs, start = [], pages[0]
    for a, b in zip(pages, pages[1:] + (None,)):
        if b != a + 1:
            runs.append((start, a))
            start = b
    parts = [p for a, b in runs for p in ([f"{a} to {b}"] if b - a >= 2 else [str(n) for n in range(a, b + 1)])]
    return ", ".join(parts[:-1]) + (" and " if len(parts) > 1 else "") + parts[-1]


def _irc_note(sid):
    return (f" PDF pages {_page_list(_INVISIBLE_PAGES[sid])} also carry invisible copies (text with opacity 0) of e-mail addresses, "
            "link text or headings laid over the visible words in table cells, which `pdftotext -layout` prints run together with "
            "them; those pages are read with the invisible text left out of the file, so the visible words print once, in the "
            "order `pdftotext -layout` gives them (src/pdf_pages.py, issue #103), and every invisible letter is among the visible "
            "text of its lines. On every page of the PDF the invisible second copy of the page banner (and of the "
            "'Back to Table of Contents' links) is read once, as the visible copy prints it. The snapshot was restored from git "
            "history on 2026-12-05, commit 0a393b8, sha256 "
            + {"mo-irc-guidance-2026-27": "58728e4125b7a17781d2ba56653aeb9593641938f08c1c85084b549df9a991b7",
               "mo-irc-guidance-previous": "d923e1ad31df13b310d6f663295682e942ff949e655b8b77e8519d716d0bf2f1"}[sid]
            + ", originally fetched 2026-12-04, and was not fetched again.")


def extra_notes(src, fmt, text, eff, version):
    if src["id"] in _INVISIBLE_PAGES:
        return _irc_note(src["id"])
    if src["id"] == "mo-state-plan-career-education":
        return (f" Pages {', '.join(str(n) for n in _PLAN_IMAGE_PAGES)} of the PDF are images (the Part B budget table "
                "and Appendices D to I, the signed certifications and assurances): the text layer holds only their page "
                "numbers, so this text lacks them. The cover prints a 6-year full plan for FY 2007 to FY 2013 under "
                "the Perkins IV Plan Guide, whose prompts the text keeps.")
    if src["doc_type"] == "rule" and src.get("slice"):
        out = " effective_date is the last effective date the history note prints"
        history = _history(text) or ""
        last = list(_EFFECTIVE.finditer(history))[-1:]
        if last and (m := re.search(r"Moved to (5 CSR [\d-]+\.\d+), " + re.escape(last[0].group(0)), history)):
            out += (f", which here is the date of the renumbering to {m.group(1)} ('Moved to {m.group(1)}, {last[0].group(0)}' as the note "
                    "prints it), not the date the rule's words last changed; the note prints those separately")
        out += "; "
        out += (f"source_version is the date the footer prints beside the Secretary of State's name ({version}), as printed, for the "
                "page or pages the rule's text is on (a page's footer may lie below the rule's last line)."
                if version else "source_version is empty because no footer date was found on the rule's pages.")
        return out
    return ""
