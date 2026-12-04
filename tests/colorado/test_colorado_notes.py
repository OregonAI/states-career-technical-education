"""Seam: src.ingest.conversion_notes for Colorado's html sources: the curator note says how each page was read."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "colorado"


def note(doc_type, fixture, host):
    raw = (FIX / fixture).read_bytes()
    src = {"id": "co-x", "jurisdiction": "colorado", "doc_type": doc_type, "citation": "x", "title": "x",
           "url": f"https://{host}/x"}
    return ingest.conversion_notes(src, "html", states.to_text(raw, "html", doc_type, jurisdiction="colorado", host=host))


@pytest.mark.parametrize("doc_type, fixture, host, phrase", [
    ("policy", "bp-9-73-main.html", "cccs.edu", "<main> element"),
    ("procedure", "sp-9-30c-main.html", "cccs.edu", "bullet"),
    ("procedure", "dcts-excerpt.html", "cteincolorado.org", "joined by ' | '"),
])
def test_each_html_source_has_a_note_that_says_how_it_was_read(doc_type, fixture, host, phrase):
    assert phrase in note(doc_type, fixture, host)
