"""Seam: src.dol_portal, the readers of a Perkins block on the DOL WIOA State Plan Portal that the state modules share.
The pages are real bytes: the committed snapshots in `_meta/snapshots/` (fetched 2026-11-19 to 2026-12-03), and the
expected text is the committed `.txt` beside each, which the readers each state used before they were shared produced."""
from pathlib import Path

import pytest

from src import dol_portal

SNAPSHOTS = Path(__file__).resolve().parent.parent / "_meta" / "snapshots"


def page(sid):
    return (SNAPSHOTS / f"{sid}.html").read_bytes()


def committed(sid):
    return (SNAPSHOTS / f"{sid}.txt").read_text(encoding="utf-8")


def test_without_a_prompt_rule_every_word_of_the_answer_is_kept():
    assert dol_portal.portal_to_text(page("ar-perkins-plan-a")) == committed("ar-perkins-plan-a")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = dol_portal.portal_to_text(page("ar-perkins-plan-a")).splitlines()
    assert lines[:4] == ["Plan: Arkansas PYs 2026-2027 (Mod)", "Section: Perkins Career and Technical Education Program",
                         "Narrative: a.", "a. Plan Development and Consultation"]


def test_a_page_without_a_plan_answer_is_refused():
    with pytest.raises(ValueError, match="plan answer"):
        dol_portal.portal_to_text(b"<html><body><h1>Access denied</h1></body></html>")


def test_a_prompt_rule_drops_the_prompt_the_state_pasted_and_keeps_the_states_own_words():
    with_prompt = dol_portal.portal_to_text(page("mn-perkins-plan-c"))
    text = dol_portal.portal_to_text(page("mn-perkins-plan-c"), prompt=dol_portal.OverlapPrompt(bold_italic=True))
    assert "Describe the criteria and process for how the eligible agency will approve eligible recipients" in with_prompt
    assert "Describe the criteria and process for how the eligible agency will approve eligible recipients" not in text
    assert text == committed("mn-perkins-plan-c")


@pytest.mark.parametrize("sid", ["de-perkins-plan-b", "de-perkins-plan-c", "de-perkins-plan-d", "id-perkins-plan-a"])
def test_the_stream_reader_reads_the_answer_as_lines_with_the_page_title_first(sid):
    assert dol_portal.portal_blocks_to_text(page(sid)) == committed(sid)


def test_a_short_line_of_the_states_own_text_is_not_dropped_with_the_prompt_lines_around_it():
    """Minnesota's block b lists its five strategic directions in an item `Career pathways` whose sub-item is
    `Programs of study`. Each line is shorter than five words and both are words of the portal's prompt, so the pair was
    taken for a pasted prompt and left out of the committed document."""
    text = dol_portal.portal_to_text(page("mn-perkins-plan-b"),
                                     prompt=dol_portal.OverlapPrompt(bold_italic=True))
    lines = text.splitlines()
    at = lines.index("- Career pathways")
    assert lines[at:at + 4] == ["- Career pathways", "  - Programs of study", "- Career preparation",
                                "  - Work-based learning (WBL)"]


def test_a_numbered_item_of_the_states_keeps_its_number_from_the_portals_list_start():
    text = dol_portal.portal_to_text(page("mn-perkins-plan-a"),
                                     prompt=dol_portal.OverlapPrompt(bold_italic=True))
    assert "2. State Leadership: the secondary/postsecondary split of state leadership funds" in text


def lines_of(sid, **rule):
    return dol_portal.portal_to_text(page(sid), prompt=dol_portal.OverlapPrompt(**rule)).splitlines()


def test_a_heading_the_state_set_in_bold_is_kept_though_its_words_are_a_title_of_the_plan_guide():
    """Alabama's block b sets `Required Uses of State Leadership Funds` (the title of the Guide's Text Box 2) in bold
    and underline over its own paragraph; Minnesota's sets `Meeting the Needs of Special Populations` (the Guide's B.3) in
    bold. Each is six words of the portal's prompt, and was dropped with it for being five words or more."""
    al = lines_of("al-perkins-plan-b")
    at = al.index("Required Uses of State Leadership Funds")
    assert al[at + 1].startswith("The use of state leadership funds will be used to support")
    mn = lines_of("mn-perkins-plan-b", bold_italic=True)
    at = mn.index("Meeting the Needs of Special Populations")
    assert mn[at + 1].startswith("MDE's Equity Statement follows:")


def test_the_guides_item_titles_pasted_with_their_label_are_still_left_out():
    """The same pages paste the Guide's own item titles in bold, each with its number (`2. Implementing Career ...`).
    A typed label is the Guide's, so those stay out: only the state's unlabelled heading is kept."""
    al = lines_of("al-perkins-plan-b")
    assert not [l for l in al if l.startswith(("2. Implementing Career and Technical", "3. Meeting the Needs"))]
    mn = lines_of("mn-perkins-plan-b", bold_italic=True)
    assert not [l for l in mn if l.startswith(("2. Implementing Career and Technical", "3. Meeting the Needs"))]
