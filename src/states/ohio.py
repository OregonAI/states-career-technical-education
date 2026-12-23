"""Ohio: the Legislative Service Commission's codes.ohio.gov pages of the Revised Code and the Administrative
Code, the Department of Education and Workforce's own pages and PDFs, and the Perkins block nodes of the U.S.
Department of Labor WIOA State Plan Portal, with their identity checks and printed dates. Hooks are described
in src/states/__init__.py. PDFs (whole) are the shared reader's (`ingest_common`); the HTML tree and the portal
are `html_reader` and `dol_portal`. This module holds only what is particular to Ohio's pages."""
from __future__ import annotations

import re

from corpus_toolkit import html_reader as hr
from src import dol_portal
from src.ingest_common import _squash, restored_note


# ---- codes.ohio.gov: one section, one rule or one chapter of sections --------------------------------

def _classes(*names):
    return lambda n: bool(set(names) & n.classes)


def _info_lines(info) -> list[str]:
    """`Label: value` for each module of a section's info block (Effective, Latest Legislation, Promulgated
    Under), without the PDF-download module."""
    lines = []
    for module in hr.find_all(info, _classes("laws-section-info-module")):
        label = hr.find(module, _classes("label"))
        value = hr.find(module, _classes("value"))
        if label is None or value is None or "PDF:" in label.text():
            continue
        lines.append(f"{label.text()} {value.text()}")
    return lines


def _supplemental_lines(tree) -> list[str]:
    """A rule's `Supplemental Information` (Authorized By, Amplifies, Five Year Review Date, Prior Effective Dates):
    each bold label with the span after it, as `Label: value`."""
    block = hr.find(tree, _classes("laws-additional-information"))
    if block is None:
        return []
    lines, label = [], None
    for child in block.children:
        if isinstance(child, str):
            continue
        if child.tag == "strong":
            label = child.text()
        elif child.tag == "span" and label:
            lines.append(f"{label} {child.text()}")
            label = None
    return lines


def _section_lines(scope) -> list[str]:
    """The info block and the body (and a rule's supplemental information) inside `scope`."""
    info = hr.find(scope, _classes("laws-section-info"))
    body = hr.find(scope, _classes("laws-body"))
    if info is None or body is None:
        raise ValueError("the page has no section info block and body (laws-body): not a codes.ohio.gov "
                         "section, rule or chapter page, or its layout changed")
    return _info_lines(info) + hr.render(body) + _supplemental_lines(scope)


def codes_html_to_text(raw: bytes) -> str:
    """A section or rule page (its heading, its info block and its body), or a chapter page (its heading, then each
    section's heading, info block and body). The menus, search forms, pager, version list and footer are not read."""
    tree = hr.parse(raw)
    heading = hr.find(tree, lambda n: n.tag == "h1" and hr.find(n, _classes("codes-separator")) is not None)
    if heading is None:
        raise ValueError("the page has no heading with a section, rule or chapter number: not a codes.ohio.gov page")
    bodies = hr.find_all(tree, _classes("content-body"))
    if not bodies:
        return "\n".join([heading.text()] + _section_lines(tree)) + "\n"
    heads = hr.find_all(tree, _classes("content-head-text"))
    lines = [heading.text()]
    for head, body in zip(heads, bodies):
        lines += [head.text()] + _section_lines(body)
    return "\n".join(lines) + "\n"


# ---- the Perkins block on the DOL WIOA State Plan Portal ---------------------------------------------------

def dol_to_text(raw: bytes) -> str:
    """One node of Ohio's plan on the WIOA State Plan Portal (the shared reader, `src.dol_portal`): the plan and
    section names and the node's heading the page prints above it, then the state's own narrative. The federal Plan
    Guide's prompt (`div.plan-description`) is left out (docs/spec.md, Perkins plans 2), and so is any paragraph or
    list item of the narrative that repeats it."""
    return dol_portal.portal_to_text(raw, dol_portal.OverlapPrompt())


# ---- education.ohio.gov: the Department's own pages ---------------------------------------------------------

def edu_html_to_text(raw: bytes) -> str:
    """The page's content block (`#main-content`): its title, its content (one line per paragraph, heading, list item
    and table row) and the `Last Modified` line the page prints at its foot. The menus, the sidebar of contacts and
    the footer are not read."""
    tree = hr.parse(raw)
    main = hr.find(tree, lambda n: n.attrs.get("id") == "main-content")
    if main is None or hr.find(main, lambda n: n.tag == "h1") is None:
        raise ValueError("the page has no content block with a title (#main-content > h1): not a Department page, "
                         "or its layout changed")
    return "\n".join(hr.render(main)) + "\n"


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan line the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: Ohio PYs 2026-2027 (Mod)')")
    lines = [_squash(l) for l in text.splitlines()]
    letter = src["title"][:1].lower()
    for what, line in (("plan", _squash(src["identity_text"])),
                       ("section", "section: perkins career and technical education program"),
                       ("narrative", f"narrative: {letter}."), ("title", _squash(src["title"]))):
        if line not in lines:
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: it does not print the {what} line "
                             f"{line!r}")


_ORC_SECTION = re.compile(r"Ohio Revised Code section (\d+\.\d+)")
_ORC_CHAPTER = re.compile(r"Ohio Revised Code chapter (\d+)")
_OAC_RULE = re.compile(r"Ohio Administrative Code rule (\d+-\d+-\d+(?:\.\d+)?)")


