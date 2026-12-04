"""Seam: src.states (to_text, check_identity, source_version, notes) for the Kansas Perkins V state plan: one PDF that the
Board of Regents posts as 'Perkins V Approved State Plan' (https://kansasregents.gov/resources/KS_2020_State_Plan.pdf, 54
pages), cut into documents at its printed block headings. tests/fixtures/kansas/plan-pages.pdf holds pages 1, 2, 3, 4, 5, 6,
33, 34, 45, 46, 48, 49, 50, 53 and 54 of the bytes fetched 2026-12-04 through the corpus Fetcher, each page unchanged (pdfseparate
and pdfunite): the title page, the start of block A (page 2) and its first prompts, the start of block B (page 5), block C's
first page (a prompt whose number is set apart from its words), block D's first page, the budget form, the first page of the
Guide's Table 6 and the SDLP form."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "kansas"
PLAN = (FIX / "plan-pages.pdf").read_bytes()

A = {"section_start": "I. NARRATIVE DESCRIPTIONS\n",
     "section_end_before": "B.       Program Administration and Implementation\n"}
B = {"section_start": "B.       Program Administration and Implementation\n", "section_end_before": "C. Fiscal Responsibility\n"}
C = {"section_start": "C. Fiscal Responsibility\n", "section_end_before": "D. Accountability for Results\n"}
D = {"section_start": "D. Accountability for Results\n", "section_end_before": "B:     Budget Form\n"}


def plan(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="kansas", slice_=slice_, host="kansasregents.gov")


def test_a_block_is_the_lines_from_its_heading_to_the_next_blocks_heading():
    text = plan(A)
    assert text.startswith("I. NARRATIVE DESCRIPTIONS\n\nA. Plan Development and Consultation\n")
    assert "The Kansas State Plan was developed in consultation with representatives from each of the stakeholder groups" in text
    assert "B.       Program Administration" not in text


def test_the_plan_guides_prompts_set_in_bold_italic_are_left_out_and_the_states_answers_stay():
    text = plan(A)
    assert "Describe how the State plan was developed in consultation" not in text      # the Guide's prompt, bold italic
    assert "Consistent with section 122(e)(1) of Perkins V, each eligible agency must develop" not in text
    assert "Describe opportunities for the public to comment" not in text
    assert "To fulfill the requirements of Perkins V, state agencies listed under section 122(e)(1)(A)-(C) formed" in text
    assert "Required Stakeholder Consultation Groups" in text                             # the state's own subheading stays


def test_a_prompt_whose_number_is_a_separate_plain_bold_element_is_left_out_with_its_number():
    text = plan(C)
    assert text.startswith("C. Fiscal Responsibility\n")
    assert "Describe the criteria and process for how the eligible agency will approve" not in text
    assert "a. each eligible recipient will promote academic achievement;" not in text
    assert "Eligible secondary recipients will submit an annual application" in text


TITLE = {"section_start": "U. S. Department of Education\n", "section_end_before": "I. NARRATIVE DESCRIPTIONS\n"}
BUDGET = {"section_start": "B:     Budget Form\n",
          "section_end_before": "Table 6: Section 113(b) Core Indicators of Performance\n"}
SDLP = {"section_start": "B:    State Determined Levels of Performance (SDLP) Form\n",
        "section_end_before": " " * 46 + "55\n"}


def test_the_title_page_stops_where_the_narrative_starts():
    text = plan(TITLE)
    assert "KANSAS STATE PLAN" in text and "(2020-2023)" in text and "(Perkins V)" in text
    assert "NARRATIVE DESCRIPTIONS" not in text


def test_a_block_that_follows_the_budget_form_page_ends_before_it():
    text = plan(D)
    assert text.startswith("D. Accountability for Results\n")
    assert "Budget Form" not in text and "$11,362,299" not in text


def test_the_budget_form_is_the_states_numbers_without_the_guides_table_that_follows():
    text = plan(BUDGET)
    assert "Total Perkins V Allocation" in text and "$11,362,299" in text
    assert "Core Indicators of Performance" not in text


def test_the_sdlp_form_is_cut_to_the_last_line_the_state_prints_on_it_without_the_page_number():
    text = plan(SDLP)
    assert text.startswith("B:    State Determined Levels of Performance (SDLP) Form\n")
    assert "1P1: Post-Program Placement          75" in text
    assert text.rstrip().endswith("Provide any additional information regarding SDLPs, as necessary:")


def test_a_marker_the_pdf_does_not_print_is_an_error_not_an_empty_document():
    with pytest.raises(ValueError, match="section_start"):
        plan({"section_start": "Z. Nothing\n", "section_end_before": "Y.\n"})
    with pytest.raises(ValueError, match="section_end_before"):
        plan({"section_start": "C. Fiscal Responsibility\n", "section_end_before": "Z. Nothing\n"})


def plan_src(title, slice_, identity_text=None):
    src = {"id": "ks-x", "jurisdiction": "kansas", "doc_type": "perkins_plan", "citation": "Kansas State Plan (2020-23)",
           "title": title, "slice": slice_, "format": "pdf"}
    if identity_text:
        src["identity_text"] = identity_text
    return src


def test_a_block_is_the_cited_block_when_it_prints_its_title_as_a_line_of_its_own():
    states.check_identity(plan_src("A. Plan Development and Consultation", A), plan(A))
    states.check_identity(plan_src("B: Budget Form", BUDGET, "B:     Budget Form"), plan(BUDGET))
    states.check_identity(plan_src("Kansas State Plan title page", TITLE, "KANSAS STATE PLAN"), plan(TITLE))


def test_a_block_that_is_another_block_is_not_the_cited_instrument():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(plan_src("C. Fiscal Responsibility", A), plan(A))
    with pytest.raises(ValueError, match="not the cited instrument"):
        # the title is in the text but inside a sentence, not a line of its own
        states.check_identity(plan_src("Plan Development", A), plan(A))


def test_a_pdf_that_does_not_print_the_plans_title_is_not_cut_at_all():
    other = (FIX / "policy-manual-pages.pdf").read_bytes()
    with pytest.raises(ValueError, match="not the Kansas Perkins V state plan"):
        plan(A, other)


def test_a_prompt_line_that_the_layout_text_does_not_hold_is_an_error_not_a_silent_keep(monkeypatch):
    from src.states import kansas
    monkeypatch.setattr(kansas, "_prompt_lines", lambda raw: {2: ["thisline" "isnotonthepage"]})
    with pytest.raises(ValueError, match="prompt line"):
        plan(A)


def test_a_line_that_mixes_bold_italic_prompt_words_with_the_states_plain_words_is_not_a_prompt_line(monkeypatch):
    # pdftohtml -xml output for one page: a pure prompt line, a mixed line and a plain line (synthetic: the real plan has none)
    xml = ('<pdf2xml><page number="2">'
           '<text top="100" left="50"><i><b>Describe the consultation process</b></i></text>'
           '<text top="120" left="50"><i><b>Describe the process</b></i></text>'
           '<text top="120" left="300">and the State answered it in March</text>'
           '<text top="140" left="50">The State answered in full.</text>'
           '</page></pdf2xml>')
    from src.states import kansas
    monkeypatch.setattr(kansas.subprocess, "run",
                        lambda *a, **k: type("R", (), {"stdout": xml.encode()})())
    keys = kansas._prompt_lines(b"%PDF")
    assert keys == {2: [kansas._key("Describe the consultation process")]}
