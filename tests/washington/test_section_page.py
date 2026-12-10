"""Seam: src.states (to_text, check_identity) and src.ingest.conversion_notes for a Legislature SECTION page
(`default.aspx?cite=28A.630.145`, one section, no `full=true` chapter region). The pages are the real ones the
apprenticeship fix pass fetched on 2026-12-09 (_meta/snapshots/wa-rcw-28a-630-145.html and -155.html)."""
from pathlib import Path

import pytest

from src import ingest, states

SNAP = Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots"
P145 = (SNAP / "wa-rcw-28a-630-145.html").read_bytes()
P155 = (SNAP / "wa-rcw-28a-630-155.html").read_bytes()


def text(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="washington", slice_=None, host="app.leg.wa.gov")


def src(n, title):
    return {"id": f"wa-rcw-28a-630-{n}", "jurisdiction": "washington", "doc_type": "statute", "format": "html",
            "citation": f"RCW 28A.630.{n}", "title": f"RCW 28A.630.{n}: {title}"}


def test_a_section_page_is_one_section_heading_text_history_and_notes_with_no_page_furniture():
    lines = text(P155).splitlines()
    assert lines[0] == "28A.630.155 Regional apprenticeship preparation pilot program—Evaluation and report. (Expires June 30, 2027.)"
    assert lines[1].startswith("(1) The office of the superintendent of public instruction, in collaboration with")
    assert "(4) This section expires June 30, 2027." in lines
    assert "[ 2023 c 128 s 3.]" in lines
    assert lines[-1] == "Finding—Intent—2023 c 128: See note following RCW 28A.630.145."
    t = "\n".join(lines)
    for furniture in ("Legislative questions", "Hotline", "Disclaimer", "Print", "28A.630.198", "Menu"):
        assert furniture not in t


def test_the_first_section_page_ends_on_its_own_notes_and_not_on_the_next_section():
    t = text(P145)
    assert t.startswith("28A.630.145 Regional apprenticeship preparation pilot program. (Expires June 30, 2027.)\n")
    assert '"apprenticeship preparation program," also referred to as a preapprenticeship program' in t
    assert t.rstrip().endswith("[ 2023 c 128 s 1.]")
    assert "28A.630.155" not in t.splitlines()[0]


def test_a_section_page_is_the_cited_section_and_no_other():
    states.check_identity(src("145", "Regional apprenticeship preparation pilot program. (Expires June 30, 2027.)"), text(P145), "html")
    with pytest.raises(ValueError, match="is not RCW 28A.630.155"):
        states.check_identity(src("155", "Regional apprenticeship preparation pilot program—Evaluation and report. (Expires June 30, 2027.)"), text(P145), "html")


def test_a_section_page_note_says_it_is_one_section_page_and_not_a_chapter_cut():
    n = ingest.conversion_notes(src("145", "Regional apprenticeship preparation pilot program. (Expires June 30, 2027.)"), "html", text(P145))
    assert "section's own page" in n and "chapter" not in n.split("Each section is")[0]


def test_a_page_with_neither_a_chapter_region_nor_a_section_page_is_refused():
    with pytest.raises(ValueError, match="no section region"):
        text(b"<html><body><h1>RCW  28A.630.145</h1></body></html>")
