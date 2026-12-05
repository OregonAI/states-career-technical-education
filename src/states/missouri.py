"""Missouri: the Revisor of Missouri's section pages of the Revised Statutes of Missouri (RSMo). Every other Missouri
source in the seed list is a PDF (read whole by the shared reader in `ingest_common`) or a stub. Hooks are described
in src/states/__init__.py."""
from __future__ import annotations

import re

from src import html_reader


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


def check_identity(src, text, what_is):
    if src["doc_type"] == "statute":
        return _check_statute(src, text, what_is)
    return False


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute":
        return statute_html_to_text(raw)
    return None


def notes(src, fmt, text):
    if src["doc_type"] == "statute":
        return ("Text taken from the section text block of the Revisor's page (the section's heading paragraph, its "
                "subdivisions and the history footnote that follows the separator line), one line per paragraph. The "
                "page's menus, search form, version table and footer are not read, and neither is the banner above "
                "the text that prints the version's effective date. The separator line is two soft hyphens "
                "followed by eight hyphens: the soft hyphens are dropped and the line stays as \"--------\". The seed url is the bookmark link the section's own page prints for it.")
    return None


# The Perkins IV plan's budget table and Appendices D to I (signed certifications and assurances) are pictures:
# the text layer holds only their page numbers, so the PDF check cannot list them as pages without text.
_PLAN_IMAGE_PAGES = (75, 134, 136, 138, 139, 141, 143, 145)


def extra_notes(src, fmt, text, eff, version):
    if src["id"] == "mo-state-plan-career-education":
        return (f" Pages {', '.join(str(n) for n in _PLAN_IMAGE_PAGES)} of the PDF are images (the Part B budget table "
                "and Appendices D to I, the signed certifications and assurances): the text layer holds only their page "
                "numbers, so this text lacks them. The cover prints a 6-year full plan for FY 2007 to FY 2013 under "
                "the Perkins IV Plan Guide, whose prompts the text keeps.")
    return ""
