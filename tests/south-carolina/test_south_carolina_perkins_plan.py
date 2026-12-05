"""Seam: src.states (to_text, check_identity, source_version) for SCDE's Perkins V State Plan Annual Revision 2026, one
24-page PDF (the fixture is the unchanged file fetched 2026-12-04 through the corpus Fetcher from
ed.sc.gov/.../perkins-v-state-plan/). The plan prints the state's own text under the Plan Guide's block headings
(A. to D., then Appendix A); each seed entry cuts the PDF at two printed lines."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "south-carolina"
PLAN = (FIX / "perkins-v-state-plan-2026.pdf").read_bytes()

FRONT = {"section_start": "Perkins V State Plan\nAnnual Revision 2026",
         "section_end_before": "A. Plan Development and Consultation"}
BLOCK_A = {"section_start": "A. Plan Development and Consultation",
           "section_end_before": "B. Program Administration and Implementation"}
BLOCK_B = {"section_start": "B. Program Administration and Implementation",
           "section_end_before": "C. FISCAL RESPONSIBILITY"}
BLOCK_C = {"section_start": "C. FISCAL RESPONSIBILITY", "section_end_before": "D. ACCOUNTABILITY FOR RESULTS"}
BLOCK_D = {"section_start": "D. ACCOUNTABILITY FOR RESULTS", "section_end_before": "APPENDIX A: BUDGET FORM"}
APPENDIX_A = {"section_start": "APPENDIX A: BUDGET FORM", "section_end_before": "(end of file)"}


def plan(slice_):
    return states.to_text(PLAN, "pdf", "perkins_plan", jurisdiction="south-carolina", slice_=slice_,
                          host="www.ed.sc.gov")


def test_a_block_runs_from_its_printed_heading_to_the_line_before_the_next_blocks():
    lines = plan(BLOCK_A).splitlines()
    assert lines[0].strip() == "A. Plan Development and Consultation"
    assert "South Carolina Perkins V Annual State Plan Revision for FY 2026" in "\n".join(lines)
    assert not any(l.strip().startswith("B. Program Administration") for l in lines)
    assert lines[-1].strip() == "April 2026"          # the page footer that closes page 7 stays as printed


def test_the_contents_page_row_is_not_the_block_heading():
    # The contents page prints `A.      Plan Development and Consultation ....... 6`: that row is not the heading.
    assert plan(BLOCK_A).count("Plan Development and Consultation") == 1


def test_the_blocks_taken_together_are_the_whole_plan_in_source_order_with_nothing_twice():
    parts = [plan(s) for s in (FRONT, BLOCK_A, BLOCK_B, BLOCK_C, BLOCK_D, APPENDIX_A)]
    joined = "".join(parts)
    whole = states.to_text(PLAN, "pdf", "perkins_plan", jurisdiction="south-carolina")
    assert " ".join(joined.split()) == " ".join(whole.split())


def test_the_last_block_runs_to_the_end_of_the_file_and_holds_the_budget_table():
    text = plan(APPENDIX_A)
    assert text.splitlines()[0].strip() == "APPENDIX A: BUDGET FORM"
    assert "Total Perkins V Allocation" in text and "$24,612,626.00" in text
    assert text.rstrip().endswith("April 2026")


def test_a_marker_that_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="is not printed"):
        plan({"section_start": "E. Something Else", "section_end_before": "(end of file)"})


def test_a_plan_page_with_no_text_layer_is_refused(tmp_path):
    # A real PDF whose pages carry no words must not pass: its text would silently lack them.
    import subprocess
    blank = tmp_path / "blank.pdf"
    blank.write_bytes(b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
                      b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF")
    with pytest.raises(ValueError, match="no text layer"):
        states.to_text(blank.read_bytes(), "pdf", "perkins_plan", jurisdiction="south-carolina", slice_=BLOCK_A, host="x")
