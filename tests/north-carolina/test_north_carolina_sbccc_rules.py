"""Seam: src.states (to_text, check_identity) for a rule of the State Board of Community Colleges Code (SBCCC), cut from the
System's one PDF (https://wordpress.nccommunitycolleges.edu/wp-content/uploads/2026/11/ENTIRE-CODE-01NOV26-2.pdf, 546 pages) at
its printed headings. tests/fixtures/north-carolina/sbccc-pages.pdf holds pages 1, 3 (table of contents) and 176 to 179 of the
bytes fetched 2026-12-04 through the corpus Fetcher, each page unchanged (pdfseparate and pdfunite): the title page, the
contents row for 1D SBCCC 300.10, the rule Work-Based Learning (pages 176 to 178) and the repealed rule 300.94 that follows it."""
from pathlib import Path

import pytest
import yaml

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "north-carolina"
CODE = (FIX / "sbccc-pages.pdf").read_bytes()

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = {s["id"]: s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "north-carolina.yml").read_text(encoding="utf-8"))["sources"]}
WBL = SEED["nc-sbccc-1d-300-10"]["slice"]            # the seed's own markers: a changed marker changes these tests


def rule(slice_, raw=CODE):
    return states.to_text(raw, "pdf", "rule", jurisdiction="north-carolina", slice_=slice_, host="wordpress.nccommunitycolleges.edu")


def test_a_rule_is_the_lines_from_its_heading_to_the_next_rules_heading_page_furniture_kept_as_extracted():
    text = rule(WBL)
    assert text.startswith("1D SBCCC 300.10 Work-Based Learning\n(a) Definition. Work-Based Learning involves")
    assert "Must submit an application for placement in a course section and meet" in text
    assert "176 of 546" in text                                  # a page footer inside the rule stays as extracted
    assert "History Note: Authority G.S. 115D 5;\n          Eff. September 1, 2018." in text
    assert text.rstrip().endswith("178 of 546")                   # the last page's footer, as extracted
    assert "300.94" not in text and "REPEALED" not in text


def test_the_seeds_markers_cut_the_rule_from_its_heading_to_the_line_before_the_next_headings_and_blank_runs_collapse():
    text = rule(WBL)
    assert text.startswith(WBL["section_start"].split("\n")[0]) and "300.94" not in text
    assert text.count("History Note:") == 1 and text.index("History Note:") > len(text) // 2
    assert "\n\n\n" not in text                               # runs of blank lines are one blank line


def test_the_contents_row_is_not_taken_for_the_rules_heading():
    # The contents page prints `1D SBCCC 300.10 Work-Based Learning ....... 176` before the rule: the cut starts at the
    # heading, not at that row.
    assert "......" not in rule(WBL)


def test_a_pdf_that_is_not_the_code_is_not_cut():
    with pytest.raises(ValueError, match="not the State Board of Community Colleges Code"):
        rule(WBL, (FIX / "gs-115c-81-10.pdf").read_bytes())


def test_a_heading_the_code_does_not_print_is_an_error_not_a_guess():
    with pytest.raises(ValueError, match="section_start"):
        rule({**WBL, "section_start": "1D SBCCC 300.11 Not A Rule\n"})
    with pytest.raises(ValueError, match="section_end_before"):
        rule({**WBL, "section_end_before": "1D SBCCC 999.99 Nothing\n"})


def test_a_rule_is_the_cited_one_when_its_title_is_in_the_text():
    src = {"id": "nc-x", "jurisdiction": "north-carolina", "doc_type": "rule", "citation": "1D SBCCC 300.10",
           "title": "1D SBCCC 300.10 Work-Based Learning", "slice": WBL, "format": "pdf"}
    states.check_identity(src, rule(WBL))
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**src, "title": "1D SBCCC 300.9 Clinical Practice"}, rule(WBL))


def test_the_curator_notes_say_which_lines_of_the_codes_pdf_the_document_is():
    from src import ingest
    src = {"id": "nc-x", "jurisdiction": "north-carolina", "doc_type": "rule", "citation": "1D SBCCC 300.10", "format": "pdf",
           "title": "1D SBCCC 300.10 Work-Based Learning", "slice": WBL}
    notes = ingest.conversion_notes(src, "pdf", rule(WBL))
    assert "this document is the lines from the first printed '1D SBCCC 300.10 Work-Based Learning (a) Definition.' " \
           "to the line before the first printed '1D SBCCC 300.94 Faculty REPEALED'" in notes
    assert "A page's header and footer lines inside the cut stay as extracted." in notes
    assert ingest.conversion_notes({**src, "doc_type": "statute", "slice": None}, "pdf", "x").count("one PDF") == 0
