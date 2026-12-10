"""Seam: src.ingest.conversion_notes for Florida's statute pages (what the committed text is and is not)."""
from pathlib import Path

from src import ingest

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "florida"
DIPLOMA = (FIX / "fs-1003-4282.html").read_bytes()


def test_a_whole_section_note_says_how_the_page_was_read_and_that_the_page_header_is_not_the_text():
    from src import states
    text = states.to_text((FIX / "fs-1012-43.html").read_bytes(), "html", "statute", jurisdiction="florida", host="")
    notes = ingest.conversion_notes({"id": "fl-x", "jurisdiction": "florida", "doc_type": "statute"}, "html", text)
    assert "one line per" in notes and "history note" in notes
    assert "menus" in notes


def test_a_cut_names_the_lines_it_opens_on_and_stops_before():
    from src import states
    sl = {"section_start": "(9) CAREER AND TECHNICAL EDUCATION GRADUATION PATHWAY OPTION.", "section_end_before": "(10)"}
    src = {"id": "fl-x", "jurisdiction": "florida", "doc_type": "statute", "slice": sl}
    text = states.to_text(DIPLOMA, "html", "statute", jurisdiction="florida", slice_=sl, host="")
    notes = ingest.conversion_notes(src, "html", text)
    assert "(9) CAREER AND TECHNICAL EDUCATION GRADUATION PATHWAY OPTION." in notes
    assert "before the first line that begins '(10)'" in notes


def test_a_plan_block_note_names_the_portal_the_left_out_prompts_and_images():
    src = {"id": "fl-x", "jurisdiction": "florida", "doc_type": "perkins_plan", "title": "c. Fiscal Responsibility",
           "url": "https://wioaplans.dol.gov/node/688676"}
    notes = ingest.conversion_notes(src, "html", "text")
    assert "portal node" in notes and "bold" in notes and "prompts" in notes
    assert "[Image: alternative text]" in notes


def test_a_whole_section_cut_from_the_chapter_page_names_the_chapter_page_once_and_never_the_section_page():
    from src import states
    raw = (Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots" / "fl-fs-1011-802.html").read_bytes()
    sl = {"section_start": "1011.802", "section_end_before": "1011.803"}
    src = {"id": "fl-x", "jurisdiction": "florida", "doc_type": "statute", "slice": sl}
    notes = ingest.conversion_notes(src, "html", states.to_text(raw, "html", "statute", jurisdiction="florida", slice_=sl, host=""))
    assert "section's page" not in notes
    assert notes.count("chapter's page") == 1 and "whole of s. 1011.802" in notes


def test_a_whole_section_cut_ends_only_on_the_exact_section_number_never_on_one_it_is_a_prefix_of():
    import pytest
    from src import states
    raw = (Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots" / "fl-fs-1011-802.html").read_bytes()
    ok = states.to_text(raw, "html", "statute", jurisdiction="florida", host="",
                        slice_={"section_start": "1011.802", "section_end_before": "1011.803"})
    committed = (Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots" / "fl-fs-1011-802.txt").read_text(encoding="utf-8")
    assert ok == committed                                     # the exact end marker changes nothing for a real cut
    with pytest.raises(ValueError, match="section_end_before '1011.80' is not printed"):
        states.to_text(raw, "html", "statute", jurisdiction="florida", host="",
                       slice_={"section_start": "1011.802", "section_end_before": "1011.80"})


def test_the_1011_802_document_carries_the_same_full_text_as_its_snapshot_text_whatever_its_notes_say():
    root = Path(__file__).resolve().parent.parent.parent
    doc = (root / "statutes" / "florida" / "fl-fs-1011-802.md").read_text(encoding="utf-8")
    full = doc.split("## Full text\n\n", 1)[1].split("\n\n## Curator notes", 1)[0]
    assert full.strip() == (root / "_meta" / "snapshots" / "fl-fs-1011-802.txt").read_text(encoding="utf-8").strip()
    assert "section's page" not in doc.split("## Curator notes", 1)[1]