def _check_codes(src, text, what_is):
    """The page's first line is the heading of the cited section, chapter or rule: its kind, its whole number and its
    title, as the seed entry gives them (a number that only begins with the cited one is another instrument). A chapter
    page prints only sections of that chapter."""
    cite = src["citation"]
    first = text.splitlines()[0] if text.strip() else ""
    if m := _ORC_SECTION.fullmatch(cite):
        want = f"Section {m.group(1)}"
    elif m := _ORC_CHAPTER.fullmatch(cite):
        want = f"Chapter {m.group(1)}"
    else:
        m = _OAC_RULE.fullmatch(cite)
        want = f"Rule {m.group(1)}"
    number, _, title = first.partition(" | ")
    if number != want:
        raise ValueError(f"{src['id']}: {what_is} is not {cite}: its heading is {first[:70]!r}")
    if _squash(title) != _squash(src["title"]):
        raise ValueError(f"{src['id']}: {what_is} is not {src['title']!r}: its title is {title!r}")
    if want.startswith("Chapter"):
        chapter = want.split()[1]
        for line in text.splitlines()[1:]:
            if (h := re.match(r"Section (\d+)\.\d+ \| ", line)) and h.group(1) != chapter:
                raise ValueError(f"{src['id']}: {what_is} is not {cite}: it prints a section of another chapter "
                                 f"({line[:50]!r})")


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == "codes.ohio.gov":
        return codes_html_to_text(raw)
    if fmt == "html" and host == "education.ohio.gov":
        return edu_html_to_text(raw)
    if fmt == "html" and host == dol_portal.PORTAL_HOST:
        return dol_to_text(raw)
    return None


def check_identity(src, text, what_is):
    cite = src["citation"]
    if src["doc_type"] in ("statute", "rule") and any(r.fullmatch(cite) for r in (_ORC_SECTION, _ORC_CHAPTER, _OAC_RULE)):
        _check_codes(src, text, what_is)
        return True
    if src["doc_type"] == "perkins_plan" and src.get("format") == "html":
        _check_dol(src, text, what_is)
        return True
    if src.get("format") == "html" and src["doc_type"] in ("procedure", "policy"):
        # The page opens on its own title; a page that only mentions the title further down (a landing page, a
        # menu) is not it.
        first = text.splitlines()[0] if text.strip() else ""
        if _squash(first) != _squash(src["title"]):
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: it opens {first[:70]!r}, "
                             f"not {src['title']!r}")
        return True
    return False


_MODIFIED = re.compile(r"^Last Modified: .+$", flags=re.M)


def source_version(text, doc_type, fmt):
    """A Department page prints `Last Modified: <date and time>` at its foot, as the version of the page."""
    if fmt == "html" and doc_type in ("procedure", "policy") and (m := _MODIFIED.search(text)):
        return m.group(0)
    return None


_IMAGE = re.compile(r"^\[Image: .*\]$", flags=re.M)


# Pictures in PDFs that carry content the text does not (page images viewed 2026-12-04, with `pdfimages -list`: every
# other page of these files holds only the page's two logo images).
_PICTURES = {
    "oh-ode-cte-licensure-guide": " PDF pages 24, 25 and 26 (printed pages 23 to 25) each hold a flow chart as a picture "
                                  "(PDF page 24: the requirements to teach VM courses after middle school validation; pages 25 "
                                  "and 26: whether a Project Lead the Way teacher may teach VM or VT courses); the chart text is "
                                  "not in this document.",
    "oh-ode-clna-guidebook": " PDF pages 3 and 7 hold Figure 1 and Figure 2, screen shots of the ED STEPS application, as "
                             "pictures; they add no text here.",
}


def extra_notes(src, fmt, text, eff, version):
    """The portal publishes some of the state's figures (charts, flow charts) as images; the reader writes each as an
    `[Image: <alt text>]` line and adds no text for it."""
    if fmt == "pdf":
        return _PICTURES.get(src["id"], "")
    if src["doc_type"] == "perkins_plan" and fmt == "html" and (n := len(_IMAGE.findall(text))):
        return (f" The portal publishes {n} figure{'s' if n != 1 else ''} of this block as images. "
                f"{'Each appears' if n != 1 else 'It appears'} as an `[Image: ...]` line and adds no text, so what "
                f"{'a figure' if n != 1 else 'the figure'} shows is not in this document." + restored_note(src["id"]))
    return restored_note(src["id"])


def notes(src, fmt, text):
    if src["doc_type"] in ("statute", "rule"):
        return ("Text taken from the page's heading, its info block (Effective, Latest Legislation or Promulgated Under, "
                "as printed) and its body, one line per paragraph, from codes.ohio.gov, the Legislative Service "
                "Commission's site. A rule's Supplemental Information (Authorized By, Amplifies, review and prior "
                "effective dates) follows its text. The menus, search forms, pager and version list are not read. "
                "A link inside a paragraph is read as its words.")
    if src["doc_type"] == "perkins_plan":
        return ("Text taken from the U.S. Department of Labor's WIOA State Plan Portal: the plan and section names and the "
                "node's heading the page prints, then the state's narrative, one line per paragraph, list item and table "
                "row. The federal Plan Guide's prompt, which the portal prints apart from the answer, is left out "
                "(docs/spec.md, Perkins plans 2), as is any paragraph of the narrative that repeats it. The rest of the "
                "narrative is kept whole.")
    if src["doc_type"] in ("procedure", "policy"):
        return ("Text taken from the page's content block (the menus, the sidebar of contacts and the footer are not "
                "read): its title, then one line per paragraph, heading, list item and table row, then the Last Modified "
                "line the page prints. A link is read as its words; a list the page marks as ordered is numbered as the "
                "page shows it.")
    raise ValueError(f"{src['id']}: no notes for doc_type {src['doc_type']!r} in src/states/ohio.py")
