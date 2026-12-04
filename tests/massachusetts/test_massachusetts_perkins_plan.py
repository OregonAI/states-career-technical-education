"""Seam: src.states (to_text, check_identity, source_version, effective_date) for the Perkins V state plan, one Word file
on DESE's site. The shared Word reader (`corpus_toolkit.docx_to_text`) reads it whole. Fixtures are the unchanged bytes the
corpus Fetcher returned on 2026-12-04: the plan, and another Word file DESE posts (Perkins Enrollment)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "massachusetts"
PLAN = (FIX / "perkins-plan-fy2024-27.docx").read_bytes()
OTHER = (FIX / "perkins-enrollment.docx").read_bytes()

SRC = {"id": "ma-perkins-plan", "jurisdiction": "massachusetts", "doc_type": "perkins_plan", "format": "docx",
       "citation": "Massachusetts Perkins V State Plan, FY 2024-27 (new state plan, submitted May 2024)",
       "title": "Massachusetts Perkins V State Plan, FY 2024-27"}


def plan_text(raw=PLAN):
    return states.to_text(raw, "docx", "perkins_plan", jurisdiction="massachusetts")


def test_the_plan_file_is_the_massachusetts_plan_when_it_prints_the_state_and_the_plan_title():
    states.check_identity(SRC, plan_text(), "docx")


def test_another_word_file_from_the_same_site_is_not_the_plan():
    with pytest.raises(ValueError, match="not the Massachusetts Perkins V state plan"):
        states.check_identity(SRC, plan_text(OTHER), "docx")


def test_a_plan_of_another_state_is_not_the_massachusetts_plan():
    text = plan_text().replace("State Name: Massachusetts", "State Name: Maine")
    with pytest.raises(ValueError, match="not the Massachusetts Perkins V state plan"):
        states.check_identity(SRC, text, "docx")


def test_the_plan_prints_no_effective_date_and_no_version_so_neither_is_read():
    text = plan_text()
    assert states.effective_date(text, "perkins_plan", "massachusetts") is None
    assert states.source_version(text, "perkins_plan", "massachusetts", "docx") == ""
