"""Alabama: the U.S. Department of Labor WIOA State Plan Portal's Perkins blocks, and the PDFs of the State Board
of Education, the Department of Education (ALSDE) and the Alabama Community College System (ACCS), with their
identity checks and printed dates. Hooks are described in src/states/__init__.py. PDFs are read by the shared
reader (`ingest_common.pdf_to_text`); this module adds what only Alabama's sources need: the portal reader, the
cut of a PDF that is one section of a procedure (`slice`), and identity checks strict enough that no seeded
document accepts another's text.

The Legislature's Administrative Code and Code of Alabama sites serve a JavaScript shell with no text, so
Alabama's rule and statute are stubs and nothing here reads them.

The portal reader is the shared one (`src/dol_portal.py`, issue #87), with Alabama's prompt rules passed in.
"""
from __future__ import annotations

import re

from src import dol_portal
from src.ingest_common import _MONTHS, _squash, pdf_to_text


# ---- the Perkins block on the DOL WIOA State Plan Portal -----------------------------------------------

def dol_to_text(raw: bytes) -> str:
    """One node of a plan on the WIOA State Plan Portal (the shared reader, `src.dol_portal`): the plan and section
    names and the node's heading the page prints above it, then the state's own narrative. The federal Plan Guide's
    prompt (`div.plan-description`) is left out (docs/spec.md, Perkins plans 2), and so is any paragraph or list
    item of the narrative that repeats it. Alabama typed the prompt's sub-item letters inline (`single_letter_words`
    off, so one-letter words are not compared) and a paragraph may begin with the prompt and go on with Alabama's own
    words: the run is cut and the rest kept (`cut_lead`)."""
    return dol_portal.portal_to_text(raw, dol_portal.OverlapPrompt(cut_lead=True))


# ---- a PDF that is one section of a procedure ----------------------------------------------------------

def _title_block(text: str) -> list[str]:
    """The first run of non-blank lines of a PDF's text (its title lines), stripped: the page centres them."""
    lines = text.splitlines()
    first = next((i for i, l in enumerate(lines) if l.strip()), None)
    if first is None:
        return []
    block = []
    for l in lines[first:]:
        if not l.strip():
            break
        block.append(l.strip())
    return block


_ITEM_NUMBER = re.compile(r"^\d+\.\s+")


def _label(line: str) -> str:
    """A line without the item number a numbered heading has, stripped."""
    return _ITEM_NUMBER.sub("", line.strip())


def _find_line(lines: list[str], label: str, after: int = -1) -> int | None:
    """The first line after `after` that is the label alone, else the first that begins with it: a chart's
    heading (`Associate in Applied Science (AAS) Degree`) is told from a definition (`... Degree: An undergraduate
    award`) that begins with the same words by the colon the label leaves out or keeps."""
    rest = range(after + 1, len(lines))
    for same in (lambda l: _label(l) == label, lambda l: _label(l).startswith(label)):
        if (i := next((i for i in rest if same(lines[i])), None)) is not None:
            return i
    return None


def slice_pdf(text: str, start: str, end_before: str) -> str:
    """A Chancellor's procedure's title lines, a blank line, then the lines from the first line that is `start`
    (else begins with it) to the line before the first later line that is `end_before` (else begins with it); a
    numbered heading's number is not part of its label. A start or an end that is not on the page is an error: the cut would be a guess."""
    lines = text.splitlines()
    first = _find_line(lines, start)
    if first is None:
        raise ValueError(f"the slice's start {start!r} begins no line of the PDF (the layout changed, or the slice is wrong)")
    stop = _find_line(lines, end_before, first)
    if stop is None:
        raise ValueError(f"the slice's end {end_before!r} begins no line after {start!r}: the slice would be a guess")
    cut = [l.rstrip() for l in lines[first:stop]]
    while cut and not cut[-1]:
        cut.pop()
    return "\n".join(_title_block(text) + [""] + cut) + "\n"


