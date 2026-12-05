"""Seam: src.states.check_identity for the rule that the State Board's Standards page links as a print of the rules
system (Chapter 10). The print's first page names the chapter and prints its Reference Number; the seed entry cites
that number, so a print of another version of the chapter (a new number) is refused rather than filed under the old
citation."""
import pytest

from src import states

RULE = {"id": "wy-wde-rule-ch-10", "jurisdiction": "wyoming", "doc_type": "rule", "format": "pdf",
        "citation": "Wyoming Department of Education rules, Chapter 10: Wyoming Content and Performance Standards "
                    "(Reference Number 206.0002.10.07162025)",
        "title": "Chapter 10: Wyoming Content and Performance Standards",
        "identity_text": "Chapter 10: Wyoming Content and Performance Standards"}
PRINT = ("Wyoming Administrative Rules\n\nEducation, Dept. of\n\nChapter 10: Wyoming Content and Performance Standards\n\n"
         "   Effective Date:     07/16/2025 to Current\n   Reference Number: 206.0002.10.07162025\n")


def test_the_print_of_the_cited_version_is_accepted():
    states.check_identity(RULE, PRINT, "pdf")


def test_a_print_with_another_reference_number_is_refused():
    with pytest.raises(ValueError, match="206.0002.10.07162025 is not printed"):
        states.check_identity(RULE, PRINT.replace("206.0002.10.07162025", "206.0002.10.01012027"), "pdf")


def test_a_number_that_only_begins_with_the_cited_one_is_not_it():
    with pytest.raises(ValueError, match="is not printed"):
        states.check_identity(RULE, PRINT.replace("07162025", "071620251"), "pdf")


def test_a_rule_with_no_reference_number_in_its_citation_falls_to_the_shared_check():
    states.check_identity({**RULE, "citation": "Chapter 10"}, PRINT, "pdf")


CUT = {**RULE, "citation": RULE["citation"] + ", Section 3(e)(vi)", "id": "wy-wde-rule-ch-10-3-e-vi",
       "slice": {"section_start": "(vi) 2014 Wyoming Career/Vocational Education Content and Performance",
                 "section_end_before": "(vii) 2023 Wyoming Math Content and Performance Standards are"},
       "identity_text": "2014 Wyoming Career/Vocational Education Content and Performance"}
CUT_TEXT = ("(vi)    2014 Wyoming Career/Vocational Education Content and Performance\n"
            "Standards are available at https://edu.wyoming.gov/wp-content/uploads/2018/12/2014-CVE-\n"
            "WyCPS-FINAL_11.28.18sd_FINAL.pdf.\n")


def test_a_cut_of_the_rule_is_accepted_though_it_does_not_print_the_reference_number():
    """The Reference Number is on the print's first page, which no section cut contains; the seed-snapshot test checks
    the number against the whole print."""
    states.check_identity(CUT, CUT_TEXT, "pdf")


def test_a_cut_of_another_provision_is_still_refused():
    with pytest.raises(ValueError):
        states.check_identity(CUT, "(I)    Career and technical education (Career & Vocational Education)\n", "pdf")
