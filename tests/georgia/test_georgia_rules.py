"""Seam: src.states.to_text and check_identity for a page of the Rules and Regulations of the State of Georgia
(rules.sos.ga.gov), a subject page whole or one rule or paragraph of it cut by `slice`. Fixtures are real bytes
fetched 2026-12-04: https://rules.sos.ga.gov/gac/160-4-10 whole; the pages for Subjects 160-1-4 and 160-5-1 with all
but three rules cut out (the heading, the three rules' bytes and the page's table of contents are the page's own)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "georgia"
SUBJECT = (FIX / "sos-160-4-10.html").read_bytes()
GRANTS = (FIX / "sos-160-1-4-excerpt.html").read_bytes()
GENERAL = (FIX / "sos-160-5-1-excerpt.html").read_bytes()
HOST = "rules.sos.ga.gov"


def rules(raw, slice_=None):
    return states.to_text(raw, "html", "rule", jurisdiction="georgia", slice_=slice_, host=HOST)


def test_a_subject_page_is_its_heading_then_each_rule_with_its_items_indented_under_it():
    lines = rules(SUBJECT).splitlines()
    assert lines == [
        "Subject 160-4-10 VOCATIONAL EVALUATION",
        "Rule 160-4-10-.01 Reserved",
        "Rule 160-4-10-.02 Vocational On-Site Program Review",
        "(1) Purpose. All vocational programs funded under the Carl D. Perkins Vocational and Technology Education "
        "Amendment of 1998, Public Law 105-332 shall be reviewed at least once every five years for the purpose of "
        "program improvement.",
        "(2) Requirements.",
        "  (a) When a review occurs, a local unit of administration shall:",
        "    1. Conduct a self-assessment prior to the arrival of the review team.",
        "    2. Prepare documentation based on the evaluation instruments for the review team.",
        "    3. Prepare an improvement plan that addresses the recommendations of the review team.",
        "    4. Report once a year on the progress made towards implementing the improvement plan.",
        "  (b) The local unit of administration shall recommend to the Department of Education staff to serve on "
        "review teams.",
        "  (c) The vocational program review can be conducted jointly with the Southern Association of Colleges and "
        "Schools evaluation of schools.",
        "Rule 160-4-10-.03 Repealed",
    ]


def test_a_rule_slice_is_the_subject_heading_then_the_rule_up_to_the_next_rule():
    lines = rules(GRANTS, {"section_start": "Rule 160-1-4-.14 ", "section_end_before": "Rule 160-1-4-.15 "}).splitlines()
    assert lines[:3] == ["Subject 160-1-4 GRANT PROGRAMS",
                         "Rule 160-1-4-.14 Career, Technical and Agriculture Education Grants",
                         "(1) Purpose of Program. This grant provides funds for educational programs that prepare high school "
                         "students to become academically and occupationally skilled graduates who will continue their "
                         "education and enter the technologically advanced work force. Funds are provided for programs "
                         "focusing on the expansion of the use of technology in career and technical education, "
                         "professional development, curriculum development, integrating academics and career/technical "
                         "studies, developing partnerships with area technical colleges, postsecondary schools, business "
                         "and industry, and parents, nontraditional training and employment, equipment for new/modified "
                         "programs, career, technical and agricultural education (CTAE) assessments, and industry "
                         "certification programs. Funds are also awarded to support the following program areas: Perkins "
                         "IV-Program Improvement Grant, Perkins IV-Professional Development Grant, Perkins IV-Education and "
                         "Career Partnership Grant, CTAE Supervision Grant, Ag Young Farmer Grant, Ag Food Processing "
                         "Grant, CTAE Extended-Year Grant, Career-Related Grant, CTE High Schools that Work Grant, Ag "
                         "Extended-Year Grant, CTAE Apprenticeship Grant, Industry Certification Grant, Ag Extended-Day "
                         "Grant, CTAE Extended Day Grant, CTAE FCCLA Grant, Middle School Support Grant, and Capital "
                         "Equipment Grant."]
    assert lines[-1].startswith("(5) Directions and Deadlines for Applying. By April of each year")
    assert lines[-1].endswith("Atlanta, Georgia 30334.")
    assert not any("Terminated" in l for l in lines)


def test_a_paragraph_slice_is_the_subject_and_rule_headings_then_the_paragraph_without_its_indent():
    lines = rules(GENERAL, {"section_start": "(d) Awarding Units of Credit for Career, Technical",
                            "section_end_before": "(e) Awarding Units of Credit for Mathematics"}).splitlines()
    assert lines[:2] == ["Subject 160-5-1 REGIONAL EDUCATIONAL SERVICES",
                         "Rule 160-5-1-.15 Awarding Units of Credit and Acceptance of Transfer Credit and/ or Grades"]
    assert lines[2] == ("(d) Awarding Units of Credit for Career, Technical and Agricultural Education (CTAE) courses "
                        "with Embedded Academic Core Standards.")
    assert lines[3].startswith("  1. Local boards of education shall award course credit for the CTAE course")
    assert lines[-1].endswith("unless the student has already passed such EOC assessment.")
    assert not any("Mathematics Courses for Students Receiving" in l for l in lines)


def test_a_slice_whose_start_or_end_is_not_on_the_page_is_refused():
    with pytest.raises(ValueError, match="begins no line"):
        rules(GRANTS, {"section_start": "Rule 160-1-4-.99 ", "section_end_before": "Rule 160-1-4-.15 "})
    with pytest.raises(ValueError, match="begins no line"):
        rules(GRANTS, {"section_start": "Rule 160-1-4-.14 ", "section_end_before": "Rule 160-1-4-.99 "})


def test_a_page_that_is_not_a_rules_page_is_refused():
    with pytest.raises(ValueError, match="doc-content"):
        rules(b"<html><body><h1>Access denied</h1></body></html>")


SRC = {"id": "ga-rule-160-4-10", "jurisdiction": "georgia", "doc_type": "rule", "format": "html",
       "title": "Subject 160-4-10 VOCATIONAL EVALUATION"}


def test_a_rules_page_is_the_cited_one_only_when_its_own_heading_line_is_printed():
    text = rules(SUBJECT)
    states.check_identity(SRC, text)
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "Subject 160-4-3 SECONDARY VOCATIONAL EDUCATION"}, text)
    # a title that is only mentioned inside a rule is not its heading
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "Vocational On-Site Program Review"}, text)


GRANTS_668 = (FIX / "sos-668-1.html").read_bytes()      # real bytes fetched 2026-12-04: https://rules.sos.ga.gov/gac/668-1


def test_running_text_keeps_the_spacing_the_page_prints_around_a_link_and_a_bold_lead_in():
    lines = rules(GRANTS_668, {"section_start": "Rule 668-1-.01 ",
                               "section_end_before": "Rule 668-1-.02 "}).splitlines()
    assert lines[0] == "Chapter 668-1 GRANT PROGRAMS"
    # the page prints `O.C.G.A.  <a>20-4-14</a>.`: the period follows the link with no space
    assert lines[2] == "(1) Statutory Authority. O.C.G.A. 20-4-14."
    # `<B>Purpose. </B>The purpose`: the space is inside the bold element
    assert lines[3].startswith("(2) Purpose. The purpose of this program is to provide postsecondary technical education")
