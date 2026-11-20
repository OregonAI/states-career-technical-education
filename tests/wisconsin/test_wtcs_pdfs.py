"""Seam: src.states (to_text, check_identity, effective_date, source_version) for the two single-column PDFs the
Wisconsin Technical College System posts and that are cut into documents: the Board Policy Manual (one document per
policy) and the Perkins V state plan (one per plan block and appendix). Fixtures, whole pages of the fetched files
(pdfseparate/pdfunite, content unchanged):
  policy-excerpt.pdf = pages 3 and 4 (contents list), 15, 16 and 17 (Policy #300 and #301), 22 and 23 (Policy #317 and
                       #321), 25 and 26 (Policy #323 and the start of #400) of WTCS-Board-Policy-Manual.pdf
  plan-excerpt.pdf   = pages 1 (a picture, no text layer), 2 (cover), 3 and 4 (contents list) and 91 (Appendix C) of
                       Perkins-V-State-of-Wisconsin-Plan-April-2026.pdf
  plan-blocks-excerpt.pdf = its pages 8 and 9 (B.1.a, with a page break inside the prompt), 54 (C.6-7), 57 and 58 (D.2 and
                       D.3, with a page break inside the prompt); the pages are not adjacent in the file
  plan-picture-page.pdf   = page 1 of the same file alone (a picture, no text layer)
  plan-picture-inside.pdf = its pages 2, 1 and 3 in that order (a picture page between two text pages)"""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "wisconsin"
POLICY = (FIX / "policy-excerpt.pdf").read_bytes()
PLAN = (FIX / "plan-excerpt.pdf").read_bytes()
BLOCKS = (FIX / "plan-blocks-excerpt.pdf").read_bytes()
PICTURE = (FIX / "plan-picture-page.pdf").read_bytes()
PICTURE_INSIDE = (FIX / "plan-picture-inside.pdf").read_bytes()


def policy(start, end, raw=POLICY):
    return states.to_text(raw, "pdf", "policy", jurisdiction="wisconsin",
                          slice_={"section_start": start, "section_end_before": end}, host="www.wtcsystem.edu")


def plan(start, end):
    return states.to_text(PLAN, "pdf", "perkins_plan", jurisdiction="wisconsin",
                          slice_={"section_start": start, "section_end_before": end}, host="www.wtcsystem.edu")


def test_a_policy_runs_from_its_heading_to_the_line_before_the_next_policy_and_skips_the_contents_entry():
    text = policy("Policy #300", "Policy #301")
    lines = text.splitlines()
    assert lines[:3] == ["Policy #300 – Apprentice-Related Technical Instruction", "Adopted February 28, 1966",
                         "Current Revision April 2, 2008"]
    assert "Tuition Provisions" in text and "Policy #301" not in text
    assert "....." not in text


def test_a_policy_that_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="Policy #999"):
        policy("Policy #999", "Policy #301")


def test_the_policy_manual_prints_adoption_and_revision_dates_as_the_version_and_no_effective_date():
    text = policy("Policy #300", "Policy #301")
    assert states.effective_date(text, "policy", "wisconsin") is None
    assert states.source_version(text, "policy", "wisconsin", "pdf") == "Adopted February 28, 1966; Current Revision April 2, 2008"


def test_a_policy_that_prints_effective_instead_of_adopted_has_an_effective_date_and_no_version():
    text = policy("Policy #317", "Policy #321")
    assert text.splitlines()[:2] == ["Policy #317 – High School-Age Youth Services", "Effective November 29, 1989"]
    assert states.effective_date(text, "policy", "wisconsin") == "1989-11-29"
    assert states.source_version(text, "policy", "wisconsin", "pdf") == ""


def test_the_category_heading_the_manual_prints_before_the_next_policy_is_not_part_of_the_last_one():
    text = policy("Policy #323", "Policy #400")
    assert text.rstrip().splitlines()[-1].strip() == "25"          # the page number, not `Finance`
    assert "Finance" not in text.splitlines()[-3:]
    assert policy("Policy #300", "Policy #301").rstrip().endswith("16")


def test_policy_identity_is_the_heading_and_the_title():
    src = {"id": "wi-wtcs-policy-300", "jurisdiction": "wisconsin", "doc_type": "policy", "citation": "WTCS Board Policy #300",
           "title": "Policy #300 – Apprentice-Related Technical Instruction",
           "slice": {"section_start": "Policy #300", "section_end_before": "Policy #301"}}
    states.check_identity(src, policy("Policy #300", "Policy #301"), "PDF")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**src, "title": "Policy #300 – Something Else"}, policy("Policy #300", "Policy #301"), "PDF")


def test_the_plans_cover_begins_at_its_heading_and_ends_before_the_contents_page():
    text = plan("I. COVER PAGE", "Contents")
    lines = text.splitlines()
    assert lines[0].split() == ["I.", "COVER", "PAGE"]
    assert any("Wisconsin Technical" in l for l in lines)
    assert "4/21/2026" in text
    assert not any(l.strip() == "Contents" for l in lines)


