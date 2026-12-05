"""Illinois: the Perkins V state plan (ISBE's one PDF, cut at the Plan Guide's blocks) and the plan's appendices file
(one PDF, cut at the appendix title pages), the Public Act pages on www.ilga.gov, with the identity checks and notes for
them. Everything else Illinois seeds is a whole PDF, which the shared reader handles (`ingest_common`). Hooks are
described in src/states/__init__.py."""
from __future__ import annotations

import re

from src import html_reader, perkins_pdf

_PLAN_FILE = "Illinois Perkins V State Plan"
END_OF_FILE = "[end of the file]"      # a slice's section_end_before for a block that runs to the last page


_pages = perkins_pdf.layout_pages      # the PDF's pages as `pdftotext -layout` prints them


# ISBE's PDF prints the federal Plan Guide's prompts in italic (TimesNewRomanPS-ItalicMT, not bold) above each of the
# state's answers; the state's own "Activity" lines are bold italic. A line of the page whose every element is italic
# and not bold is a prompt line. The prompt wording is left out of every cut (docs/spec.md, Perkins plans 2).
# A list marker (a bullet glyph, `o`, `1.`, `(a)`) is set in the body font even where the item is a prompt's.
_MARKER = re.compile(r"[^\w\s]{1,3}|o|\(?[a-z]{1,3}[.)]|\(?\d{1,2}[.)]|\([ivx]{1,4}\)")


_key = perkins_pdf.key


def _prompt_lines(raw: bytes) -> list[tuple[int, list[str]]]:
    """(page, keys) for every visual line of the page whose elements are all italic and none bold."""
    out = []

    def flush(page, elements):
        """Two kinds of prompt. (1) A cluster of italic lines with no line of the state's own text between them,
        which cites a Guide item (`State Plan Guide II.A.1.`): italic lines that cite none (the state's own bulleted
        indicator definitions) are the state's text and stay. (2) Two prompts are set in the body font: the paragraph
        (consecutive lines at one left edge) that ends in a Guide citation."""
        lines = []          # (top, left edge of the words, line, key, every word italic, starts a bulleted item)
        pending = None      # top of a marker the page sets a few points above its item's line
        for top in sorted(elements):
            cells = [c for c in elements[top] if c[1].strip()]
            words = [c for c in cells if not _MARKER.fullmatch(c[1].strip())]
            if not words:
                pending = top if cells else pending
                continue
            line = " ".join(" ".join(c[1] for c in sorted(cells)).split())
            marked = len(words) < len(cells) or (pending is not None and top - pending <= 8)
            pending = None
            lines.append((top, min(c[0] for c in words), line, _key(line), all(c[2] for c in words), marked))
        keys, cluster = [], []

        def close():
            if re.search(r"Guide\s+II\b", " ".join(line for line, _ in cluster)):
                keys.extend(key for _, key in cluster)
            cluster.clear()

        for top, left, line, key, italic, _ in lines:
            if italic and key:
                cluster.append((line, key))
            else:
                close()
        close()
        for n, (top, left, line, key, italic, marked) in enumerate(lines):
            if italic or key in keys or not re.search(r"\(State Plan\s+Guide\s+II\b.*\)\W*$|\(State Plan$", line):
                continue
            para = [key]
            for pt, pl, pline, pkey, pitalic, pmarked in reversed(lines[:n] if not marked else []):
                if pitalic or pkey in keys or abs(pl - left) > 3 or top - pt > 23:
                    break
                para.append(pkey)
                top = pt
                if pmarked:                                # the first line of a bulleted item
                    break
            keys.extend(para)
        if keys:
            out.append((page, keys))

    for number, els in perkins_pdf.by_page(perkins_pdf.elements(perkins_pdf.pdftohtml_xml(raw))).items():
        elements = {}
        for e in els:
            at = next((t for t in elements if abs(t - e.top) <= 4), e.top)
            elements.setdefault(at, []).append((e.left, e.text, "<i>" in e.inner and "<b>" not in e.inner))
        flush(number, elements)
    return out


def _without_prompts(raw: bytes, pages: list[str]) -> list[str]:
    perkins_pdf.remove_prompt_lines(pages, _prompt_lines(raw))
    if left := [" ".join(l.split()) for page in pages for l in page.split("\n") if re.search(r"Guide\s+II\b", l)]:
        raise ValueError(f"the Plan Guide's citation {left[0][:60]!r} is still printed after the prompts were taken out "
                         f"({len(left)} line(s)): the PDF's styling changed, and the Guide's wording would stay in the document")
    return pages


