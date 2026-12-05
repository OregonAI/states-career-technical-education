"""Seam: src.states.to_text and check_identity for a Perkins block on the DOL WIOA State Plan Portal. The fixture is the
unchanged bytes fetched 2026-12-04 through the corpus Fetcher from https://wioaplans.dol.gov/node/543871 (block a, Plan
Development and Consultation, of 'Pennsylvania PYs 2024-2027')."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "pennsylvania"
BLOCK = (FIX / "dol-plan-a.html").read_bytes()

SRC = {"id": "pa-perkins-plan-a", "jurisdiction": "pennsylvania", "doc_type": "perkins_plan",
       "citation": "Pennsylvania PYs 2024-2027 (WIOA Combined State Plan), Perkins Career and Technical Education "
                   "Program, a. Plan Development and Consultation",
       "title": "a. Plan Development and Consultation", "identity_text": "Plan: Pennsylvania PYs 2024-2027"}


def plan(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="pennsylvania", host="wioaplans.dol.gov")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = plan(BLOCK).splitlines()
    assert lines[:5] == ["Plan: Pennsylvania PYs 2024-2027", "Section: Perkins Career and Technical Education Program",
                         "Narrative: a.", "a. Plan Development and Consultation",
                         lines[4]]
    assert lines[4].startswith("The Pennsylvania Department of Education (PDE) engaged local stakeholders")


def test_the_federal_prompt_the_state_pasted_into_its_answer_is_left_out_and_the_states_words_stay():
    text = plan(BLOCK)
    assert "Describe how the State plan was developed in consultation with the stakeholders" not in text
    assert "Describe opportunities for the public to comment in person and in writing" not in text
    assert "PDE accepted public comment on the proposed Perkins V State Plan from January 2-February 3, 2020" in text


def test_a_block_is_the_cited_block_when_it_prints_the_plan_the_section_the_narrative_letter_and_the_title():
    states.check_identity(SRC, plan(BLOCK), "html")


@pytest.mark.parametrize("change, what", [
    ({"title": "b. Program Administration and Implementation"}, "narrative"),
    ({"identity_text": "Plan: Pennsylvania PYs 2020-2023"}, "plan"),
    ({"title": "a. Something Else"}, "title"),
])
def test_another_block_or_plan_is_not_the_cited_block(change, what):
    with pytest.raises(ValueError, match=f"not the cited instrument.*{what}"):
        states.check_identity({**SRC, **change}, plan(BLOCK), "html")


def test_a_portal_entry_without_identity_text_is_refused():
    with pytest.raises(ValueError, match="identity_text"):
        states.check_identity({k: v for k, v in SRC.items() if k != "identity_text"}, plan(BLOCK), "html")
