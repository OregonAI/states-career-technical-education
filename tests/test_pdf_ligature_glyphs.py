"""Seam: `src.pdf_ligatures` and the two readers that call it, `ingest_common.pdf_to_text` and `perkins_pdf.layout_pages`.

A PDF font can map a ligature glyph that prints two letters ("tt") to ONE letter in its ToUnicode map, so `pdftotext` writes
"Commitee" for "Committee" and nothing marks it (the District of Columbia plan, glyph 0x01A9 of its Calibri subset). The check
finds a glyph that is USED in a content stream, maps to one of t f i l h, and is at least 1.3 times as wide as that font's plain
glyph for the letter, and the readers refuse such a PDF (the source becomes a stub) unless the caller proves a mapping for it or a
named, dated clearance records that the glyph was examined and its words are intact. Synthetic PDFs (`pdfsynth`) test each rule
alone; the District of Columbia page 48 (a real page, cut verbatim) tests the readers."""
import hashlib
from pathlib import Path

import pytest
import yaml

import pdfsynth as syn
from src import pdf_ligatures
from src.ingest_common import pdf_to_text
from src.pdf_ligatures import check_ligature_glyphs, wide_glyph_uses
from src.perkins_pdf import layout_pages

ROOT = Path(__file__).resolve().parent.parent
PAGE_48 = (ROOT / "tests" / "fixtures" / "pdf-pages" / "dc-plan-page-48.pdf").read_bytes()
DC_GLYPH = ("VGVLAX+Calibri", 0x01A9)
DC_HOLES = {"addi�onal": "additional"}          # replaced below by the module's own list where the real page is read


def one_page(fonts, content):
    return syn.pdf([(fonts, content)])


CALIBRI = syn.type0_font("AAAAAA+Calibri", {1: 335, 2: 634, 3: 500, 4: 250}, {1: "t", 2: "t", 3: "e", 4: " "})


def test_a_used_glyph_that_reads_as_t_and_is_twice_as_wide_is_found():
    raw = one_page({"F1": CALIBRI}, "BT /F1 12 Tf " + syn.hexstr(3, 3, 1) + " Tj " + syn.hexstr(2) + " Tj ET")
    [g] = wide_glyph_uses(raw)
    assert (g.font, g.code, g.letter, g.width, g.plain, g.pages) == ("AAAAAA+Calibri", 2, "t", 634, 335, {1: 1})
    assert g.uses == 1 and round(g.ratio, 2) == 1.89


def test_a_wide_glyph_nothing_draws_is_not_a_finding():
    """The font holds the code but no content stream shows it: the text cannot lack a letter because of it."""
    assert wide_glyph_uses(one_page({"F1": CALIBRI}, "BT /F1 12 Tf " + syn.hexstr(3, 3, 1) + " Tj ET")) == []


def test_uses_are_counted_per_page_in_all_the_ways_a_string_is_shown():
    content = "BT /F1 12 Tf [" + syn.hexstr(3, 2) + " -20 " + syn.hexstr(2) + "] TJ " + syn.hexstr(2) + " ' ET"
    raw = syn.pdf([({"F1": CALIBRI}, "BT /F1 12 Tf " + syn.hexstr(3, 1, 1, 1, 1) + " Tj ET"), ({"F1": CALIBRI}, content)])
    [g] = wide_glyph_uses(raw)
    assert g.pages == {2: 3}


def test_the_limit_is_one_and_three_tenths_of_the_plain_glyph():
    def ratio(wide):
        f = syn.type0_font("BBBBBB+Calibri", {1: 100, 2: wide}, {1: "t", 2: "t"})
        return wide_glyph_uses(one_page({"F1": f}, "BT /F1 12 Tf " + syn.hexstr(1, 1, 2) + " Tj ET"))
    assert ratio(129) == [] and len(ratio(130)) == 1


@pytest.mark.parametrize("letter", ["t", "f", "i", "l", "h"])
def test_each_of_the_five_letters_is_watched(letter):
    f = syn.type0_font("CCCCCC+Font", {1: 100, 2: 200}, {1: letter, 2: letter})
    assert [g.letter for g in wide_glyph_uses(one_page({"F1": f}, "BT /F1 12 Tf " + syn.hexstr(1, 1, 2) + " Tj ET"))] == [letter]


def test_the_reference_is_the_narrowest_code_the_pdf_draws_never_one_nothing_draws():
    """A scanned or OCR font gives each measured glyph its own code and width: the narrowest "t" code of such a font may never be
    drawn, and ordinary letters must not read as "1.4 times" it (Hawaii, Courier New with eleven codes for "t")."""
    f = syn.type0_font("HHHHHH+Courier", {1: 420, 2: 576, 3: 560}, {1: "t", 2: "t", 3: "t"})
    assert wide_glyph_uses(one_page({"F1": f}, "BT /F1 12 Tf " + syn.hexstr(2, 2, 2, 3) + " Tj ET")) == []


