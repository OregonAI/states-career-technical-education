"""Seam: src.states.to_text and check_identity for a Perkins block on the DOL WIOA State Plan Portal. The fixture is
real bytes fetched 2026-11-20: the span from the plan title to the end of the article on
https://wioaplans.dol.gov/node/688911 (block d, Accountability for Results, of 'Alabama PYs 2026-2027 (Mod)')."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "alabama"
BLOCK = (FIX / "dol-plan-d.html").read_bytes()

SRC = {"id": "al-perkins-plan-d", "jurisdiction": "alabama", "doc_type": "perkins_plan",
       "citation": "Alabama PYs 2026-2027 (Mod) (WIOA Combined State Plan), Perkins Career and Technical Education "
                   "Program, d. Accountability for Results",
       "title": "d. Accountability for Results", "identity_text": "Plan: Alabama PYs 2026-2027 (Mod)"}


def plan(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="alabama", host="wioaplans.dol.gov")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = plan(BLOCK).splitlines()
    assert lines[:5] == ["Plan: Alabama PYs 2026-2027 (Mod)", "Section: Perkins Career and Technical Education Program",
                         "Narrative: d.", "d. Accountability for Results", "Alabama will use Option A."]


def test_the_federal_prompt_is_left_out_whether_the_portal_prints_it_or_the_state_pasted_it():
    text = plan(BLOCK)
    # printed by the portal in div.plan-description
    assert "Identify and include at least one (1) of the following indicators" not in text
    # pasted into the answer, typed with its own item numbers and inline sub-item letters
    assert "the percentage of CTE concentrators graduating from high school having attained a recognized" not in text
    assert "Include any other measure(s) of student success" not in text
    assert "Located in:" not in text and "Combined Plan" not in text


def test_a_paragraph_that_adds_the_states_words_to_a_pasted_prompt_keeps_only_the_states_words():
    lines = plan(BLOCK).splitlines()
    assert not any("Describe the procedure the eligible agency adopted" in l for l in lines)
    assert "(See Appendix 4--Secondary Accountability Document)" in [l.split(". ", 1)[-1] for l in lines]


# real bytes fetched 2026-11-20 from https://wioaplans.dol.gov/node/688341 (block b): the span from the plan title
# to the end of the article, with the narrative cut to its paragraph a and its list item b (the prompts are whole)
BLOCK_B = (FIX / "dol-plan-b-excerpt.html").read_bytes()


def test_a_pasted_prompt_is_left_out_though_the_states_footnote_mark_changes_a_number_in_it():
    # the state typed `section 132` where the portal's prompt reads `section 1321` (a footnote mark), and merged
    # sub-item i into the list item
    lines = plan(BLOCK_B).splitlines()
    assert not any("Describe the process and criteria to be used for approving locally developed" in l for l in lines)
    assert not any("promote continuous improvement in academic achievement" in l for l in lines)


def test_the_pasted_prompt_at_the_head_of_a_paragraph_is_cut_and_the_states_answer_is_kept_whole():
    lines = plan(BLOCK_B).splitlines()
    answer = [l for l in lines if "Alabama will continue to offer programs in the 16 nationally recognized" in l]
    assert len(answer) == 1
    assert answer[0].startswith("Alabama will continue to offer programs in the 16 nationally recognized career clusters.")
    assert answer[0].endswith("through more specific job-skill preparation.")
    assert "Describe the career and technical education programs" not in answer[0]


def test_a_short_run_of_the_prompts_words_at_the_head_of_a_paragraph_is_the_states_own():
    pasted = (b"a. Describe the career and technical education programs or programs of study that will be supported, "
              b"developed, or improved at the State level, including descriptions of the programs of study to be "
              b"developed at the State level and made available for adoption by eligible recipients.&nbsp; "
              b"(Section 122(d)(4)(A) of Perkins V) ")
    assert pasted in BLOCK_B
    html = BLOCK_B.replace(pasted, b"Describe the career and technical education programs: ")
    assert any(l.startswith("Describe the career and technical education programs: Alabama will continue")
               for l in plan(html).splitlines())


def test_a_page_without_a_plan_answer_is_refused():
    with pytest.raises(ValueError, match="plan answer"):
        plan(b"<html><body><h1>Access denied</h1></body></html>")


def test_the_block_is_accepted_as_itself_and_no_dates_are_read_from_it():
    text = plan(BLOCK)
    states.check_identity(SRC, text, "html")
    assert states.effective_date(text, "perkins_plan", "alabama") is None
    assert states.source_version(text, "perkins_plan", "alabama", "html") == ""


@pytest.mark.parametrize("change", [{"title": "c. Fiscal Responsibility"},
                                    {"identity_text": "Plan: Alabama PYs 2024-2027"}])
def test_another_block_or_plan_is_refused(change):
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, **change}, plan(BLOCK), "html")


@pytest.mark.parametrize("line", ["Plan: Alabama PYs 2026-2027 (Mod)",
                                  "Section: Perkins Career and Technical Education Program",
                                  "Narrative: d.", "d. Accountability for Results"])
def test_a_block_missing_any_one_of_its_four_lines_is_refused(line):
    text = plan(BLOCK)
    assert line in text.splitlines()
    broken = "\n".join(l if l != line else "Something else" for l in text.splitlines()) + "\n"
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC, broken, "html")


def test_a_plan_entry_without_identity_text_is_one_recorded_failure_not_a_crash():
    src = {k: v for k, v in SRC.items() if k != "identity_text"}
    with pytest.raises(ValueError, match="identity_text"):
        states.check_identity(src, plan(BLOCK), "html")
