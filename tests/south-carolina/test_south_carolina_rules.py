"""Seam: src.states (to_text, check_identity, effective_date) for State Board of Education regulations, which the
General Assembly posts as one PDF per chapter (scstatehouse.gov/coderegs/Chapter 43.pdf, 174 pages). The fixture
is that PDF's pages 1, 13-20, 100 and 102-103 (page 1 prints the chapter heading), cut from the bytes fetched
2026-12-04 through the corpus Fetcher."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "south-carolina"
CHAPTER_43 = (FIX / "chapter-43-pages.pdf").read_bytes()

R_63 = {"section_start": "43–63. Requirements for Career and Technology Education Work–Based Certification.",
        "section_end_before": "43–64. Requirements for Certification at the Advanced Level."}
R_236 = {"section_start": "43–236. Career or Technology Centers/Comprehensive High Schools.",
         "section_end_before": "43–237.1. Adult Education Program."}


def rule(slice_):
    return states.to_text(CHAPTER_43, "pdf", "rule", jurisdiction="south-carolina", slice_=slice_,
                          host="www.scstatehouse.gov")


def test_a_rule_is_the_printed_lines_from_its_heading_to_the_line_before_the_next_rule():
    lines = rule(R_236).splitlines()
    assert lines[0].split() == "43–236. Career or Technology Centers/Comprehensive High Schools.".split()
    assert lines[1].lstrip().startswith("Career or technology centers and/or comprehensive high schools shall")
    assert lines[-1].lstrip().startswith("No. 2, eff February 28, 2003; State Register Volume 41, Issue No. 5")
    assert "43–237.1" not in "\n".join(lines)


def test_a_long_rule_that_crosses_pages_is_whole_and_in_source_order():
    text = rule(R_63)
    assert text.splitlines()[0].split()[0] == "43–63."
    assert text.index("A.     POLICIES AND REGULATIONS GOVERNING CERTIFICATION") < text.index("J.    GUIDELINES")
    assert text.rstrip().endswith("Register Volume 26, Issue No. 7, eff July 26, 2002.")
    assert "\f" not in text


def test_a_marker_that_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="is not printed"):
        rule({"section_start": "43–999. Not a rule.", "section_end_before": R_63["section_end_before"]})


def test_a_pdf_that_is_not_the_chapter_is_refused():
    # SCDE's one-page Supplementing versus Supplanting notice: a real PDF that prints no chapter heading.
    other = (FIX / "supplanting-vs-supplementing.pdf").read_bytes()
    with pytest.raises(ValueError, match="not the State Board of Education regulations"):
        states.to_text(other, "pdf", "rule", jurisdiction="south-carolina", slice_=R_63, host="www.scstatehouse.gov")


R_63_SRC = {"id": "sc-reg-43-63", "jurisdiction": "south-carolina", "doc_type": "rule",
            "citation": "S.C. Code Regs. 43-63",
            "title": "Requirements for Career and Technology Education Work-Based Certification (S.C. Code Regs. 43-63)",
            "identity_text": "Requirements for Career and Technology Education Work–Based Certification"}


def test_a_rule_slice_is_the_cited_rule_when_its_one_heading_is_that_number():
    states.check_identity(R_63_SRC, rule(R_63), "pdf")


def test_a_slice_of_another_rule_is_not_the_cited_rule():
    with pytest.raises(ValueError, match="is not S.C. Code Regs. 43-63"):
        states.check_identity(R_63_SRC | {"identity_text": "Career or Technology Centers"}, rule(R_236), "pdf")


def test_a_rule_citation_the_hook_does_not_know_is_refused():
    with pytest.raises(ValueError, match="cannot check"):
        states.check_identity(R_63_SRC | {"citation": "R 43-63"}, rule(R_63), "pdf")


def test_a_rules_effective_date_is_the_last_date_its_history_note_prints():
    # 43-63's note lists amendments eff 1993, 1998 and 2002; the last is eff July 26, 2002. 43-236's last is eff May 26, 2017.
    assert states.effective_date(rule(R_63), "rule", "south-carolina") == "2002-07-26"
    assert states.effective_date(rule(R_236), "rule", "south-carolina") == "2017-05-26"


def test_a_statute_gets_no_effective_date():
    assert states.effective_date("HISTORY: 2005 Act No. 88, SECTION 1, eff May 27, 2005.", "statute", "south-carolina") is None