def test_the_reference_is_the_narrowest_drawn_code_however_often_each_is_drawn():
    f = syn.type0_font("IIIIII+Font", {1: 100, 2: 200}, {1: "t", 2: "t"})
    [g] = wide_glyph_uses(one_page({"F1": f}, "BT /F1 12 Tf " + syn.hexstr(1, 2, 2, 2) + " Tj ET"))
    assert (g.code, g.plain, g.pages) == (2, 100, {1: 3})


def test_the_count_is_over_the_whole_pdf_not_one_page():
    f = syn.type0_font("JJJJJJ+Font", {1: 100, 2: 200}, {1: "t", 2: "t"})
    raw = syn.pdf([({"F1": f}, "BT /F1 12 Tf " + syn.hexstr(1, 1, 1) + " Tj ET"), ({"F1": f}, "BT /F1 12 Tf " + syn.hexstr(2, 2) + " Tj ET")])
    assert [g.pages for g in wide_glyph_uses(raw)] == [{2: 2}]


def test_a_font_written_again_on_every_page_is_one_font():
    """Page 1 draws the plain "t" often, page 2 (its own copy of the same font) the wide code: the reference is counted over both."""
    def font():
        return syn.type0_font("LLLLLL+Font", {1: 100, 2: 200}, {1: "t", 2: "t"})
    raw = syn.pdf([({"F1": font()}, "BT /F1 12 Tf " + syn.hexstr(1, 1, 1, 1) + " Tj ET"), ({"F1": font()}, "BT /F1 12 Tf " + syn.hexstr(2, 2) + " Tj ET")])
    [g] = wide_glyph_uses(raw)
    assert (g.code, g.pages) == (2, {2: 2})


def test_a_ligature_drawn_more_often_than_the_plain_letter_is_found():
    f = syn.type0_font("KKKKKK+Font", {1: 100, 2: 200}, {1: "t", 2: "t"})
    [g] = wide_glyph_uses(one_page({"F1": f}, "BT /F1 12 Tf " + syn.hexstr(1, 2, 2) + " Tj ET"))
    assert (g.code, g.pages) == (2, {1: 2})


def test_blind_spot_a_font_that_draws_the_ligature_and_never_the_plain_letter_is_not_judged():
    f = syn.type0_font("MMMMMM+Font", {1: 100, 2: 200}, {1: "t", 2: "t"})
    assert wide_glyph_uses(one_page({"F1": f}, "BT /F1 12 Tf " + syn.hexstr(2, 2) + " Tj ET")) == []


def test_a_form_xobject_that_draws_with_the_font_the_page_selected_is_examined():
    """The form has no Tf of its own: it draws with the page's current font, as a PDF may."""
    raw = syn.pdf([({"F1": CALIBRI}, "BT /F1 12 Tf ET q /Fm0 Do Q")], form=("Fm0", {}, "BT " + syn.hexstr(1, 1, 2) + " Tj ET"))
    [g] = wide_glyph_uses(raw)
    assert (g.code, g.pages) == (2, {1: 1})


def test_a_glyph_for_any_other_letter_or_for_two_letters_is_not_this_checks_business():
    for target in ("e", "tt", "fi", "ﬁ", "ff"):          # "ff" is the blind spot of an "ffi" glyph mapped to two of its three letters
        f = syn.type0_font("DDDDDD+Font", {1: 100, 2: 300, 3: 100}, {1: "e", 2: target, 3: "t"})
        assert wide_glyph_uses(one_page({"F1": f}, "BT /F1 12 Tf " + syn.hexstr(2) + " Tj ET")) == []


def test_blind_spot_a_font_with_no_plain_glyph_of_the_letter_to_compare_with_is_not_judged():
    f = syn.type0_font("EEEEEE+Font", {2: 634, 3: 500}, {2: "t", 3: "e"})
    assert wide_glyph_uses(one_page({"F1": f}, "BT /F1 12 Tf " + syn.hexstr(2) + " Tj ET")) == []


def test_blind_spot_a_font_with_no_unicode_map_is_not_judged():
    f = syn.type0_font("FFFFFF+Font", {1: 335, 2: 634}, None)
    assert wide_glyph_uses(one_page({"F1": f}, "BT /F1 12 Tf " + syn.hexstr(2) + " Tj ET")) == []


def test_a_simple_font_with_one_byte_codes_is_read_too():
    f = syn.simple_font("GGGGGG+Font", 1, [335, 634], {1: "t", 2: "t"})
    [g] = wide_glyph_uses(one_page({"F1": f}, "BT /F1 12 Tf (\\001\\001\\001\\002\\002) Tj ET"))
    assert (g.code, g.pages) == (2, {1: 2})


