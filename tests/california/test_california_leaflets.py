"""Seam: src.states.to_text for California's html sources (the Commission on Teacher Credentialing's leaflets),
through the public hook the ingester calls. Fixtures are the bytes the Fetcher returned on 2026-12-03."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "california"


def leaflet(name="ctc-cl-888.html"):
    return states.to_text((FIX / name).read_bytes(), "html", "policy", jurisdiction="california",
                          host="www.ctc.ca.gov")


def test_a_leaflet_starts_at_its_page_title_and_leaves_out_the_site_furniture():
    lines = leaflet().splitlines()
    assert lines[0] == "Designated Subjects (CL-888)"
    text = "\n".join(lines)
    assert "Skip to" not in text and "Get Involved" not in text and "651 Bannon Street" not in text


def test_list_items_are_one_line_each_numbered_in_an_ordered_list_dashed_in_a_bulleted_one_and_indented_when_nested():
    lines = leaflet().splitlines()
    i = lines.index("Requirements for the Three-Year Preliminary Credential")
    assert lines[i + 1].startswith("Individuals must satisfy all of the following requirements:")
    assert lines[i + 2].startswith("1. Three years of work experience directly related to each industry sector")
    assert lines[i + 3] == "2. High school diploma requirement by one of the following methods:"
    assert lines[i + 4] == "  1. Possess a high school diploma"
    assert lines[i + 6] == "  3. Possess the foreign equivalent of a high school diploma"
    assert lines[i + 7].startswith("3. Verification, signed by the Commission-approved program sponsor")
    assert "- Agriculture and Natural Resources" in lines


def test_a_table_row_is_one_line_with_its_cells_joined_by_a_bar():
    lines = leaflet().splitlines()
    assert ("National Board Certification in Career and Technical Education Specialty Areas"
            " | Corresponding CTC Industry Sector(s)") in lines
    assert ("Business, Marketing, Information Management, and Entrepreneurship | Business and Finance; "
            "Information and Communication Technologies; Marketing, Sales, and Services") in lines


def test_a_bot_challenge_page_is_refused_not_committed_as_an_empty_leaflet():
    with pytest.raises(ValueError, match="not a leaflet"):
        states.to_text((FIX / "radware-captcha.html").read_bytes(), "html", "policy",
                       jurisdiction="california", host="www.ctc.ca.gov")


def test_a_leaflet_ends_with_the_last_updated_line_the_page_prints():
    lines = leaflet().splitlines()
    assert lines[-1] == "Last Updated: Oct 16, 2026 @ 8:52 am"


def test_a_line_break_inside_a_paragraph_is_a_space_not_nothing():
    text = leaflet()
    assert "under the new program standards" in text            # `new<br />program` in the page
    assert "Reference: California Education Code, Sections 44260 and 44260.1;" in text   # `Reference:<br />California`
    assert "newprogram" not in text and "Reference:California" not in text


def test_a_page_from_a_host_other_than_the_commissions_is_refused_not_read_as_a_leaflet():
    with pytest.raises(ValueError, match="no to_text"):
        states.to_text((FIX / "ctc-cl-888.html").read_bytes(), "html", "policy",
                       jurisdiction="california", host="www.cde.ca.gov")
