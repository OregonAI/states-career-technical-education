"""Seam: src.states.to_text, check_identity and the snapshot hook for a section of the General Statutes of Connecticut on
www.cga.ct.gov. The fixture is real bytes fetched 2026-12-04 through the corpus Fetcher from
https://www.cga.ct.gov/current/pub/chap_164.htm (Chapter 164, Educational Opportunities, 1.5 MB; the page prints no edition label):
the page head, six table-of-contents lines and the sections 10-20a, 10-21a, 10-65b, 10-66 and the start of 10-66a, with the
start of the section after each (and the Part IVa heading between 10-66 and 10-66a), cut out unchanged."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "connecticut"
PAGE = (FIX / "chap-164-excerpt.html").read_bytes()
URL = "https://www.cga.ct.gov/current/pub/chap_164.htm"


def section(raw, start, end, host="www.cga.ct.gov"):
    return states.to_text(raw, "html", "statute", jurisdiction="connecticut", host=host,
                          slice_={"section_start": start, "section_end_before": end})


def test_a_section_is_the_lines_from_its_own_heading_to_the_next_sections_heading():
    lines = section(PAGE, "Sec. 10-21a.", "Sec. 10-21b.").splitlines()
    assert lines[0].startswith("Sec. 10-21a. Accredited courses offered by employers. ")
    assert lines[-1].startswith("History: ")
    assert any(l.startswith("(") and "P.A." in l for l in lines[1:-1])       # the session-law source line
    assert not any(l.startswith("Sec. 10-21b.") for l in lines)


def test_the_tables_of_contents_line_of_the_same_section_does_not_open_the_cut():
    """The page prints `Sec. 10-21a. Accredited ...` twice: as a link in its table of contents and as the section's
    heading. The cut opens at the heading, so the first line is the section's own text, not a bare title."""
    first = section(PAGE, "Sec. 10-21a.", "Sec. 10-21b.").splitlines()[0]
    assert first.count("Accredited courses offered by employers.") == 1 and len(first) > 100


def test_the_pages_navigation_tables_are_not_text_of_the_law():
    text = section(PAGE, "Sec. 10-20a.", "Sec. 10-20b.")
    assert "Return to" not in text and "Table of Contents" not in text


def test_a_cross_reference_link_is_read_with_the_words_around_it():
    text = section(PAGE, "Sec. 10-20a.", "Sec. 10-20b.")
    assert "regional workforce development boards established pursuant to section 31-3k, local employers" in text
    assert "(2) Work-based instruction which includes worksite experience" in text.splitlines()[3]


def test_a_character_reference_is_read_as_the_character():
    text = section(PAGE, "Sec. 10-65b.", "Sec. 10-66.")
    assert "Provision of student's nonagricultural academic courses; shared-time arrangements." in text
    assert "“shared-time arrangements” means" in text
    assert "&#x" not in text


def test_the_cut_stops_at_the_next_sections_heading():
    text = section(PAGE, "Sec. 10-65b.", "Sec. 10-66.")
    assert text.splitlines()[0].startswith("Sec. 10-65b.") and not text.rstrip().endswith("Sec. 10-66.")
    assert not any(l.startswith("Sec. 10-66.") for l in text.splitlines())


def test_a_part_heading_after_the_section_is_not_taken_into_its_cut():
    """The page prints `PART IVa*` and its name (and a front note) between the end of section 10-66 and the heading of
    10-66a: those are the next Part's, not text of 10-66."""
    text = section(PAGE, "Sec. 10-66.", "Sec. 10-66a.")
    lines = text.splitlines()
    assert lines[0].startswith("Sec. 10-66. Regulations.") and lines[-1].startswith("History: ")
    assert "PART IVa" not in text and "REGIONAL EDUCATIONAL SERVICE CENTERS" not in text and "*Cited." not in text


def test_a_start_the_page_does_not_print_is_refused():
    with pytest.raises(ValueError, match="Sec. 10-99z"):
        section(PAGE, "Sec. 10-99z.", "Sec. 10-21b.")


