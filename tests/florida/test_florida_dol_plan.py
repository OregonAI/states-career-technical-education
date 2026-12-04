"""Seam: src.states.to_text and check_identity for a Perkins block on the DOL WIOA State Plan Portal. The fixtures are
real bytes fetched 2026-12-04 from https://wioaplans.dol.gov/node/688961 (block d, whole) and /node/688391 (block b: the
page head, then the spans of the answer that hold item B.1 and items B.2.c.iv to B.2.c.vi) of 'Florida PYs 2026-2027 (Mod)'."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "florida"
BLOCK_D = (FIX / "dol-plan-d.html").read_bytes()
BLOCK_B = (FIX / "dol-plan-b-excerpt.html").read_bytes()

SRC_D = {"id": "fl-perkins-plan-d", "jurisdiction": "florida", "doc_type": "perkins_plan",
         "url": "https://wioaplans.dol.gov/node/688961",
         "citation": "Florida PYs 2026-2027 (Mod) (WIOA Combined State Plan), Perkins Career and Technical Education Program, d. Accountability for Results",
         "title": "d. Accountability for Results", "identity_text": "Plan: Florida PYs 2026-2027 (Mod)"}


def plan(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="florida", host="wioaplans.dol.gov")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = plan(BLOCK_D).splitlines()
    assert lines[:5] == ["Plan: Florida PYs 2026-2027 (Mod)", "Section: Perkins Career and Technical Education Program",
                         "Narrative: d.", "d. Accountability for Results", "(d) Accountability for Results"]
    assert lines[5].startswith("The program quality measure that will be used is")


def test_a_table_row_is_one_line_with_its_cells_joined():
    assert "1S1: Four-Year Graduation Rate | 96.5% | 96% | 97.2% | 97.85%" in plan(BLOCK_D).splitlines()


def test_the_prompts_the_state_pasted_in_bold_are_left_out_with_their_sub_items():
    text = plan(BLOCK_D)
    assert "D.1. Identify" not in text and "D.3. Describe the procedure" not in text and "D.5. Describe" not in text
    assert "a. a description of the process for public comment" not in text
    assert "The proposed levels of performance were posted for comment" in text      # the state's own answer under D.3
    assert "State Determined Performance Levels" in text                              # a bold heading without a label stays


def test_a_prompt_set_after_the_states_text_in_the_same_paragraph_is_left_out_too():
    text = plan(BLOCK_B)
    assert "B.2.c.v. Describe how" not in text
    assert "B.2.c.vi. Describe how" not in text
    assert "is included in Plan." in text            # the state's own text before the prompt stays
    assert "FDOE will continue to leverage its role on the state-level WIOA core partner team" in text


def test_the_guides_numbered_item_titles_stay_as_headings():
    text = plan(BLOCK_B).splitlines()
    assert "B.1. State’s Vision for Education and Workforce Development" in text
    assert not any(l.startswith("B.1.a.") for l in text)


def test_a_page_with_no_plan_answer_is_refused():
    with pytest.raises(ValueError, match="no plan answer"):
        plan(b"<html><body><h1>Not a plan</h1></body></html>")


def test_the_block_is_the_cited_one_when_it_prints_the_plan_section_letter_and_title():
    states.check_identity(SRC_D, plan(BLOCK_D), "the file")        # does not raise


@pytest.mark.parametrize("change", [{"identity_text": "Plan: Alabama PYs 2026-2027 (Mod)"}, {"title": "c. Fiscal Responsibility"},
                                    {"title": "d. Accountability"}])
def test_another_plan_or_another_block_is_refused(change):
    with pytest.raises(ValueError, match="is not the cited block"):
        states.check_identity({**SRC_D, **change}, plan(BLOCK_D), "the file")


def test_a_bold_sentence_that_continues_a_pasted_prompt_is_left_out_but_a_short_bold_heading_after_one_stays():
    text = plan(BLOCK_D)
    assert "As part of the procedures for determining State determined levels of performance, describe the process" not in text
    assert "State Determined Performance Levels (SDPL) Form for Florida" in text.splitlines()


def test_words_on_either_side_of_a_line_break_are_two_words_when_a_bold_run_is_counted_as_a_prompt_sentence():
    # a bold paragraph under a prompt is the prompt's own sentence when it has 12 words; the <br> between two bold
    # runs is a word gap (11 words before it, one after)
    html = (b'<html><body><div class="plan-answer__value">'
            b"<p><strong>A.1. Describe the process.</strong></p>"
            b"<p><strong>one two three four five six seven eight nine ten eleven</strong><br><strong>twelve</strong></p>"
            b"<p>The state's own answer.</p></div></body></html>")
    text = plan(html)
    assert "twelve" not in text and "A.1." not in text
    assert "The state's own answer." in text
