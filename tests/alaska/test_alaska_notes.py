"""Seam: src.ingest.conversion_notes for Alaska's html sources: the curator note says how each page was read."""
from pathlib import Path

import pytest

from src import ingest

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "alaska"


def note(doc_type, fixture, **extra):
    from src import states
    raw = (FIX / fixture).read_bytes()
    src = {"id": "ak-x", "jurisdiction": "alaska", "doc_type": doc_type, "citation": "x", "title": "x", **extra}
    return ingest.conversion_notes(src, "html", states.to_text(raw, "html", doc_type, jurisdiction="alaska", host="h"))


@pytest.mark.parametrize("doc_type, fixture, phrase", [
    ("statute", "as-14-35.html", "print page"),
    ("rule", "aac-4-12-385.html", "print page"),
    ("executive_order", "ao-96-excerpt.html", "title and content block"),
    ("procedure", "tsa-list-excerpt.html", "joined by ' | '"),
])
def test_each_html_source_has_a_note_that_says_how_it_was_read(doc_type, fixture, phrase):
    assert phrase in note(doc_type, fixture)


def test_a_statute_note_says_the_windows_1252_quotes_and_the_dropped_article_heading():
    n = note("statute", "as-44-27-020.html")
    assert "Windows-1252" in n and "next article" in n


def test_a_plan_block_note_names_the_cut_and_the_prompts_left_out():
    from src.states import alaska
    n = ingest.conversion_notes({"id": "ak-p", "jurisdiction": "alaska", "doc_type": "perkins_plan", "citation": "x",
                                 "title": "B. Program Administration and Implementation", "no_text_pages": [57, 58],
                                 "slice": {"section_start": "B. Program Administration and Implementation\n",
                                           "section_end_before": "C. Fiscal Responsibility\n"}}, "pdf", "text")
    assert "Pages 57, 58" in n and "prompt wording" in n
