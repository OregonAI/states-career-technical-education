"""Seam: src.states (to_text) for 603 CMR 4.00, Career Technical Education, as DESE serves it at
`/lawsregs/603cmr4.html?section=all`. The fixture is the unchanged bytes the corpus Fetcher returned on 2026-12-04."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "massachusetts"
CMR4 = (FIX / "603cmr4-all.html").read_bytes()


def cmr(raw):
    return states.to_text(raw, "html", "rule", jurisdiction="massachusetts", host="www.doe.mass.edu")


def test_a_regulation_page_opens_on_its_number_and_title_and_leaves_the_site_menus_out():
    lines = cmr(CMR4).splitlines()
    assert lines[:4] == ["603 CMR 4.00:", "Career Technical Education", "Section:", "4.01: Purpose"]
    assert "State Regulations" not in lines and "Litigation Reports" not in lines
    assert not any("State House Bookstore" in l or l.startswith("Last Updated") for l in lines)


def test_the_page_link_to_view_all_sections_is_not_part_of_the_regulation():
    assert "View All Sections" not in cmr(CMR4).splitlines()


def test_a_sub_paragraph_keeps_the_letter_the_regulation_prints_and_no_list_number_is_added():
    lines = cmr(CMR4).splitlines()
    at = next(i for i, l in enumerate(lines) if l.startswith("(6) Within three to six years"))
    assert lines[at + 1] == "(a) The alignment of the program with state initiatives including workforce needs and identified in-demand occupations;"
    assert lines[at + 3] == "(c) Labor market projections; and"


SRC = {"id": "ma-603-cmr-4", "jurisdiction": "massachusetts", "doc_type": "rule", "citation": "603 CMR 4.00",
       "title": "603 CMR 4.00: Career Technical Education", "format": "html"}
CMR44 = (FIX / "603cmr44.html").read_bytes()      # 603 CMR 44.00, Educator License Renewal: a different regulation


def test_a_page_is_the_cited_regulation_when_it_opens_on_its_number_and_title():
    states.check_identity(SRC, cmr(CMR4), "html")


def test_the_page_of_603_cmr_44_is_not_603_cmr_4():
    with pytest.raises(ValueError, match="603 CMR 4.00"):
        states.check_identity(SRC, cmr(CMR44), "html")


def test_a_page_with_another_title_under_the_same_number_is_refused():
    other = dict(SRC, title="603 CMR 4.00: Educator License Renewal")
    with pytest.raises(ValueError):
        states.check_identity(other, cmr(CMR4), "html")


def test_the_regulation_prints_no_effective_date_so_none_is_read_and_the_version_is_its_amendment_line():
    text = cmr(CMR4)
    assert states.effective_date(text, "rule", "massachusetts") is None
    assert states.source_version(text, "rule", "massachusetts", "html") == \
        "Most Recently amended by the Board of Elementary and Secondary Education: May 20, 2025"


def test_a_plain_list_nested_inside_another_element_gets_no_marker_either():
    lines = cmr(CMR4).splitlines()
    assert "  (i) Makes learning objectives clear to students." in lines         # a list-none list inside a list item
    assert "Application available no later than: November 1" in lines           # a list-unstyled list inside a paragraph


@pytest.mark.xfail(strict=True, reason="src/html_reader.py writes 'n. ' for every <ol> and ignores its type attribute, so "
                   "the page's lettered lists (a., b.) are numbered 1., 2.; ma-603-cmr-4 is a stub until the shared reader "
                   "keeps the printed marker. When this test passes, lift the stub.")
def test_a_lettered_ordered_list_keeps_the_letters_the_page_prints():
    line = next(l for l in cmr(CMR4).splitlines() if "Seeks resources from business" in l)
    assert line.strip().startswith("a. ")
