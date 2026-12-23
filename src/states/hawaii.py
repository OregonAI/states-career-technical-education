"""Hawai'i: the Perkins V State CTE Plan's blocks cut from Hawai'i P-20's one PDF (with the Plan Guide's prompts of
Appendix E left out), a section cut from the teacher licensing rule chapter's PDF, and a UHCC policy page read to
text, with the identity checks and printed dates for them. Whole PDFs are the shared reader's (`ingest_common`), the policy
page's HTML tree the shared reader's (`html_reader`, issue #100).
Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re

from corpus_toolkit import html_reader as hr
from src import perkins_pdf
from src.ingest_common import _squash
from src.states import UNHANDLED

# Appendix E reproduces the federal Plan Guide's questions, each printed in bold italics above the state's answer
# (Arial, left margin 108). Nothing else on those pages is bold and italic. The docs/spec.md rule (Perkins plans 2)
# leaves the Guide's prompt wording out, so the lines are removed; the Guide's block headings (`A) Plan Development
# and Consultation`) and numbered item titles are not italic and stay. The pages of Appendix E are found by the
# headings printed on their first lines, not by number.
_APPENDIX_E = "Appendix E: Federal Submission Questions"
_APPENDIX_F = "Appendix F:"
_PLAN_IDENTITY = "HAWAI\u2018I STATE CTE PLAN"
END_OF_FILE = "(end of file)"      # a `section_end_before` that means: the rest of the file
_RUNNING_HEADER = "Hawai\u02bbi State CTE Plan (Perkins V)"       # printed at the top of most plan pages


_key = perkins_pdf.key
_pdf_pages = perkins_pdf.layout_pages      # the PDF's pages as `pdftotext -layout` prints them


def _appendix_e_pages(pages: list[str]) -> range:
    """1-based page numbers from the page whose first text line is Appendix E's title to the page before the one
    that opens Appendix F (the last page of the file when F is absent)."""
    def opens(page: str, title: str) -> bool:
        lines = [l for l in page.split("\n") if l.strip()]
        head = [" ".join(l.split()) for l in lines[:3]]
        return any(h.startswith(title) for h in head if h != _RUNNING_HEADER)
    first = next((n for n, p in enumerate(pages, 1) if opens(p, _APPENDIX_E)), None)
    if first is None:
        return range(0)
    last = next((n for n, p in enumerate(pages, 1) if n > first and opens(p, _APPENDIX_F)), len(pages) + 1)
    return range(first, last)


def _prompt_lines(raw: bytes, wanted: range) -> dict[int, list[str]]:
    """{page: [keys]} for every visual line of the pages in `wanted` that has an element in bold italics."""
    flagged = lambda e: "<i>" in e.inner and "<b>" in e.inner and bool(e.text.strip())
    out: dict[int, list[str]] = {}
    for number, els in perkins_pdf.by_page(perkins_pdf.elements(perkins_pdf.pdftohtml_xml(raw))).items():
        if number in wanted:
            for line in perkins_pdf.flagged_lines(els, flagged):
                if _key(line):
                    out.setdefault(number, []).append(_key(line))
    return out


def _plan_pages(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, after the checks that every page has a text layer and that
    the file is the plan, with the Guide's prompt lines of Appendix E removed."""
    pages = _pdf_pages(raw)
    if empty := [n for n, page in enumerate(pages, 1) if not page.split()]:
        raise ValueError(f"PDF page(s) {', '.join(map(str, empty))} have no text layer (a scan or a picture): needs "
                         f"OCR or a look, not a silent gap")
    if _squash(_PLAN_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the Hawai\u02bbi State CTE Plan: {_PLAN_IDENTITY!r} is not printed in it")
    perkins_pdf.remove_prompt_lines(pages, _prompt_lines(raw, _appendix_e_pages(pages)).items())
    return pages


_RULE_IDENTITY = "Amendment and Compilation of Chapter 8-54"


def rule_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """A section of the rule chapter: the lines from the first printed `section_start` to the line before the first
    printed `section_end_before` after it, with page numbers and headers as the file prints them. The file is the
    chapter (its title page prints the amendment), and no page the cut spans is without a text layer (the chapter
    has blank pages of its own, which a section may not span unseen)."""
    pages = _pdf_pages(raw)
    if _squash(_RULE_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not Hawai\u02bbi Administrative Rules chapter 8-54: {_RULE_IDENTITY!r} is not printed in it")
    return _cut(pages, slice_, spanned_pages_need_text=True)


def _cut(pages: list[str], slice_: dict, spanned_pages_need_text: bool = False) -> str:
    text = "\n".join(pages)
    start, stop = perkins_pdf.cut_between(text, slice_["section_start"], slice_["section_end_before"], END_OF_FILE)
    if spanned_pages_need_text:
        offsets = [sum(len(p) + 1 for p in pages[:n]) for n in range(len(pages) + 1)]
        first = max(n for n in range(len(pages)) if offsets[n] <= start)
        last = max(n for n in range(len(pages)) if offsets[n] <= max(stop - 1, start))
        if empty := [n + 1 for n in range(first, last + 1) if not pages[n].split()]:
            raise ValueError(f"the cut spans PDF page(s) {', '.join(map(str, empty))} with no text layer (a blank or "
                             f"scanned page): needs a look, not a silent gap")
    lines = text[start:stop].rstrip().split("\n")
    if " ".join(lines[-1].split()) == _RUNNING_HEADER:
        lines.pop()
    return "\n".join(line.rstrip() for line in lines).strip("\n") + "\n"


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """From the first `section_start` to the first `section_end_before` after it (printed text of `pdftotext
    -layout`). A cut that ends at the top of a page ends before that page's running header too: the header belongs
    to the page the next block opens on."""
    return _cut(_plan_pages(raw), slice_)


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and slice_ and doc_type == "perkins_plan":
        return plan_pdf_to_text(raw, slice_)
    if fmt == "pdf" and slice_ and doc_type == "rule":
        return rule_pdf_to_text(raw, slice_)
    if fmt == "html" and doc_type == "policy" and host == "uhcc.hawaii.edu":
        return policy_html_to_text(raw)
    return None


# ---- UHCC policy pages ----------------------------------------------------------------------

def _paren_marker(lst, text: str) -> str:
    """UHCC's stylesheet prints a list of class `paren-*` (`paren-lower-alpha`) in parentheses, (a), (b): the reader
    writes its marker `a. ` and this rewrites it as `(a) `. Any other list keeps the reader's marker."""
    if any(c.startswith("paren-") for c in lst.classes) and text.endswith(". "):
        return f"({text[:-2]}) "
    return text


def _from_heading(tree, heading):
    """The tree from `heading` to the end of the `<main>` it is in (to the end of the page when it is in none): the
    heading, then what follows it in its parent, then what follows that in the parent's parent, up to `main`."""
    def path(node):
        for c in node.children:
            if isinstance(c, hr.Node):
                if c is heading:
                    return [node, c]
                if (below := path(c)) is not None:
                    return [node] + below
        return None
    chain = path(tree)
    root = hr.Node("#root", {})
    for parent, child in reversed(list(zip(chain, chain[1:]))):
        root.children.extend(parent.children[parent.children.index(child):] if child is heading
                             else parent.children[parent.children.index(child) + 1:])
        if parent.tag == "main":
            break
    return root


def policy_html_to_text(raw: bytes) -> str:
    """The page's policy as the shared reader (`html_reader`) reads it: from the `<h2 class="text-gold-600">` heading to
    the end of `<main>`, one line per block, a list item opening with the marker the page prints (`I.`, `A.`, `1.`, `a.`,
    `(a)`) and every list level indented two spaces. Menus, header and footer are outside it."""
    tree = hr.parse(raw)
    heading = hr.find(tree, lambda n: n.tag == "h2" and "text-gold-600" in (n.attrs.get("class") or ""))
    lines = hr.render(_from_heading(tree, heading), marker=_paren_marker) if heading is not None else []
    if not lines:
        raise ValueError("Hawai\u02bbi policy page has no policy heading (`h2.text-gold-600`): the page layout "
                         "changed or it is not a policy page")
    return "\n".join(lines) + "\n"


def check_identity(src, text, what_is):
    if src["doc_type"] == "rule" and src.get("slice"):
        # The chapter's identity was checked when the file was read; the cut must open on the heading the entry names.
        first = text.splitlines()[0] if text.strip() else ""
        want = src.get("identity_text") or src["title"]
        if not _squash(first).startswith(_squash(want)):
            raise ValueError(f"{src['id']}: {what_is} is not {want!r}: the cut opens on {first[:60]!r}")
        return True
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        # The file's identity was checked when it was read; the cut must open on the heading the entry names.
        first = text.splitlines()[0] if text.strip() else ""
        if _squash(first) != _squash(src.get("identity_text") or src["title"]):
            raise ValueError(f"{src['id']}: {what_is} is not {src.get('identity_text') or src['title']!r}: the "
                             f"cut opens on {first[:60]!r}")
        return True
    return False


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "rule" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        return (f" The Board of Education's rules page links chapter 8-54 as one PDF; this document is the section "
                f"{src['citation']}, the lines from the first printed '{mark(sl['section_start'])}' to the line before the "
                f"first printed '{mark(sl['section_end_before'])}'. The PDF's text layer is as the file prints it, including "
                "the running section headings and page numbers between pages and the stray spaces in its section "
                "numbers ('8-54-9. 6').")
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        end = ("to the end of the file" if sl["section_end_before"] == END_OF_FILE
               else f"to the line before the first printed '{mark(sl['section_end_before'])}'")
        out = (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
               f"'{mark(sl['section_start'])}' {end}. A page's running header ('Hawaiʻi State CTE Plan (Perkins V)') "
               "that would end the cut, because the next block opens at the top of that page, is not part of it.")
        if re.match(r"(Appendix E|[A-D]\) )", sl["section_start"]):
            out += (" The federal Plan Guide's prompt wording, which the PDF prints in bold italics above each of the state's "
                    "answers in Appendix E, is left out line by line (docs/spec.md, Perkins plans 2); the Guide's block "
                    "headings and numbered item titles stay.")
        return out
    return ""


_UHCC_DATES = re.compile(r"^(Effective Date: .+|Review Date: .+)$", flags=re.M)


_MOA_TAKES_EFFECT = re.compile(r"will take effect on (January|February|March|April|May|June|July|August|September|October|"
                               r"November|December) (\d{1,2}), (\d{4})")
_MONTHS = ("January February March April May June July August September October November December").split()
_BOARD_HISTORY = re.compile(r"\[(Approved: [^\]]*)\]")


def effective_date(text, doc_type):
    """Appendix F prints `This Hawai`i MOA Plan will take effect on July 1, 2025.` No other plan block says when it
    takes effect, so the shared `Effective:` label reader decides for the rest."""
    if doc_type == "perkins_plan" and (m := _MOA_TAKES_EFFECT.search(" ".join(text.split()))):
        return f"{int(m.group(3)):04d}-{_MONTHS.index(m.group(1)) + 1:02d}-{int(m.group(2)):02d}"
    return UNHANDLED


def source_version(text, doc_type, fmt):
    """A UHCC policy page prints `Effective Date: November 2017` and `Review Date: February 2021` (month and year
    only, so neither is an ISO effective date): both are kept as printed. A Board of Education policy prints
    `[Approved: 05/03/2016 ...; amended: 06/21/2016 ...]` under its text: approval is not taking effect, so that
    bracket is kept as printed (line breaks joined) and no effective date is read from it."""
    if doc_type == "policy" and fmt == "pdf" and (m := _BOARD_HISTORY.search(text)):
        return " ".join(m.group(1).split())
    if doc_type == "policy" and fmt == "html":
        dates = [m.group(1).strip() for m in _UHCC_DATES.finditer(text)]
        if dates:
            return "; ".join(dates)
    return None


def notes(src, fmt, text):
    if src["doc_type"] == "policy" and fmt == "html":
        return ("Text taken from the policy page's heading and body (the part of <main> from its `h2` heading on; the "
                "site's menus and footer are not read), one line per paragraph, <br> or list item. An ordered list's "
                "items carry the list marker a browser prints for them (I., A., 1., a.; (a) in the lists the page's stylesheet "
                "prints in parentheses), a bulleted list's items open with `- `, and each list level is indented "
                "two spaces. Links are read as their text.")
    return None
