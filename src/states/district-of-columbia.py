"""District of Columbia: the Council's bulk XML of the D.C. Code (one file per section), the Perkins V state plan cut from
OSSE's one PDF, and the identity checks and printed dates for them. PDFs (whole) are the shared reader's
(`ingest_common`). Hooks are described in src/states/__init__.py."""
from __future__ import annotations

import re
import subprocess

from src import open_law_xml as olx, perkins_pdf
from src.ingest_common import _LIGATURES, _MONTHS as _MONTH_NAMES, MIN_PDF_WORDS, _squash, restore_ligature_holes, tool_text
from src.states import UNHANDLED


# ---- the Council's bulk XML: one file per section of the Code ------------------------------------------------

_SECTION_HEAD = re.compile(r"^§ (\d+)[–-](\d+(?:\.\d+)?)\.")


def code_xml_to_text(raw: bytes, slice_: dict | None = None) -> str:
    """The section's heading (`§ <number>. <heading>`), its paragraphs (one line each, the numbering joined to its text,
    `src/open_law_xml.py`) and the credit line: the History annotations the file shows, in parentheses and joined by
    semicolons, as the Law Library's page printed them. The editors' annotations (section references, effect of
    amendments, emergency and temporary legislation and the like) are not read.
    A slice (a paragraph or subsection of a long section) is the heading and the printed paragraphs from the first
    line that begins with `section_start` to the line before the first one after it that begins with
    `section_end_before`; the credit line belongs to the whole section and is left out of a slice."""
    sec = olx.read_section(raw, olx.sole_number(raw))
    heading = f"§ {sec.number}. {sec.heading}"
    paragraphs = sec.lines
    if any(a.kind != "History" for a in sec.annotations):
        raise ValueError("a section file carries an annotation the reader shows that is not History: no ruling for it")
    credit = "(" + "; ".join(a.text for a in sec.annotations) + ")" if sec.annotations else ""
    if slice_:
        starts = [i for i, l in enumerate(paragraphs) if _squash(l).startswith(_squash(slice_["section_start"]))]
        if not starts:
            raise ValueError(f"section_start {slice_['section_start']!r} is not printed in the section")
        ends = [i for i, l in enumerate(paragraphs) if i > starts[0]
                and _squash(l).startswith(_squash(slice_["section_end_before"]))]
        if not ends:
            raise ValueError(f"section_end_before {slice_['section_end_before']!r} is not printed after the section "
                             f"start {slice_['section_start']!r}")
        return "\n".join([heading] + paragraphs[starts[0]:ends[0]]) + "\n"
    return "\n".join([heading] + paragraphs + ([credit] if credit else [])) + "\n"


_CITED_SECTION = re.compile(r"D\.C\. Code § (\d+-\d+(?:\.\d+)?)")


def _check_statute(src, text, what_is):
    """The heading is the section the entry cites (`§ 38-2612.` is § 38-2612 and not § 38-2612.01), and the file's address
    in the repository is that section's."""
    m = _CITED_SECTION.match(src["citation"])
    first = text.splitlines()[0] if text.strip() else ""
    printed = _SECTION_HEAD.match(first)
    if (not m or not printed or f"{printed.group(1)}-{printed.group(2)}" != m.group(1)
            or not (src.get("url") or "").endswith(f"/titles/{printed.group(1)}/sections/{m.group(1)}.xml")):
        raise ValueError(f"{src['id']}: {what_is} is not {src['citation']}: its heading is {first[:60]!r} "
                         f"and its address {src.get('url')!r}")
    return False                  # the shared check then needs the title or identity_text in the text


# ---- the Perkins V state plan: one PDF cut at the Plan Guide's blocks and the plan's appendices ----------------

