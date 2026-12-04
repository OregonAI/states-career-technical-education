"""Seam: src.states.to_text and check_identity for a Perkins block on the DOL WIOA State Plan Portal. The fixture is
real bytes fetched 2026-12-04: the span from the plan title to the end of the article on
https://wioaplans.dol.gov/node/543716 (block a, Plan Development and Consultation, of 'Georgia PYs 2024-2027')."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "georgia"
BLOCK = (FIX / "dol-plan-a.html").read_bytes()

SRC = {"id": "ga-perkins-plan-a", "jurisdiction": "georgia", "doc_type": "perkins_plan", "format": "html",
       "citation": "Georgia PYs 2024-2027 (WIOA Combined State Plan), Perkins Career and Technical Education Program, "
                   "a. Plan Development and Consultation",
       "title": "a. Plan Development and Consultation", "identity_text": "Plan: Georgia PYs 2024-2027"}


def plan(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="georgia", host="wioaplans.dol.gov")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = plan(BLOCK).splitlines()
    assert lines[:4] == ["Plan: Georgia PYs 2024-2027", "Section: Perkins Career and Technical Education Program",
                         "Narrative: a.", "a. Plan Development and Consultation"]
    assert any(l.startswith("Writing of this combined Perkins V/WIOA plan began with a cross-agency working group")
               for l in lines)


def test_the_federal_prompt_and_its_statutory_text_box_are_left_out():
    text = plan(BLOCK)
    assert "Text Box 1: Statutory Requirements for State Plan Consultation" not in text
    assert "Describe opportunities for the public to comment in person and in writing" not in text
    assert "Located in:" not in text and "View corresponding narrative" not in text


def test_the_block_is_the_cited_one_only_when_its_names_are_printed():
    text = plan(BLOCK)
    states.check_identity(SRC, text)
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "b. Program Administration and Implementation"}, text)
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "identity_text": "Plan: Georgia PYs 2020-2023"}, text)


def test_a_page_without_a_plan_answer_is_refused():
    with pytest.raises(ValueError, match="plan answer"):
        plan(b"<html><body><h1>Access denied</h1></body></html>")


# Block d (II.D) of the same plan, fetched 2026-12-04 from https://wioaplans.dol.gov/node/544571: the span from the plan
# title to the end of the article. Georgia pastes the federal prompt in bold and types its own bold "Secondary" subheading
# after a line break in the same paragraph.
BLOCK_D = (FIX / "dol-plan-d.html").read_bytes()


def test_the_states_subheading_typed_after_a_pasted_prompt_in_one_paragraph_is_kept():
    lines = plan(BLOCK_D).splitlines()
    i = next(n for n, l in enumerate(lines) if l.startswith("In alignment with Georgia’s approved ESSA plan"))
    assert lines[i - 1] == "Secondary"
    assert not any("a description of how the State determined levels of performance set by the eligible agency" in l
                   for l in lines)


# Block c (II.C), fetched 2026-12-04 from https://wioaplans.dol.gov/node/544286, cut the same way.
BLOCK_C = (FIX / "dol-plan-c.html").read_bytes()


def test_the_states_subheading_after_a_pasted_prompt_is_kept_in_block_c_too():
    lines = plan(BLOCK_C).splitlines()
    i = next(n for n, l in enumerate(lines) if l.startswith("Through the CLNA process, each secondary eligible recipient"))
    assert lines[i - 1] == "Secondary"


# One test for each way the prompt is recognised, so that taking any one away fails a test.

def test_a_paragraph_and_a_list_item_that_are_a_run_of_the_prompt_are_left_out():
    text = plan(BLOCK_C)
    assert "each eligible recipient will promote academic achievement" not in text


def test_a_retyped_prompt_block_with_a_word_or_two_changed_is_left_out():
    assert "Consistent with section 122(e)(1) of Perkins V, each eligible agency must develop" not in plan(BLOCK)
    assert "Describe the procedure the eligible agency adopted for determining State determined levels" not in plan(BLOCK_D)


def test_a_prompt_run_at_the_head_of_a_paragraph_is_cut_and_the_rest_of_the_paragraph_kept():
    lines = plan(BLOCK_D).splitlines()
    assert not any("a description of how the State determined levels of performance" in l for l in lines)
    assert "Secondary" in lines
