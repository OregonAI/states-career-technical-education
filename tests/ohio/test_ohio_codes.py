"""Seam: src.states (to_text, check_identity, effective_date) for codes.ohio.gov, the Legislative Service
Commission's site for the Ohio Revised Code and Administrative Code. Fixtures in tests/fixtures/ohio/ are the
unchanged bytes fetched 2026-12-04 through the corpus Fetcher: ORC 3303.01 (one section page), ORC chapter 3303
(a chapter page, eight sections) and OAC rule 3301-61-02."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "ohio"
SECTION = (FIX / "orc-3303-01.html").read_bytes()
CHAPTER = (FIX / "orc-ch-3303.html").read_bytes()
RULE = (FIX / "oac-3301-61-02.html").read_bytes()


def codes(raw, doc_type):
    return states.to_text(raw, "html", doc_type, jurisdiction="ohio", host="codes.ohio.gov")


def test_a_section_page_is_its_heading_its_effective_date_and_legislation_then_one_line_per_paragraph():
    lines = codes(SECTION, "statute").splitlines()
    assert lines[0] == "Section 3303.01 | Vocational education defined."
    assert lines[1] == "Effective: September 5, 2001"
    assert lines[2] == "Latest Legislation: House Bill 94 - 124th General Assembly"
    assert lines[3].startswith("Except when utilized in Chapter 3311. of the Revised Code, whenever the term vocational")
    assert lines[3].endswith("pursuant to section 3311.01 .")
    assert len(lines) == 4          # the menus, search forms, pager and version list are not the section


def test_a_rule_page_is_its_heading_dates_paragraphs_and_the_supplemental_information():
    lines = codes(RULE, "rule").splitlines()
    assert lines[:3] == ["Rule 3301-61-02 | Career-technical education plan.", "Effective: May 9, 2024",
                         "Promulgated Under: 119.03"]
    assert lines[3] == ("(A) Each school district will provide a plan to the department of education and workforce for "
                        "providing career technical education, for students in grades seven through twelve.")
    assert lines[6].startswith("(D) Revisions of plans for a career-technical education planning district")
    assert lines[7] == "Last updated May 9, 2024 at 8:38 AM"
    assert lines[8:] == ["Authorized By: 3313.90, 3301.07", "Amplifies: 3313.90", "Five Year Review Date: 5/9/2029",
                         "Prior Effective Dates: 1/30/1975, 4/1/1989, 5/28/2004, 3/26/2015, 2/15/2018"]


def test_a_chapter_page_is_its_heading_then_each_section_as_a_section_page_would_read_without_a_heading_of_its_own():
    lines = codes(CHAPTER, "statute").splitlines()
    assert lines[0] == "Chapter 3303 | Vocational Education"
    assert lines[1:5] == ["Section 3303.01 | Vocational education defined.", "Effective: September 5, 2001",
                          "Latest Legislation: House Bill 94 - 124th General Assembly", codes(SECTION, "statute").splitlines()[3]]
    heads = [l for l in lines if l.startswith("Section 3303.")]
    assert heads == ["Section 3303.01 | Vocational education defined.",
                     "Section 3303.02 | The act of congress for vocational education accepted.",
                     "Section 3303.03 | Subjects for which appropriated funds are accepted.",
                     "Section 3303.04 | Cooperation with federal department of education.",
                     "Section 3303.05 | Approved schools receive state money equal in amount to federal money.",
                     "Section 3303.06 | Custodian of federal funds.",
                     "Section 3303.07 | Student pathways for career success grants.",
                     "Section 3303.20 | Supervisor of agricultural education."]
    assert not any("Expand All" in l or "Close All" in l for l in lines)


def test_a_page_with_no_section_rule_or_chapter_heading_is_refused():
    with pytest.raises(ValueError, match="not a codes.ohio.gov page"):
        codes(b"<html><body><h1>Access Denied</h1></body></html>", "statute")


def test_a_page_with_a_heading_but_no_text_is_refused():
    page = b"<html><body><h1>Section 1.01 <span class='codes-separator'>|</span> X.</h1></body></html>"
    with pytest.raises(ValueError, match="layout changed"):
        codes(page, "statute")


SECTION_SRC = {"id": "oh-orc-3303-01", "jurisdiction": "ohio", "doc_type": "statute",
               "citation": "Ohio Revised Code section 3303.01", "title": "Vocational education defined."}
CHAPTER_SRC = {"id": "oh-orc-3303", "jurisdiction": "ohio", "doc_type": "statute",
               "citation": "Ohio Revised Code chapter 3303", "title": "Vocational Education"}
RULE_SRC = {"id": "oh-oac-3301-61-02", "jurisdiction": "ohio", "doc_type": "rule",
            "citation": "Ohio Administrative Code rule 3301-61-02", "title": "Career-technical education plan."}


def test_a_page_is_the_cited_section_chapter_or_rule_when_its_heading_prints_that_number_and_title():
    states.check_identity(SECTION_SRC, codes(SECTION, "statute"), "html")
    states.check_identity(CHAPTER_SRC, codes(CHAPTER, "statute"), "html")
    states.check_identity(RULE_SRC, codes(RULE, "rule"), "html")


def test_a_page_for_another_number_is_not_the_cited_instrument():
    with pytest.raises(ValueError, match="not Ohio Revised Code section 3303.02"):
        states.check_identity({**SECTION_SRC, "citation": "Ohio Revised Code section 3303.02"}, codes(SECTION, "statute"), "html")
    with pytest.raises(ValueError, match="not Ohio Revised Code chapter 3304"):
        states.check_identity({**CHAPTER_SRC, "citation": "Ohio Revised Code chapter 3304"}, codes(CHAPTER, "statute"), "html")
    with pytest.raises(ValueError, match="not Ohio Administrative Code rule 3301-61-03"):
        states.check_identity({**RULE_SRC, "citation": "Ohio Administrative Code rule 3301-61-03"}, codes(RULE, "rule"), "html")


def test_a_number_that_only_begins_with_the_cited_number_is_not_the_cited_instrument():
    # A substring check would let section 3303.0 match 3303.01 and rule 3301-61-0 match 3301-61-02.
    with pytest.raises(ValueError, match="not Ohio Revised Code section 3303.0\\b"):
        states.check_identity({**SECTION_SRC, "citation": "Ohio Revised Code section 3303.0"}, codes(SECTION, "statute"), "html")


def test_a_page_whose_title_differs_from_the_seed_title_is_not_the_cited_instrument():
    with pytest.raises(ValueError, match="title"):
        states.check_identity({**RULE_SRC, "title": "Criteria for career-technical programs."}, codes(RULE, "rule"), "html")


def test_a_chapter_page_that_prints_a_section_of_another_chapter_is_refused():
    page = codes(CHAPTER, "statute").replace("Section 3303.20 |", "Section 3304.20 |")
    with pytest.raises(ValueError, match="section of another chapter"):
        states.check_identity(CHAPTER_SRC, page, "html")


def test_a_rules_effective_date_is_the_one_its_page_labels_and_a_statute_has_none():
    assert states.effective_date(codes(RULE, "rule"), "rule", "ohio") == "2024-05-09"
    # A statute never gets one (shared rule: the dates printed under a section belong to the amending acts).
    assert states.effective_date(codes(SECTION, "statute"), "statute", "ohio") is None