# ---- hooks (see src/states/__init__.py) -----------------------------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == "wioaplans.dol.gov":
        return dol_to_text(raw)
    if fmt == "pdf" and slice_ and doc_type == "procedure" and host == "www.accs.edu":
        return slice_pdf(pdf_to_text(raw), slice_["section_start"], slice_["section_end_before"])
    return None


_DATE = rf"(?:{_MONTHS})\s+\d{{1,2}},\s+\d{{4}}"
_REVISED = re.compile(rf"^\s*Revised ({_DATE})\s*$", flags=re.M)


def source_version(text, doc_type, fmt):
    """What a PDF prints about its own revision, as printed: a Chancellor's procedure's date above its title line
    (`June 10, 2024`), or the `Revised <date>` line every page of an ALSDE guide carries when they all agree."""
    if fmt != "pdf":
        return None
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if len(lines) > 1 and re.fullmatch(_DATE, lines[0]) and lines[1].startswith("CHANCELLOR"):
        return lines[0]
    if len(dates := {m.group(1) for m in _REVISED.finditer(text)}) == 1:
        return f"Revised {dates.pop()}"
    return None


_HEAD_LINES = 60       # the cover, heading or title block: a document that only mentions another's title later is not it


def _refuse(src, what_is, why):
    raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {why}")


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan name the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: Alabama PYs 2026-2027 (Mod)')")
    lines = [_squash(l) for l in text.splitlines()]
    letter = src["title"][:1]
    needs = [("plan", _squash(src["identity_text"])),
             ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {letter.lower()}."),
             ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            _refuse(src, what_is, f"it does not print the {what} line {line!r}")


def _check_heading(src, text, what_is):
    """A policy, procedure, resolution or Course of Study is the cited one when its identity phrase (else its title)
    is printed in the first lines of the file."""
    want = src.get("identity_text") or src["title"]
    first = "\n".join([l for l in text.splitlines() if l.strip()][:_HEAD_LINES])
    if _squash(want) not in _squash(first):
        _refuse(src, what_is, f"{want!r} does not appear in the first {_HEAD_LINES} lines of its text")


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan":
        _check_dol(src, text, what_is)
        return True
    if src["doc_type"] in ("policy", "procedure") and (src.get("format") or "pdf") == "pdf":
        _check_heading(src, text, what_is)
        return True
    return False


# ---- curator notes --------------------------------------------------------------------------------

def notes(src, fmt, text):
    if fmt == "html" and src["url"].split("/")[2] == "wioaplans.dol.gov":
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
                "prints, then the state's narrative (the node's current answer), one line per paragraph, list item "
                "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal prints "
                "apart from the answer, is left out, and so is each paragraph or list item of the narrative that repeats it "
                "(Alabama pasted many of the prompts into its answer, with its own item numbers and sub-item letters): a block "
                "whose words, ignoring case, punctuation, a leading item number and any one-letter word, are a run of the "
                "prompt, or all but a word or two of one of the prompt's own blocks (a change of up to two words in a row inside "
                "the run, such as a footnote mark's digit, is tolerated). A paragraph that begins with a run of twelve or more of "
                "the prompt's words and goes on with the state's own has the run cut and the state's own words kept whole. Images are written as [Image: alternative text].")
    return None


def extra_notes(src, fmt, text, eff, version):
    out = ""
    if src.get("slice"):
        sl = src["slice"]
        out += (f" The file is a whole Chancellor's procedure; this document is its title lines (as the page centres them, "
                f"stripped) and the lines from the first line that is '{sl['section_start']}' (else begins with it) to the line "
                f"before the first later line that is '{sl['section_end_before']}' (else begins with it); a numbered "
                f"heading's number is not part of its label.")
    if src.get("id") == "al-perkins-operational-handbook" and 34 in (src.get("no_text_pages") or ()):
        out += (" Page 34 is a screenshot of the student information system's declared-program screen; the one-sentence "
                "caption under it is set in the image, not in the text layer, so it is not transcribed.")
    return out
