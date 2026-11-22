"""Seam: src.states (to_text, check_identity, effective_date) for the Legislature's print endpoint of the Alaska
Administrative Code (akleg.gov/basis/aac.asp?media=print). Fixtures in tests/fixtures/alaska/ are the unchanged
bytes fetched 2026-11-20 through the corpus Fetcher: 4 AAC 12.385 (one rule) and 4 AAC 51.200 - 51.390 (a chapter
whose sections are mostly repealed)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "alaska"
RULE = (FIX / "aac-4-12-385.html").read_bytes()
CHAPTER = (FIX / "aac-4-51.html").read_bytes()


def aac(raw):
    return states.to_text(raw, "html", "rule", jurisdiction="alaska", host="www.akleg.gov")


RULE_SRC = {"id": "ak-aac-4-12-385", "jurisdiction": "alaska", "doc_type": "rule", "citation": "4 AAC 12.385",
            "title": "4 AAC 12.385: Career and technical education personnel qualifications",
            "identity_text": "Career and technical education personnel qualifications"}
CHAPTER_SRC = {"id": "ak-aac-4-51", "jurisdiction": "alaska", "doc_type": "rule",
               "citation": "4 AAC 51.200 - 4 AAC 51.390", "title": "Chapter 51. Vocational Education (4 AAC 51.200 - 4 AAC 51.390)",
               "identity_text": "establish minimum requirements for secondary vocational education programs"}


def test_a_rule_page_is_one_line_per_paragraph_with_the_heading_on_its_own_line():
    assert aac(RULE).splitlines() == [
        "4 AAC 12.385. Career and technical education personnel qualifications.",
        "(a) Each person employed as a career and technical education instructor must possess",
        "(1) a teacher certificate issued under 4 AAC 12.305 or a Type B certificate issued under 4 AAC 12.345 "
        "with a career and technical education subject matter endorsement issued under 4 AAC 12.395; or",
        "(2) a limited certificate issued under 4 AAC 12.372.",
        "(b) The department may grant a waiver of the endorsement requirement in (a) of this section to a person "
        "who held a Type A or B certificate on December 23, 1988.",
        "(c) A person employed at a school site that has a grade 9 - 12 secondary school average daily membership "
        "of less than 100 is exempt from the endorsement requirement in (a) of this section."]


def test_a_repealed_section_prints_its_heading_and_the_repeal_line():
    lines = aac(CHAPTER).splitlines()
    at = lines.index("4 AAC 51.210. Program requirements.")
    assert lines[at + 1] == "Repealed 4/9/92."


def test_the_range_heading_that_names_the_chapter_is_a_heading_too():
    assert aac(CHAPTER).splitlines()[0] == "4 AAC 51.200. Purpose of 4 AAC 51.200 - 4 AAC 51.390."


def test_a_rule_is_the_cited_rule_when_the_page_prints_only_its_heading():
    states.check_identity(RULE_SRC, aac(RULE), "html")


def test_a_chapter_range_is_the_cited_range_when_it_opens_and_closes_on_the_cited_rules():
    states.check_identity(CHAPTER_SRC, aac(CHAPTER), "html")


def test_a_page_for_another_rule_is_not_the_cited_rule():
    with pytest.raises(ValueError, match="not 4 AAC 12.386"):
        states.check_identity({**RULE_SRC, "citation": "4 AAC 12.386"}, aac(RULE), "html")


def test_a_range_that_ends_early_is_not_the_cited_range():
    with pytest.raises(ValueError, match="not 4 AAC 51.200 - 4 AAC 51.400"):
        states.check_identity({**CHAPTER_SRC, "citation": "4 AAC 51.200 - 4 AAC 51.400"}, aac(CHAPTER), "html")


def test_a_rule_page_of_another_title_is_not_the_cited_rule():
    with pytest.raises(ValueError, match="not 8 AAC 12.385"):
        states.check_identity({**RULE_SRC, "citation": "8 AAC 12.385"}, aac(RULE), "html")


def test_a_rule_whose_title_differs_from_the_page_is_not_the_cited_instrument():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**RULE_SRC, "identity_text": "Tuition rates and fees"}, aac(RULE), "html")


def test_a_rule_prints_no_effective_date_even_when_its_prose_says_effective_date():
    text = aac(RULE) + "The effective date of this section is a prose phrase.\n"
    assert states.effective_date(text, "rule", "alaska") is None
