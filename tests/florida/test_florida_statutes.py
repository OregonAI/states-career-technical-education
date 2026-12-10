"""Seam: src.states.to_text and src.states.check_identity for the Florida Legislature's Online Sunshine section pages
(leg.state.fl.us/statutes). Fixtures in tests/fixtures/florida/ are the unchanged bytes fetched 2026-12-04 through the
corpus Fetcher: s. 1012.43 (two subsections), s. 1003.492 (links inside the text) and s. 1003.4282 (nested paragraphs,
italic run-in headings and unnumbered continuation paragraphs)."""
import re
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "florida"
CAREER_TEACHERS = (FIX / "fs-1012-43.html").read_bytes()
INDUSTRY = (FIX / "fs-1003-492.html").read_bytes()
DIPLOMA = (FIX / "fs-1003-4282.html").read_bytes()


def statute(raw, slice_=None):
    return states.to_text(raw, "html", "statute", jurisdiction="florida", slice_=slice_, host="www.leg.state.fl.us")


def test_a_section_is_its_heading_one_line_per_numbered_paragraph_and_its_history():
    lines = statute(CAREER_TEACHERS).splitlines()
    assert lines[0] == "1012.43 Career teachers.—"
    assert lines[1] == ("(1) Career teachers and other teachers who qualify for certificates on the basis of nonacademic "
                        "preparation shall be entitled to all the contractual rights and privileges now granted to other "
                        "instructional personnel holding equivalent certificates.")
    assert lines[2].startswith("(2) A holder of a certificate based on nonacademic preparation")
    assert lines[3] == "History.—s. 718, ch. 2002-387; s. 134, ch. 2004-357."
    assert len(lines) == 4


def test_a_link_inside_a_sentence_is_read_as_its_text_and_stays_in_the_line():
    lines = statute(INDUSTRY).splitlines()
    assert lines[1].startswith("(1) Secondary schools offering career-themed courses, as defined in s. 1003.493(1)(b), and career")


def test_a_nested_paragraph_is_a_line_of_its_own_and_the_run_in_heading_stays_in_its_line():
    lines = statute(DIPLOMA).splitlines()
    assert "(3) STANDARD HIGH SCHOOL DIPLOMA; COURSE AND ASSESSMENT REQUIREMENTS.—" in lines
    assert any(l.startswith("(a) Four credits in English Language Arts (ELA).—The four credits must be in ELA I, II, III, and IV.")
               for l in lines)


def test_a_continuation_paragraph_under_a_subsection_is_its_own_line_before_the_next_subsection():
    lines = statute(DIPLOMA).splitlines()
    at = next(i for i, l in enumerate(lines) if l.startswith("The instructional methodology used in these courses must comprise"))
    label = re.compile(r"^(\(\w+\)|\d+\.|[a-z]\.) ")
    assert label.match(lines[at - 1]) and label.match(lines[at + 1])
    assert not label.match(lines[at])


def test_a_page_with_no_section_is_refused():
    with pytest.raises(ValueError, match="no section"):
        statute(b"<html><body>Access denied</body></html>")


def test_a_slice_is_the_lines_from_the_first_printed_start_to_the_line_before_the_end():
    sl = {"section_start": "(7) CAREER EDUCATION COURSES THAT SATISFY HIGH SCHOOL CREDIT REQUIREMENTS.",
          "section_end_before": "(8) STUDENTS WITH DISABILITIES."}
    lines = statute(DIPLOMA, sl).splitlines()
    assert lines[0].startswith("(7) CAREER EDUCATION COURSES THAT SATISFY HIGH SCHOOL CREDIT REQUIREMENTS.")
    assert not any(l.startswith("(8)") for l in lines)
    assert lines[-1].startswith("The State Board of Education shall adopt rules") or lines[-1].startswith("(")
    assert len(lines) < 40


def test_a_slice_whose_start_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="not printed"):
        statute(DIPLOMA, {"section_start": "(99) NOTHING", "section_end_before": "(100)"})


