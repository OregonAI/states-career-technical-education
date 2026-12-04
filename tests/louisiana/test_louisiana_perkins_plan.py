"""Seam: src.states.to_text (and check_identity) for the blocks of Louisiana's Perkins V state plan, which LCTCS posts
as one 194-page PDF cut at the Plan Guide's blocks and at the plan's own appendices.

The fixture tests/fixtures/louisiana/perkins-plan-pages.pdf is fifteen pages of the PDF fetched 2026-12-04 through the
corpus Fetcher (its pages 1, 3, 4, 9, 12, 28, 33, 37, 39, 42, 46, 47, 48, 52 and 53: the title page, the opening of
section II with its prompts, block B's first prompts, two state-written italic passages, the waiver prompts, the opening
of the accountability block with its upright prompts, the quality-indicator note, the State Determined Levels of
Performance procedure and the gaps item, the budget form and the opening of the glossary), written out by Ghostscript because the whole file is 3.3 MB. The words of each page are the original's;
only the left margin of some lines moves, which the cutting ignores (it compares lines with their spaces collapsed).
lctcs-policy-1-003.pdf is a different instrument, unchanged bytes."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "louisiana"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()
OTHER = (FIX / "lctcs-policy-1-003.pdf").read_bytes()

COVER = {"section_start": "U. S. Department of Education",
         "section_end_before": "II. NARRATIVE DESCRIPTIONS"}
BLOCK_A = {"section_start": "II. NARRATIVE DESCRIPTIONS",
           "section_end_before": "B. Program Administration and Implementation"}


def cut(slice_, raw=PLAN, doc_type="perkins_plan"):
    return states.to_text(raw, "pdf", doc_type, jurisdiction="louisiana", slice_=slice_, host="www.lctcs.edu")


def test_block_a_runs_from_the_section_heading_to_the_line_before_block_b():
    text = cut(BLOCK_A)
    lines = [" ".join(l.split()) for l in text.splitlines()]
    assert lines[0] == "II. NARRATIVE DESCRIPTIONS"
    assert "A. Plan Development and Consultation" in lines
    assert any(l.startswith("For the Transition Year, the Perkins V Implementation Core Team") for l in lines)
    assert not any(l.startswith("B. Program Administration") for l in lines)


def test_the_plan_guides_prompt_wording_is_left_out_of_a_block():
    text = cut(BLOCK_A)
    flat = " ".join(text.split())
    assert "Describe opportunities for the public to comment" not in flat
    assert "(Section 122(d) (14) of Perkins V)" not in flat
    assert "In addition to providing opportunities for input to the Plan through Regional Coalition" in flat   # the state's answer stays


BLOCK_B_OPENING = {"section_start": "B. Program Administration and Implementation",
                   "section_end_before": "5. Support and expand Essential Employability Skills (Appendix) for workforce"}


def test_a_prompt_set_over_several_lines_goes_whole_and_the_state_answer_under_it_stays():
    flat = " ".join(cut(BLOCK_B_OPENING).split())
    assert flat.startswith("B. Program Administration and Implementation 1. State")
    assert "Provide a summary of State-supported workforce development" not in flat
    assert "State workforce development board." not in flat
    assert "(Section 122(d)(1) of Perkins V)" not in flat
    assert "Louisiana is committed to robust partnerships and collaborations" in flat


def sections_i_to_iii():
    return " ".join(cut({"section_start": "U. S. Department of Education", "section_end_before": "IV. BUDGET"}).split())


def test_italic_passages_the_state_wrote_stay():
    """The plan sets some of its own answers in italics, as whole lines: the tail of a regulation citation (page 12),
    the funds-only-for-programs-of-study note (page 28) and 'Louisiana requirement' (page 33). They are not the Guide's."""
    text = sections_i_to_iii()
    assert "WIOA Final Rules Subpart D, §463.34" in text
    assert "Beginning in fiscal year 2021-2022, Perkins funds will only be utilized for Perkins Eligible CTE Programs of Study" in text
    assert "d. Louisiana requirement: each eligible recipient will demonstrate knowledge of federal fiscal requirements." in text


def test_a_line_that_is_italic_in_part_and_has_the_states_own_words_stays():
    assert "5. Support and expand Essential Employability Skills (Appendix) for workforce" in sections_i_to_iii()


def test_prompts_on_the_pages_after_the_waiver_heading_go_too():
    text = sections_i_to_iii()
    assert "Also, indicate if this is a waiver request" not in text                       # page 37
    assert "The eligible agency must include at least one program quality indicator" not in text    # page 42
    assert "A secondary waiver to the allocation formula will not be requested at this time." in text


