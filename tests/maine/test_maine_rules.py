"""Seam: src.states (check_identity, effective_date) for the Department of Education rule chapters, Word files from the
Secretary of State's rule index. Fixture: the bytes the corpus Fetcher returned on 2026-12-04 for Chapter 231, unchanged."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "maine"
HOST = "www.maine.gov"


def text():
    return states.to_text((FIX / "doe-ch-231.docx").read_bytes(), "docx", "rule", jurisdiction="maine", host=HOST)


def src(**kw):
    return {"id": "me-doe-ch-231", "jurisdiction": "maine", "doc_type": "rule", "title": "Chapter 231", "citation": "05-071 C.M.R. ch. 231",
            "identity_text": "Chapter 231: VOCATIONAL PROGRAM APPROVAL PROCEDURE", **kw}


def test_a_rule_is_the_cited_chapter_when_its_title_line_is_in_the_first_lines():
    states.check_identity(src(), text(), "docx")


def test_another_chapters_number_is_refused():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src(identity_text="Chapter 232: VOCATIONAL PROGRAM APPROVAL PROCEDURE"), text(), "docx")


def test_a_chapter_title_mentioned_only_in_the_body_is_refused():
    body = "05-071 DEPARTMENT OF EDUCATION\n\nChapter 999: OTHER\n\n" + "x " * 50 + "\nChapter 231: VOCATIONAL PROGRAM APPROVAL PROCEDURE\n"
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src(), body, "docx")


def test_the_effective_date_is_the_permanent_rules_not_the_emergency_filing():
    assert states.effective_date(text(), "rule", "maine") == "1979-08-30"


def test_a_rule_that_prints_only_an_electronic_conversion_date_has_no_effective_date():
    only = "05-071 DEPARTMENT OF EDUCATION\n\nChapter 232: X\n\nEFFECTIVE DATE (ELECTRONIC CONVERSION): May 19, 1996\n"
    assert states.effective_date(only, "rule", "maine") is None
