"""Seam: src.states.check_identity and src.states.extra_notes for the blocks of Wyoming's Perkins V state plan, cut from
the one PDF at its lettered headings (fixture tests/fixtures/wyoming/perkins-plan.pdf: the whole plan as fetched
2026-12-04; see test_wyoming_pdf_slices.py)."""
from pathlib import Path

import pytest

from src import states
from test_wyoming_pdf_slices import PLAN, plan   # noqa: F401  (tests/ is on the path: tests/conftest.py)

BLOCK_C = {"section_start": "C. Fiscal Responsibility", "section_end_before": "D. Accountability For Results"}


def src(title, slice_=BLOCK_C):
    return {"id": "wy-perkins-plan-x", "jurisdiction": "wyoming", "doc_type": "perkins_plan", "format": "pdf",
            "citation": "Wyoming Perkins V State Plan", "title": title, "identity_text": "Perkins V State Plan",
            "slice": slice_}


def test_a_block_is_the_cited_one_when_its_title_is_a_line_of_the_cut():
    states.check_identity(src("C. Fiscal Responsibility"), plan(BLOCK_C), "pdf")


def test_a_block_is_refused_when_its_title_only_runs_into_a_longer_line():
    """The plan prints the title of a block as a heading of its own: 'C. Fiscal Responsibility' inside a sentence (or a
    contents row) is not the block."""
    text = "Perkins V State Plan\nSee C. Fiscal Responsibility of this plan for the allocation rules.\n"
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src("C. Fiscal Responsibility"), text, "pdf")


def test_a_cut_of_another_block_is_not_this_block():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src("D. Accountability For Results"), plan(BLOCK_C), "pdf")


def test_the_plan_is_still_refused_when_the_pdf_is_not_the_plan():
    text = plan(BLOCK_C).replace("Perkins V State Plan", "Perkins Plan")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**src("C. Fiscal Responsibility"), "identity_text": "Perkins V State Plan | 15"}, text, "pdf")
