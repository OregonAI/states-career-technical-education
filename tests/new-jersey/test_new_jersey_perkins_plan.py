"""Seam: src.states (to_text, check_identity, source_version, extra_notes) for the blocks of New Jersey's Perkins V
state plan, which NJDOE posts as one 138-page PDF ("Updated April 2020") cut at the plan's own headings.

The fixture tests/fixtures/new-jersey/perkins-plan-pages.pdf is twenty-one pages of the PDF fetched 2026-12-04 through
the corpus Fetcher (its pages 1, 2, 5, 7, 21, 22, 30, 31, 47, 63, 87, 95, 96, 103, 104, 105, 130, 131, 134, 137 and 138:
title page, table of contents, the Governor's quotation, the mission box, the end of the front matter, the opening of
each Plan Guide block and the page before it, pages with the Guide's lettered and numbered prompts, a state quotation
inside the narrative, and the appendices), written out by Ghostscript because the whole file is 2.4 MB. `pdftotext
-layout` of the twenty-one pages is identical, character for character, to those pages of the original."""
import importlib
from pathlib import Path

import pytest

from src import states

NJ = importlib.import_module("src.states.new-jersey")
FIX = Path(__file__).resolve().parent.parent / "fixtures" / "new-jersey"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()

FRONT = {"section_start": "New Jersey State Department of Education\nPerkins V Plan",
         "section_end_before": "Narrative Descriptions\nPlan Development and Consultation"}
BLOCK_A = {"section_start": "Narrative Descriptions\nPlan Development and Consultation",
           "section_end_before": "Program Administration and Implementation\nState’s Vision for Education and Workforce Development"}
BLOCK_B = {"section_start": "Program Administration and Implementation\nState\u2019s Vision for Education and Workforce Development",
           "section_end_before": "Fiscal Responsibility"}
BLOCK_C = {"section_start": "Fiscal Responsibility", "section_end_before": "Accountability for Results"}
BLOCK_D = {"section_start": "Accountability for Results", "section_end_before": "Works Consulted"}
BLOCK_E = {"section_start": "Works Consulted", "section_end_before": "<end of file>"}


def cut(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="new-jersey", slice_=slice_, host="www.nj.gov")


def lines_of(text):
    return [" ".join(l.split()) for l in text.splitlines()]


def test_block_a_runs_from_the_narrative_heading_to_the_line_before_block_b():
    text = cut(BLOCK_A)
    lines = lines_of(text)
    assert lines[:2] == ["Narrative Descriptions", "", ] or lines[0] == "Narrative Descriptions"
    assert "Plan Development and Consultation" in lines
    assert "Building on the state’s current education and workforce successes, the New Jersey Department of" in lines
    assert "Program Administration and Implementation" not in lines


def test_the_front_matter_opens_on_the_title_and_stops_before_the_narrative_descriptions():
    lines = lines_of(cut(FRONT))
    assert lines[0] == "New Jersey State Department of Education"
    assert "Perkins V Plan" in lines
    assert "Narrative Descriptions" not in lines
    assert "Building on the state\u2019s current education and workforce successes" not in "\n".join(lines)
    assert any(l.startswith("Plan Development and Consultation") for l in lines)      # the table of contents row stays


def test_the_plan_guides_prompt_wording_is_left_out_of_a_block():
    text = cut(BLOCK_A)
    assert "Describe how the State plan was developed in consultation with the stakeholders" not in text
    assert "in accordance with the procedures in section 122(c)(2) of Perkins V" not in text   # a prompt's second line
    assert "Text Box 1 on the following page" not in text                                   # its third line
    assert "Building on the state’s current education and workforce successes" in text      # the state's answer stays


def test_blue_text_that_is_the_states_own_stays():
    """The Governor's quotation and the mission box (front matter), and a quotation set inside the narrative, are in the
    Guide's blue too; they are the state's words."""
    front = " ".join(cut(FRONT).split())
    assert "Today we say that New Jersey will once again be a visionary leader" in front
    assert "The Office of Career Readiness supports districts to ensure all New Jersey students have equitable access" in front
    block_b = " ".join(cut(BLOCK_B).split())
    assert "a policy, action, or failure to act that limits or denies equal access" in block_b


