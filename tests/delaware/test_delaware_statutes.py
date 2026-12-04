"""Seam: src.states (to_text, check_identity, notes) for the Delaware Code's chapter pages (delcode.delaware.gov).
Fixtures in tests/fixtures/delaware/ are the unchanged bytes fetched 2026-12-04 through the corpus Fetcher: 14 Del. C.
chapter 26 (a whole chapter page), the page of Title 14 chapter 1 subchapter I (a section list that holds § 104) and the
page of chapter 10 subchapter II (holds § 1029, whose text has an italic <span>)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "delaware"
CHAPTER = (FIX / "de-code-ch-26.html").read_bytes()
SUBCHAPTER_1 = (FIX / "de-code-title14-ch1-sc1.html").read_bytes()
SUBCHAPTER_10_2 = (FIX / "de-code-title14-ch10-sc2.html").read_bytes()
HOST = "delcode.delaware.gov"


def statute(raw, sl=None):
    return states.to_text(raw, "html", "statute", jurisdiction="delaware", slice_=sl, host=HOST)


def test_a_chapter_page_is_its_heading_then_each_section_heading_paragraphs_and_history_note_one_per_line():
    lines = statute(CHAPTER).splitlines()
    assert lines[0] == "CHAPTER 26. Vocational School"
    assert lines[1] == ("§ 2601. Power of county vocational-technical high school districts and county "
                        "vocational-technical school districts to levy taxes for school purposes.")
    assert lines[2].startswith("(a) Any county vocational-technical high school district or county vocational-technical "
                               "center district may, in addition to the amounts appropriated")
    assert lines[3].startswith("(1) The amount to be raised by taxation for current expense must not exceed 26.50 cents")
    assert lines[7].startswith("(c) After a general reassessment of all real estate in the county")
    assert lines[9].startswith("14 Del. C. 1953, § 2601; 56 Del. Laws, c. 111; 60 Del. Laws, c. 429, § 1;")
    assert lines[9].endswith("83 Del. Laws, c. 14, § 1; 85 Del. Laws, c. 354, § 2;")
    assert "§ 2605. Enrollment in the Sussex County Vocational-Technical High School District." in lines
    assert lines[-1].endswith("85 Del. Laws, c. 199, § 1;")
    assert len([l for l in lines if l.startswith("§ 26")]) == 5


def test_the_sites_menus_search_and_footer_are_not_text_of_the_law():
    text = statute(CHAPTER)
    for furniture in ("Toggle navigation", "Authenticated PDF", "Delaware General Assembly", "Twitter", "Laws of Delaware",
                      "Title 14 Education"):
        assert furniture not in text
    assert "<" not in text and "\xa0" not in text


PARA_14 = {"section_start": "(14) Under Chapter 33 of this title, serve as the State Board for Vocational-Technical Education",
           "section_end_before": "(c) (1) The Department, through the Secretary, shall provide reasonable staff support"}


def test_a_slice_is_the_lines_from_the_first_to_the_line_before_the_end_marker():
    lines = statute(SUBCHAPTER_1, PARA_14).splitlines()
    assert len(lines) == 1
    assert lines[0].startswith("(14) Under Chapter 33 of this title, serve as the State Board for Vocational-Technical Education "
                               "(Career and Technical Education) and as the “eligible agency”")
    assert lines[0].endswith("has the same meaning as “vocational-technical education.”")


def test_a_section_slice_runs_from_its_heading_and_keeps_its_history_note():
    sl = {"section_start": "§ 1029. Vocational-technical school districts; school boards.",
          "section_end_before": "<end of the page>"}
    lines = statute(SUBCHAPTER_10_2, sl).splitlines()
    assert lines[0] == "§ 1029. Vocational-technical school districts; school boards."
    assert lines[1].startswith("(a) Vocational-technical school districts superimposed on other reorganized school districts")
    assert lines[-1].startswith("14 Del. C. 1953, § 1029;")
    assert not any(l.startswith("§ 1028.") for l in lines)


def test_a_section_slice_stops_before_the_next_sections_heading():
    sl = {"section_start": "§ 2602. Establishment and notification of tax rate.", "section_end_before": "§ 2603."}
    lines = statute(CHAPTER, sl).splitlines()
    assert [l[:7] for l in lines if l.startswith("§")] == ["§ 2602."] and lines[-1].startswith("14 Del. C. 1953, § 2602;")


def test_the_end_of_page_marker_takes_the_slice_to_the_last_line():
    sl = {"section_start": "§ 2604. Report of school tax collections", "section_end_before": "<end of the page>"}
    lines = statute(CHAPTER, sl).splitlines()
    assert lines[0].startswith("§ 2604. Report of school tax collections and payment of collected taxes.")
    assert lines[-1].endswith("85 Del. Laws, c. 199, § 1;") and any(l.startswith("§ 2605.") for l in lines)


def test_a_slice_whose_start_is_not_printed_exactly_once_or_whose_end_does_not_follow_is_refused():
    with pytest.raises(ValueError, match="printed 0 times"):
        statute(SUBCHAPTER_1, dict(PARA_14, section_start="(99) Under Chapter 33"))
    with pytest.raises(ValueError, match="printed 5 times"):
        statute(CHAPTER, {"section_start": "(b)", "section_end_before": "<end of the page>"})
    with pytest.raises(ValueError, match="does not follow"):
        statute(SUBCHAPTER_1, dict(PARA_14, section_end_before="(zz) not printed"))


CH_SRC = {"id": "de-14-c26", "jurisdiction": "delaware", "doc_type": "statute", "citation": "14 Del. C. ch. 26",
          "title": "Chapter 26. Vocational School"}
SEC_SRC = {"id": "de-14-1029", "jurisdiction": "delaware", "doc_type": "statute", "citation": "14 Del. C. § 1029",
           "title": "§ 1029. Vocational-technical school districts; school boards.",
           "slice": {"section_start": "§ 1029. Vocational-technical school districts; school boards.",
                     "section_end_before": "<end of the page>"}}
PARA_SRC = {"id": "de-14-104-14", "jurisdiction": "delaware", "doc_type": "statute", "citation": "14 Del. C. § 104(b)(14)",
            "title": "§ 104(b)(14): State Board of Education as the Perkins eligible agency",
            "identity_text": "serve as the State Board for Vocational-Technical Education", "slice": PARA_14}


def test_a_chapter_section_or_paragraph_is_the_cited_one_or_nothing_is_written():
    states.check_identity(CH_SRC, statute(CHAPTER), "html")
    states.check_identity(SEC_SRC, statute(SUBCHAPTER_10_2, SEC_SRC["slice"]), "html")
    states.check_identity(PARA_SRC, statute(SUBCHAPTER_1, PARA_14), "html")
    with pytest.raises(ValueError, match="is not 14 Del. C. ch. 27"):
        states.check_identity(dict(CH_SRC, citation="14 Del. C. ch. 27", title="Chapter 27. School Attendance"),
                              statute(CHAPTER), "html")
    with pytest.raises(ValueError, match="is not 14 Del. C. § 1030"):
        states.check_identity(dict(SEC_SRC, citation="14 Del. C. § 1030"), statute(SUBCHAPTER_10_2, SEC_SRC["slice"]), "html")
    with pytest.raises(ValueError, match="is not 14 Del. C. § 104"):
        states.check_identity(dict(PARA_SRC, identity_text="Braille literacy rights"), statute(SUBCHAPTER_1, PARA_14), "html")


def test_the_notes_say_how_the_page_was_read_and_what_a_slice_is():
    note = states.hook("delaware", "notes")(SEC_SRC, "html", "")
    assert "Delaware Code Online" in note and "one line per" in note and "menus" in note
    extra = states.hook("delaware", "extra_notes")(PARA_SRC, "html", "", None, "")
    assert "(14) Under Chapter 33 of this title" in extra and "(c) (1) The Department, through the Secretary" in extra
    assert states.hook("delaware", "extra_notes")(CH_SRC, "html", "", None, "") == ""


def test_a_statute_carries_no_effective_date():
    assert states.effective_date(statute(CHAPTER), "statute", "delaware") is None


def test_another_pages_text_is_not_accepted_for_a_slice_entry():
    """A sibling page served at a sliced entry's url must be refused, not accepted because a phrase appears in it."""
    with pytest.raises(ValueError, match="not the slice's start"):
        states.check_identity(SEC_SRC, statute(CHAPTER), "html")
    with pytest.raises(ValueError, match="not the slice's start"):
        states.check_identity(dict(PARA_SRC, identity_text="Vocational School"), statute(CHAPTER), "html")
