"""Seam: the curator-notes text the ingester writes into a document's conversion_notes for Alabama's sources."""
from src import ingest

DOL = {"id": "al-perkins-plan-d", "jurisdiction": "alabama", "doc_type": "perkins_plan", "format": "html",
       "url": "https://wioaplans.dol.gov/node/688911"}
SLICED = {"id": "al-accs-procedure-712-01-technical-awards", "jurisdiction": "alabama", "doc_type": "procedure",
          "format": "pdf", "url": "https://www.accs.edu/wp-content/uploads/x.pdf",
          "slice": {"section_start": "Associate in Applied Science (AAS) Degree:",
                    "section_end_before": "General Education Short-Term Certificate:"}}
HANDBOOK = {"id": "al-perkins-operational-handbook", "jurisdiction": "alabama", "doc_type": "procedure",
            "format": "pdf", "url": "https://www.alabamaachieves.org/x.pdf", "no_text_pages": [34]}


def test_a_portal_block_says_what_was_read_and_what_was_left_out():
    notes = ingest.conversion_notes(DOL, "html", "Plan: x\n")
    assert "portal node" in notes and "federal Plan Guide's prompt" in notes and "left out" in notes
    assert "one-letter" in notes


def test_a_sliced_procedure_names_the_lines_it_starts_and_stops_at():
    notes = ingest.conversion_notes(SLICED, "pdf", "June 10, 2024\nCHANCELLOR’S PROCEDURE FOR POLICY\n")
    assert "pdftotext -layout" in notes
    assert "'Associate in Applied Science (AAS) Degree:'" in notes and "'General Education Short-Term Certificate:'" in notes
    assert "title lines" in notes


def test_the_handbook_says_its_one_figure_page_has_a_caption_that_is_not_transcribed():
    notes = ingest.conversion_notes(HANDBOOK, "pdf", "text\n")
    assert "Pages 34 of the PDF have no text layer" in notes
    assert "caption" in notes
