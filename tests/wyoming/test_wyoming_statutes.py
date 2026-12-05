"""Seam: src.states (to_text, check_identity) for the sections of Title 21 of the Wyoming Statutes that the seed list cuts
from the Legislature's title PDF. Fixture: tests/fixtures/wyoming/title21-pages.pdf (see test_wyoming_pdf_slices.py).
A section, a chapter and a run of paragraphs of one section each have their own cut and their own identity rule; each
rule is proved by an input that breaks it (src/CLAUDE.md: a check must be able to fail)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "wyoming"
TITLE21 = (FIX / "title21-pages.pdf").read_bytes()

SEC_307 = {"section_start": "21-2-307. State board of career and technical education;\nduties.",
           "section_end_before": "ARTICLE 4 - PRIVATE SCHOOL LICENSING"}
CHAPTER_12 = {"section_start": "CHAPTER 12 - CAREER AND TECHNICAL EDUCATION",
              "section_end_before": "CHAPTER 13 - SCHOOL FINANCE"}
PARAS_202 = {"section_start": "(xxvi) Establish criteria and guidelines for the",
             "section_end_before": "(xxx) Effective school year 2017-2018 and each school"}
PARA_309_1 = {"section_start": "(iv) For any school with greater than fifty (50) ADM,\nadditional career and technical education teachers. FTE equal to",
              "section_end_before": "(v) Minimum teachers. Resourced at the highest"}


def cut(slice_):
    return states.to_text(TITLE21, "pdf", "statute", jurisdiction="wyoming", slice_=slice_, host="wyoleg.gov")


def lines(text):
    return [" ".join(l.split()) for l in text.splitlines() if l.strip()]


def src(cite, slice_, **kw):
    return {"id": "wy-x", "jurisdiction": "wyoming", "doc_type": "statute", "citation": cite, "title": "T",
            "identity_text": "board", "format": "pdf", "slice": slice_, **kw}


def test_a_section_runs_from_its_heading_to_the_next_article():
    ls = lines(cut(SEC_307))
    assert ls[0] == "21-2-307. State board of career and technical education;"
    assert ls[1] == "duties."
    assert ls[-1].endswith("21-2-304(a)(iii).")
    assert not any("PRIVATE SCHOOL" in l for l in ls)


def test_a_chapter_holds_every_section_from_its_first_to_its_last():
    ls = lines(cut(CHAPTER_12))
    assert ls[0] == "CHAPTER 12 - CAREER AND TECHNICAL EDUCATION"
    heads = [l.split()[0] for l in ls if l.startswith("21-12-")]
    assert heads == ["21-12-101.", "21-12-102.", "21-12-103.", "21-12-104.", "21-12-105."]
    assert ls[-1] == "education and industry agreement requirements."


def test_a_run_of_paragraphs_is_cut_from_the_first_label_to_the_one_before_the_next():
    ls = lines(cut(PARAS_202))
    assert ls[0] == "(xxvi) Establish criteria and guidelines for the"
    assert [l.split()[0] for l in ls if l.startswith("(xx")] == ["(xxvi)", "(xxvii)", "(xxviii)", "(xxix)"]
    assert ls[-1] == "expenditures;"


def test_a_one_paragraph_cut_ends_before_the_next_paragraph():
    ls = lines(cut(PARA_309_1))
    assert ls[0].startswith("(iv) For any school with greater than fifty (50) ADM")
    assert ls[-1] == "309(m)(v)(D)(I), divided by twenty-five (25);"


def test_a_section_cited_by_number_must_open_on_that_number():
    states.check_identity(src("W.S. 21-2-307", SEC_307), cut(SEC_307), "pdf")
    with pytest.raises(ValueError, match="not W.S. 21-2-306"):
        states.check_identity(src("W.S. 21-2-306", SEC_307), cut(SEC_307), "pdf")


def test_a_chapter_cited_by_its_section_range_must_print_that_range_only():
    cite = "W.S. 21-12-101 through 21-12-105"
    states.check_identity(src(cite, CHAPTER_12), cut(CHAPTER_12), "pdf")
    with pytest.raises(ValueError, match="not W.S. 21-12-101 through 21-12-106"):
        states.check_identity(src("W.S. 21-12-101 through 21-12-106", CHAPTER_12), cut(CHAPTER_12), "pdf")
    wider = cut(CHAPTER_12) + "21-13-101. Definitions.\n"
    with pytest.raises(ValueError, match="not W.S. 21-12-101 through 21-12-105"):
        states.check_identity(src(cite, CHAPTER_12), wider, "pdf")


def test_a_run_of_paragraphs_must_open_and_close_on_the_cited_labels():
    cite = "W.S. 21-2-202(a)(xxvi) through (xxix)"
    states.check_identity(src(cite, PARAS_202, identity_text="Establish criteria and guidelines"), cut(PARAS_202), "pdf")
    with pytest.raises(ValueError, match="not W.S. 21-2-202"):
        states.check_identity(src("W.S. 21-2-202(a)(xxvii) through (xxix)", PARAS_202,
                                  identity_text="Establish criteria and guidelines"), cut(PARAS_202), "pdf")
    with pytest.raises(ValueError, match="not W.S. 21-2-202"):
        states.check_identity(src("W.S. 21-2-202(a)(xxvi) through (xxviii)", PARAS_202,
                                  identity_text="Establish criteria and guidelines"), cut(PARAS_202), "pdf")


def test_a_citation_the_state_does_not_parse_falls_to_the_shared_title_check():
    s = src("Wyoming Statutes, Title 21", SEC_307, identity_text="a phrase printed nowhere")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(s, cut(SEC_307), "pdf")
