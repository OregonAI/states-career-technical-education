"""Seam: src.states (to_text, check_identity) for the CTE provisions inside State Board of Education rules that are
otherwise general law (a subsection of 43-64, three provisions of 43-234, a paragraph of 43-172). The fixture is that
Chapter 43 PDF's pages 1, 22, 23, 59, 95, 96, 97, 99 and 100, cut from the bytes fetched 2026-12-04 through the corpus
Fetcher. A fragment prints no rule heading of its own: its citation names the rule and the subdivision."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "south-carolina"
PAGES = (FIX / "chapter-43-cte-fragments.pdf").read_bytes()

H_43_64 = {"section_start": "H.      Career and Technology (CTE) Center Director",
           "section_end_before": "II.    INSTRUCTIONAL SERVICE FIELDS"}
H3_43_234 = {"section_start": "3. Locally designed Career and Technical Education (CATE) courses funded with state or federal\n"
                              "CATE monies must be approved by the SCDE’s CATE office.",
             "section_end_before": "I. A school may award credit for the American Sign Language course as the required unit in a"}
B_43_234 = {"section_start": "B.        Career and Technology Education Completers",
            "section_end_before": "C.        Student Records"}


def fragment(slice_):
    return states.to_text(PAGES, "pdf", "rule", jurisdiction="south-carolina", slice_=slice_, host="www.scstatehouse.gov")


def src(cite, identity):
    return {"id": "sc-reg-test", "jurisdiction": "south-carolina", "doc_type": "rule", "citation": cite,
            "title": identity, "identity_text": identity}


def test_a_subsection_is_the_printed_lines_from_its_letter_heading_to_the_next_heading_at_its_level():
    lines = fragment(H_43_64).splitlines()
    assert lines[0].split() == "H. Career and Technology (CTE) Center Director".split()
    assert lines[-1].lstrip().startswith("school district administrator, postsecondary administrator, or business administrator.")
    assert "INSTRUCTIONAL SERVICE FIELDS" not in "\n".join(lines)


def test_a_two_line_item_is_cut_by_a_marker_of_two_lines():
    lines = fragment(H3_43_234).splitlines()
    assert lines[0].lstrip().startswith("3. Locally designed Career and Technical Education")
    assert lines[1].lstrip().startswith("CATE monies must be approved")
    assert len(lines) == 2


def test_a_fragment_is_the_cited_provision_when_it_prints_no_rule_heading():
    states.check_identity(src("S.C. Code Regs. 43-64(H)", "Career and Technology (CTE) Center Director"),
                          fragment(H_43_64), "pdf")
    states.check_identity(src("S.C. Code Regs. 43-234(H)(3)", "Locally designed Career and Technical Education"),
                          fragment(H3_43_234), "pdf")
    states.check_identity(src("S.C. Code Regs. 43-234(B)", "Career and Technology Education Completers"),
                          fragment(B_43_234), "pdf")


def test_a_fragment_that_runs_into_another_rule_is_refused():
    # 43-64 as a whole, 43-63 included: the text prints rule headings, so it is not one subdivision of one rule.
    whole = {"section_start": "H.      Career and Technology (CTE) Center Director",
             "section_end_before": "(end of file)"}
    text = fragment(whole) + "43–65.   Another rule.\n"
    with pytest.raises(ValueError, match="is not S.C. Code Regs. 43-64"):
        states.check_identity(src("S.C. Code Regs. 43-64(H)", "Center Director"), text, "pdf")


def test_a_whole_rule_citation_still_needs_its_one_heading():
    with pytest.raises(ValueError, match="is not S.C. Code Regs. 43-64"):
        states.check_identity(src("S.C. Code Regs. 43-64", "Center Director"), fragment(H_43_64), "pdf")


V_A_43_234 = {"section_start": "A.   Career Clusters", "section_end_before": "B.     Schools must also offer instruction in each of the following areas:"}
V_B3_43_234 = {"section_start": "3. Career and technology education: Schools must offer CATE courses. Students who plan to",
               "section_end_before": "4. Driver education: Schools must provide a complete program of driver education, including"}
B4_43_172 = {"section_start": "4.   Specific qualifications criteria for career and technical education",
             "section_end_before": "II.    Audits"}


@pytest.mark.parametrize("slice_, first, last", [
    (V_A_43_234, "A.   Career Clusters", "Transportation, Distribution, and Logistics"),
    (V_B3_43_234, "3. Career and technology education:", "leading to a career goal."),
    (B_43_234, "B.        Career and Technology Education Completers", "results annually to the SCDE for the purpose of federal and state accountability requirements."),
    (B4_43_172, "4.   Specific qualifications criteria for career and technical education", "or its equivalent."),
])
def test_each_cte_provision_is_cut_between_its_own_first_line_and_the_line_before_the_next_provision(slice_, first, last):
    lines = fragment(slice_).splitlines()
    assert lines[0].split()[:len(first.split())] == first.split()
    assert lines[-1].split()[-3:] == last.split()[-3:]
    assert "\f" not in "\n".join(lines)


def test_a_fragment_has_no_effective_date_because_it_prints_no_history_note():
    assert states.effective_date(fragment(H_43_64), "rule", "south-carolina") is None
