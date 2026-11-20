"""Seam: src.states (to_text, check_identity, effective_date, source_version) for Wisconsin Administrative Code
chapter PDFs (docs.legis.wisconsin.gov/code/admin_code/<agency>/<chapter>.pdf), fetched 2026-11-19. Fixtures, whole pages
of the fetched files (pdfseparate/pdfunite, content unchanged), except rule-tcs-9.pdf, the whole 2-page chapter:
  rule-pi-34-excerpt.pdf = pages 13 and 14 of pi/34.pdf (PI 34.037 to PI 34.0375)
  rule-pi-8-excerpt.pdf  = page 3 of pi/8.pdf (PI 8.01 (2) (k) to (o))"""
import re
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "wisconsin"
TCS9 = (FIX / "rule-tcs-9.pdf").read_bytes()
PI34 = (FIX / "rule-pi-34-excerpt.pdf").read_bytes()
PI8 = (FIX / "rule-pi-8-excerpt.pdf").read_bytes()
WHOLE = {"section_start": "[start of file]", "section_end_before": "[end of file]"}


def rule(raw, start, end):
    return states.to_text(raw, "pdf", "rule", jurisdiction="wisconsin",
                          slice_={"section_start": start, "section_end_before": end}, host="docs.legis.wisconsin.gov")


def test_a_whole_chapter_is_read_from_the_first_line_to_the_last_in_column_order():
    text = rule(TCS9, "[start of file]", "[end of file]")
    lines = text.splitlines()
    assert lines[0] == "Published under s. 35.93, Wis. Stats., by the Legislative Reference Bureau."
    assert lines[-1] == "Register November 2024 No. 827"
    assert "TCS 9.01 Purpose. This chapter establishes the format\nand procedures" in text


def test_the_files_quotation_marks_and_apostrophes_are_restored_where_the_text_layer_has_x_y_and_open_bracket():
    text = rule(TCS9, "[start of file]", "[end of file]")
    assert "(2) “Articulation agreement” means an agreement" in text
    assert "technical college district’s associate degree" in text
    assert "(a) The student’s social security number" in text
    assert "XBoardY" not in text and "[s " not in text


def test_a_y_right_after_the_opening_x_is_the_words_capital_and_not_the_close():
    from src.states import wisconsin
    assert wisconsin._restore_quotes(["(11) XYouth options programY means enrollment", "(1) XBoardY means"]) == \
        ["(11) \u201cYouth options program\u201d means enrollment", "(1) \u201cBoard\u201d means"]
    text = rule(TCS9, "[start of file]", "[end of file]")
    assert "(11) “Youth options program” means" in text
    assert "“”" not in text and not re.search(r"[a-z]Y\b", text)


def test_an_x_that_begins_a_roman_numeral_is_not_a_quotation_mark_when_the_text_has_no_typographic_marks():
    from src.states import wisconsin
    lines = ["Subchapter XI Provisions", "(1) XBoardY means the"]
    assert wisconsin._restore_quotes(lines) == ["Subchapter XI Provisions", "(1) \u201cBoard\u201d means the"]


def test_a_quotation_that_wraps_a_line_is_restored_too():
    text = rule(TCS9, "[start of file]", "[end of file]")
    assert "“Compulsory school attendance participation” means" in text.replace("\n", " ")


def test_a_closing_quotation_mark_printed_against_the_next_word_is_restored_without_adding_a_space():
    text = rule(TCS9, "[start of file]", "[end of file]")
    assert "(1) “Advanced standing”means postsecondary credit granted" in text


def test_a_chapter_that_prints_real_quotation_marks_is_left_alone():
    text = rule(PI34, "[start of file]", "[end of file]")
    assert "”" in text and "’" in text
    from src.states import wisconsin
    lines = ["Subchapter XI — Provisions", "(1) “Board” means the board’s"]
    assert wisconsin._restore_quotes(lines) == lines          # its X is a roman numeral, and its marks are real


