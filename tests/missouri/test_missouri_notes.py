"""Seam: src.ingest.conversion_notes, the curator note a Missouri HTML statute carries: how its page was read."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "missouri"
SRC = {"id": "mo-rsmo-178-420", "jurisdiction": "missouri", "doc_type": "statute", "format": "html",
       "citation": "RSMo 178.420", "title": "Definitions"}


def test_a_statute_note_says_which_part_of_the_page_is_the_text_and_what_was_dropped():
    text = states.to_text((FIX / "rsmo-178-420.html").read_bytes(), "html", "statute", jurisdiction="missouri",
                          host="revisor.mo.gov")
    notes = ingest.conversion_notes(SRC, "html", text)
    assert "section text block" in notes and "history footnote" in notes
    assert "soft hyphens" in notes
    assert "menus" in notes and "version table" in notes


def test_a_statute_note_says_the_separator_line_stays_as_hyphens_after_the_soft_hyphens_are_dropped():
    text = states.to_text((FIX / "rsmo-178-420.html").read_bytes(), "html", "statute", jurisdiction="missouri",
                          host="revisor.mo.gov")
    notes = ingest.conversion_notes(SRC, "html", text)
    assert "eight hyphens" in notes and "--------" in notes


def test_the_perkins_iv_plan_note_names_its_image_only_pages_and_its_period():
    src = {"id": "mo-state-plan-career-education", "jurisdiction": "missouri", "doc_type": "procedure",
           "format": "pdf", "citation": "x", "title": "x"}
    notes = ingest.conversion_notes(src, "pdf", "Eligible Agency Submitting Plan on Behalf of State\n")
    for page in ("75", "134", "136", "138", "139", "141", "143", "145"):
        assert page in notes
    assert "FY 2007" in notes and "FY 2013" in notes
    assert "images" in notes


def test_another_procedure_note_has_no_image_page_sentence():
    src = {"id": "mo-ccqi-secondary", "jurisdiction": "missouri", "doc_type": "procedure", "format": "pdf",
           "citation": "x", "title": "x"}
    assert "images" not in ingest.conversion_notes(src, "pdf", "text\n")
