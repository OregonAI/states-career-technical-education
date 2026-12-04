"""Seam: src.states.to_text and check_identity for a Perkins block on the DOL WIOA State Plan Portal. The fixtures are
real bytes fetched 2026-12-03 through the corpus Fetcher: https://wioaplans.dol.gov/node/688076 (block a, Plan Development
and Consultation) and node/688646 (block c, Fiscal Responsibility) of 'Arkansas PYs 2026-2027 (Mod)'."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "arkansas"
BLOCK_A = (FIX / "dol-plan-a.html").read_bytes()
BLOCK_C = (FIX / "dol-plan-c.html").read_bytes()

SRC = {"id": "ar-perkins-plan-a", "jurisdiction": "arkansas", "doc_type": "perkins_plan",
       "citation": "Arkansas PYs 2026-2027 (Mod) (WIOA Combined State Plan), Perkins Career and Technical Education "
                   "Program, a. Plan Development and Consultation",
       "title": "a. Plan Development and Consultation", "identity_text": "Plan: Arkansas PYs 2026-2027 (Mod)"}


def plan(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="arkansas", host="wioaplans.dol.gov")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = plan(BLOCK_A).splitlines()
    assert lines[:4] == ["Plan: Arkansas PYs 2026-2027 (Mod)", "Section: Perkins Career and Technical Education Program",
                         "Narrative: a.", "a. Plan Development and Consultation"]
    assert lines[4].startswith("The Arkansas Department of Education developed the state")
    assert "• Business and industry" in lines


def test_the_portal_chrome_and_the_federal_prompt_are_left_out():
    text = plan(BLOCK_A)
    assert "Skip to main content" not in text and "Log in" not in text
    assert "Describe how the State plan was developed" not in text      # the Plan Guide's prompt, div.plan-description


def test_a_block_is_written_to_its_last_paragraph():
    lines = plan(BLOCK_C).splitlines()
    assert lines[:3] == ["Plan: Arkansas PYs 2026-2027 (Mod)", "Section: Perkins Career and Technical Education Program",
                         "Narrative: c."]
    assert lines[-1].endswith("fiscal effort was aggregate expenditures of $29,253,313.")


def test_the_block_is_the_cited_one_or_nothing_is_written():
    text = plan(BLOCK_A)
    states.check_identity(SRC, text, "html")
    with pytest.raises(ValueError, match="narrative"):
        states.check_identity({**SRC, "title": "b. Program Administration and Implementation"}, text, "html")
    with pytest.raises(ValueError, match="plan"):
        states.check_identity({**SRC, "identity_text": "Plan: Arkansas PYs 2024-2027"}, text, "html")


def test_a_page_that_is_not_a_plan_node_is_refused():
    with pytest.raises(ValueError, match="plan answer"):
        plan(b"<html><body><h1>Just a moment...</h1></body></html>")


def test_a_title_the_page_does_not_print_as_a_line_of_the_narrative_is_refused():
    with pytest.raises(ValueError, match="title"):
        states.check_identity({**SRC, "title": "a. Plan Development and Something Else"}, plan(BLOCK_A), "html")


def test_an_answer_that_repeats_the_federal_prompt_is_the_states_own_text_and_is_kept_whole():
    prompt = "Describe how the State plan was developed in consultation with the stakeholders named in the Act."
    page = (b"<html><body><h4 class='plan-title'>Plan: X</h4><h4 class='plan-title'>Section: Y</h4>"
            b"<h4 class='plan-title'>Narrative: a.</h4><h3>a. Title</h3>"
            b"<div class='plan-description'><p>" + prompt.encode() + b"</p></div>"
            b"<div class='plan-answer__value'><p>" + prompt.encode() + b" The department met with them.</p>"
            b"<p>" + prompt.encode() + b"</p></div></body></html>")
    lines = plan(page).splitlines()
    assert lines.count(prompt) == 1 and f"{prompt} The department met with them." in lines
    assert lines[-1] == prompt
