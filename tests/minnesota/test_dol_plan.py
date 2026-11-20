"""Seam: src.states.to_text and check_identity for a Perkins block on the DOL WIOA State Plan Portal. The fixture is
real bytes fetched 2026-11-19: the span from the plan title to the end of the article on
https://wioaplans.dol.gov/node/544356 (block c, Fiscal Responsibility, of 'Minnesota PYs 2024-2027')."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "minnesota"
BLOCK = (FIX / "dol-plan-c.html").read_bytes()

SRC = {"id": "mn-perkins-plan-c", "jurisdiction": "minnesota", "doc_type": "perkins_plan",
       "citation": "Minnesota PYs 2024-2027 (WIOA Combined State Plan), Perkins Career and Technical Education Program, "
                   "c. Fiscal Responsibility",
       "title": "c. Fiscal Responsibility", "identity_text": "Plan: Minnesota PYs 2024-2027"}


def plan(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="minnesota", host="wioaplans.dol.gov")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = plan(BLOCK).splitlines()
    assert lines[:4] == ["Plan: Minnesota PYs 2024-2027", "Section: Perkins Career and Technical Education Program",
                         "Narrative: c.", "c. Fiscal Responsibility"]
    assert lines[4].startswith("Continuing Minnesota’s consortium model, eligible recipients must offer Career and Technical "
                               "Education (CTE) programs")


def test_the_federal_prompt_is_left_out_whether_the_portal_prints_it_or_the_state_pasted_it():
    text = plan(BLOCK)
    assert "Describe the criteria and process for how the eligible agency will approve eligible recipients" not in text
    assert "Each eligible recipient will promote academic achievement;" not in text
    assert "Located in:" not in text and "Combined Plan" not in text


def test_a_page_without_a_plan_answer_is_refused():
    with pytest.raises(ValueError, match="plan answer"):
        plan(b"<html><body><h1>Access denied</h1></body></html>")


def test_the_block_is_accepted_as_itself_and_no_dates_are_read_from_it():
    text = plan(BLOCK)
    states.check_identity(SRC, text, "html")
    assert states.effective_date(text, "perkins_plan", "minnesota") is None
    assert states.source_version(text, "perkins_plan", "minnesota", "html") == ""


@pytest.mark.parametrize("change", [{"title": "d. Accountability for Results"},
                                    {"identity_text": "Plan: Washington PYs 2026-2027 (Mod)"}])
def test_another_block_or_plan_is_refused(change):
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, **change}, plan(BLOCK), "html")


@pytest.mark.parametrize("line", ["Plan: Minnesota PYs 2024-2027",
                                  "Section: Perkins Career and Technical Education Program",
                                  "Narrative: c.", "c. Fiscal Responsibility"])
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


ROOT = Path(__file__).resolve().parent.parent.parent
PASTED = {  # block -> the pasted Plan Guide prompts that differ from the portal's own prompt only trivially
    "b": ["c. Describe how the eligible agency will", "b. Describe the process and criteria for approving local applications",
          ],
    "d": ["2. Provide on the form in Section V.B", "c. A description of how the State determined levels",
          "As part of the written response, include a description of any changes"],
}


@pytest.mark.parametrize("block", ["b", "d"])
def test_prompts_the_state_pasted_with_a_footnote_mark_a_short_stem_or_a_word_or_two_changed_are_left_out(block):
    """From the snapshots of blocks b and d (real bytes): the pasted prompt 'c. Describe how the eligible agency
    will—' is under the 40-character floor; 'local application under section 132 will—' differs from the portal's
    only by its footnote mark; the block d prompts differ by one or two words (ratio 0.97 to 0.99)."""
    text = plan((ROOT / "_meta" / "snapshots" / f"mn-perkins-plan-{block}.html").read_bytes())
    assert text.splitlines()[:3] == ["Plan: Minnesota PYs 2024-2027", "Section: Perkins Career and Technical Education Program",
                                     "Narrative: " + block + "."]
    for stem in PASTED[block]:
        assert not [l for l in text.splitlines() if stem in l], stem
    assert len(text.splitlines()) > 20


def test_a_paragraph_of_the_states_own_that_is_not_in_the_prompt_stays():
    html = (b'<div class="plan-description"><p>Describe the process for approving local applications under this section '
            b'and how criteria are applied.</p></div><div class="plan-answer__value"><p>Describe how we do it: the '
            b'Department reviews every application against the same rubric each year.</p></div>')
    assert "the Department reviews every application" in plan(html)


def test_a_wholly_bold_italic_paragraph_is_a_pasted_prompt_even_when_the_portal_prints_no_such_prompt():
    """Block c (real bytes) pastes 'If the eligible agency will award reserve funds ... describe the process and
    criteria for awarding those funds', which the portal's prompt for the block does not print."""
    text = plan(BLOCK)
    assert "award reserve funds to eligible recipients" not in text
    assert "fifteen percent of the 85" in text.lower() or "Fifteen percent of the 85" in text


def test_a_paragraph_only_partly_in_bold_italic_is_the_states_own_text():
    html = (b'<div class="plan-description"><p>Something else entirely about funds.</p></div><div class="plan-answer__value">'
            b'<p><em><strong>Emphasised lead-in:</strong></em> the state keeps its own words after it.</p></div>')
    assert "the state keeps its own words after it" in plan(html)