def test_the_budget_forms_italic_cell_label_stays_because_nothing_from_section_iv_on_is_a_prompt():
    budget = cut({"section_start": "IV. BUDGET", "section_end_before": "GLOSSARY"})
    assert budget.splitlines()[0].strip() == "IV. BUDGET"
    assert "State Match (from non-federal" in budget and "\n                 funds)\n" in budget
    assert "GLOSSARY" not in budget


def test_a_pdf_that_does_not_print_the_plans_title_is_refused_even_if_it_has_the_marker_lines(tmp_path):
    """The fixture without its title page prints both marker lines of block A, but not 'PERKINS V STATE PLAN'."""
    import subprocess
    whole = tmp_path / "whole.pdf"
    whole.write_bytes(PLAN)
    tail = tmp_path / "tail.pdf"
    subprocess.run(["pdfseparate", "-f", "2", "-l", "11", str(whole), str(tmp_path / "p-%d.pdf")], check=True)
    subprocess.run(["pdfunite", *[str(tmp_path / f"p-{n}.pdf") for n in range(2, 12)], str(tail)], check=True)
    with pytest.raises(ValueError, match="not the Louisiana Perkins V"):
        cut(BLOCK_A, raw=tail.read_bytes())


def test_a_different_instrument_is_refused_for_a_plan_block():
    with pytest.raises(ValueError):
        cut(BLOCK_A, raw=OTHER)


def test_the_last_block_of_a_file_ends_at_the_end_of_the_file_with_the_end_of_file_marker():
    glossary = cut({"section_start": "GLOSSARY", "section_end_before": "[end of file]"})
    assert glossary.splitlines()[0].strip() == "GLOSSARY"
    assert glossary.rstrip().splitlines()[-1].strip() == "Page 52 of 193"        # the file's last printed line is kept
    assert "to receive assistance under section 132." in glossary


BLOCK_D = {"section_start": "C. Accountability for Results", "section_end_before": "IV. BUDGET"}


def test_the_prompts_the_pdf_sets_upright_in_the_accountability_block_go_and_the_states_answers_stay():
    """From item 1 on, the accountability block's prompts are set in the same type as the state's answers, so they
    are named by their printed lines."""
    flat = " ".join(cut(BLOCK_D).split())
    assert flat.startswith("C. Accountability for Results Measurement Definition Indicator Codes Indicator Names")
    assert "Identify and include at least one (1) of the following indicators" not in flat       # item 1
    assert "Provide the eligible agency’s measurement definition with a numerator" not in flat
    assert "Describe the procedure the eligible agency adopted for determining State determined" not in flat    # item 3
    assert "a description of the process for public comment under section 113(b)(3)(B)" not in flat
    assert "an explanation for the State determined levels of performance that meet each of the statutory requirements" not in flat
    assert "Describe how the eligible agency will address disparities or gaps in performance" not in flat      # item 5
    assert "(Section 122(d)(11) of Perkins V)" not in flat
    assert "The State determined levels of performance for secondary and postsecondary were made available" in flat
    assert "The LDOE is committed to assisting local school systems in meeting long-term goals" in flat


def test_the_states_words_on_the_last_line_of_a_prompt_stay():
    """Item 4's prompt ends 'as a result of stakeholder feedback.' and the plan adds 'Appendix A' on that same line."""
    flat = " ".join(cut(BLOCK_D).split())
    assert "Provide a written response; include a description of any changes" not in flat
    assert "stakeholder feedback." not in flat
    assert "Appendix A" in flat                                                          # the state's pointer on that line stays
    assert " ".join(next(l for l in cut(BLOCK_D).splitlines() if l.strip().startswith("Appendix A")).split()) == "Appendix A"


def test_an_upright_prompt_span_that_would_take_a_page_footer_with_it_is_refused(monkeypatch):
    from src.states import louisiana
    monkeypatch.setattr(louisiana, "_UPRIGHT_PROMPTS", (
        ("1. Identify and include at least one (1) of the following indicators of career and technical",
         "non-traditional fields during the reporting year.", ""),))
    with pytest.raises(ValueError, match="runs over a page break"):
        cut(BLOCK_D)


def test_an_upright_prompt_that_is_no_longer_printed_is_refused(monkeypatch):
    from src.states import louisiana
    monkeypatch.setattr(louisiana, "_UPRIGHT_PROMPTS", (("9. A prompt the PDF does not print", "nor this one", ""),))
    with pytest.raises(ValueError, match="is not printed in the PDF"):
        cut(BLOCK_D)
