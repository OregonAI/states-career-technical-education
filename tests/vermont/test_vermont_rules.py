"""Seam: src.states (to_text, check_identity) for the rules Vermont's Agency of Education posts as PDFs: a rule cut out of a
larger file (the Standards Board's Licensing Rules, the State Board's Series 2000) and a whole series (Series 2370).

The fixtures in tests/fixtures/vermont/ are pages of the files the corpus Fetcher returned on 2026-12-04, rewritten by
Ghostscript to shrink them (pdftotext prints the same text before and after): licensing-rules-pages.pdf is pages 15, 16,
24, 25, 60, 61, 73, 74 and 75 of the 223-page Licensing Rules, eqs-2000-page-9.pdf page 9 of Series 2000, and
rule-2370-pages.pdf pages 1 and 35 of Series 2370."""
from pathlib import Path

import pytest

from src import perkins_pdf, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "vermont"
LICENSING = (FIX / "licensing-rules-pages.pdf").read_bytes()
EQS = (FIX / "eqs-2000-page-9.pdf").read_bytes()

R5231_2 = {"section_start": "5231.2 An applicant for a Career Technical Education endorsement (17)",
           "section_end_before": "5231.4 Applicants for the Junior ROTC Instructor"}
R5340 = {"section_start": "5340 Apprenticeship License for Individuals Seeking Licensure as Career",
         "section_end_before": "5350 Temporary Licenses: Provisional Licenses and Endorsements"}
R5440_92 = {"section_start": "5440-92 Career Technical Center Director", "section_end_before": "5440-93 Director of Curriculum"}
R5440_17 = {"section_start": "5440-17 Career Technical Education\n",
            "section_end_before": "5440-73 Career Technical Education School Counseling Coordinator"}
R2120_3 = {"section_start": "2120.3. Career Technical Education", "section_end_before": "2120.4. Personalized Learning Plans"}


def cut(raw, slice_):
    return states.to_text(raw, "pdf", "rule", jurisdiction="vermont", slice_=slice_, host="education.vermont.gov")


def test_a_rule_runs_from_its_printed_start_to_the_text_before_the_next_rules_heading():
    text = cut(LICENSING, R5340)
    assert text.startswith("5340 Apprenticeship License for Individuals Seeking Licensure as Career\n     Technical Educators\n")
    assert "5340.8 Applicants for an Apprenticeship Career Technical endorsement in Driver" in text
    assert "5350 Temporary Licenses" not in text and "5332.1" not in text


def test_the_pages_furniture_inside_a_cut_is_kept_as_extracted_and_a_cut_that_crosses_a_page_is_one_text():
    text = cut(LICENSING, R5340)
    assert "Licensing Rules" in text and "Page 24 of 223" in text
    assert "or endorsement request shall not be approved before June 1 for the" in text


def test_a_numbered_paragraph_of_a_rule_can_open_a_cut_in_the_middle_of_its_section():
    text = cut(LICENSING, R5231_2)
    assert text.startswith("5231.2 An applicant for a Career Technical Education endorsement (17), or an")
    assert "5231.3 Career Technical Education Directors (92)" in text
    assert "5231.4" not in text and "School Nurse" not in text


def test_an_endorsement_rule_is_cut_at_the_next_endorsements_heading():
    text = cut(LICENSING, R5440_92)
    assert text.startswith("5440-92 Career Technical Center Director")
    assert "labor, and industry" in text and text.rstrip().endswith("Page 60 of 223\n Revised 2024")
    assert "5440-93" not in text


def test_a_marker_that_is_a_whole_printed_line_does_not_match_the_table_of_contents_row_that_only_begins_with_its_words():
    text = cut(LICENSING, R5440_17)
    assert text.startswith("5440-17 Career Technical Education\n")
    assert "5440-73" not in text


def test_a_rule_cut_from_a_series_opens_on_its_own_number():
    text = cut(EQS, R2120_3)
    assert text.startswith("2120.3. Career Technical Education\n")
    assert text.rstrip().endswith("subject to the requirements of 16 V.S.A. §1545.")


def test_a_marker_the_file_does_not_print_is_an_error_not_a_guess():
    with pytest.raises(ValueError, match="is not printed"):
        cut(LICENSING, {"section_start": "5999 Nothing", "section_end_before": "5350 Temporary Licenses"})
    with pytest.raises(ValueError, match="is not printed"):
        cut(LICENSING, {"section_start": R5340["section_start"], "section_end_before": "5999 Nothing"})


def rule_entry(slice_, identity):
    return {"id": "vt-test", "jurisdiction": "vermont", "doc_type": "rule", "format": "pdf", "title": "Rule 5340",
            "identity_text": identity, "slice": slice_}


def test_a_cut_is_the_cited_rule_when_it_opens_on_the_heading_the_entry_names():
    states.check_identity(rule_entry(R5340, "5340 Apprenticeship License for Individuals Seeking Licensure as Career Technical Educators"),
                          cut(LICENSING, R5340), "pdf")


def test_a_cut_that_opens_on_another_rule_is_refused_even_when_it_prints_the_cited_headings_words_later():
    other = cut(LICENSING, R5231_2)
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(rule_entry(R5340, "5340 Apprenticeship License"), other + "\n5340 Apprenticeship License\n", "pdf")


def test_a_whole_series_is_the_cited_one_when_its_cover_prints_the_series_title():
    series = (FIX / "rule-2370-pages.pdf").read_bytes()
    text = states.to_text(series, "pdf", "rule", jurisdiction="vermont")
    entry = {"id": "vt-test", "jurisdiction": "vermont", "doc_type": "rule", "format": "pdf", "title": "Series 2370",
             "identity_text": "Series 2370 - Career and Technical Education State Board Regulations"}
    states.check_identity(entry, text, "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**entry, "identity_text": "Series 2380 - Quality Criteria"}, text, "pdf")


def test_a_cut_that_ends_mid_page_does_not_end_on_the_indentation_of_the_marker_that_follows_it():
    text = cut(LICENSING, R5231_2)
    assert text.endswith("licensed teaching experience.\n")
    assert not any(line and not line.strip() for line in text.splitlines())


@pytest.mark.parametrize("slice_", [R5340, R5231_2, R5440_92])
def test_a_cut_has_no_run_of_blank_lines_as_the_shared_pdf_reader_writes_a_whole_file(slice_):
    assert "\n\n\n" in "\n".join(perkins_pdf.layout_pages(LICENSING))      # the page breaks of the input make the runs
    assert "\n\n\n" not in cut(LICENSING, slice_)


R5443_3 = {"section_start": "5443.3 An Educator who holds a Career Technical Educator (17) endorsement,",
           "section_end_before": "5444 Endorsement Standards"}


def test_the_two_cte_paragraphs_of_the_additional_endorsements_rule_are_cut_without_the_general_paragraphs_before_them():
    text = states.to_text((FIX / "licensing-rules-page-37.pdf").read_bytes(), "pdf", "rule", jurisdiction="vermont",
                          slice_=R5443_3, host="education.vermont.gov")
    assert text.startswith("5443.3 An Educator who holds a Career Technical Educator (17) endorsement,")
    assert "5443.4 Applicants applying for the Transportation CTE Sub-endorsement in" in text
    assert text.rstrip().endswith("an associate’s degree in driver education.")
    assert "5443.2" not in text and "5444" not in text
