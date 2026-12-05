"""Seam: src.states.to_text and src.ingest.conversion_notes for a section cut from the General Assembly's 2026 Supplement
chapter page (https://www.cga.ct.gov/2026/sup/chap_164.htm). The fixture is real bytes fetched 2026-12-05 through the corpus
Fetcher (378 KB, sha256 149e9583...a7d0): the page head, section 10-21j, the heading of 10-21l, the Part VI heading, and
sections 10-95r, 10-95v, 10-95w and 10-98b (the page's last section) to the end of the file, cut out unchanged."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "connecticut"
SUP = (FIX / "sup-chap-164-excerpt.html").read_bytes()
SUP_URL = "https://www.cga.ct.gov/2026/sup/chap_164.htm"


def section(start, end):
    return states.to_text(SUP, "html", "statute", jurisdiction="connecticut", host="www.cga.ct.gov",
                          slice_={"section_start": start, "section_end_before": end})


def test_a_supplement_section_is_cut_like_a_chapter_page_section():
    lines = section("Sec. 10-21j.", "Sec. 10-21l.").splitlines()
    assert lines[0].startswith("Sec. 10-21j. Connecticut Apprenticeship and Education Committee. (a) ")
    assert lines[-1].startswith("History: ") and "P.A. 25-22" in lines[-1]
    assert not any(l.startswith("Sec. 10-21l.") for l in lines)


def test_the_cut_of_a_section_stops_before_the_next_supplement_section_not_at_the_part_heading_before_it():
    text = section("Sec. 10-95r.", "Sec. 10-95v.")
    assert text.splitlines()[0].startswith("Sec. 10-95r. Executive director of the Technical Education and Career System.")
    assert "Sec. 10-95v." not in text and "PART VI" not in text
    assert text.splitlines()[-1].startswith("History: ")


def test_the_pages_last_section_can_be_cut_to_the_end_of_the_file():
    text = section("Sec. 10-98b.", "(end of file)")
    lines = text.splitlines()
    assert lines[0].startswith("Sec. 10-98b. Executive director to consult with Connecticut State Community College")
    assert lines[-1].startswith("History: ") and "P.A. 25-22" in lines[-1]
    assert "Return to" not in text


def test_end_of_file_does_not_swallow_a_section_that_follows():
    """`(end of file)` is for the last section only: a slice that says end-of-file where another section follows is
    refused, not run on into that section."""
    with pytest.raises(ValueError, match="not the last"):
        section("Sec. 10-95r.", "(end of file)")


def test_end_of_file_refuses_non_statute_lines_that_follow_the_last_history_note():
    """On the real page only the navigation table follows 10-98b's History note (it is skipped). A line of any other kind
    after it (a footer, a notice) is not the section's text and must not be swallowed by the cut: the cut is refused."""
    assert SUP.rstrip().endswith(b"</html>") and b"</table>\r\n</div>" in SUP
    tail = b'<p>Copyright notice that is not statute text.</p>\r\n</div>'
    bad = SUP.replace(b"</table>\r\n</div>", b"</table>\r\n" + tail, 1)
    assert bad != SUP
    with pytest.raises(ValueError, match="follows the last History"):
        states.to_text(bad, "html", "statute", jurisdiction="connecticut", host="www.cga.ct.gov",
                       slice_={"section_start": "Sec. 10-98b.", "section_end_before": "(end of file)"})


SRC = {"id": "ct-statute-10-95r", "jurisdiction": "connecticut", "doc_type": "statute", "format": "html",
       "url": SUP_URL, "citation": "Conn. Gen. Stat. Sec. 10-95r",
       "title": "Executive director of the Technical Education and Career System",
       "slice": {"section_start": "Sec. 10-95r.", "section_end_before": "Sec. 10-95v."}}


def test_the_notes_name_the_supplement_page_and_its_own_edition_line():
    notes = ingest.conversion_notes(SRC, "html", section("Sec. 10-95r.", "Sec. 10-95v."))
    assert "2026 Supplement" in notes
    assert "revised to January 1, 2025" in notes
    assert "intended to be used in conjunction" in notes
    assert "refer to the 2026 Supplement" not in notes          # that is the chapter page's note, not this page's


def test_the_notes_of_an_end_of_file_cut_say_the_cut_runs_to_the_end_of_the_page():
    src = {**SRC, "slice": {"section_start": "Sec. 10-98b.", "section_end_before": "(end of file)"}}
    notes = ingest.conversion_notes(src, "html", section("Sec. 10-98b.", "(end of file)"))
    assert "to the end of the page" in notes and "(end of file)" not in notes
