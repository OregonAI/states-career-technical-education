"""Seam: `src.states.to_text` for `ny-perkins-allocations-2026-27`, the Department's table of each recipient's 2026-27 secondary
Perkins allocation (an 18-page PDF held at _meta/snapshots/ny-perkins-allocations-2026-27.pdf).

The PDF's two Calibri faces (SJETGO+Calibri regular, BHSQCW+Calibri-Bold) draw ligature glyphs whose text the file gets wrong:
four glyph codes have no Unicode mapping (pdftotext writes U+FFFD: 26 uses) and the "tt" glyph (code 0x01A9) is mapped to a
single "t" (23 uses, "Platsburgh" for Plattsburgh). The tables below are what was proven for each of the 49 uses (the glyph
code in the content stream, its width against the plain letters, the rendered page and, where the word is printed intact
elsewhere, that print); they are written here from the rendered pages, not computed from the module. The second method of the row
check is the word boxes of `pdftotext -bbox`, the first is `pdftotext -layout`."""
import importlib
import re
import subprocess
from collections import Counter
from pathlib import Path

import pytest
import yaml

from corpus_toolkit import pdf_ligatures
from src import states

NY = importlib.import_module("src.states.new-york")
ROOT = Path(__file__).resolve().parent.parent.parent
PDF = (ROOT / "_meta" / "snapshots" / "ny-perkins-allocations-2026-27.pdf").read_bytes()
PAGE_1 = (ROOT / "tests" / "fixtures" / "pdf-pages" / "ny-allocations-page-1.pdf").read_bytes()
DC_PAGE = (ROOT / "tests" / "fixtures" / "pdf-pages" / "dc-plan-page-48.pdf").read_bytes()
WHOLE = {"section_start": "2026-2027 Perkins Allocations", "section_end_before": "(end of file)"}
HOLE = "�"

# page -> [(the word as the text layer has it, the word the page prints, uses on that page)], read from the rendered pages
PROVEN = {
    1: [("alloca" + HOLE + "ons", "allocations", 2), ("legisla" + HOLE + "on", "legislation", 2),
        ("popula" + HOLE + "on", "population", 1), ("Sec" + HOLE + "on", "Section", 1), ("defini" + HOLE + "on", "definition", 1),
        ("Cataraugus", "Cattaraugus", 2)],
    2: [("Sco" + HOLE + "a", "Scotia", 1), ("Roterdam", "Rotterdam", 1), ("Endicot", "Endicott", 1)],
    3: [("Ellicotville", "Ellicottville", 1), ("Cataraugus", "Cattaraugus", 1), ("Litle", "Little", 1), ("Platsburgh", "Plattsburgh", 1)],
    4: [("A" + HOLE + "on", "Afton", 1)],
    5: [("Fron" + HOLE + "er", "Frontier", 1), ("Wes" + HOLE + "ield", "Westfield", 1), ("Ins" + HOLE + "tute", "Institute", 1)],
    6: [("Charlote", "Charlotte", 1), ("Jewet", "Jewett", 1)],
    7: [("Litle", "Little", 1)],
    8: [("A" + HOLE + "ca", "Attica", 1), ("Pitsford", "Pittsford", 1), ("Henrieta", "Henrietta", 1)],
    9: [("Levitown", "Levittown", 1), ("Hewlet", "Hewlett", 1)],
    10: [("Har" + HOLE + "ord", "Hartford", 1), ("U" + HOLE + "ca", "Utica", 1), ("Chitenango", "Chittenango", 1), ("Dewit", "Dewitt", 1)],
    11: [("Lafayete", "Lafayette", 1), ("Fayeteville", "Fayetteville", 1), ("Cli" + HOLE + "on", "Clifton", 1), ("Wolcot", "Wolcott", 1)],
    12: [("Whea" + HOLE + "ield", "Wheatfield", 1)],
    13: [("Britonkill", "Brittonkill", 1)],
    14: [("Cli" + HOLE + "on", "Clifton", 1)],
    15: [("Pratsburgh", "Prattsburgh", 1), ("Eten", "Etten", 1)],
    16: [("Ma" + HOLE + "tuck", "Mattituck", 1), ("Hun" + HOLE + "ngton", "Huntington", 2), ("Mon" + HOLE + "cello", "Monticello", 1)],
    17: [("Sauger" + HOLE + "es", "Saugerties", 1), ("S" + HOLE + "llwater", "Stillwater", 1), ("Har" + HOLE + "ord", "Hartford", 1)],
    18: [("Has" + HOLE + "ngs", "Hastings", 1)],
}


