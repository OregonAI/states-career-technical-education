"""Seam: src.states.extra_notes via src.ingest.conversion_notes, the curator-notes paragraph of a Louisiana document cut
from a PDF."""
from src import ingest

PLAN = {"id": "la-perkins-plan-d", "jurisdiction": "louisiana", "doc_type": "perkins_plan", "format": "pdf",
        "title": "II.D Accountability for Results", "citation": "x",
        "slice": {"section_start": "C. Accountability for Results", "section_end_before": "III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS"}}
POLICY = {"id": "la-lctcs-policy-1-017-technical-education", "jurisdiction": "louisiana", "doc_type": "policy",
          "format": "pdf", "title": "x", "citation": "x",
          "slice": {"section_start": "2. Further, the Board has mandated common course numbering across all technical education",
                    "section_end_before": "Transfer of Coursework from LCTCS Instruction to Postsecondary Instruction of Other"}}
WHOLE = {"id": "la-lctcs-policy-1-003", "jurisdiction": "louisiana", "doc_type": "policy", "format": "pdf", "title": "x",
         "citation": "x"}


def test_a_plan_blocks_notes_say_where_it_was_cut_and_that_the_guides_prompts_were_left_out():
    notes = ingest.conversion_notes(PLAN, "pdf", "text")
    assert "from the first printed 'C. Accountability for Results'" in notes
    assert "to the line before the first printed 'III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS'" in notes
    assert "italics" in notes and "prompt wording" in notes
    assert "named by their printed lines" in notes              # the upright prompts of the accountability block


def test_a_policy_slices_notes_say_where_it_was_cut_and_do_not_claim_a_prompt_removal():
    notes = ingest.conversion_notes(POLICY, "pdf", "text")
    assert "from the first printed '2. Further, the Board has mandated common course numbering" in notes
    assert "prompt" not in notes


def test_a_whole_pdfs_notes_are_the_shared_ones():
    assert "slice" not in ingest.conversion_notes(WHOLE, "pdf", "text") and "printed '" not in ingest.conversion_notes(WHOLE, "pdf", "text")


def test_appendix_g_notes_say_that_its_star_rating_methodology_page_is_a_picture():
    """PDF page 165 of the plan (`Appendix E: Star Rating Methodology`, inside Appendix G) is one 454x616 image with no
    text layer: only its printed heading is in the text, and the notes must say so."""
    src = dict(PLAN, id="la-perkins-plan-app-g", title="Appendix G - Comprehensive Local Needs Assessment Guide")
    notes = ingest.conversion_notes(src, "pdf", "text")
    assert "PDF page 165" in notes and "single image" in notes and "Star Rating Methodology" in notes


def test_another_plan_block_carries_no_image_note():
    assert "single image" not in ingest.conversion_notes(PLAN, "pdf", "text")