def src(cite, title="T", **kw):
    return {"id": "fl-x", "jurisdiction": "florida", "doc_type": "statute", "citation": cite, "title": title,
            "identity_text": "Career teachers.", **kw}


def test_a_section_is_the_cited_section_when_the_first_line_prints_its_number_and_the_title_is_in_the_text():
    states.check_identity(src("s. 1012.43, Florida Statutes (2026)"), statute(CAREER_TEACHERS), "html")


def test_a_page_for_another_section_is_refused_even_when_the_title_words_are_present():
    with pytest.raises(ValueError, match="is not s. 1012.44"):
        states.check_identity(src("s. 1012.44, Florida Statutes (2026)"), statute(CAREER_TEACHERS), "html")


def test_a_number_that_only_begins_with_the_cited_one_is_not_the_cited_section():
    # 1003.492 must not be accepted as 1003.49
    with pytest.raises(ValueError, match="is not s. 1003.49:"):
        states.check_identity(src("s. 1003.49, Florida Statutes (2026)", identity_text="Industry-certified"), statute(INDUSTRY), "html")


def test_a_subsection_slice_is_the_cited_one_when_the_section_number_matches_and_the_first_line_opens_on_it():
    sl = {"section_start": "(9) CAREER AND TECHNICAL EDUCATION GRADUATION PATHWAY OPTION.", "section_end_before": "(10)"}
    cite = "s. 1003.4282(9), Florida Statutes (2026)"
    text = statute(DIPLOMA, sl)
    states.check_identity(src(cite, identity_text="CAREER AND TECHNICAL EDUCATION GRADUATION PATHWAY OPTION", slice=sl), text, "html")
    with pytest.raises(ValueError, match="does not open on"):
        states.check_identity(src("s. 1003.4282(10), Florida Statutes (2026)",
                                  identity_text="CAREER AND TECHNICAL EDUCATION GRADUATION PATHWAY OPTION", slice=sl), text, "html")


def test_a_cut_is_refused_when_its_url_is_another_section_than_the_cited_one():
    sl = {"section_start": "(9) CAREER AND TECHNICAL EDUCATION GRADUATION PATHWAY OPTION.", "section_end_before": "(10)"}
    url = "http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=1000-1099/1003/Sections/1003.4156.html"
    with pytest.raises(ValueError, match="url is not s. 1003.4282"):
        states.check_identity(src("s. 1003.4282(9), Florida Statutes (2026)", url=url, slice=sl,
                                  identity_text="CAREER AND TECHNICAL EDUCATION GRADUATION PATHWAY OPTION"),
                              statute(DIPLOMA, sl), "html")


def test_a_three_digit_chapter_is_filed_under_a_zero_padded_page_name_and_is_still_that_section():
    # Chapter 446: .../0400-0499/0446/Sections/0446.0915.html
    url = "http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0400-0499/0446/Sections/0446.0915.html"
    text = "446.0915 Work-based learning opportunities.—\n(1) text\n"
    states.check_identity(src("s. 446.0915, Florida Statutes (2026)", url=url, identity_text="Work-based learning opportunities"), text, "html")
    with pytest.raises(ValueError, match="url is not s. 446.0916"):
        states.check_identity(src("s. 446.0916, Florida Statutes (2026)", url=url, identity_text="Work-based"),
                              "446.0916 Work-based learning opportunities.—\n", "html")


