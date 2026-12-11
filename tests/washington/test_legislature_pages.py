"""Seam: src.states (to_text) for Washington's Legislature pages, RCW and WAC `full=true` chapter pages.
Fixtures in tests/fixtures/washington/ are cut with unchanged bytes (whole lines) from the committed snapshots
(_meta/snapshots/wa-rcw-28a-700.html, wa-wac-392-121-138.html, wa-wac-392-600.html, fetched 2026-11-19): the page's
title block, the opening of the section region, a few whole sections, the end of the region and the closing tags.
`test_the_fixtures_are_unchanged_snapshot_lines` proves it. The table of contents (one huge line) is left out."""
from pathlib import Path

import pytest

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "washington"
RCW = (FIX / "rcw-28a-700-excerpt.html").read_bytes()
WAC_FINANCE = (FIX / "wac-392-121-excerpt.html").read_bytes()
WAC_SKILL = (FIX / "wac-392-600-excerpt.html").read_bytes()


def text(raw, doc_type="statute", slice_=None):
    return states.to_text(raw, "html", doc_type, jurisdiction="washington", slice_=slice_, host="app.leg.wa.gov")


def test_a_whole_chapter_opens_on_its_number_and_caption_then_prints_each_section_heading_text_and_history():
    lines = text(RCW).splitlines()
    assert lines[0] == "Chapter 28A.700 RCW — SECONDARY CAREER AND TECHNICAL EDUCATION"
    assert "28A.700.005 Findings—Intent—2008 c 170." in lines
    first = lines.index("28A.700.005 Findings—Intent—2008 c 170.")
    assert lines[first + 1].startswith("(1) The legislature finds that many secondary career and technical education programs")
    assert lines[first + 5].startswith("(5) Therefore it is the legislature's intent")
    assert lines[first + 6] == "[ 2008 c 170 s 1.]"
    assert lines[first + 7] == ""                          # a blank line between sections
    assert lines[-1] == "[ 2008 c 170 s 406.]"            # the last section's history, no page furniture after it


def test_a_whole_chapter_page_carries_no_navigation_scripts_or_footer():
    t = text(RCW)
    for furniture in ("Legislative questions", "Legislative Hotline", "Disclaimer", "Privacy Notice", "Chapter listing"):
        assert furniture not in t


def test_a_slice_is_the_sections_from_the_start_heading_up_to_the_end_before_heading():
    t = text(RCW, slice_={"section_start": "28A.700.010", "section_end_before": "28A.700.160"})
    assert t.splitlines()[0].startswith("28A.700.010 Career and technical education—Plans")
    assert "28A.700.160" not in t and "28A.700.005" not in t


def test_a_slice_may_end_at_the_end_of_the_chapter_page():
    t = text(RCW, slice_={"section_start": "28A.700.160", "section_end_before": "Legislative questions or comments"})
    assert t.splitlines()[0].startswith("28A.700.160 Courses for sixth grade students permitted")
    assert t.rstrip().splitlines()[-1] == "[ 2008 c 170 s 406.]"
    assert "28A.700.900 Short title." in t


def test_a_slice_that_names_a_section_the_page_does_not_print_is_refused():
    with pytest.raises(ValueError, match="28A.700.999"):
        text(RCW, slice_={"section_start": "28A.700.999", "section_end_before": "28A.700.160"})
    with pytest.raises(ValueError, match="28A.700.999"):
        text(RCW, slice_={"section_start": "28A.700.010", "section_end_before": "28A.700.999"})


def test_a_slice_whose_end_comes_before_its_start_is_refused():
    with pytest.raises(ValueError, match="does not follow"):
        text(RCW, slice_={"section_start": "28A.700.160", "section_end_before": "28A.700.010"})


def test_a_rule_chapter_prints_its_last_update_line_and_its_sections():
    lines = text(WAC_SKILL, "rule").splitlines()
    assert lines[0] == "Chapter 392-600 WAC — WASHINGTON STATE SKILL CENTER RULES"
    assert lines[1] == "Last update: 1/22/10"
    assert any(l.startswith("392-600-010 ") for l in lines)


def test_a_group_heading_before_a_section_belongs_to_that_section_but_not_to_a_slice_that_starts_on_it():
    whole = text(WAC_FINANCE, "rule")
    assert "ENROLLMENT" in whole.splitlines()
    sl = text(WAC_FINANCE, "rule", {"section_start": "392-121-106", "section_end_before": "392-121-138"})
    assert sl.splitlines()[0].startswith("392-121-106 Definition—Enrolled student.")
    assert "ENROLLMENT" not in sl
    # a group heading is not carried into the slice that ends before the section it precedes
    assert "392-121-138" not in sl


def test_an_embedded_document_head_inside_a_section_is_not_text():
    # 392-121-106 and 392-121-187 carry an embedded `<!DOCTYPE html><html><head><title>WAC 392-121-NNN</title>`
    sl = text(WAC_FINANCE, "rule", {"section_start": "392-121-106", "section_end_before": "392-121-138"})
    assert "WAC 392-121-106" not in sl.splitlines()                      # the <title> of the embedded page is dropped
    assert sl.splitlines()[0].startswith("392-121-106 ")
    assert "WAC 392-121-187" not in text(WAC_FINANCE, "rule").splitlines()


def test_a_table_is_one_line_per_row_with_its_cells_joined_by_a_bar():
    """The rows of the schedule table start with an empty cell, so each begins at its pipe."""
    sl = text(WAC_FINANCE, "rule", {"section_start": "392-121-187", "section_end_before": "392-121-188"})
    assert "| December | 30%" in sl.splitlines()
    assert "| August | 20%" in sl.splitlines()


def test_a_chapter_end_marker_slice_runs_to_the_last_section_of_a_rule_chapter():
    sl = text(WAC_FINANCE, "rule", {"section_start": "392-121-570", "section_end_before": "Legislative questions or comments"})
    assert sl.splitlines()[0].startswith("392-121-570 ")
    assert any(l.startswith("392-121-578 ") for l in sl.splitlines())


def test_a_page_with_no_section_region_is_refused():
    with pytest.raises(ValueError, match="section region"):
        text(b"<html><body><h1>Chapter 1 RCW</h1></body></html>")


def test_the_fixtures_are_unchanged_snapshot_lines():
    for fixture, snap in (("rcw-28a-700-excerpt.html", "wa-rcw-28a-700.html"),
                          ("wac-392-121-excerpt.html", "wa-wac-392-121-138.html"),
                          ("wac-392-600-excerpt.html", "wa-wac-392-600.html")):
        snap_lines = (ROOT / "_meta" / "snapshots" / snap).read_bytes().splitlines(keepends=True)
        pos = 0
        for line in (FIX / fixture).read_bytes().splitlines(keepends=True):
            pos = snap_lines.index(line, pos) + 1          # every fixture line, in order, is a snapshot line
