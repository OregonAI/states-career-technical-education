"""Seam: src.ingest.conversion_notes for Maryland's html sources: the curator note says how each page was read."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "maryland"


def note(doc_type, fixture):
    raw = (FIX / fixture).read_bytes()
    src = {"id": "md-x", "jurisdiction": "maryland", "doc_type": doc_type, "citation": "x", "title": "x"}
    return ingest.conversion_notes(src, "html", states.to_text(raw, "html", doc_type, jurisdiction="maryland", host="h"))


def test_a_statute_note_says_the_section_text_box_was_read_and_the_buttons_and_menus_were_not():
    n = note("statute", "ed-21-203.html")
    assert "StatuteText" in n and "Previous and Next" in n and "menus" in n


@pytest.mark.parametrize("doc_type, fixture", [("rule", "comar-13a-04-02-01.html"),
                                               ("executive_order", "comar-eo-01-01-2023-22.html")])
def test_a_regulation_note_says_the_titles_above_it_and_the_pages_own_notes_were_read(doc_type, fixture):
    n = note(doc_type, fixture)
    assert "titles the page lists above" in n and "cross references" in n and "footer" in n


def test_a_sliced_statute_note_names_the_cut_and_says_the_rest_of_the_section_is_not_here():
    sl = {"section_start": "(h) (1) With the advice of the State Superintendent",
          "section_end_before": "(i) (1) With the advice of the State Superintendent"}
    src = {"id": "md-x", "jurisdiction": "maryland", "doc_type": "statute", "citation": "x", "title": "x", "slice": sl}
    raw = (FIX / "ed-2-205.html").read_bytes()
    n = ingest.conversion_notes(src, "html", states.to_text(raw, "html", "statute", jurisdiction="maryland", slice_=sl, host="h"))
    assert "(h) (1) With the advice of the State Superintendent" in n and "rest of the section is not here" in n
