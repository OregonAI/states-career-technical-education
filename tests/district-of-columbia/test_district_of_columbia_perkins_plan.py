"""Seam: src.states (to_text, check_identity, source_version, extra_notes) for the blocks of the District of Columbia's
Perkins V state plan, which OSSE posts as one PDF (233 pages) cut at the Plan Guide's blocks and the plan's appendices.

The fixture tests/fixtures/district-of-columbia/perkins-plan-pages.pdf is eighteen pages of the PDF fetched 2026-12-04
through the corpus Fetcher (its pages 1, 2, 4, 5, 6, 13, 21, 22, 51, 58, 64, 68, 78, 81, 82, 94, 232 and 233: title page and
table of contents, the cover page, the opening of the overview and of blocks II.A, II.B, II.C and II.D, the Assurances
page, the SDPL form, the Appendix A and B title pages and the Secretary of Education's letter), written out by
Ghostscript because the whole file is 10 MB. `pdftotext -layout` of the eighteen pages is identical, character for
character, to those pages of the original, except three interleaved lines of page 51 (a prompt printed under Text Box 4)
which the rewrite orders differently; `pdftotext -raw` of that page is identical. cte-closure-guidance.pdf is a different instrument, unchanged bytes."""
import importlib
from pathlib import Path

import pytest

from src import states

DC = importlib.import_module("src.states.district-of-columbia")
FIX = Path(__file__).resolve().parent.parent / "fixtures" / "district-of-columbia"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()
OTHER = (FIX / "cte-closure-guidance.pdf").read_bytes()

COVER = {"section_start": "DISTRICT OF COLUMBIA\nCAREER AND TECHNICAL\nEDUCATION STATE PLAN",
         "section_end_before": "Overview of Perkins V and the State Plan"}
BLOCK_A = {"section_start": "NARRATIVE DESCRIPTIONS\nPlan Development and Consultation",
           "section_end_before": "Program Administration and Implementation"}
BLOCK_B = {"section_start": "Program Administration and Implementation", "section_end_before": "Fiscal Responsibility"}
BLOCK_C = {"section_start": "Fiscal Responsibility", "section_end_before": "Accountability for Results"}
BLOCK_D = {"section_start": "Accountability for Results",
           "section_end_before": "III. Assurances, Certificates, and Other Forms"}
LETTER = {"section_start": "THE SECRETARY OF EDUCATION", "section_end_before": "<end of file>"}


def cut(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="district-of-columbia", slice_=slice_,
                          host="osse.dc.gov")


def lines_of(text):
    return [" ".join(l.split()) for l in text.splitlines()]


def src(title, slice_, **more):
    return {"id": "dc-perkins-plan-x", "jurisdiction": "district-of-columbia", "doc_type": "perkins_plan",
            "title": title, "citation": "District of Columbia Perkins V State Plan, FY 2024-27", "slice": slice_,
            "format": "pdf", **more}


# ---- where a block starts and stops ---------------------------------------------------------------

def test_the_cover_block_runs_from_the_title_page_to_the_line_before_the_overview():
    text = cut(COVER)
    assert text.startswith(" DISTRICT OF COLUMBIA\nCAREER AND TECHNICAL\nEDUCATION STATE PLAN")
    assert "I. COVER PAGE" in lines_of(text)
    assert "1. Name: Clifton Martin" in lines_of(text)
    assert "Overview of Perkins V and the State Plan" not in lines_of(text)[3:]   # the table of contents prints it with a leader
    assert "The Strengthening Career and Technical Education for the 21st Century Act" not in text


def test_a_marker_is_a_whole_printed_line_so_a_table_of_contents_row_does_not_start_a_block():
    text = cut(BLOCK_C)
    assert lines_of(text)[0] == "Fiscal Responsibility"
    assert "All programs of study must include opportunities to attain academic and technical skills" in text
    assert "Table of Contents" not in text and "Page 2 of 230" not in text


def test_block_a_stops_at_the_line_that_opens_block_b_and_leaves_out_the_guides_text_box():
    text = cut(BLOCK_A)
    assert lines_of(text)[:2] == ["NARRATIVE DESCRIPTIONS", "Plan Development and Consultation"]
    assert "Text Box 1: Statutory Requirements for State Plan Consultation" not in text
    assert "Program Administration and Implementation" not in lines_of(text)
    assert "State’s Vision for Education and Workforce Development" not in lines_of(text)


