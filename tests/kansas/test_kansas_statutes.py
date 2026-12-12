"""Seam: src.states (to_text, check_identity, effective_date) for the Revisor of Statutes' pages of the Kansas Statutes
Annotated (www.ksrevisor.gov/statutes/chapters/chNN/NNN_AAA_SSSS.html). Fixtures in tests/fixtures/kansas/ are the
unchanged bytes fetched 2026-12-04 through the corpus Fetcher: K.S.A. 74-32,410 (one paragraph with a Source and a
Cross References note), 72-3819 (nine paragraphs), 74-32,452 (an article sub-heading above the section; thirty-two
paragraphs; the section number is printed on its own lines) and 71-1801 (one sentence)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "kansas"
ONE = (FIX / "ksa-74-32-410.html").read_bytes()
LONG = (FIX / "ksa-72-3819.html").read_bytes()
SUBHEAD = (FIX / "ksa-74-32-452.html").read_bytes()
SHORT = (FIX / "ksa-71-1801.html").read_bytes()


def statute(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="kansas", host="www.ksrevisor.gov")


def src(cite, title, raw_title=None):
    return {"id": "ks-x", "jurisdiction": "kansas", "doc_type": "statute", "citation": cite, "title": title}


def test_a_section_is_its_number_and_caption_on_one_line_then_one_line_per_paragraph():
    lines = statute(ONE).splitlines()
    assert lines[0] == "74-32,410. Allocation and distribution of state and federal funds."
    assert lines[1].startswith("The state board shall be responsible for the allocation and distribution")
    assert lines[1].endswith("shall be deposited in the state treasury.")
    assert lines[2:] == ["History: L. 1969, ch. 318, \u00a7 5; L. 1978, ch. 278, \u00a7 8; L. 1986, ch. 267, \u00a7 5; "
                         "L. 1987, ch. 271, \u00a7 1; L. 2009, ch. 24, \u00a7 7; L. 2011, ch. 97, \u00a7 25; July 1.",
                         "Source or Prior Law: 72-4415.",
                         "Cross References to Related Sections: Deposit of federal funds in state treasury, see 75-3734."]


def test_the_pages_navigation_and_side_bars_are_not_part_of_the_section():
    text = statute(ONE)
    assert "Previous" not in text and "LEGISLATIVE COORDINATING COUNCIL" not in text and "Print" not in text


def test_a_section_with_many_paragraphs_keeps_each_on_its_own_line_in_order():
    lines = statute(LONG).splitlines()
    assert lines[0] == "72-3819. Career technical education incentive program."
    assert lines[1] == "(a) The state board of regents shall establish the career technical education incentive program."
    assert lines[2].startswith("(b) (1) Each school year, to the extent there are sufficient moneys appropriated")
    assert any(l.startswith("History:") for l in lines)


def test_the_number_printed_on_its_own_lines_and_the_article_sub_heading_above_the_section():
    lines = statute(SUBHEAD).splitlines()
    assert lines[0] == "74-32,452. Governing body; powers and duties."
    assert "TECHNICAL COLLEGES" not in lines                 # the article's heading, printed above this section


def test_a_page_with_no_section_is_refused():
    with pytest.raises(ValueError, match="no section"):
        statute(b"<html><body><div id='print'><p>Page not found</p></div></body></html>")
    with pytest.raises(ValueError, match="no section"):
        statute(b"<html><body>The firewall blocked this request.</body></html>")


def test_a_page_is_the_cited_section_when_it_prints_that_number_and_caption():
    states.check_identity(src("K.S.A. 74-32,410", "K.S.A. 74-32,410. Allocation and distribution of state and federal funds"),
                          statute(ONE), "html")
    states.check_identity(src("K.S.A. 72-3819", "K.S.A. 72-3819. Career technical education incentive program"),
                          statute(LONG), "html")


def test_a_section_that_is_another_is_not_the_cited_instrument():
    with pytest.raises(ValueError, match="not K.S.A. 74-32,411"):
        states.check_identity(src("K.S.A. 74-32,411", "K.S.A. 74-32,411. Allocation and distribution of state and federal funds"),
                              statute(ONE), "html")
    with pytest.raises(ValueError, match="not K.S.A. 74-32,41:"):          # 74-32,41 is not 74-32,410
        states.check_identity(src("K.S.A. 74-32,41", "K.S.A. 74-32,41. Allocation"), statute(ONE), "html")


def test_the_caption_must_be_the_printed_caption():
    with pytest.raises(ValueError, match="caption"):
        states.check_identity(src("K.S.A. 74-32,410", "K.S.A. 74-32,410. Powers of the state board"), statute(ONE), "html")


def test_a_statute_gets_no_effective_date():
    assert states.effective_date(statute(SHORT), "statute", "kansas") is None


def test_a_paragraph_is_read_by_the_tree_reader_so_a_greater_than_sign_in_an_attribute_is_not_text():
    """#116 item 2: the paragraph flattener is `html_reader`, not a tag-stripping regex (which ends a tag at the `>` inside
    an attribute value and keeps the rest of the tag as words)."""
    marked = ONE.replace(b"The state board shall be", b'The <a title="a>b">state</a> board shall be', 1)
    assert marked != ONE
    assert statute(marked) == statute(ONE)
