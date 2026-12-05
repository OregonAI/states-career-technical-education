"""Seam: src.states.to_text for Wyoming's two sliced PDFs. The Wyoming Department of Education posts its Perkins V
state plan as one 15-page PDF (edu.wyoming.gov, ".../2024/07/Perkins-V-State-Plan.pdf") that the seed list cuts at the
plan's own lettered blocks, and the Legislature posts Title 21 of the Wyoming Statutes as one 602-page PDF
(wyoleg.gov, ".../statutes/compress/title21.pdf") that the seed list cuts at printed lines.

Fixtures, from the bytes the corpus Fetcher returned on 2026-12-04:
tests/fixtures/wyoming/perkins-plan.pdf is the whole plan, unchanged;
tests/fixtures/wyoming/title21-pages.pdf is sixteen pages of Title 21 (original pages 7, 8, 17, 37, 76, 199, 200, 202, 216,
217, 222, 223, 267, 268, 269 and 270: the sections the seed list cuts and the line that follows each) rewritten by Ghostscript because the whole file is 1.8 MB, which
changes only the runs of spaces in `pdftotext -layout` (the cut compares printed lines without regard to spacing)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "wyoming"
PLAN = (FIX / "perkins-plan.pdf").read_bytes()
TITLE21 = (FIX / "title21-pages.pdf").read_bytes()

BLOCK_A = {"section_start": "A. Plan Development and Consultation",
           "section_end_before": "B. Program Administration And Implementation"}


def plan(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="wyoming", slice_=slice_, host="edu.wyoming.gov")


def lines(text):
    return [" ".join(l.split()) for l in text.splitlines() if l.strip()]


def test_block_a_runs_from_its_heading_to_the_line_before_block_b():
    ls = lines(plan(BLOCK_A))
    assert ls[0] == "A. Plan Development and Consultation"
    assert any(l.startswith("3. As stated in paragraph A.1. of this draft plan the public had") for l in ls)
    assert "The proposed plan will be submitted to the SBCTE for final approval after the public comment period has" in ls
    assert not any(l.startswith("B. Program Administration") for l in ls)


BLOCK_E = {"section_start": "E. Glossary", "section_end_before": "[end of file]"}


def test_the_last_block_runs_to_the_end_of_the_file():
    ls = lines(plan(BLOCK_E))
    assert ls[0] == "E. Glossary"
    assert ls[1] == "Glossary of terms can be found in Attachment V."
    assert ls[-1] == "Perkins V State Plan | 15"          # the page footer is printed text, kept


def test_a_marker_that_is_not_printed_is_an_error_not_a_guess():
    with pytest.raises(ValueError, match="is not printed"):
        plan({"section_start": "F. Appendices", "section_end_before": "[end of file]"})


def test_a_page_inside_the_cut_that_has_no_text_layer_is_refused_not_skipped(monkeypatch):
    """A scanned page between the markers would be a silent gap in a document that claims to be the full text."""
    from src import perkins_pdf
    real = perkins_pdf.layout_pages
    def with_blank_page_three(raw):
        pages = real(raw)
        pages[2] = "\n"
        return pages
    monkeypatch.setattr(perkins_pdf, "layout_pages", with_blank_page_three)
    with pytest.raises(ValueError, match=r"page\(s\) 3 .*no text"):
        plan({"section_start": "B. Program Administration And Implementation",
              "section_end_before": "C. Fiscal Responsibility"})
    # a blank page outside the cut does not matter
    assert plan(BLOCK_A)
