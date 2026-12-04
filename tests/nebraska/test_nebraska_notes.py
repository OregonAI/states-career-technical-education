"""Seam: src.ingest.conversion_notes for a Nebraska statute page: the curator note says how the page was read."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "nebraska"


def test_a_statute_page_says_how_it_was_read():
    src = {"id": "ne-rs-79-777", "jurisdiction": "nebraska", "doc_type": "statute", "format": "html"}
    text = states.to_text((FIX / "rs-79-777.html").read_bytes(), "html", "statute", jurisdiction="nebraska")
    n = ingest.conversion_notes(src, "html", text)
    assert "nebraskalegislature.gov" in n and "Source" in n and "navigation" in n
    assert "effective date" in n
