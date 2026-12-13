"""Seam: src.ingest.conversion_notes for Pennsylvania's sources: the curator note says how each source was read, and what
the reader could not do (a plan block's Plan Guide wording and what may remain; a subchapter's cut)."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "pennsylvania"


def note(doc_type, fixture, host, src_extra=None, fmt="html"):
    raw = (FIX / fixture).read_bytes()
    src = {"id": "pa-x", "jurisdiction": "pennsylvania", "doc_type": doc_type, "citation": "x", "title": "x",
           **(src_extra or {})}
    return ingest.conversion_notes(src, fmt, states.to_text(raw, fmt, doc_type, jurisdiction="pennsylvania",
                                                            slice_=src.get("slice"), host=host))


def test_a_plan_block_note_says_the_prompt_is_left_out_and_that_a_pasted_one_is_dropped_and_a_retyped_one_may_remain():
    n = note("perkins_plan", "dol-plan-a.html", "wioaplans.dol.gov")
    assert "prompt" in n and "div.plan-answer__value" in n
    assert "other blocks that the state pasted into this one" in n and "src/plan_guide_prompts.txt" in n
    assert "retyped with changes too large for the reader to match may remain" in n


def test_a_section_page_note_names_the_text_window_and_the_dropped_site_notices():
    n = note("rule", "pacode-4-31.html", "www.pacodeandbulletin.gov")
    assert "div#pacode-text-window" in n and "site notices" in n
    assert "may differ slightly" in n


def test_a_subchapter_note_names_the_printed_markers_of_the_cut():
    n = note("rule", "pacode-ch49-pages.pdf", "www.pacodeandbulletin.gov", fmt="pdf",
             src_extra={"slice": {"section_start": "Subchapter C. CAREER AND TECHNICAL EDUCATION\nCERTIFICATION",
                                  "section_end_before": "Subchapter D. OUT-OF-STATE APPLICANTS\n"}})
    assert "Subchapter C. CAREER AND TECHNICAL EDUCATION CERTIFICATION" in n
    assert "Subchapter D. OUT-OF-STATE APPLICANTS" in n
