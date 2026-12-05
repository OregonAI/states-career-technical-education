"""Seam: src.states.to_text, check_identity and notes for a guideline page of the Department of Education's site
(www.pa.gov/agencies/education). The fixture is the unchanged span of the bytes fetched 2026-12-04 through the corpus
Fetcher from .../career-and-technical-education/grants/supplemental-equipment-grant-guidelines: from the page's title
block to the end of its content section (the page is 225,000 bytes of menus, scripts and footer around it)."""
from pathlib import Path

import pytest

from src import ingest, states

PAGE = (Path(__file__).resolve().parent.parent / "fixtures" / "pennsylvania" / "pagov-supplemental-equipment-excerpt.html").read_bytes()
SRC = {"id": "pa-supplemental-equipment-grants", "jurisdiction": "pennsylvania", "doc_type": "procedure",
       "citation": "x", "title": "Supplemental Equipment Grants (Non-Matching) (757): 2026-2027"}
HOST = "www.pa.gov"


def page(raw):
    return states.to_text(raw, "html", "procedure", jurisdiction="pennsylvania", host=HOST)


def test_a_guideline_page_is_its_title_then_its_content_one_line_per_block():
    lines = page(PAGE).splitlines()
    assert lines[:3] == ["Supplemental Equipment Grants (Non-Matching) (757): 2026-2027", "Introduction", "Background"]
    assert lines[3].startswith("The 2026-2027 Pennsylvania budget provides school districts and career and technical centers")
    assert lines[-1].startswith("3. Equipment and tools acquired with grant funds may not be used to provide services for a fee")


def test_the_page_around_the_content_is_not_read():
    text = page(b"<html><nav>Skip to main content</nav>" + PAGE + b"<footer>Right-to-Know Law</footer></html>")
    assert "Skip to main content" not in text and "Right-to-Know" not in text
    assert text == page(PAGE)


def test_a_page_with_no_title_and_content_section_is_refused():
    with pytest.raises(ValueError, match="no title"):
        page(b"<html><body>Access denied</body></html>")


def test_the_page_is_the_cited_page_when_it_prints_the_seed_title():
    states.check_identity(SRC, page(PAGE), "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "Competitive Equipment Grants (122): 2025-2026"}, page(PAGE), "html")


def test_the_curator_note_says_how_the_page_was_read():
    note = ingest.conversion_notes(SRC, "html", page(PAGE))
    assert "title" in note and "content section" in note
