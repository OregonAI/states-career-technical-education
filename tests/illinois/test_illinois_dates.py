"""Seam: src.states.source_version and src.ingest.conversion_notes for Illinois' PDFs, which print an edition label
('Updated 8/6/24', 'June 2025') and not an effective date. The texts are the committed snapshots, derived from the bytes
ISBE served on 2026-12-04; the expected labels are what those files print, read by eye in the review."""
from pathlib import Path

import pytest
import yaml

from src import ingest, states

ROOT = Path(__file__).resolve().parent.parent.parent
SNAP = ROOT / "_meta" / "snapshots"
SOURCES = {s["id"]: s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "illinois.yml").read_text(encoding="utf-8"))["sources"]}


def text(sid):
    return (SNAP / f"{sid}.txt").read_text(encoding="utf-8")


def version(sid):
    return states.source_version(text(sid), SOURCES[sid]["doc_type"], "illinois", "pdf")


@pytest.mark.parametrize("sid, printed", [
    ("il-isbe-cte-licensing-guidance", "Updated 8/6/24"),
    ("il-isbe-program-of-study-submission-faq", "Updated 8/28/2023"),
    ("il-isbe-matrix-sy25-marketing", "Updated 4/25/2024"),
    ("il-isbe-work-based-learning-manual", "June 2025"),
    ("il-isbe-teacher-of-record-workplace-experience", "May 2026"),
    ("il-iccb-program-approval-manual", "July 2023"),
    ("il-isbe-irc-running-list", "July 2023"),
    ("il-perkins-plan-app-k", "January 2022"),
    ("il-perkins-plan-cover", "July 1, 2024-June 30, 2028"),
])
def test_a_file_that_prints_its_edition_gets_it_as_printed(sid, printed):
    assert version(sid) == printed


@pytest.mark.parametrize("sid", ["il-isbe-program-of-study-expectations-tool", "il-isbe-cte-program-alignment-sy25",
                                 "il-perkins-plan-b"])
def test_a_file_that_prints_no_edition_gets_none(sid):
    assert version(sid) == ""


def test_the_matrix_whose_file_prints_an_earlier_program_year_says_so_in_its_notes():
    sid = "il-isbe-matrix-sy25-family-human-services"
    notes = ingest.conversion_notes(SOURCES[sid], "pdf", text(sid))
    assert "prints the 2023-2024 program year" in notes


def test_a_matrix_that_prints_the_cited_year_has_no_such_note():
    sid = "il-isbe-matrix-sy25-marketing"
    assert "program year" not in ingest.conversion_notes(SOURCES[sid], "pdf", text(sid))