# OSSE's PDF sets the federal Plan Guide's prompts (the "Describe ..." and "Provide ..." paragraphs above each of the
# state's answers in section II) in dark red (#94122e; one block on page 34 in #980000) and the state's own words in
# black or dark blue-grey. The seed entries cut the PDF at printed lines (`slice`); the prompt wording is left out of
# every cut (docs/spec.md, Perkins plans 2). The Guide's "Text Box" quotations of Perkins V are black, like the state's
# text, so they are cut by their printed heading and shape (`_drop_text_boxes`), not by colour.
_PLAN_IDENTITY = "District of Columbia Career and Technical Education State Plan"
_GUIDE_COLOURS = ("#94122e", "#980000")
END_OF_FILE = "<end of file>"


_key = perkins_pdf.key


def _prompt_lines(raw: bytes) -> list[tuple[int, list[str]]]:
    """(page, keys) for every visual line of the Plan Guide's prompts."""
    return _prompt_lines_from_xml(perkins_pdf.pdftohtml_xml(raw))


def _prompt_lines_from_xml(xml: str) -> list[tuple[int, list[str]]]:
    """A visual line is a prompt line when any element of it is set in a Guide colour; the whole line is then keyed
    (its Guide-coloured elements within a few points of its top: an element of the state's own text printed on the same
    line, as under Text Box 4 on page 51, is not part of the prompt)."""
    guide = {i for i, f in perkins_pdf.fontspecs(xml).items() if f["color"].lower() in _GUIDE_COLOURS}
    flagged = lambda e: e.font in guide and bool(e.text.strip())
    out = []
    for number, els in perkins_pdf.by_page(perkins_pdf.elements(xml)).items():
        keys = [_key(line) for line in perkins_pdf.flagged_lines(els, flagged, only_flagged=True) if _key(line)]
        if keys:
            out.append((number, keys))
    return out


def _raw_page(raw: bytes, number: int) -> str:
    text = tool_text(subprocess.run(["pdftotext", "-raw", "-f", str(number), "-l", str(number), "-", "-"], input=raw,
                          capture_output=True, check=True).stdout, "pdftotext")
    return text.translate(str.maketrans(_LIGATURES)).replace("\f", "")


def _plan_pages(raw: bytes) -> list[str]:
    """The PDF's pages as `pdftotext -layout` prints them, with the prompt lines removed, after the checks that the
    file is the plan and has a text layer."""
    from corpus_toolkit.pdf_ligatures import wide_glyph_uses
    drawn = {(g.font, g.code) for g in wide_glyph_uses(raw)}
    proof = {glyph: uses for glyph, uses in LIGATURE_GLYPHS.items() if glyph in drawn}       # the check refuses a proof of a glyph the PDF never draws
    pages = perkins_pdf.layout_pages(raw, ligature_glyphs=proof)
    if len(" ".join(pages).split()) < MIN_PDF_WORDS:
        raise ValueError("PDF has no text layer (a scan): needs OCR, make the entry a stub")
    if _squash(_PLAN_IDENTITY) not in _squash(" ".join(pages)):
        raise ValueError(f"PDF is not the District of Columbia Perkins V plan: {_PLAN_IDENTITY!r} is not printed in it")
    for number, keys in _prompt_lines(raw):
        lines = pages[number - 1].split("\n")
        if any(next((i for i, l in enumerate(lines) if _key(l) == key), None) is None for key in keys):
            # A prompt printed on the same lines as a text box (PDF page 51, under Text Box 4) is interleaved with the
            # box's lines by the layout reading: that page is read in content-stream order, where the prompt is a line
            # of its own.
            pages[number - 1] = _raw_page(raw, number)
        perkins_pdf.remove_prompt_lines(pages, [(number, keys)])
    return restore_tt_words(pages, {n: w for n, w in TT_WORDS.items() if n <= len(pages)})   # a short extract has no such page


_BOX_HEAD = re.compile(r"^Text Box \d+: \S")
_PAGE_NUMBER = re.compile(r"^page\d+of\d+$")
_RUNNING_HEADER = "districtofcolumbiacareerandtechnicaleducationstateplan|"      # the PDF letter-spaces it on most pages