def test_a_picture_page_before_the_cut_is_not_in_it_and_a_text_less_page_inside_a_cut_is_refused():
    from src.states import wisconsin
    plan("I. COVER PAGE", "Contents")                       # page 1 of the plan is a picture and lies before the cover
    pages = [["a heading", "text"], [""], ["more text", "next heading"]]
    assert wisconsin._empty_pages_inside(pages, 0, 5) == [2]
    assert wisconsin._empty_pages_inside(pages, 2, 5) == []
    assert wisconsin._empty_pages_inside([[""], ["a", "b"]], 0, 3) == []


def block(start, end):
    return states.to_text(BLOCKS, "pdf", "perkins_plan", jurisdiction="wisconsin",
                          slice_={"section_start": start, "section_end_before": end}, host="www.wtcsystem.edu")


def test_the_plan_guides_prompt_is_left_out_across_a_page_break_inside_it_and_the_numbered_title_stays():
    text = block("Wisconsin Workforce Needs and CTE Alignment (B.1.a.)", "Funding Adjustments for Secondary (C.5.)")
    lines = text.splitlines()
    assert lines[:3] == ["Wisconsin Workforce Needs and CTE Alignment (B.1.a.)", "B. Program Administration and Implementation",
                         "1. State\u2019s Vision for Education and Workforce Development"]
    assert "Provide a summary of State-supported" not in text and "(Section 122(d)(1) of Perkins)" not in text
    assert "development board" not in text.split("Achieving")[0]
    assert text.split("\n\n")[1].strip() == "4"                      # the page number stays where it fell
    assert "Achieving Wisconsin\u2019s vision of ensuring that all residents" in text


def test_two_prompts_with_the_guides_further_instruction_are_left_out_and_the_answer_stays():
    text = block("Waiver Requests, Reserve Funds and Fiscal Effort (C.6-7)", "State Determined Levels of Performance (D.2.)")
    assert "waiver" not in text and "Perkins IV" not in text
    assert "Numerator" in text


def test_a_prompt_that_runs_over_a_page_break_after_a_dash_and_the_guides_extra_paragraph_are_left_out():
    text = block("statutory requirements, and alignment with goals (D.3.a-c.)", "[end of file]")
    assert text.splitlines()[:2] == ["statutory requirements, and alignment with goals (D.3.a-c.)", "D. Accountability for Results"]
    assert "Text Box" not in text and "describe the\nprocess that will be used to establish a baseline" not in text
    assert "Secondary\nThe Wisconsin secondary levels of performance meet" in text


def test_an_answer_that_follows_a_prompt_with_no_final_stop_is_not_taken_for_more_of_the_prompt():
    from src.states import wisconsin
    lines = ["Multilevel Partnerships (B.2.c.vi.)", "B. Program Administration and Implementation", "2. Implementing X",
             "    c. Describe how the eligible agency will\u2014", "       vi. support collaboration between schools and employers", "",
             "Multilevel partnerships provide meaningful collaboration."]
    assert wisconsin.without_plan_prompts(lines) == lines[:3] + ["", "Multilevel partnerships provide meaningful collaboration."]
    extras = ["Q (D.1.a-c.)", "D. Accountability", "1. Identify at least one of the", "following indicators\u2014", "     a. the percentage (Section 113 of Perkins).", "",
              "Include any other measure of student success (Section 113 of Perkins).", "", "Provide the eligible agency\u2019s definition.", "",
              "Secondary", "The answer."]
    assert wisconsin.without_plan_prompts(extras) == extras[:2] + ["", "", "", "Secondary", "The answer."]


def test_an_appendix_has_no_guide_prompt_and_is_read_whole():
    text = plan("Appendix C: FY 2023-24 Postsecondary Basic Grant Planning Amounts", "[end of file]")
    assert text.count("\n") > 20 and "Planning Amounts" in text


def test_a_text_less_page_inside_the_cut_is_refused_when_the_plan_is_cut():
    with pytest.raises(ValueError, match=r"page\(s\) 2 have no text layer"):
        states.to_text(PICTURE_INSIDE, "pdf", "perkins_plan", jurisdiction="wisconsin",
                       slice_={"section_start": "I. COVER PAGE", "section_end_before": "[end of file]"}, host="www.wtcsystem.edu")


def test_a_pdf_with_no_text_layer_at_all_is_refused_as_a_scan():
    with pytest.raises(ValueError, match="no text layer"):
        states.to_text(PICTURE, "pdf", "statute", jurisdiction="wisconsin",
                       slice_={"section_start": "38.32", "section_end_before": "38.33"}, host="docs.legis.wisconsin.gov")


def test_a_contents_entry_with_dot_leaders_is_never_taken_as_the_start_or_the_end_of_a_cut():
    from src.states import wisconsin
    lines = ["Policy #1 – A", "body", "Policy #1 ........ 5", "Policy #2 ........ 6", "more", "Policy #2 – B", "end"]
    assert wisconsin.cut_range(lines, "Policy #1", "Policy #2") == (0, 5)


def test_a_policy_whose_revision_date_is_a_month_and_a_year_prints_it_in_the_version():
    text = policy("Policy #323", "Policy #400")
    assert states.source_version(text, "policy", "wisconsin", "pdf") == "Adopted May 23, 1990; Current Revision July 1994"