def test_a_glyph_drawn_inside_a_form_xobject_counts_on_the_page_that_draws_it():
    raw = syn.pdf([({}, "q /Fm0 Do Q /Fm0 Do")], form=("Fm0", {"F9": CALIBRI}, "BT /F9 12 Tf " + syn.hexstr(1, 1, 1, 2) + " Tj ET"))
    [g] = wide_glyph_uses(raw)
    assert g.pages == {1: 2}


def test_resources_a_page_inherits_from_the_page_tree_are_read():
    raw = syn.pdf([({"F1": CALIBRI}, "BT /F1 12 Tf " + syn.hexstr(1, 1, 2) + " Tj ET")], inherit=True)
    assert [g.pages for g in wide_glyph_uses(raw)] == [{1: 1}]


def _without_xref(whole: bytes) -> bytes:
    """What the hand-built state fixtures look like: the objects and a trailer, no cross-reference table and no startxref."""
    return whole[:whole.index(b"xref\n0 ")] + whole[whole.index(b"trailer"):whole.index(b"startxref")]


def test_a_pdf_with_no_cross_reference_table_is_still_examined():
    """poppler reads a PDF that lacks its cross-reference table (several state tests hand-build such pages); the check reads it
    by scanning for its objects, so a wide glyph in it is found and a page without fonts passes."""
    whole = syn.pdf([({"F1": CALIBRI}, "BT /F1 12 Tf " + syn.hexstr(1, 1, 2) + " Tj ET")])
    assert [g.code for g in wide_glyph_uses(_without_xref(whole))] == [2]
    assert wide_glyph_uses(_without_xref(syn.pdf([({}, "BT ET")]))) == []


def test_a_pdf_that_pypdf_cannot_read_is_refused_not_passed():
    with pytest.raises(ValueError, match="cannot be read"):
        wide_glyph_uses(b"%PDF-1.7 not a pdf")


# ---- the refusal, the proven mapping and the clearance --------------------------------------------------------------

DC_RAW = one_page({"F1": CALIBRI}, "BT /F1 12 Tf " + syn.hexstr(3, 1, 1, 1, 2, 2) + " Tj ET")
KEY = ("AAAAAA+Calibri", 2)


def clearance(raw=DC_RAW, **over):
    rec = {"pdf_sha256": hashlib.sha256(raw).hexdigest(), "snapshots": ["x-synthetic"], "name": "x-synthetic-calibri-t",
           "date": "2026-12-11", "evidence": "the words it sits in read intact", "glyphs": 1, "uses": 2}
    return [{**rec, **over}]


def test_a_found_glyph_refuses_and_the_message_says_what_to_do():
    with pytest.raises(ValueError, match=r"AAAAAA\+Calibri.*0x0002.*'t'.*2 use.*stub"):
        check_ligature_glyphs(DC_RAW, clearances=[])


def test_a_proven_mapping_lets_the_pdf_through_only_with_the_uses_it_proved():
    check_ligature_glyphs(DC_RAW, proven={KEY: {1: 2}}, clearances=[])
    for wrong in ({1: 1}, {1: 3}, {2: 2}, {}):
        with pytest.raises(ValueError, match="proof"):
            check_ligature_glyphs(DC_RAW, proven={KEY: wrong}, clearances=[])


def test_a_proof_for_another_glyph_does_not_cover_this_one():
    with pytest.raises(ValueError, match="stub"):
        check_ligature_glyphs(DC_RAW, proven={("AAAAAA+Calibri", 9): {1: 2}}, clearances=[])


def test_a_proof_naming_a_glyph_the_pdf_never_draws_is_refused():
    """The proof must still describe the PDF: a glyph it names that the PDF does not draw means it is for another file."""
    with pytest.raises(ValueError, match=r"never draws|does not draw"):
        check_ligature_glyphs(DC_RAW, proven={KEY: {1: 2}, ("AAAAAA+Calibri", 9): {1: 2}}, clearances=[])
    with pytest.raises(ValueError, match=r"never draws|does not draw"):
        check_ligature_glyphs(one_page({"F1": CALIBRI}, "BT /F1 12 Tf " + syn.hexstr(3) + " Tj ET"), proven={KEY: {1: 2}}, clearances=[])


def test_a_clearance_lets_the_pdf_through_by_its_hash_and_the_glyphs_and_uses_it_examined():
    check_ligature_glyphs(DC_RAW, clearances=clearance())


