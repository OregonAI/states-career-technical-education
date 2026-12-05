"""Seam: src.states.to_text for the pages www.nysed.gov publishes (the Office of Career and Technical Education's
guidance pages). The fixtures in tests/fixtures/new-york/ are the bytes the corpus Fetcher returned on 2026-12-05."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "new-york"
HOST = "www.nysed.gov"


def read(name, doc_type="procedure", slice_=None):
    return states.to_text((FIX / name).read_bytes(), "html", doc_type, jurisdiction="new-york", slice_=slice_, host=HOST)


def test_a_page_is_held_from_its_title_through_its_last_paragraph():
    text = read("page-self-study.html")
    lines = text.splitlines()
    assert lines[0] == "Self-Study" and lines[1].startswith("CR 100.5 (d)(6)(iv)(a)(2) a certification")
    assert "The self-study is the first step in the career and technical education approval process" in text
    assert "8. The work-based learning opportunities available to students." in text
    assert text.endswith("\n") and "\n\n" not in text


def test_the_sites_menus_banner_and_footer_are_not_the_page():
    text = read("page-self-study.html")
    for furniture in ("Skip to main content", "Board of Regents", "Business Portal", "Agriculture", "CONTACT US",
                      "Popular Topics", "Quick Links"):
        assert furniture not in text, furniture


def test_a_table_row_stays_one_line_with_its_cells_joined():
    text = read("page-clna.html")
    assert "1S1: Four-Year Graduation Rate | 81.80% | 94.00% | 95.93% | 97.90% | 99.91% | 100.00%" in text


def test_bytes_that_are_not_a_nysed_page_are_refused_not_held():
    with pytest.raises(ValueError, match="not a NYSED page"):
        states.to_text(b"<html><body><h1>Just a moment...</h1></body></html>", "html", "procedure",
                       jurisdiction="new-york", slice_=None, host=HOST)


RULE_100_5 = {"section_start": "6. Career and technical education program option.",
              "section_end_before": "7. Appeals process on Regents examinations passing score to meet Regents diploma requirements."}
RULE_100_4 = {"section_start": "c. Units of study in grades 7 and 8.",
              "section_end_before": "d. Grade 8 acceleration for diploma credit."}


def test_a_regulation_is_the_run_of_lines_between_its_two_printed_markers():
    text = read("rule-100-5.html", "rule", RULE_100_5)
    lines = text.splitlines()
    assert lines[0].strip() == "6. Career and technical education program option."
    assert "iv. Approval of career and technical education programs." in text
    assert "A career and technical education program that meets the requirements of this paragraph may be approved by the commissioner for a period of five years" in text
    assert "7. Appeals process" not in text and "Disclaimer" not in text
    sub = read("rule-100-4.html", "rule", RULE_100_4)
    assert sub.startswith("c. Units of study in grades 7 and 8.\n") and "d. Grade 8 acceleration" not in sub
    assert "career and technical education (i.e., agricultural education" in sub


def test_a_marker_the_page_does_not_print_is_an_error_not_a_guess():
    with pytest.raises(ValueError, match="section_start"):
        read("rule-100-4.html", "rule", {**RULE_100_4, "section_start": "z. Not a subdivision."})
    with pytest.raises(ValueError, match="section_end_before"):
        read("rule-100-4.html", "rule", {**RULE_100_4, "section_end_before": "z. Not a subdivision."})


def test_a_marker_printed_twice_is_refused_because_which_one_starts_the_cut_would_be_a_guess():
    with pytest.raises(ValueError, match="more than once"):
        read("rule-100-5.html", "rule", {**RULE_100_5, "section_start": "ii. social studies, four units of credit as set forth in paragraph (6) of this subdivision;"})
