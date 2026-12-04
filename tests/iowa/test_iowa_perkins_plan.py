"""Seam: src.states (to_text) for the blocks of Iowa's Perkins V state plan, which the Department of Education posts as one
55-page PDF (Perkins-only plan, 2025-2029, "Updated March 2026").

Two fixtures cut from the PDF fetched through the corpus Fetcher. tests/fixtures/iowa/perkins-plan-pages.pdf is its pages 4, 7, 8, 14,
43 and 55 (the opening of block A, the end of block A and the opening of block B, the page that holds B.1.d and the Guide's list of the
statute's purposes, a page of numbered indicator prompts and the last page), joined without rewriting so that the fonts keep their
names (the Guide's own copy of Arial, FQWRUN+Arial, is how the hook tells its sub-items from the state's text). perkins-plan-front-pages.pdf
is its pages 1, 3 and 4 (the title page, the contents and the heading of the narrative), rewritten by Ghostscript because pages 1 and 3
carry the link structure of the whole file; nothing asserted on it depends on font names."""
import re
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "iowa"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()
FRONT = (FIX / "perkins-plan-front-pages.pdf").read_bytes()

BLOCK_A = {"section_start": "A. Plan Development and Consultation\n",
           "section_end_before": "B. Program Administration and Implementation\n"}


def cut(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="iowa", slice_=slice_, host="educate.iowa.gov")


def test_block_a_runs_from_its_heading_to_the_line_before_block_b():
    text = cut(BLOCK_A)
    assert text.startswith("A. Plan Development and Consultation\n")
    assert "Initial Stakeholder Engagement" in text
    assert "B. Program Administration and Implementation" not in text


def test_a_block_does_not_end_on_the_next_pages_running_header():
    # block B opens a new page; that page's running header is printed above B's heading, but it is not block A's text
    lines = [l.strip() for l in cut(BLOCK_A).splitlines() if l.strip()]
    assert lines[-1] == "7"                                    # block A's own last page number
    assert "Iowa’s State Plan for Perkins V (2025-2029) – Updated" not in lines[-3:]


def test_the_plan_guides_prompt_wording_is_left_out_of_a_block():
    text = cut(BLOCK_A)
    assert "Describe how the State Plan was developed in consultation with the stakeholders" not in text
    assert "in accordance with the procedures in section 122(c)(2) of Perkins V. See Text" not in text    # a prompt line that wraps
    assert "Box 1 for the statutory requirements for State Plan consultation under" not in text           # and its last lines
    assert "The Bureau of Career and Technical Education (CTE) and Postsecondary Readiness (Bureau)" in text  # the state's answer stays
    assert "Secondary school stakeholders" in text                                  # its own bold lead-ins stay


B_TO_FIRST_ANSWER = {"section_start": "B. Program Administration and Implementation\n",
                     "section_end_before": "In alignment with section 112(a)(2)(C) of the Act"}
THROUGH_5S1 = {"section_start": "The Bureau will utilize state leadership funds to conduct activities that improve CTE, focusing on\n",
               "section_end_before": "5S3: Program Quality \u2013 Participated in Work-Based Learning\n"}


def test_the_guides_statute_wording_set_in_its_own_font_goes_with_the_prompt_above_it():
    # B.1.d: the Guide prompt, then the Guide's list of the statute's purposes (1) and (A), each in bold, then the state's answer
    text = cut(B_TO_FIRST_ANSWER)
    lines = [" ".join(l.split()) for l in text.splitlines()]
    assert lines[0] == "B. Program Administration and Implementation"
    assert "1.d. Describe how the eligible agency will use State leadership funds made available" not in lines
    assert "(1) conduct State leadership activities to improve career and technical education, which shall" not in lines
    assert not [l for l in lines if l.startswith("(A) preparation for non-traditional fields")]
    assert "include support for\u2014" not in lines
    assert "The Bureau will utilize state leadership funds to conduct activities that improve CTE, focusing on" in lines


def test_the_states_own_bold_subheadings_stay():
    lines = [" ".join(l.split()) for l in cut(BLOCK_A).splitlines()]
    assert "Initial Stakeholder Engagement" in lines
    assert any(l.startswith("\u2022 Title") or "Secondary school stakeholders:" in l for l in lines)


