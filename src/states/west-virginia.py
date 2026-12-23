"""West Virginia: the CTCS Workforce Pell page's main content (HTML read by the shared `html_reader`), and the notes
for it. The Council's rule is one whole PDF, read by the shared reader (`ingest_common`). Hooks are described in
src/states/__init__.py."""
from __future__ import annotations

from corpus_toolkit import html_reader


def _is_inquiry_form(node) -> bool:
    return "gform_wrapper" in node.classes


def workforce_pell_html_to_text(raw: bytes) -> str:
    """The page's <main> element, one line per block as `html_reader.render` prints it, without the Gravity Forms
    inquiry form that closes it (a form for institutions to write to the Council, not the page's content). The
    site's menus, the footer of employer logos and the scripts around it are outside <main>."""
    main = html_reader.find(html_reader.parse(raw), lambda n: n.tag == "main")
    if main is None:
        raise ValueError("West Virginia page has no main content: the page layout changed or it is not the "
                         "Workforce Pell page")
    return "\n".join(html_reader.render(main, skip=_is_inquiry_form)) + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "procedure" and host == "wvctcs.edu":
        return workforce_pell_html_to_text(raw)
    return None


def notes(src, fmt, text):
    if src["doc_type"] == "procedure":
        return ("Text taken from the page's main content, one line per paragraph, heading and list item (the site's menus "
                "and footer are not read). The Gravity Forms inquiry form that closes the page (\"Workforce Pell Inquiry\": "
                "name, email and comments fields) is left out: it is a form, not the page's text. Link targets (the "
                "Federal Register notice and the Federal Student Aid announcement under Resources) and pictures are not in "
                "the text; the link texts are.")
    return None