def test_the_last_block_of_the_file_stops_at_the_end_of_the_file():
    text = cut(LETTER)
    assert lines_of(text)[0] == "THE SECRETARY OF EDUCATION"
    assert text.rstrip().endswith("cc: Mr. Clifton Martin, State CTE Director")
    assert "Section 504 of the Rehabilitation Act of 1973" in text      # the letter's second page is in


def test_a_start_that_is_not_printed_as_a_whole_line_is_refused():
    with pytest.raises(ValueError, match="section_start"):
        cut({**BLOCK_D, "section_start": "Accountability"})


def test_an_end_that_is_not_printed_after_the_start_is_refused():
    with pytest.raises(ValueError, match="section_end_before"):
        cut({**BLOCK_D, "section_end_before": "VI. Nothing like this"})


# ---- the Plan Guide's prompts ----------------------------------------------------------------------

def test_the_plan_guides_prompt_wording_is_left_out_of_a_block():
    a = cut(BLOCK_A)
    assert "Describe how the State Plan was developed in consultation" not in a
    assert "requirements for State Plan consultation under section 122(c)(1) of Perkins V." not in a
    assert "OSSE is deeply committed to developing a statewide vision" in a            # the state's answer stays
    b = cut(BLOCK_B)
    assert "Provide a summary of State-supported workforce development activities" not in b
    assert "The District of Columbia supports several workforce development initiatives" in b
    d = cut(BLOCK_D)
    assert "Identify and include at least one (1) of the following indicators" not in d
    c = cut(BLOCK_C)
    assert "Describe the criteria and process for how the eligible agency will approve eligible recipients" not in c


def test_a_line_the_state_wrote_that_is_not_in_the_guides_colour_stays():
    assert "August 2023 Kickoff Meeting and Working Groups Formation" in lines_of(cut(BLOCK_A))
    assert "I. COVER PAGE" in lines_of(cut(COVER))


def test_the_xml_reader_keys_every_line_set_in_the_guides_dark_red():
    xml = ('<pdf2xml><fontspec id="1" size="18" family="X" color="#94122e"/><fontspec id="2" size="18" family="X" color="#000000"/>'
           '<page number="3"><text top="100" left="97" width="1" height="1" font="1">Describe how the plan </text>'
           '<text top="122" left="97" width="1" height="1" font="2">The state\u2019s own answer </text></page></pdf2xml>')
    assert DC._prompt_lines_from_xml(xml) == [(3, ["describehowtheplan"])]


def test_a_black_element_printed_on_a_prompts_line_is_not_part_of_its_key():
    xml = ('<pdf2xml><fontspec id="1" size="18" family="X" color="#94122e"/><fontspec id="2" size="15" family="X" color="#000000"/>'
           '<page number="1"><text top="1037" left="97" width="1" height="1" font="1">Include a copy </text>'
           '<text top="1041" left="162" width="1" height="1" font="2">(9) a description of how </text></page></pdf2xml>')
    assert DC._prompt_lines_from_xml(xml) == [(1, ["includeacopy"])]


def test_a_prompt_the_layout_text_does_not_show_stops_the_reader_instead_of_leaving_the_guides_wording_in(monkeypatch):
    monkeypatch.setattr(DC, "_prompt_lines", lambda raw: [(1, ["thislinedoesnotexist"])])
    with pytest.raises(ValueError, match="not found in the layout text"):
        cut(COVER)


# ---- the file is the plan -------------------------------------------------------------------------

def test_a_pdf_that_is_not_the_plan_is_refused():
    with pytest.raises(ValueError, match="not the District of Columbia Perkins V plan"):
        cut(BLOCK_A, OTHER)


