"""Nebraska: the Legislature's per-section pages of the Nebraska Revised Statutes
(nebraskalegislature.gov/laws/statutes.php?statute=<number>). The Perkins plan and Rule 47 are stubs; the other sources are
whole PDFs and Word files (the shared readers) or stubs, and need no hook here. Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from corpus_toolkit import html_reader


def statute_page_to_text(raw: bytes) -> str:
    """The section's number and heading on one line, then the statute panel's blocks as printed (paragraphs, the
    Source history, cross references)."""
    panel = html_reader.find(html_reader.parse(raw), lambda n: n.tag == "div" and "statute" in n.classes)
    if panel is None:
        raise ValueError("Nebraska page has no statute panel (div class 'statute'): the page layout changed or it is "
                         "not a section page")
    number = html_reader.find(panel, lambda n: n.tag == "h2")
    title = html_reader.find(panel, lambda n: n.tag == "h3")
    head = " ".join(f"{number.text()} {title.text()}".split())
    rest = [c for c in panel.children if c is not number and c is not title]
    holder = html_reader.Node("div", {})
    holder.children = rest
    return "\n".join([head] + html_reader.render(holder)) + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute":
        return statute_page_to_text(raw)
    return None


_CITE = re.compile(r"Nebraska Revised Statute (\d+-\d+(?:,\d+)?(?:\.\d+)?)")
_PRINTED = re.compile(r"(\d+-\d+(?:,\d+)?(?:\.\d+)?)\.")


def check_identity(src, text, what_is):
    """The heading line prints the section's number: it is the number the citation names (a whole-number match, not a
    prefix), and the section is not repealed (only law in force is mirrored). The shared check then needs the seed
    title in the text."""
    if src["doc_type"] != "statute":
        return False
    m = _CITE.fullmatch(src["citation"])
    if not m:
        raise ValueError(f"{src['id']}: {src['citation']!r} is not a citation of the form 'Nebraska Revised Statute "
                         f"<number>': the section number would go unchecked")
    first = text.splitlines()[0] if text.strip() else ""
    printed = _PRINTED.match(first)
    if not printed or printed.group(1) != m.group(1):
        raise ValueError(f"{src['id']}: {what_is} is not Nebraska Revised Statute {m.group(1)}: it prints section "
                         f"{printed.group(1) if printed else repr(first[:40])}")
    if first[printed.end():].strip().startswith("Repealed"):
        raise ValueError(f"{src['id']}: Nebraska Revised Statute {m.group(1)} is repealed: only law in force is mirrored")
    return False


def notes(src, fmt, text):
    return ("Text read from the Legislature's section page (nebraskalegislature.gov/laws/statutes.php?statute=<number>): the "
            "section's number and heading on one line, then one line per paragraph, followed by the page's Source history "
            "(the session laws that enacted and amended the section, as the page lists them, and its Operative Date where "
            "it prints one) and any cross references, with markup removed and runs of white space collapsed to one space. "
            "The page's navigation, search forms, links to other sections and footer are not text of the law. A statute "
            "carries no effective date here, because a Nebraska section page prints a list of enacting acts and operative "
            "dates, not one effective date for the section.")
