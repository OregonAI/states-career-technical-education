"""Seam: src.states (to_text, check_identity) for Ohio's whole-PDF sources, read by the shared PDF reader. Fixture:
the one-page public-comment notice of the PY 2025-2026 state determined levels of performance, unchanged bytes
fetched 2026-12-04 through the corpus Fetcher from the Department's Perkins V State Plan page."""
from pathlib import Path

import pytest

from src import states

SDPL = (Path(__file__).resolve().parent.parent / "fixtures" / "ohio" / "sdpl-py-2025-2026.pdf").read_bytes()
SRC = {"id": "oh-perkins-sdpl-py-2025-2026", "jurisdiction": "ohio", "doc_type": "perkins_plan", "format": "pdf",
       "citation": "Ohio Perkins V State Plan, draft annual revisions to the State Determined Levels of Performance, "
                   "PY 2025-2026 (public comment notice, February 2025)",
       "title": "Public Comment for Annual Revisions to the State Determined Levels of Performance"}


def text():
    return states.to_text(SDPL, "pdf", "perkins_plan", jurisdiction="ohio", host="education.ohio.gov")


def test_the_notice_is_read_whole_with_its_levels_table_and_its_footer():
    t = text()
    assert t.splitlines()[:2] == ["Public Comment for Annual Revisions to the", "State Determined Levels of Performance"]
    assert "        1S1: Four-Year Graduation Rate                                                                  96.9%" in t.splitlines()
    assert "3P1: Non-Traditional Program Concentration" in t and "18.99%" in t
    assert t.rstrip().endswith("1 | Public Comment for Annual Revisions to the State Determined Levels of Performance | Feb. 2025")


def test_the_notice_is_the_cited_one_and_no_other_file_is_taken_for_it():
    states.check_identity(SRC, text(), "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "Career-Based Intervention Program Manual"}, text(), "pdf")
