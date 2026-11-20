"""Seam: src.states (to_text, check_identity, notes) for a Perkins V block on the DOL WIOA State Plan Portal.
Fixture tests/fixtures/idaho/perkins-block-c.html is unchanged bytes cut from the portal node 688696 fetched 2026-11-19
through the corpus Fetcher: the <title> element, then the page from the plan-modification label through the end of the
`plan-answer__value` div (block c, Fiscal Responsibility), then everything after it to the end of the file ("Return to top",
the footer navigation and the scripts). The federal prompt (`plan-description`) is left out of
the document (docs/spec.md, Perkins plans 2), the state's answer is kept."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "idaho"
BLOCK_C = (FIX / "perkins-block-c.html").read_bytes()
HOST = "wioaplans.dol.gov"


def portal(raw=BLOCK_C):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="idaho", host=HOST)


SRC = {"id": "id-perkins-plan-c", "jurisdiction": "idaho", "doc_type": "perkins_plan", "format": "html",
       "citation": "Idaho PYs 2026-2027 (Mod), Perkins V State Plan, block c. Fiscal Responsibility",
       "title": "Perkins Career and Technical Education Program: Fiscal Responsibility",
       "identity_text": "Perkins Career and Technical Education Program - Fiscal Responsibility"}


def test_a_block_is_the_page_title_the_modification_label_the_heading_and_the_states_answer():
    lines = portal().splitlines()
    assert lines[:3] == ["Idaho PYs 2026-2027 (Mod) - Perkins Career and Technical Education Program - Fiscal Responsibility",
                         "2 Year Modification", "c. Fiscal Responsibility"]
    assert lines[3] == "1."
    assert lines[4].startswith("Local applications and CLNAs are two separate documents used to inform projects")
    assert lines[-1].startswith("The Division maintains effort in aggregate expenditures")


def test_the_federal_prompt_and_the_portals_page_furniture_are_left_out():
    text = portal()
    assert "Describe the criteria and process" not in text and "Section: " not in text
    assert "View corresponding narrative" not in text and "Current Narrative" not in text
    assert "<" not in text and "&nbsp;" not in text and "\xa0" not in text
    for raw in (BLOCK_C, (FIX / "perkins-block-a.html").read_bytes()):
        tail = raw.split(b'class="plan-answer__value')[1]
        assert b"Return to top" in tail and b"Footer Navigation" in tail      # the fixtures hold the page after the answer
        for furniture in ("Return to top", "Footer Navigation"):
            assert furniture not in portal(raw)


def test_a_page_that_is_not_a_plan_portal_block_is_refused():
    with pytest.raises(ValueError, match="not a plan-portal block"):
        portal(b"<html><head><title>Access denied</title></head><body>nope</body></html>")


def test_the_notes_say_what_was_left_out():
    note = states.hook("idaho", "notes")(SRC, "html", portal())
    assert "federal Plan Guide prompt" in note and "left out" in note and "DOL WIOA State Plan Portal" in note


def test_a_block_page_with_no_answer_is_refused():
    page = BLOCK_C[:BLOCK_C.index(b'<h4 class="plan-answer__title">')]
    with pytest.raises(ValueError, match="no answer"):
        portal(page)


def test_a_block_is_the_cited_block_when_title_and_heading_agree_with_the_seed_entry():
    states.check_identity(SRC, portal(), "html")


def test_another_block_is_not_the_cited_block():
    with pytest.raises(ValueError, match="not Idaho PYs 2026-2027 \\(Mod\\), Perkins V State Plan, block d"):
        states.check_identity({**SRC, "citation": SRC["citation"].replace("block c. Fiscal Responsibility",
                                                                           "block d. Accountability for Results"),
                               "identity_text": "Perkins Career and Technical Education Program - Accountability for Results"},
                              portal(), "html")


def test_the_same_block_of_another_plan_year_is_not_the_cited_block():
    with pytest.raises(ValueError, match="not Idaho PYs 2028-2029"):
        states.check_identity({**SRC, "citation": SRC["citation"].replace("2026-2027", "2028-2029")},
                              portal(), "html")


def test_a_portal_block_prints_no_effective_date_or_version():
    assert states.effective_date(portal(), "perkins_plan", "idaho") is None
    assert states.source_version(portal(), "perkins_plan", "idaho", "html") == ""


def test_lists_in_an_answer_keep_their_items_as_lines_and_an_empty_item_adds_nothing():
    """Block a (tests/fixtures/idaho/perkins-block-a.html, cut from node 688126 the same way) opens its answer with an
    empty numbered item and holds a bulleted list."""
    lines = portal((FIX / "perkins-block-a.html").read_bytes()).splitlines()
    assert lines[2] == "a. Plan Development and Consultation"
    assert lines[3].startswith("The initial Idaho Perkins V State Plan was developed and posted in fiscal year 2019.")
    assert any(l.startswith("\u2022 Outreach sessions for secondary and postsecondary stakeholder groups") for l in lines)
    assert not any(l in ("1.", "•") for l in lines)
