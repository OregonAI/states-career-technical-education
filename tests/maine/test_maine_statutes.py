"""Seam: src.states (to_text, check_identity) for the Maine Legislature's Revised Statutes section pages
(www.mainelegislature.org, `title20-Asec<n>.html`) and chapter PDFs.

The fixtures in tests/fixtures/maine/ are the bytes the corpus Fetcher returned on 2026-12-04, unchanged."""
from pathlib import Path

import pytest

from src import states
from src.states import maine

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "maine"
HOST = "www.mainelegislature.org"


def page(name):
    return (FIX / name).read_bytes()


def cut(name, slice_=None, doc_type="statute"):
    return states.to_text(page(name), "html", doc_type, jurisdiction="maine", slice_=slice_, host=HOST)


def test_a_whole_section_is_its_heading_its_text_and_its_section_history():
    lines = cut("ms-4725.html").splitlines()
    assert lines[0] == "§4725. Career and technical instruction"
    assert lines[1].startswith("Each school administrative unit operating a secondary school shall provide career and technical")
    assert "SECTION HISTORY" in lines
    assert lines[-1].startswith("PL 1983, c. 859")


def test_the_menus_and_footer_of_the_page_are_not_text():
    text = cut("ms-4725.html")
    assert "Statute Search" not in text and "Revisor's Office" not in text


S2A = {"section_start": "2-A. Regional school calendars; plan; rules.", "section_end_before": "3. Noncompliance."}


def test_a_slice_is_the_heading_then_the_lines_from_the_start_to_the_line_before_the_end():
    lines = cut("ms-4801.html", S2A).splitlines()
    assert lines[0] == "§4801. School days"
    assert lines[1].startswith("2-A. Regional school calendars; plan; rules. To be eligible for state subsidy")
    assert any(l.startswith("F. All career and technical education students must be given access") for l in lines)
    assert not any(l.startswith("3. Noncompliance") for l in lines)
    assert not any(l.startswith("1. Number.") for l in lines)
    assert "SECTION HISTORY" not in lines


def test_a_slice_whose_start_is_not_printed_is_an_error_not_a_guess():
    with pytest.raises(ValueError, match="2-B"):
        cut("ms-4801.html", {"section_start": "2-B. Nothing", "section_end_before": "3. Noncompliance."})


def test_a_slice_whose_end_is_not_printed_after_the_start_is_an_error():
    with pytest.raises(ValueError, match="no later line"):
        cut("ms-4801.html", {"section_start": "2-A. Regional", "section_end_before": "1. Number."})


def test_a_page_that_is_not_a_statute_section_is_refused():
    with pytest.raises(ValueError, match="not a statute section"):
        states.to_text(b"<html><body><p>Page not found</p></body></html>", "html", "statute",
                       jurisdiction="maine", slice_=None, host=HOST)


def src(**kw):
    base = {"id": "me-x", "jurisdiction": "maine", "doc_type": "statute", "title": "t", "citation": "c",
            "identity_text": "§4725. Career and technical instruction"}
    return {**base, **kw}


def test_a_section_is_the_cited_one_when_its_heading_is_the_identity_text():
    text = cut("ms-4725.html")
    assert states.check_identity(src(), text, "html") is None          # accepted: it does not raise
    assert maine.check_identity(src(), text, "page") is True           # and Maine's own hook claimed it, not the default
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src(identity_text="§4726. Something else"), text, "html")


def test_a_section_number_that_only_begins_the_same_digits_is_not_the_section():
    text = cut("ms-4725.html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src(identity_text="§472. Career"), text, "html")


def test_a_chapter_pdf_is_the_cited_chapter_when_it_prints_the_chapter_title():
    text = states.to_text(page("ms-ch229.pdf"), "pdf", "statute", jurisdiction="maine", host=HOST)
    ident = "MRS Title 20-A, Chapter 229. DUAL ENROLLMENT CAREER AND TECHNICAL EDUCATION PROGRAMS"
    states.check_identity(src(identity_text=ident), text, "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src(identity_text=ident.replace("229", "230")), text, "pdf")


def test_a_statute_is_the_cited_one_only_when_its_identity_text_opens_it():
    text = cut("ms-4725.html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src(identity_text="Each school administrative unit operating a secondary school"), text, "html")


def test_the_curator_notes_say_how_a_section_page_was_read_and_what_a_slice_left_out():
    from src import ingest
    whole = ingest.conversion_notes({"id": "me-a", "jurisdiction": "maine", "doc_type": "statute", "format": "html"},
                                    "html", cut("ms-4725.html"))
    assert "MRSSection" in whole and "section history" in whole
    sliced = ingest.conversion_notes({"id": "me-a", "jurisdiction": "maine", "doc_type": "statute", "format": "html",
                                      "slice": S2A}, "html", cut("ms-4801.html", S2A))
    assert "'2-A. Regional school calendars; plan; rules.'" in sliced and "'3. Noncompliance.'" in sliced


def test_one_paragraph_of_a_subsection_is_a_slice_of_its_own_and_so_is_a_later_subsection():
    para = cut("ms-405.html", {"section_start": "I. Develop and adopt a plan for the establishment of career and technical education",
                               "section_end_before": "J. Adopt or amend rules on standards for school construction"})
    lines = para.splitlines()
    assert lines[0] == "§405. Powers and duties" and len(lines) == 2
    assert lines[1].startswith("I. Develop and adopt a plan for the establishment of career and technical education centers")
    sub7 = cut("ms-405.html", {"section_start": "7. Federal career and technical education aid.",
                               "section_end_before": "8. Maine Merchant Marine Day."}).splitlines()
    assert sub7[1].startswith("7. Federal career and technical education aid.") and "Merchant Marine" not in sub7[-1]
    assert "B. Approve the formation of school administrative districts" not in para