def _is_furniture(line: str) -> bool:
    """The page furniture the PDF reader keeps: the page number line and the running header."""
    sq = "".join(line.split()).casefold()
    return bool(_PAGE_NUMBER.match(sq)) or sq.startswith(_RUNNING_HEADER)


def _drop_text_boxes(lines: list[str]) -> list[str]:
    """Leave out the Plan Guide's 'Text Box N: ...' quotations of Perkins V (docs/spec.md, Perkins plans 2). A box
    opens on its printed heading, a whole line. It runs over the lines that follow with no gap, and over lines after a
    gap (blank lines, a page's number and running header) only when they are indented, as the layout reading prints a
    box's lines; it ends at the last such line. The page furniture inside the span stays, as everywhere else in the
    document. A box whose last line does not close like a statute quotation (a citation, a footnote or a sentence end)
    was cut wrong, and is refused: it would otherwise take the state's own text with it."""
    out, i = [], 0
    while i < len(lines):
        if not _BOX_HEAD.match(" ".join(lines[i].split())):
            out.append(lines[i])
            i += 1
            continue
        last, k, furniture = i, i + 1, []
        while k < len(lines):
            line = lines[k]
            if not line.strip() or _is_furniture(line):
                k += 1
                continue
            if k > last + 1 and not line[0].isspace():          # after a gap, the state's own text starts at column 0
                break
            last = k
            k += 1
        closing = lines[last].rstrip()
        if last == i or not (closing.endswith(")") or closing.endswith(".")):
            raise ValueError(f"{' '.join(lines[i].split())!r}: the Guide's text box is not closed by a line that ends "
                             f"like a statute quotation (last line {closing[-60:]!r}): the cut would take the state's "
                             "own text")
        out.extend(l for l in lines[i + 1:last + 1] if _is_furniture(l))
        i = last + 1
    return out


# Lost ligatures (#103 review S3). PDF pages 47 and 48 of the plan (inside block II.B, dc-perkins-plan-b) are set in the embedded font
# VGVLAX+Calibri (Type0, Identity-H), whose ToUnicode CMap maps two ligature glyphs to U+FFFD, so `pdftotext` writes U+FFFD
# where the page prints "ti" (glyph 415) or "ft" (glyph 332). 32 holes in 24 distinct words, and no other page of the file has
# one. Each is proven from the PDF itself, in three ways that agree:
#   1. The content stream: every one of the 31 holes in the "ti" words is the same two-byte code 0x019F (415) and the
#      one in "after" is 0x014C (332); no hole is any other code.
#   2. The font program (glyf table of the embedded TrueType): glyph 415 is a composite of two component glyphs whose joint ink
#      box (x 33..1007, y -17..1327 in 2048 units) is the `t`'s left edge and foot and the `i`'s dot top, advance 1141 against
#      686 (t) + 470 (i); glyph 332 is one outline whose ink box (x 37..1196, y -17..1400) is the `f`'s left edge and top and
#      the `t`'s foot.
#   3. The same word printed intact elsewhere in the same PDF (the ligature drawn as separate letters in other text): each of
#      the 24 words, with the hole as `ti` (or `ft` for "after"), is printed at least twice elsewhere in the PDF
#      (education 314 times, after 29, opportunities 142, "times" 2, "introduction" 3), and no other letter pair
#      (tt, fi, fl, ff, tf, th, ffi, ffl) makes any of the 24 holes a word the PDF prints.
# The rendered pages 47-48 were also read against the text: every hole is a "ti" ligature, "after" an "ft". The text differs
# from what pdftotext printed only at those 32 characters. Anything else with a U+FFFD (a new plan PDF) still stops the reader.
LIGATURE_HOLES = {
    "addi\ufffdonal": "additional",
    "a\ufffder": "after",
    "defini\ufffdons": "definitions",
    "determina\ufffdon": "determination",
    "educa\ufffdon": "education",
    "exis\ufffdng": "existing",
    "gradua\ufffdon": "graduation",
    "iden\ufffdfied": "identified",
    "iden\ufffdfy": "identify",
    "iden\ufffdfying": "identifying",
    "ini\ufffdal": "initial",
    "instruc\ufffdonal": "instructional",
    "introduc\ufffdon": "introduction",
    "mee\ufffdng": "meeting",
    "na\ufffdonal": "national",
    "occupa\ufffdons": "occupations",
    "opportuni\ufffdes": "opportunities",
    "par\ufffdcipa\ufffdng": "participating",
    "poten\ufffdal": "potential",
    "poten\ufffdally": "potentially",
    "programma\ufffdc": "programmatic",
    "ques\ufffdons": "questions",
    "representa\ufffdves": "representatives",
    "\ufffdmes": "times",
}


