"""Seam: src.ingest.conversion_notes for New York's pages, regulation cuts and plan blocks: the curator notes say how the text was
read, in words a reader can check against the source."""
from pathlib import Path

from src import ingest, states

ROOT = Path(__file__).resolve().parent.parent.parent


def notes(src, fmt, text):
    return ingest.conversion_notes({"jurisdiction": "new-york", **src}, fmt, text)


def test_a_page_says_which_part_of_the_page_is_held_and_what_is_left_out():
    n = notes({"id": "x", "doc_type": "procedure"}, "html", "Self-Study\n")
    assert "content column" in n and "menus" in n and "footer" in n and "Image" in n


def test_a_regulation_cut_names_its_markers_and_the_pages_unofficial_status():
    n = notes({"id": "x", "doc_type": "rule", "slice": {"section_start": "c. Units of study in grades 7 and 8.",
                                                          "section_end_before": "d. Grade 8 acceleration for diploma credit."}},
              "html", "c. Units\n")
    assert "c. Units of study in grades 7 and 8." in n and "d. Grade 8 acceleration for diploma credit." in n
    assert "unofficial" in n and "8 NYCRR" in n


def test_a_plan_block_says_the_guides_prompts_are_left_out_and_that_pages_81_to_85_are_screenshots():
    n = notes({"id": "x", "doc_type": "perkins_plan", "slice": {"section_start": "C. FISCAL RESPONSIBILITY",
                                                                 "section_end_before": "PART D: ACCOUNTABILITY FOR RESULTS"}},
              "pdf", "C. FISCAL RESPONSIBILITY\n")
    assert "Plan Guide" in n and "prompt" in n and "C. FISCAL RESPONSIBILITY" in n
    forms = notes({"id": "x", "doc_type": "perkins_plan", "slice": {"section_start": "III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS",
                                                                     "section_end_before": "(end of file)"}}, "pdf", "III.\n")
    assert "Pages 81 to 85" in forms and "OCR" in forms


def test_a_currency_note_on_the_entry_is_appended():
    n = notes({"id": "x", "doc_type": "procedure", "currency_note": "The page prints 'as of 2026-12-05'."}, "html", "t\n")
    assert n.endswith("The page prints 'as of 2026-12-05'.")
