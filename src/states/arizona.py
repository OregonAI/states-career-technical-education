"""Arizona: the Legislature's per-section pages of the Arizona Revised Statutes (azleg.gov/ars/<title>/<number>.htm), their
identity checks and the one section slice. Arizona's Perkins plan, its State Board of Education rules and its board pages are
on hosts that refuse the Fetcher (Cloudflare challenge), so they are stubs or left out and have no hook here. Hooks are
described in src/states/__init__.py."""
from __future__ import annotations

import re

from src import html_reader


_SECTION_NUMBER = re.compile(r"\d+-\d+(?:\.\d+)?\s*\.?")


def _starts_with_green_section_number(paragraph) -> bool:
    """The Legislature prints a section's number in green, first in its heading paragraph."""
    first = next((c for c in paragraph.children if not (isinstance(c, str) and not c.strip())), None)
    return (isinstance(first, html_reader.Node) and first.tag == "font" and (first.attrs.get("color") or "").upper() == "GREEN"
            and _SECTION_NUMBER.fullmatch(first.text()) is not None)


def azleg_html_to_text(raw: bytes) -> str:
    """The section's heading line and one line per `<p>` paragraph of the page, read by the shared tree reader."""
    paragraphs = html_reader.find_all(html_reader.parse(raw), lambda n: n.tag == "p")
    if not paragraphs or not _starts_with_green_section_number(paragraphs[0]):
        raise ValueError("Arizona page has no section heading (the Legislature's green section number): the page "
                         "layout changed or it is not a section page")
    lines = [" ".join(" ".join(html_reader.render(p)).split()) for p in paragraphs]
    return "\n".join(line for line in lines if line) + "\n"


_CITE = re.compile(r"A\.R\.S\. (\d+-\d+(?:\.\d+)?)((?:\([A-Za-z0-9]+\))*)")
_PRINTED = re.compile(r"(\d+-\d+(?:\.\d+)?)\s*\.")


def check_identity(src, text, what_is):
    """The page's heading line prints the section's number: it is the number the citation names (a whole-number
    match, not a prefix). The shared check then needs the seed title in the text."""
    if src["doc_type"] != "statute":
        return False
    m = _CITE.fullmatch(src["citation"])
    if not m:
        raise ValueError(f"{src['id']}: {src['citation']!r} is not a citation of the form A.R.S. <number> "
                         f"(optionally with subsection parentheses): the section number would go unchecked")
    first = text.splitlines()[0] if text.strip() else ""
    printed = _PRINTED.match(first)
    if not printed or printed.group(1) != m.group(1):
        raise ValueError(f"{src['id']}: {what_is} is not A.R.S. {m.group(1)}: it prints section "
                         f"{printed.group(1) if printed else repr(first[:40])}")
    return False


_ROMAN = {"ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"}


def _levels(lines: list[str]) -> list[int | None]:
    """The outline depth of each paragraph from its printed marker: 1 `A.`, 2 `1.`, 3 `(a)`, 4 `(i)`; None when it prints
    none. A bare `(i)` is the letter after `(h)` and a roman numeral otherwise."""
    out: list[int | None] = []
    last_letter = ""
    for l in lines:
        m = re.match(r"\(([a-z]+)\)", l)
        if re.match(r"[A-Z]\.\s", l):
            out.append(1)
        elif re.match(r"\d+\.\s", l):
            out.append(2)
        elif m:
            roman = m.group(1) in _ROMAN or (m.group(1) == "i" and last_letter != "h")
            out.append(4 if roman else 3)
            if not roman:
                last_letter = m.group(1)
        else:
            out.append(None)
    return out


def azleg_slice(text: str, slice_: dict) -> str:
    """A cut of a section for its CTE paragraphs: the heading line, the nearest paragraph above the cut that ends in a
    colon and sits at a shallower outline level than the cut's first paragraph (the list's lead-in, so the paragraphs keep
    their subject; a sibling or deeper colon line is not one), and the paragraphs from the one that opens with
    `section_start` to the one before the first that opens with `section_end_before`."""
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if i and l.startswith(slice_["section_start"])), None)
    if start is None:
        raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the page")
    stop = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(slice_["section_end_before"])), None)
    if stop is None:
        raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section start "
                         f"{slice_['section_start']!r}")
    levels = _levels(lines)
    lead = next((lines[i] for i in range(start - 1, 0, -1) if lines[i].endswith(":")
                 and (levels[start] is None or levels[i] is None or levels[i] < levels[start])), None)
    return "\n".join([lines[0]] + ([lead] if lead else []) + lines[start:stop]) + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute":
        text = azleg_html_to_text(raw)
        return azleg_slice(text, slice_) if slice_ else text
    return None


def notes(src, fmt, text):
    base = ("Text read from the Legislature's section page (azleg.gov/ars/<title>/<number>.htm): the section's heading and "
            "one line per paragraph of the page, with markup removed, character references decoded and runs of white space "
            "(including non-breaking spaces) collapsed to one space. The page's head (title, creation date, author) is not "
            "text of the law; a statute carries no effective date here, because the page prints none of its own.")
    if sl := src.get("slice"):
        base += (f" A cut of the section: the paragraphs from the one opening '{sl['section_start']}' up to the one opening "
                 f"'{sl['section_end_before']}' (not included), with the section's heading and the lead-in paragraph above "
                 f"the cut (the nearest that ends in a colon at a shallower outline level), so the paragraph keeps its subject.")
    return base