def test_a_clearance_of_other_bytes_or_another_count_does_not_count():
    """The glyph set is a function of the bytes, so a count that differs means the rule now finds something the record
    did not examine (or the file changed): the PDF is refused until it is examined again."""
    for over in ({"pdf_sha256": "0" * 64}, {"uses": 3}, {"glyphs": 2}):
        with pytest.raises(ValueError, match="stub"):
            check_ligature_glyphs(DC_RAW, clearances=clearance(**over))


def test_a_clearance_does_not_cover_a_glyph_the_caller_did_not_prove_beyond_the_ones_it_examined():
    two = syn.type0_font("AAAAAA+Calibri", {1: 335, 2: 634, 3: 500, 5: 700, 6: 400}, {1: "t", 2: "t", 3: "e", 5: "f", 6: "f"})
    raw = one_page({"F1": two}, "BT /F1 12 Tf " + syn.hexstr(1, 1, 6, 6, 2, 5) + " Tj ET")
    with pytest.raises(ValueError, match="stub"):
        check_ligature_glyphs(raw, clearances=clearance(raw, glyphs=1, uses=1))
    check_ligature_glyphs(raw, clearances=clearance(raw, glyphs=2, uses=2))


def test_a_clearance_must_name_itself_date_itself_and_give_evidence(tmp_path):
    path = tmp_path / "c.yml"
    for missing in ("name", "date", "evidence", "glyphs", "uses", "pdf_sha256"):
        rec = clearance()[0]
        del rec[missing]
        path.write_text(yaml.safe_dump({"clearances": [rec]}))
        with pytest.raises(ValueError, match=missing):
            pdf_ligatures.load_clearances(path)
    path.write_text(yaml.safe_dump({"clearances": clearance(evidence="  ")}))
    with pytest.raises(ValueError, match="evidence"):
        pdf_ligatures.load_clearances(path)
    path.write_text(yaml.safe_dump({"clearances": clearance(date="yesterday")}))
    with pytest.raises(ValueError, match="date"):
        pdf_ligatures.load_clearances(path)
    for bad in ({"pdf_sha256": "abc"}, {"glyphs": "one"}, {"uses": -2}, {"glyphs": 1.5}, {"snapshots": "x-synthetic"},
                {"snapshots": [3]}, {"name": 7}):
        path.write_text(yaml.safe_dump({"clearances": clearance(**bad)}))
        with pytest.raises(ValueError, match=next(iter(bad))):
            pdf_ligatures.load_clearances(path)
    path.write_text(yaml.safe_dump({"clearances": clearance()}))
    assert pdf_ligatures.load_clearances(path)[0]["name"] == "x-synthetic-calibri-t"


def test_the_readers_look_the_clearance_up_in_the_record_file(tmp_path, monkeypatch):
    path = tmp_path / "c.yml"
    path.write_text(yaml.safe_dump({"clearances": clearance(PAGE_48, glyphs=1, uses=3)}))
    monkeypatch.setattr(pdf_ligatures, "CLEARANCES_PATH", path)
    check_ligature_glyphs(PAGE_48)


# ---- the two readers, over a real page ---------------------------------------------------------------------------------

def holes():
    from src import states
    return states.modules()["district-of-columbia"].LIGATURE_HOLES


def test_the_dc_page_has_the_glyph_three_times():
    [g] = wide_glyph_uses(PAGE_48)
    assert (g.font, g.code, g.letter, g.pages) == (*DC_GLYPH, "t", {1: 3})
    assert g.width == 634 and g.plain == 335


def test_pdf_to_text_refuses_a_pdf_with_such_a_glyph():
    with pytest.raises(ValueError, match=r"VGVLAX\+Calibri.*0x01A9.*stub"):
        pdf_to_text(PAGE_48, ligature_holes=holes())


def test_pdf_to_text_reads_it_when_the_caller_proves_the_glyph():
    text = pdf_to_text(PAGE_48, ligature_holes=holes(), ligature_glyphs={DC_GLYPH: {1: 3}})
    assert "Commitee" in text           # the reader does not rewrite; the caller that proved the glyph restores the words


def test_layout_pages_refuses_a_pdf_with_such_a_glyph():
    with pytest.raises(ValueError, match=r"VGVLAX\+Calibri.*0x01A9.*stub"):
        layout_pages(PAGE_48)


def test_layout_pages_reads_it_when_the_caller_proves_the_glyph():
    [page] = layout_pages(PAGE_48, ligature_glyphs={DC_GLYPH: {1: 3}})
    assert "Commitee" in page


def test_a_pdf_without_such_a_glyph_reads_as_before():
    plain = (ROOT / "tests" / "fixtures" / "pdf-pages" / "al-cos-hosp-2024-page-5.pdf").read_bytes()
    assert wide_glyph_uses(plain) == []
    assert layout_pages(plain) and pdf_to_text(plain)
