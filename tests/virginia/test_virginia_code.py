"""Seam: src.states.to_text and check_identity for a section of the Code of Virginia as the Virginia Law portal
(law.lis.virginia.gov) prints it. The fixtures are real bytes fetched 2026-12-04: the span from the page title to the
end of the article on http://law.lis.virginia.gov/vacode/title22.1/chapter13/section22.1-227.01/ and on
.../chapter15/section22.1-299.8/."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "virginia"
DEFINED = (FIX / "code-section-22.1-227.01.html").read_bytes()
LICENSE = (FIX / "code-section-22.1-299.8.html").read_bytes()

SRC = {"id": "va-code-22-1-227-01", "jurisdiction": "virginia", "doc_type": "statute", "format": "html",
       "url": "http://law.lis.virginia.gov/vacode/title22.1/chapter13/section22.1-227.01/",
       "title": "Code of Virginia § 22.1-227.01. Career and technical education defined",
       "identity_text": "§ 22.1-227.01"}


def code(raw, slice_=None):
    return states.to_text(raw, "html", "statute", jurisdiction="virginia", host="law.lis.virginia.gov", slice_=slice_)


def test_a_section_is_its_heading_its_text_and_its_history_note():
    lines = code(DEFINED).splitlines()
    assert lines[0] == "§ 22.1-227.01. Career and technical education defined."
    assert lines[1].startswith('As used in this article, "career and technical education" means an organized education program')
    assert lines[1].endswith("offered by industry in cooperation with a local school board.")
    assert lines[2] == "1996, c. 400; 2001, c. 483; 2015, c. 588."
    assert len(lines) == 3


def test_the_portals_print_header_and_print_date_are_not_the_statute():
    text = code(DEFINED)
    assert "Title 22.1. Education" not in text and "Chapter 13. Programs" not in text
    assert "12/4/2026" not in text


def test_the_section_is_the_cited_one():
    states.check_identity(SRC, code(DEFINED), "html")


def test_another_sections_text_is_refused_for_this_entry():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC, code(LICENSE), "html")


def test_a_sections_number_that_only_starts_with_the_cited_number_is_refused():
    longer = code(DEFINED).replace("§ 22.1-227.01.", "§ 22.1-227.011.", 1)
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC, longer, "html")


def test_a_page_that_is_not_a_code_section_is_refused():
    with pytest.raises(ValueError, match="Code of Virginia"):
        code(b"<html><body><h1>Access Denied</h1><p>You don't have permission to access this server.</p></body></html>")


# A section of general education law with CTE provisions inside it (the Standards of Quality): the entry's slice cuts
# the CTE subsection out. Real bytes fetched 2026-12-04 from .../chapter13.2/section22.1-253.13:1/ (Standard 1).
STANDARD_1 = (FIX / "code-section-22.1-253.13-1.html").read_bytes()
CREDENTIALS = {"section_start": "F. The Board shall, in collaboration with the Virginia Community College System",
               "section_end_before": "H. Each local school board shall provide a program of literacy instruction"}


def test_a_slice_is_the_sections_heading_then_the_lines_from_its_start_to_its_end_marker():
    lines = code(STANDARD_1, CREDENTIALS).splitlines()
    assert lines[0] == "§ 22.1-253.13:1. Standard 1. Instructional programs supporting the Standards of Learning and other educational objectives."
    assert lines[1] == ""
    assert lines[2].startswith("F. The Board shall, in collaboration with the Virginia Community College System, Career and Technical Education directors")
    assert lines[3].startswith("G. Each local school board may enter into agreements for postsecondary course credit")
    assert len(lines) == 4


def test_the_slice_leaves_out_the_subsections_around_it():
    text = code(STANDARD_1, CREDENTIALS)
    assert "literacy instruction" not in text
    assert "An advisory committee" not in text and "E. From such funds as may be appropriated" not in text


def test_a_slice_whose_start_or_end_is_not_on_the_page_is_refused_not_guessed():
    with pytest.raises(ValueError, match="begins no line"):
        code(STANDARD_1, {**CREDENTIALS, "section_start": "Z. Nothing begins like this"})
    with pytest.raises(ValueError, match="begins no line"):
        code(STANDARD_1, {**CREDENTIALS, "section_end_before": "Z. Nothing begins like this"})


def test_the_slice_is_the_cited_section_by_its_heading():
    src = {**SRC, "id": "va-code-22-1-253-13-1-credentials", "identity_text": "§ 22.1-253.13:1", "slice": CREDENTIALS}
    states.check_identity(src, code(STANDARD_1, CREDENTIALS), "html")


def test_a_section_whose_number_continues_the_cited_one_after_a_period_is_refused():
    """`§ 22.1-227` is the first section of Article 4 and `§ 22.1-227.01` its next: the period before `01` is part of a number."""
    src = {**SRC, "id": "va-code-22-1-227", "identity_text": "§ 22.1-227"}
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src, code(DEFINED), "html")
    states.check_identity(src, "§ 22.1-227. Board designated to carry out provisions of federal act.\nText.\n", "html")
