"""Seam: src.states (to_text, check_identity, source_version) for the Department of Education and Workforce's
own pages (education.ohio.gov). Fixtures in tests/fixtures/ohio/ are the unchanged bytes fetched 2026-12-04
through the corpus Fetcher: the CTE-26 Application and Resources page."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "ohio"
CTE26 = (FIX / "edu-cte-26.html").read_bytes()


def page(raw):
    return states.to_text(raw, "html", "procedure", jurisdiction="ohio", host="education.ohio.gov")


def test_a_department_page_is_its_title_then_its_content_then_the_date_it_prints_it_was_modified():
    lines = page(CTE26).splitlines()
    assert lines[0] == "CTE-26 Application and Resources"
    assert lines[1].startswith("The CTE-26 application allows schools and districts to apply for new career-technical "
                               "education programs or renew existing programs.")
    assert "Application Timeline" in lines
    assert lines[-1] == "Last Modified: 11/23/2026 8:44:06 AM"


def test_the_menus_the_sidebar_contacts_and_the_footer_are_not_the_page():
    text = page(CTE26)
    assert "Ryan Curtis" not in text and "Sign-up for Alerts" not in text and "Skip to main content" not in text


SRC = {"id": "oh-ode-cte-26", "jurisdiction": "ohio", "doc_type": "procedure", "format": "html",
       "citation": "Ohio Department of Education and Workforce, CTE-26 Application and Resources",
       "title": "CTE-26 Application and Resources"}


def test_a_page_is_the_cited_page_when_it_opens_on_the_seed_title():
    states.check_identity(SRC, page(CTE26), "html")


def test_a_page_that_opens_on_another_title_is_not_the_cited_page_even_if_it_mentions_the_title_later():
    text = page(CTE26)
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "Application Timeline"}, text, "html")


def test_a_page_that_prints_no_content_block_is_refused():
    with pytest.raises(ValueError, match="not a Department page"):
        page(b"<html><body><h1>Request blocked</h1><p>Access Denied</p></body></html>")


def test_the_version_is_the_modified_line_as_printed_and_the_page_prints_no_effective_date():
    text = page(CTE26)
    assert states.source_version(text, "procedure", "ohio", "html") == "Last Modified: 11/23/2026 8:44:06 AM"
    assert states.effective_date(text, "procedure", "ohio") is None
