"""Seam: src.ingest.conversion_notes for Kansas's html sources and PDF slices: the curator note says how each was read."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "kansas"


def note(doc_type, fixture, fmt="html", **extra):
    raw = (FIX / fixture).read_bytes()
    src = {"id": "ks-x", "jurisdiction": "kansas", "doc_type": doc_type, "citation": "x", "title": "x", **extra}
    text = states.to_text(raw, "html", doc_type, jurisdiction="kansas", host="h")
    return ingest.conversion_notes(src, fmt, text)


@pytest.mark.parametrize("doc_type, fixture, phrase", [
    ("statute", "ksa-74-32-410.html", "print block"),
    ("rule", "kar-88-26-5.html", "article body"),
    ("procedure", "alignment-welding.html", "' | '"),
])
def test_each_html_source_has_a_note_that_says_how_it_was_read(doc_type, fixture, phrase):
    assert phrase in note(doc_type, fixture)


def test_a_statute_note_says_the_articles_sub_heading_is_not_read():
    assert "sub-heading" in note("statute", "ksa-74-32-452.html")


def test_a_plan_block_note_names_the_cut_and_the_prompts_left_out():
    n = ingest.conversion_notes({"id": "ks-p", "jurisdiction": "kansas", "doc_type": "perkins_plan", "citation": "x",
                                 "title": "C. Fiscal Responsibility",
                                 "slice": {"section_start": "C. Fiscal Responsibility\n",
                                           "section_end_before": "D. Accountability for Results\n"}}, "pdf", "text")
    assert "bold italic" in n and "C. Fiscal Responsibility" in n and "D. Accountability for Results" in n


def test_a_policy_slice_note_names_the_cut_and_says_page_furniture_stays():
    n = ingest.conversion_notes({"id": "ks-p", "jurisdiction": "kansas", "doc_type": "policy", "citation": "x", "title": "x",
                                 "slice": {"section_start": "10   DEFINITION OF CERTIFICATE\n",
                                           "section_end_before": "11   COLLABORATIVE PROGRAM/DEGREE\n"}}, "pdf", "text")
    assert "DEFINITION OF CERTIFICATE" in n and "footer" in n and "bold italic" not in n


def test_the_sdlp_forms_note_says_its_levels_cover_fy_2020_to_2023_only():
    src = {"id": "ks-perkins-plan-sdlp", "jurisdiction": "kansas", "doc_type": "perkins_plan", "citation": "x",
           "title": "B: State Determined Levels of Performance (SDLP) Form",
           "slice": {"section_start": "B:    State Determined Levels of Performance (SDLP) Form\n",
                     "section_end_before": "55\n"}}
    n = ingest.conversion_notes(src, "pdf", "text")
    assert "FY 2020 to FY 2023" in n and "annual revisions" in n and "not held" in n
    other = ingest.conversion_notes({**src, "id": "ks-perkins-plan-c", "title": "C. Fiscal Responsibility"}, "pdf", "text")
    assert "annual revisions" not in other
