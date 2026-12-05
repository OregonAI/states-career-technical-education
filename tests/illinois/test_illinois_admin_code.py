"""Seam: src.states.to_text, check_identity and the conversion notes for one section of the Illinois Administrative Code on
www.ilga.gov. The fixtures are real bytes fetched 2026-12-05 through the corpus Fetcher from the addresses the Part 1 page
prints: https://www.ilga.gov/commission/jcar/admincode/023/023000010G07370R.html (Section 1.737, 8 KB) and
.../023000010G07380R.html (Section 1.738, 2.7 KB); the pages are Word HTML in windows-1252."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "illinois"
S737 = (FIX / "admin-code-23-1-737.html").read_bytes()
S738 = (FIX / "admin-code-23-1-738.html").read_bytes()


def rule(raw):
    return states.to_text(raw, "html", "rule", jurisdiction="illinois", host="www.ilga.gov")


def test_a_section_is_the_pages_heading_block_then_its_paragraphs_one_per_line():
    assert rule(S738).splitlines() == [
        "TITLE 23: EDUCATION AND CULTURAL RESOURCES",
        "SUBTITLE A: EDUCATION",
        "CHAPTER I: STATE BOARD OF EDUCATION",
        "SUBCHAPTER a: PUBLIC SCHOOL RECOGNITION",
        "PART 1 PUBLIC SCHOOLS EVALUATION, RECOGNITION AND SUPERVISION",
        "SECTION 1.738 REQUIREMENTS FOR WORK-BASED LEARNING BEGINNING JULY 1, 2024",
        "Section 1.738 Requirements for Work-Based Learning Beginning July 1, 2024",
        "No individual shall coordinate or provide instruction work-based learning experiences in career and technical education "
        "programs outside of the program area for which the individual is qualified unless that individual holds the work-based "
        "learning designation in ELIS. The requirements for the designation are as follows:",
        "a) the individual completes two courses from a regionally-accredited institution of higher education, as approved by the "
        "State Board, in work-based learning; or",
        "b) the individual completes a sequence of work-based learning modules approved and offered by the State Board or a designee.",
        "(Source: Added at 48 Ill. Reg. 8535, effective May 29, 2024)",
    ]


def test_the_logo_image_is_not_text_and_the_empty_paragraphs_are_not_lines():
    text = rule(S737)
    assert "[Image]" not in text and "\n\n" not in text and "\xa0" not in text


def test_a_longer_section_keeps_its_numbered_paragraphs_and_its_source_line():
    lines = rule(S737).splitlines()
    assert any(l.startswith("1) holds the applicable endorsement for the assignment") for l in lines)
    assert any(l.startswith("d) Additional Requirements for Career and Technical Education") for l in lines)
    assert lines[-1] == "(Source: Amended at 48 Ill. Reg. 8535, effective May 29, 2024)"


def test_the_pages_windows_1252_text_is_read_as_text():
    assert "�" not in rule(S737) and "�" not in rule(S738)


def test_a_page_with_no_section_is_refused_and_the_error_names_the_page_kind():
    with pytest.raises(ValueError, match="Administrative Code"):
        rule(b"<html><body><h1>404</h1><p>Page not found</p></body></html>")


SRC = {"id": "il-rule-23-1-738", "jurisdiction": "illinois", "doc_type": "rule", "format": "html",
       "citation": "23 Ill. Adm. Code 1.738", "title": "Requirements for Work-Based Learning Beginning July 1, 2024",
       "url": "https://www.ilga.gov/commission/jcar/admincode/023/023000010G07380R.html"}


def test_the_page_is_the_cited_section_when_it_prints_that_number_and_title():
    states.check_identity(SRC, rule(S738))


def test_the_page_of_another_section_is_not_the_cited_one():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC, rule(S737))


def test_a_section_with_the_right_number_and_another_title_is_not_the_cited_one():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "Something else"}, rule(S738))


def test_the_conversion_notes_say_what_the_page_is_and_what_is_left_out():
    notes = ingest.conversion_notes(SRC, "html", rule(S738))
    assert "Illinois Administrative Code" in notes and "www.ilga.gov" in notes
    assert "logo" in notes and "Public Act" not in notes
