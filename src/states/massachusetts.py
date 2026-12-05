"""Massachusetts: DESE's page of 603 CMR 4.00 and the Perkins V state plan (a Word file, the toolkit's reader).
The HTML tree is the shared reader's (`html_reader`); this module holds only what DESE's pages print differently.
Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re
import urllib.parse

from src import html_reader as hr
from src.ingest_common import _squash, restored_note
from src.states import UNHANDLED


def _class_has(node, name: str) -> bool:
    return name in node.classes


def _main_column(raw: bytes):
    """DESE's template: the page's own content is the `col-md-9` column of `<main>`; the menus, the side navigation, the
    header and the footer are around it."""
    root = hr.parse(raw)
    main = hr.find(root, lambda n: n.tag == "main")
    col = hr.find(main, lambda n: n.tag == "div" and (_class_has(n, "col-md-9") or _class_has(n, "col-lg-9"))) if main is not None else None
    if col is None:
        raise ValueError("Massachusetts DESE page has no main content column: the page layout changed or it is not a "
                         "DESE page")
    return col


def _plain_lists(node) -> None:
    """A list whose class is `list-none` or `list-unstyled` prints its own labels ((a), (b), or a section number) in
    the item text: it is rendered as paragraphs, so the reader adds no marker of its own."""
    for c in node.children:
        if hasattr(c, "children"):
            if c.tag in ("ol", "ul") and (_class_has(c, "list-none") or _class_has(c, "list-unstyled")):
                c.tag = "div"
                for li in c.children:
                    if hasattr(li, "tag") and li.tag == "li":
                        li.tag = "div"
            _plain_lists(c)


def _hidden_from_view(n) -> bool:
    """DESE sets an abbreviation's expansion in a screen-reader-only span before the `<abbr>`: the page shows the
    abbreviation alone, and that is what is read."""
    return n.tag == "span" and bool({"visually-hidden", "sr-only"} & n.classes)


def _is_regulation_furniture(n) -> bool:
    if n.tag in ("meta", "hr") or _hidden_from_view(n):
        return True
    if n.tag == "p" and n.text().startswith("Disclaimer"):
        return True
    if n.tag == "p" and n.attrs.get("id") == "last-updated-date":
        return True
    if n.tag in ("li", "div") and n.text() == "View All Sections":      # the page's own link, not a section
        return True
    return False


def _is_page_furniture(n) -> bool:
    return n.tag in ("meta", "hr") or _hidden_from_view(n)


def cmr_html_to_text(raw: bytes) -> str:
    col = _main_column(raw)
    _plain_lists(col)
    return "\n".join(hr.render(col, skip=_is_regulation_furniture)) + "\n"


def page_html_to_text(raw: bytes) -> str:
    """A DESE page: its title and content, and the `Last Updated:` line the page prints for itself."""
    col = _main_column(raw)
    _plain_lists(col)
    return "\n".join(hr.render(col, skip=_is_page_furniture)) + "\n"


# ---- the Legislature's General Laws pages ---------------------------------------------------------

def _law_heading(raw: bytes):
    """The page's heading (`<h2 id="skipTo">`): `Section 1F: <small>title</small>` or `Chapter 74: <small>title</small>`;
    and the node that holds it, whose later children are the section's paragraphs or the chapter's list of sections."""
    root = hr.parse(raw)
    h2 = hr.find(root, lambda n: n.tag == "h2" and n.attrs.get("id") == "skipTo")
    if h2 is None:
        raise ValueError("Massachusetts General Laws page has no section or chapter heading: the page layout changed or it "
                         "is not a General Laws page")
    parent = hr.find(root, lambda n: h2 in n.children)
    return h2, parent


def law_section_lines(raw: bytes) -> list[str]:
    """One line for the heading, then one per paragraph of the section."""
    h2, parent = _law_heading(raw)
    lines = hr.render(h2)
    after = parent.children[parent.children.index(h2) + 1:]
    holder = hr.Node("div", {})
    holder.children = after
    return lines + hr.render(holder)


_RECORD = "<!-- ma-record: {url} -->\n"
_RECORD_SPLIT = re.compile(rb"(?m)^<!-- ma-record: (\S+) -->\n")
_CHAPTER_URL = re.compile(r"/Laws/GeneralLaws/Part[IVX]+/Title[IVXL]+/Chapter\w+$")


def _chapter_index(raw: bytes) -> list[tuple[str, str, str]]:
    """(url path, section label, title) for each entry of the chapter's list of sections, as the page prints them."""
    root = hr.parse(raw)
    ul = hr.find(root, lambda n: n.tag == "ul" and "generalLawsList" in n.classes)
    if ul is None:
        raise ValueError("Massachusetts General Laws chapter page has no list of sections: the page layout changed")
    out = []
    for a in hr.find_all(ul, lambda n: n.tag == "a" and n.attrs.get("href")):
        label = hr.find(a, lambda n: "section" in n.classes)
        title = hr.find(a, lambda n: "sectionTitle" in n.classes)
        out.append((a.attrs["href"], label.text() if label else "", title.text() if title else ""))
    return out


