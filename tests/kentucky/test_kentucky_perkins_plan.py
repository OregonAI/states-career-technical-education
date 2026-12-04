"""Seam: src.states.to_text, check_identity and extra_notes for the blocks of Kentucky's Perkins V state plan, which KDE
posts as one 78-page PDF cut at the Plan Guide's own blocks.

The fixture tests/fixtures/kentucky/perkins-plan-pages.pdf is 25 pages of the PDF fetched 2026-12-04 through the corpus
Fetcher (its pages 1-8, 17, 18, 34, 35, 40, 41, 46, 47, 52, 53, 54, 57, 58, 72, 75, 76 and 78), written out by Ghostscript
because the whole file is 0.8 MB. `pdftotext -layout` of the 25 pages is identical, character for character, to those
pages of the original, and the bold the PDF sets the Plan Guide's prompts in is kept. Pages between them are missing, so
a cut that spans a gap is read here only at the pages the fixture holds."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "kentucky"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()

COVER = {"section_start": "Perkins V\n", "section_end_before": "II. NARRATIVE DESCRIPTIONS"}
BLOCK_A = {"section_start": "II. NARRATIVE DESCRIPTIONS",
           "section_end_before": "B.   Program Administration and Implementation"}
BLOCK_B = {"section_start": "B.   Program Administration and Implementation",
           "section_end_before": "C.   Fiscal Responsibility"}
BLOCK_C = {"section_start": "C.   Fiscal Responsibility", "section_end_before": "D.   Accountability for Results"}
BLOCK_D = {"section_start": "D.   Accountability for Results",
           "section_end_before": "III.   ASSURANCES, CERTIFICATIONS, AND OTHER FORMS"}


def cut(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="kentucky", slice_=slice_, host="education.ky.gov")


def lines(slice_):
    return [" ".join(l.split()) for l in cut(slice_).splitlines()]


def test_block_a_runs_from_the_section_heading_to_the_line_before_block_b():
    text = cut(BLOCK_A)
    assert text.startswith("II. NARRATIVE DESCRIPTIONS\n")
    assert "A.   Plan Development and Consultation" in text
    assert "The Kentucky Department of Education (KDE) developed a Steering Committee with" in text
    assert "B.   Program Administration and Implementation" not in text
    assert text.endswith("Education (KBE) at their regular meeting in February of 2024.\n")


def test_the_plan_guides_prompt_wording_is_left_out_of_a_block():
    text = " ".join(cut(BLOCK_A).split())
    assert "Describe how the State plan was developed in consultation with the stakeholders" not in text
    assert "Describe opportunities for the public to comment in person and in writing" not in text
    assert "(Section 122(d)(14) of Perkins V)" not in text
    assert "Consistent with section 122(e)(1) of Perkins V" not in text           # a prompt that runs onto a second page
    assert "objections and a description of its response in the final plan submitted" not in text
    assert "Secretary. (Section 122(e)(2) of Perkins V)" not in text
    assert "See state plan budget information." in text                            # the state's answer stays
    assert "The KDE Office of Career and Technical Education held three (3) regional meetings" in text


def test_the_blocks_headings_and_the_four_numbered_item_titles_of_block_b_stay_and_the_prompts_under_them_go():
    ls = lines(BLOCK_B)
    assert ls[0] == "B. Program Administration and Implementation"
    assert "1. State’s Vision for Education and Workforce Development" in ls
    assert "2. Implementing Career and Technical Education Programs and Programs of" in ls
    assert "Study" in ls
    assert not any("Describe the career and technical education programs or programs of" in l for l in ls)
    assert not any("promote continuous improvement in academic achievement" in l for l in ls)


def test_a_bold_line_the_state_wrote_stays():
    ls = lines(BLOCK_B)
    assert "Quality:" in ls                                                         # the state's own label, set in bold
    assert any(l.startswith("Size: To identify size, the KDE definition is one (1) complete program of study") for l in ls)
    assert not any("definition for “size, scope, and quality”" in l for l in ls)


def test_a_bold_heading_the_state_set_after_a_prompt_with_a_blank_line_between_stays():
    ls = lines(BLOCK_D)
    assert "SECONDARY" in ls
    assert "Definition of a Secondary CTE Concentrator:" in ls
    assert not any("an explanation for the State determined levels of performance" in l for l in ls)


def test_a_prompt_paragraph_set_after_a_blank_line_under_its_numbered_prompt_is_left_out_too():
    text = " ".join(cut(BLOCK_D).split())
    assert "Include any other measure(s) of student success in career and technical" not in text
    assert "Provide the eligible agency’s measurement definition with a numerator and" not in text
    assert "Kentucky will use the percentage of CTE concentrators graduating from high school" in text


OTHER = (FIX / "krs-156-802.pdf").read_bytes()
BLANK_PAGE = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
              b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R/Size 4>>\n%%EOF\n")


def src(title, slice_):
    return {"id": "ky-perkins-plan-x", "jurisdiction": "kentucky", "doc_type": "perkins_plan", "title": title,
            "citation": "Kentucky Perkins V State Plan, FY 2024-27", "slice": slice_, "format": "pdf"}


def test_a_pdf_that_is_not_the_kentucky_plan_is_refused_whatever_its_slice():
    with pytest.raises(ValueError, match="not the Kentucky Perkins V plan"):
        cut({"section_start": "156.802", "section_end_before": "(2)"}, OTHER)


def test_a_pdf_with_a_page_that_has_no_text_layer_is_refused_not_silently_short():
    with pytest.raises(ValueError, match="no text layer"):
        cut(COVER, BLANK_PAGE)


def test_a_block_must_print_its_own_title_as_a_line_of_its_own():
    text = cut(BLOCK_A)
    states.check_identity(src("A. Plan Development and Consultation", BLOCK_A), text, "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src("C. Fiscal Responsibility", BLOCK_A), text, "pdf")


def test_a_title_that_wraps_over_two_lines_is_read_as_the_heading_the_cut_opens_on():
    appa = {"section_start": "APPENDIX A:", "section_end_before": "APPENDIX B:"}
    text = cut(appa)
    states.check_identity(src("APPENDIX A: SUMMARY OF PUBLIC COMMENTS", appa), text, "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src("APPENDIX B: LOCAL APPLICATION AND COMPREHENSIVE LOCAL NEEDS ASSESSMENT (CLNA) TOOL", appa),
                              text, "pdf")


def test_the_cover_block_opens_on_the_title_page_and_holds_the_cover_page_and_the_introduction():
    ls = lines(COVER)
    assert ls[:2] == ["Perkins V", "Kentucky State Plan"]
    assert "I. COVER PAGE" in ls
    assert "B. Eligible Agency (State Board) Submitting Plan on Behalf of State:" in ls
    assert "Kentucky State Board of Education" in ls
    assert "February 19, 2024" in ls
    assert "INTRODUCTION & OVERVIEW" in ls
    assert "II. NARRATIVE DESCRIPTIONS" not in ls
