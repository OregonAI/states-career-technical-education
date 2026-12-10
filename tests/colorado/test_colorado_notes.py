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


def test_the_note_says_a_line_a_br_continues_inside_a_list_item_is_written_at_the_items_indent_only_where_there_is_one():
    with_one = note("procedure", "sp-9-30c-main.html", "cccs.edu")
    without = note("policy", "bp-9-73-main.html", "cccs.edu")
    assert "continues inside a list item is written at that item's indent" in with_one
    assert "continues inside" not in without
