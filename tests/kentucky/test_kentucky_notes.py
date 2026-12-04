"""Seam: src.ingest.conversion_notes (the curator-notes paragraph of a document) for Kentucky's sources, which say how
each source was read."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "kentucky"


def test_a_rule_pages_notes_say_what_was_read_and_what_was_not():
    text = states.to_text((FIX / "kar-705-4-081.html").read_bytes(), "html", "rule", jurisdiction="kentucky",
                          host="apps.legislature.ky.gov")
    src = {"id": "ky-x", "jurisdiction": "kentucky", "doc_type": "rule", "format": "html"}
    notes = ingest.conversion_notes(src, "html", text)
    assert "Legislative Research Commission" in notes
    assert "one line per section" in notes
    assert "hidden copy" in notes and "menus" in notes
    assert "technical amendment" in notes and "filed with the Commission" in notes
    assert "table row is a line" in notes


def test_a_plan_blocks_notes_name_its_cut_and_the_prompt_rule():
    sl = {"section_start": "B.   Program Administration and Implementation", "section_end_before": "C.   Fiscal Responsibility"}
    src = {"id": "ky-x", "jurisdiction": "kentucky", "doc_type": "perkins_plan", "format": "pdf", "title": "t", "slice": sl}
    notes = ingest.conversion_notes(src, "pdf", "text")
    assert "from the first printed 'B. Program Administration and Implementation' to the line before the first printed " \
           "'C. Fiscal Responsibility'" in notes
    assert "sets in bold" in notes and "docs/spec.md, Perkins plans 2" in notes
    assert "headings" in notes


def test_a_whole_pdf_has_only_the_shared_note():
    src = {"id": "ky-x", "jurisdiction": "kentucky", "doc_type": "statute", "format": "pdf"}
    notes = ingest.conversion_notes(src, "pdf", "text")
    assert notes.startswith("Text extracted with pdftotext -layout")
    assert "bold" not in notes
