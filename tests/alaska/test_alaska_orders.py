"""Seam: src.states (to_text, check_identity, effective_date) for the Governor's administrative order pages
(gov.alaska.gov/admin-orders/). The fixture in tests/fixtures/alaska/ is the unchanged excerpt of the bytes fetched
2026-11-20 through the corpus Fetcher for Administrative Order No. 96: from the page's title block to the end of its
content block (the page is 217,000 bytes of menus, scripts and a sidebar list of governors)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "alaska"
ORDER = (FIX / "ao-96-excerpt.html").read_bytes()
SRC = {"id": "ak-ao-96", "jurisdiction": "alaska", "doc_type": "executive_order",
       "citation": "Administrative Order No. 96 (Governor Steve Cowper, May 13, 1987)",
       "title": "Administrative Order No. 96", "identity_text": "Administrative Order No. 96"}


def order(raw):
    return states.to_text(raw, "html", "executive_order", jurisdiction="alaska", host="gov.alaska.gov")


def test_an_order_page_is_its_title_and_its_paragraphs_one_line_each():
    lines = order(ORDER).splitlines()
    assert lines[0] == "Administrative Order No. 96"
    assert lines[1].startswith("Under the authority of Article III, Sections 1 and 24 of the Alaska Constitution")
    assert "This order takes effect on May 13, 1987." in lines
    assert lines[-4:] == ["DATED at Juneau, Alaska, this 13 day of May,1987.", "By: S/S Steve Cowper",
                          "Steve Cowper", "Governor of the State of Alaska"]


def test_the_page_around_the_order_is_not_read():
    page = b'<html><nav>Menu</nav>' + ORDER + b'<div class="et_pb_column et_pb_column_1_3"><h4>ADMIN ORDERS BY GOVERNOR</h4></div>'
    text = order(page)
    assert "ADMIN ORDERS" not in text and "Menu" not in text
    assert text == order(ORDER)


def test_a_page_with_no_title_block_is_refused():
    with pytest.raises(ValueError, match="no title"):
        order(b"<html><body>Access denied</body></html>")


def test_the_order_is_the_cited_order_when_its_title_is_the_seed_title():
    states.check_identity(SRC, order(ORDER), "html")


def test_another_order_is_not_the_cited_order():
    with pytest.raises(ValueError, match="not Administrative Order No. 9"):
        states.check_identity({**SRC, "title": "Administrative Order No. 9", "identity_text": "Administrative Order No. 9"},
                              order(ORDER), "html")


def test_the_effective_date_is_the_one_the_order_says_it_takes_effect():
    assert states.effective_date(order(ORDER), "executive_order", "alaska") == "1987-05-13"


def test_an_order_that_names_no_date_of_effect_has_none():
    assert states.effective_date("Administrative Order No. 1\nDATED at Juneau, May 13, 1987.\n",
                                 "executive_order", "alaska") is None


def test_a_paragraph_is_read_by_the_tree_reader_so_a_greater_than_sign_in_an_attribute_is_not_text():
    """#116 item 2: the order's paragraphs are read by `html_reader`, not by a tag-stripping regex (which ends a tag at the
    `>` inside an attribute value and keeps the rest of the tag as words)."""
    marked = ORDER.replace(b"Under the authority of", b'<a title="a>b">Under</a> the authority of', 1)
    assert marked != ORDER
    assert order(marked) == order(ORDER)
