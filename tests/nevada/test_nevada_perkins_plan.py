"""Seam: src.states (to_text, check_identity, source_version, effective_date) for the blocks of Nevada's four-year Perkins V
state plan, which the Department of Education posts as one 69-page PDF and which is cut here at the Plan Guide's blocks.

tests/fixtures/nevada/perkins-plan-pages.pdf is seventeen pages of that PDF, fetched 2026-12-04 through the corpus Fetcher
(its pages 1, 3, 6, 7, 8, 12, 18, 31, 32, 35, 44, 46, 47, 49, 58, 59 and 62: the title page, the table of contents, the opening
of section II with block A, the opening of block B and the pages that print its other three numbered item titles (18, 32, 35),
a page with the state's bold vision label (12) and one with a bold exhibit sentence (31), the waiver items of block C, the
opening of block D and the page after it, a page with a bold indicator heading after a blank line (49), the end of block D
and the opening of section III), copied page by page with pikepdf (fonts and positions untouched: the cut reads the position
and weight of every line, so a rewrite that moves a line by a few points changes what is a prompt). `pdftotext -layout` of the
seventeen pages is identical, character for character, to those pages of the original. The pages are not contiguous: a slice that runs from block
B to section III here runs over the pages that are present."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "nevada"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()
BLANK_PAGE = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
              b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R/Size 4>>\n%%EOF\n")

COVER = {"section_start": "Nevada’s State Plan", "section_end_before": "II. NARRATIVE DESCRIPTIONS"}
BLOCK_A = {"section_start": "II. NARRATIVE DESCRIPTIONS", "section_end_before": "B. Program Administration and Implementation"}
BLOCK_D = {"section_start": "D. Accountability for Results", "section_end_before": "III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS"}
BLOCK_B_TO_III = {"section_start": "B. Program Administration and Implementation",
                  "section_end_before": "III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS"}


def cut(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="nevada", slice_=slice_, host="webapp-strapi-paas-prod-nde-001.azurewebsites.net")


def lines_of(slice_):
    return [" ".join(l.split()) for l in cut(slice_).splitlines()]


def test_block_a_runs_from_the_section_heading_to_the_line_before_block_b():
    lines = lines_of(BLOCK_A)
    assert lines[0] == "II. NARRATIVE DESCRIPTIONS"
    assert "A. Plan Development and Consultation" in lines
    assert "The designee for the eligible agency, the Nevada Department of Education (Department)," in lines
    assert not any("B. Program Administration" in l for l in lines)


def test_the_table_of_contents_rows_are_not_markers_because_they_print_a_page_number():
    cover = lines_of(COVER)
    assert cover[0] == "Nevada’s State Plan"
    assert "II. NARRATIVE DESCRIPTIONS 6" in cover                      # the contents row stays in the cover block
    assert "A. Plan Development and Consultation 6" in cover
    assert not any(l.startswith("1. Describe how the State Plan was developed") for l in cover)


def test_the_plan_guides_prompt_wording_is_left_out_of_a_block_even_when_a_prompt_runs_over_several_lines():
    text = "\n".join(lines_of(BLOCK_A))
    assert "Describe how the State Plan was developed in consultation with the stakeholders" not in text
    assert "accordance with the procedures in section 122(c)(2) of Perkins V" not in text
    assert "Consistent with section 122(e)(1) of Perkins V" not in text         # item 2 is a prompt of eight lines
    assert "(Section 122(e)(2) of Perkins V)" not in text
    assert "Describe opportunities for the public to comment in person and in writing" not in text
    assert "The Department consulted with state agencies which included but were not limited to" in text   # the answer stays


def test_the_states_own_bold_answer_line_stays_while_the_bold_prompts_around_it_go():
    lines = lines_of(BLOCK_A)
    assert "January 10, 2024 – February 10, 2024" in lines                  # a date set in bold, the state's answer to item 3
    assert not any(l.startswith("plan. (Section 122(d)(14)") for l in lines)


def test_block_b_keeps_the_guides_numbered_item_title_and_drops_the_prompts_under_it():
    lines = lines_of(BLOCK_B_TO_III)
    assert lines[0] == "B. Program Administration and Implementation"
    assert "1. State’s Vision for Education and Workforce Development" in lines
    assert not any(l.startswith("a. Provide a summary of State-supported workforce development") for l in lines)
    assert not any("Section 122(d)(1) of Perkins V" in l for l in lines)
    assert any(l.startswith("The Nevada Department of Education") or l.startswith("Nevada") for l in lines[1:30])


def test_unnumbered_bold_guide_paragraphs_are_left_out_and_so_is_one_that_runs_over_a_page_break():
    text = "\n".join(lines_of(BLOCK_B_TO_III))
    assert "Also indicate if this is a waiver request" not in text
    assert "Carl D. Perkins Career and Technical Education Act of 2006 (Perkins IV)." not in text
    assert "As part of the written response, include a description of any the changes made" not in text
    assert "could indicate that it will analyze data on the core indicators" not in text      # page 58
    assert "to provide support and technical assistance to eligible recipients to address and close" not in text   # page 59
    assert "a new State plan prior to the third program year" not in text
    assert "The Department will utilize its Perkins Reserve funding to target areas with disparities" in text   # the answer after it
    assert "The Department’s written response to the public comments received by the Department" in text


def test_the_block_ends_before_the_first_printed_end_marker_and_a_missing_marker_is_an_error():
    lines = lines_of(BLOCK_B_TO_III)
    assert not any("III. ASSURANCES" in l for l in lines)
    with pytest.raises(ValueError, match="is not printed"):
        cut({"section_start": "Z. Not A Block", "section_end_before": "III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS"})


def src(title, slice_):
    return {"id": "nv-perkins-plan-x", "jurisdiction": "nevada", "doc_type": "perkins_plan", "title": title,
            "citation": "Nevada Perkins V State Plan, PY 2024-28", "slice": slice_, "format": "pdf"}


def test_a_block_must_print_its_own_title_as_a_line_of_its_own():
    states.check_identity(src("A. Plan Development and Consultation", BLOCK_A), cut(BLOCK_A))
    states.check_identity(src("Nevada’s State Plan", COVER), cut(COVER))
    with pytest.raises(ValueError, match="is not the cited instrument"):
        states.check_identity(src("C. Fiscal Responsibility", BLOCK_A), cut(BLOCK_A))
    with pytest.raises(ValueError, match="is not the cited instrument"):
        # the contents row of the cover prints the title with a dot leader and a page, not as a line of its own
        states.check_identity(src("A. Plan Development and Consultation", COVER), cut(COVER))


def test_a_pdf_that_is_not_the_nevada_plan_or_has_no_text_layer_is_refused():
    with pytest.raises(ValueError, match="no text layer"):
        cut(BLOCK_A, BLANK_PAGE)


def test_the_cover_prints_the_plans_effective_date_and_the_boards_approval():
    cover = cut(COVER)
    assert states.effective_date(cover, "perkins_plan", "nevada") == "2024-07-01"
    assert states.source_version(cover, "perkins_plan", "nevada", "pdf") == "Approved by the Nevada State Board of Education on March 27, 2024"
    assert states.source_version(cut(BLOCK_A), "perkins_plan", "nevada", "pdf") == ""


def test_a_prompt_that_ends_at_the_bottom_of_a_page_does_not_swallow_the_states_bold_heading_that_opens_the_next_one():
    lines = lines_of(BLOCK_D)
    assert lines[0] == "D. Accountability for Results"
    assert not any(l.startswith("a. the percentage of CTE concentrators graduating from high school") for l in lines)   # page 46's prompt
    heading = "Indicator 5S1 - Program Quality - Attained Recognized Postsecondary Credential:"
    assert lines[lines.index("46") + 1:][:3] == ["", heading, "Perkins V Required: The percentage of CTE concentrators graduating from high school having"]
    assert "Baseline and Performance Levels: The baseline was developed by using CTE concentrators" in " ".join(lines)


def test_the_conversion_notes_say_the_block_was_cut_and_the_prompts_left_out():
    sl = BLOCK_A
    note = states.hook("nevada", "extra_notes")(src("A. Plan Development and Consultation", sl), "pdf", cut(sl), None, None)
    assert "the lines from the first printed 'II. NARRATIVE DESCRIPTIONS' to the line before the first printed 'B. Program Administration and Implementation'" in note
    assert "prompt wording" in note and "bold" in note and "docs/spec.md, Perkins plans 2" in note
    assert states.hook("nevada", "extra_notes")({"doc_type": "procedure"}, "pdf", "", None, None) == ""


def test_all_four_numbered_item_titles_of_block_b_stay_though_the_guide_sets_them_in_bold():
    lines = lines_of(BLOCK_B_TO_III)
    for title in ("1. State’s Vision for Education and Workforce Development",
                  "2. Implementing Career and Technical Education Programs and Programs of Study",
                  "3. Meeting the Needs of Special Populations", "4. Preparing Teachers and Faculty"):
        assert title in lines


def test_a_line_that_is_bold_only_in_its_label_is_the_states_and_stays():
    lines = lines_of(BLOCK_B_TO_III)                                   # page 12: "Nevada Department of Education’s Vision:" is bold, the rest is not
    assert "Nevada Department of Education’s Vision: To improve student achievement and educator" in lines
    assert ("EXHIBIT B represents the state’s FY24-FY25 Local Application, which includes requirements,") in lines   # page 31, same shape


def test_a_bold_indicator_heading_a_blank_line_below_a_prompt_is_a_new_line_of_the_states_not_part_of_the_prompt():
    lines = lines_of(BLOCK_D)                                          # page 49: the heading follows a bold prompt after a blank line
    assert "Indicator 5S3 - Program Quality – Participated in Work-based Learning:" in lines
