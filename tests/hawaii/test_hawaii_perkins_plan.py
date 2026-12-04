"""Seam: src.states (to_text) for the blocks of Hawai'i's Perkins V State CTE Plan, which Hawai'i P-20 posts as one
95-page PDF (main plan and Appendices A to M) and the seed list cuts at printed headings.

The fixture tests/fixtures/hawaii/perkins-plan-pages.pdf is nineteen pages of the PDF fetched 2026-12-04 through the
corpus Fetcher (its pages 1-4, 21, 22, 24, 33-36, 44, 45, 47, 52-54, 94 and 95), rewritten without its pictures by
Ghostscript because the whole file is 2.2 MB. `pdftotext -layout` of the nineteen pages equals those pages of the
original except that Ghostscript writes the Symbol-font bullet and the check-box glyph as other characters."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "hawaii"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()

COVER = {"section_start": "HAWAI‘I STATE CTE PLAN\n",
         "section_end_before": "Overview\nHawai\u02bbi\u2019s Career and Technical Education (CTE) System prepares"}


def cut(slice_, raw=PLAN, doc_type="perkins_plan"):
    return states.to_text(raw, "pdf", doc_type, jurisdiction="hawaii", slice_=slice_, host="www.hawaiip20.org")


def test_the_cover_runs_from_the_title_page_to_the_page_before_the_overview():
    text = cut(COVER)
    assert text.startswith("HAWAI‘I STATE CTE PLAN\n")
    assert "Endorsement of the Hawaii State Career and Technical Education Plan" in text
    assert "Contents" in text
    assert "thrive in an evolving local and global economy" not in text


HEADER = "Hawaiʻi State CTE Plan (Perkins V)"


def test_the_next_pages_running_header_is_not_the_end_of_a_block():
    text = cut(COVER)
    assert HEADER in text                                  # the header of the contents page, which is in the block
    assert not text.rstrip().endswith(HEADER)              # the header of the overview page, which is not


def test_a_start_that_is_not_printed_is_an_error_not_an_empty_document():
    with pytest.raises(ValueError, match="section_start .*Appendix Z.* is not printed"):
        cut({"section_start": "Appendix Z: Nothing\n", "section_end_before": COVER["section_end_before"]})


def test_an_end_that_is_not_printed_after_the_start_is_an_error_not_the_rest_of_the_file():
    with pytest.raises(ValueError, match="section_end_before .*Appendix Z.* is not printed after"):
        cut({"section_start": COVER["section_start"], "section_end_before": "Appendix Z: Nothing\n"})


def test_the_end_marker_of_the_last_block_is_the_end_of_the_file():
    text = cut({"section_start": "B. State Determined Performance Levels (SDPL) Form\n",
                "section_end_before": "(end of file)"})
    assert text.startswith("B. State Determined Performance Levels (SDPL) Form\n")
    assert text.rstrip().endswith("92")                    # the printed number of the file's last page
    assert "3P1: Non-traditional Program" in text


BLOCK_A = {"section_start": "Appendix E: Federal Submission Questions\n",
           "section_end_before": "B) Program Administration and Implementation\n"}
BLOCK_B = {"section_start": "B) Program Administration and Implementation\n",
           "section_end_before": "C) Fiscal Responsibility\n"}


def test_the_plan_guides_prompt_wording_is_left_out_of_appendix_e():
    text = cut(BLOCK_A)
    assert "Describe how the State plan was developed in consultation" not in text
    assert "Consistent with section 122(e)(1) of Perkins V" not in text     # a prompt of twelve lines
    assert "122(e)(2) of Perkins V)" not in text
    assert "Describe opportunities for the public to comment" not in text
    assert "Hawaiʻi P-20 began convening regular meetings for a Perkins V State Plan Project Lead" in text
    assert "A) Plan Development and Consultation" in text.splitlines()      # the Guide's block heading stays


def test_the_numbered_item_titles_stay_and_the_prompts_under_them_go():
    lines = [" ".join(l.split()) for l in cut(BLOCK_B).splitlines()]
    assert lines[0] == "B) Program Administration and Implementation"
    assert "1. State’s Vision for Education and Workforce Development" in lines
    assert not any(l.startswith("a. Provide a summary of State-supported workforce development") for l in lines)
    assert "Hawai‘i will continue to support high quality programs and pathways alignment among" in lines


def test_bold_italic_text_outside_appendix_e_is_the_states_own_and_stays():
    text = cut({"section_start": "Appendix F: Hawaiʻi Methods of Administration Plan\n",
                "section_end_before": "B. State Determined Performance Levels (SDPL) Form\n"})
    assert "Integration with existing systems and data-driven approach to selection" in text
    assert "Secondary schools review schedule" in text


BLANK_PAGE = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
              b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R/Size 4>>\n%%EOF\n")


def test_a_pdf_with_a_page_that_has_no_text_layer_is_refused_not_silently_short():
    with pytest.raises(ValueError, match="no text layer"):
        cut(COVER, raw=BLANK_PAGE)


def test_another_states_plan_is_refused_whatever_the_markers_say():
    other = (FIX.parent / "alaska" / "perkins-plan-pages.pdf").read_bytes()    # a real PDF that is not this plan
    with pytest.raises(ValueError, match="is not the Hawai.i State CTE Plan"):
        cut(COVER, raw=other)


def src(identity_text, slice_):
    return {"id": "hi-perkins-plan-x", "jurisdiction": "hawaii", "doc_type": "perkins_plan", "title": "x",
            "citation": "Hawaiʻi State CTE Plan", "identity_text": identity_text, "slice": slice_, "format": "pdf"}


def test_a_block_is_the_cited_one_when_it_opens_on_the_heading_the_entry_names():
    entry = src("A) Plan Development and Consultation", {"section_start": "A) Plan Development and Consultation\n",
                                                        "section_end_before": BLOCK_B["section_start"]})
    states.check_identity(entry, cut(entry["slice"]))


def test_a_block_that_opens_on_another_heading_is_not_the_cited_one():
    entry = src("A) Plan Development and Consultation", BLOCK_B)
    with pytest.raises(ValueError, match="opens on 'B\\) Program Administration and Implementation'"):
        states.check_identity(entry, cut(BLOCK_B))


def notes(entry):
    return states.hook("hawaii", "extra_notes")(entry, "pdf", cut(entry["slice"]), None, "")


def test_notes_of_an_appendix_e_block_say_the_prompts_were_left_out_and_name_the_cut():
    entry = src("A) Plan Development and Consultation", BLOCK_A)
    text = notes(entry)
    assert "from the first printed 'Appendix E: Federal Submission Questions'" in text
    assert "to the line before the first printed 'B) Program Administration and Implementation'" in text
    assert "bold italics" in text and "left out" in text


def test_notes_of_the_cover_do_not_claim_that_prompts_were_removed():
    entry = src("HAWAI‘I STATE CTE PLAN", COVER)
    assert "bold italics" not in notes(entry)
    assert "one PDF" in notes(entry)


def test_notes_of_the_last_block_say_it_runs_to_the_end_of_the_file():
    entry = src("B. State Determined Performance Levels (SDPL) Form",
                {"section_start": "B. State Determined Performance Levels (SDPL) Form\n", "section_end_before": "(end of file)"})
    assert "to the end of the file" in notes(entry)
