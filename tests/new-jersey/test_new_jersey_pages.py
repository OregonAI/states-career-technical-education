"""Seam: src.states (to_text, check_identity, notes) for NJDOE's web pages: the Career and Technical Education
Endorsement Crosswalk and the Approved Teaching Experience Substitutes list (Office of Certification), the CTE Program of
Study page and the CTE-DMS overview (Office of Career Readiness).

The fixtures in tests/fixtures/new-jersey/ are those four pages, and the rules index (current-rules-index.html, a
different kind of page), as the corpus Fetcher returned them on 2026-12-04, unchanged bytes."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "new-jersey"
CROSSWALK = (FIX / "cte-endorsement-crosswalk.html").read_bytes()
SUBSTITUTES = (FIX / "approved-teaching-experience-substitutes.html").read_bytes()
PROGRAM = (FIX / "secondary-programs-of-study.html").read_bytes()
DMS = (FIX / "cte-dms-overview.html").read_bytes()
RULES_INDEX = (FIX / "current-rules-index.html").read_bytes()


def page(raw):
    return states.to_text(raw, "html", "procedure", jurisdiction="new-jersey", slice_=None, host="www.nj.gov")


def test_a_page_is_its_title_and_content_column_not_the_menus_or_the_footer():
    lines = page(CROSSWALK).splitlines()
    assert lines[0] == "Career and Technical Education Endorsement Crosswalk"
    assert any(l.startswith("This webpage provides the career and technical education (CTE) endorsement chart") for l in lines)
    text = "\n".join(lines)
    assert "Skip to Content" not in text and "Official Site of The State of New Jersey" not in text
    assert "Privacy Notice" not in text


def test_a_table_row_is_one_line_with_its_cells_joined():
    lines = page(CROSSWALK).splitlines()
    assert "Current Endorsement Title and Code | Previous Endorsement Title and Code" in lines
    assert "Agriculture: 2501 | No Change" in lines
    assert any(l.startswith("Horticulture: 2510 | - Greenhouse Management: 2506 - Horticulture: 2608") for l in lines)


def test_a_list_inside_a_table_cell_is_kept_whole():
    text = page(SUBSTITUTES)
    assert ("Teaching at college, university, or accredited private career school - Full-time Teaching at a public or "
            "private school institution - Health Occupations Trainer or Faculty (Nursing, Emergency Medical Technician "
            "(EMT), etc.) - Apprenticeship Trainer - Military Trainer (Officer) | One year of full-time experience "
            "(2,000 hours)") in text


def test_the_pages_own_last_updated_line_follows_the_content_and_is_its_version():
    text = page(PROGRAM)
    assert text.splitlines()[-1] == "Page Last Updated: 06/16/2026"
    assert states.source_version(text, "procedure", jurisdiction="new-jersey", fmt="html") == "Page Last Updated: 06/16/2026"
    assert "Page Last Updated" not in page(CROSSWALK)
    assert states.source_version(page(CROSSWALK), "procedure", jurisdiction="new-jersey", fmt="html") == ""


def test_a_page_without_a_content_column_is_refused():
    with pytest.raises(ValueError, match="no content column"):
        page(b"<html><body><h1>Access Denied</h1><p>Request blocked.</p></body></html>")


def src(title):
    return {"id": "nj-x", "jurisdiction": "new-jersey", "doc_type": "procedure", "title": title,
            "citation": "NJDOE page", "format": "html"}


def test_a_page_that_opens_on_the_cited_title_is_the_cited_instrument_and_another_page_is_refused():
    states.check_identity(src("Career and Technical Education Endorsement Crosswalk"), page(CROSSWALK))
    states.check_identity(src("Career and Technical Education – Data Management System (CTE-DMS) Overview"), page(DMS))
    with pytest.raises(ValueError, match="is not the cited instrument"):
        states.check_identity(src("Approved Teaching Experience Substitutes"), page(CROSSWALK))
    # the title in the body is not enough: the page must open on it (a landing page may mention another page's title)
    with pytest.raises(ValueError, match="is not the cited instrument"):
        states.check_identity(src("Career and Technical Education (CTE) endorsement chart"), page(CROSSWALK))


def test_the_conversion_note_says_which_part_of_the_page_was_read():
    note = states.hook("new-jersey", "notes")(src("x"), "html", page(CROSSWALK))
    assert "content column" in note and "menus" in note
