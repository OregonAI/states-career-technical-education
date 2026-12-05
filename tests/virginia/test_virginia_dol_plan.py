"""Seam: src.states.to_text and check_identity for a Perkins block on the DOL WIOA State Plan Portal. The fixture is
real bytes fetched 2026-12-04: the span from the plan title to the end of the article on
https://wioaplans.dol.gov/node/543921 (block a, Plan Development and Consultation, of 'Virginia PYs 2024-2027')."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "virginia"
BLOCK = (FIX / "dol-plan-a.html").read_bytes()

SRC = {"id": "va-perkins-plan-a", "url": "https://wioaplans.dol.gov/node/543921", "jurisdiction": "virginia", "doc_type": "perkins_plan", "format": "html",
       "title": "a. Plan Development and Consultation", "identity_text": "Plan: Virginia PYs 2024-2027"}


def plan(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="virginia", host="wioaplans.dol.gov")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = plan(BLOCK).splitlines()
    assert lines[:5] == ["Plan: Virginia PYs 2024-2027", "Section: Perkins Career and Technical Education Program",
                         "Narrative: a.", "a. Plan Development and Consultation", "Perkins State Plan Development"]
    assert lines[5].startswith("The Virginia Department of Education (VDOE) developed its Perkins Four-Year State Plan")


def test_the_federal_prompts_the_state_pasted_into_its_answer_are_left_out():
    text = plan(BLOCK)
    assert "II.A.1. Describe how the State Plan was developed" not in text
    assert "II.A.2. Consistent with section 122(e)(1)" not in text
    assert "II.A.3. Describe opportunities for the public to comment" not in text


def test_the_states_own_narrative_after_a_pasted_prompt_is_kept():
    text = plan(BLOCK)
    assert "Funding split between secondary education and postsecondary education" in text
    assert "The public had the opportunity to comment on the draft Plan from February 28" in text


def test_the_plan_node_is_the_cited_block():
    states.check_identity(SRC, plan(BLOCK), "html")


def test_another_blocks_text_is_refused_for_this_entry():
    other = plan(BLOCK).replace("a. Plan Development and Consultation", "b. Program Administration and Implementation")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC, other.replace("Narrative: a.", "Narrative: b."), "html")


def test_another_plan_is_refused():
    other = plan(BLOCK).replace("Virginia PYs 2024-2027", "Virginia PYs 2026-2027")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC, other, "html")


def test_a_page_without_a_plan_answer_is_refused():
    with pytest.raises(ValueError, match="plan answer"):
        plan(b"<html><body><h1>Access denied</h1></body></html>")
