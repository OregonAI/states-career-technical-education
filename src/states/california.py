"""California: the Commission on Teacher Credentialing's credential leaflets (html), and the identity and printed
dates of the PDFs the California Community Colleges Chancellor's Office and the Department of Education publish.
PDFs are the shared reader's (`ingest_common`), Word files the toolkit's (`corpus_toolkit.docx_to_text`).
Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from corpus_toolkit import html_reader as hr

_LAST_UPDATED = "Last Updated:"


def _breaks_as_spaces(node) -> None:
    """The leaflets set a line break inside a paragraph (`Reference:<br>Title 5, ...`, `under the new<br>program standards`);
    the documents have always written it as a space, so the paragraph stays one line. The shared reader would start a line."""
    node.children = [" " if isinstance(c, hr.Node) and c.tag == "br" else c for c in node.children]
    for c in node.children:
        if isinstance(c, hr.Node):
            _breaks_as_spaces(c)


def ctc_leaflet_to_text(raw: bytes) -> str:
    """A leaflet's article, from its title (the `<h1>`) to the `Last Updated:` line the page prints at its end, read by the
    shared HTML reader (`html_reader`): one line per heading, paragraph, list item and table row; pictures are not read.
    A page whose article has no such line is refused: it is a challenge page, another page or a changed layout,
    and its footer would otherwise be committed as the instrument."""
    article = hr.find(hr.parse(raw), lambda n: n.tag == "article")
    lines: list[str] = []
    if article is not None:
        _breaks_as_spaces(article)
        for line in hr.render(article, skip=lambda n: n.tag == "img"):
            lines.append(line)
            if line.startswith(_LAST_UPDATED):          # the page's own text ends here; the footer follows
                return "\n".join(lines) + "\n"
    raise ValueError(f"the page is not a leaflet: its article does not end with a {_LAST_UPDATED!r} line "
                     f"(a challenge page, a changed layout, or another page)")


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == "www.ctc.ca.gov":
        return ctc_leaflet_to_text(raw)
    return None


def notes(src, fmt, text):
    if fmt == "html":
        return ("Text read from the Commission's leaflet page (www.ctc.ca.gov): the article from the page title to the "
                "'Last Updated' line the page prints at its end, as one line per heading, paragraph and list item "
                "(a numbered list is numbered as the page numbers it, a bulleted one is dashed, a nested list is "
                "indented two spaces) and per table row (a row's cells are joined by ' | '). The site's navigation, "
                "breadcrumb and footer are not read, nor are pictures, and the addresses of links are not kept, only "
                "their text.")
    return None


_LAST_UPDATED_LINE = re.compile(r"^Last Updated:.*$", re.M)


_ADOPTED = re.compile(r"^\s*(Adopted on (?:January|February|March|April|May|June|July|August|September|October|November|"
                      r"December) \d{1,2}, \d{4})\s*$", re.M)


_MEMO = re.compile(r"\A\s*MEMORANDUM\s*\n\s*((?:January|February|March|April|May|June|July|August|September|October|"
                   r"November|December) \d{1,2}, \d{4})\s*\n\s*(WED \d{2}-\d+)\b")


_COVER_LAST_UPDATED = re.compile(r"^\s*(Last Updated: (?:January|February|March|April|May|June|July|August|September|October|"
                                 r"November|December) \d{4})\s*$", re.M)


def source_version(text, doc_type, fmt):
    if fmt == "html" and (m := _LAST_UPDATED_LINE.search(text)):
        return m.group(0).strip()
    if fmt == "pdf" and (m := _ADOPTED.search(text[:2000])):       # the cover of the State Plan for CTE
        return m.group(1)
    if fmt == "pdf" and (m := _COVER_LAST_UPDATED.search(text[:2000])):   # the Project Director's Handbook
        return m.group(1)
    if fmt == "pdf" and (m := _MEMO.match(text)):                    # a Chancellor's Office memorandum
        return f"{m.group(2)}, {m.group(1)}"
    return None
