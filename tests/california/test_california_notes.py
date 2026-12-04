"""Seam: src.ingest.conversion_notes for California's html leaflets: the curator note says how each page was read."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "california"


def test_a_leaflet_note_says_where_the_text_starts_and_ends_and_what_was_not_read():
    raw = (FIX / "ctc-cl-888.html").read_bytes()
    text = states.to_text(raw, "html", "policy", jurisdiction="california", host="www.ctc.ca.gov")
    src = {"id": "ca-ctc-cl-888", "jurisdiction": "california", "doc_type": "policy", "citation": "x", "title": "x"}
    note = ingest.conversion_notes(src, "html", text)
    assert "page title" in note and "Last Updated" in note
    assert "joined by ' | '" in note
    assert "addresses of links" in note
