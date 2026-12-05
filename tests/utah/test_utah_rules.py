"""Seam: src.states (to_text) for the Utah State Board of Education's rule pages (schools.utah.gov/adminrules/R277-NNN.php).
The fixture is the unchanged bytes fetched 2026-12-04 through the corpus Fetcher: R277-914, Career and Technical Student
Organizations. The page holds the rule text in one panel beside a sidebar of contacts and related rules, which are not
the rule."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "utah"
R914 = (FIX / "r277-914.html").read_bytes()


def usbe_rule(raw):
    return states.to_text(raw, "html", "rule", jurisdiction="utah", host="schools.utah.gov")


def test_a_rule_page_is_the_rule_text_from_its_title_to_its_authority_line():
    lines = usbe_rule(R914).splitlines()
    assert lines[:3] == ["R277. Education, Administration.",
                         "R277-914. Career and Technical Student Organizations.",
                         "R277-914-1. Authority and Purpose."]
    assert lines[-4:] == ["KEY: secondary education, career and technical education",
                          "Date of Last Change: November 8, 2021",
                          "Notice of Continuation: September 9, 2021",
                          "Authorizing, and Implemented or Interpreted Law: 53E-3-507(1); 53E-3-507(3); 53E-3-401(4)"]


def test_the_sidebar_contacts_and_related_rules_are_not_the_rule():
    text = usbe_rule(R914)
    assert "Contact Information" not in text
    assert "Related Federal Law" not in text


def test_a_rule_page_is_the_cited_rule_when_it_prints_the_rules_title():
    src = {"id": "ut-r277-914", "jurisdiction": "utah", "doc_type": "rule", "citation": "R277-914",
           "title": "R277-914. Career and Technical Student Organizations."}
    states.check_identity(src, usbe_rule(R914), "html")


def test_a_page_for_another_rule_is_not_the_cited_rule():
    src = {"id": "ut-r277-911", "jurisdiction": "utah", "doc_type": "rule", "citation": "R277-911",
           "title": "R277-911. Secondary Career and Technical Education."}
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src, usbe_rule(R914), "html")


# ---- a CTE-specific section of a general rule (spec, Out: general education law) ---------------------------
# R277-705 (Secondary School Completion and Diplomas) and R277-309 (Appropriate Licensing and Assignment of
# Teachers) are general education law; only R277-705-6 and R277-309-4 carry CTE provisions.
R705 = (FIX / "r277-705.html").read_bytes()
R309 = (FIX / "r277-309.html").read_bytes()


def sliced(raw, start, end_before):
    return states.to_text(raw, "html", "rule", jurisdiction="utah", host="schools.utah.gov",
                          slice_={"section_start": start, "section_end_before": end_before})


def test_a_section_slice_is_the_rules_title_lines_the_section_and_the_authority_lines():
    lines = sliced(R705, "R277-705-6.", "R277-705-7.").splitlines()
    assert lines[:3] == ["R277. Education, Administration.",
                         "R277-705. Secondary School Completion and Diplomas.",
                         "R277-705-6. Career Development Credentials."]
    assert any("CTE Work Based Learning internship" in l for l in lines)
    assert not any(l.startswith(("R277-705-5.", "R277-705-7.", "(1) An adult education student")) for l in lines)
    assert lines[-4].startswith("KEY:") and lines[-3].startswith("Date of Last Change:")


def test_a_slice_that_runs_to_the_last_section_ends_before_the_authority_lines_and_keeps_them():
    text = sliced(R309, "R277-309-4.", "KEY:")
    lines = text.splitlines()
    assert lines[2].startswith("R277-309-4. Appropriate Licenses")
    assert "R277-309-3." not in text
    assert sum(l.startswith("KEY:") for l in lines) == 1 and lines[-1].startswith("Authorizing, and Implemented")


def test_a_slice_whose_start_is_not_on_the_page_is_refused():
    with pytest.raises(ValueError, match="begins 0 lines"):
        sliced(R705, "R277-705-99.", "R277-705-7.")


def test_a_slice_whose_end_is_not_after_its_start_is_refused():
    with pytest.raises(ValueError, match="does not begin a line after"):
        sliced(R705, "R277-705-6.", "R277-705-2.")
