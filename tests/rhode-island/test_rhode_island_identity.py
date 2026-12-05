"""Seam: src.states.check_identity for Rhode Island statutes. An HTTP 200 is not proof (spec, Corpus rules 10): a chapter
or section is the cited one only when the text prints the chapter or section number the citation names."""
from pathlib import Path

import pytest

from seedutil import make_corpus, make_fetcher
from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "rhode-island"
HOST = "webserver.rilegislature.gov"
BASE = "https://webserver.rilegislature.gov/Statutes/TITLE16/16-45.1/"

CHAPTER = {"id": "ri-rigl-16-45-1", "jurisdiction": "rhode-island", "doc_type": "statute", "format": "html",
           "citation": "R.I. Gen. Laws ch. 16-45.1", "title": "Chapter 16-45.1 Career and Technical Education"}
SECTION = {"id": "ri-rigl-16-7-2-6", "jurisdiction": "rhode-island", "doc_type": "statute", "format": "html",
           "citation": "R.I. Gen. Laws § 16-7.2-6", "title": "§ 16-7.2-6. Categorical programs, state funded expenses"}


def chapter_text(tmp_path):
    routes = {BASE + "INDEX.htm": (200, (FIX / "chapter-16-45.1-index.html").read_bytes())}
    for n in (1, 2, 3):
        routes[BASE + f"16-45.1-{n}.htm"] = (200, (FIX / f"section-16-45.1-{n}.html").read_bytes())
    src = {**CHAPTER, "url": BASE + "INDEX.htm"}
    raw, _ = states.hook("rhode-island", "snapshot")(src, make_fetcher(make_corpus(tmp_path, [src]), routes),
                                                       tmp_path / "s.html", True)
    return states.to_text(raw, "html", "statute", jurisdiction="rhode-island", host=HOST)


def section_text():
    return states.to_text((FIX / "section-16-7.2-6.html").read_bytes(), "html", "statute", jurisdiction="rhode-island",
                          host=HOST, slice_={"section_start": "(b) Career", "section_end_before": "(c) Programs"})


def test_the_cited_chapter_and_section_pass(tmp_path):
    states.check_identity(CHAPTER, chapter_text(tmp_path))
    states.check_identity(SECTION, section_text())


def test_a_chapter_that_prints_another_chapters_number_is_refused(tmp_path):
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**CHAPTER, "citation": "R.I. Gen. Laws ch. 16-53"}, chapter_text(tmp_path))


def test_a_chapter_holding_a_section_of_another_chapter_is_refused(tmp_path):
    text = chapter_text(tmp_path) + "§ 16-53-1. Board established.\n"
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(CHAPTER, text)


def test_a_section_page_that_prints_another_section_is_refused():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SECTION, "citation": "R.I. Gen. Laws § 16-7.2-3"}, section_text())


def test_a_page_with_no_chapter_or_section_heading_is_refused():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(CHAPTER, "Just a moment...\n")


def test_a_section_cited_by_subsection_is_checked_against_its_section():
    states.check_identity({**SECTION, "citation": "R.I. Gen. Laws § 16-7.2-6(b)"}, section_text())
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SECTION, "citation": "R.I. Gen. Laws § 16-7.2-3(b)"}, section_text())
