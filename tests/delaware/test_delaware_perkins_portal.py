"""Seam: src.states (to_text, check_identity, notes) for a Perkins V block of Delaware's WIOA combined plan on the
DOL WIOA State Plan Portal. Fixtures in tests/fixtures/delaware/ are the unchanged bytes of the portal nodes fetched
2026-12-04 through the corpus Fetcher: node 688096 (block a, Plan Development and Consultation, one answer with links)
and node 688666 (block c, Fiscal Responsibility, an answer that holds two tables). The federal prompt
(`plan-description`) is left out of the document (docs/spec.md, Perkins plans 2); the state's answer is kept."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "delaware"
BLOCK_A = (FIX / "perkins-block-a.html").read_bytes()
BLOCK_C = (FIX / "perkins-block-c.html").read_bytes()
HOST = "wioaplans.dol.gov"


def portal(raw=BLOCK_A):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="delaware", host=HOST)


SRC_A = {"id": "de-perkins-plan-a", "jurisdiction": "delaware", "doc_type": "perkins_plan", "format": "html",
         "citation": "Delaware PYs 2026-2027 (Mod), Perkins V State Plan, block a. Plan Development and Consultation",
         "title": "Perkins Career and Technical Education Program: Plan Development and Consultation",
         "identity_text": "Perkins Career and Technical Education Program - Plan Development and Consultation"}


def test_a_block_is_the_page_title_the_modification_label_the_heading_and_the_states_answer():
    lines = portal().splitlines()
    assert lines[:3] == ["Delaware PYs 2026-2027 (Mod) - Perkins Career and Technical Education Program - "
                         "Plan Development and Consultation",
                         "2 Year Modification", "a. Plan Development and Consultation"]
    assert lines[3].startswith("The Delaware State Plan under the Strengthening Career and Technical Education (CTE)")
    assert lines[-1].endswith("published in accordance with state public meeting laws and requirements.")
    assert len(lines) == 7


def test_the_two_tables_of_block_c_are_one_line_per_row_with_the_cells_joined_by_a_bar():
    lines = portal(BLOCK_C).splitlines()
    assert ("Local Educational Agency Name: | Estimated FY25 Perkins Amount, based on federal funding formula "
            "in section 131(a):") in lines
    assert "Caesar Rodney School District | $210,183" in lines
    assert "Delaware Technical Community College | $541,179" in lines
    assert "Sussex Technical School District, Adult Education Division | $113,899" in lines


def test_the_federal_prompt_and_the_portals_page_furniture_are_left_out():
    text = portal()
    assert "Describe how the State plan was developed" not in text and "Located in:" not in text
    assert "View corresponding narrative" not in text and "Current Narrative" not in text
    assert "<" not in text and "&nbsp;" not in text and "\xa0" not in text
    assert "Next" not in text.splitlines()


def test_a_page_that_is_not_a_plan_portal_block_is_refused():
    with pytest.raises(ValueError, match="not a plan-portal block"):
        portal(b"<html><head><title>Access denied</title></head><body>nope</body></html>")


def test_a_block_page_with_no_answer_is_refused():
    page = BLOCK_A[:BLOCK_A.index(b'<h4 class="plan-answer__title">')]
    with pytest.raises(ValueError, match="no answer"):
        portal(page)


def test_the_block_is_the_cited_one_or_nothing_is_written():
    states.check_identity(SRC_A, portal(), "html")                      # the cited block: no error
    other = dict(SRC_A, citation="Delaware PYs 2026-2027 (Mod), Perkins V State Plan, block b. Program Administration "
                                 "and Implementation",
                 identity_text="Perkins Career and Technical Education Program - Program Administration and Implementation")
    with pytest.raises(ValueError, match="is not Delaware PYs 2026-2027"):
        states.check_identity(other, portal(), "html")
    wrong_year = dict(SRC_A, citation=SRC_A["citation"].replace("2026-2027 (Mod)", "2024-2027"))
    with pytest.raises(ValueError, match="is not Delaware PYs 2024-2027"):
        states.check_identity(wrong_year, portal(), "html")


def test_the_notes_say_what_was_left_out():
    note = states.hook("delaware", "notes")(SRC_A, "html", portal())
    assert "federal Plan Guide prompt" in note and "left out" in note and "DOL WIOA State Plan Portal" in note
    assert "one line per table row" in note


def test_an_ordered_list_starting_at_n_numbers_its_item_n():
    """The portal writes each item as its own `<ol start="n">`; the browser numbers it n (block c has start 2, 2, 3)."""
    lines = portal(BLOCK_C).splitlines()
    assert any(l.startswith("2. The remaining 70% of these funds will be divided") for l in lines)
    assert any(l.startswith("2. To be eligible for funds through the Reserve Fund") for l in lines)
    assert any(l.startswith("3. The actual amount of Reserve Funds to be issued in a fiscal year may vary") for l in lines)
    assert any(l.startswith("1. Up to 15% of the allocation under section 131") for l in lines)


def test_a_list_without_a_start_attribute_numbers_from_one_and_a_bad_start_is_ignored():
    raw = (b"<html><head><title>X - 11111111-2222-3333-4444-555555555555 | WIOA State Plan Portal</title></head><body>"
           b"<h3>a. H</h3><div class=\"plan-answer__value\"><ol><li>one</li><li>two</li></ol>"
           b"<ol start=\"x\"><li>three</li></ol></div></body></html>")
    assert portal(raw).splitlines()[-3:] == ["1. one", "2. two", "1. three"]
