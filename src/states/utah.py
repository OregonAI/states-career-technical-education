"""Utah: the Utah State Board of Education's rule pages, the DOL WIOA State Plan Portal's Perkins blocks, and the
Utah Code's section and part PDFs (the Legislature's own, read whole by the shared PDF reader), with their identity
checks. Hooks are described in src/states/__init__.py. Word files are the toolkit's and PDFs the shared reader's
(`ingest_common`); the portal reader is the shared one (`src/dol_portal.py`) and the HTML tree reader is the shared one
(`corpus_toolkit.html_reader`). This module holds only what is particular to Utah's pages."""
from __future__ import annotations

import re

from src import dol_portal
from corpus_toolkit.html_reader import find, parse, render


# ---- USBE rule pages -----------------------------------------------------------------------------

def usbe_rule_to_text(raw: bytes) -> str:
    """A USBE rule page: the rule text (`td[data-name=content-one]` in the first tab panel), one line per paragraph.
    The sidebar beside it (`content-two`: contacts, related rules, federal law), the History and About tabs, and the
    site menus and footer are not the rule."""
    region = find(parse(raw), lambda n: n.attrs.get("data-name") == "content-one")
    if region is None:
        raise ValueError("the page has no rule text (td content-one): not a USBE rule page, or its layout changed")
    return "\n".join(render(region)) + "\n"


def slice_rule(text: str, start: str, end_before: str) -> str:
    """One section of a rule: the page's two title lines, the lines from the one line that begins with `start` to
    the line before the first later line that begins with `end_before`, and the authority lines that close every
    rule (from the line that begins `KEY:`). A rule's last section ends before `KEY:`."""
    lines = text.splitlines()
    first = [i for i, l in enumerate(lines) if l.startswith(start)]
    if len(first) != 1:
        raise ValueError(f"{start!r} begins {len(first)} lines of the page (the layout changed, or the slice is wrong)")
    stop = next((i for i in range(first[0] + 1, len(lines)) if lines[i].startswith(end_before)), None)
    if stop is None:
        raise ValueError(f"{end_before!r} does not begin a line after {start!r}: the slice would be a guess")
    keys = [i for i, l in enumerate(lines) if l.startswith("KEY:")]
    if len(keys) != 1 or keys[0] < stop:
        raise ValueError("the page has no single KEY: line after the cut (the layout changed)")
    return "\n".join(lines[:2] + lines[first[0]:stop] + lines[keys[0]:]) + "\n"


# ---- the Perkins block on the DOL WIOA State Plan Portal -----------------------------------------------

def portal_to_text(raw: bytes) -> str:
    """One node of Utah's plan on the portal (the shared reader, `src.dol_portal`): the plan and section names, the
    node's heading and the state's own narrative. The Plan Guide's prompt (`div.plan-description`) is printed by the
    portal apart from the answer and is not read. No prompt rule is passed in: Utah's block a prints its own list of
    required stakeholders ("Required Stakeholder Consultation") whose items repeat the Guide's Text Box 1, and the
    shared overlap rule would drop four of its nine items and leave a list that looks complete."""
    return dol_portal.portal_to_text(raw)


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "rule":
        text = usbe_rule_to_text(raw)
        if slice_:
            return slice_rule(text, slice_["section_start"], slice_["section_end_before"])
        return text
    if fmt == "html" and doc_type == "perkins_plan":
        return portal_to_text(raw)
    return None


_EFFECTIVE_LINE = re.compile(r"^\s*(Effective \d{1,2}/\d{1,2}/\d{4})\s*$")


def source_version(text, doc_type, fmt):
    """The Legislature's PDF of a section or part prints `Effective M/D/YYYY` as the line after its `Utah Code` head
    line. It is kept as printed (spec, Corpus rules 7). The shared `effective_date` never reads a statute's date as
    an effective date on purpose, so the entry's `effective_date` stays empty."""
    if doc_type != "statute" or fmt != "pdf":
        return None
    head = [l for l in text.splitlines()[:6] if l.strip()]
    if len(head) > 1 and head[0].strip() == "Utah Code" and (m := _EFFECTIVE_LINE.match(head[1])):
        return m.group(1)
    return None


def notes(src, fmt, text):
    if fmt != "html":
        return None
    host = (src.get("url") or "").split("/")[2:3]
    if src["doc_type"] == "rule":
        return ("Text taken from the rule text panel of the Board's rule page (the `content-one` block of the first tab), one line "
                "per paragraph; spacing and non-breaking spaces removed. The sidebar beside it (contacts, related rules, "
                "related federal law), the History and About this Rule tabs and the site menus and footer are not read.")
    if src["doc_type"] == "perkins_plan" and host == ["wioaplans.dol.gov"]:
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page prints, "
                "then the state's narrative (the node's current answer), one line per paragraph, list item ('- ' or 'n. ') and "
                "table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal prints apart from the answer, "
                "is left out. The shared rule that also drops a paragraph or list item of the answer that repeats the prompt is not "
                "applied: Utah's block a types its own list under 'Required Stakeholder Consultation' whose items repeat the Guide's "
                "Text Box 1, and that rule drops four of the nine items. Images are written as [Image: alternative text].")
    return None


def extra_notes(src, fmt, text, eff, version):
    """A portal block's pictures (charts, maps and tables the state pasted as images) carry words the text does not:
    say how many there are and what each is called."""
    if fmt == "html" and src["doc_type"] == "rule" and src.get("slice"):
        sl = src["slice"]
        end = ("to the end of the rule's last section" if sl["section_end_before"].startswith("KEY:")
               else f"to the line before the first printed '{sl['section_end_before']}'")
        return (f" The Board's page holds the whole rule; this document is {src['citation']}, the page's two title lines, the lines "
                f"from the first printed '{sl['section_start']}' {end}, and the authority lines that close the rule "
                "(KEY, Date of Last Change, Notice of Continuation, Authorizing and Implemented or Interpreted Law). "
                "The rest of the rule is general education law (spec, Out) and is not mirrored.")
    if fmt == "html" and src["doc_type"] == "perkins_plan":
        pictures = [line[len("[Image: "):-1] for line in text.splitlines() if line.startswith("[Image: ") and line.endswith("]")]
        if pictures:
            many = f"{len(pictures)} picture{'s' if len(pictures) > 1 else ''}"
            return (f" The block holds {many}, not transcribed (the text carries only the alternative text the portal prints): "
                    + "; ".join(pictures) + ".")
    return ""
