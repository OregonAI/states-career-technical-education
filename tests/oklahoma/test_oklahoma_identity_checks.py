"""Seam: src.states.check_identity for Oklahoma's Perkins blocks. A block is the cited one only when the page prints
the plan, the Perkins section, the block's letter and the block's title (docs/spec.md, Corpus rules 10)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "oklahoma"


def plan(name):
    return states.to_text((FIX / name).read_bytes(), "html", "perkins_plan", jurisdiction="oklahoma",
                          host="wioaplans.dol.gov")


SRC_D = {"id": "ok-perkins-plan-d", "jurisdiction": "oklahoma", "doc_type": "perkins_plan", "format": "html",
         "citation": "Oklahoma PYs 2026-2027 (Mod) (WIOA Combined State Plan), Perkins Career and Technical Education "
                     "Program, d. Accountability for Results",
         "title": "d. Accountability for Results", "identity_text": "Plan: Oklahoma PYs 2026-2027 (Mod)"}
SRC_B = dict(SRC_D, id="ok-perkins-plan-b", title="b. Program Administration and Implementation")


def test_a_block_is_accepted_for_its_own_entry_only():
    states.check_identity(SRC_D, plan("dol-plan-d.html"), "html")
    states.check_identity(SRC_B, plan("dol-plan-b.html"), "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC_D, plan("dol-plan-b.html"), "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC_B, plan("dol-plan-d.html"), "html")


def test_another_plan_or_another_section_of_the_portal_is_refused():
    text = plan("dol-plan-d.html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC_D, text.replace("Oklahoma PYs 2026-2027 (Mod)", "Oklahoma PYs 2024-2027"), "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC_D, text.replace("Perkins Career and Technical Education Program",
                                                  "Wagner-Peyser Program"), "html")


def test_an_entry_without_identity_text_is_refused():
    with pytest.raises(ValueError, match="identity_text"):
        states.check_identity({k: v for k, v in SRC_D.items() if k != "identity_text"}, plan("dol-plan-d.html"), "html")


def test_a_block_missing_only_its_title_line_is_refused():
    # The narrative line alone must not vouch for the block: another block of the same plan has its own letter, but a
    # page whose heading line differs is not the cited instrument even when 'Narrative: d.' is printed.
    text = plan("dol-plan-d.html")
    assert "d. Accountability for Results" in text.splitlines()
    kept = "\n".join(l for l in text.splitlines() if l != "d. Accountability for Results")
    with pytest.raises(ValueError, match="title line"):
        states.check_identity(SRC_D, kept, "html")


def test_a_block_missing_only_its_narrative_line_is_refused():
    text = plan("dol-plan-d.html")
    kept = "\n".join(l for l in text.splitlines() if l != "Narrative: d.")
    with pytest.raises(ValueError, match="narrative line"):
        states.check_identity(SRC_D, kept, "html")


def test_only_the_portal_host_is_read_as_a_portal_node():
    raw = (FIX / "dol-plan-d.html").read_bytes()
    with pytest.raises(ValueError, match="no to_text"):
        states.to_text(raw, "html", "perkins_plan", jurisdiction="oklahoma", host="example.org")
