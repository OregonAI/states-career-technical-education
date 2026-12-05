"""Wyoming: the Perkins V state plan's blocks cut from the Department of Education's one PDF, and sections of Title 21 of
the Wyoming Statutes cut from the Legislature's one PDF. Whole PDFs (the State Board's Chapter 10 rule, its 2014 standards,
the Department's CTSO funding guidance) are the shared reader's (`ingest_common`). Hooks are described in
src/states/__init__.py."""
from __future__ import annotations

import re

from src import perkins_pdf
from src.ingest_common import _MONTHS as _MONTH_NAMES, _squash
from src.states import UNHANDLED

END_OF_FILE = "[end of file]"          # a slice's section_end_before for a block that runs to the last page


def pdf_slice_to_text(raw: bytes, slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it
    (printed lines of `pdftotext -layout`, whole lines compared without regard to spacing, either may span several
    lines), blank edges removed. `section_end_before` of END_OF_FILE runs the block to the end of the file. A page
    inside the cut that has no words (a scan or a picture) is an error: the text would silently lack it."""
    pages = perkins_pdf.layout_pages(raw)
    lines, page_of = [], []
    for number, page in enumerate(pages, 1):
        for line in page.split("\n"):
            lines.append(line.rstrip())
            page_of.append(number)
        lines.append("")                                     # a page break is not a line of the next page
        page_of.append(number)
    start, stop = perkins_pdf.cut_lines(lines, slice_, END_OF_FILE)
    first, last = page_of[start], page_of[stop - 1]
    empty = [n for n in range(first, last + 1) if not pages[n - 1].split()]
    if empty:
        raise ValueError(f"PDF page(s) {', '.join(map(str, empty))} inside the cut have no text layer (a scan or a "
                         f"picture): needs OCR or a look, not a silent gap")
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines[start:stop])).strip("\n") + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and slice_:
        return pdf_slice_to_text(raw, slice_)
    return None


# ---- identity ------------------------------------------------------------------------------

_SEC = r"(\d+-\d+-\d+(?:\.\d+)?)"
_ONE_SECTION = re.compile(rf"W\.S\. {_SEC}")
_SECTION_RANGE = re.compile(rf"W\.S\. {_SEC} through {_SEC}")
_PARAGRAPHS = re.compile(rf"W\.S\. {_SEC}((?:\([A-Za-z0-9]+\))+)(?: through \(([a-z]+)\))?")
_HEADING = re.compile(r"^(\d+-\d+-\d+(?:\.\d+)?)\.(?:\s|$)")
_ROMAN_LABEL = re.compile(r"^\(([ivx]+)\)\s")


def _check_statute(src, text, what_is):
    """What the cut prints must be what the citation names. A section opens on its printed number; a run of sections
    opens on the first and its last heading is the last, all in one chapter; a paragraph (or a run of lower-case
    roman-numeral paragraphs of one subsection) opens on its label and, for a run, its last paragraph at that level
    is the cited one. A cut inside a section cannot print the section's number, so which section holds it is checked
    against the snapshot by tests/wyoming/test_wyoming_seed_snapshots.py. False: the shared check then reads the
    seed entry's `identity_text` (or its title)."""
    cite = " ".join(src["citation"].split())
    lines = [" ".join(l.split()) for l in text.splitlines() if l.strip()]
    heads = [m.group(1) for l in lines if (m := _HEADING.match(l))]
    bad = ValueError(f"{src['id']}: {what_is} is not {cite}: it opens {lines[:1]!r} and prints section headings "
                     f"{heads[:1]}..{heads[-1:]}")
    if m := _ONE_SECTION.fullmatch(cite):
        ok = bool(lines) and lines[0].startswith(m.group(1) + ".")
    elif m := _SECTION_RANGE.fullmatch(cite):
        chapter = m.group(1).rsplit("-", 1)[0] + "-"
        ok = (bool(heads) and heads[0] == m.group(1) and heads[-1] == m.group(2)
              and all(h.startswith(chapter) for h in heads))
    elif m := _PARAGRAPHS.fullmatch(cite):
        first = re.findall(r"\(([A-Za-z0-9]+)\)", m.group(2))[-1]
        ok = bool(lines) and lines[0].startswith(f"({first}) ")
        if ok and m.group(3):
            romans = [r.group(1) for l in lines if (r := _ROMAN_LABEL.match(l))]
            ok = bool(romans) and romans[0] == first and romans[-1] == m.group(3)
    else:
        return False
    if not ok:
        raise bad
    return False


def _check_plan_block(src, text, what_is):
    """The cut is a block of a file whose words the shared check then looks for (`identity_text`); the block must also
    print its own title as a line of its own (a title inside a longer line is a reference to it, not the block)."""
    if _squash(src["title"]) not in [_squash(l) for l in text.splitlines()]:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {src['title']!r} is not a line of the "
                         f"block cut from it")
    return False


