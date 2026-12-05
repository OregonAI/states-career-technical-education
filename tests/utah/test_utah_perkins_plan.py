"""Seam: src.states (to_text, check_identity) for one Perkins block of Utah's WIOA combined plan on the DOL WIOA State
Plan Portal (wioaplans.dol.gov/node/NNNNNN). The fixture is the unchanged bytes fetched 2026-12-04 through the corpus
Fetcher: node 689156, 'd. Accountability for Results' of the plan 'Utah PYs 2026-2027 (Mod)'."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "utah"
NODE_D = (FIX / "portal-perkins-d.html").read_bytes()


def block(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="utah", host="wioaplans.dol.gov")


def test_a_portal_block_opens_with_the_plan_the_section_and_the_blocks_heading():
    assert block(NODE_D).splitlines()[:4] == [
        "Plan: Utah PYs 2026-2027 (Mod)",
        "Section: Perkins Career and Technical Education Program",
        "Narrative: d.",
        "d. Accountability for Results"]


def test_a_portal_block_is_the_states_answer_and_not_the_guides_prompt():
    text = block(NODE_D)
    assert text.splitlines()[4].startswith("Utah has selected the percentage of CTE concentrators")
    assert "Describe the State" not in text


def test_a_portal_page_that_is_not_a_plan_node_is_refused():
    with pytest.raises(ValueError, match="not a portal plan node"):
        block(b"<html><body><p>Log in to continue</p></body></html>")


def test_a_block_is_the_cited_block_when_the_page_prints_the_plan_name():
    src = {"id": "ut-perkins-plan-d", "jurisdiction": "utah", "doc_type": "perkins_plan",
           "title": "d. Accountability for Results", "identity_text": "Plan: Utah PYs 2026-2027 (Mod)"}
    states.check_identity(src, block(NODE_D), "html")


def test_a_block_of_another_states_plan_is_not_the_cited_plan():
    src = {"id": "ut-perkins-plan-d", "jurisdiction": "utah", "doc_type": "perkins_plan",
           "title": "d. Accountability for Results", "identity_text": "Plan: Utah PYs 2026-2027 (Mod)"}
    other = block(NODE_D).replace("Utah PYs", "Texas PYs")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src, other, "html")
