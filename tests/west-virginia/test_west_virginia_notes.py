"""Seam: src.ingest.conversion_notes for West Virginia's Workforce Pell page: the curator note says how the page was
read and what it leaves out, so a reader knows the links and the form are not in the text."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "west-virginia"
SRC = {"id": "wv-ctcs-workforce-pell", "jurisdiction": "west-virginia", "doc_type": "procedure",
       "citation": "x", "title": "Workforce Pell"}


def note():
    raw = (FIX / "workforce-pell-main.html").read_bytes()
    text = states.to_text(raw, "html", "procedure", jurisdiction="west-virginia", host="wvctcs.edu")
    return ingest.conversion_notes(SRC, "html", text)


def test_the_note_says_the_main_content_was_read_and_the_inquiry_form_was_not():
    n = note()
    assert "main content" in n and "inquiry form" in n


def test_the_note_says_link_targets_and_pictures_are_not_in_the_text():
    n = note()
    assert "link targets" in n.lower() and "pictures" in n
