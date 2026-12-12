"""Seam: src.states (to_text, check_identity) for DEED's Complete TSAs List (education.alaska.gov/tls/cte/perkins/Public/TsaList),
an HTML table of about 550 rows. The fixture in tests/fixtures/alaska/ is the unchanged form and table of the bytes
fetched 2026-11-20 through the corpus Fetcher, with all but the first three and the last row removed."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "alaska"
PAGE = (FIX / "tsa-list-excerpt.html").read_bytes()
SRC = {"id": "ak-deed-tsa-list", "jurisdiction": "alaska", "doc_type": "procedure", "citation": "DEED CTE Portal, Complete TSAs List",
       "title": "Complete TSAs List"}


def tsa(raw):
    return states.to_text(raw, "html", "procedure", jurisdiction="alaska", host="education.alaska.gov")


def test_the_table_is_one_line_per_row_with_cells_joined_and_the_link_target_kept():
    assert tsa(PAGE).splitlines() == [
        "Complete TSAs List",
        "Cluster | EED Cert Code | Certification Title | Organization | URL (to view full URL download TSAs file)",
        "B, Q, M | B026 | NECC: National Emergency Communications Certification | 9-1-1 Professional Pride Inc. | "
        "URL (link opens a new page) [http://www.911trainer.com/catalog/hs-college/9-1-1-reality-basic-curriculum-certification]",
        "D, E | D016 | Adobe After Effects | Adobe | URL (link opens a new page) [https://www.adobe.com/products/aftereffects.html]",
        "D, E | D011 | Adobe Animate | Adobe | URL (link opens a new page) [https://certifiedprofessional.adobe.com/animate]",
        "Q | Q104 | Maintenance Certificate Program (MCP) | Yamaha | URL (link opens a new page) "
        "[https://www.alaskasafetyalliance.org/yamaha-maintenance-certification-program-mcp/]"]


def test_a_page_with_no_table_is_refused():
    with pytest.raises(ValueError, match="no TSA table"):
        tsa(b"<html><body>Log On</body></html>")


def test_a_row_that_is_not_five_cells_is_refused():
    with pytest.raises(ValueError, match="4 cells, not 5"):
        tsa(PAGE.replace(b"<td>B026</td>", b""))


def test_the_page_is_the_cited_list_when_it_prints_the_title():
    states.check_identity(SRC, tsa(PAGE), "html")


def test_a_page_that_is_not_the_list_is_not_the_cited_instrument():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "Complete TSAs List (2030)"}, tsa(PAGE), "html")


def test_a_cell_is_read_by_the_tree_reader_so_a_greater_than_sign_in_an_attribute_is_not_text():
    """#116 item 2: a cell's words come from `html_reader`, not a tag-stripping regex (which ends a tag at the `>` inside
    an attribute value and keeps the rest of the tag as words)."""
    marked = PAGE.replace(b"NECC: National Emergency", b'<span title="a>b">NECC:</span> National Emergency', 1)
    assert marked != PAGE
    assert tsa(marked) == tsa(PAGE)