def test_the_numbered_and_lettered_prompts_of_every_block_go_and_the_headings_stay():
    b = lines_of(cut(BLOCK_B))
    assert b[0] == "Program Administration and Implementation"
    assert "State’s Vision for Education and Workforce Development" in b
    assert not any("(Section 122(d)" in l for l in b)
    assert not any(l.startswith("v. will be provided instruction and work-based learning") for l in b)
    c = lines_of(cut(BLOCK_C))
    assert c[0] == "Fiscal Responsibility"
    assert not any("Perkins V)" in l for l in c)
    assert not any(l.startswith("Also indicate if this is a waiver request") for l in c)
    d = lines_of(cut(BLOCK_D))
    assert d[0] == "Accountability for Results"
    assert "Provide the eligible agency’s measurement definition" not in " ".join(d)


def test_a_block_ends_on_the_line_before_the_next_blocks_heading_and_the_appendices_run_to_the_end_of_the_file():
    assert lines_of(cut(BLOCK_B))[-1] != "Fiscal Responsibility"
    assert "Fiscal Responsibility" not in lines_of(cut(BLOCK_B))
    assert "Accountability for Results" not in lines_of(cut(BLOCK_C))
    e = lines_of(cut(BLOCK_E))
    assert e[0] == "Works Consulted"
    assert "Appendix C: Innovation Reserve Funds" in e
    assert any("Page 138 of 138" in l for l in e)


OTHER = (FIX / "chapter-19.pdf").read_bytes()          # N.J.A.C. 6A:19, a different instrument, unchanged bytes


def src(title, slice_, **extra):
    return {"id": "nj-perkins-plan-x", "jurisdiction": "new-jersey", "doc_type": "perkins_plan", "title": title,
            "citation": "New Jersey Perkins V State Plan (updated April 2020)", "slice": slice_, "format": "pdf", **extra}


def test_a_block_that_prints_its_own_title_as_a_line_is_the_cited_instrument():
    states.check_identity(src("Plan Development and Consultation", BLOCK_A), cut(BLOCK_A))
    states.check_identity(src("Fiscal Responsibility", BLOCK_C), cut(BLOCK_C))


def test_a_block_that_does_not_open_on_its_cut_line_or_print_its_title_is_refused():
    with pytest.raises(ValueError, match="is not the cited instrument"):
        states.check_identity(src("Fiscal Responsibility", BLOCK_C), cut(BLOCK_A))
    with pytest.raises(ValueError, match="is not the cited instrument"):
        states.check_identity(src("Accountability for Results", BLOCK_C), cut(BLOCK_C))


def test_a_block_whose_text_opens_on_another_line_than_the_entry_cuts_at_is_refused_even_if_it_prints_the_title():
    with pytest.raises(ValueError, match="does not open on"):
        states.check_identity(src("Plan Development and Consultation", BLOCK_C), cut(BLOCK_A))


def test_a_pdf_that_is_not_the_new_jersey_plan_is_refused_before_any_cut():
    with pytest.raises(ValueError, match="is not the New Jersey Perkins V plan"):
        cut(BLOCK_A, OTHER)


def test_the_plan_prints_its_version_on_every_page_and_the_blocks_carry_it():
    assert states.source_version(cut(BLOCK_A), "perkins_plan", jurisdiction="new-jersey", fmt="pdf") == "Updated April 2020"
    assert states.source_version(cut(BLOCK_E), "perkins_plan", jurisdiction="new-jersey", fmt="pdf") == "Updated April 2020"


def test_the_curator_note_says_how_the_block_was_cut_and_what_was_left_out():
    note = states.hook("new-jersey", "extra_notes")(
        src("Plan Development and Consultation", BLOCK_A), "pdf", cut(BLOCK_A), None, "Updated April 2020")
    assert "Narrative Descriptions" in note and "Program Administration and Implementation" in note
    assert "prompt wording" in note


def test_the_note_keeps_a_two_line_marker_as_two_lines_joined_by_a_slash():
    note = states.hook("new-jersey", "extra_notes")(
        src("Plan Development and Consultation", BLOCK_A), "pdf", cut(BLOCK_A), None, "Updated April 2020")
    assert "'Narrative Descriptions / Plan Development and Consultation'" in note
    assert "'Program Administration and Implementation / State’s Vision for Education and Workforce Development'" in note


def test_the_last_block_is_said_to_run_to_the_end_of_the_file_not_to_a_line_the_pdf_does_not_print():
    note = states.hook("new-jersey", "extra_notes")(
        src("Works Consulted and Appendices A to C", BLOCK_E), "pdf", cut(BLOCK_E), None, "Updated April 2020")
    assert "from the first printed 'Works Consulted' to the end of the file" in note
    assert "end of file>" not in note
