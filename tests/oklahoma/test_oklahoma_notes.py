"""Seam: the curator-notes text the ingester writes into a document's conversion_notes for Oklahoma's sources."""
from src import ingest

DOL = {"id": "ok-perkins-plan-d", "jurisdiction": "oklahoma", "doc_type": "perkins_plan", "format": "html",
       "url": "https://wioaplans.dol.gov/node/689106"}


def test_a_portal_block_says_what_was_read_and_what_was_left_out():
    notes = ingest.conversion_notes(DOL, "html", "Plan: x\n")
    assert "portal node" in notes and "federal Plan Guide's prompt" in notes and "left out" in notes
    assert "[Image: alternative text]" in notes


HEADED = "Plan: x\n1. State’s Vision for Education and Workforce Development\nwords\n"


def test_the_notes_say_oklahomas_pasted_item_headings_were_kept_where_the_block_has_them():
    notes = ingest.conversion_notes(DOL, "html", HEADED)
    assert "item headings" in notes and "kept" in notes


def test_a_block_without_those_headings_does_not_claim_to_keep_them():
    assert "item headings" not in ingest.conversion_notes(DOL, "html", "Plan: x\nwords\n")


def test_the_notes_quote_the_heading_as_printed_not_as_an_escape():
    assert "State’s Vision" in ingest.conversion_notes(DOL, "html", HEADED)


def test_the_image_convention_is_stated_once():
    notes = ingest.conversion_notes(DOL, "html", "Plan: x\n[Image: A chart]\n")
    assert notes.count("[Image: alternative text]") == 1


def test_a_table_cell_holding_a_list_is_said_to_print_as_one_line():
    notes = ingest.conversion_notes(DOL, "html", "Plan: x\nRole | - First duty - Second duty\n")
    assert "list inside a table cell" in notes and "one line" in notes
    assert "list inside a table cell" not in ingest.conversion_notes(DOL, "html", "Plan: x\nwords\n")


def test_a_block_with_images_says_how_many_and_that_what_they_print_is_not_in_the_text():
    text = "Plan: x\n[Image: A chart]\nwords\n[Image: A diagram]\n"
    notes = ingest.conversion_notes(DOL, "html", text)
    assert "2 images" in notes and "not in this text" in notes


def test_a_block_with_one_image_says_so_in_the_singular():
    assert "1 image " in ingest.conversion_notes(DOL, "html", "Plan: x\n[Image: A chart]\n")


def test_a_block_without_images_adds_no_sentence_about_them():
    assert "image" not in ingest.conversion_notes(DOL, "html", "Plan: x\n").split("Images are written")[-1]
