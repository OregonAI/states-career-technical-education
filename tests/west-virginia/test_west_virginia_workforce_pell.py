"""Seam: src.states (to_text) for the CTCS Workforce Pell page. The fixture in tests/fixtures/west-virginia/ is the
unchanged <main> element of the bytes fetched 2026-12-04 through the corpus Fetcher from wvctcs.edu/workforce-pell/
(the page is 182,000 bytes, most of it menus, scripts and a footer of employer logos)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "west-virginia"
MAIN = (FIX / "workforce-pell-main.html").read_bytes()


def page(raw):
    return states.to_text(raw, "html", "procedure", jurisdiction="west-virginia", host="wvctcs.edu")


def test_the_page_is_its_main_content_one_line_per_paragraph_and_list_item():
    lines = page(MAIN).splitlines()
    assert lines[0] == "Workforce Pell"
    assert "- Advanced Manufacturing" in lines
    assert "- Be between 150 and 599 clock hours, or at least 4 but fewer than 16 credit hours" in lines
    assert lines[-1] == "Federal Application Process"


def test_the_inquiry_form_at_the_end_of_the_page_is_not_read():
    lines = page(MAIN).splitlines()
    for form_line in ("Workforce Pell Inquiry", "Name(Required)", "Submit", "X/Twitter"):
        assert form_line not in lines


def test_the_menus_and_footer_around_the_main_content_are_not_read():
    text = page(b"<html><body><nav>Rules &amp; Policies</nav>" + MAIN + b"<footer>Sitemap</footer></body></html>")
    assert "Rules & Policies" not in text and "Sitemap" not in text
    assert text == page(MAIN)


def test_a_page_with_no_main_content_is_refused():
    with pytest.raises(ValueError, match="no main content"):
        page(b"<html><body><h1>Access denied</h1></body></html>")


def test_an_html_procedure_from_another_host_is_refused_not_read_as_the_workforce_pell_page():
    with pytest.raises(ValueError, match="no to_text"):
        states.to_text(MAIN, "html", "procedure", jurisdiction="west-virginia", host="example.org")
