"""Seam: src.ingest.conversion_notes for Georgia's html sources: the curator note says how each page was read."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "georgia"


def note(doc_type, fixture, url, host, slice_=None):
    raw = (FIX / fixture).read_bytes()
    src = {"id": "ga-x", "jurisdiction": "georgia", "doc_type": doc_type, "citation": "x", "title": "x", "url": url}
    if slice_:
        src["slice"] = slice_
    text = states.to_text(raw, "html", doc_type, jurisdiction="georgia", slice_=slice_, host=host)
    return ingest.conversion_notes(src, "html", text)


def test_a_plan_block_note_names_the_portal_node_and_the_prompts_left_out():
    n = note("perkins_plan", "dol-plan-a.html", "https://wioaplans.dol.gov/node/543716", "wioaplans.dol.gov")
    assert "portal node" in n and "prompt" in n and "pasted" in n


def test_a_subject_page_note_says_the_contents_list_is_left_out_and_items_are_indented():
    n = note("rule", "sos-160-4-10.html", "https://rules.sos.ga.gov/gac/160-4-10", "rules.sos.ga.gov")
    assert "table of contents" in n and "indented" in n
    assert "cut" not in n


def test_a_rule_slice_note_names_the_cut_and_the_headings_written_above_it():
    n = note("rule", "sos-160-1-4-excerpt.html", "https://rules.sos.ga.gov/gac/160-1-4", "rules.sos.ga.gov",
             {"section_start": "Rule 160-1-4-.14 ", "section_end_before": "Rule 160-1-4-.15 "})
    assert "Rule 160-1-4-.14 " in n and "Rule 160-1-4-.15 " in n and "subject heading" in n