_REFERENCE = re.compile(r"Reference Number (\d+\.\d+\.\d+\.\d+)")


def _check_rule(src, text, what_is):
    """A print of the rules system names the version it holds as a Reference Number; the citation cites one, and it must
    be printed whole (a longer number that begins with it is another version). A cut of the rule does not contain the
    print's first page, so it cannot print the number: tests/wyoming/test_wyoming_seed_snapshots.py checks it
    against the whole print instead."""
    if src.get("slice"):
        return False
    if m := _REFERENCE.search(src["citation"]):
        if not re.search(r"(?<![\d.])" + re.escape(m.group(1)) + r"(?![\d.])", text):
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {m.group(1)} is not printed in it")
    return False


def check_identity(src, text, what_is):
    if src["doc_type"] == "rule":
        return _check_rule(src, text, what_is)
    if src["doc_type"] == "statute" and src.get("slice"):
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        return _check_plan_block(src, text, what_is)
    return False


# ---- dates ---------------------------------------------------------------------------------

_MONTHS = _MONTH_NAMES.split("|")
_EFFECTIVE_LINE = re.compile(rf"^\s*Effective ({_MONTH_NAMES}) (\d{{1,2}}), (\d{{4}})\s*$", flags=re.M)


def effective_date(text, doc_type):
    """The State Board's standards print `Effective December 18, 2014` on a line of their own (no colon, which is
    what the shared label reader needs). A month without a day, or the word in a sentence, is not a date. A rule
    printed from the rules system carries the shared `Effective Date:` label."""
    if doc_type == "policy" and (m := _EFFECTIVE_LINE.search(text)):
        return f"{int(m.group(3)):04d}-{_MONTHS.index(m.group(1)) + 1:02d}-{int(m.group(2)):02d}"
    return UNHANDLED


# ---- notes ---------------------------------------------------------------------------------

def _mark(m: str) -> str:
    return " ".join(m.split())


def _cut_sentence(sl: dict) -> str:
    end = ("the end of the file" if sl["section_end_before"] == END_OF_FILE
           else f"the line before the first printed '{_mark(sl['section_end_before'])}'")
    return f"the lines from the first printed '{_mark(sl['section_start'])}' to {end}"


def extra_notes(src, fmt, text, eff, version):
    sl = src.get("slice")
    if fmt != "pdf":
        return ""
    if src["doc_type"] == "perkins_plan" and sl:
        out = (f" The Department posts its plan as one 15-page PDF; this document is {src['title']}, {_cut_sentence(sl)} "
               "(whole printed lines of `pdftotext -layout`, spacing ignored). The file prints no Plan Guide prompt "
               "wording, so none was left out.")
        if src["id"] == "wy-perkins-plan-cover":
            out += (" The title page's 'WDE CTE' logo and a photograph are pictures; whatever they print is not in this text.")
        return out
    if src["doc_type"] == "statute" and sl:
        out = (f" The Legislature posts Title 21 as one PDF of the whole title; this document is {_cut_sentence(sl)} "
               "(whole printed lines of `pdftotext -layout`, spacing ignored).")
        if not (_ONE_SECTION.fullmatch(" ".join(src["citation"].split())) or _SECTION_RANGE.fullmatch(" ".join(src["citation"].split()))):
            out += " The rest of the section is not part of this document."
        return out
    if src["doc_type"] == "rule" and sl:
        return (f" The State Board's Chapter 10 is a rules-system print of five pages; this document is {_cut_sentence(sl)} "
                "(whole printed lines of `pdftotext -layout`, spacing ignored). The print's first page, which prints its "
                "Effective Date and Reference Number, is not part of this document, so effective_date is empty here (the "
                "seed entry's citation and currency note give them). Nor is the rest of the chapter part of it.")
    if src["id"] == "wy-ctso-funding-guidance":
        return (" The first page's letterhead (the Department's logo and the names and titles of the State Superintendent and "
                "the Chief of Staff) and its footer line of officers' names are pictures; they are not in this text.")
    return ""
