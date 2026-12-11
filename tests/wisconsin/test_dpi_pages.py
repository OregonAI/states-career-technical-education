"""Seam: src.states (to_text, notes, source_version) for two DPI web pages (dpi.wi.gov/cte/equivalency and
/cte/work-based-learning), fetched 2026-11-19. Fixtures are unchanged bytes of each page from its <h1> to the end of a list
in the body (equivalency: the first list; work-based learning: the ordered list of six criteria), inside the page's
<main>, with the closing tags added."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "wisconsin"
EQUIV = (FIX / "dpi-equivalency-excerpt.html").read_bytes()
WBL = (FIX / "dpi-wbl-excerpt.html").read_bytes()


def page(raw):
    return states.to_text(raw, "html", "procedure", jurisdiction="wisconsin", slice_=None, host="dpi.wi.gov")


def test_the_page_is_its_title_then_its_body_one_line_per_block():
    lines = page(EQUIV).splitlines()
    assert lines[:3] == [
        "Career and Technical Education Equivalency Credit",
        "Equivalency Credit",
        "Equivalency credit is an option created by legislature and written into state statute (§ 118.33, Wis. Stats., "
        "and Chapter PI 18, Wis. Admin. Code) to expand opportunities for students to meet graduation requirements."]
    assert lines[-3].startswith("• Establish a committee to review the Career & Technical Education course(s)")
    assert "navigation" not in " ".join(lines).lower() and "Home" not in lines


def test_list_items_are_bullets_and_numbered_items_keep_their_numbers_with_nested_bullets_indented():
    lines = page(WBL).splitlines()
    numbered = [l for l in lines if l[:3] in ("1. ", "2. ", "3. ", "4. ", "5. ", "6. ")]
    assert len(numbered) == 6 and numbered[0].startswith("1. Involves sustained interactions, either paid or unpaid")
    assert "  • Sustained = minimum of 90 hours, can be rotated among employers and/or positions, employer is engaged throughout the experience. Can take place in one semester, an entire year, the summer, or even a six-week period." in lines


def test_a_picture_adds_no_text_and_the_page_without_a_title_is_refused():
    assert "hero_image" not in page(WBL)
    with pytest.raises(ValueError, match="<main>|h1|title"):
        page(b"<html><body><p>Access denied</p></body></html>")


def test_the_page_prints_its_revision_date_as_its_version():
    assert states.source_version(page(EQUIV), "procedure", "wisconsin", "html") == "This process was revised as of August 18, 2026"
    assert states.source_version(page(WBL), "procedure", "wisconsin", "html") == ""


def test_identity_is_the_seed_phrase_in_the_text():
    src = {"id": "wi-dpi-wbl-criteria", "jurisdiction": "wisconsin", "doc_type": "procedure", "format": "html",
           "title": "Work-Based Learning", "identity_text": "6 Criteria for Perkins V Work-Based Learning"}
    states.check_identity(src, page(WBL), "html")
    with pytest.raises(ValueError):
        states.check_identity({**src, "identity_text": "Student Teaching Placement"}, page(WBL), "html")


def test_the_conversion_notes_say_what_was_read_and_what_was_not():
    n = states.hook("wisconsin", "notes")({"doc_type": "procedure"}, "html", page(EQUIV))
    assert "<h1>" in n and "links" in n


# Fixtures below are shortened, hand-written markup shaped like the 2026-11-19 snapshot of dpi.wi.gov/cte/equivalency, not its bytes:
# sentences are cut short, the <a href="/m">Template</a> item is invented and the data-list-item-id values on most items are dropped.
# What is the snapshot's: an <li> holding only an <h2>, and <br>-separated lines inside a nested <li> (shared reader, owner decision 2026-12-11).
def _wrap(body):
    return ('<html><body><main><h1><span>Title</span></h1><div>' + body + '</div></main></body></html>').encode()


def test_a_list_item_that_holds_a_heading_still_opens_with_its_bullet():
    raw = _wrap('<ul><li data-list-item-id="e1"><h2>Agriculture Education Science:</h2></li><li><a href="/m">Template</a></li></ul>')
    assert page(raw).splitlines() == ["Title", "• Agriculture Education Science:", "• Template"]


def test_a_line_a_br_continues_inside_a_nested_list_item_is_indented_with_the_item():
    raw = _wrap('<ul><li>The approved equivalent course will be documented.&nbsp;<ul><li>This designation will be listed.<br>'
                '(ES) = equivalent for science<br>(EE)= equivalent for English</li></ul></li></ul>')
    assert page(raw).splitlines() == ["Title", "• The approved equivalent course will be documented.",
                                      "  • This designation will be listed.",
                                      "  (ES) = equivalent for science", "  (EE)= equivalent for English"]