def snapshot(src, fetcher, dest, refetch):
    """The Legislature serves a chapter as an index page that lists its sections, each section on a page of its own. A
    chapter is one document: the index page and the page of every section it lists that is not repealed, in the listed
    order, each record behind a marker line that names its url. A repealed section's page holds only its heading, which
    the index prints, so it is not fetched. A page that is not served is an error: a shorter chapter would pass for the
    whole."""
    if not _CHAPTER_URL.search(urllib.parse.urlsplit(src["url"]).path):
        return None
    if dest.is_file() and not refetch:
        return dest.read_bytes(), False
    index = fetcher.get(src["url"]).body
    records = [(src["url"], index)]
    for href, _label, title in _chapter_index(index):
        if title.startswith("Repealed"):
            continue
        url = urllib.parse.urljoin(src["url"], href)
        records.append((url, fetcher.get(url).body))
    raw = b"\n".join(_RECORD.format(url=u).encode() + b for u, b in records) + b"\n"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)
    return raw, True


def law_chapter_lines(bundle: bytes) -> list[str]:
    """The chapter's heading, then each listed section in the index's order: its page's heading and paragraphs, or for a
    repealed section the heading the index prints."""
    parts = _RECORD_SPLIT.split(bundle)
    pages = {parts[i].decode(): parts[i + 1].rstrip(b"\n") for i in range(1, len(parts) - 1, 2)}
    index = parts[2].rstrip(b"\n")
    h2, _ = _law_heading(index)
    lines = hr.render(h2)
    base = parts[1].decode()
    for href, label, title in _chapter_index(index):
        if title.startswith("Repealed"):
            lines.append(f"{label}: {title}")
            continue
        url = urllib.parse.urljoin(base, href)
        if url not in pages:
            raise ValueError(f"the chapter bundle has no page for {url}: a section the index lists is missing")
        lines += law_section_lines(pages[url])
    return lines


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "rule":
        return cmr_html_to_text(raw)
    if fmt == "html" and doc_type in ("policy", "procedure"):
        return page_html_to_text(raw)
    if fmt == "html" and doc_type == "statute":
        lines = law_chapter_lines(raw) if raw.startswith(b"<!-- ma-record:") else law_section_lines(raw)
        return "\n".join(lines) + "\n"
    return None


_AMENDED = re.compile(r"^Most Recently [Aa]mended by the Board of Elementary and Secondary Education: .+$", flags=re.M)


_PLAN_PRINTS = ("State Name: Massachusetts",
                "Strengthening Career and Technical Education for the 21st Century Act (Perkins V) State Plan",
                "New State Plan (FY 2024-27)")
_MGL = re.compile(r"M\.G\.L\. c\. (\d+[A-Z]?)(?:, § (\d+[A-Z]?))?")
_LAST_UPDATED = re.compile(r"^Last Updated: .+$", flags=re.M)


