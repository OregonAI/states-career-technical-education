"""Seam: src.states.to_text, check_identity and the conversion notes for one section of the School Code (105 ILCS 5/) cut
from an Article page of the Illinois Compiled Statutes on www.ilga.gov. The fixtures are real bytes fetched 2026-12-05
through the corpus Fetcher from the Article pages printed on the School Code's article list
(https://www.ilga.gov/legislation/ILCS/details?...&ActID=1005&ChapterID=17...: Article 2 is 997 KB, Article 10 1.4 MB,
Article 27 458 KB): the page head and a few consecutive sections of each (2-3.209 to 2-3.211; 10-19, 10-19.05, 10-19.1;
27-610, 27-615, the heading before 27-705, and 27-705), cut out unchanged."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "illinois"
ART2 = (FIX / "ilcs-school-code-art2-excerpt.html").read_bytes()
ART10 = (FIX / "ilcs-school-code-art10-excerpt.html").read_bytes()
ART27 = (FIX / "ilcs-school-code-art27-excerpt.html").read_bytes()


def section(raw, start, end):
    return states.to_text(raw, "html", "statute", jurisdiction="illinois", host="www.ilga.gov",
                          slice_={"section_start": start, "section_end_before": end})


def test_a_section_is_the_lines_from_its_own_heading_to_the_next_sections_heading():
    lines = section(ART2, "(105 ILCS 5/2-3.210)", "(105 ILCS 5/2-3.211)").splitlines()
    assert lines[0] == "(105 ILCS 5/2-3.210)"
    assert lines[1].startswith("Sec. 2-3.210. Career and technical education opportunity list. By July 1, 2026, the State Board "
                               "of Education shall provide a form, posted publicly on its website")
    assert lines[2].startswith("By July 1, 2027 and by July 1 each year thereafter, the State Board of Education shall compile")
    assert lines[-1] == "(Source: P.A. 104-249, eff. 1-1-26; 104-852, eff. 8-21-26.)"
    assert len(lines) == 4        # the heading, two paragraphs and the source line


def test_the_next_sections_heading_and_the_pages_chrome_are_not_in_the_cut():
    text = section(ART2, "(105 ILCS 5/2-3.210)", "(105 ILCS 5/2-3.211)")
    assert "2-3.211" not in text and "School district" not in text
    assert "Select Language" not in text and "Afrikaans" not in text


def test_a_renumbered_section_keeps_its_was_note_and_the_heading_before_the_next_part_is_not_its_text():
    text = section(ART27, "(105 ILCS 5/27-610)", "(105 ILCS 5/27-615)")
    assert text.splitlines()[0] == "(105 ILCS 5/27-610) (was 105 ILCS 5/27-22.05)"
    assert "a related vocational or technical education course" in text
    assert text.splitlines()[-1] == "(Source: P.A. 104-391, eff. 8-15-25.)"
    # a `prec.` heading row (`PHYSICAL EDUCATION`) stands between two sections and belongs to neither
    last = section(ART27, "(105 ILCS 5/27-615)", "(105 ILCS 5/prec. Sec. 27-705 heading)")
    assert "PHYSICAL EDUCATION" not in last


def test_a_wrapped_line_is_joined_to_the_line_it_continues():
    """The page prints a wrapped subparagraph as a row for its first line and a second row, in a table whose first cell is
    blank, for the rest: they are one paragraph."""
    text = section(ART10, "(105 ILCS 5/10-19.05)", "(105 ILCS 5/10-19.1)")
    assert "\n | " not in text and not any(l.startswith("|") or l.startswith(" |") for l in text.splitlines())
    assert "(2.5) Participation in any work-based learning experience, including supervised agricultural experiences, in which" in text
    assert "(3) Participation in a youth apprenticeship, as jointly defined in rules of the State Board of Education" in text


TABLE = '<table align="center" border="0" cellspacing="0" cellpadding="0" width="500">'


def test_every_word_the_section_prints_is_kept_in_order():
    """Independent of the reader: the words of the section's own table in the fixture's bytes, tags removed, against the
    words of the cut."""
    import re
    raw = ART2.decode("utf-8")
    i = raw.index("(105 ILCS 5/2-3.210)")
    start = raw.rfind(TABLE, 0, i)
    stop = raw.index(TABLE, i)
    words = re.sub(r"<[^>]+>", " ", raw[start:stop]).replace("&nbsp;", " ").split()
    assert section(ART2, "(105 ILCS 5/2-3.210)", "(105 ILCS 5/2-3.211)").split() == words


def test_a_start_the_page_does_not_print_is_refused():
    with pytest.raises(ValueError, match="2-3.999"):
        section(ART2, "(105 ILCS 5/2-3.999)", "(105 ILCS 5/2-3.211)")


def test_a_start_that_opens_two_sections_is_refused():
    """A page that prints a heading twice (one text per version) must not be cut by guess."""
    raw = ART2.decode("utf-8")
    i = raw.index("(105 ILCS 5/2-3.210)")
    start, stop = raw.rfind(TABLE, 0, i), raw.index(TABLE, i)
    twice = (raw[:stop] + raw[start:stop] + raw[stop:]).encode("utf-8")
    with pytest.raises(ValueError, match="begins 2 lines"):
        section(twice, "(105 ILCS 5/2-3.210)", "(105 ILCS 5/2-3.211)")


def test_an_end_the_page_does_not_print_after_the_start_is_refused():
    with pytest.raises(ValueError, match="2-3.999"):
        section(ART2, "(105 ILCS 5/2-3.210)", "(105 ILCS 5/2-3.999)")


def test_a_page_that_is_not_an_ilcs_article_page_is_refused():
    with pytest.raises(ValueError, match="Illinois Compiled Statutes"):
        section(b"<html><body><h1>404</h1><p>Page not found</p></body></html>", "(105 ILCS 5/2-3.210)", "(105 ILCS 5/2-3.211)")


SRC = {"id": "il-school-code-2-3-210", "jurisdiction": "illinois", "doc_type": "statute", "format": "html",
       "citation": "105 ILCS 5/2-3.210", "title": "Career and technical education opportunity list",
       "url": "https://www.ilga.gov/legislation/ILCS/details?ActID=1005&ChapterID=17&SeqStart=14200000&SeqEnd=40374609",
       "slice": {"section_start": "(105 ILCS 5/2-3.210)", "section_end_before": "(105 ILCS 5/2-3.211)"}}


def test_the_cut_is_the_cited_section_when_it_opens_on_that_citation_and_prints_the_title():
    states.check_identity(SRC, section(ART2, "(105 ILCS 5/2-3.210)", "(105 ILCS 5/2-3.211)"))


def test_the_cut_of_another_section_is_not_the_cited_one():
    other = section(ART2, "(105 ILCS 5/2-3.209)", "(105 ILCS 5/2-3.210)")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC, other)


def test_a_section_with_the_right_number_and_another_title_is_not_the_cited_one():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "Something else"}, section(ART2, "(105 ILCS 5/2-3.210)", "(105 ILCS 5/2-3.211)"))


def test_the_conversion_notes_say_what_the_page_is_and_how_the_cut_was_made():
    notes = ingest.conversion_notes(SRC, "html", section(ART2, "(105 ILCS 5/2-3.210)", "(105 ILCS 5/2-3.211)"))
    assert "Illinois Compiled Statutes" in notes and "www.ilga.gov" in notes
    assert "(105 ILCS 5/2-3.210)" in notes and "(105 ILCS 5/2-3.211)" in notes
    assert "Public Act" not in notes                      # the Public Act reader's notes are not this page's


def test_a_statute_section_prints_no_effective_date_through_the_shared_reader():
    text = section(ART2, "(105 ILCS 5/2-3.210)", "(105 ILCS 5/2-3.211)")
    assert states.effective_date(text, "statute", "illinois") is None


def test_the_conversion_notes_of_a_section_do_not_describe_a_pdf_cut():
    """`extra_notes` describes the Perkins plan's PDF slices; a statute slice of an HTML page must not inherit it."""
    notes = ingest.conversion_notes(SRC, "html", section(ART2, "(105 ILCS 5/2-3.210)", "(105 ILCS 5/2-3.211)"))
    assert "ISBE posts" not in notes and "PDF" not in notes and "federal Plan Guide" not in notes
