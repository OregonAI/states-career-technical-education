"""Seam: src.states (to_text, check_identity, extra_notes) for the Perkins blocks of Ohio's combined plan on the
U.S. Department of Labor WIOA State Plan Portal. Fixtures in tests/fixtures/ohio/ are the unchanged bytes fetched
2026-12-04 through the corpus Fetcher: node 688246 (block a, Plan Development and Consultation) and node 689101
(block d, Accountability for Results, which carries eleven charts as images)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "ohio"
BLOCK_A = (FIX / "portal-perkins-a.html").read_bytes()
BLOCK_D = (FIX / "portal-perkins-d.html").read_bytes()


def plan(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="ohio", host="wioaplans.dol.gov")


def test_a_block_is_the_plan_the_section_and_the_heading_the_portal_prints_then_the_states_narrative():
    lines = plan(BLOCK_A).splitlines()
    assert lines[:4] == ["Plan: Ohio PYs 2026-2027 (Mod)", "Section: Perkins Career and Technical Education Program",
                         "Narrative: a.", "a. Plan Development and Consultation"]
    assert lines[4] == "(a1) Plan Development and Consultation"
    assert lines[5].startswith("The Ohio Department of Education and Workforce (ODEW) and the Ohio Department of Higher "
                               "Education (ODHE) developed the Perkins State Plan collaboratively")
    assert lines[-1] == "Ohio’s Combined State Plan is built through the collaboration of various state agencies and stakeholders to incorporate programs required under WIOA."


def test_the_federal_plan_guide_prompt_the_portal_prints_apart_from_the_answer_is_not_the_text():
    assert "See Text Box 1 for the statutory requirements for State plan consultation" not in plan(BLOCK_A)


A_SRC = {"id": "oh-perkins-plan-a", "jurisdiction": "ohio", "doc_type": "perkins_plan", "format": "html",
         "citation": "Ohio PYs 2026-2027 (Mod) (WIOA Combined State Plan), Perkins Career and Technical Education "
                     "Program, a. Plan Development and Consultation",
         "title": "a. Plan Development and Consultation", "identity_text": "Plan: Ohio PYs 2026-2027 (Mod)"}
D_SRC = {**A_SRC, "id": "oh-perkins-plan-d", "title": "d. Accountability for Results"}


def test_a_node_is_the_cited_block_when_it_prints_the_plan_the_section_the_letter_and_the_title():
    states.check_identity(A_SRC, plan(BLOCK_A), "html")
    states.check_identity(D_SRC, plan(BLOCK_D), "html")


def test_a_node_of_another_block_is_not_the_cited_block():
    with pytest.raises(ValueError, match="narrative"):
        states.check_identity({**A_SRC, "title": "d. Accountability for Results"}, plan(BLOCK_A), "html")


def test_a_node_of_another_plan_is_not_the_cited_block():
    with pytest.raises(ValueError, match="plan line 'plan: ohio pys 2024-2027'"):
        states.check_identity({**A_SRC, "identity_text": "Plan: Ohio PYs 2024-2027"}, plan(BLOCK_A), "html")


def test_an_entry_with_no_identity_text_is_refused():
    with pytest.raises(ValueError, match="needs identity_text"):
        states.check_identity({k: v for k, v in A_SRC.items() if k != "identity_text"}, plan(BLOCK_A), "html")


def test_the_notes_count_the_charts_the_portal_publishes_as_images_that_add_no_text():
    notes = states.hook("ohio", "extra_notes")(A_SRC, "html", plan(BLOCK_A), None, "")
    assert "2 figures" in notes and "no text" in notes
    assert states.hook("ohio", "extra_notes")(D_SRC, "html", plan(BLOCK_D), None, "").count("11 figures") == 1
    assert states.hook("ohio", "extra_notes")(A_SRC, "html", "Plan: x\nNo images here.\n", None, "") == ""


def test_a_single_image_is_a_figure_not_figures():
    notes = states.hook("ohio", "extra_notes")(A_SRC, "html", "Plan: x\n[Image: Chart]\n", None, "")
    assert "1 figure of this block as images" in notes and "figures" not in notes
