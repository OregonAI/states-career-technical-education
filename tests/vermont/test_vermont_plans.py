"""Seam: src.states.to_text for the two Perkins documents Vermont's Agency of Education posts as PDFs. The Plan Guide's prompt
wording is left out of a plan's text (spec, Perkins plans 2); the plan (2020) and the notice of revisions (2024) retype some
Guide prompts as "Criteria N" lines, so each is read through the state's hook with a slice that spans the whole file.

The fixtures in tests/fixtures/vermont/ are pages of the files the corpus Fetcher returned on 2026-12-04, rewritten by
Ghostscript to shrink them: plan-2020-pages.pdf is pages 1, 67, 68 and 70 of the 232-page plan, plan-revisions-pages.pdf pages 1
and 3 of the 15-page notice."""
from pathlib import Path

import pytest

from src import states
from src.states import vermont

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "vermont"
PLAN = (FIX / "plan-2020-pages.pdf").read_bytes()
NOTICE = (FIX / "plan-revisions-pages.pdf").read_bytes()
PLAN_SLICE = {"section_start": "VERMONT STATE PLAN (2020-2024)", "section_end_before": "(end of file)"}
NOTICE_SLICE = {"section_start": "LEADERSHIP | SUPPORT | OVERSIGHT", "section_end_before": "(end of file)"}


def read(raw, slice_):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="vermont", slice_=slice_, host="education.vermont.gov")


def test_the_plan_is_held_from_its_first_printed_line_without_the_guide_prompts_it_retypes():
    text = read(PLAN, PLAN_SLICE)
    assert text.startswith("VERMONT STATE PLAN (2020-2024)\n")
    for prompt in ("Criteria 1", "Describe the process for public comment under section 113(b)(3)(B)",
                   "as part of the development of the State determined levels of performance",
                   "Criteria 2", "an explanation for the State determined levels of performance:",
                   "Criteria 3", "align with the levels, goals, and objectives"):
        assert prompt not in text, prompt


def test_the_states_own_headings_and_answers_beside_a_removed_prompt_stay():
    text = read(PLAN, PLAN_SLICE)
    assert "State Determined Levels of Performance (SDLP) Procedure [Required Narrative D: [3]]" in text
    assert "There were limited comments in general" in text
    assert "The State used the last three years" in text
    assert "The inclusion of both the four-year and extended graduation rates" in text
    assert "\n\n\n" not in text


def test_the_notice_keeps_everything_but_its_two_retyped_prompts():
    text = read(NOTICE, NOTICE_SLICE)
    assert text.splitlines()[0].strip() == "LEADERSHIP | SUPPORT | OVERSIGHT"
    assert "Issue Date: March 1, 2024" in text and "Pages 67 – 69 shall be replaced in whole to read:" in text
    assert "Criteria 1" not in text and "Criteria 2" not in text
    assert "section 113(b)(3)(8) of Perkins V" not in text and "(SDPLs) in keeping with the requirements" not in text
    assert "The Agency of Education held a series of stakeholder engagement sessions" in text


def test_a_prompt_the_file_does_not_print_is_an_error_so_guide_wording_never_stays_unseen(monkeypatch):
    monkeypatch.setitem(vermont._PROMPTS, PLAN_SLICE["section_start"], (("Criteria 9: Not printed anywhere",),))
    with pytest.raises(ValueError, match="not printed"):
        read(PLAN, PLAN_SLICE)


def test_a_plan_slice_whose_start_is_not_printed_is_an_error():
    with pytest.raises(ValueError, match="is not printed"):
        read(NOTICE, PLAN_SLICE)


def test_a_slice_this_module_has_no_prompt_list_for_is_refused_not_read_unfiltered():
    with pytest.raises(ValueError, match="no prompt list"):
        read(NOTICE, {"section_start": "Issue Date: March 1, 2024", "section_end_before": "(end of file)"})
