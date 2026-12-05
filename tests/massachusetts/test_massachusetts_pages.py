"""Seam: src.states (to_text, check_identity, source_version) for DESE's own web pages (the Career Connections page, the
CTE admissions page). Fixtures are the unchanged bytes the corpus Fetcher returned on 2026-12-04."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "massachusetts"
CONNECTIONS = (FIX / "career-connections.html").read_bytes()
ADMISSIONS = (FIX / "cte-admissions.html").read_bytes()


def page(raw, doc_type="policy"):
    return states.to_text(raw, "html", doc_type, jurisdiction="massachusetts", host="www.doe.mass.edu")


def test_a_dese_page_is_its_title_and_content_then_the_date_it_prints_for_itself():
    lines = page(CONNECTIONS).splitlines()
    assert lines[0] == "Career Connections Programs"
    assert lines[-1] == "Last Updated: January 30, 2025"
    assert "Skip to main content" not in lines and "Security Portal" not in lines
    assert not any(l.startswith("This link will take you to an external website") for l in lines)


def test_a_table_row_is_one_line_with_its_cells_joined():
    lines = page(CONNECTIONS).splitlines()
    assert any(l.startswith("Career Field / Industries | Generally, these program areas should align with the Chapter 74 Frameworks.")
               for l in lines)


def test_an_abbreviation_is_read_as_the_page_shows_it_not_with_its_hidden_expansion():
    text = page(ADMISSIONS)
    assert "DESE has created a resource to reflect CTE Recruitment, Admission, and Retention policies received to date" in text
    assert "Education DESE" not in text and "Education CTE Recruitment, Admission, and Retention policies" not in text


CONNECTIONS_SRC = {"id": "ma-cte-career-connections", "jurisdiction": "massachusetts", "doc_type": "policy",
                   "citation": "DESE, Career Connections Programs (web page)", "title": "Career Connections Programs",
                   "format": "html"}


def test_a_page_is_the_cited_page_when_it_opens_on_the_title():
    states.check_identity(CONNECTIONS_SRC, page(CONNECTIONS), "html")


def test_another_dese_page_is_not_the_cited_page_even_when_it_prints_the_title_in_its_text():
    # the admissions page does not open on "Career Connections Programs"
    text = page(ADMISSIONS) + "\nCareer Connections Programs\n"
    with pytest.raises(ValueError, match="Career Connections Programs"):
        states.check_identity(CONNECTIONS_SRC, text, "html")


def test_the_version_of_a_page_is_the_last_updated_line_it_prints_and_no_effective_date_is_read():
    text = page(CONNECTIONS)
    assert states.source_version(text, "policy", "massachusetts", "html") == "Last Updated: January 30, 2025"
    assert states.source_version(text, "procedure", "massachusetts", "html") == "Last Updated: January 30, 2025"
    prose = text + "\nEffective date: July 1, 2025, for all districts.\n"
    assert states.effective_date(prose, "policy", "massachusetts") is None


MIDDLE_SCHOOL = (FIX / "middle-school-pathway.html").read_bytes()      # this page's content column is `col-lg-9`, not `col-md-9`


def test_a_page_whose_content_column_has_the_large_screen_class_is_read_the_same_way():
    lines = page(MIDDLE_SCHOOL).splitlines()
    assert lines[0] == "Middle School Pathway Awareness"
    assert lines[-1].startswith("Last Updated: ")
    assert "Skip to main content" not in lines
