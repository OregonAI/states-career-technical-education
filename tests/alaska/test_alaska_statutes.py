"""Seam: src.states (to_text, check_identity) for the Legislature's print endpoint of the Alaska Statutes
(akleg.gov/basis/statutes.asp?media=print). Fixtures in tests/fixtures/alaska/ are the unchanged bytes
fetched 2026-11-20 through the corpus Fetcher: AS 14.35 (a chapter, four sections), AS 14.20.025 (one section)
and AS 44.27.020 (one section; the page ends with the heading of the next article)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "alaska"
CHAPTER = (FIX / "as-14-35.html").read_bytes()
ONE = (FIX / "as-14-20-025.html").read_bytes()
ARTICLE_TAIL = (FIX / "as-44-27-020.html").read_bytes()


def statute(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="alaska", host="www.akleg.gov")


CHAPTER_SRC = {"id": "ak-as-14-35", "jurisdiction": "alaska", "doc_type": "statute", "citation": "AS 14.35",
               "title": "Chapter 35. Vocational Education (AS 14.35.010 - 14.35.040)",
               "identity_text": "Acceptance of Act of Congress for vocational education"}
ONE_SRC = {"id": "ak-as-14-20-025", "jurisdiction": "alaska", "doc_type": "statute", "citation": "AS 14.20.025",
           "title": "AS 14.20.025: Limited teacher certificates", "identity_text": "Limited teacher certificates"}
TAIL_SRC = {"id": "ak-as-44-27-020", "jurisdiction": "alaska", "doc_type": "statute", "citation": "AS 44.27.020",
            "title": "AS 44.27.020: Duties of department", "identity_text": "Duties of department"}


def test_a_chapter_page_is_one_line_per_source_paragraph_with_each_section_heading_on_its_own_line():
    lines = statute(CHAPTER).splitlines()
    assert lines[0] == ("Sec. 14.35.010. Acceptance of Act of Congress for vocational education.")
    assert lines[1].startswith("The State of Alaska accepts together with the benefits of all respective funds")
    assert "Sec. 14.35.020. Duties of state Board of Education and Early Development." in lines
    assert "(b) When required by any of the Acts described in AS 14.35.010, the board shall" in lines
    assert "(1) prepare, submit, and supervise the administration of the plans for vocational education;" in lines
    assert lines[-1] == "Sec. 14.35.040. Payment of expenses of administration. [Repealed, § 59 ch 98 SLA 1966.]"


def test_the_pages_windows_1252_quotes_are_read_as_the_characters_they_are():
    # The page declares no charset and is not UTF-8: 0x93 and 0x94 are the curly quotes around the act's title.
    assert "entitled: “An Act to provide for the promotion of vocational education;" in statute(CHAPTER)


def test_a_page_that_starts_with_a_utf8_byte_order_mark_reads_as_the_same_page_without_it():
    # The shared decode (`html_reader.decode`) drops the mark, which is not text; the page's own decode did not.
    assert statute(b"\xef\xbb\xbf" + ONE) == statute(ONE)


def test_the_heading_of_the_next_article_after_the_section_is_not_part_of_it():
    text = statute(ARTICLE_TAIL)
    assert "Article 2" not in text
    assert text.splitlines()[-1] == "(4) [Repealed, E.O. No. 108, § 88 (2003).]"


def test_a_page_with_no_section_is_refused():
    with pytest.raises(ValueError, match="no section"):
        statute(b"<html><body>Access denied</body></html>")


def test_a_chapter_is_the_cited_chapter_when_every_section_is_in_it_and_the_first_is_named():
    states.check_identity(CHAPTER_SRC, statute(CHAPTER), "html")


def test_a_single_section_is_the_cited_section_when_the_page_prints_its_number_and_title():
    states.check_identity(ONE_SRC, statute(ONE), "html")
    states.check_identity(TAIL_SRC, statute(ARTICLE_TAIL), "html")


def test_a_page_for_another_section_is_not_the_cited_section():
    with pytest.raises(ValueError, match="not AS 14.20.030"):
        states.check_identity({**ONE_SRC, "citation": "AS 14.20.030"}, statute(ONE), "html")


def test_a_section_whose_title_differs_from_the_page_is_not_the_cited_section():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**ONE_SRC, "identity_text": "Duties of department"}, statute(ONE), "html")


def test_a_chapter_page_that_prints_a_section_of_another_chapter_is_refused():
    with pytest.raises(ValueError, match="not AS 14.36"):
        states.check_identity({**CHAPTER_SRC, "citation": "AS 14.36"}, statute(CHAPTER), "html")


def test_a_range_ends_at_its_last_cited_section():
    src = {**CHAPTER_SRC, "citation": "AS 14.35.010 - 14.35.040"}
    states.check_identity(src, statute(CHAPTER), "html")
    with pytest.raises(ValueError, match="not AS 14.35.010 - 14.35.030"):
        states.check_identity({**src, "citation": "AS 14.35.010 - 14.35.030"}, statute(CHAPTER), "html")


def test_a_single_section_citation_refuses_a_page_with_several_sections():
    with pytest.raises(ValueError, match="not AS 14.35.010"):
        states.check_identity({**CHAPTER_SRC, "citation": "AS 14.35.010"}, statute(CHAPTER), "html")
