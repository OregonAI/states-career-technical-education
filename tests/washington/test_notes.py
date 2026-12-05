"""Seam: src.ingest.conversion_notes, the curator-notes paragraph each kind of page gets (the state's `notes` hook)."""
from src import ingest
from tests.washington.test_agency_pages import DOL, OSPI, S40, SBCTC, text
from tests.washington.test_legislature_pages import RCW, WAC_SKILL


def notes(src, raw, doc_type, host, slice_=None):
    t = text(raw, doc_type, slice_, host) if host != "app.leg.wa.gov" else \
        __import__("tests.washington.test_legislature_pages", fromlist=["text"]).text(raw, doc_type, slice_)
    return ingest.conversion_notes({**src, "doc_type": doc_type, "jurisdiction": "washington", "slice": slice_}, "html", t)


def test_a_whole_legislature_chapter_says_it_is_the_whole_chapter_and_what_was_left_out():
    n = notes({"id": "x", "citation": "RCW chapter 28A.700"}, RCW, "statute", "app.leg.wa.gov")
    assert "whole chapter" in n and "contents list" in n and "navigation" in n
    assert "formerly codified" in n          # the repealed-section table of a rule chapter is not read, and the note says so


def test_a_legislature_slice_names_its_first_section_and_its_end():
    n = notes({"id": "x", "citation": "RCW 28A.700.010"}, RCW, "statute", "app.leg.wa.gov",
              {"section_start": "28A.700.010", "section_end_before": "28A.700.160"})
    assert "RCW 28A.700.010" in n and "28A.700.160" in n


def test_a_slice_to_the_end_of_the_chapter_says_so():
    n = notes({"id": "x", "citation": "RCW 28A.700.160 to 28A.700.900"}, RCW, "statute", "app.leg.wa.gov",
              {"section_start": "28A.700.160", "section_end_before": "Legislative questions or comments"})
    assert "last section of the chapter" in n


def test_a_rule_notes_the_rule_page_and_its_effective_date_reading():
    n = notes({"id": "x", "citation": "WAC chapter 392-600"}, WAC_SKILL, "rule", "app.leg.wa.gov")
    assert "WAC" in n and "Last update" in n


def test_a_policy_slice_says_where_the_text_was_cut():
    n = notes({"id": "x", "citation": "SBCTC Policy Manual 4.40 to 4.40.30"}, SBCTC, "policy", "www.sbctc.edu", S40)
    assert "4.40 Professional-Technical Programs" in n and "4.50 Basic Education for Adults" in n
    assert "policy history" in n
    assert "neighbouring polic" in n            # the table is the page's table for the whole section


def test_a_plan_block_says_what_was_taken_and_what_was_left_out():
    n = notes({"id": "x", "citation": "Washington WIOA Combined State Plan, x"}, DOL, "perkins_plan", "wioaplans.dol.gov")
    assert "plan-answer__value" in n and "prompt" in n


def test_an_ospi_page_says_links_lose_their_address():
    n = notes({"id": "x", "citation": "x"}, OSPI, "procedure", "ospi.k12.wa.us")
    assert "address" in n


def test_a_plan_block_no_longer_says_the_lists_numbers_and_bullets_are_left_out():
    """The shared reader writes the marker a browser draws for a list item, so the note that said the opposite is untrue."""
    n = notes({"id": "x", "citation": "Washington WIOA Combined State Plan, x"}, DOL, "perkins_plan", "wioaplans.dol.gov")
    assert "are not written" not in n
    assert "list item opens with" in n


def test_a_policy_slice_and_an_ospi_page_say_a_list_item_opens_with_its_marker_and_an_image_is_written_as_its_alt_text():
    p = notes({"id": "x", "citation": "SBCTC Policy Manual 4.40 to 4.40.30"}, SBCTC, "policy", "www.sbctc.edu", S40)
    o = notes({"id": "x", "citation": "x"}, OSPI, "procedure", "ospi.k12.wa.us")
    assert "list item opens with" in p
    assert "list item opens with" in o and "[Image: alternative text]" in o


def test_the_ospi_note_says_what_the_reader_does_with_an_image_that_has_no_alt_text_or_an_empty_one():
    o = notes({"id": "x", "citation": "x"}, OSPI, "procedure", "ospi.k12.wa.us")
    assert 'an image with `alt=""` is left out' in o and "an image with no `alt` attribute is written as [Image]" in o
