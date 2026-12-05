"""Seam: src.states.to_text for one section page of the Rhode Island General Laws (webserver.rilegislature.gov).
The fixtures are real bytes fetched 2026-12-04: R.I. Gen. Laws 16-53-3 (duties of the CTE board of trustees) and
16-7.2-6 (categorical funds, of which only subsection (b) is career and technical education)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "rhode-island"
HOST = "webserver.rilegislature.gov"


def section(name, slice_=None):
    return states.to_text((FIX / name).read_bytes(), "html", "statute", jurisdiction="rhode-island",
                          slice_=slice_, host=HOST)


def test_a_section_is_its_heading_then_its_paragraphs_then_its_history_in_page_order():
    lines = section("section-16-53-3.html").splitlines()
    assert lines[0] == "§ 16-53-3. Duties and responsibilities."
    assert lines[1] == "(a) The board of trustees shall:"
    assert lines[2].startswith("(1) Advise the commissioner of elementary and secondary education and the board of education")
    assert lines[-2:] == ["History of Section.",
                          "P.L. 1972, ch. 284, § 1; P.L. 1977, ch. 189, § 1; P.L. 1986, ch. 244, § 1; P.L. 1988, ch. 84, § 58; "
                          "P.L. 1999, ch. 83, § 34; P.L. 1999, ch. 130, § 34; P.L. 2014, ch. 410, § 3."]


def test_the_page_banner_and_the_citation_line_are_not_part_of_the_section():
    text = section("section-16-53-3.html")
    assert "R.I. Gen. Laws § 16-53-3\n" not in text
    assert "Title 16" not in text and "Index of" not in text


SLICE = {"section_start": "(b) Career and technical education costs", "section_end_before": "(c) Programs to increase"}


def test_a_slice_is_the_heading_the_lead_in_and_the_lines_from_its_start_to_the_line_before_its_end():
    lines = section("section-16-7.2-6.html", SLICE).splitlines()
    assert len(lines) == 3
    assert lines[0] == "§ 16-7.2-6. Categorical programs, state funded expenses."
    assert lines[1] == ("In addition to the foundation education aid provided pursuant to § 16-7.2-3, the permanent foundation "
                        "education-aid program shall provide direct state funding for:")
    assert lines[2].startswith("(b) Career and technical education costs to help meet initial investment requirements")
    assert lines[2].endswith("exceed the amount of funding available in any fiscal year;")
    assert not any(l.startswith("(a) Excess costs") for l in lines)


@pytest.mark.parametrize("slice_", [
    {"section_start": "(z) Not a subsection", "section_end_before": "(c) Programs to increase"},
    {"section_start": "(b) Career and technical education costs", "section_end_before": "(z) Not a subsection"},
])
def test_a_slice_whose_start_or_end_is_not_on_the_page_is_an_error_not_a_guess(slice_):
    with pytest.raises(ValueError, match="not a line of the page"):
        section("section-16-7.2-6.html", slice_)
