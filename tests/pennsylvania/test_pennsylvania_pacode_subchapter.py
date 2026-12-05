"""Seam: src.states.to_text and check_identity for one subchapter cut from a Pennsylvania Code chapter PDF (22 Pa. Code
Chapter 49, Subchapter C, Career and Technical Education Certification). The fixture is five unchanged pages (43, 44, 45,
51 and 52 of 56) of the PDF fetched 2026-12-04 through the corpus Fetcher from
https://www.pacodeandbulletin.gov/secure/pacode/data/022/chapter49/022_0049.pdf."""
from pathlib import Path

import pytest

from src import states

PDF = (Path(__file__).resolve().parent.parent / "fixtures" / "pennsylvania" / "pacode-ch49-pages.pdf").read_bytes()
SLICE = {"section_start": "Subchapter C. CAREER AND TECHNICAL EDUCATION\nCERTIFICATION",
         "section_end_before": "Subchapter D. OUT-OF-STATE APPLICANTS\n"}
SRC = {"id": "pa-22-pa-code-49-c", "jurisdiction": "pennsylvania", "doc_type": "rule", "slice": SLICE,
       "citation": "22 Pa. Code Chapter 49, Subchapter C (§§ 49.131—49.164)",
       "title": "Subchapter C. Career and Technical Education Certification"}


def subchapter(slice_=SLICE):
    return states.to_text(PDF, "pdf", "rule", jurisdiction="pennsylvania", slice_=slice_, host="www.pacodeandbulletin.gov")


def test_the_subchapter_runs_from_its_printed_heading_to_the_line_before_the_next_subchapters():
    text = subchapter()
    assert text.lstrip().startswith("Subchapter C. CAREER AND TECHNICAL EDUCATION\n")   # the layout indentation is kept
    assert "§ 49.163. Career and Technical Administrative Director." in text
    assert "§ 49.164. [Reserved]." in text
    assert "Subchapter D" not in text and "49.171" not in text
    assert "§ 49.122" not in text and "Supervisor of Career and Technical Education." in text


def test_page_heads_and_feet_stay_as_the_shared_pdf_reader_keeps_them():
    assert "CERT. OF PROFESSIONAL PERSONNEL" in subchapter()


def test_a_marker_the_pdf_does_not_print_is_an_error_not_a_guess():
    with pytest.raises(ValueError, match="not printed"):
        subchapter({**SLICE, "section_start": "Subchapter Z. NOTHING"})
    with pytest.raises(ValueError, match="not printed"):
        subchapter({**SLICE, "section_end_before": "Subchapter Q. NOTHING"})


def test_the_cut_is_the_cited_subchapter_when_its_first_and_last_headings_are_the_cited_range():
    states.check_identity(SRC, subchapter(), "pdf")


def test_a_cut_that_does_not_run_over_the_cited_range_is_not_the_cited_subchapter():
    with pytest.raises(ValueError, match="not 22 Pa. Code Chapter 49, Subchapter C"):
        states.check_identity({**SRC, "citation": "22 Pa. Code Chapter 49, Subchapter C (§§ 49.131—49.171)"},
                              subchapter(), "pdf")
    with pytest.raises(ValueError, match="not 22 Pa. Code Chapter 49, Subchapter C"):
        states.check_identity(SRC, subchapter({**SLICE, "section_end_before": "§ 49.163. Career and Technical Administrative Director."}),
                              "pdf")
