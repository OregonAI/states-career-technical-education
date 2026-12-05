"""Seam: src.states (to_text, check_identity) for the Vermont Legislature's Vermont Statutes Online full-chapter pages
(legislature.vermont.gov/statutes/fullchapter/16/<chapter>).

tests/fixtures/vermont/ch37-excerpt.html is the bytes the corpus Fetcher returned for chapter 37 on 2026-12-04, cut after
the first section of subchapter 002 (sections 1521, 1522 and 1531 remain) and closed with the end tags the cut dropped."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "vermont"
HOST = "legislature.vermont.gov"
PAGE = (FIX / "ch37-excerpt.html").read_bytes()


def chapter(raw=PAGE):
    return states.to_text(raw, "html", "statute", jurisdiction="vermont", host=HOST)


def test_the_chapter_text_opens_with_its_title_and_chapter_lines_then_each_subchapter_and_section():
    lines = chapter().splitlines()
    assert lines[:3] == ["Title 16: Education", "Chapter 037: Career Technical Education",
                         "Subchapter 001: General Provisions"]
    assert "§ 1521. Purpose" in lines and "§ 1522. Definitions" in lines
    assert "Subchapter 002: State Board of Education" in lines and "§ 1531. Responsibility of State Board" in lines


def test_a_section_is_one_line_per_paragraph_with_its_history_note_kept_on_the_last_paragraph():
    lines = chapter().splitlines()
    purpose = lines.index("§ 1521. Purpose")
    assert lines[purpose + 1].startswith("(a) It is the policy of the State of Vermont that all Vermonters")
    assert lines[purpose + 2].startswith("(b) It is further the policy")
    assert lines[purpose + 2].endswith("eff. April 27, 1998.)")


def test_the_site_menus_and_the_unofficial_copy_banner_are_not_statute_text():
    text = chapter()
    assert "Bills & Resolutions" not in text and "Legislative Email" not in text
    assert "unofficial copy" not in text


def entry(**kw):
    return {"id": "vt-test", "jurisdiction": "vermont", "doc_type": "statute", "format": "html",
            "title": "16 V.S.A. chapter 37: Career Technical Education",
            "identity_text": "Chapter 037: Career Technical Education", **kw}


def test_a_page_that_prints_the_cited_chapter_line_is_that_chapter():
    states.check_identity(entry(), chapter(), "html")


def test_another_chapters_page_is_refused_even_when_it_mentions_the_cited_chapter():
    other = chapter().replace("Chapter 037: Career Technical Education", "Chapter 039: Vermont Student Apprenticeship Program", 1)
    assert "Chapter 037: Career Technical Education" not in other
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(entry(), other, "html")
    body_mention = other + "See Chapter 037: Career Technical Education.\n"
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(entry(), body_mention, "html")


def test_a_chapter_with_no_subchapters_lists_its_sections_under_the_detail_list_and_is_read_whole():
    """tests/fixtures/vermont/ch39-excerpt.html is chapter 39 (fetched 2026-12-04) cut after section 1601: a chapter without
    subchapters has one list of class statutes-detail where chapter 37's sections are in statutes-list blocks."""
    text = chapter((FIX / "ch39-excerpt.html").read_bytes())
    lines = text.splitlines()
    assert lines[:3] == ["Title 16: Education", "Chapter 039: Vermont Student Apprenticeship Program", "§ 1601. Definitions"]
    assert lines[3] == "As used in this chapter:"
    states.check_identity(entry(identity_text="Chapter 039: Vermont Student Apprenticeship Program"), text, "html")
