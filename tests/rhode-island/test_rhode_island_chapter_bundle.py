"""Seam: the `snapshot` hook and `to_text` of src/states/rhode-island.py for a whole chapter of the General Laws. The site
serves an index page per chapter (the section links) and one page per section, so a chapter is one document whose
snapshot is its index page and then each section page it links, in the index's order. Fixtures are real bytes fetched
2026-12-04: chapter 16-45.1 (Career and Technical Education), its index and its three sections."""
from pathlib import Path

import pytest

from seedutil import make_corpus, make_fetcher
from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "rhode-island"
BASE = "https://webserver.rilegislature.gov/Statutes/TITLE16/16-45.1/"
INDEX = BASE + "INDEX.htm"
SECTIONS = [BASE + f"16-45.1-{n}.htm" for n in (1, 2, 3)]
SRC = {"id": "ri-rigl-16-45-1", "url": INDEX, "format": "html", "jurisdiction": "rhode-island", "doc_type": "statute",
       "citation": "R.I. Gen. Laws ch. 16-45.1", "title": "Chapter 16-45.1 Career and Technical Education",
       "tags": ["governance", "level-secondary"], "why_relevant": "x"}


def routes():
    r = {INDEX: (200, (FIX / "chapter-16-45.1-index.html").read_bytes())}
    for n, url in enumerate(SECTIONS, 1):
        r[url] = (200, (FIX / f"section-16-45.1-{n}.html").read_bytes())
    return r


def snapshot(tmp_path, refetch=False, rts=None, calls=None):
    cfg = make_corpus(tmp_path, [SRC])
    hook = states.hook("rhode-island", "snapshot")
    assert hook is not None, "the Rhode Island module has no snapshot hook"
    return hook(SRC, make_fetcher(cfg, rts if rts is not None else routes(), calls),
                tmp_path / "snap" / "ri-rigl-16-45-1.html", refetch)


def test_a_chapter_is_fetched_index_first_then_each_linked_section_in_the_indexs_order(tmp_path):
    calls = []
    raw, fresh = snapshot(tmp_path, calls=calls)
    assert fresh is True and calls == [INDEX] + SECTIONS
    assert (tmp_path / "snap" / "ri-rigl-16-45-1.html").read_bytes() == raw


def test_the_snapshot_holds_the_bytes_of_every_page_as_served(tmp_path):
    raw, _ = snapshot(tmp_path)
    for name in ("chapter-16-45.1-index.html", "section-16-45.1-1.html", "section-16-45.1-2.html", "section-16-45.1-3.html"):
        assert (FIX / name).read_bytes() in raw


def test_a_snapshot_on_disk_is_not_fetched_again_unless_asked(tmp_path):
    snapshot(tmp_path)
    calls = []
    raw, fresh = snapshot(tmp_path, calls=calls)
    assert calls == [] and fresh is False and raw
    snapshot(tmp_path, refetch=True, calls=calls)
    assert len(calls) == 4


def test_a_section_the_site_does_not_serve_is_an_error_and_leaves_no_snapshot(tmp_path):
    rts = routes()
    rts[SECTIONS[1]] = (404, b"")
    with pytest.raises(Exception, match="404"):
        snapshot(tmp_path, rts=rts)
    assert not (tmp_path / "snap" / "ri-rigl-16-45-1.html").exists()


def test_a_single_section_page_is_fetched_the_ordinary_way(tmp_path):
    src = {**SRC, "url": SECTIONS[0]}
    hook = states.hook("rhode-island", "snapshot")
    assert hook(src, make_fetcher(make_corpus(tmp_path, [src]), routes()), tmp_path / "x.html", False) is None


def test_the_chapter_text_is_the_chapter_heading_then_each_section_in_order(tmp_path):
    raw, _ = snapshot(tmp_path)
    text = states.to_text(raw, "html", "statute", jurisdiction="rhode-island", host="webserver.rilegislature.gov")
    lines = text.splitlines()
    assert lines[:2] == ["Chapter 45.1", "Career and Technical Education [See Title 16 Chapter 97 — The Rhode Island Board of Education Act]"]
    heads = [l for l in lines if l.startswith("§ 16-45.1-")]
    assert heads == ["§ 16-45.1-1. Findings.", "§ 16-45.1-2. Career and technical education system.",
                     "§ 16-45.1-3. Report to the general assembly."]
    assert "(a) The board of education shall establish and maintain a system of career and technical education that "\
           "maintains ongoing connections with higher education and meets the needs of local business and industry, and "\
           "promotes workforce development." in lines
    assert "Title 16" not in lines and "Education" not in lines and "Index of Sections" not in text
    assert not any(l.startswith("R.I. Gen. Laws §") for l in lines)


def test_a_bundle_with_no_section_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="no section"):
        states.to_text(b"<!-- ri-record: " + INDEX.encode() + b" -->\n<html></html>\n", "html", "statute",
                       jurisdiction="rhode-island", host="webserver.rilegislature.gov")
