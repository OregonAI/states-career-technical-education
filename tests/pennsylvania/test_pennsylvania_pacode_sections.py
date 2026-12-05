"""Seam: src.states.to_text, check_identity and effective_date for a section page of the Pennsylvania Code and Bulletin
(www.pacodeandbulletin.gov/Display/pacode). The fixtures are the unchanged bytes fetched 2026-12-04 through the corpus
Fetcher for 22 Pa. Code sections 4.31 and 4.32."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "pennsylvania"
S431 = (FIX / "pacode-4-31.html").read_bytes()
S432 = (FIX / "pacode-4-32.html").read_bytes()
SRC = {"id": "pa-22-pa-code-4-31", "jurisdiction": "pennsylvania", "doc_type": "rule",
       "citation": "22 Pa. Code § 4.31", "title": "Career and technical education"}
HOST = "www.pacodeandbulletin.gov"


def section(raw):
    return states.to_text(raw, "html", "rule", jurisdiction="pennsylvania", host=HOST)


def test_a_section_page_is_its_group_heading_its_heading_its_subsections_and_its_notes_one_line_each():
    lines = section(S431).splitlines()
    assert lines[:2] == ["CAREER AND TECHNICAL EDUCATION", "§ 4.31. Career and technical education."]
    assert lines[2].startswith("(a) Career and technical education courses shall be developed in the planned instruction format")
    assert "(g) School districts and ACTSs administering career and technical education programs shall develop" in lines[8]
    assert lines[9] == "Authority" and lines[10].startswith("The provisions of this § 4.31 amended under sections 121")
    assert lines[11] == "Source"


def test_the_pages_trailing_site_notices_are_not_the_section():
    text = section(S431)
    assert text.splitlines()[-1].startswith("This section cited in 22 Pa. Code § 4.23")
    assert "for profit" not in text and "Top Bottom" not in text


def test_a_numeric_reference_to_windows_1252_is_the_curly_apostrophe():
    assert "students’ rights to participate" in section(S431)


def test_a_page_with_no_text_window_is_refused():
    with pytest.raises(ValueError, match="pacode-text-window"):
        section(b"<html><body>Access denied</body></html>")


def test_the_section_is_the_cited_section_when_its_heading_prints_the_cited_number():
    states.check_identity(SRC, section(S431), "html")


def test_another_section_is_not_the_cited_section():
    with pytest.raises(ValueError, match="not 22 Pa. Code § 4.31"):
        states.check_identity(SRC, section(S432), "html")


def test_a_section_has_no_effective_date_of_its_own():
    assert states.effective_date(section(S431), "rule", "pennsylvania") is None
