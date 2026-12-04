"""Seam: src.states.to_text for a section of an LCTCS policy PDF (Policy 1.017, Institutional Agreements, Transfer, and
Articulation, fetched 2026-12-04 through the corpus Fetcher; unchanged bytes), of which only the item on common course
numbering and credit for industry-based certifications in technical education is CTE-specific."""
from pathlib import Path

import pytest

from src import states

POLICY = (Path(__file__).resolve().parent.parent / "fixtures" / "louisiana" / "lctcs-policy-1-017.pdf").read_bytes()
ITEM_2 = {"section_start": "2. Further, the Board has mandated common course numbering across all technical education",
          "section_end_before": "Transfer of Coursework from LCTCS Instruction to Postsecondary Instruction of Other"}


def cut(slice_, doc_type="policy"):
    return states.to_text(POLICY, "pdf", doc_type, jurisdiction="louisiana", slice_=slice_, host="www.lctcs.edu")


def test_the_technical_education_item_is_cut_whole_from_its_first_line_to_the_line_before_the_next_heading():
    text = cut(ITEM_2)
    flat = " ".join(text.split())
    assert flat.startswith("2. Further, the Board has mandated common course numbering across all technical education courses")
    assert flat.endswith("between LCTCS institutions.")
    assert "General Education" not in flat                              # item 1 is the previous item
    assert "Transfer of Coursework" not in flat


def test_the_plans_prompt_removal_is_not_applied_to_a_policy():
    """A policy has no Plan Guide prompts; its slice is the printed lines as they are."""
    text = cut(ITEM_2)
    assert text.count("\n") >= 8


def test_a_marker_that_is_not_printed_is_refused_rather_than_cutting_nothing():
    with pytest.raises(ValueError, match="section_start"):
        cut({"section_start": "9. Not a printed line", "section_end_before": ITEM_2["section_end_before"]})
    with pytest.raises(ValueError, match="section_end_before"):
        cut({"section_start": ITEM_2["section_start"], "section_end_before": "Not a printed line either"})


def test_an_end_marker_printed_only_before_the_start_does_not_end_the_slice():
    with pytest.raises(ValueError, match="section_end_before"):
        cut({"section_start": ITEM_2["section_end_before"], "section_end_before": "AUTHORIZATION"})