def test_a_prompt_tail_left_in_the_text_is_refused(monkeypatch):
    # if a re-export of the PDF changed the prompt fonts, no prompt would be found and the Guide's wording would stay
    from src.states import iowa
    monkeypatch.setattr(iowa, "_prompt_lines", lambda raw: [])
    with pytest.raises(ValueError, match="Plan Guide"):
        cut(B_TO_FIRST_ANSWER)


def test_a_prompts_number_is_removed_with_its_line_and_no_numeral_is_left_alone():
    # the numerals "1." "2." "3." of block D's indicator prompts are separate elements, in another font, of the prompt's line
    text = cut(THROUGH_5S1)
    lines = [l.strip() for l in text.splitlines()]
    assert not [l for l in lines if re.fullmatch(r"\d+\.", l)]
    assert "(see Text Box 6 for the statutory definition" not in text
    assert "For this Perkins State Plan, the state will be using 5S1" in text
    assert "1. the percentage of CTE concentrators" not in text
    assert "5S1: Program Quality - Attained Recognized Postsecondary Credential" in lines


def test_the_last_block_runs_to_the_end_of_the_file_when_it_says_so():
    text = cut({"section_start": "B: State Determined Performance Levels (SDPL) Form\n",
                "section_end_before": "[end of file]"})
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    assert lines[0] == "B: State Determined Performance Levels (SDPL) Form"
    assert lines[-1] == "55"                                                    # the file's last page number
    assert any(l.startswith("3P1: Non-traditional Program") for l in lines)    # the last row of the last table


def test_a_marker_that_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="section_end_before"):
        cut({"section_start": "A. Plan Development and Consultation\n", "section_end_before": "Z. No such block\n"})


def src(title, slice_, **kw):
    return {"id": "ia-perkins-plan-a", "jurisdiction": "iowa", "doc_type": "perkins_plan", "title": title,
            "citation": "Iowa Perkins V State Plan 2025-2029 (updated March 2026), II.A", "slice": slice_, "format": "pdf", **kw}


def test_a_block_must_print_its_own_title_as_a_line_of_its_own():
    text = cut(BLOCK_A)
    states.check_identity(src("A. Plan Development and Consultation", BLOCK_A), text)
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src("C. Fiscal Responsibility", BLOCK_A), text)


def test_the_contents_page_listing_a_title_with_a_dot_leader_is_not_the_block():
    # page 3 prints "A. Plan Development and Consultation ........ 4": the block cut from the cover must not pass for block A
    cover = cut({"section_start": "Contents\n", "section_end_before": "Narrative Descriptions\n"}, raw=FRONT)
    assert "A. Plan Development and Consultation ....." in cover
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src("A. Plan Development and Consultation", BLOCK_A), cover)


def test_a_pdf_that_is_not_the_iowa_plan_is_refused():
    other = (FIX / "code-256-11b.pdf").read_bytes()
    with pytest.raises(ValueError, match="not the Iowa Perkins V plan"):
        cut({"section_start": "256.11B Career", "section_end_before": "92 Acts"}, raw=other)


COVER = {"section_start": "PERKINS V\n",
         "section_end_before": "Narrative Descriptions\n"}


def test_the_title_page_prints_the_version_and_no_other_block_does():
    cover = cut(COVER, raw=FRONT)
    assert states.source_version(cover, "perkins_plan", "iowa", "pdf") == "Updated March 2026"
    assert states.source_version(cut(BLOCK_A), "perkins_plan", "iowa", "pdf") == ""


def test_the_conversion_notes_say_how_the_block_was_cut_and_what_was_left_out():
    from src import ingest
    notes = ingest.conversion_notes(src("A. Plan Development and Consultation", BLOCK_A), "pdf", cut(BLOCK_A))
    assert "from the first printed 'A. Plan Development and Consultation' to the line before the first printed " \
           "'B. Program Administration and Implementation'" in notes
    assert "prompt wording" in notes and "bold" in notes
    assert "docs/spec.md, Perkins plans 2" in notes
    # the sub-items the Guide prints under B.2.b (i to iii), B.2.c (i to vii) and B.3.a (i to iv), not "i to vii under B.2.c and B.3.a"
    assert "the sub-items under B.2.b (i to iii), B.2.c (i to vii) and B.3.a (i to iv)" in notes
