"""Seam: src.states.to_text and check_identity for a rule or a whole chapter of the Virginia Administrative Code as the
Virginia Law portal (law.lis.virginia.gov) prints it. The fixtures are real bytes fetched 2026-12-04: the span from the
page title to the end of the article on http://law.lis.virginia.gov/admincode/title8/agency20/chapter23/section710/ and on
http://law.lis.virginia.gov/admincodefull/title8/agency20/chapter120 (the page the chapter's 'Read Chapter' link opens)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "virginia"
RULE = (FIX / "admincode-8vac20-23-710.html").read_bytes()
CHAPTER = (FIX / "admincode-chapter-8vac20-120.html").read_bytes()

RULE_SRC = {"id": "va-8vac20-23-710", "jurisdiction": "virginia", "doc_type": "rule", "format": "html",
            "url": "http://law.lis.virginia.gov/admincode/title8/agency20/chapter23/section710/",
            "title": "8VAC20-23-710. Vocational evaluator", "identity_text": "8VAC20-23-710"}
CHAPTER_SRC = {"id": "va-8vac20-120", "jurisdiction": "virginia", "doc_type": "rule", "format": "html",
               "url": "http://law.lis.virginia.gov/admincodefull/title8/agency20/chapter120",
               "title": "8VAC20-120 Regulations Governing Career and Technical Education",
               "identity_text": "Chapter 120. Regulations Governing Career and Technical Education"}


def rule(raw):
    return states.to_text(raw, "html", "rule", jurisdiction="virginia", host="law.lis.virginia.gov")


def test_a_rule_is_its_heading_its_text_and_its_authority_and_history():
    lines = rule(RULE).splitlines()
    assert lines[0] == "8VAC20-23-710. Vocational evaluator."
    assert lines[1] == "Endorsement requirements:"
    assert lines[2].startswith("1. Option I. The candidate shall be certified as a vocational evaluation specialist")
    assert lines[-4:] == ["Statutory Authority", "§§ 22.1-298.1 and 22.1-299 of the Code of Virginia.", "Historical Notes",
                          lines[-1]]
    assert lines[-1].startswith("Derived from Virginia Register Volume 34, Issue 24, eff. August 23, 2018; amended")


def test_the_portals_print_date_and_navigation_are_not_the_rule():
    text = rule(RULE) + rule(CHAPTER)
    assert "12/4/2026" not in text
    assert "Table of Contents" not in text and "Virginia Law" not in text


def test_a_chapter_is_every_part_and_rule_in_order_with_the_documents_it_incorporates():
    lines = rule(CHAPTER).splitlines()
    assert lines[0] == "Chapter 120. Regulations Governing Career and Technical Education"
    assert lines[1:4] == ["Part I", "General Provisions", "8VAC20-120-10. Authority to promulgate; requirements for compliance with state and federal regulations."]
    rules = [l for l in lines if l.startswith("8VAC20-120-")]
    assert [l.split(".")[0] for l in rules][:3] == ["8VAC20-120-10", "8VAC20-120-20", "8VAC20-120-30"]
    assert rules[-1].startswith("8VAC20-120-170. Student safety.")
    assert lines[-2:] == ["Documents Incorporated by Reference (8VAC20-120)",
                          "Guidelines for Academic and Career Plans, Virginia Department of Education, September 17, 2009."]


def test_the_rule_and_the_chapter_are_the_cited_ones():
    states.check_identity(RULE_SRC, rule(RULE), "html")
    states.check_identity(CHAPTER_SRC, rule(CHAPTER), "html")


def test_a_rule_is_not_accepted_for_another_rule_or_for_the_chapter():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**RULE_SRC, "identity_text": "8VAC20-23-220"}, rule(RULE), "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(CHAPTER_SRC, rule(RULE), "html")


def test_a_page_that_is_not_an_administrative_code_page_is_refused():
    with pytest.raises(ValueError, match="Administrative Code"):
        rule(b"<html><body><h1>Access Denied</h1></body></html>")
