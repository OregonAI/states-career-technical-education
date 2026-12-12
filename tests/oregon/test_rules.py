"""Seam: src.states (to_text, check_identity, effective_date, notes) for the Secretary of State's OAR pages.
Fixtures in tests/fixtures/oregon/ are real bytes fetched 2026-11-19 through the corpus Fetcher: the page for
OAR 581-017-0302 (a single rule) and the page for chapter 581, division 44 (a division, five rules)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "oregon"
RULE = (FIX / "oar-581-017-0302.html").read_bytes()
DIVISION = (FIX / "oar-581-044.html").read_bytes()


def oar(raw):
    return states.to_text(raw, "html", "rule", jurisdiction="oregon", host="secure.sos.state.or.us")


RULE_SRC = {"id": "or-oar-581-017-0302", "jurisdiction": "oregon", "doc_type": "rule", "citation": "OAR 581-017-0302",
            "title": "OAR 581-017-0302: Fiscal Agent for CTE and STEM Grants"}
DIVISION_SRC = {"id": "or-oar-581-044", "jurisdiction": "oregon", "doc_type": "rule",
                "citation": "OAR chapter 581, division 44", "title": "Workforce 2000 Vocational Technical Education Program",
                "identity_text": "WORKFORCE 2000 VOCATIONAL TECHNICAL EDUCATION PROGRAM"}


def test_a_rule_page_is_its_content_region_without_the_site_furniture():
    assert oar(RULE).splitlines() == [
        "Oregon Department of Education", "Chapter 581", "Division 17", "STRATEGIC INVESTMENTS",
        "581-017-0302", "Fiscal Agent for CTE and STEM Grants",
        "The following entities shall be eligible to be the fiscal agent for the grants available under 581-017-0301 to 0333:",
        "(1) School districts;", "(2) Education service district (ESD) as defined in ORS 334.003;",
        "(3) Public schools;", "(4) Public charter schools;", "(5) Community Colleges; and", "(6) Public Universities.",
        "Statutory/Other Authority: 2015 OL Ch. 763 & Sec. 1 (Enrolled HB 3072)",
        "Statutes/Other Implemented: 2015 OL Ch. 763 & Sec. 1 (Enrolled HB 3072)",
        "History:", "ODE 50-2016, f. & cert. ef. 11-1-16"]


def test_a_division_page_has_a_blank_line_before_each_rule():
    text = oar(DIVISION)
    assert text.startswith("Oregon Department of Education\nChapter 581\nDivision 44\n")
    assert "\n\n581-044-0220\nPolicy\n" in text


def test_a_page_with_no_content_region_is_refused():
    with pytest.raises(ValueError, match="no #content region"):
        oar(b"<html><body>Access denied</body></html>")


def test_a_single_rule_is_the_cited_rule_when_the_page_prints_its_number_and_title():
    states.check_identity(RULE_SRC, oar(RULE), "html")


def test_a_page_for_another_rule_is_not_the_cited_rule():
    with pytest.raises(ValueError, match="not OAR 581-017-0301"):
        states.check_identity({**RULE_SRC, "citation": "OAR 581-017-0301",
                               "title": "OAR 581-017-0301: Definitions"}, oar(RULE), "html")


def test_a_rule_whose_title_differs_from_the_page_is_not_the_cited_rule():
    with pytest.raises(ValueError, match="not OAR 581-017-0302"):
        states.check_identity({**RULE_SRC, "title": "OAR 581-017-0302: Something Else"}, oar(RULE), "html")


def test_a_division_is_the_cited_division_when_its_header_and_title_print():
    states.check_identity(DIVISION_SRC, oar(DIVISION), "html")
    with pytest.raises(ValueError, match="not OAR chapter 581, division 17"):
        states.check_identity({**DIVISION_SRC, "citation": "OAR chapter 581, division 17"}, oar(DIVISION), "html")


def test_a_division_page_of_another_chapter_is_not_the_cited_division():
    with pytest.raises(ValueError, match="not OAR chapter 580, division 44"):
        states.check_identity({**DIVISION_SRC, "citation": "OAR chapter 580, division 44"}, oar(DIVISION), "html")


def test_a_single_rule_prints_the_effective_date_of_its_latest_history_entry():
    assert states.effective_date(oar(RULE), "rule", "oregon") == "2016-11-01"


def test_a_division_has_no_single_effective_date_even_when_its_rules_print_the_word():
    assert states.effective_date(oar(DIVISION), "rule", "oregon") is None


def test_a_rule_whose_latest_entry_is_filed_with_a_later_effective_date_reads_that_date():
    text = "581-017-0001\nX\nHistory:\nODE 11-2012, f. 3-30-12, cert. ef. 4-2-12\nODE 14-2011(Temp), f. & cert. ef. 10-31-11 thru 4-28-12\n"
    assert states.effective_date(text, "rule", "oregon") == "2012-04-02"


def test_a_history_entry_with_no_effective_date_prints_none():
    assert states.effective_date("581-017-0001\nX\nHistory:\nODE 1-1992, f. 5-1-92\n", "rule", "oregon") is None


def test_the_rule_notes_say_what_was_removed():
    assert "bookmark" not in oar(RULE)
    assert "site navigation" in states.hook("oregon", "notes")(RULE_SRC, "html", oar(RULE))


@pytest.mark.parametrize("entry, want", [
    ("TSPC 19-2023, amend filed 10/23/2023, effective 11/01/2023", "2023-11-01"),    # 584-230-0030, as printed 2026-11-19
    ("ODE 155-2019, adopt filed 12/16/2019, effective 12/16/2019", "2019-12-16"),    # 581-017-0601
    ("CCWD 1-2026, minor correction filed 10/21/2026, effective 10/21/2026", "2026-10-21"),   # 589-006-0300
])
def test_a_history_entry_printed_with_four_digit_years_is_read_the_same_way(entry, want):
    assert states.effective_date(f"581-017-0001\nX\nHistory:\n{entry}\nPlease use this link\n", "rule", "oregon") == want


def test_a_rule_page_is_read_by_the_tree_reader_so_a_greater_than_sign_in_an_attribute_is_not_text():
    """#116 item 2: the OAR flattener is `html_reader`, not a tag-stripping regex (which ends a tag at the `>` inside an
    attribute value and keeps the rest of the tag as words), in a single rule and in a division."""
    marked = RULE.replace(b"The following entities shall", b'The <a title="a>b">following</a> entities shall', 1)
    assert marked != RULE
    assert oar(marked) == oar(RULE)
