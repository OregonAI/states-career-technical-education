"""Seam: src.states.to_text for the appendices of Illinois' Perkins V state plan, which ISBE posts as one 399-page PDF
(Il-Perkins-V-Appendicies.pdf) and cut here at the appendix title pages.

The fixture tests/fixtures/illinois/perkins-plan-appendices-pages.pdf is eighteen pages of that PDF fetched 2026-12-04
through the corpus Fetcher (its pages 7, 8, 9, 10, 11, 12, 13, 19, 37, 38, 141, 142, 306, 307, 322, 323, 329 and 330:
the title pages of appendices B to N, the scanned executive order of B, the first pages of D and F, the last page of F),
written out by Ghostscript because the whole file is 11.6 MB. `pdftotext -layout` of the pages is identical,
character for character, to those pages of the original. perkins-plan-pages.pdf is the plan itself."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "illinois"
APPENDICES = (FIX / "perkins-plan-appendices-pages.pdf").read_bytes()
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()

APP_B = {"section_start": "Appendix B: Executive Order Signed by Governor JB\nPritzker",
         "section_end_before": "Appendix C: Education for Employment System (EFE)"}
APP_D = {"section_start": "Appendix D: Secondary Instructional Programs that are\nCurrently Undergoing Evaluation",
         "section_end_before": "Appendix E: ISBE Program Approval Process and Program\nQuality Review"}
APP_F = {"section_start": "Appendix F: ICCB Program Approval Process\n",
         "section_end_before": "Appendix G: Secondary Local Needs Assessment and\n"}
APP_K = {"section_start": "Appendix K: College and Career Pathway Endorsements\n(CCPE)",
         "section_end_before": "Appendix L: Special Populations as Defined in Perkins V"}


def cut(slice_, raw=APPENDICES, doc_type="perkins_plan"):
    return states.to_text(raw, "pdf", doc_type, jurisdiction="illinois", slice_=slice_, host="www.isbe.net")


def test_an_appendix_runs_from_its_title_page_to_the_line_before_the_next_appendix_title():
    text = cut(APP_D)
    assert text.startswith("Appendix D: Secondary Instructional Programs that are\nCurrently Undergoing Evaluation")
    assert "State Fiscal Year (SFY) 2021 CIP Changes Crosswalk" in text
    assert "Appendix E" not in text


def test_a_procedure_cut_from_the_appendices_file_is_read_the_same_way():
    text = cut(APP_F, doc_type="procedure")
    assert text.startswith("Appendix F: ICCB Program Approval Process\n")
    assert "PROGRAM APPROVAL MANUAL" in " ".join(text.split())
    assert "Appendix G" not in text


def test_a_ligature_in_a_printed_title_is_read_as_its_letters_so_a_marker_can_name_it():
    assert "Appendix L" not in cut(APP_K)


def test_pages_outside_the_cut_may_have_no_text_layer():
    assert cut(APP_D)            # pages 8 and 9 (the scanned executive order) and 330 are in the fixture


def test_a_scanned_page_inside_the_cut_is_refused_not_silently_dropped():
    with pytest.raises(ValueError, match="no text layer"):
        cut(APP_B)


def test_a_marker_that_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="section_start"):
        cut({"section_start": "Appendix Z: Nothing\n", "section_end_before": "Appendix E"})
    with pytest.raises(ValueError, match="section_end_before"):
        cut({"section_start": APP_D["section_start"], "section_end_before": "Appendix Z: Nothing\n"})


def test_a_pdf_that_is_neither_the_plan_nor_its_appendices_is_refused():
    other = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
             b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>endobj\n"
             b"4 0 obj<</Length 56>>stream\nBT /F1 12 Tf 72 700 Td (Some other file with Appendix D) Tj ET\nendstream\nendobj\n"
             b"5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj\ntrailer<</Root 1 0 R/Size 6>>\n%%EOF\n")
    with pytest.raises(ValueError, match="not the Illinois"):
        cut(APP_D, raw=other)


def test_an_appendix_note_names_the_cut_and_says_no_prompt_wording_was_taken_out():
    from src import ingest
    n = ingest.conversion_notes({"id": "il-x", "jurisdiction": "illinois", "doc_type": "perkins_plan", "citation": "x",
                                 "title": "t", "slice": APP_D}, "pdf", "text")
    assert "Appendix D: Secondary Instructional Programs that are Currently Undergoing Evaluation" in n
    assert "Appendix E: ISBE Program Approval Process and Program Quality Review" in n
    assert "prompt wording" not in n


def test_an_appendix_is_the_cited_one_when_it_opens_on_its_identity_text():
    src = {"id": "il-x", "jurisdiction": "illinois", "doc_type": "perkins_plan", "format": "pdf", "title": "t",
           "citation": "x", "slice": APP_D,
           "identity_text": "Appendix D: Secondary Instructional Programs that are Currently Undergoing Evaluation"}
    states.check_identity(src, cut(APP_D), "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**src, "identity_text": "Appendix F: ICCB Program Approval Process"}, cut(APP_D), "pdf")


APP_J = {"section_start": "Appendix J: Post Secondary Local Application\n",
         "section_end_before": "Appendix K: College and Career Pathway Endorsements\n"}
APPENDICES_J = (FIX / "perkins-plan-appendices-j-pages.pdf").read_bytes()
"""The J fixture is pages 187 to 190, 305 and 306 of the same file fetched 2026-12-04: the title page of I, the title
page and first two pages of J (its guidelines), the last page of J and the title page of K."""


def test_the_postsecondary_local_application_guidelines_are_cut_whole_from_their_title_page():
    text = " ".join(cut(APP_J, raw=APPENDICES_J).split())
    assert text.startswith("Appendix J: Post Secondary Local Application")
    assert "Illinois Postsecondary Perkins Local Application Guidelines FY2025-2028" in text
    assert "Application Completion Process" in text
    assert "ACKNOWLEDGEMENT OF GRANT PROCESSES" in text
    assert "Appendix I" not in text and "Appendix K" not in text
