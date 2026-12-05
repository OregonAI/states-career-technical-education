"""Seam: src.states (to_text, check_identity) and src.ingest.conversion_notes for the Indiana Perkins State Plan
FY 2024-2027 (one 50-page PDF, cut by its printed block headings). Fixture: tests/fixtures/indiana/perkins-plan-excerpt.pdf
holds pages 2 to 5 (block A in full, the opening of block B) and 49 and 50 (the budget table and the back cover) of the
PDF served at in.gov/dA/cad9867cf1/Perkins-CTE-State-Plan_FY-24-27-.pdf, each page unchanged (pdfseparate and pdfunite)."""
from pathlib import Path

import pytest
import yaml

from src import states
from src.ingest import conversion_notes, derive

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "indiana"
PLAN = (FIX / "perkins-plan-excerpt.pdf").read_bytes()
A = {"section_start": "A. Plan Development and Consultation", "section_end_before": "B. Program Administration and Implementation"}
BUDGET = {"section_start": "Fiscal Year (FY):", "section_end_before": "Indiana Career & Technical Education"}


def plan(slice_):
    return states.to_text(PLAN, "pdf", "perkins_plan", jurisdiction="indiana", slice_=slice_, host="www.in.gov")


def entry(**kw):
    src = {"id": "in-perkins-plan-a", "jurisdiction": "indiana", "doc_type": "perkins_plan", "citation": "x",
           "title": "Indiana Perkins State Plan FY 2024-2027: A. Plan Development and Consultation",
           "identity_text": "A. Plan Development and Consultation", "slice": A}
    src.update(kw)
    return src


def test_a_block_runs_from_its_printed_heading_to_the_line_before_the_next_block_heading():
    lines = plan(A).splitlines()
    assert lines[0] == "A. Plan Development and Consultation"
    assert not any(l.startswith("B. Program Administration") for l in lines)
    assert "CAREER AND TECHNICAL EDUCATION PROGRAMS AUTHORIZED UNDER" not in "\n".join(lines)     # the cover text before block A
    assert any(l.startswith("Plans for the development of a statewide strategic plan") for l in lines)


def test_the_plan_guides_prompts_are_left_out_and_the_states_answers_stay():
    text = plan(A)
    for prompt in ("Describe how the State plan was developed in consultation", "Consistent with section 122(e)(1) of Perkins V",
                   "Describe opportunities for the public to comment", "(Section 122(d)(14) of Perkins V)",
                   "If a State agency, other than the eligible agency"):
        assert prompt not in text
    assert "Beginning with FY 2023, the Commission assumed authority for the Carl D. Perkins grant as the eligible" in text
    assert "A draft of Indiana’s Perkins State Plan was posted on the Commission’s website for public review and" in text
    assert "   • Andy Allen, Principal of Batesville High School" in text      # a bulleted list of the state's own stays


def test_page_headers_and_footers_stay_as_extracted():
    text = plan(A)
    assert "IN.gov/CHE/CTE" in text and "Indiana Perkins State Plan" in text


def test_the_budget_table_is_cut_from_its_first_line_to_the_back_cover_line():
    lines = plan(BUDGET).splitlines()
    assert lines[0].startswith("Fiscal Year (FY):")
    assert any("Total Perkins V Allocation" in l and "$32,438,160" in l for l in lines)
    assert not any("101 W. Ohio" in l or l == "Indiana Career & Technical Education" for l in lines)


def test_a_slice_whose_heading_is_not_printed_or_whose_end_does_not_follow_is_refused():
    with pytest.raises(ValueError, match="Z. Nothing"):
        plan({"section_start": "Z. Nothing", "section_end_before": "B. Program Administration and Implementation"})
    with pytest.raises(ValueError, match="does not follow"):
        plan({"section_start": "B. Program Administration and Implementation",
              "section_end_before": "C. Fiscal Responsibility"})


