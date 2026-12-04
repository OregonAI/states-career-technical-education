"""Seam: src.states (to_text, check_identity, extra_notes) for the blocks of Colorado's Perkins V state plan, which CCCS
posts as one 185-page PDF (cteincolorado.org, "2Draft-Plan-Edits-CA-6March.pdf") and the seed list cuts at printed lines.

The fixture tests/fixtures/colorado/perkins-plan-pages.pdf is twenty-two pages of the PDF fetched 2026-12-03 through the
corpus Fetcher (its pages 1, 4, 6, 10 to 14, 48 to 50, 59 to 68 and 76: title page, table of contents, a glossary page, the introduction's
last page, blocks A and B's openings, the end of B and C's opening, D, the appendix list, Appendix A to C and
D1's title page), written out by Ghostscript because the whole file is 7 MB. `pdftotext -layout` of the twenty-two pages is
identical, character for character, to those pages of the original. ccr-rule-page-1.pdf is the first page of a different
instrument (8 CCR 1504-2), unchanged text."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "colorado"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()
OTHER = (FIX / "ccr-rule-page-1.pdf").read_bytes()
BLANK_PAGE = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
              b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R/Size 4>>\n%%EOF\n")

COVER = {"section_start": "Colorado Perkins V State Plan\nStrengthening Career and Technical Education for the 21st Century Act",
         "section_end_before": "Narrative Descriptions\nA. Plan Development and Consultation"}
BLOCK_A = {"section_start": "A. Plan Development and Consultation",
           "section_end_before": "B. Program Administration and Implementation"}
BLOCK_B_OPEN = {"section_start": "B. Program Administration and Implementation",
                "section_end_before": "C. Fiscal Responsibility"}
BLOCK_D = {"section_start": "D. Accountability for Results",
           "section_end_before": "Appendix A - Colorado’s Work-Based Learning Continuum"}
APP_B = {"section_start": "Colorado Career Cluster Model updated March 2023\nAppendix B - Colorado’s Career Cluster Model",
         "section_end_before": "Colorado Career & Technical\nEducation\nAppendix D1 - Comprehensive Local Needs Assessment (CLNA)"}
APP_D1_OPEN = {"section_start": "Colorado Career & Technical\nEducation\nAppendix D1 - Comprehensive Local Needs Assessment (CLNA)",
               "section_end_before": "[end of file]"}


def cut(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="colorado", slice_=slice_, host="cteincolorado.org")


def lines(text):
    return [" ".join(l.split()) for l in text.splitlines() if l.strip()]


def test_block_a_runs_from_its_heading_to_the_line_before_block_b():
    text = cut(BLOCK_A)
    assert lines(text)[0] == "A. Plan Development and Consultation"
    assert "The CCCS coordinated with business and industry, community, nonprofit and governmental" in lines(text)
    assert "Locations of Public Hearings on State Perkins Plan" in lines(text)     # the state's own table stays
    assert "B. Program Administration and Implementation" not in text


def test_the_plan_guides_prompts_are_left_out_wherever_they_run_over_several_lines():
    text = " ".join(lines(cut(BLOCK_A)))
    assert "Describe how the State plan was developed in consultation" not in text
    assert "Consistent with section 122(e)(1) of Perkins V" not in text            # a nine-line prompt
    assert "(Section 122(e)(2) of Perkins V)" not in text
    assert "Describe opportunities for the public to comment in person and in writing" not in text
    assert "The CCCS coordinated with business and industry" in text               # the state's answer stays


def test_the_numbered_item_titles_stay_and_the_lettered_prompts_under_them_go():
    ls = lines(cut(BLOCK_B_OPEN))
    assert ls[0] == "B. Program Administration and Implementation"
    assert "1. State’s Vision for Education and Workforce Development." in ls
    assert not any(l.startswith("a. Provide a summary of State-supported workforce development") for l in ls)
    assert "Colorado’s workforce development activities are primarily coordinated through the Colorado" in ls


def test_block_d_prompts_that_carry_no_letter_are_left_out_too():
    text = " ".join(lines(cut(BLOCK_D)))
    assert "Identify and include at least one (1) of the following indicators" not in text
    assert "Provide the State’s fiscal effort" not in text                         # that one is block C's
    assert "As an indicator of career and technical education program quality, Colorado will use the" in text
    assert "Describe the procedure the eligible agency adopted for determining State determined levels" not in text


def test_a_marker_may_span_lines_and_ignores_spacing_so_the_cover_takes_the_title_page_to_the_narrative():
    ls = lines(cut(COVER))
    assert ls[:2] == ["Colorado Perkins V State Plan", "Strengthening Career and Technical Education for the 21st Century Act"]
    assert "GLOSSARY 4" in ls and "Introduction" in ls
    assert "Narrative Descriptions" not in ls


def test_an_appendix_that_starts_with_a_running_head_takes_the_head_with_it():
    assert lines(cut(APP_B))[:2] == ["Colorado Career Cluster Model updated March 2023", "Appendix B - Colorado’s Career Cluster Model"]


def test_the_end_of_file_marker_runs_a_block_to_the_last_page():
    ls = lines(cut(APP_D1_OPEN))
    assert ls[0] == "Colorado Career & Technical"
    assert ls[-1] == "76"


def test_a_start_that_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="section_start .* is not printed"):
        cut({**BLOCK_A, "section_start": "A. Something Else"})


def test_an_end_that_is_not_printed_after_the_start_is_refused():
    with pytest.raises(ValueError, match="section_end_before .* is not printed after"):
        cut({**BLOCK_A, "section_end_before": "Z. Nowhere"})


def test_a_pdf_that_is_not_the_plan_is_refused():
    with pytest.raises(ValueError, match="not the Colorado Perkins V"):
        cut(BLOCK_A, OTHER)


def test_a_page_with_no_text_layer_is_refused_not_silently_dropped():
    with pytest.raises(ValueError):
        cut(BLOCK_A, BLANK_PAGE)


def src(title, slice_):
    return {"id": "co-perkins-plan-x", "jurisdiction": "colorado", "doc_type": "perkins_plan", "title": title,
            "citation": "Colorado Perkins V State Plan", "slice": slice_, "format": "pdf"}


def test_a_block_is_the_cited_one_when_it_prints_its_title_as_a_line_of_its_own():
    s = src("A. Plan Development and Consultation", BLOCK_A)
    states.check_identity(s, cut(BLOCK_A), "pdf")


def test_a_block_cut_at_the_wrong_place_is_not_the_cited_instrument():
    s = src("C. Fiscal Responsibility", BLOCK_A)
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(s, cut(BLOCK_A), "pdf")


def test_the_table_of_contents_line_is_not_a_blocks_title():
    s = src("A. Plan Development and Consultation 11", BLOCK_A)
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(s, cut(BLOCK_A), "pdf")


def test_the_conversion_note_says_where_the_block_starts_and_stops_and_that_prompts_are_left_out():
    from src import ingest
    s = src("A. Plan Development and Consultation", BLOCK_A)
    note = ingest.conversion_notes(s, "pdf", cut(BLOCK_A))
    assert "'A. Plan Development and Consultation'" in note
    assert "'B. Program Administration and Implementation'" in note
    assert "bold italic" in note and "Plan Guide" in note


def test_bold_italic_text_in_an_appendix_is_the_states_own_and_stays():
    # Appendix C's page 68 sets "Quality Programs..." in bold italic; the prompt rule is for the narrative only
    text = cut({"section_start": "Appendix C - Colorado Perkins Local Application",
                "section_end_before": "Colorado Career & Technical\nEducation\nAppendix D1 - Comprehensive Local Needs Assessment (CLNA)"})
    assert "Quality Programs" in text


def test_bold_italic_text_in_the_front_matter_is_the_states_own_and_stays():
    # the glossary's page 6 sets "Sufficient Program Length ..." in bold italic; the prompts start at the narrative
    assert "Sufficient Program Length" in " ".join(lines(cut({**COVER, "section_end_before": "Narrative Descriptions\nA. Plan Development and Consultation"})))


def test_an_end_marker_printed_only_before_the_start_is_not_found_after_it():
    slice_ = {"section_start": "B. Program Administration and Implementation",
              "section_end_before": "A. Plan Development and Consultation"}      # block A's heading comes first
    with pytest.raises(ValueError, match="not printed after the section start"):
        cut(slice_)
