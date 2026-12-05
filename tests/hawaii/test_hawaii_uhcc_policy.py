"""Seam: src.states (to_text, check_identity, effective_date) for a UHCC policy page. The fixture
tests/fixtures/hawaii/uhcc-policy-5-203.html is the page of UHCC Policy 5.203 fetched 2026-12-04 through the corpus
Fetcher, unchanged bytes."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "hawaii"
PAGE = (FIX / "uhcc-policy-5-203.html").read_bytes()


def read(raw=PAGE):
    return states.to_text(raw, "html", "policy", jurisdiction="hawaii", slice_=None, host="uhcc.hawaii.edu")


def test_the_policy_is_the_page_s_heading_and_body_without_the_menus_and_footer():
    lines = read().splitlines()
    assert lines[0] == "5.203 - Program Credentials: Degree and Certificates"
    assert "Effective Date: November 2017" in lines
    assert not any("Open menu" in l or "Accreditation" in l for l in lines)       # the site's menu
    assert lines[-1] == "No Exhibits and Appendices found"


def test_nested_ordered_lists_keep_their_numbering():
    lines = read().splitlines()
    assert "  A. Responsibility for planning, design, and establishment of programs leading to degrees and certificates resides within each college. It is the responsibility of each Chancellor to:" in lines
    assert any(l.startswith("    1. Assure that each new degree or certificate program complies") for l in lines)
    assert any(l.startswith("      a. Two-year college transfer and General Education programs;") or
               l.startswith("    a. Two-year college transfer and General Education programs;") for l in lines)


def test_a_page_without_the_policy_heading_is_refused():
    with pytest.raises(ValueError, match="no policy heading"):
        read(b"<html><body><main><p>Page not found</p></main></body></html>")


def test_the_version_is_the_effective_and_review_dates_the_page_prints_as_printed():
    assert states.source_version(read(), "policy", "hawaii", "html") == \
        "Effective Date: November 2017; Review Date: February 2021"


def test_a_month_and_year_is_not_turned_into_an_effective_date_the_page_does_not_print():
    assert states.effective_date(read(), "policy", "hawaii") is None


def test_the_conversion_notes_describe_how_the_page_was_read():
    entry = {"id": "hi-uhcc-policy-5-203", "jurisdiction": "hawaii", "doc_type": "policy", "format": "html"}
    note = states.hook("hawaii", "notes")(entry, "html", read())
    assert "<main>" in note and "list marker" in note


def test_a_list_whose_css_class_is_parenthesised_prints_its_markers_in_parentheses():
    lines = read().splitlines()
    assert any(l.strip().startswith("(a) Courses that meet") for l in lines)
    assert not any(l.strip().startswith("a. Courses that meet UH baccalaureate") for l in lines)


def test_a_line_that_goes_on_after_a_br_inside_a_list_item_is_indented_as_the_item_is():
    """Item III.A.2 prints `... University Council of Chancellors,<br/> Council of Chief Academic Officers (CCAO) ...`: the
    second line is still the item, so it is written at the item's indent (the page's own reader wrote it flush left)."""
    lines = read().splitlines()
    at = next(i for i, l in enumerate(lines) if l.startswith("    2. Facilitate communication within the UHCC system"))
    assert lines[at].endswith("University Council of Chancellors,")
    assert lines[at + 1].startswith("    Council of Chief Academic Officers (CCAO), and UHCC Vice Chancellors")


def test_an_ordered_list_in_the_policy_body_with_no_class_the_reader_knows_keeps_the_marker_the_type_attribute_gives():
    raw = (b"<html><body><main><h2 class='text-gold-600'>1 Policy</h2><ol type='I'><li>First</li></ol>"
           b"<ul><li>Bullet</li></ul></main></body></html>")
    assert read(raw).splitlines() == ["1 Policy", "I. First", "- Bullet"]


def test_the_conversion_note_names_the_markers_the_reader_writes():
    """A list item opens with `I.`, `A.`, `1.`, `a.`, `(a)` (the stylesheet's `paren-*` lists) or `- ` (a bullet)."""
    entry = {"id": "hi-uhcc-policy-5-203", "jurisdiction": "hawaii", "doc_type": "policy", "format": "html"}
    note = states.hook("hawaii", "notes")(entry, "html", read())
    assert "(a)" in note and "`- `" in note
