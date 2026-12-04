"""Seam: src.ingest.conversion_notes for a Michigan page: the curator note says how the page was read."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "michigan"


def notes(name, doc_type):
    src = {"id": "mi-x", "jurisdiction": "michigan", "doc_type": doc_type, "format": "html", "slice": None}
    text = states.to_text((FIX / name).read_bytes(), "html", doc_type, jurisdiction="michigan")
    return ingest.conversion_notes(src, "html", text)


def test_a_statute_page_says_which_part_of_the_page_was_read_and_how():
    n = notes("mcl-388-805.html", "statute")
    assert "legislature.mi.gov" in n and "one line per paragraph" in n
    assert "menus" in n and "not read" in n


def test_an_order_page_says_how_it_was_read_and_what_was_dropped():
    n = notes("eo-2000-07.html", "executive_order")
    assert "Executive Orders archive" in n and "one line per paragraph" in n
    assert "Windows-1252" in n and "release-date" in n and "copyright" in n
