"""Seam: src.states (to_text, check_identity, effective_date) for the TEA rule files: 19 TAC Chapter 127 (one PDF per
subchapter) and sections of 19 TAC Chapter 74, Subchapter AA, which the Commissioner's rules file prints as one PDF.

Fixtures, unchanged bytes fetched through the corpus Fetcher on 2026-12-04: tac-127-subchapter-a.pdf (ch127a.pdf, one
section) and tac-74-subchapter-aa.pdf (ch074aa.pdf, sections 74.1001, 74.1003, 74.1005 and 74.1007)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "texas"
AA = (FIX / "tac-74-subchapter-aa.pdf").read_bytes()
CH127A = (FIX / "tac-127-subchapter-a.pdf").read_bytes()

S1003 = {"section_start": "§74.1003. Industry-Based Certifications for Public School Accountability.",
         "section_end_before": "§74.1005. College and Career Funding and Reimbursements."}
S1005 = {"section_start": "§74.1005. College and Career Funding and Reimbursements.",
         "section_end_before": "§74.1007. College, Career, or Military Readiness Outcomes Bonus."}


def cut(slice_, raw=AA):
    return states.to_text(raw, "pdf", "rule", jurisdiction="texas", slice_=slice_, host="tea.texas.gov")


def test_a_section_runs_from_its_heading_to_the_line_before_the_next_sections_heading():
    text = cut(S1003)
    assert text.startswith("§74.1003. Industry-Based Certifications for Public School Accountability.\n")
    assert "Source: The provisions of this §74.1003 adopted to be effective January 3, 2018" in text
    assert "§74.1005" not in text.replace("(relating to §74.1005", "")
    assert "College Readiness Vertical Team" not in text


def test_the_last_section_of_the_file_that_ends_the_slice_is_not_in_it():
    text = cut(S1005)
    assert text.startswith("§74.1005. College and Career Funding and Reimbursements.\n")
    assert "College, Career, or Military Readiness Outcomes Bonus" not in text
    assert "advanced CTE course" in text


def test_a_marker_the_file_does_not_print_is_an_error_not_a_guess():
    with pytest.raises(ValueError, match="section_start"):
        cut({**S1003, "section_start": "§74.1099. No Such Section."})


def test_a_single_section_takes_the_effective_date_of_its_latest_amendment_as_its_source_note_prints_it():
    assert states.effective_date(cut(S1003), "rule", "texas") == "2025-06-11"
    assert states.effective_date(cut(S1005), "rule", "texas") == "2026-05-24"      # "amended to be effective May 24, 2026"


def test_a_single_section_with_one_source_note_takes_the_date_it_was_adopted():
    text = states.to_text(CH127A, "pdf", "rule", jurisdiction="texas", host="tea.texas.gov")
    assert states.effective_date(text, "rule", "texas") == "2023-08-01"


def test_a_file_of_many_sections_prints_many_dates_and_gets_none():
    whole = states.to_text(AA, "pdf", "rule", jurisdiction="texas", host="tea.texas.gov")
    assert states.effective_date(whole, "rule", "texas") is None


def rule(citation, title, **more):
    return {"id": "tx-rule-x", "jurisdiction": "texas", "doc_type": "rule", "citation": citation, "title": title,
            "identity_text": more.pop("identity_text", title), "format": "pdf", **more}


def whole(raw):
    return states.to_text(raw, "pdf", "rule", jurisdiction="texas", host="tea.texas.gov")


def test_a_subchapter_file_is_accepted_as_the_subchapter_its_entry_cites():
    entry = rule("19 TAC Chapter 127, Subchapter A", "Subchapter A. Middle School")
    states.check_identity(entry, whole(CH127A))


def test_another_subchapter_or_chapter_is_refused_though_it_prints_the_same_chapter_heading():
    with pytest.raises(ValueError, match="Subchapter B"):
        states.check_identity(rule("19 TAC Chapter 127, Subchapter B", "Subchapter B. High School"), whole(CH127A))
    with pytest.raises(ValueError, match="Chapter 74"):
        states.check_identity(rule("19 TAC Chapter 74, Subchapter AA", "Subchapter AA. Commissioner's Rules on College and Career Readiness"),
                              whole(CH127A))


def test_a_section_slice_is_accepted_only_when_it_prints_that_one_sections_heading():
    entry = rule("19 TAC §74.1003", "§74.1003. Industry-Based Certifications for Public School Accountability",
                 identity_text="Industry-Based Certifications for Public School Accountability")
    states.check_identity(entry, cut(S1003))
    with pytest.raises(ValueError, match="74.1003"):
        states.check_identity(entry, cut(S1005))
    with pytest.raises(ValueError, match="74.1003"):
        states.check_identity(entry, whole(AA))          # four sections: not the one the entry cites


def test_a_subchapter_whose_own_heading_is_absent_is_refused_by_the_state_check_even_if_the_identity_text_is_found():
    # identity_text "Chapter 127" is in the file, so the shared check passes: only the state's own heading check can refuse
    entry = rule("19 TAC Chapter 127, Subchapter B", "Subchapter B. High School", identity_text="Chapter 127")
    with pytest.raises(ValueError, match="no 'Subchapter B.' heading"):
        states.check_identity(entry, whole(CH127A))
