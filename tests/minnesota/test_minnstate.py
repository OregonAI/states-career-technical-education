"""Seam: src.states.to_text, check_identity, effective_date and source_version for Minnesota State pages (Board policy,
System procedures, the Perkins Operational Guide and the CTE site). Fixtures are real bytes fetched 2026-11-19:
the `main#content` region of the pages for Board Policy 3.30, System Procedure 3.36.1 (cut after the start of Part 3,
subpart C), Operational Guide section 8, the programs-of-study guide (cut after its first paragraphs) and the first
part of the accountability resources page."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "minnesota"
POLICY = (FIX / "policy-3-30.html").read_bytes()
PROCEDURE = (FIX / "procedure-3-36-1-excerpt.html").read_bytes()
GUIDE_S8 = (FIX / "guide-s8.html").read_bytes()
POS_GUIDE = (FIX / "pos-guide-excerpt.html").read_bytes()
ACCOUNTABILITY = (FIX / "accountability-excerpt.html").read_bytes()
FULL_PAGE = (FIX / "guide-s4-full-page.html").read_bytes()   # the whole page: site header, menu, feedback panel, footer, scripts

POLICY_SRC = {"id": "mn-policy-3-30", "jurisdiction": "minnesota", "doc_type": "policy",
              "citation": "Minnesota State Board Policy 3.30", "title": "3.30 Program Advisory Committees"}
SLICE = {"section_start": "Part 3. Authorized Academic Awards.",
         "section_end_before": "Subpart C. Program Credit Length Waivers for Associate and Baccalaureate Degrees"}
PROCEDURE_SRC = {"id": "mn-procedure-3-36-1", "jurisdiction": "minnesota", "doc_type": "procedure",
                 "citation": "Minnesota State System Procedure 3.36.1", "slice": SLICE,
                 "title": "System Procedure 3.36.1 Academic Programs (Part 3, authorized academic awards, subparts A and B)",
                 "identity_text": "System Procedure 3.36.1 Academic Programs"}


def page(raw, doc_type="procedure", slice_=None):
    return states.to_text(raw, "html", doc_type, jurisdiction="minnesota", slice_=slice_, host="www.minnstate.edu")


def test_a_policy_is_its_heading_and_body_without_the_menu_footer_and_scripts():
    lines = page(POLICY, "policy").splitlines()
    assert lines[:6] == ["3.30 Program Advisory Committees", "Board Policies", "Chapter 3 - Educational Policies",
                         "Part 1. Purpose",
                         "To establish consistent practices for creating and operating college and university "
                         "program advisory committees.", "Part 2. Definitions"]
    assert "- Identifies college program needs and opportunities," in lines
    text = "\n".join(lines)
    for furniture in ("Page Menu", "Apply Today", "Employee Resources", "jquery"):
        assert furniture not in text


def test_a_policy_prints_its_implementation_date_and_last_review():
    text = page(POLICY, "policy")
    assert states.effective_date(text, "policy", "minnesota") == "2005-06-14"
    assert states.source_version(text, "policy", "minnesota", "html") == "Date of Last Review: 06/22/22"


def test_a_page_that_prints_zeros_for_its_review_date_has_no_version():
    text = page(GUIDE_S8)
    assert "Date of Last Review: 0/0/0" in text
    assert states.source_version(text, "procedure", "minnesota", "html") == ""
    assert states.effective_date(text, "procedure", "minnesota") == "2026-07-01"


def test_an_image_with_alternative_text_is_written_as_its_alt_text():
    assert ("[Image: Pie chart showing Perkins V Title I fund distribution: 85 percent formula distribution to local "
            "consortia, 10 percent for state leadership, and 5 percent for state administration.]") in page(GUIDE_S8)


def test_a_banner_carousel_before_the_heading_is_not_text():
    text = page(POS_GUIDE)
    assert text.splitlines()[0] == "State-Recognized Programs of Study User Guide"
    assert "Students image cover" not in text


def test_a_table_is_one_line_per_row_and_an_accordion_heading_is_a_line():
    lines = page(ACCOUNTABILITY).splitlines()
    assert "Postsecondary Accountability Definitions" in lines
    assert "Term | Statute Definition | Operational Definition" in lines
    assert any(l.startswith("CTE Participant | The term ‘CTE participant’ means an individual who completes") for l in lines)
    assert not any("border-collapse" in l for l in lines)           # the embedded stylesheet is not text


def test_a_procedure_slice_is_the_page_heading_and_the_lines_of_the_cited_parts():
    lines = page(PROCEDURE, slice_=SLICE).splitlines()
    assert lines[:3] == ["System Procedure 3.36.1 Academic Programs", "Part 3. Authorized Academic Awards.",
                         "Subpart A. College and university award authority"]
    assert any(l.startswith("1. Undergraduate certificate. An undergraduate certificate is awarded upon completion of a 9 to 30 credit")
               for l in lines)
    assert not any(l.startswith("Subpart C. Program Credit Length") for l in lines)
    assert not any(l.startswith("Part 1.") for l in lines)


def test_a_slice_whose_start_is_missing_is_refused():
    with pytest.raises(ValueError, match="begins 0 lines"):
        page(PROCEDURE, slice_={**SLICE, "section_start": "Part 9. Nothing."})


def test_a_slice_whose_end_is_missing_is_refused():
    with pytest.raises(ValueError, match="does not begin a line"):
        page(PROCEDURE, slice_={**SLICE, "section_end_before": "Subpart Z."})


def test_a_hook_that_ignored_the_slice_would_be_refused_by_the_shared_flow():
    """to_text(..) is the shared entry point: the sliced text must differ from the whole page's."""
    whole = page(PROCEDURE)
    assert page(PROCEDURE, slice_=SLICE) != whole


def test_a_page_without_main_content_is_refused():
    with pytest.raises(ValueError, match="main#content"):
        page(b"<html><body><main><p>Request blocked</p></main></body></html>")


def test_the_policy_and_the_procedure_are_accepted_as_themselves_and_not_as_each_other():
    states.check_identity(POLICY_SRC, page(POLICY, "policy"), "html")
    states.check_identity(PROCEDURE_SRC, page(PROCEDURE, slice_=SLICE), "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(POLICY_SRC, page(PROCEDURE, slice_=SLICE), "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(PROCEDURE_SRC, page(POLICY, "policy"), "html")


def test_a_whole_page_is_its_main_region_without_the_header_menu_feedback_panel_footer_and_scripts():
    """The other fixtures are cut to `main#content`; this one is the whole of the Operational Guide section 4 page,
    so the test fails if the reader renders the page instead of the region, or stops dropping the feedback panel."""
    html = FULL_PAGE.decode("utf-8")
    for furniture in ("Page Menu", "Apply Today", "Employee Resources", "jquery", "<script", "Submit Your Feedback"):
        assert furniture in html
    text = page(FULL_PAGE)
    assert text.splitlines()[0] == "Section 4 - Minnesota Perkins Model"
    for furniture in ("Page Menu", "Apply Today", "Employee Resources", "jquery", "Submit Your Feedback"):
        assert furniture not in text


def test_the_notes_describe_the_markers_an_ordered_list_prints():
    """Procedure 3.36.1 prints `a.`, `A.` and `i.` for its lettered and roman lists (#97), so the notes name them."""
    text = states.hook("minnesota", "notes")(dict(PROCEDURE_SRC, url="https://www.minnstate.edu/x.html"), "html", "")
    assert "'- '" in text and "1., a., A., i. or I." in text