def _cut(pages: list[str], slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it
    (both printed lines of `pdftotext -layout`, which may span two lines), or to the end of the file when the end is
    END_OF_FILE. Trailing space and runs of blank lines are treated as the shared PDF reader treats them. A page of the
    cut that has no text layer is refused: the text would silently lack it (the pages outside the cut may be scans)."""
    clean = ["\n".join(line.rstrip() for line in page.split("\n")) for page in pages]
    text = "\n".join(clean)
    starts = [sum(len(p) + 1 for p in clean[:i]) for i in range(len(clean))]      # offset of each page in `text`
    start, stop = perkins_pdf.cut_between(text, slice_["section_start"], slice_["section_end_before"], END_OF_FILE)
    first = max(i for i, at in enumerate(starts) if at <= start)
    last = max(i for i, at in enumerate(starts) if at <= max(stop - 1, start))
    if empty := [i + 1 for i in range(first, last + 1) if not clean[i].split()]:
        raise ValueError(f"PDF page(s) {', '.join(map(str, empty))} of the cut have no text layer (a scan): needs OCR, "
                         f"make the entry a stub")
    return re.sub(r"\n{3,}", "\n\n", text[start:stop]).strip("\n") + "\n"


_APPENDIX_TITLE = re.compile(r"^Appendix [A-R]: ", flags=re.M)


def _kind(pages: list[str]) -> str:
    """Which of ISBE's two files this is: `plan` (it prints its title on its first page) or `appendices` (it prints
    appendix title pages). Anything else is refused: an HTTP 200 is not proof."""
    if _PLAN_FILE in " ".join(pages[0].split()):
        return "plan"
    if _APPENDIX_TITLE.search("\n".join(pages)):
        return "appendices"
    raise ValueError(f"PDF is not the Illinois Perkins V state plan or its appendices: {_PLAN_FILE!r} is not on its "
                     f"first page and it prints no appendix title page")


# ---- a Public Act page on www.ilga.gov -------------------------------------------------------------------

def _leaf_rows(node):
    """The `tr` elements that hold no table of their own, in document order: the act is a table of one-line rows, and the
    page's wrapper rows (one cell holding a nested table) would repeat their contents."""
    out = []
    for c in node.children:
        if isinstance(c, str):
            continue
        if c.tag == "tr" and html_reader.find(c, lambda m: m.tag == "table") is None:
            out.append(c)
        else:
            out.extend(_leaf_rows(c))
    return out


def _cell(td) -> str:
    w = html_reader.Writer()
    w.walk(td)
    w.flush()
    return " ".join(w.lines)


def act_page_to_text(raw: bytes) -> str:
    """A Public Act page embeds the enrolled act as a document of its own (`body.xsl`) of `table.xsl` tables, one per
    printed page of the act: one row per printed line (a heading row has two cells,
    the bill number at left and the drafting reference at right, joined by ' | '). The site's menus, language list and
    footer are not the act. The page prints an `Effective Date:` field after the act; it is kept as the last line. An act
    that changes existing law shows the words it deletes in `<strike>` and the words it adds in `<u>`: reading that as plain
    text would keep both, so such a page is refused. (An act that only adds a new Section underlines that Section's words, and deletes none.)"""
    tree = html_reader.parse(raw)
    table = html_reader.find(tree, lambda n: n.tag == "body" and "xsl" in n.classes)      # the act's own document
    if table is None or html_reader.find(table, lambda n: n.tag == "table" and "xsl" in n.classes) is None:
        raise ValueError("no Public Act text (a body.xsl of table.xsl printed lines) in the page: this is not a Public Act page, "
                         "or its layout changed")
    if html_reader.find(table, lambda n: n.tag in ("strike", "s", "del")) is not None:
        raise ValueError("the act strikes words through (the words it deletes from existing law): a plain-text reading "
                         "would keep the deleted words next to the added ones, so the page is not read")
    lines = [" | ".join(c for c in (_cell(td) for td in r.children
                                    if isinstance(td, html_reader.Node) and td.tag in ("td", "th")) if c)
             for r in _leaf_rows(table)]
    lines = [l for l in lines if l]
    field = html_reader.find(tree, lambda n: n.tag == "div" and any(
        isinstance(c, html_reader.Node) and c.tag == "span" and c.text() == "Effective Date:" for c in n.children))
    if field is not None:
        lines.append(field.text())
    return "\n".join(lines) + "\n"


