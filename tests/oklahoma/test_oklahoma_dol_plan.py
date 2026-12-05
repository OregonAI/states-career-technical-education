"""Seam: src.states.to_text for a Perkins block of Oklahoma's plan on the DOL WIOA State Plan Portal. The fixtures are
real bytes the Fetcher returned on 2026-12-04: https://wioaplans.dol.gov/node/689106 (block d, Accountability for
Results) and https://wioaplans.dol.gov/node/688536 (block b, Program Administration and Implementation) of 'Oklahoma
PYs 2026-2027 (Mod)'."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "oklahoma"
BLOCK_D = (FIX / "dol-plan-d.html").read_bytes()
BLOCK_B = (FIX / "dol-plan-b.html").read_bytes()


def plan(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="oklahoma", host="wioaplans.dol.gov")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = plan(BLOCK_D).splitlines()
    assert lines[:5] == ["Plan: Oklahoma PYs 2026-2027 (Mod)", "Section: Perkins Career and Technical Education Program",
                         "Narrative: d.", "d. Accountability for Results", "1. Indicator of Program Quality"]
    assert lines[5].startswith("Oklahoma is using the program quality measure, the percentage of CTE concentrators")


def test_the_portals_federal_prompt_is_left_out():
    text = plan(BLOCK_D)
    assert "Identify and include at least one (1) of the following indicators" not in text
    assert "Located in:" not in text and "Combined Plan" not in text


def test_the_states_own_item_headings_stay_though_they_repeat_the_guides_item_titles():
    # Oklahoma typed the Guide's item titles as the headings of its answers (07, section 3.2); they are the
    # state's structure, not a pasted prompt (spec, Perkins plans 2; Alaska keeps the same titles).
    lines = plan(BLOCK_B).splitlines()
    for heading in ("1. State’s Vision for Education and Workforce Development",
                    "2.Implement Career and Technical Education Programs and Programs of Study",
                    "ii. Expand access to career and technical education for special populations",
                    "iii. Employability skills in programs of study",
                    "3. Meeting the Needs of Special Populations"):
        assert heading in lines, heading
