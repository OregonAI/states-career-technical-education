"""Georgia: the U.S. Department of Labor WIOA State Plan Portal's Perkins blocks of the combined plan 'Georgia PYs
2024-2027', and the Georgia Secretary of State's Rules and Regulations site (rules.sos.ga.gov), with their identity
checks. Hooks are described in src/states/__init__.py. PDFs are read by the shared reader
(`ingest_common.pdf_to_text`); this module adds what only Georgia's sources need: the portal reader, the rules reader
(a subject page, or one rule or paragraph of it cut by `slice`) and identity checks strict enough that no seeded
document accepts another's text.

The portal reader is the shared one (`src/dol_portal.py`, issue #87), and so is the HTML tree reader
(`src/html_reader.py`) the rules reader builds on.

The statute site (Lexis) and the TCSG policy manual (Confluence) serve a JavaScript application with no text, so
Georgia's statutes and TCSG policies are stubs and nothing here reads them.
"""
from __future__ import annotations

import re

from src import dol_portal
from src.html_reader import BLOCK, SKIP, TABLE_PARTS, Node, find, parse
from src.ingest_common import _squash


# ---- the Perkins block on the DOL WIOA State Plan Portal -----------------------------------------------

def dol_to_text(raw: bytes) -> str:
    """One node of a plan on the WIOA State Plan Portal (the shared reader, `src.dol_portal`): the plan and section
    names and the node's heading the page prints above it, then the state's own narrative. The federal Plan Guide's
    prompt (`div.plan-description`) is left out (docs/spec.md, Perkins plans 2), and so is any paragraph or list item
    of the narrative that repeats it; a pasted prompt run at the head of a paragraph is cut and Georgia's words kept.
    Georgia typed the prompt's sub-item letters inline, so one-letter words are not compared."""
    return dol_portal.portal_to_text(raw, dol_portal.OverlapPrompt(cut_lead=True))


# ---- Rules and Regulations of the State of Georgia (rules.sos.ga.gov) ------------------------------------

_HEADINGS = {"h1", "h2", "h3"}


def _is_marker_table(t: Node) -> bool:
    """The site lays a rule out as one table per item: a narrow first cell holding the item's number (`(1)`, `a.`) and a
    second cell holding its text and the tables of its sub-items. Any other table is the rule's own data."""
    rows = [tr for part in t.children if isinstance(part, Node)
            for tr in ([part] if part.tag == "tr" else part.children if part.tag in TABLE_PARTS else [])
            if isinstance(tr, Node) and tr.tag == "tr"]
    return bool(rows) and all(
        len(cells := [c for c in tr.children if isinstance(c, Node) and c.tag in ("td", "th")]) == 2
        and cells[0].attrs.get("width") == "1%" for tr in rows)


def _rule_lines(node, depth: int) -> list[tuple[int, str, str]]:
    """(depth, text, kind) lines of a node: kind is "head" for a heading, "row" for an item of a rule's layout or
    data table and "text" for running text. An item's number is written in front of the first line of its text."""
    out: list[tuple[int, str, str]] = []
    buf: list[str] = []

    def flush():
        text = " ".join("".join(buf).split())
        buf.clear()
        if text:
            out.append((depth, text, "text"))

    def table(t):
        flush()
        marker = _is_marker_table(t)
        for part in t.children:
            if not isinstance(part, Node):
                continue
            for tr in ([part] if part.tag == "tr" else part.children if part.tag in TABLE_PARTS else []):
                if not isinstance(tr, Node) or tr.tag != "tr":
                    continue
                cells = [c for c in tr.children if isinstance(c, Node) and c.tag in ("td", "th")]
                if marker:
                    label = cells[0].text()
                    inner = _rule_lines(cells[1], depth + 1)
                    if inner and inner[0][2] == "text" and inner[0][0] == depth + 1:
                        out.append((depth, f"{label} {inner[0][1]}", "row"))
                        out.extend(inner[1:])
                    else:
                        out.append((depth, label, "row"))
                        out.extend(inner)
                else:
                    out.append((depth, " | ".join(c.text() for c in cells), "row"))

    def walk(n):
        for c in n.children:
            if isinstance(c, str):
                buf.append(c)
            elif c.tag in SKIP:
                continue
            elif c.tag == "table":
                table(c)
            elif c.tag in _HEADINGS:
                flush()
                if text := c.text():
                    out.append((depth, text, "head"))
            elif c.tag == "br" or c.tag in BLOCK | {"ul", "ol", "li"}:
                flush()
                walk(c)
                flush()
            else:                                          # a, b, i, span, ...: running text, spaced as printed
                walk(c)

    walk(node)
    flush()
    return out


def _begins(line: str, marker: str) -> bool:
    return line.strip().startswith(marker)