# The "tt" glyph that reads as "t" (CTE ligature check). The same font maps a third ligature glyph, "tt" (code 0x01A9, ToUnicode "t"),
# to ONE letter, so `pdftotext` writes "Commitee" for "Committee" and "atained" for "attained"; no replacement character marks it.
# `corpus_toolkit.pdf_ligatures` finds it by its width (634 against 335 for the plain "t" of the same font, 1.89 times) and refuses the PDF
# unless the caller proves the glyph. Proven for each of its five occurrences, by page, in four ways that agree:
#   1. The content stream: code 0x01A9 is drawn exactly five times in the whole PDF, twice on page 47 and three times on page 48. Read
#      through the font's ToUnicode map, each use is inside "ommi[0x01A9]ee" (the capital C of a sentence-initial word is a run of its
#      own just before it: Commitee x2 on page 47, Commitee on page 48), "commi[0x01A9]ee" (page 48) or "a[0x01A9]ained" (page 48).
#   2. The width: the glyph advances 634 in the /W array of the font, the plain "t" (code 0x019A) 335: two t's.
#   3. The rendered pages 47 and 48 (300 dpi crops of each of the five words) print "Committee" x3, "committee" and "attained" with
#      the "tt" ligature drawn as one connected glyph.
#   4. The words printed intact elsewhere in the same PDF: "committee" (5 times, with the capital) and "attained" (11), and no
#      whole word "Commitee", "commitee" or "atained" anywhere else in the 233 pages (all five of the PDF's are the five uses).
# So the words are restored by PAGE and by count, not by a whole-text replacement: on page 47 two "Commitee", on page 48 one
# "Commitee", one "commitee" and one "atained"; a page that prints a different number of them, or a word that is not whole, stops the
# reader. The pages are the proof the check holds (`LIGATURE_GLYPHS`: the font, the code and the uses per page the PDF must still show).
TT_GLYPH = ("VGVLAX+Calibri", 0x01A9)
TT_WORDS = {47: ["Commitee", "Commitee"], 48: ["Commitee", "commitee", "atained"]}
LIGATURE_GLYPHS = {TT_GLYPH: {47: 2, 48: 3}}
_TT_RESTORED = {"Commitee": "Committee", "commitee": "committee", "atained": "attained"}


def restore_tt_words(pages: list[str], words: dict[int, list[str]]) -> list[str]:
    """`pages` with, on each page number of `words` (1-based), each listed word written with its "tt" (`_TT_RESTORED`). The page
    must print exactly the words listed, whole words and as many times as listed; anything else is a ValueError, so a proof for
    one page is never applied to another or to a different text."""
    pages = list(pages)
    for number, listed in words.items():
        text = pages[number - 1]
        for word in set(listed):
            found = len(re.findall(rf"(?<![^\W\d_]){word}(?![^\W\d_])", text))
            if found != listed.count(word):
                raise ValueError(f"page {number} prints {word!r} {found} time(s) as a whole word but the proof of the 'tt' glyph "
                                 f"lists {listed.count(word)}: the proof does not match this text, make the entry a stub")
            text = re.sub(rf"(?<![^\W\d_]){word}(?![^\W\d_])", _TT_RESTORED[word], text)
        pages[number - 1] = text
    return pages


