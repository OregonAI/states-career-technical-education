"""Seam: src.ingest.conversion_notes (the notes a Vermont document carries) through the state's `notes` and `extra_notes` hooks."""
from src.ingest import conversion_notes

CUT = {"id": "vt-licensing-5340", "jurisdiction": "vermont", "doc_type": "rule", "format": "pdf",
       "slice": {"section_start": "5340 Apprenticeship License for Individuals Seeking Licensure as Career",
                 "section_end_before": "5350 Temporary Licenses: Provisional Licenses and Endorsements"},
       "currency_note": "Cut from the 223-page Licensing Rules PDF fetched on 2026-12-04."}
STATUTE = {"id": "vt-vsa-16-ch-37", "jurisdiction": "vermont", "doc_type": "statute", "format": "html"}
WHOLE = {"id": "vt-sbe-rule-2370", "jurisdiction": "vermont", "doc_type": "rule", "format": "pdf",
         "currency_note": "The 35-page PDF fetched on 2026-12-04; it prints no effective date."}


def test_a_statute_chapter_page_says_what_was_read_and_what_was_left_out_of_the_page():
    notes = conversion_notes(STATUTE, "html", "Title 16: Education\n")
    assert "full-chapter page" in notes and "one line per paragraph" in notes
    assert "unofficial copy" in notes and "banner" in notes and "menus" in notes


def test_a_cut_rule_says_where_the_cut_starts_and_stops_and_that_the_pages_furniture_inside_it_stays():
    notes = conversion_notes(CUT, "pdf", "5340 ...")
    assert "'5340 Apprenticeship License for Individuals Seeking Licensure as Career'" in notes
    assert "'5350 Temporary Licenses: Provisional Licenses and Endorsements'" in notes
    assert "page headers and footers" in notes


def test_the_entrys_currency_note_is_carried_into_the_documents_notes_and_a_whole_file_has_no_cut_sentence():
    assert "Cut from the 223-page Licensing Rules PDF fetched on 2026-12-04." in conversion_notes(CUT, "pdf", "x")
    notes = conversion_notes(WHOLE, "pdf", "x")
    assert "The 35-page PDF fetched on 2026-12-04; it prints no effective date." in notes and "first printed" not in notes


PLAN = {"id": "vt-perkins-plan-2020", "jurisdiction": "vermont", "doc_type": "perkins_plan", "format": "pdf",
        "slice": {"section_start": "VERMONT STATE PLAN (2020-2024)", "section_end_before": "(end of file)"}}


def test_a_plan_says_it_is_the_whole_file_with_the_guides_retyped_prompt_lines_removed_and_has_no_cut_sentence():
    notes = conversion_notes(PLAN, "pdf", "x")
    assert "whole file" in notes and "Plan Guide" in notes and "Criteria" in notes and "removed" in notes
    assert "first printed" not in notes and "text before" not in notes
