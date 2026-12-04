"""Seam: src.ingest.conversion_notes for Florida's statute pages (what the committed text is and is not)."""
from pathlib import Path

from src import ingest

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "florida"
DIPLOMA = (FIX / "fs-1003-4282.html").read_bytes()


def test_a_whole_section_note_says_how_the_page_was_read_and_that_the_page_header_is_not_the_text():
    from src import states
    text = states.to_text((FIX / "fs-1012-43.html").read_bytes(), "html", "statute", jurisdiction="florida", host="")
    notes = ingest.conversion_notes({"id": "fl-x", "jurisdiction": "florida", "doc_type": "statute"}, "html", text)
    assert "one line per" in notes and "history note" in notes
    assert "menus" in notes


def test_a_cut_names_the_lines_it_opens_on_and_stops_before():
    from src import states
    sl = {"section_start": "(9) CAREER AND TECHNICAL EDUCATION GRADUATION PATHWAY OPTION.", "section_end_before": "(10)"}
    src = {"id": "fl-x", "jurisdiction": "florida", "doc_type": "statute", "slice": sl}
    text = states.to_text(DIPLOMA, "html", "statute", jurisdiction="florida", slice_=sl, host="")
    notes = ingest.conversion_notes(src, "html", text)
    assert "(9) CAREER AND TECHNICAL EDUCATION GRADUATION PATHWAY OPTION." in notes
    assert "before the first line that begins '(10)'" in notes


def test_a_plan_block_note_names_the_portal_the_left_out_prompts_and_images():
    src = {"id": "fl-x", "jurisdiction": "florida", "doc_type": "perkins_plan", "title": "c. Fiscal Responsibility",
           "url": "https://wioaplans.dol.gov/node/688676"}
    notes = ingest.conversion_notes(src, "html", "text")
    assert "portal node" in notes and "bold" in notes and "prompts" in notes
    assert "[Image: alternative text]" in notes
