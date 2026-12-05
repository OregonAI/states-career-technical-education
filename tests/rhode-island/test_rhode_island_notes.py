"""Seam: src.ingest.conversion_notes, the curator-notes paragraph, for Rhode Island's html sources: a General Laws chapter
or section page, and a block on the DOL portal. The paragraph says how the page was read, so an analyst can tell what
was left out (the page banner, indentation, the federal prompt)."""
import pytest

from src import ingest

LAWS = {"id": "ri-rigl-16-53", "jurisdiction": "rhode-island", "doc_type": "statute", "format": "html",
        "url": "https://webserver.rilegislature.gov/Statutes/TITLE16/16-53/INDEX.htm"}
PORTAL = {"id": "ri-perkins-plan-d", "jurisdiction": "rhode-island", "doc_type": "perkins_plan", "format": "html",
          "url": "https://wioaplans.dol.gov/node/544736"}


def test_a_laws_chapter_note_names_what_the_text_is_and_what_is_left_out():
    note = ingest.conversion_notes(LAWS, "html", "x")
    assert "index page" in note and "each section page" in note
    assert "Title and Chapter headings" in note and "indentation" in note


def test_a_laws_section_slice_note_says_which_lines_were_cut():
    src = {**LAWS, "url": "https://webserver.rilegislature.gov/Statutes/TITLE16/16-7.2/16-7.2-6.htm",
           "slice": {"section_start": "(b) Career", "section_end_before": "(c) Programs"}}
    note = ingest.conversion_notes(src, "html", "x")
    assert "one section page" in note
    assert "opening line" in note and "Subsection (j)" in note
    assert "'(b) Career'" in note and "'(c) Programs'" in note
    assert "History of Section note is kept" not in note and "History of Section note are not in the slice" in note


def test_a_portal_note_says_the_federal_prompt_is_left_out():
    note = ingest.conversion_notes(PORTAL, "html", "x")
    assert "Plan Guide's prompt" in note and "bold italics" in note
    assert "The following are the list of credentials" in note


def test_a_source_the_module_has_no_reading_for_is_an_error():
    with pytest.raises(ValueError, match="no conversion notes"):
        ingest.conversion_notes({**LAWS, "url": "https://example.org/x"}, "html", "x")