def source_version(text, doc_type, fmt):
    """A regulation's page prints its last amendment on a line of its own; a DESE page, the date it was last updated."""
    if doc_type == "rule" and (m := _AMENDED.search(text)):
        return m.group(0).strip()
    if doc_type in ("policy", "procedure") and fmt == "html" and (m := _LAST_UPDATED.search(text)):
        return m.group(0).strip()
    return None


def effective_date(text, doc_type):
    """No DESE page, regulation or guidance file prints its effective date in a label (read 2026-12-04): a date in their
    prose is not read as one."""
    return None if doc_type in ("rule", "policy", "procedure") else UNHANDLED


def check_identity(src, text, what_is):
    """A DESE page is the cited page when it opens on its title: the title is the first line, so a page that only
    mentions another page's title is refused."""
    if src["doc_type"] == "perkins_plan":
        # The title the seed list gives is the state's own; the file prints the state, the Guide's plan title and the
        # plan type it is.
        printed = _squash(text)
        for phrase in _PLAN_PRINTS:
            if _squash(phrase) not in printed:
                raise ValueError(f"{src['id']}: {what_is} is not the Massachusetts Perkins V state plan: {phrase!r} "
                                 f"is not printed in it")
        return True
    if src["doc_type"] == "statute" and (m := _MGL.fullmatch(src["citation"])):
        first = text.splitlines()[0] if text.strip() else ""
        chapter, section = m.group(1), m.group(2)
        want = f"Section {section}:" if section else f"Chapter {chapter}:"
        if not first.startswith(want):
            raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: it opens {first[:60]!r}, not {want!r}")
        return False                # the shared check then needs the title or identity_text in the text
    if src.get("format", "html") == "html" and src["doc_type"] in ("policy", "procedure"):
        first = text.splitlines()[0] if text.strip() else ""
        want = src.get("identity_text") or src["title"]
        if _squash(first) != _squash(want):
            raise ValueError(f"{src['id']}: {what_is} is not the cited page: it opens {first[:60]!r}, not {want!r}")
        return True
    return False


_RESTORED = {"ma-603-cmr-4": ("cfaf30a", "a94a317624a7c8ea9fa6410f00a1e9ea0c61624eb10299b5cf8466a5a661d5f3", "2026-12-04")}


def extra_notes(src, fmt, text, eff, version):
    """Where a snapshot restored from git history came from."""
    return restored_note(*_RESTORED[src["id"]]) if src["id"] in _RESTORED else ""


def notes(src, fmt, text):
    dese = ("The page's main content column only (the site menus, side navigation, header and footer are not read), one "
            "line per paragraph, heading, list item and table row (a table row's cells are joined by ' | '; an ordered "
            "list item carries the marker the page prints for it: 1., a., A., i. or I.; a list that prints its own (a), (b) "
            "labels gets none added). The "
            "screen-reader-only expansion DESE sets before an abbreviation is hidden on the page and is not read; the "
            "abbreviation is. Links are read as their text: their targets are not kept.")
    if src["doc_type"] == "rule":
        return ("Text taken from DESE's page for the whole regulation, the `?section=all` page. " + dese +
                " The page's own 'View All Sections' link, its disclaimer about official copies and its 'Last Updated' line "
                "are left out; the regulation's table of contents and its 'Most Recently amended' line are kept.")
    if src["doc_type"] == "statute":
        if _CHAPTER_URL.search(urllib.parse.urlsplit(src["url"]).path):
            return ("Text taken from the Legislature's pages as one bundle (the snapshot): the chapter's index page, then "
                    "the page of every section it lists that is not repealed, in the listed order. Each section is its "
                    "page's heading and its paragraphs, one line per paragraph; a repealed section is the heading the index "
                    "page prints for it. The site's menus, search form, buttons and footer are not read.")
        return ("Text taken from the Legislature's page for the section: its heading and paragraphs, one line per "
                "paragraph. The site's menus, search form, buttons and footer are not read.")
    if src["doc_type"] in ("policy", "procedure"):
        return "Text taken from DESE's page. " + dese + " The page's own 'Last Updated' line is kept."
    return None
