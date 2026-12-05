"""Seam: src.states (to_text, check_identity) for the General Assembly's Code of Laws pages
(scstatehouse.gov/code/t59cNNN.php). Fixtures in tests/fixtures/south-carolina/ are bytes fetched 2026-12-04
through the corpus Fetcher: Title 59 chapter 59 whole, and cuts of chapters 5 and 20 (the page head, the
sections around the one a seed entry slices, and the page's closing markup)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "south-carolina"
CHAPTER = (FIX / "t59c059-chapter.html").read_bytes()
CH5 = (FIX / "t59c005-excerpt.html").read_bytes()
CH20 = (FIX / "t59c020-excerpt.html").read_bytes()


def statute(raw, slice_=None):
    return states.to_text(raw, "html", "statute", jurisdiction="south-carolina", slice_=slice_,
                          host="www.scstatehouse.gov")


def test_a_chapter_page_is_the_chapter_heading_then_each_section_heading_and_paragraph_on_its_own_line():
    lines = statute(CHAPTER).splitlines()
    assert lines[:3] == ["Title 59 - EDUCATION", "CHAPTER 59", "South Carolina Education and Economic Development Act"]
    assert lines[3] == 'SECTION 59-59-10. Citation of chapter.'
    assert lines[4] == 'This chapter may be cited as the "South Carolina Education and Economic Development Act".'
    assert lines[5] == "HISTORY: 2005 Act No. 88, SECTION 1, eff May 27, 2005."
    assert lines[-2] == "Code Commissioner's Note"
    assert lines[-1].startswith("At the direction of the Code Commissioner,")


def test_the_pages_menus_footer_and_scripts_are_not_the_chapter():
    text = statute(CHAPTER)
    for furniture in ("Staff Portal", "Legislative Services Agency", "Disclaimer", "Photo Credits", "beacon"):
        assert furniture not in text


def test_a_page_with_no_section_is_refused():
    with pytest.raises(ValueError, match="no section"):
        statute(b"<html><body><div id=\"contentsection\">Request Rejected</div></body></html>")


SECTION_61 = {"section_start": "SECTION 59-5-61.", "section_end_before": "SECTION 59-5-63."}


def test_a_section_slice_runs_from_its_heading_to_the_line_before_the_next_sections():
    lines = statute(CH5, SECTION_61).splitlines()
    assert lines[0] == "SECTION 59-5-61. Secondary occupational career and technology education courses for school district."
    assert lines[1].startswith("The State Board of Education, through local school districts and area career and technology")
    assert lines[2].startswith("HISTORY: 1986 Act No. 394, SECTION 2; 2005 Act No. 49, SECTION 4")
    assert lines[-1] == 'The 2005 amendment substituted "career and technology" for "vocational" in three places.'
    assert not any(l.startswith("SECTION 59-5-6") and "59-5-61" not in l for l in lines)


def test_a_slice_whose_start_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="section_start 'SECTION 59-5-99.' is not printed"):
        statute(CH5, {"section_start": "SECTION 59-5-99.", "section_end_before": "SECTION 59-5-63."})


def test_a_slice_whose_end_is_not_printed_after_its_start_is_refused():
    with pytest.raises(ValueError, match="section_end_before 'SECTION 59-5-50.' is not printed after"):
        statute(CH5, {"section_start": "SECTION 59-5-61.", "section_end_before": "SECTION 59-5-50."})


def test_a_table_inside_a_section_is_one_line_per_row_with_its_cells_joined():
    lines = statute(CH20, {"section_start": "SECTION 59-20-40.", "section_end_before": "SECTION 59-20-41."}).splitlines()
    assert lines[0] == "SECTION 59-20-40. Determination of annual allocations."
    assert " | (11) | Career and technology | 1.29" in lines


CHAPTER_SRC = {"id": "sc-code-59-59", "jurisdiction": "south-carolina", "doc_type": "statute",
               "citation": "S.C. Code Ann. Title 59, Chapter 59",
               "title": "South Carolina Education and Economic Development Act (S.C. Code Ann. Title 59, Chapter 59)"}
SECTION_SRC = {"id": "sc-code-59-5-61", "jurisdiction": "south-carolina", "doc_type": "statute",
               "citation": "S.C. Code Ann. § 59-5-61", "title": "Secondary occupational career and technology education courses",
               "identity_text": "Secondary occupational career and technology education courses for school district"}


def test_a_chapter_is_the_cited_chapter_when_it_prints_that_chapter_and_every_section_is_in_it():
    states.check_identity(CHAPTER_SRC | {"identity_text": "South Carolina Education and Economic Development Act"},
                          statute(CHAPTER), "html")


def test_a_page_of_another_chapter_is_not_the_cited_chapter():
    with pytest.raises(ValueError, match="is not S.C. Code Ann. Title 59, Chapter 59"):
        states.check_identity(CHAPTER_SRC, statute(CH20), "html")


def test_a_chapter_page_that_prints_a_section_of_another_chapter_is_refused():
    page = statute(CHAPTER) + "SECTION 59-53-10. A section of another chapter.\n"
    with pytest.raises(ValueError, match="is not S.C. Code Ann. Title 59, Chapter 59"):
        states.check_identity(CHAPTER_SRC, page, "html")


def test_a_section_slice_is_the_cited_section_when_its_one_heading_is_that_number():
    states.check_identity(SECTION_SRC, statute(CH5, SECTION_61), "html")


def test_a_slice_of_another_section_is_not_the_cited_section():
    other = statute(CH5, {"section_start": "SECTION 59-5-60.", "section_end_before": "SECTION 59-5-61."})
    with pytest.raises(ValueError, match="is not S.C. Code Ann. § 59-5-61"):
        states.check_identity(SECTION_SRC | {"identity_text": "Secondary occupational"}, other, "html")


def test_a_citation_the_hook_does_not_know_is_not_waved_through():
    with pytest.raises(ValueError, match="cannot check"):
        states.check_identity(SECTION_SRC | {"citation": "SC Law 59-5-61"}, statute(CH5, SECTION_61), "html")
