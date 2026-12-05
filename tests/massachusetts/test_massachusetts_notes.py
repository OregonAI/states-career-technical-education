"""Seam: src.ingest.conversion_notes, which asks the state's `notes` hook how its html pages were read."""
from src import ingest
from src.states import massachusetts as ma


def notes(doc_type, text="x\n", url="https://www.doe.mass.edu/x.html"):
    src = {"id": "ma-x", "jurisdiction": "massachusetts", "doc_type": doc_type, "url": url}
    return ingest.conversion_notes(src, "html", text)


def test_every_html_type_the_state_reads_says_what_was_left_out_of_the_page():
    for doc_type in ("rule", "policy", "procedure", "statute"):
        assert "not read" in notes(doc_type) or "left out" in notes(doc_type), doc_type


def test_a_chapter_says_it_is_the_index_page_and_each_section_page_and_a_section_does_not():
    chapter = notes("statute", url="https://malegislature.gov/Laws/GeneralLaws/PartI/TitleXII/Chapter74")
    section = notes("statute", url="https://malegislature.gov/Laws/GeneralLaws/PartI/TitleXII/Chapter69/Section1f")
    assert "index page" in chapter and "index page" not in section


def test_a_dese_page_says_abbreviation_expansions_hidden_from_view_are_not_read():
    assert "hidden" in notes("policy") and "links" in notes("policy").lower()


def test_a_dese_page_note_says_an_ordered_item_keeps_the_marker_the_page_prints():
    # The shared reader writes the marker a list declares (1., a., A., i., I.) since #97; the note used to say every
    # ordered list was numbered 1., 2. whatever the page printed.
    n = notes("rule")
    assert "1., a., A., i. or I." in n and "whatever marker" not in n and "ignores a list's type" not in n
