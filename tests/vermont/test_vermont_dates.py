"""Seam: src.states (effective_date, source_version) for the dates Vermont's sources print about themselves.

Texts are read from the fixtures in tests/fixtures/vermont/ (pages of the files the corpus Fetcher returned on 2026-12-04)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "vermont"


def text(name, doc_type="rule"):
    return states.to_text((FIX / name).read_bytes(), "pdf", doc_type, jurisdiction="vermont")


def test_a_rule_whose_effective_date_the_file_says_it_does_not_have_gets_no_effective_date_not_its_first_amendment():
    series = text("rule-2370-pages.pdf")
    assert "Effective Date: [original effective date not provided]" in series
    assert "AMENDED: August 15, 1994" in series
    assert states.effective_date(series, "rule", "vermont") is None


def test_a_statute_never_gets_an_effective_date():
    assert states.effective_date("Effective Date: January 1, 2020", "statute", "vermont") is None


def head(name):
    """The first lines of the file's text as the shared PDF reader writes it (fixtures text-*.txt, cut from the fetched PDFs)."""
    return (FIX / name).read_text()


def version(name, doc_type):
    return states.source_version(head(name), doc_type, "vermont", "pdf")


def test_the_plan_prints_its_adoption_date_in_the_footer_of_every_page():
    assert version("text-plan-2020-head.txt", "perkins_plan") == "Adopted March 18, 2020"


def test_the_notice_of_proposed_revisions_prints_an_issue_date_on_its_first_page():
    assert version("text-plan-revisions-head.txt", "perkins_plan") == "Issue Date: March 1, 2024"


def test_a_resource_sheet_that_prints_an_issued_and_a_revised_date_gives_both_as_printed():
    assert version("text-irc-head.txt", "procedure") == "Issued Date: December 1, 2025; Revised Date: August 21, 2026"


def test_a_guide_prints_its_issue_date_in_the_header_block():
    assert version("text-new-program-head.txt", "procedure") == "Issue Date: August 15, 2025"


@pytest.mark.parametrize("name,printed", [
    ("text-welding-head.txt", "Issued: February 2025"),
    ("text-health-head.txt", "Issued: December 20, 2023"),
    ("text-forestry-head.txt", "Updated: December 2025"),
    ("text-pretech-head.txt", "July 2022"),
])
def test_a_proficiency_summary_prints_its_date_in_the_footer_in_parentheses(name, printed):
    assert version(name, "procedure") == printed


def test_a_text_that_prints_no_version_has_none():
    assert states.source_version("A rule.\nAMENDED: August 15, 1994\n", "rule", "vermont", "pdf") == ""


def test_the_2026_notice_prints_its_issue_date_in_the_footer_in_parentheses():
    assert version("text-plan-revisions-2026-head.txt", "perkins_plan") == "Issued: March 2, 2026"


@pytest.mark.parametrize("name,printed", [
    ("text-memo-age-exception-head.txt", "October 21, 2022"),
    ("text-memo-idea-2011-head.txt", "September 2011"),
    ("text-memo-competency-head.txt", "3/20/2014"),
])
def test_a_memo_prints_its_date_on_a_DATE_line_of_its_heading_block_which_is_given_as_printed(name, printed):
    assert version(name, "procedure") == printed


def test_a_date_line_in_the_body_of_a_text_that_has_no_heading_block_is_not_a_memo_date():
    assert states.source_version("A rule.\nIt says DATE: here, and the Date: June 1, 2020 is a word.\n", "rule", "vermont", "pdf") == ""