def rules_to_text(raw: bytes, slice_: dict | None = None) -> str:
    """A subject page (or chapter page) of the Rules and Regulations of the State of Georgia as the page prints it:
    its heading, then each rule's heading and items, an item's sub-items indented under it. The page's table of
    contents (`div#toc`, after the rules) is left out. With a slice, the subject heading, the heading of the rule the
    cut is in (unless the cut starts at it), then the lines from the first line that begins with `section_start` up to
    the first later line that begins with `section_end_before`, without their common indent."""
    doc = find(parse(raw), lambda n: n.attrs.get("id") == "doc-content")
    if doc is None:
        raise ValueError("the page has no rules content (div#doc-content): not a Rules and Regulations page, or its layout changed")
    lines = _rule_lines(doc, 0)
    if slice_:
        first = next((i for i, l in enumerate(lines) if _begins(l[1], slice_["section_start"])), None)
        if first is None:
            raise ValueError(f"the slice's start {slice_['section_start']!r} begins no line of the page (the layout changed, or the slice is wrong)")
        stop = next((i for i in range(first + 1, len(lines)) if _begins(lines[i][1], slice_["section_end_before"])), None)
        if stop is None:
            raise ValueError(f"the slice's end {slice_['section_end_before']!r} begins no line after {slice_['section_start']!r}: the slice would be a guess")
        cut = lines[first:stop]
        indent = min(d for d, _, _ in cut)
        cut = [(d - indent, t, k) for d, t, k in cut]
        head = [l for l in lines[:first] if l[2] == "head"]
        context = [head[0]] if head else []
        if lines[first][2] != "head" and (rule := [l for l in head if l[1].startswith("Rule ")]):
            context.append(rule[-1])
        lines = [(0, t, k) for _, t, k in context] + cut
    return "\n".join("  " * d + t for d, t, _ in lines) + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == "wioaplans.dol.gov":
        return dol_to_text(raw)
    if fmt == "html" and host == "rules.sos.ga.gov":
        return rules_to_text(raw, slice_)
    return None


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan name the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: Georgia PYs 2024-2027')")
    lines = [_squash(l) for l in text.splitlines()]
    letter = src["title"][:1]
    needs = [("plan", _squash(src["identity_text"])),
             ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {letter.lower()}."),
             ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: it does not print the {what} line {line!r}")


def _check_rules(src, text, what_is):
    """A rules page is the cited one when the heading line it prints for the subject (or rule) is the seed entry's
    `identity_text` (else its title), as a whole line: a title only mentioned inside a rule is not its heading."""
    want = _squash(src.get("identity_text") or src["title"])
    if want not in [_squash(l) for l in text.splitlines()]:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {want!r} is not a heading line of its text")


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan":
        _check_dol(src, text, what_is)
        return True
    if src["doc_type"] == "rule" and src["format"] == "html":
        _check_rules(src, text, what_is)
        return True
    return False


# ---- curator notes --------------------------------------------------------------------------------

def notes(src, fmt, text):
    host = src["url"].split("/")[2]
    if fmt == "html" and host == "wioaplans.dol.gov":
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
                "prints, then the state's narrative (the node's current answer), one line per paragraph, list item "
                "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal prints "
                "apart from the answer, is left out, and so is each paragraph or list item of the narrative that repeats it "
                "(Georgia pasted many of the prompts, and the statutory text boxes, into its answer, with its own item numbers "
                "and sub-item letters): a block whose words, ignoring case, punctuation, a leading item number and any one-letter "
                "word, are a run of the prompt, or all but a word or two of one of the prompt's own blocks (a change of up to two "
                "words in a row inside the run, such as a footnote mark's digit, is tolerated). A paragraph that begins with a run of "
                "twelve or more of the prompt's words and goes on with the state's own has the run cut and the state's own words kept "
                "whole. Images are written as [Image: alternative text].")
    if fmt == "html" and host == "rules.sos.ga.gov":
        read = ("Text taken from the Rules and Regulations of the State of Georgia page: the page's heading, then each rule's heading "
                "and items in page order, one line per item, with an item's number written in front of its text and its sub-items "
                "indented under it (two spaces for each level); a repealed or reserved rule is a heading alone. The page's table of "
                "contents list of rules, which the site prints after the rules, is left out.")
        if sl := src.get("slice"):
            read += (f" The document is a cut of that page: the subject (or chapter) heading, the heading of the rule the cut is in "
                     f"(when the cut does not start at it), then the lines from the first that begins {sl['section_start']!r} up to the "
                     f"first later line that begins {sl['section_end_before']!r}, with the page's own indent removed from the cut. "
                     "The cut is under the page's own subject heading and rule heading, which are the page's words.")
        return read
    return None