def test_identity_is_the_block_heading_in_the_cut_text():
    states.check_identity(entry(), plan(A), "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(entry(), plan(BUDGET), "pdf")


def test_the_conversion_notes_name_the_cut_and_the_omitted_prompts():
    notes = conversion_notes(entry(), "pdf", plan(A))
    assert "pdftotext -layout" in notes
    assert "A. Plan Development and Consultation" in notes and "B. Program Administration and Implementation" in notes
    assert "Plan Guide" in notes and "left out" in notes


def test_an_unlabelled_or_bulleted_prompt_is_left_out_but_one_with_the_states_own_words_in_it_stays():
    from src.states.indiana import drop_guide_prompts
    text = ("Answer line one of the state.\n\n"
            "       •   For the upcoming program year, provide the specific dollar allocations for each eligible\n"
            "           recipient. (Section 131(g) of Perkins V).\n\n"
            "Answer line two of the state.\n\n"
            "       •   Provide the allocations. Section 132 relates to the funds. We calculate the distribution based\n"
            "           on the formula requirements in Perkins V:\n\n"
            "      Include any other measure(s) of student success. (Section 113(b)(2)(A)(iv)(II) of\n"
            "      Perkins V) optional.\n")
    out = drop_guide_prompts(text)
    assert "Answer line one" in out and "Answer line two" in out
    assert "131(g)" not in out and "113(b)" not in out
    assert "We calculate the distribution" in out


def test_a_prompt_cut_by_a_page_break_is_left_out_with_its_continuation():
    from src.states.indiana import drop_guide_prompts
    text = ("   (2) Describe how the agency will do the thing, including how the thing is done and\n"
            "       reported, and more of\n\n"
            "IN.gov/CHE/CTE                                    9\n\n"
            "                                  Indiana Perkins State Plan\n"
            "                                           FY 2024-2027\n\n"
            "           section 134(c) of Perkins V.\n\n"
            "The state's answer begins here.\n")
    out = drop_guide_prompts(text)
    assert "section 134(c)" not in out and "Describe how the agency" not in out
    assert "The state's answer begins here." in out and "Indiana Perkins State Plan" in out


def test_the_next_pages_running_header_before_the_next_heading_is_not_part_of_the_block():
    text = plan(A).rstrip("\n")
    assert text.splitlines()[-1].startswith("IN.gov/CHE/CTE") and text.splitlines()[-1].endswith("4")


SEEDED = {s["id"]: s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "indiana.yml").read_text(encoding="utf-8"))["sources"]}
OREGON_BUDGET = ROOT / "_meta" / "snapshots" / "or-perkins-plan-app-h.docx"      # another state's Perkins budget form, Word bytes


def test_another_states_perkins_budget_is_refused_for_the_budget_entry():
    """Another state's budget form (Word bytes) is refused for Indiana's entry: the shared Word reader now honours the
    entry's slice, and the slice's first line is not printed in Oregon's Appendix H (the identity check behind it
    would refuse it too: it prints 'Total Perkins V Allocation' like every state's budget form)."""
    with pytest.raises(ValueError, match="not printed in the Word file"):
        derive(SEEDED["in-perkins-plan-budget"], OREGON_BUDGET.read_bytes())


def test_the_identity_check_still_refuses_another_states_budget_form_for_word_bytes():
    """Even a text cut from Oregon's Appendix H at its own 'Fiscal Year' line (so the slice leg cannot refuse it) is
    refused by the identity check, on Indiana's mark '$32,438,160'."""
    from corpus_toolkit.docx_to_text import docx_to_text
    lines = docx_to_text(OREGON_BUDGET.read_bytes()).split("\n")
    start = next(i for i, l in enumerate(lines) if l.strip().startswith("Fiscal Year (FY)"))
    cut = "\n".join(lines[start:])
    with pytest.raises(ValueError, match=r"\$32,438,160"):
        states.check_identity(SEEDED["in-perkins-plan-budget"], cut, "docx")


def test_the_budget_entry_accepts_indianas_own_budget_page():
    states.check_identity(SEEDED["in-perkins-plan-budget"], plan(BUDGET), "pdf")


def test_a_block_whose_text_does_not_print_the_states_name_is_refused_even_when_the_heading_is_there():
    other = plan(A).replace("Indiana", "Ohio")           # a plan with the same Plan Guide block names
    assert other.splitlines()[0] == "A. Plan Development and Consultation"
    with pytest.raises(ValueError, match="in-perkins-plan-a"):
        states.check_identity(SEEDED["in-perkins-plan-a"], other, "pdf")


def test_a_sliced_plan_entry_refuses_text_that_does_not_begin_at_its_heading():
    with pytest.raises(ValueError, match="in-perkins-plan-a"):
        states.check_identity(SEEDED["in-perkins-plan-a"], "Cover page\n" + plan(A), "pdf")


def test_a_prompt_printed_three_spaces_in_without_a_label_is_left_out_and_the_answer_after_it_stays():
    from src.states.indiana import drop_guide_prompts
    text = ("required by Perkins.\n\n"
            "   As part of the procedures for determining State determined levels of performance, describe the\n"
            "   process that will be used to establish a baseline for those levels.\n\n"
            "The baseline levels for all indicators were determined by taking the three-year average.\n\n"
            "   As part of the written response, and pursuant to the Report of the Senate Committee on Health,\n"
            "   Education, Labor, and Pensions (HELP), the eligible agency could indicate that it will analyze data\n"
            "   agency is not required to submit a new State plan prior to the third program year in order to\n"
            "   address this requirement.\n\n"
            "   • Andy Allen, Principal of Batesville High School\n\n"
            "During the 2023-2024 program year, the state of Indiana will use the CLNA process.\n")
    out = drop_guide_prompts(text)
    assert "establish a baseline" not in out and "Senate Committee" not in out and "address this requirement" not in out
    assert "three-year average" in out and "During the 2023-2024 program year" in out
    assert "   • Andy Allen, Principal of Batesville High School" in out      # a state's own indented bullet stays
