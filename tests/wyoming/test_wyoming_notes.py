"""Seam: src.ingest.conversion_notes for Wyoming's PDFs (the notes a reader sees under each document). A sliced
document must say what it is a cut of and where the cut begins and ends; a source whose images hold words the text
layer lacks must say so."""
from src import ingest

PLAN_SLICE = {"section_start": "C. Fiscal Responsibility", "section_end_before": "D. Accountability For Results"}
PARAS = {"section_start": "(xxvi) Establish criteria and guidelines for the",
         "section_end_before": "(xxx) Effective school year 2017-2018 and each school"}


def notes(src, text="x\n"):
    return ingest.conversion_notes({"id": "wy-x", "jurisdiction": "wyoming", "format": "pdf", **src}, "pdf", text)


def test_a_plan_block_names_the_file_it_is_cut_from_and_both_markers():
    n = notes({"doc_type": "perkins_plan", "title": "C. Fiscal Responsibility", "slice": PLAN_SLICE})
    assert "one 15-page PDF" in n
    assert "from the first printed 'C. Fiscal Responsibility' to the line before the first printed 'D. Accountability For Results'" in n
    assert "prints no Plan Guide prompt" in n


def test_the_last_block_says_it_runs_to_the_end_of_the_file():
    n = notes({"doc_type": "perkins_plan", "title": "E. Glossary",
               "slice": {"section_start": "E. Glossary", "section_end_before": "[end of file]"}})
    assert "to the end of the file" in n
    assert "[end of file]" not in n


def test_the_title_page_says_its_logo_and_photograph_are_pictures():
    n = notes({"doc_type": "perkins_plan", "title": "Perkins V State Plan", "id": "wy-perkins-plan-cover",
               "slice": {"section_start": "CTE\nPerkins V State Plan", "section_end_before": "A. Plan Development and Consultation"}})
    assert "'WDE CTE' logo and a photograph" in n


def test_a_statute_cut_says_it_is_a_cut_of_the_title_and_that_the_rest_of_the_section_is_not_here():
    n = notes({"doc_type": "statute", "citation": "W.S. 21-2-202(a)(xxvi) through (xxix)", "title": "T", "slice": PARAS})
    assert "Title 21 as one PDF" in n
    assert "from the first printed '(xxvi) Establish criteria and guidelines for the' to the line before the first printed '(xxx) Effective school year 2017-2018 and each school'" in n


def test_a_whole_section_cut_is_not_described_as_part_of_a_section():
    n = notes({"doc_type": "statute", "citation": "W.S. 21-2-307", "title": "T",
               "slice": {"section_start": "21-2-307. State", "section_end_before": "ARTICLE 4"}})
    assert "the rest of the section" not in n


def test_the_guidance_letterhead_pictures_are_named_as_not_in_the_text():
    n = notes({"doc_type": "policy", "id": "wy-ctso-funding-guidance", "title": "T"})
    assert "letterhead" in n and "not in this text" in n


def test_a_source_with_no_picture_to_report_gets_only_the_shared_note():
    assert notes({"doc_type": "rule", "id": "wy-wde-rule-ch-10", "title": "T"}).endswith("written as their letters).")


def test_a_cut_of_the_rule_says_the_effective_date_and_reference_number_are_not_in_it():
    n = notes({"doc_type": "rule", "id": "wy-wde-rule-ch-10-3-e-vi", "title": "T",
               "slice": {"section_start": "(vi) 2014 Wyoming", "section_end_before": "(vii) 2023 Wyoming"}})
    assert "first page" in n and "Effective Date" in n and "Reference Number" in n and "not part of this document" in n
    assert "from the first printed '(vi) 2014 Wyoming' to the line before the first printed '(vii) 2023 Wyoming'" in n
