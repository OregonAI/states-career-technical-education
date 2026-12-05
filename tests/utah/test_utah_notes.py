"""Seam: src.ingest.conversion_notes for Utah's html sources: the curator note says how each page was read."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "utah"


def note(doc_type, fixture, url):
    raw = (FIX / fixture).read_bytes()
    src = {"id": "ut-x", "jurisdiction": "utah", "doc_type": doc_type, "citation": "x", "title": "x", "url": url}
    return ingest.conversion_notes(src, "html", states.to_text(raw, "html", doc_type, jurisdiction="utah", host="h"))


def test_a_rule_note_names_the_rule_text_panel_and_what_beside_it_is_not_read():
    n = note("rule", "r277-914.html", "https://schools.utah.gov/adminrules/R277-914.php")
    assert "rule text" in n and "sidebar" in n and "History" in n


def test_a_plan_block_note_says_the_guides_prompt_is_left_out_and_why_no_overlap_rule_is_applied():
    n = note("perkins_plan", "portal-perkins-d.html", "https://wioaplans.dol.gov/node/689156")
    assert "prompt" in n and "Required Stakeholder Consultation" in n


def test_the_states_own_list_that_repeats_the_guides_text_box_is_kept_whole():
    text = states.to_text((FIX / "portal-perkins-a.html").read_bytes(), "html", "perkins_plan", jurisdiction="utah", host="h")
    items = [l for l in text.splitlines() if l.startswith("- ")]
    for kept in ("- Parents, students, and community organizations", "- Representatives of business and industry",
                 "- Representatives of Indian Tribes and Tribal Organizations"):
        assert kept in items


def test_a_plan_block_with_pictures_says_they_are_not_transcribed_and_names_them():
    n = note("perkins_plan", "portal-perkins-a.html", "https://wioaplans.dol.gov/node/688301")
    assert "1 picture" in n and "not transcribed" in n and "USBE Organization Chart" in n


def test_a_plan_block_without_pictures_adds_no_picture_sentence():
    src = {"id": "ut-x", "jurisdiction": "utah", "doc_type": "perkins_plan", "url": "https://wioaplans.dol.gov/node/1"}
    assert states.hook("utah", "extra_notes")(src, "html", "Plan: x\nA paragraph.\n", None, "") == ""


def test_the_picture_sentence_counts_every_picture_of_a_block():
    text = states.to_text((FIX / "portal-perkins-d.html").read_bytes(), "html", "perkins_plan", jurisdiction="utah", host="h")
    src = {"id": "ut-x", "jurisdiction": "utah", "doc_type": "perkins_plan", "url": "https://wioaplans.dol.gov/node/689156"}
    assert "1 picture" in states.hook("utah", "extra_notes")(src, "html", text, None, "")


def test_a_sliced_rule_note_says_which_section_was_cut_and_that_the_rest_of_the_rule_is_not_mirrored():
    sl = {"section_start": "R277-705-6.", "section_end_before": "R277-705-7."}
    raw = (FIX / "r277-705.html").read_bytes()
    src = {"id": "ut-x", "jurisdiction": "utah", "doc_type": "rule", "citation": "Utah Admin. Code R277-705-6", "title": "x",
           "url": "https://schools.utah.gov/adminrules/R277-705.php", "slice": sl}
    text = states.to_text(raw, "html", "rule", jurisdiction="utah", host="h", slice_=sl)
    n = ingest.conversion_notes(src, "html", text)
    assert "R277-705-6." in n and "R277-705-7." in n and "authority lines" in n


def test_a_whole_rule_note_adds_no_slice_sentence():
    assert "authority lines" not in note("rule", "r277-914.html", "https://schools.utah.gov/adminrules/R277-914.php")


# ---- the Utah Code PDFs print their own effective date --------------------------------------------------
HEAD = "Utah Code\n\n    Effective 7/1/2026\n    53F-2-311 Career and technical education funding.\n    (1) text\n"


def test_a_statute_pdfs_printed_effective_line_is_its_source_version_as_printed():
    assert states.source_version(HEAD, "statute", "utah", "pdf") == "Effective 7/1/2026"


def test_an_effective_that_is_not_the_head_line_of_the_pdf_is_not_a_version():
    body = "Utah Code\n\n    53F-5-224 Grants.\n    (9) through Effective 7/1/2026, Actionable, and Dynamic\n"
    assert states.source_version(body, "statute", "utah", "pdf") == ""


def test_only_a_statute_pdf_has_a_source_version_here():
    assert states.source_version(HEAD, "procedure", "utah", "pdf") == ""
    assert states.source_version(HEAD, "statute", "utah", "html") == ""