def read():
    return states.to_text(PDF, "pdf", "procedure", jurisdiction="new-york", slice_=WHOLE, host="www.nysed.gov")


def pdftotext(mode, raw=PDF):
    out = subprocess.run(["pdftotext", mode, "-", "-"], input=raw, capture_output=True, check=True).stdout.decode("utf-8")
    pages = out.split("\f")
    return pages[:-1] if not pages[-1].strip() else pages


def bbox_pages():
    """The pages as rows of words by position (`pdftotext -bbox`: every word with its box; words whose boxes share a baseline, within
    3 points, are one row, left to right): a method that reads neither the layout nor the stream order."""
    import html
    out = subprocess.run(["pdftotext", "-bbox", "-", "-"], input=PDF, capture_output=True, check=True).stdout.decode("utf-8")
    pages = []
    for block in out.split("<page ")[1:]:
        words = [(float(y), float(x), html.unescape(w)) for x, y, _, _, w in
                 re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', block)]
        words.sort()
        rows, last = [], None
        for y, x, w in words:
            if last is None or y - last > 3:
                rows.append([])
            rows[-1].append((x, w))
            last = y
        pages.append("\n".join(" ".join(w for _, w in sorted(row)) for row in rows))
    return pages


def restored_pages(pages):
    """The text of `pdftotext` page by page, each use of PROVEN written as the page prints it (a literal substitution, whole words)."""
    out = []
    for number, text in enumerate(pages, 1):
        text = text.translate(str.maketrans({"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi"}))
        for short, word, uses in PROVEN.get(number, []):
            text, n = re.subn(rf"(?<![^\W\d_]){re.escape(short)}(?![^\W\d_])", word, text)
            assert n == uses, (number, short, n)
        out.append(text)
    return out


# ---- the 49 uses ------------------------------------------------------------------------------------------------------------

def test_the_proven_table_holds_26_holes_and_23_tt_uses():
    uses = [(s, n) for page in PROVEN.values() for s, _, n in page]
    assert sum(n for s, n in uses if HOLE in s) == 26
    assert sum(n for s, n in uses if HOLE not in s) == 23


def test_every_hole_and_every_tt_use_is_written_as_the_page_prints_it_and_nothing_else_changes():
    """Token for token the document is pdftotext's text of each page with the 49 proven words written out (the substitution is
    made here, page by page, from PROVEN); a replacement character or a short place name left anywhere would differ."""
    text = read()
    assert HOLE not in text
    want = "\n".join(restored_pages(pdftotext("-layout")))
    assert text.split() == want.split()


@pytest.mark.parametrize("short", ["Platsburgh", "Litle", "Ellicotville", "Cataraugus", "Charlote", "Jewet", "Hewlet", "Wolcot",
                                   "Endicot", "Chitenango", "Dewit", "Lafayete", "Fayeteville", "Pitsford", "Henrieta", "Levitown",
                                   "Pratsburgh", "Eten", "Britonkill", "Roterdam"])
def test_no_tt_place_name_is_left_one_letter_short(short):
    assert not re.search(rf"(?<![^\W\d_]){short}(?![^\W\d_])", read())


def test_the_place_names_the_page_prints_are_in_the_rows():
    rows = set(parse_rows(read()))
    names = {name for _, name, _ in rows}
    for name in ("Cattaraugus-Little Valley CSD", "Plattsburgh City SD", "Van Etten CSD", "Mattituck-Cutchogue UFSD",
                 "Attica CSD", "Utica City SD", "Hastings-On-Hudson UFSD", "Brittonkill", "Springville-Griffith Institute CSD",
                 "Westfield CSD", "Afton CSD", "Wheatfield"):
        assert any(name in n for n in names) or name in read(), name
    assert "CATTARAUGUS-ALLEGANY-ERIE-WYOMING BOCES" in names           # capitals: no tt glyph in it, printed whole


def test_the_ligature_glyph_proof_is_the_pdfs_exact_page_and_count_per_face():
    assert NY.LIGATURE_GLYPHS == {
        ("SJETGO+Calibri", 0x01A9): {1: 2},
        ("BHSQCW+Calibri-Bold", 0x01A9): {2: 2, 3: 4, 6: 2, 7: 1, 8: 2, 9: 2, 10: 2, 11: 3, 13: 1, 15: 2}}
    for glyph in pdf_ligatures.wide_glyph_uses(PDF):
        assert NY.LIGATURE_GLYPHS[(glyph.font, glyph.code)] == glyph.pages


def drawn_codes():
    """Every code of a composite font the PDF draws, with the text its ToUnicode map gives, read with pypdf from the content streams."""
    import io

    from pypdf import PdfReader
    from pypdf.generic import ContentStream
    reader = PdfReader(io.BytesIO(PDF))
    seen: dict[tuple[str, int], str] = {}
    for page in reader.pages:
        fonts = page["/Resources"]["/Font"].get_object()
        current = None
        for operands, op in ContentStream(page.get_contents(), reader).operations:
            if op == b"Tf":
                current = fonts[operands[0]].get_object()
            elif op in (b"Tj", b"TJ") and current["/Subtype"] == "/Type0":
                cmap = pdf_ligatures._to_unicode_map(current["/ToUnicode"].get_object().get_data())
                for s in ([operands[0]] if op == b"Tj" else [x for x in operands[0] if not isinstance(x, (int, float))]):
                    data = getattr(s, "original_bytes", None) or bytes(s)
                    for i in range(0, len(data) - 1, 2):
                        code = int.from_bytes(data[i:i + 2], "big")
                        seen[(str(current["/BaseFont"]).lstrip("/"), code)] = cmap.get(code)
    return seen


def test_no_other_glyph_of_the_two_faces_is_one_the_text_layer_gets_wrong():
    """Every code a face draws reads as one character (letter, digit, punctuation or an f-ligature code point the reader writes as
    its letters) except the four codes with no mapping and the "tt" code, which reads as "t": those are the proven ones. No code
    reads as a capital that stands for two letters ("Th"), and none is unmapped."""
    odd = {k: v for k, v in drawn_codes().items() if v is None or len(v) != 1 or v == HOLE}
    assert {code for _, code in odd} == {332, 414, 415, 427}
    assert all(v == HOLE for v in odd.values())
    assert {(f, c) for (f, c), v in drawn_codes().items() if v == "t" and c != 410} == {
        ("SJETGO+Calibri", 425), ("BHSQCW+Calibri-Bold", 425)}


# ---- the proof is bound to this PDF -----------------------------------------------------------------------------------------

def test_another_pdf_is_refused_not_rewritten():
    """Page 1 alone (the stub's own fixture) has the regular face's two uses and none of the bold face's 21: the proof does not
    cover it, so the reader raises instead of applying a proof made for the whole file."""
    with pytest.raises(ValueError, match="never draws"):
        states.to_text(PAGE_1, "pdf", "procedure", jurisdiction="new-york", slice_=WHOLE, host="www.nysed.gov")
    with pytest.raises(ValueError):
        states.to_text(DC_PAGE, "pdf", "procedure", jurisdiction="new-york", slice_=WHOLE, host="www.nysed.gov")


def test_a_word_is_restored_only_on_its_page_and_only_as_often_as_proven():
    pages = ["x"] * 18
    pages[3] = "800000054009   A" + HOLE + "on CSD"
    pages[6] = "Litle Falls"
    ok = NY.restore_words({4: [("A" + HOLE + "on", "Afton", 1)], 7: [("Litle", "Little", 1)]}, pages)
    assert ok[3] == "800000054009   Afton CSD" and ok[6] == "Little Falls" and ok[0] == "x"
    with pytest.raises(ValueError, match="page 7"):
        NY.restore_words({7: [("Litle", "Little", 2)]}, pages)                    # prints it once, the proof says twice
    with pytest.raises(ValueError, match="page 3"):
        NY.restore_words({3: [("Litle", "Little", 1)]}, pages)                    # not printed on that page
    pages[6] = "Litle Litle"
    with pytest.raises(ValueError, match="page 7"):
        NY.restore_words({7: [("Litle", "Little", 1)]}, pages)                    # prints it twice, the proof says once
    pages[6] = "Litleton"
    with pytest.raises(ValueError, match="page 7"):
        NY.restore_words({7: [("Litle", "Little", 1)]}, pages)                    # only a whole word counts


def test_a_replacement_character_the_proof_does_not_name_stops_the_reader():
    pages = ["a" + HOLE + "b", "x"]
    with pytest.raises(ValueError, match="U\\+FFFD"):
        NY.restore_words({}, pages)


def test_the_slice_is_the_whole_file_or_the_cut_is_refused():
    with pytest.raises(ValueError, match="whole"):
        states.to_text(PDF, "pdf", "procedure", jurisdiction="new-york", slice_={"section_start": "Capital Region BOCES",
                       "section_end_before": "(end of file)"}, host="www.nysed.gov")


# ---- every row and figure, by a second method -------------------------------------------------------------------------------

ROW = re.compile(r"^\s*(\d{12})\s+(\S.*?)\s+(\$[\d,]+|-)\s*$")
TOTAL = re.compile(r"^\s*SERVICE AREA TOTAL\s+(\$[\d,]+)\s*$")


def parse_rows(text):
    return [(m.group(1), " ".join(m.group(2).split()), m.group(3)) for line in text.splitlines() if (m := ROW.match(line))]


def dollars(cell):
    return 0 if cell == "-" else int(cell.replace("$", "").replace(",", ""))


def test_every_row_and_figure_agrees_between_pdftotext_layout_and_the_word_boxes():
    """First method: the document (pdftotext -layout). Second: the words of `pdftotext -bbox` grouped into rows by their baselines
    (`pdftotext -raw` stores page 1's eleven first rows as columns, so it cannot give a row), restored by the same table. Every row (id, recipient, amount) is the same (the order is the same), and no printed line that starts with a 12-digit id is
    missed by the row pattern."""
    first = parse_rows(read())
    second = parse_rows("\n".join(restored_pages(bbox_pages())))
    assert len(first) == len(second) == 673 and first == second
    assert sum(1 for line in read().splitlines() if re.match(r"^\s*\d{12}\b", line)) == len(first)
    assert all(re.fullmatch(r"8000\d{8}", i) for i, _, _ in first) and len({i for i, _, _ in first}) == len(first)


def test_each_service_area_adds_up_to_the_total_the_page_prints():
    """A figure dropped, joined to another or misread would break the sum: the rows between one BOCES header and its
    `SERVICE AREA TOTAL` line add up to that total to within the rounding of the printed dollars (the Department prints each row
    to the dollar, so a sum may differ by up to half a dollar a row: held, 11 areas match exactly and 26 differ by 1 or 2)."""
    area, checked = [], 0
    for line in read().splitlines():
        if m := ROW.match(line):
            if m.group(3) == "-":            # a BOCES's own line: it opens a service area and carries no figure
                area = []
            else:
                area.append(dollars(m.group(3)))
        elif m := TOTAL.match(line):
            assert abs(sum(area) - dollars(m.group(1))) <= min(2, len(area) / 2), line
            checked += 1
            area = []
    assert checked == 37 == sum(1 for i, _, c in parse_rows(read()) if c == "-") - 0


# ---- the entry and its document ---------------------------------------------------------------------------------------------

SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "new-york.yml").read_text(encoding="utf-8"))["sources"]
ENTRY = next(s for s in SEED if s["id"] == "ny-perkins-allocations-2026-27")
DOC = ROOT / "procedures" / "new-york" / "ny-perkins-allocations-2026-27.md"