_LOST_LIGATURES_NOTE = ("On PDF pages 47 and 48 the embedded font has no Unicode mapping for its 'ti' and 'ft' ligature glyphs, so the "
                        "PDF's text layer gives a replacement character (U+FFFD) in their place: 32 characters in 24 words "
                        "('participating', 'representatives', 'after', 'times' and the like). Each is written as the letters the page "
                        "prints (31 'ti', 1 'ft', in 'after'), proven from the PDF itself (the glyph code and outline, the page "
                        "image, and the same word printed intact elsewhere in the plan); nothing else on those pages is changed. The same pages' font also "
                        "maps its 'tt' ligature glyph (code 0x01A9 of VGVLAX+Calibri) to a single 't', so the PDF's text layer lacks the "
                        "second 't' of five words, 'Commitee' three times, 'commitee' once and 'atained' once (two on PDF page 47, three on "
                        "page 48, the only five places the glyph is drawn in the whole PDF); each is written as the page prints it "
                        "('Committee', 'committee', 'attained'), proven for each occurrence from the glyph code in the content stream, "
                        "the glyph's width (634 against 335 for the plain 't' of the same font), the rendered page and the same words "
                        "printed intact elsewhere in the plan.")


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The lines from the first printed `section_start` to the line before the first `section_end_before` after it
    (each one or more whole printed lines of `pdftotext -layout`; `<end of file>` as the end means the last line),
    with form feeds, trailing space and runs of blank lines treated as the shared PDF reader treats them."""
    text = "\n".join(_plan_pages(raw))
    lines = [l.rstrip() for l in text.split("\n")]
    start, stop = perkins_pdf.cut_lines(lines, slice_, END_OF_FILE)
    block = re.sub(r"\n{3,}", "\n\n", "\n".join(_drop_text_boxes(lines[start:stop]))).strip("\n")
    return restore_ligature_holes(block, LIGATURE_HOLES) + "\n"


_DATE_LINE = re.compile(r"^\s*((?:" + _MONTH_NAMES + r") \d{1,2}, \d{4})\s*$", flags=re.M)


def _plan_source_version(text):
    """The title page prints the plan's date (`May 10, 2024`) on a line of its own, and the Secretary of Education's
    approval letter prints its own date the same way; no other block is a file with a date of its own."""
    first = _squash(text.split("\n", 1)[0]) if text.strip() else ""
    if first in ("district of columbia", "the secretary of education") and (m := _DATE_LINE.search(text)):
        return m.group(1)
    return None


# ---- hooks (see src/states/__init__.py) ----------------------------------------

def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "xml" and doc_type == "statute":
        return code_xml_to_text(raw, slice_)
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    return None


def check_identity(src, text, what_is):
    if src["doc_type"] == "statute" and _CITED_SECTION.match(src["citation"]):
        return _check_statute(src, text, what_is)
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        return _check_plan_block(src, text, what_is)
    return False


def _check_plan_block(src, text, what_is):
    """The cut opens on the line the entry cuts at, and prints its own title: as a line of its own, or, for an entry
    whose title page prints something else (an appendix), the entry's `identity_text`."""
    lines = [_squash(l) for l in text.splitlines()]
    opens = _squash(src["slice"]["section_start"].split("\n")[0])
    if not lines or lines[0] != opens:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: the block does not open on {opens!r}")
    if src.get("identity_text"):
        found = _squash(src["identity_text"]) in " ".join(lines)
        what = src["identity_text"]
    else:
        found, what = _squash(src["title"]) in lines, src["title"]
    if not found:
        raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: {what!r} is not printed in the block "
                         f"cut from it")
    return True


def effective_date(text, doc_type):
    return UNHANDLED


