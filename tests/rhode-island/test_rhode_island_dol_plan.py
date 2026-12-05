"""Seam: src.states.to_text and check_identity for a Perkins block on the DOL WIOA State Plan Portal. The fixture is real
bytes fetched 2026-12-04 from https://wioaplans.dol.gov/node/544736 (block d, Accountability for Results, of 'Rhode Island
PYs 2024-2027'): the span from the plan title to the end of the article, with the narrative cut after the II.D.3.a
paragraphs (the state's own text between them is whole)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "rhode-island"
BLOCK = (FIX / "dol-plan-d-excerpt.html").read_bytes()

SRC = {"id": "ri-perkins-plan-d", "jurisdiction": "rhode-island", "doc_type": "perkins_plan",
       "citation": "Rhode Island PYs 2024-2027 (WIOA Combined State Plan), Perkins Career and Technical Education Program, "
                   "d. Accountability for Results",
       "title": "d. Accountability for Results", "identity_text": "Plan: Rhode Island PYs 2024-2027"}


def plan(raw=BLOCK):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="rhode-island", host="wioaplans.dol.gov")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = plan().splitlines()
    assert lines[:4] == ["Plan: Rhode Island PYs 2024-2027", "Section: Perkins Career and Technical Education Program",
                         "Narrative: d.", "d. Accountability for Results"]
    assert "For Perkins accountability purposes, Rhode Island will adopt work-based learning (option C) as a "\
           "secondary-level program indicator. Work-based learning (WBL) is a requirement of all students in CTE programs." in lines


def test_the_federal_prompt_is_left_out_whether_the_portal_prints_it_or_the_state_pasted_it_in_bold_italics():
    text = plan()
    assert "Identify and include at least one (1) of the following indicators" not in text      # portal's own prompt
    for pasted in ("a) the percentage of CTE concentrators", "II.D.2. Provide on the form",      # retyped, bold italic
                   "II.D.3.a Describe the procedure the eligible agency adopted", "Provide the eligible agency’s measurement definition"):
        assert pasted not in text


def test_a_bold_italic_sentence_that_is_the_states_own_is_kept():
    assert "The following are the list of credentials that count toward the Postsecondary Success" in plan().splitlines()


def test_the_cited_block_passes_and_another_blocks_text_is_refused():
    states.check_identity(SRC, plan())
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "c. Fiscal Responsibility"}, plan())
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "identity_text": "Plan: Another State PYs 2024-2027"}, plan())


def test_a_state_sentence_that_repeats_the_words_of_a_prompt_is_kept_whole():
    # the 5S3 description is the state's own, and its words are a run of the Guide's option (c): it must not be cut or dropped
    assert "Description: The percentage of CTE concentrators graduating from high school having participated in "\
           "work-based learning that meets the standards from the Governor’s Workforce Board Guidance and any relevant "\
           "CTE Board Standards." in plan().splitlines()


BLOCK_B = (FIX / "dol-plan-b-excerpt.html").read_bytes()
# real bytes of block b (portal node 544166): the pasted prompts II.B.2.d and II.B.4.a, each followed by the state's answer


def test_the_states_answer_that_opens_with_the_prompts_words_is_kept_and_the_pasted_prompt_is_not():
    lines = plan(BLOCK_B).splitlines()
    assert ("RIDE will include the opportunity for secondary school students to participate in dual or concurrent "
            "enrollment programs and/or early college high school through:") in lines
    assert any(l.startswith("RIDE will support the recruitment and preparation of teachers, including special education "
                            "teachers, faculty, school principals, administrators, specialized instructional support personnel, "
                            "and paraprofessionals, to provide world-class CTE instruction in Rhode Island.") for l in lines)
    assert not any(l.startswith(("II.B.2.d.", "II.B.4.a.")) for l in lines)


def test_a_pasted_prompt_that_is_not_set_in_bold_italics_is_left_out_by_its_label():
    text = plan((FIX / "dol-plan-a-excerpt.html").read_bytes())
    assert "II.A.2. Consistent with section 122(e)(1)" not in text
    assert "II.A.3. Describe opportunities for the public to comment" not in text
    assert "II.A.1. Describe how the State plan was developed" not in text


def test_a_short_heading_the_state_set_that_starts_with_a_plan_guide_label_is_kept():
    """The fixture is block b (node 544166) cut to the three headings and the pasted prompt that follows each."""
    lines = plan((FIX / "dol-plan-b-headings-excerpt.html").read_bytes()).splitlines()
    for heading in ("II.B.2. Implementing Career and Technical Education Programs and Programs of Study",
                    "II.B.3. Meeting the Needs of Special Populations",
                    "II.B.4. Preparing Teachers and Faculty"):
        assert heading in lines
