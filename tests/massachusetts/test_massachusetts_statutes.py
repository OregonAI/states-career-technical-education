"""Seam: src.states (to_text, check_identity) for the General Laws as the Legislature's site serves them: one section
page, and a chapter bundled from its index page and its section pages by the `snapshot` hook. Fixtures are the unchanged
bytes the corpus Fetcher returned on 2026-12-04 (the chapter 74 index page has its list of sections cut to sections 7
to 9-12, the rest of the page as served)."""
from pathlib import Path

import httpx
import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "massachusetts" / "mgl"
SECTION_1F = (FIX / "c69-section-1f.html").read_bytes()


def statute(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="massachusetts", host="malegislature.gov")


def test_a_section_page_is_its_heading_then_one_line_per_paragraph():
    lines = statute(SECTION_1F).splitlines()
    assert lines[0] == "Section 1F: Vocational-technical education and school-to-work transition programs; standards; grants"
    assert lines[1].startswith("Section 1F. The board shall set standards for vocational-technical education and programs "
                               "for school-to-work transition.")
    assert lines[2].startswith("The board shall assess progress in the areas of integration of academic and vocational education")


def test_the_pages_menus_and_buttons_are_not_part_of_the_section():
    text = statute(SECTION_1F)
    for chrome in ("Print Page", "Skip to Content", "Search the Legislature", "Previous Next"):
        assert chrome not in text


# ---- a chapter: the index page, then each section page the index lists -----------------------------------------------

from seedutil import make_corpus, make_fetcher

CHAPTER_URL = "https://malegislature.gov/Laws/GeneralLaws/PartI/TitleXII/Chapter74"
CHAPTER = (FIX / "c74-chapter-cut.html").read_bytes()
LIVE = ("7", "7A", "7B", "7C", "8A")                      # the sections of the cut index that are not repealed
SRC = {"id": "ma-mgl-c74", "url": CHAPTER_URL, "format": "html", "jurisdiction": "massachusetts", "doc_type": "statute",
       "citation": "M.G.L. c. 74", "title": "Chapter 74: Vocational Education", "identity_text": "Chapter 74: VOCATIONAL EDUCATION",
       "tags": ["level-secondary"], "why_relevant": "x"}


def routes():
    r = {CHAPTER_URL: (200, CHAPTER)}
    for s in LIVE:
        r[f"{CHAPTER_URL}/Section{s}"] = (200, (FIX / f"c74-section-{s}.html").read_bytes())
    return r


def snapshot(tmp_path, refetch=False, routes_=None, calls=None):
    cfg = make_corpus(tmp_path, [SRC])
    fetcher = make_fetcher(cfg, routes_ if routes_ is not None else routes(), calls)
    hook = states.hook("massachusetts", "snapshot")
    assert hook is not None, "the Massachusetts module has no snapshot hook"
    return hook(SRC, fetcher, tmp_path / "snap" / "ma-mgl-c74.html", refetch)


def test_a_chapter_is_fetched_index_first_then_each_section_it_lists_that_is_not_repealed_in_the_listed_order(tmp_path):
    calls = []
    raw, fresh = snapshot(tmp_path, calls=calls)
    assert fresh is True
    assert calls == [CHAPTER_URL] + [f"{CHAPTER_URL}/Section{s}" for s in LIVE]
    assert (tmp_path / "snap" / "ma-mgl-c74.html").read_bytes() == raw


def test_the_snapshot_holds_the_bytes_of_every_page_as_served(tmp_path):
    raw, _ = snapshot(tmp_path)
    assert CHAPTER in raw
    for s in LIVE:
        assert (FIX / f"c74-section-{s}.html").read_bytes() in raw


def test_a_snapshot_on_disk_is_not_fetched_again_unless_asked(tmp_path):
    snapshot(tmp_path)
    calls = []
    raw, fresh = snapshot(tmp_path, calls=calls)
    assert calls == [] and fresh is False and raw
    snapshot(tmp_path, refetch=True, calls=calls)
    assert len(calls) == 1 + len(LIVE)


def test_a_section_the_site_does_not_serve_is_an_error_and_no_shorter_chapter_is_kept(tmp_path):
    r = routes()
    del r[f"{CHAPTER_URL}/Section7C"]
    with pytest.raises(httpx.HTTPStatusError):
        snapshot(tmp_path, routes_=r)
    assert not (tmp_path / "snap" / "ma-mgl-c74.html").exists()


def test_a_url_that_is_not_a_chapter_is_not_bundled(tmp_path):
    cfg = make_corpus(tmp_path, [SRC])
    fetcher = make_fetcher(cfg, {})
    one = dict(SRC, url=CHAPTER_URL + "/Section1F")
    assert states.hook("massachusetts", "snapshot")(one, fetcher, tmp_path / "x.html", False) is None


def chapter_text(tmp_path):
    raw, _ = snapshot(tmp_path)
    return states.to_text(raw, "html", "statute", jurisdiction="massachusetts", host="malegislature.gov")


def test_a_chapter_is_its_heading_then_each_section_in_the_index_order_with_a_repealed_one_as_its_heading_alone(tmp_path):
    lines = chapter_text(tmp_path).splitlines()
    assert lines[0] == "Chapter 74: VOCATIONAL EDUCATION"
    heads = [l for l in lines if l.startswith("Section ") and ": " in l.split(".")[0]]
    assert heads == ["Section 7: Admission of non-resident pupils",
                     "Section 7A: Pupils placed in schools by department of children and families; tuition",
                     "Section 7B: Apprenticeship program",
                     "Section 7C: Persons admitted to school in town other than resident town; payment of tuition",
                     "Section 8: Repealed, 1993, 71, Sec. 58",
                     "Section 8A: Transportation of students",
                     "Section 9 to 12: Repealed, 1978, 367, Sec. 70L"]
    at = lines.index("Section 8: Repealed, 1993, 71, Sec. 58")
    assert lines[at + 1].startswith("Section 8A: ")


def test_a_chapter_is_the_cited_chapter_when_it_opens_on_that_chapters_heading(tmp_path):
    states.check_identity(SRC, chapter_text(tmp_path), "html")


def test_the_text_of_another_chapter_is_not_the_cited_chapter(tmp_path):
    with pytest.raises(ValueError, match="M.G.L. c. 74"):
        states.check_identity(SRC, "Chapter 74A: INDEPENDENT AGRICULTURAL AND TECHNICAL SCHOOLS\nSection 1: x\n", "html")


S1F = {"id": "ma-mgl-c69-s1f", "jurisdiction": "massachusetts", "doc_type": "statute", "citation": "M.G.L. c. 69, § 1F",
       "title": "Section 1F: Vocational-technical education and school-to-work transition programs; standards; grants",
       "format": "html"}


def test_a_section_is_the_cited_section_when_the_page_opens_on_its_heading():
    states.check_identity(S1F, statute(SECTION_1F), "html")


def test_the_page_of_one_section_is_not_the_cited_other_section_even_when_the_title_is_printed_in_it():
    with pytest.raises(ValueError, match="not M.G.L. c. 69, § 1G"):
        states.check_identity(dict(S1F, citation="M.G.L. c. 69, § 1G"), statute(SECTION_1F), "html")


def test_a_bundle_without_the_page_of_a_section_its_index_lists_is_refused():
    cut = CHAPTER_URL.encode()
    raw = b"<!-- ma-record: " + cut + b" -->\n" + CHAPTER + b"\n"
    with pytest.raises(ValueError, match="Section7"):
        states.to_text(raw, "html", "statute", jurisdiction="massachusetts", host="malegislature.gov")