def source_version(text, doc_type, fmt):
    if doc_type == "perkins_plan":
        return _plan_source_version(text)
    return None


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        end = ("to the end of the file" if sl["section_end_before"] == END_OF_FILE else
               f"to the line before the first printed '{mark(sl['section_end_before'])}'")
        return (f" OSSE posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
                f"'{mark(sl['section_start'])}' {end}. The federal Plan Guide's prompt wording, which the PDF sets in dark red "
                "above each answer in section II, is left out line by line (docs/spec.md, Perkins plans 2). The Guide's "
                "'Text Box' quotations of Perkins V are left out, from the printed 'Text Box N:' heading to the box's "
                "closing line (federal-reference owns the statute); the page's number and running header stay."
                + (" The Guide's prompt before the comprehensive local needs assessment template is printed on the same lines as "
                   "Text Box 4 (PDF page 51; the page is the one whose running header is printed unspaced), where the layout reading interleaves the two, so that one page is read in "
                   "content-stream order (pdftotext -raw) and its layout is not kept." if "Education State Plan | 2024-2028" in text else "")
                + (f" {_LOST_LIGATURES_NOTE}" if src.get("id") == "dc-perkins-plan-b" else ""))
    return ""


_PINNED = re.compile(r"https://raw\.githubusercontent\.com/DCCouncil/law-xml-codified/([0-9a-f]{40})/"
                     r"(us/dc/council/code/titles/(\d+)/sections/(\d+-\d+(?:\.\d+)?)\.xml)")
_BRANCHES = {"16f4863fb21ba899769dd630c2f2c3747a599c16": "publication/2026-05-23.2026-12-15"}
# What the Law Library's section pages printed in their footer when this corpus read them on 2026-12-04 (snapshots now retired).
_SITE_NOTICE = ("The codes and laws on this website are in the public domain. Please do not scrape. Instead, bulk download the "
                "HTML or XML.")


def notes(src, fmt, text):
    if src["doc_type"] != "statute" or fmt != "xml":
        return None
    m = _PINNED.fullmatch(src.get("url") or "")
    if not m or m.group(1) not in _BRANCHES:
        raise ValueError(f"{src['id']}: the url is not a file pinned to a commit of the Council's repository that the curator "
                         f"note knows: {src.get('url')!r}")
    commit, path, _, number = m.groups()
    read = (f"Text read from the Council's XML of the section in the repository github.com/DCCouncil/law-xml-codified, the file {path} "
            f"at commit {commit} (the repository's branch {_BRANCHES[commit]}), which is this document's source_url. Read with the Open Law "
            "XML reader (src/open_law_xml.py): the section heading, one line per paragraph, with the numbering joined to its text as the "
            "file has it (whitespace squashed)")
    credit = ("The credit line is the file's History annotations that the page showed (those the file does not mark display=\"false\"), "
              "in parentheses and joined by semicolons; the parentheses and the semicolons are the page's way of printing "
              "them and are not in the file, and a section sign in a credit is the file's own only where the file prints it in the "
              "annotation's text. An amendment the file records only as the attributes of an empty History annotation is "
              "written from them as the file has them (the words, then the date, the law and the section), and the volume and page of its "
              "D.C. Register cite, which the file does not hold, are not supplied. ")
    left_out = ("The editors' annotations the file holds after the credit (Section References, Effect of Amendments, Emergency Legislation, "
                "Temporary Legislation and the like) are not read.")
    if src.get("slice"):
        sl = src["slice"]
        body = (f"{read}, here only the heading and the printed lines from the first printed paragraph beginning "
                f"'{sl['section_start']}' to the line before the first beginning '{sl['section_end_before']}'. The rest "
                "of the section is not this instrument's CTE provision, and the credit line (the session-law history in "
                f"parentheses), which belongs to the whole section, is left out. {left_out}")
    else:
        body = (f"{read}, and the credit line (the session-law history in parentheses) that follows the text. {credit}{left_out}")
    return (f"{body} The Law Library's official page for the section is https://code.dccouncil.gov/us/dc/council/code/sections/{number} "
            "(not requested: the site asks not to be scraped and points to the bulk download; the address is given as text for a reader "
            f"to open). That site's section pages printed, when this corpus read them on 2026-12-04: '{_SITE_NOTICE}' The repository "
            "holds no licence file at this commit; the notice above is the Council's statement.")
