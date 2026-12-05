"""Seam: src.states.to_text, check_identity and the conversion notes for a Public Act page on www.ilga.gov. The fixtures
are real bytes fetched 2026-12-04 through the corpus Fetcher: https://www.ilga.gov/Legislation/PublicActs/View/104-0249
(an act that adds one new Section to the School Code; every word of it is underlined) and .../104-0250 (an act that
changes Section 10-19.05; the page strikes through the words the act deletes and underlines the words it adds)."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "illinois"
PA_249 = (FIX / "public-act-104-0249.html").read_bytes()
PA_250 = (FIX / "public-act-104-0250.html").read_bytes()
SRC = {"id": "il-pa-104-0249", "jurisdiction": "illinois", "doc_type": "statute", "format": "html",
       "citation": "Public Act 104-0249", "title": "Public Act 104-0249",
       "url": "https://www.ilga.gov/Legislation/PublicActs/View/104-0249"}


def act(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="illinois", host="www.ilga.gov")


def test_an_act_is_the_pages_enrolled_text_one_line_per_printed_line_without_the_sites_menus():
    lines = act(PA_249).splitlines()
    assert lines[:4] == ["Public Act 104-0249", "HB2801 Enrolled | LRB104 08192 LNS 18242 b", "AN ACT concerning education.",
                         "Be it enacted by the People of the State of Illinois,"]
    assert "Select Language" not in "\n".join(lines) and "Afrikaans" not in "\n".join(lines)
    assert lines[-2] == "fell."


def test_words_the_page_sets_in_separate_elements_keep_the_space_between_them():
    text = act(PA_249)
    assert "Section 5. The School Code is amended by adding Section" in text
    assert "Sec. 2-3.206. Career and technical education opportunity" in text
    assert "list. By July 1, 2026, the State Board of Education shall" in text


def test_the_pages_effective_date_field_follows_the_act_as_the_last_line():
    assert act(PA_249).splitlines()[-1] == "Effective Date: 1/1/2026"


def test_the_acts_lines_are_not_repeated_by_the_tables_that_hold_them():
    lines = act(PA_249).splitlines()
    assert len(lines) == len(set(lines)) and lines.count("fell.") == 1


def test_an_act_that_strikes_words_through_is_refused_because_plain_text_would_keep_the_deleted_words():
    """Public Act 104-0250 prints `<strike>directed</strike>` after `<u>approved</u>`: a plain-text reading says
    'approved directed by an educator', which is not the law the act enacts."""
    with pytest.raises(ValueError, match="strike"):
        act(PA_250)


def test_a_page_with_no_act_table_is_refused():
    with pytest.raises(ValueError, match="Public Act"):
        act(b"<html><body><h1>404</h1><p>Page not found</p></body></html>")


def test_the_cut_is_the_cited_act_and_no_other():
    states.check_identity(SRC, act(PA_249))
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "citation": "Public Act 104-0250", "title": "Public Act 104-0250"}, act(PA_249))


def test_the_conversion_notes_say_what_is_not_transcribed_and_where_the_effective_date_comes_from():
    notes = ingest.conversion_notes(SRC, "html", act(PA_249))
    assert "underlin" in notes and "not transcribed" in notes
    assert "Effective Date" in notes and "not part of the enrolled text" in notes


def test_the_notes_claim_nothing_about_the_acts_sections_and_name_the_field_that_is_empty():
    """The hook serves every Public Act page, so it may not say what only one act is (that its words are one new Section)."""
    notes = ingest.conversion_notes(SRC, "html", act(PA_249))
    assert "one new Section" not in notes and "its one" not in notes
    assert "the document's effective_date is empty" in notes and "Effective Date: 1/1/2026" in notes


def test_a_statute_prints_no_effective_date_through_the_shared_reader():
    assert states.effective_date(act(PA_249), "statute", "illinois") is None
