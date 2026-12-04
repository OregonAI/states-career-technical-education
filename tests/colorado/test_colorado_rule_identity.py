"""Seam: src.states.check_identity for the State Board's Career and Technical Act rules (8 CCR 1504-2), a Code of Colorado
Regulations PDF that CCCS posts. The fixture is the unchanged first page of the file fetched 2026-12-03 through the corpus
Fetcher (Ghostscript wrote the page out; its `pdftotext -layout` text is identical to the page of the original)."""
from pathlib import Path

import pytest

from src import states

PAGE = (Path(__file__).resolve().parent.parent / "fixtures" / "colorado" / "ccr-rule-page-1.pdf").read_bytes()
SRC = {"id": "co-8-ccr-1504-2", "jurisdiction": "colorado", "doc_type": "rule", "citation": "8 CCR 1504-2",
       "title": "Rules for the Administration of the Career and Technical Act",
       "identity_text": "RULES FOR THE ADMINISTRATION OF THE CAREER AND TECHNICAL ACT", "format": "pdf"}


def text():
    return states.to_text(PAGE, "pdf", "rule", jurisdiction="colorado")


def test_the_rule_is_the_cited_one_when_it_prints_its_title_and_its_ccr_number():
    states.check_identity(SRC, text(), "pdf")


def test_a_file_that_prints_the_title_but_another_ccr_number_is_not_the_cited_rule():
    with pytest.raises(ValueError, match="8 CCR 1504-3"):
        states.check_identity({**SRC, "citation": "8 CCR 1504-3"}, text(), "pdf")


def test_the_number_is_matched_whole_so_1504_2_does_not_pass_for_1504_20():
    with pytest.raises(ValueError, match="8 CCR 1504-20"):
        states.check_identity({**SRC, "citation": "8 CCR 1504-20"}, text(), "pdf")


def test_a_file_that_prints_the_number_but_not_the_title_is_refused_by_the_shared_check():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "identity_text": "RULES FOR SOMETHING ELSE"}, text(), "pdf")