def test_the_entry_is_a_document_cut_as_the_whole_file_and_opens_on_its_title():
    assert not ENTRY.get("stub") and not ENTRY.get("stub_reason")
    assert ENTRY["doc_type"] == "procedure" and ENTRY["format"] == "pdf"
    assert ENTRY["slice"] == WHOLE and ENTRY["identity_text"] == "2026-2027 Perkins Allocations"
    assert read().splitlines()[0].strip() == "2026-2027 Perkins Allocations"


def test_the_document_is_dated_by_its_fetch_and_its_note_says_what_was_restored_and_on_what_evidence():
    text = DOC.read_text(encoding="utf-8")
    front = yaml.safe_load(text.split("---")[1])
    assert front["retrieved"] == "2026-12-05" and front["last_verified"] == "" and front["verified_by"] == ""
    note = " ".join(front["conversion_notes"].split())
    for must in ("26 replacement characters", "23", "0x01A9", "SJETGO+Calibri", "BHSQCW+Calibri-Bold", "Cattaraugus", "Van Etten",
                 "glyph code", "width", "rendered", "pages 2 to 15",
                 "585 against 593", "557 against 564", "No other place name has a second printing"):
        assert must in note, must
    assert HOLE not in text
    assert f"## Full text\n\n{read().rstrip()}\n" in text
