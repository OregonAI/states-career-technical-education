"""Seam: src.states (to_text, check_identity) for a section cut from Hawaii Administrative Rules chapter 8-54 (Teacher
Licensing Standards), which the Board of Education's rules page links as one 90-page PDF.

The fixture tests/fixtures/hawaii/har-8-54-pages.pdf is five pages of that PDF fetched 2026-12-04 through the corpus
Fetcher (its pages 1, 3, 23, 24 and 25: the summary of the amendment, the page that opens the rule, and the three
pages of section 8-54-9.6), joined by pdfunite with each page's bytes unchanged. `pdftotext -layout` of the five
pages equals those pages of the original character for character."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "hawaii"
RULE = (FIX / "har-8-54-pages.pdf").read_bytes()
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()

SECTION = {"section_start": "§8-54-9. 6 Limited duty special permit. (a) The\n",
           "section_end_before": "§8-54-9. 7 License and permit renewal criteria;"}


def cut(slice_=SECTION, raw=RULE):
    return states.to_text(raw, "pdf", "rule", jurisdiction="hawaii", slice_=slice_, host="media.edlio.net")


def test_the_section_runs_from_its_heading_to_the_heading_of_the_next_section():
    text = cut()
    assert text.startswith("§8-54-9. 6 Limited duty special permit. (a) The\n")
    assert "provide instruction in career and technical education" in text
    assert "Limited duty special permits for career and technical" in text
    assert "License and permit renewal criteria" not in text


def test_the_section_keeps_the_page_numbers_and_headers_the_file_prints_inside_it():
    assert "54-22" in cut().split()


def test_another_pdf_is_not_chapter_8_54():
    with pytest.raises(ValueError, match="is not Hawai.i Administrative Rules chapter 8-54"):
        cut(raw=PLAN)


def test_a_section_may_not_span_a_page_that_has_no_text_layer():
    # pages 1, 23, 2 (a blank page of the chapter) and 25 of the same PDF, each page's bytes unchanged
    spanning = (FIX / "har-8-54-blank-page-inside.pdf").read_bytes()
    with pytest.raises(ValueError, match="page\\(s\\) 3 with no text layer"):
        cut(raw=spanning)


def entry(identity="§8-54-9. 6 Limited duty special permit."):
    return {"id": "hi-har-8-54-9-6", "jurisdiction": "hawaii", "doc_type": "rule", "title": "Limited duty special permit",
            "citation": "HAR §8-54-9.6", "identity_text": identity, "slice": SECTION, "format": "pdf"}


def test_the_section_is_the_cited_one_when_it_opens_on_its_printed_heading():
    states.check_identity(entry(), cut())


def test_a_cut_that_opens_on_another_section_is_not_the_cited_one():
    with pytest.raises(ValueError, match="opens on"):
        states.check_identity(entry("§8-54-9. 5 Something else."), cut())


def test_the_notes_name_the_chapter_s_file_and_the_cut():
    note = states.hook("hawaii", "extra_notes")(entry(), "pdf", cut(), None, "")
    assert "one PDF" in note and "from the first printed '§8-54-9. 6 Limited duty special permit. (a) The'" in note
