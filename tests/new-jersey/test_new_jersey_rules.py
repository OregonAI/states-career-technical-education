"""Seam: src.states (to_text, check_identity) for the sections of N.J.A.C. 6A:9B (State Board of Examiners and
Certification) and N.J.A.C. 6A:8 (Standards and Assessment) that are career and technical education rules, cut from the
Department's chapter PDFs.

The fixture tests/fixtures/new-jersey/chapter-9b-pages.pdf is thirty-one pages of the PDF fetched 2026-12-04 through the
corpus Fetcher (its pages 1 to 5, 43 to 46, 73 to 80, 93 to 98 and 168 to 174: the table of contents and the pages that
hold N.J.A.C. 6A:9B-7.4, 9.4, 11.3, 14.19 and 14.20 with their neighbours), written out by Ghostscript because the whole
file is 700 KB. `pdftotext -layout` of the thirty-one pages is identical, character for character, to those pages of the
original. tests/fixtures/new-jersey/chapter-8-pages.pdf is eight pages of the 40-page 6A:8 PDF (its pages 1, 13, 14, 15,
37, 38, 39 and 40: the table of contents and the pages that hold 6A:8-2.2 and 6A:8-6.1), written out and checked the same
way. chapter-19.pdf is a different chapter, unchanged bytes."""
import importlib
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "new-jersey"
CHAPTER = (FIX / "chapter-9b-pages.pdf").read_bytes()
CHAPTER_8 = (FIX / "chapter-8-pages.pdf").read_bytes()
OTHER = (FIX / "chapter-19.pdf").read_bytes()

SUB_7_4 = {"section_start": "6A:9B-7.4 Career and technical education substitute credential\n"
                            "(a) The career and technical education substitute credential shall be required for a holder to",
           "section_end_before": "6A:9B-7.5 Substitute credential for positions not requiring instructional certificates"}
CEC = {"section_start": "6A:9B-14.20 Cooperative education coordinator\n"
                        "(a) The cooperative education coordinator endorsement authorizes the holder to serve as a coordinator",
       "section_end_before": "6A:9B-14.21 Requirements for interstate reciprocity"}
ENDORSEMENTS = {"section_start": "6A:9B-9.4 21st century life and careers, and career and technical education endorsements\n"
                                 "and authorizations\n"
                                 "(a) The teaching endorsements below authorize the holder to teach kindergarten through",
                "section_end_before": "Subchapter 10. Additional Requirements or Exceptions to Requirements\n"
                                      "for Instructional Endorsements for Certification"}


def cut(slice_, raw=CHAPTER):
    return states.to_text(raw, "pdf", "rule", jurisdiction="new-jersey", slice_=slice_, host="www.nj.gov")


def lines_of(text):
    return [" ".join(l.split()) for l in text.splitlines() if l.strip()]


def test_a_section_runs_from_its_heading_to_the_line_before_the_next_sections_heading():
    lines = lines_of(cut(SUB_7_4))
    assert lines[0] == "6A:9B-7.4 Career and technical education substitute credential"
    assert lines[1].startswith("(a) The career and technical education substitute credential shall be required")
    assert any(l.startswith("(b) The holder of a career and technical education substitute credential") for l in lines)
    assert not any(l.startswith("6A:9B-7.5") for l in lines)
    assert not any(l.startswith("6A:9B-7.3") for l in lines)


def test_a_heading_that_wraps_onto_a_second_line_is_one_section_and_it_stops_before_the_next_subchapter():
    lines = lines_of(cut(ENDORSEMENTS))
    assert lines[0] == "6A:9B-9.4 21st century life and careers, and career and technical education endorsements"
    assert lines[1] == "and authorizations"
    assert any(l.startswith("(d) School districts seeking to establish a new career and technical education program") for l in lines)
    assert not any(l.startswith("Subchapter 10.") for l in lines)
    assert not any(l.startswith("6A:9B-10.1") for l in lines)


def test_a_section_that_runs_over_pages_keeps_the_page_numbers_the_pdf_prints_and_stops_at_the_next_heading():
    lines = lines_of(cut(CEC))
    assert lines[0] == "6A:9B-14.20 Cooperative education coordinator"
    assert "167" in lines                                    # the page number printed between two pages of the section
    assert not any(l.startswith("6A:9B-14.21") for l in lines)


def test_a_chapter_that_does_not_print_the_sections_start_lines_is_refused_not_cut_somewhere_else():
    with pytest.raises(ValueError, match="is not printed"):
        cut(SUB_7_4, OTHER)


