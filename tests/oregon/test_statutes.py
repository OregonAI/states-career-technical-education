"""Seam: src.states (to_text, check_identity, source_version) for Oregon's ORS chapter pages. Fixture:
tests/fixtures/oregon/ors-327-excerpt.html is real bytes from the Legislature's chapter 327 page (fetched
2026-11-19): the page head, its first paragraphs, the contents entries, and the body from ORS 327.367 to
the entry for 327.376."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "oregon"
PAGE = (FIX / "ors-327-excerpt.html").read_bytes()
SLICE = {"section_start": "327.372", "section_end_before": "327.376"}


def ors(slice_=None):
    return states.to_text(PAGE, "html", "statute", jurisdiction="oregon", slice_=slice_,
                          host="www.oregonlegislature.gov")


def entry(**kw):
    src = {"id": "or-ors-327-372", "jurisdiction": "oregon", "doc_type": "statute", "citation": "ORS 327.372",
           "title": "ORS 327.372: Funding for activities related to science, technology, engineering and "
                    "mathematics education and to career and technical education; report",
           "slice": SLICE}
    src.update(kw)
    return src


def test_a_slice_is_the_provision_from_its_heading_to_the_line_before_the_next_heading():
    lines = ors(SLICE).splitlines()
    assert lines[0].startswith("327.372 Funding for activities related to science, technology, engineering")
    assert lines[1].startswith("(2) The Department of Education shall distribute moneys")
    assert lines[-1].startswith("Note: 327.372 was enacted into law by the Legislative Assembly")
    assert not any(l.startswith("327.376") for l in lines)


def test_the_whole_chapter_page_keeps_the_edition_line_and_its_contents_list():
    text = ors()
    assert text.splitlines()[0] == "Chapter 327 — State Financing of Early Learning and Elementary and Secondary Education"
    assert "2025 EDITION" in text.splitlines()


def test_a_slice_that_names_a_section_the_page_does_not_print_is_refused():
    with pytest.raises(ValueError, match="327.999"):
        ors({"section_start": "327.999", "section_end_before": "327.376"})


def test_a_whole_chapter_prints_its_edition_as_the_source_version_and_a_slice_prints_none():
    assert states.source_version(ors(), "statute", "oregon", "html") == "2025 EDITION"
    assert states.source_version(ors(SLICE), "statute", "oregon", "html") == ""


def test_a_slice_that_is_the_cited_section_passes_identity():
    states.check_identity(entry(), ors(SLICE), "html")


def test_a_slice_cut_from_another_section_is_not_the_cited_instrument():
    text = ors({"section_start": "327.367", "section_end_before": "327.372"})
    with pytest.raises(ValueError, match="not ORS 327.372"):
        states.check_identity(entry(), text, "html")


def test_a_repealed_section_is_not_in_force():
    text = "327.376 [2015 c.763 §3; repealed by 2025 c.386 §3a]\n"
    with pytest.raises(ValueError, match="repealed"):
        states.check_identity(entry(citation="ORS 327.376", slice={"section_start": "327.376",
                               "section_end_before": "327.380"}), text, "html")


def test_a_chapter_page_that_is_another_chapter_is_not_the_cited_chapter():
    with pytest.raises(ValueError, match="not ORS chapter 344"):
        states.check_identity({"id": "x", "jurisdiction": "oregon", "doc_type": "statute",
                               "citation": "ORS chapter 344",
                               "title": "Chapter 344 — Career and Technical Education; Education Related to Employment (2025 Edition)"},
                              ors(), "html")


def test_a_whole_chapter_is_the_cited_chapter_when_its_heading_is_the_seed_title():
    src = {"id": "or-ors-327", "jurisdiction": "oregon", "doc_type": "statute", "citation": "ORS chapter 327",
           "title": "Chapter 327 — State Financing of Early Learning and Elementary and Secondary Education (2025 Edition)"}
    states.check_identity(src, ors(), "html")
    with pytest.raises(ValueError, match="not ORS chapter 327"):
        states.check_identity({**src, "title": "Chapter 327 — Some Other Title (2025 Edition)"}, ors(), "html")


def test_a_statute_cited_another_way_is_left_to_the_shared_title_check():
    src = {"id": "x", "jurisdiction": "oregon", "doc_type": "statute", "citation": "Chapter 12", "title": "Some Act"}
    assert states.hook("oregon", "check_identity")(src, "Some Act\n", "page") is False