def _act_notes(src, text):
    last = text.rstrip("\n").splitlines()[-1]
    field = last if last.startswith("Effective Date:") else "Effective Date:"
    return (f"Text of {src['citation']} as the Illinois General Assembly's page on www.ilga.gov prints the enrolled act, read with "
            f"the shared HTML reader: one line per printed line of the act (the page wraps the act at about 60 characters, and "
            f"its lines are kept as printed), the site's menus, language list and footer left out. Where the page underlines words "
            f"(the convention for words an act adds), the underlining is not transcribed. "
            f"The last line, '{field}', is the field the page prints after the act, not part of the enrolled text; "
            f"the shared reader gives a statute no effective date, so the document's effective_date is empty.")


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and doc_type == "statute" and not slice_ and host == "www.ilga.gov":
        return act_page_to_text(raw)
    if fmt == "pdf" and slice_ and doc_type in ("perkins_plan", "procedure"):
        pages = _pages(raw)
        if _kind(pages) == "plan":
            pages = _without_prompts(raw, pages)
        return _cut(pages, slice_)
    return None


def notes(src, fmt, text):
    if fmt == "html" and src["doc_type"] == "statute" and text.startswith("Public Act "):
        return _act_notes(src, text)
    return None


def check_identity(src, text, what_is):
    """A slice is the cited block when the cut opens on the seed entry's `identity_text` (the heading the file prints
    there). A whole file is checked by the shared reader (title or identity_text printed anywhere in it)."""
    if src.get("slice"):
        want = " ".join((src.get("identity_text") or src["title"]).split()).casefold()
        if not " ".join(text.split()).casefold().startswith(want):
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the cut does not open on "
                             f"{(src.get('identity_text') or src['title'])!r} (it opens {' '.join(text.split())[:60]!r})")
        return True
    return False


_MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
_UPDATED = re.compile(r"\bUpdated (\d{1,2}/\d{1,2}/\d{2,4})\b")
_MONTH_YEAR = re.compile(rf"^[ \t]*((?:{_MONTHS}) 20\d\d)[ \t]*$", flags=re.M)
_PLAN_TERM = re.compile(r"\(July 1, 2024-June 30, 2028\)")
_MATRIX_YEAR = re.compile(r"Career Program \((\d{4}-\d{4})\)")


def source_version(text, doc_type, fmt):
    """The edition label a file prints, as printed: an `Updated m/d/yy` line, else a month and year on a line of its own
    (the title page's), else the plan's own term `(July 1, 2024-June 30, 2028)` on its title page. A file that prints
    none has none."""
    if m := _UPDATED.search(text):
        return f"Updated {m.group(1)}"
    if m := _MONTH_YEAR.search(text):
        return m.group(1)
    if doc_type == "perkins_plan" and (m := _PLAN_TERM.search(" ".join(text.split()))):
        return m.group(0)[1:-1]
    return None


def extra_notes(src, fmt, text, eff, version):
    sl = src.get("slice")
    if not sl:
        if "/SY25-" in src["url"] and (m := _MATRIX_YEAR.search(text)) and m.group(1) != "2024-2025":
            return (f" ISBE serves this file at its SY 2025 address, but the file prints the {m.group(1)} program year "
                    f"on its pages ({version}), not 2024-2025.")
        return ""
    mark = lambda m: " ".join(m.split())
    end = ("to the last page of the file" if sl["section_end_before"] == END_OF_FILE
           else f"to the line before the first printed '{mark(sl['section_end_before'])}'")
    cut = (f" ISBE posts this as part of one PDF; this document is the lines from the first printed "
           f"'{mark(sl['section_start'])}' {end}.")
    if fmt == "pdf" and src["doc_type"] == "perkins_plan" and "Appendix" not in sl["section_start"]:
        cut += (" The federal Plan Guide's prompt wording, which the PDF sets in italics above each of the state's answers "
                "(two prompts elsewhere in the file are set in the body font and end in their citation; they are left out too), "
                "is left out line by line (docs/spec.md, Perkins plans 2); the state's own italic sub-headings and bulleted "
                "definitions stay.")
    return cut
