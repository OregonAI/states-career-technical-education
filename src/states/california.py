"""California: the Commission on Teacher Credentialing's credential leaflets (html), and the identity and printed
dates of the PDFs the California Community Colleges Chancellor's Office and the Department of Education publish.
PDFs are the shared reader's (`ingest_common`), Word files the toolkit's (`corpus_toolkit.docx_to_text`).
Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re
from html.parser import HTMLParser

_LAST_UPDATED = "Last Updated:"
_HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}


def _squash(parts) -> str:
    return " ".join("".join(parts).replace("\xa0", " ").split())


class _Article(HTMLParser):
    """The text of the page's `<article>`, one line per heading, paragraph and list item."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_article = False
        self.done = False
        self.lists: list[list] = []          # [kind, count] per open list
        self.buf: list[str] = []
        self.marker = ""                     # the open block's list marker, with its indent
        self.lines: list[str] = []
        self.cells: list[str] | None = None  # the open table row's cells

    def _flush(self):
        text = _squash(self.buf)
        if text:
            self.lines.append(self.marker + text)
            self.done = self.done or text.startswith(_LAST_UPDATED)   # the page's own text ends here; the footer follows
        self.buf, self.marker = [], ""

    def handle_starttag(self, tag, attrs):
        if tag == "article":
            self.in_article = True
        elif not self.in_article or self.done:
            return
        elif tag == "br":
            self.buf.append(" ")
        elif tag in ("ol", "ul"):
            self._flush()
            self.lists.append([tag, 0])
        elif tag == "li":
            self._flush()
            kind = self.lists[-1]
            kind[1] += 1
            self.marker = "  " * (len(self.lists) - 1) + (f"{kind[1]}. " if kind[0] == "ol" else "- ")
        elif tag in _HEADINGS or tag == "p":
            self._flush()
        elif tag == "tr":
            self._flush()
            self.cells = []

    def handle_endtag(self, tag):
        if tag == "article":
            self.in_article = False
        elif not self.in_article or self.done:
            return
        elif tag in ("ol", "ul"):
            self._flush()
            self.lists.pop()
        elif tag in ("th", "td") and self.cells is not None:
            self.cells.append(_squash(self.buf))
            self.buf = []
        elif tag == "tr" and self.cells is not None:
            self.buf = [" | ".join(self.cells)]
            self.cells = None
            self._flush()
        elif tag in _HEADINGS or tag in ("p", "li"):
            self._flush()

    def handle_data(self, data):
        if self.in_article and not self.done:
            self.buf.append(data)


def ctc_leaflet_to_text(raw: bytes) -> str:
    """A leaflet's article, from its title (the `<h1>`) to the `Last Updated:` line the page prints at its end.
    A page whose article has no such line is refused: it is a challenge page, another page or a changed layout,
    and its footer would otherwise be committed as the instrument."""
    p = _Article()
    p.feed(raw.decode("utf-8"))
    if not p.done:
        raise ValueError(f"the page is not a leaflet: its article does not end with a {_LAST_UPDATED!r} line "
                         f"(a challenge page, a changed layout, or another page)")
    return "\n".join(p.lines) + "\n"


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