def test_a_cut_paragraph_whose_first_line_opens_on_a_numbered_run_in_item_is_still_the_cited_paragraph():
    # s. 1011.62(17)(f) prints as '(f)1. A value of ...' with no space after the letter
    text = "(f)1. A value of 0.025 is assigned to each student who earns a CAPE Digital Tool certificate.\n2. From the funds"
    sl = {"section_start": "(f)1. A value of 0.025", "section_end_before": "(g) Bonuses"}
    cite = "s. 1011.62(17)(f), Florida Statutes (2026)"
    url = "http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=1000-1099/1011/Sections/1011.62.html"
    states.check_identity(src(cite, url=url, slice=sl, identity_text="CAPE Digital Tool certificate"), text, "html")
    with pytest.raises(ValueError, match="does not open on"):
        states.check_identity(src("s. 1011.62(17)(g), Florida Statutes (2026)", url=url, slice=sl,
                                  identity_text="CAPE Digital Tool certificate"), text, "html")
    with pytest.raises(ValueError, match="does not open on"):      # (ff) is not (f)
        states.check_identity(src(cite, url=url, slice=sl, identity_text="x"), "(ff)1. A value", "html")


def test_a_lettered_paragraph_cut_is_that_paragraph_and_stops_before_the_next_letter():
    # s. 1012.39 (fixture: the page's unchanged bytes): paragraph (1)(c), nondegreed teachers of career programs
    sl = {"section_start": "(c) Part-time and full-time nondegreed teachers of career programs.",
          "section_end_before": "(d) Part-time, nondegreed teachers of fine and performing arts."}
    lines = statute((FIX / "fs-1012-39.html").read_bytes(), sl).splitlines()
    assert lines[0].startswith("(c) Part-time and full-time nondegreed teachers of career programs.")
    assert not any(l.startswith("(d)") for l in lines)
    assert not any(l.startswith("(b)") for l in lines)
    assert len(lines) >= 2
    src_ = src("s. 1012.39(1)(c), Florida Statutes (2026)", identity_text="nondegreed teachers of career programs", slice=sl,
               url="http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=1000-1099/1012/Sections/1012.39.html")
    states.check_identity(src_, "\n".join(lines), "html")


# A chapter page (leg.state.fl.us/statutes/index.cfm?...URL=1000-1099/1012/1012.html) holds every section of the chapter as its own
# `Section` block. Two section pages laid end to end stand in for one: the reader walks every block.
CHAPTER_PAGE = CAREER_TEACHERS + INDUSTRY
CH_1012 = "http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=1000-1099/1012/1012.html"
WHOLE_SECTION = {"section_start": "1012.43", "section_end_before": "1003.492"}


def test_a_whole_section_cut_from_its_chapter_page_is_the_cited_section_and_stops_before_the_next_one():
    text = statute(CHAPTER_PAGE, WHOLE_SECTION)
    assert text.splitlines()[0].startswith("1012.43 Career teachers") and "1003.492" not in text
    states.check_identity(src("s. 1012.43, Florida Statutes (2026)", url=CH_1012, slice=WHOLE_SECTION), text, "html")


def test_a_cut_from_the_chapter_page_of_another_chapter_or_for_another_section_is_refused():
    text = statute(CHAPTER_PAGE, WHOLE_SECTION)
    other_chapter = CH_1012.replace("1012", "1011")
    with pytest.raises(ValueError, match="url is not s. 1012.43"):
        states.check_identity(src("s. 1012.43, Florida Statutes (2026)", url=other_chapter, slice=WHOLE_SECTION), text, "html")
    with pytest.raises(ValueError, match="url is not s. 1012.44"):       # the cut's slice does not start at the cited section
        states.check_identity(src("s. 1012.44, Florida Statutes (2026)", url=CH_1012, slice=WHOLE_SECTION), text, "html")
    with pytest.raises(ValueError, match="does not open on s. 1012.44"):  # the slice names the cited section but the text is another's
        states.check_identity(src("s. 1012.44, Florida Statutes (2026)", url=CH_1012,
                                  slice={"section_start": "1012.44", "section_end_before": "1003.492"}), text, "html")


def test_the_note_for_a_whole_section_cut_from_a_chapter_page_names_the_page_and_does_not_call_the_rest_general_law():
    note = states.hook("florida", "extra_notes")(src("s. 1012.43, Florida Statutes (2026)", url=CH_1012, slice=WHOLE_SECTION), "html", "", None, "")
    assert "chapter's page" in note and "general education law" not in note
