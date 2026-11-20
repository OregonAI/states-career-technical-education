"""Seam: src.states.to_text, check_identity and source_version for the Revisor's statute section pages.
The fixture is real bytes fetched 2026-11-19 through the corpus Fetcher: the span from the page header to the end
of the statute region on https://www.revisor.mn.gov/statutes/cite/136F.37."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "minnesota"
SECTION = (FIX / "stat-136f-37.html").read_bytes()

SRC = {"id": "mn-stat-136f-37", "jurisdiction": "minnesota", "doc_type": "statute", "citation": "Minn. Stat. 136F.37",
       "title": "JOB PLACEMENT IMPACT ON PROGRAM REVIEW; INFORMATION TO STUDENTS",
       "identity_text": "136F.37 JOB PLACEMENT IMPACT ON PROGRAM REVIEW; INFORMATION TO STUDENTS."}


def statute(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="minnesota", host="www.revisor.mn.gov")


def test_a_section_page_is_the_edition_line_and_the_statute_region_one_line_per_paragraph():
    assert statute(SECTION).splitlines() == [
        "2026 Minnesota Statutes",
        "136F.37 JOB PLACEMENT IMPACT ON PROGRAM REVIEW; INFORMATION TO STUDENTS.",
        "Subdivision 1. Colleges; technical occupational program. The board must assess labor market data when "
        "conducting college program reviews. Colleges must provide prospective students with the job placement "
        "rate for graduates of technical and occupational programs offered at the colleges.",
        "Subd. 2. DEED labor market survey; MnSCU usage and disclosure. The data assessed under subdivision 1 must "
        "include labor market data compiled by the Department of Employment and Economic Development under section "
        "116J.4011. The board and its colleges and universities must use this market data when deciding upon course "
        "and program offerings. The board must provide a link to this labor market data on its Internet portal.",
        "History: 2009 c 95 art 2 s 29; 2013 c 85 art 3 s 17"]


def test_the_resource_box_and_navigation_around_the_statute_are_not_text():
    text = statute(SECTION)
    for furniture in ("Authenticate", "Recent History", "Version List", "Table of Sections"):
        assert furniture not in text


def test_a_page_without_the_statute_region_is_refused():
    with pytest.raises(ValueError, match="statute region"):
        statute(b"<html><body><h1>Request blocked</h1></body></html>")


def test_the_page_prints_its_edition_as_the_source_version_and_no_effective_date():
    text = statute(SECTION)
    assert states.source_version(text, "statute", "minnesota", "html") == "2026 Minnesota Statutes"
    assert states.effective_date(text, "statute", "minnesota") is None


def test_the_section_is_accepted_as_itself():
    states.check_identity(SRC, statute(SECTION), "html")


@pytest.mark.parametrize("change", [
    {"citation": "Minn. Stat. 136F.38", "identity_text": "136F.38 JOB PLACEMENT IMPACT ON PROGRAM REVIEW; INFORMATION TO STUDENTS."},
    {"identity_text": "136F.37 PLACEMENT RATES."},
])
def test_another_section_or_title_is_refused(change):
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, **change}, statute(SECTION), "html")


def test_a_repealed_section_is_refused():
    repealed = "2026 Minnesota Statutes\n136F.37 [Repealed, 2020 c 1 s 2]\n"
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC, repealed, "html")


def test_a_section_that_prints_a_future_effective_date_is_refused():
    text = statute(SECTION) + "EFFECTIVE DATE. This section is effective July 1, 2999.\n"
    with pytest.raises(ValueError, match="2999-07-01"):
        states.check_identity(SRC, text, "html")


def test_the_whole_page_around_the_region_is_not_text():
    """The fixture is the span from the header to the end of the region; wrap it in the footer and a script the
    page really carries, so the test fails if the reader renders more than the header and the region."""
    page = (b"<html><body>" + SECTION + b'<div class="row"><p>Official Publication of the State of Minnesota<br/>'
            b"Revisor of Statutes</p></div><script>var tracking = 1;</script></body></html>")
    text = statute(page)
    assert "Official Publication" not in text and "tracking" not in text
    assert text == statute(SECTION)


def test_a_citation_that_disagrees_with_the_heading_copied_into_identity_text_is_refused():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "citation": "Minn. Stat. 136F.38"}, statute(SECTION), "html")


def test_a_page_whose_first_line_is_not_the_edition_heading_is_refused():
    _, _, rest = statute(SECTION).partition("\n")
    with pytest.raises(ValueError, match="first line"):
        states.check_identity(SRC, "Minnesota Administrative Rules\n" + rest, "html")