def test_an_end_the_page_does_not_print_after_the_start_is_refused():
    with pytest.raises(ValueError, match="Sec. 10-99z"):
        section(PAGE, "Sec. 10-21a.", "Sec. 10-99z.")


def test_a_page_that_is_not_a_general_statutes_chapter_is_refused():
    """The titles page is a 200 that holds no section text; a cut of it would be a guess."""
    with pytest.raises(ValueError):
        section(b"<html><body><h1>General Statutes of Connecticut - Titles</h1><p>Title 10</p></body></html>",
                "Sec. 10-21a.", "Sec. 10-21b.")


def test_a_statute_entry_without_a_slice_has_no_reader():
    with pytest.raises(ValueError):
        states.to_text(PAGE, "html", "statute", jurisdiction="connecticut", host="www.cga.ct.gov")


SRC = {"id": "ct-statute-10-21a", "jurisdiction": "connecticut", "doc_type": "statute", "format": "html",
       "citation": "Conn. Gen. Stat. Sec. 10-21a", "title": "Accredited courses offered by employers",
       "slice": {"section_start": "Sec. 10-21a.", "section_end_before": "Sec. 10-21b."}}


def test_the_cut_is_the_cited_section_when_it_opens_on_that_number_and_prints_the_title():
    states.check_identity(SRC, section(PAGE, "Sec. 10-21a.", "Sec. 10-21b."))


def test_the_cut_of_another_section_is_not_the_cited_one():
    other = section(PAGE, "Sec. 10-20a.", "Sec. 10-20b.")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC, other)


def test_a_section_with_the_right_number_and_another_title_is_not_the_cited_one():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "Grants for something else"}, section(PAGE, "Sec. 10-21a.", "Sec. 10-21b."))


def test_a_citation_that_is_not_a_section_is_refused():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "citation": "Conn. Gen. Stat. chapter 164"}, section(PAGE, "Sec. 10-21a.", "Sec. 10-21b."))


def test_a_statute_prints_no_effective_date_and_no_edition_the_chapter_page_does_not_print():
    text = section(PAGE, "Sec. 10-21a.", "Sec. 10-21b.")
    assert states.effective_date(text, "statute", "connecticut") is None
    assert states.source_version(text, "statute", "connecticut", "html") == ""


def test_the_conversion_notes_say_what_the_page_is_and_what_was_left_out_of_the_cut():
    text = section(PAGE, "Sec. 10-21a.", "Sec. 10-21b.")
    notes = ingest.conversion_notes(SRC, "html", text)
    assert "General Statutes" in notes
    assert "Sec. 10-21a." in notes and "Sec. 10-21b." in notes
    assert "navigation" in notes


def test_the_conversion_notes_say_only_what_the_chapter_page_prints_about_its_edition():
    """The chapter page prints no edition of its own; its one dated note is about the 2026 Supplement."""
    notes = ingest.conversion_notes(SRC, "html", section(PAGE, "Sec. 10-21a.", "Sec. 10-21b."))
    assert "January 1, 2025" not in notes and "current edition" not in notes
    assert "2026 Supplement, revised to January 1, 2026" in notes


class FakeFetcher:
    def __init__(self):
        self.calls = []

    def snapshot(self, url, dest, refetch=False):
        self.calls.append(url)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(PAGE)
        return PAGE, True


def test_the_sections_of_one_chapter_share_one_request_and_each_keeps_a_snapshot(tmp_path):
    states.modules()["connecticut"]._plan_cache.clear()
    fetcher = FakeFetcher()
    snap = states.hook("connecticut", "snapshot")
    entries = [{**SRC, "id": f"ct-statute-x{n}", "url": URL} for n in range(3)]
    for e in entries:
        raw, fresh = snap(e, fetcher, tmp_path / f"{e['id']}.html", False)
        assert raw == PAGE and fresh
    assert fetcher.calls == [URL]
    assert all((tmp_path / f"{e['id']}.html").read_bytes() == PAGE for e in entries)