def test_a_text_layer_with_an_unclosed_x_is_refused():
    from src.states import wisconsin
    with pytest.raises(ValueError, match="quotation"):
        wisconsin._restore_quotes(["(1) XBoardY means the", "(2) XDistrict means the", "board."])


def test_a_rule_slice_runs_from_the_section_heading_to_the_line_before_the_next():
    text = rule(PI34, "PI 34.037", "PI 34.0374")
    lines = text.splitlines()
    assert lines[0].startswith("PI 34.037 Tier I, experience-based license for tech-")
    assert not any(l.startswith("PI 34.0374 Tier") for l in lines)
    assert lines[-1].startswith("History: CR 17-093: cr. Register July 2018 No. 751, eff. 8-1-18.")


def test_a_paragraph_slice_ends_on_a_short_marker_that_fits_one_line():
    text = rule(PI8, "(k) Curriculum plan.", "(L) Instruction.")
    assert text.splitlines()[0] == "(k) Curriculum plan. 1. In this paragraph:"
    assert text.splitlines()[-1] == "and social studies education."
    assert not any(l.startswith("(L)") for l in text.splitlines())


def test_identity_of_a_rule_section_and_of_a_chapter():
    sec = {"id": "wi-pi-34-037", "jurisdiction": "wisconsin", "doc_type": "rule", "citation": "Wis. Admin. Code s. PI 34.037",
           "title": "PI 34.037 Tier I, experience-based license for technical and vocational education subjects.",
           "slice": {"section_start": "PI 34.037", "section_end_before": "PI 34.0374"}}
    states.check_identity(sec, rule(PI34, "PI 34.037", "PI 34.0374"), "pdf")
    with pytest.raises(ValueError, match="PI 34.037"):
        states.check_identity({**sec, "citation": "Wis. Admin. Code s. PI 34.0375"}, rule(PI34, "PI 34.037", "PI 34.0374"), "pdf")
    chap = {"id": "wi-tcs-9", "jurisdiction": "wisconsin", "doc_type": "rule", "citation": "Wis. Admin. Code ch. TCS 9",
            "title": "Chapter TCS 9 DISTRICT REPORTING OF STUDENTS PARTICIPATING IN COMPULSORY SCHOOL ATTENDANCE, ATTENDANCE AT TECHNICAL COLLEGE AND TECHNICAL PREPARATION PROGRAMS", "slice": WHOLE}
    states.check_identity(chap, rule(TCS9, "[start of file]", "[end of file]"), "pdf")
    with pytest.raises(ValueError, match="TCS 9"):
        states.check_identity({**chap, "citation": "Wis. Admin. Code ch. TCS 3"}, rule(TCS9, "[start of file]", "[end of file]"), "pdf")


def test_a_rule_section_takes_its_effective_date_from_the_last_effective_date_its_history_prints():
    assert states.effective_date(rule(PI34, "PI 34.037", "PI 34.0374"), "rule", "wisconsin") == "2018-08-01"
    assert states.effective_date(rule(PI34, "PI 34.0374", "PI 34.0375"), "rule", "wisconsin") == "2024-08-01"


def test_an_effective_date_that_wraps_across_two_lines_is_read():
    history = ("PI 34.0345 Tier I, Example. (1) x\nHistory: CR 17-093: cr. Register July 2018 No. 751, eff. 8-1-18; EmR1909:\n"
               "emerg. am. (1) (intro.), eff. 1-14-19; CR 24-016: r. and recr. Register July 2024 No. 823, eff. 8-\n"
               "1-24; correction in (1) (a), (5), (6) made under s. 35.17, Stats., Register July 2024\nNo. 823.\n")
    assert states.effective_date(history, "rule", "wisconsin") == "2024-08-01"


def test_a_whole_chapter_has_no_single_effective_date_and_prints_the_register_date_as_its_version():
    text = rule(TCS9, "[start of file]", "[end of file]")
    assert states.effective_date(text, "rule", "wisconsin") is None
    assert states.source_version(text, "rule", "wisconsin", "pdf") == "Register November 2024 No. 827"
