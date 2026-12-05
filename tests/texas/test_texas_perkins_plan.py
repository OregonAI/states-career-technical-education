"""Seam: src.states (to_text, check_identity) for the Perkins blocks of Texas's WIOA combined plan 'Texas PYs
2026-2027 (Mod)' on the DOL WIOA State Plan Portal.

The fixtures are the unchanged bytes of two portal nodes fetched through the corpus Fetcher on 2026-12-04: block a
(Plan Development and Consultation, node 688296) and block d (Accountability for Results, node 689151)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "texas"
BLOCK_A = (FIX / "portal-block-a.html").read_bytes()
BLOCK_D = (FIX / "portal-block-d.html").read_bytes()


def to_text(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="texas", host="wioaplans.dol.gov")


def test_a_block_is_the_plan_and_section_names_then_texas_own_narrative():
    lines = to_text(BLOCK_A).splitlines()
    assert lines[0] == "Plan: Texas PYs 2026-2027 (Mod)"
    assert lines[1] == "Section: Perkins Career and Technical Education Program"
    assert "a. Plan Development and Consultation" in lines
    assert any(l.startswith("The Texas 2024–2028 Perkins State Plan was developed using input") for l in lines)


def test_the_plan_guides_prompt_the_portal_prints_apart_from_the_answer_is_left_out():
    text = to_text(BLOCK_A)
    assert "Describe how the State plan was developed in consultation with the stakeholders" not in text
    assert "Formal Written Public Comment" in text          # Texas's own sub-heading stays


def src(title):
    return {"id": "tx-perkins-plan-x", "jurisdiction": "texas", "doc_type": "perkins_plan", "title": title,
            "citation": "Texas PYs 2026-2027 (Mod), Perkins Career and Technical Education Program",
            "identity_text": "Plan: Texas PYs 2026-2027 (Mod)", "format": "html"}


def test_a_block_is_accepted_as_the_block_its_entry_names():
    states.check_identity(src("a. Plan Development and Consultation"), to_text(BLOCK_A))
    states.check_identity(src("d. Accountability for Results"), to_text(BLOCK_D))


def test_another_block_of_the_same_plan_is_refused_although_it_prints_the_plan_name():
    with pytest.raises(ValueError, match="a. Plan Development and Consultation"):
        states.check_identity(src("a. Plan Development and Consultation"), to_text(BLOCK_D))


def test_the_documents_notes_say_how_the_portal_block_was_read():
    from src import ingest
    entry = {**src("a. Plan Development and Consultation"), "url": "https://wioaplans.dol.gov/node/688296"}
    notes = ingest.conversion_notes(entry, "html", to_text(BLOCK_A))
    assert "Plan Guide's prompt" in notes and "left out" in notes
    assert "Texas" in notes
