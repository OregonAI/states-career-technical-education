"""Seam: src.states (to_text) for the CTE site's page of Designated Career and Technical Schools
(cteincolorado.org/funding/cta/designated-career-and-technical-schools-dcts/), the list that 8 CCR 1504-2 section 2.10
makes the approved schools. The fixture is the page's <h1> and the unchanged post-content block down to the end of its
table (all 15 rows), from the bytes fetched on 2026-12-03 through the corpus Fetcher, in a bare html/body wrapper."""
from pathlib import Path

import pytest

from src import states

PAGE = (Path(__file__).resolve().parent.parent / "fixtures" / "colorado" / "dcts-excerpt.html").read_bytes()


def dcts(raw):
    return states.to_text(raw, "html", "procedure", jurisdiction="colorado", host="cteincolorado.org")


def test_the_page_is_its_title_the_quoted_definition_and_the_table_one_line_per_row():
    lines = dcts(PAGE).splitlines()
    assert lines[0] == "Designated Career and Technical Schools (DCTS)"
    assert lines[1].startswith("“A Designated Career and Technical School (DCTS) is a school whose school board")
    assert lines[2] == "— 8 CCR 1504-2 Rules for the Administration of CTA; Section 2.10"
    assert "School Name | District | Expiration Date" in lines
    assert "Boulder TEC | Boulder Valley RE 2 | June 30, 2030" in lines
    assert lines[-1] == "Warren Tech North | Jefferson County | June 30, 2030"
    assert sum(" | " in l for l in lines) == 16        # the header and 15 schools


def test_the_application_link_keeps_its_target_because_the_form_itself_is_not_in_the_text():
    assert ("Designated Career and Technical School (DCTS) Application "
            "[https://cteincolorado.org/designated-career-and-technical-schools-dcts/dcts_application_for_eligibility-2019/]"
            ) in dcts(PAGE).splitlines()


def test_a_page_with_no_table_is_refused():
    with pytest.raises(ValueError, match="no table"):
        dcts(PAGE.replace(b"<table", b"<div").replace(b"</table>", b"</div>"))