def test_a_block_must_open_on_the_line_the_entry_cuts_at_and_print_its_own_title():
    entry = src("Plan Development and Consultation", BLOCK_A)
    states.check_identity(entry, cut(BLOCK_A), "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src("Fiscal Responsibility", BLOCK_A), cut(BLOCK_A), "pdf")


def test_an_appendix_is_checked_by_the_phrase_its_title_page_prints():
    app = {"section_start": "Appendix A", "section_end_before": "Appendix B"}
    text = cut(app)
    entry = src("Appendix A: Career and Technical Education State Approved Programs of Study", app,
                identity_text="Career and Technical Education State Approved Programs of Study")
    states.check_identity(entry, text, "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**entry, "identity_text": "Secondary Local Application"}, text, "pdf")


# ---- dates and notes --------------------------------------------------------------------------------

def test_the_title_page_date_is_the_covers_version_and_the_letters_date_is_the_letters():
    assert states.source_version(cut(COVER), "perkins_plan", "district-of-columbia", "pdf") == "May 10, 2024"
    assert states.source_version(cut(LETTER), "perkins_plan", "district-of-columbia", "pdf") == "July 9, 2024"
    assert states.source_version(cut(BLOCK_B), "perkins_plan", "district-of-columbia", "pdf") == ""


def test_the_notes_name_the_cut_and_say_the_prompts_and_the_text_boxes_were_treated_differently():
    entry = src("Plan Development and Consultation", BLOCK_A)
    notes = states.hook("district-of-columbia", "extra_notes")(entry, "pdf", cut(BLOCK_A), None, "")
    assert "from the first printed 'NARRATIVE DESCRIPTIONS Plan Development and Consultation'" in notes
    assert "to the line before the first printed 'Program Administration and Implementation'" in notes
    assert "dark red" in notes and "Text Box" in notes and "left out" in notes and "so they stay" not in notes
    letter = states.hook("district-of-columbia", "extra_notes")(src("x", LETTER), "pdf", "", None, "")
    assert "to the end of the file" in letter


# ---- a prompt printed under a text box ----------------------------------------------------------------

def test_a_prompt_that_the_layout_text_interleaves_with_a_text_box_is_removed_from_the_content_stream_reading_of_its_page():
    b = cut(BLOCK_B)
    assert "Include a copy of the comprehensive local needs assessment" not in b
    assert "eligible agency will require of eligible recipients to meet the requirements of section 134(c)" not in b
    assert "(9) a description of how the eligible recipient will address disparities" not in b       # the box's last item
    assert "Text Box 4: Statutory Requirements for Local Application" not in b  # the Guide's box is left out
    assert "Include a(9)copy" not in b                                         # the garbled interleaving is gone


def test_the_notes_of_a_block_with_such_a_page_say_how_the_page_was_read():
    entry = src("Program Administration and Implementation", BLOCK_B)
    notes = states.hook("district-of-columbia", "extra_notes")(entry, "pdf", cut(BLOCK_B), None, "")
    assert "content-stream order" in notes
    assert "content-stream order" not in states.hook("district-of-columbia", "extra_notes")(
        src("Plan Development and Consultation", BLOCK_A), "pdf", cut(BLOCK_A), None, "")


# ---- the Guide's Text Boxes (quotations of Perkins V) are left out ------------------------------------

BLOCK_D_TEXT = cut(BLOCK_D)


def test_a_text_box_is_left_out_from_its_printed_heading_to_its_closing_citation_and_the_states_text_stays():
    a = cut(BLOCK_A)
    assert "(c) PLAN DEVELOPMENT. —" not in a and "(Section 122(c)(1) of Perkins V)" not in a
    assert "(viii) individuals with disabilities; and" not in a
    assert "OSSE is deeply committed to developing a statewide visio" in a       # the state's own text before the box stays
    assert not any(l.startswith("Text Box") for l in lines_of(a))


def test_a_box_printed_on_a_page_read_in_content_stream_order_is_left_out_though_its_lines_have_no_indent():
    b = cut(BLOCK_B)
    assert "(b) CONTENTS. —The eligible agency shall determine the requirements for local applications" not in b
    assert "(Section 134(b) of Perkins V)" not in b
    assert "District of Columbia Career and Technical Education State Plan | 2024-2028" in lines_of(b)   # page 51's furniture stays


def test_a_box_and_its_footnote_go_together_and_the_text_after_them_stays():
    d = BLOCK_D_TEXT
    assert "Text Box 6: Statutory Definition of CTE Concentrator" not in d
    assert "(Section 3(12) of Perkins V)" not in d and "This means that once a student completes 2 courses" not in d
    assert "OSSE intends to collect and analyze LEA data related to this indicator for state accountability purposes." in d


def test_a_box_that_is_not_closed_by_a_statutory_closing_line_is_refused_not_cut_short():
    pages = "x\n Text Box 9: Statutory Test\n (a) GENERAL. —a provision\nThe state's own text, glued on with no gap\n"
    with pytest.raises(ValueError, match="Text Box 9"):
        DC._drop_text_boxes(pages.splitlines()[1:])


def test_the_guides_boxes_are_removed_across_a_page_break_keeping_the_page_furniture():
    lines = ["state text", "", " Text Box 9: Statutory Test", " (a) one —", "    (1) clause one;", "",
             "                 Page 5 of 230", "Di str ic t o f Co lu m b ia Ca r eer an d Tech n ic al Ed u c atio n S tat e Plan | 2 0 2 4 - 2 0 2 8",
             "", "    (2) clause two.", " (Section 9 of Perkins V)", "", "state text again"]
    out = DC._drop_text_boxes(lines)
    assert "".join(out).count("clause") == 0
    assert [l for l in out if l.strip()][:2] == ["state text", "                 Page 5 of 230"]
    assert out[-1] == "state text again"


def test_the_plan_block_check_is_final_so_the_shared_title_check_does_not_also_run_on_an_appendix():
    app = {"section_start": "Appendix A", "section_end_before": "Appendix B"}
    entry = src("Appendix A: Career and Technical Education State Approved Programs of Study", app,
                identity_text="Career and Technical Education State Approved Programs of Study")
    assert DC.check_identity(entry, cut(app), "pdf") is True
    assert DC.check_identity({**src("x", BLOCK_A), "doc_type": "rule"}, "", "pdf") is False


# ---- lost ligatures (#103 review S3) ---------------------------------------------------------------------------------

PAGE_48 = (Path(__file__).resolve().parent.parent / "fixtures" / "pdf-pages" / "dc-plan-page-48.pdf").read_bytes()
LOST_LIGATURE_CUT = {"section_start": "Lastly, on a regular cadence at least once every four years, OSSE CTE will conduct an analysis of the",
                     "section_end_before": "<end of file>"}


@pytest.fixture
def page_48_is_the_plan(monkeypatch):
    """Page 48 of the plan alone (cut verbatim) stands in for the file: the identity phrase is one it prints."""
    monkeypatch.setattr(DC, "_PLAN_IDENTITY", "A meeting after the completion of the first semester")
    monkeypatch.setattr(DC, "TT_WORDS", {1: ["Commitee", "commitee", "atained"]})     # the fixture's one page stands for page 48
    monkeypatch.setattr(DC, "LIGATURE_GLYPHS", {DC.TT_GLYPH: {1: 3}})


def test_a_ligature_the_pdf_font_has_no_mapping_for_is_restored_from_the_proven_list(page_48_is_the_plan):
    """Page 48 prints "ti" and "ft" ligatures that its font maps to no Unicode character: pdftotext writes U+FFFD. The
    module's LIGATURE_HOLES names every word with one (24 words, 32 holes), each proven from the PDF itself (see the
    comment on it)."""
    text = cut(LOST_LIGATURE_CUT, PAGE_48)
    assert "�" not in text
    assert "opportunities for programmatic expansion" in " ".join(lines_of(text))
    for word in ("introduction", "potentially", "identifying", "occupations", "definitions", "determination", "national"):
        assert word in text


def test_a_hole_the_list_does_not_name_stops_the_reader(page_48_is_the_plan, monkeypatch):
    """A new replacement character is never guessed: with one word removed from the list the block is refused."""
    monkeypatch.setattr(DC, "LIGATURE_HOLES", {k: v for k, v in DC.LIGATURE_HOLES.items() if k != "na�onal"})
    with pytest.raises(ValueError, match=r"U\+FFFD.*stub"):
        cut(LOST_LIGATURE_CUT, PAGE_48)


def test_every_entry_of_the_list_differs_from_its_word_in_the_hole_alone():
    """Structure of the list: each value is its key with each U+FFFD written as the ligature's two letters, `ti` for
    glyph 415 of the plan's Calibri subset and `ft` for glyph 332 (the one word "after")."""
    assert len(DC.LIGATURE_HOLES) == 24
    for hole, word in DC.LIGATURE_HOLES.items():
        assert "�" in hole and "�" not in word
        assert word == hole.replace("�", "ft" if hole == "a�er" else "ti")


def test_the_note_of_block_b_says_which_characters_were_restored_and_how():
    entry = src("Program Administration and Implementation", BLOCK_B, id="dc-perkins-plan-b")
    note = " ".join(states.hook("district-of-columbia", "extra_notes")(entry, "pdf", "", None, "").split())
    assert "32 characters" in note and "PDF pages 47 and 48" in note and "U+FFFD" in note
    assert "ti" in note and "ft" in note and "proven from the PDF itself" in note
    assert "lost ligature" not in states.hook("district-of-columbia", "extra_notes")(src("x", BLOCK_A), "pdf", "", None, "")


# ---- the "tt" glyph that reads as "t" (CTE ligature check) ---------------------------------------------------------------

SNAPSHOT = Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots" / "dc-perkins-plan-b.pdf"


def test_the_five_words_the_tt_glyph_leaves_short_are_restored_on_the_page_that_prints_them(page_48_is_the_plan):
    [page] = DC._plan_pages(PAGE_48)
    words = page.split()
    assert "Committee" in words and "committee" in words and "attained" in words
    assert not {"Commitee", "commitee", "atained"} & set(words)


def test_the_proof_names_the_glyph_and_the_uses_on_each_page():
    assert DC.TT_GLYPH == ("VGVLAX+Calibri", 0x01A9)
    assert DC.TT_WORDS == {47: ["Commitee", "Commitee"], 48: ["Commitee", "commitee", "atained"]}
    assert DC.LIGATURE_GLYPHS == {DC.TT_GLYPH: {47: 2, 48: 3}}


def test_a_word_is_restored_only_on_the_pages_named_and_only_as_often_as_the_proof_says():
    pages = ["a Commitee", "the Commitee and the Commitee", "Commitee"]
    assert DC.restore_tt_words(pages, {2: ["Commitee", "Commitee"]}) == ["a Commitee", "the Committee and the Committee", "Commitee"]
    with pytest.raises(ValueError, match="page 2"):
        DC.restore_tt_words(pages, {2: ["Commitee"]})                 # the page prints it twice, the proof says once
    with pytest.raises(ValueError, match="page 1"):
        DC.restore_tt_words(pages, {1: ["Commitee", "atained"]})      # a word the page does not print


def test_a_word_inside_a_longer_word_is_not_touched():
    with pytest.raises(ValueError, match="page 1"):
        DC.restore_tt_words(["Commiteeship"], {1: ["Commitee"]})


def test_the_plan_pdf_reads_with_the_words_restored_on_pages_47_and_48():
    pages = DC._plan_pages(SNAPSHOT.read_bytes())
    p47, p48 = " ".join(pages[46].split()), " ".join(pages[47].split())
    assert p47.count("Committee") == 2 and p48.count("Committee") == 1 and "committee" in p48.split() and "attained" in p48.split()
    assert not [w for page in pages for w in page.split() if w.strip(".,;:()") in {"Commitee", "commitee", "atained"}]


def test_the_note_of_block_b_says_what_the_tt_glyph_did_and_how_it_was_proven():
    entry = src("Program Administration and Implementation", BLOCK_B, id="dc-perkins-plan-b")
    note = " ".join(states.hook("district-of-columbia", "extra_notes")(entry, "pdf", "", None, "").split())
    assert "0x01A9" in note and "'tt'" in note and "'Committee'" in note and "'attained'" in note
    assert "width" in note and "rendered" in note
    assert "tt" not in states.hook("district-of-columbia", "extra_notes")(src("x", BLOCK_A), "pdf", "", None, "")


def test_a_plan_extract_that_draws_no_tt_glyph_has_nothing_to_prove_and_still_reads():
    """The tests' page extracts do not hold pages 47 and 48; the shared check refuses a proof for a glyph the PDF never draws, so
    the module offers the proof only for a glyph the PDF draws (a PDF that draws it on other pages is still refused)."""
    assert "Fiscal Responsibility" in cut(BLOCK_C)
