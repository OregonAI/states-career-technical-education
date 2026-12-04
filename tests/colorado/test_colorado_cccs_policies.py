"""Seam: src.states (to_text) for the State Board's policies (BP) and the system procedures (SP) that CCCS publishes at
cccs.edu/about/governance/policies-procedures/. The fixtures in tests/fixtures/colorado/ are the unchanged <main> element
of two pages (BP 9-73 and SP 9-30c) fetched on 2026-12-03 through the corpus Fetcher, in a bare html/body wrapper: the
site's menus, footer and scripts are about 125 KB a page and are not what the hook reads."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "colorado"
BP = (FIX / "bp-9-73-main.html").read_bytes()
SP = (FIX / "sp-9-30c-main.html").read_bytes()


def page(raw, doc_type="policy"):
    return states.to_text(raw, "html", doc_type, jurisdiction="colorado", host="cccs.edu")


def test_a_policy_page_is_one_line_per_paragraph_from_its_title_to_its_last_section():
    lines = page(BP).splitlines()
    assert lines[:4] == ["BP 9-73 – Monitoring of Federal and State CTE Programs",
                         "State Board for Community Colleges and Occupational Education",
                         "BP 9-73",
                         "APPROVED: February 11, 2009"]
    assert "EFFECTIVE: March 1, 2009" in lines
    assert lines[-2:] == ["Procedure", "The Chancellor shall promulgate such procedures as may be needed to implement this policy."]


def test_the_sites_menus_print_button_and_share_links_are_not_part_of_the_policy():
    text = page(BP)
    for chrome in ("Print", "Share", "Facebook", "Give", "CCCS Internal", "Board & Governance", "TOP"):
        assert chrome not in text.splitlines() and "Share on" not in text


def test_a_line_break_inside_a_paragraph_starts_a_new_line_and_the_signature_block_stays():
    lines = page(BP).splitlines()
    assert "/ Landon Mascareñaz /" in lines
    assert "Landon Mascareñaz, Chair" in lines


def test_a_bulleted_list_item_is_a_line_that_starts_with_a_bullet_and_a_nested_item_is_indented():
    lines = page(SP, "procedure").splitlines()
    assert "• Projected employment demand for the program’s industry sector, as documented by Colorado Labor Data or verifiable local demand." in lines
    assert "  • An initial certificate in a CTE program area needs to include the skills, knowledge and competencies required for entry-level employment." in lines
    assert "    • Option #1 – Two CTE courses*; or" not in lines   # Option #1 is nested one level, not two
    assert "  • Option #1 – Two CTE courses*; or" in lines


def test_a_page_without_a_main_element_is_refused_not_committed_whole():
    with pytest.raises(ValueError, match="no <main>"):
        page(b"<html><body><p>Just a moment...</p></body></html>")


SRC_BP = {"id": "co-cccs-bp-9-73", "jurisdiction": "colorado", "doc_type": "policy", "citation": "BP 9-73",
          "title": "Monitoring of Federal and State CTE Programs"}


def test_a_policy_is_the_cited_one_when_its_number_is_a_line_of_its_own_and_its_title_is_printed():
    states.check_identity(SRC_BP, page(BP), "html")


def test_a_page_with_another_number_is_not_the_cited_policy_even_when_the_title_matches():
    with pytest.raises(ValueError, match="BP 9-74"):
        states.check_identity({**SRC_BP, "citation": "BP 9-74"}, page(BP), "html")


def test_sp_9_30_is_not_sp_9_30c():
    src = {"id": "co-cccs-sp-9-30", "jurisdiction": "colorado", "doc_type": "procedure", "citation": "SP 9-30",
           "title": "Certificates"}
    with pytest.raises(ValueError, match="SP 9-30"):
        states.check_identity(src, page(SP, "procedure"), "html")
