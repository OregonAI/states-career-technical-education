"""Seam: src.states.to_text and check_identity for a Perkins block on the DOL WIOA State Plan Portal. The fixture is
real bytes fetched 2026-11-19: the span from the plan title to the end of the article on
https://wioaplans.dol.gov/node/544356 (block c, Fiscal Responsibility, of 'Minnesota PYs 2024-2027')."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "minnesota"
BLOCK = (FIX / "dol-plan-c.html").read_bytes()

SRC = {"id": "mn-perkins-plan-c", "jurisdiction": "minnesota", "doc_type": "perkins_plan",
       "citation": "Minnesota PYs 2024-2027 (WIOA Combined State Plan), Perkins Career and Technical Education Program, "
                   "c. Fiscal Responsibility",
       "title": "c. Fiscal Responsibility", "identity_text": "Plan: Minnesota PYs 2024-2027"}


def plan(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="minnesota", host="wioaplans.dol.gov")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = plan(BLOCK).splitlines()
    assert lines[:4] == ["Plan: Minnesota PYs 2024-2027", "Section: Perkins Career and Technical Education Program",
                         "Narrative: c.", "c. Fiscal Responsibility"]
    assert lines[4].startswith("Continuing Minnesota’s consortium model, eligible recipients must offer Career and Technical "
                               "Education (CTE) programs")


def test_the_federal_prompt_is_left_out_whether_the_portal_prints_it_or_the_state_pasted_it():
    text = plan(BLOCK)
    assert "Describe the criteria and process for how the eligible agency will approve eligible recipients" not in text
    assert "Each eligible recipient will promote academic achievement;" not in text
    assert "Located in:" not in text and "Combined Plan" not in text


def test_a_page_without_a_plan_answer_is_refused():
    with pytest.raises(ValueError, match="plan answer"):
        plan(b"<html><body><h1>Access denied</h1></body></html>")


def test_the_block_is_accepted_as_itself_and_no_dates_are_read_from_it():
    text = plan(BLOCK)
    states.check_identity(SRC, text, "html")
    assert states.effective_date(text, "perkins_plan", "minnesota") is None
    assert states.source_version(text, "perkins_plan", "minnesota", "html") == ""


@pytest.mark.parametrize("change", [{"title": "d. Accountability for Results"},
                                    {"identity_text": "Plan: Washington PYs 2026-2027 (Mod)"}])
def test_another_block_or_plan_is_refused(change):
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, **change}, plan(BLOCK), "html")