def test_a_contents_entry_with_dot_leaders_is_not_the_heading_of_a_plan_block():
    with pytest.raises(ValueError, match="A.1."):
        plan("State Plan Development with Stakeholder Consultation (A.1.)", "Contents")


def test_the_last_appendix_runs_to_the_end_of_the_file():
    text = plan("Appendix C: FY 2023-24 Postsecondary Basic Grant Planning Amounts", "[end of file]")
    assert text.splitlines()[0] == "Appendix C: FY 2023-24 Postsecondary Basic Grant Planning Amounts"
    assert text.splitlines()[-1].strip() == "87"


def _cover(**kw):
    return {"id": "wi-perkins-plan-cover", "jurisdiction": "wisconsin", "doc_type": "perkins_plan",
            "citation": "Wisconsin Perkins V State Plan, April 2026 revision: I. Cover page",
            "title": "Strengthening Career and Technical Education for the 21st Century Act (Perkins) State Plan: I. COVER PAGE",
            "identity_text": "State Name: Wisconsin",
            "slice": {"section_start": "I. COVER PAGE", "section_end_before": "Contents"}, **kw}


def test_plan_identity_is_its_first_line_and_the_phrase_the_seed_names():
    text = plan("I. COVER PAGE", "Contents")
    states.check_identity(_cover(), text, "PDF")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(_cover(identity_text="Minnesota Office of Higher Education"), text, "PDF")
    src = _cover()
    with pytest.raises(ValueError, match="opens on"):
        states.check_identity({**src, "slice": {**src["slice"], "section_start": "Appendix A"}}, text, "PDF")


def test_a_plan_block_without_an_identity_phrase_must_print_its_title():
    text = plan("Appendix C: FY 2023-24 Postsecondary Basic Grant Planning Amounts", "[end of file]")
    src = {"id": "wi-perkins-plan-app-c", "jurisdiction": "wisconsin", "doc_type": "perkins_plan",
           "citation": "Wisconsin Perkins V State Plan, April 2026 revision: Appendix C",
           "title": "Appendix C: FY 2023-24 Postsecondary Basic Grant Planning Amounts",
           "slice": {"section_start": "Appendix C: FY 2023-24 Postsecondary Basic Grant Planning Amounts",
                     "section_end_before": "[end of file]"}}
    states.check_identity(src, text, "PDF")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**src, "title": "Appendix C: Something the file never prints"}, text, "PDF")


def test_the_conversion_notes_name_the_cut_and_correct_the_reader_for_the_legislatures_pdfs():
    extra = states.hook("wisconsin", "extra_notes")
    sl = {"section_start": "38.32", "section_end_before": "38.33"}
    stat = extra({"doc_type": "statute", "slice": sl, "url": "https://docs.legis.wisconsin.gov/statutes/statutes/38.pdf"}, "pdf", "", None, "")
    assert "begins '38.32'" in stat and "pdftotext -raw" in stat and "quotation marks" not in stat
    rule = extra({"doc_type": "rule", "slice": {"section_start": "[start of file]", "section_end_before": "[end of file]"},
                  "url": "https://docs.legis.wisconsin.gov/code/admin_code/tcs/9.pdf"}, "pdf", "", None, "Register November 2024 No. 827")
    assert "from the first line to the last line" in rule and "quotation marks" in rule and "Register date" in rule
    pol = extra({"doc_type": "policy", "slice": {"section_start": "Policy #323", "section_end_before": "Policy #400"},
                 "url": "https://www.wtcsystem.edu/assets/WTCS-Board-Policy-Manual.pdf"}, "pdf", "", None, "")
    assert "Finance" in pol and "-raw" not in pol
    assert extra({"doc_type": "procedure", "url": "https://x"}, "pdf", "", None, "") == ""
    plan_note = extra({"doc_type": "perkins_plan", "slice": {"section_start": "Dual Enrollment (B.2.d.)", "section_end_before": "CTE Programs (B.2.e.)"},
                       "url": "https://www.wtcsystem.edu/assets/x.pdf"}, "pdf", "", None, "")
    assert "Plan Guide" in plan_note and "left out" in plan_note
    app = extra({"doc_type": "perkins_plan", "slice": {"section_start": "Appendix C: x", "section_end_before": "[end of file]"},
                 "url": "https://www.wtcsystem.edu/assets/x.pdf"}, "pdf", "", None, "")
    assert "Plan Guide" in app


def test_the_dwd_lists_unmapped_fi_ligature_is_written_as_the_word_and_any_other_hole_is_refused():
    raw = (FIX / "dwd-certification-list-page-1.pdf").read_bytes()
    text = states.to_text(raw, "pdf", "procedure", jurisdiction="wisconsin",
                          slice_={"section_start": "[start of file]", "section_end_before": "[end of file]"}, host="dwd.wisconsin.gov")
    assert "2026-2027 Approved Certifications List" in text and "\ufffd" not in text
    from src.states import wisconsin
    with pytest.raises(ValueError, match="U\\+FFFD"):
        wisconsin._repair_ligature_holes(["Offi\ufffdce"])
