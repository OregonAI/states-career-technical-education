"""Seam: src.ingest.conversion_notes for an Arizona statute page: the curator note says how the page was read, and
a slice says which paragraphs it is."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "arizona"
SLICE = {"section_start": "24. For purposes of federal law", "section_end_before": "25. Develop and maintain"}


def notes(name, slice_=None):
    src = {"id": "az-x", "jurisdiction": "arizona", "doc_type": "statute", "format": "html", "slice": slice_}
    text = states.to_text((FIX / name).read_bytes(), "html", "statute", jurisdiction="arizona", slice_=slice_)
    return ingest.conversion_notes(src, "html", text)


def test_a_whole_section_says_how_the_page_was_read():
    n = notes("ars-15-781.html")
    assert "azleg.gov" in n and "one line per paragraph" in n and "white space" in n
    assert "slice" not in n.lower()


def test_a_slice_names_the_paragraphs_it_is():
    n = notes("ars-15-203-excerpt.html", SLICE)
    assert "paragraph 24" in n or "'24. For purposes of federal law'" in n
    assert "lead-in" in n