def src(cite, title, slice_):
    return {"id": "nj-njac-6a-9b-x", "jurisdiction": "new-jersey", "doc_type": "rule", "title": title,
            "citation": cite, "slice": slice_, "format": "pdf"}


def test_a_section_whose_heading_is_the_cited_rule_and_title_is_the_cited_instrument():
    states.check_identity(src("N.J.A.C. 6A:9B-7.4", "Career and technical education substitute credential", SUB_7_4),
                          cut(SUB_7_4))
    states.check_identity(src("N.J.A.C. 6A:9B-9.4", "21st century life and careers, and career and technical education "
                                                    "endorsements and authorizations", ENDORSEMENTS), cut(ENDORSEMENTS))


def test_a_section_that_is_not_the_cited_rule_is_refused():
    with pytest.raises(ValueError, match="is not the cited instrument"):
        states.check_identity(src("N.J.A.C. 6A:9B-14.20", "Cooperative education coordinator", CEC), cut(SUB_7_4))
    with pytest.raises(ValueError, match="is not the cited instrument"):    # the right rule number, another title
        states.check_identity(src("N.J.A.C. 6A:9B-7.4", "Substitute credential for exchange teachers", SUB_7_4),
                              cut(SUB_7_4))


def test_the_right_title_under_the_wrong_rule_number_is_refused():
    with pytest.raises(ValueError, match="is not the cited instrument"):
        states.check_identity(src("N.J.A.C. 6A:9B-7.5", "Career and technical education substitute credential", SUB_7_4),
                              cut(SUB_7_4))


SOLE_AGENCY = {"section_start": "6A:8-2.2 Authority for the State Plan for Career and Technical Education\n"
                                "(a) The State Board shall serve, pursuant to P.L. 109-270 and N.J.S.A. 18A:35-4.2 and 18A:59-5,",
               "section_end_before": "Subchapter 3. Implementation of The New Jersey Student Learning Standards"}
CAREER_COUNSELING = {"section_start": "6A:8-6.1 Career education and academic counseling\n"
                                      "(a) In fulfillment of the NJSLS, district boards of education shall develop and implement a",
                     "section_end_before": "6A:8-6.2 Enrollment in college courses"}


def test_the_section_that_names_the_state_board_as_the_sole_agency_for_the_perkins_plan_is_cut_whole():
    lines = lines_of(cut(SOLE_AGENCY, CHAPTER_8))
    assert lines[0] == "6A:8-2.2 Authority for the State Plan for Career and Technical Education"
    assert any("as the sole agency responsible for the administration of the State Plan for Career and Technical" in l
               for l in lines)
    assert any(l.startswith("(b) The State Board will be guided by the NJSLS and the Strengthening Career and Technical") for l in lines)
    assert not any(l.startswith("Subchapter 3.") for l in lines)
    states.check_identity(src("N.J.A.C. 6A:8-2.2", "Authority for the State Plan for Career and Technical Education",
                              SOLE_AGENCY), cut(SOLE_AGENCY, CHAPTER_8))


def test_a_section_whose_heading_ends_a_page_and_whose_text_opens_the_next_is_cut_from_its_heading():
    lines = lines_of(cut(CAREER_COUNSELING, CHAPTER_8))
    assert lines[0] == "6A:8-6.1 Career education and academic counseling"
    assert any(l.startswith("ii. Are in approved programs compliant with Federal and State law.") for l in lines)
    assert not any(l.startswith("6A:8-6.2") for l in lines)
    states.check_identity(src("N.J.A.C. 6A:8-6.1", "Career education and academic counseling", CAREER_COUNSELING),
                          cut(CAREER_COUNSELING, CHAPTER_8))


GRADUATION = {"section_start": "6A:8-5.1 Graduation requirements\n"
                               "(a) For a State-endorsed diploma, district boards of education shall develop, adopt, and implement",
              "section_end_before": "6A:8-5.2 High school diplomas"}
CHAPTER_8_SNAPSHOT = Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots" / "nj-njac-6a-8-5-1.pdf"


def test_the_graduation_requirements_section_is_cut_whole_with_its_career_and_technical_education_provisions():
    lines = lines_of(cut(GRADUATION, CHAPTER_8_SNAPSHOT.read_bytes()))
    assert lines[0] == "6A:8-5.1 Graduation requirements"
    assert "x. At least five credits in career readiness, or career and technical education;" in lines
    assert any("(I) For approved career and technical education" in l for l in lines)
    assert not any(l.startswith("6A:8-5.2") for l in lines)
    states.check_identity(src("N.J.A.C. 6A:8-5.1", "Graduation requirements", GRADUATION),
                          cut(GRADUATION, CHAPTER_8_SNAPSHOT.read_bytes()))
