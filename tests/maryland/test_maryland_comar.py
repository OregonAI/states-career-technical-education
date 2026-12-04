"""Seam: src.states.to_text, check_identity and effective_date for the Library of Maryland Regulations (regs.maryland.gov).
The fixtures are real bytes the Fetcher returned on 2026-12-04: COMAR 13A.04.02.01 (https://regs.maryland.gov/us/md/exec/comar/13A.04.02.01),
Executive Order 01.01.2023.22 (.../comar/01.01.2023.22) and the table of contents of chapter 13A.04.02 (.../comar/13A.04.02),
which is a chapter page and holds no regulation text."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "maryland"
REG = (FIX / "comar-13a-04-02-01.html").read_bytes()
EO = (FIX / "comar-eo-01-01-2023-22.html").read_bytes()
CHAPTER = (FIX / "comar-13a-04-02-chapter.html").read_bytes()

SRC_REG = {"id": "md-comar-13a-04-02-01", "jurisdiction": "maryland", "doc_type": "rule",
           "citation": "COMAR 13A.04.02.01", "title": ".01 Scope."}
SRC_EO = {"id": "md-comar-01-01-2023-22", "jurisdiction": "maryland", "doc_type": "executive_order",
          "citation": "COMAR 01.01.2023.22", "title": "Governor's Workforce Development Board",
          "identity_text": "Executive Order 01.01.2023.22"}


def reg(raw, doc_type="rule"):
    return states.to_text(raw, "html", doc_type, jurisdiction="maryland", host="regs.maryland.gov")


def test_a_regulation_is_the_titles_it_sits_under_its_heading_and_its_paragraphs_one_per_line():
    lines = reg(REG).splitlines()
    assert lines[:5] == ["Code of Maryland Regulations", "Title 13A STATE BOARD OF EDUCATION",
                         "Subtitle 04 SPECIFIC SUBJECTS", "Chapter 02 Secondary School Career and Technical Education",
                         ".01 Scope."]
    assert lines[5].startswith("A. Each local school system shall assure that students have equal access to career and technical education programs")
    assert lines[6].startswith("B. Each local school system shall make career awareness")


def test_the_pages_own_cross_reference_notes_stay_after_the_text():
    lines = reg(REG).splitlines()
    assert lines[-3:] == ["Cross References", "13A.04.02.05A", "13A.04.02.05D"]


def test_the_menus_the_previous_and_next_links_and_the_footer_are_not_the_regulation():
    text = reg(REG)
    for chrome in ("Toggle mobile menu", "Previous", "Skip to main content", "Please do not scrape", "Powered by"):
        assert chrome not in text


def test_an_executive_order_prints_its_two_line_title_its_text_and_its_administrative_history():
    lines = reg(EO, "executive_order").splitlines()
    assert lines[4:7] == ["Executive Order 01.01.2023.22", "Governor's Workforce Development Board",
                          "(Rescinds Executive Order 01.01.2015.19)"]
    assert lines[-2:] == ["Administrative History", "Effective Date: December 21, 2023."]


def test_a_chapter_page_holds_no_regulation_and_is_refused():
    with pytest.raises(ValueError, match="no regulation text"):
        reg(CHAPTER)


def test_a_page_that_is_not_a_regulation_page_is_refused():
    with pytest.raises(ValueError, match="no regulation text"):
        reg(b"<html><body><h1>Request Rejected</h1></body></html>")


def test_the_page_is_the_cited_regulation_or_order():
    states.check_identity(SRC_REG, reg(REG), "the page")
    states.check_identity(SRC_EO, reg(EO, "executive_order"), "the page")


@pytest.mark.parametrize("change", [{"citation": "COMAR 13A.04.02.02"},       # another regulation of the chapter
                                    {"citation": "COMAR 13A.04.03.01"},       # another chapter
                                    {"citation": "COMAR 13A.05.02.01"},       # another subtitle
                                    {"citation": "COMAR 13B.04.02.01"},       # another title
                                    {"citation": "13A.04.02.01"}])            # not a COMAR citation
def test_another_regulation_is_refused(change):
    with pytest.raises(ValueError, match="is not the cited"):
        states.check_identity({**SRC_REG, **change}, reg(REG), "the page")


def test_another_executive_order_is_refused():
    with pytest.raises(ValueError, match="is not the cited"):
        states.check_identity({**SRC_EO, "citation": "COMAR 01.01.2023.23", "identity_text": "Executive Order 01.01.2023.23"},
                              reg(EO, "executive_order"), "the page")


def test_an_order_prints_its_effective_date_in_its_administrative_history_and_a_regulation_page_prints_none():
    assert states.effective_date(reg(EO, "executive_order"), "executive_order", "maryland") == "2023-12-21"
    assert states.effective_date(reg(REG), "rule", "maryland") is None


def test_an_order_page_is_refused_when_its_own_order_line_is_not_the_cited_order_even_if_the_identity_text_is_in_the_page():
    # the shared check passes (the identity text is on the page); only the Maryland order check can refuse this
    with pytest.raises(ValueError, match="is not the cited executive order"):
        states.check_identity({**SRC_EO, "citation": "COMAR 01.01.2023.23"}, reg(EO, "executive_order"), "the page")


def test_an_article_with_no_paragraph_is_no_regulation_even_when_it_is_not_a_table_of_contents():
    page = b'<html><body><article class="content"><h1>.01 Scope.</h1><div>Some words.</div></article></body></html>'
    with pytest.raises(ValueError, match="no regulation text"):
        reg(page)
