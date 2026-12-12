"""Seam: src.states (to_text, check_identity, source_version) for Oregon's ORS chapter pages. Fixture:
tests/fixtures/oregon/ors-327-excerpt.html is cut, with unchanged bytes, from the committed snapshot
_meta/snapshots/or-ors-327-372.html (the Legislature's chapter 327 page, fetched 2026-11-19): lines 1-1181 (page head,
first paragraphs, contents list up to the entry for 327.372), lines 9928-10288 (the body from the heading of 327.367 to
the end of the 327.376 entry), and the closing tags."""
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


def test_the_whole_chapter_page_keeps_the_edition_line_and_prints_the_contents_list_before_the_body():
    text = ors()
    lines = text.splitlines()
    assert lines[0] == "Chapter 327 — State Financing of Early Learning and Elementary and Secondary Education"
    assert "2025 EDITION" in lines
    heads = [i for i, l in enumerate(lines) if l.startswith("327.372 ")]
    assert len(heads) == 2                      # the contents entry, then the heading of the body
    assert lines[heads[1]].startswith(lines[heads[0]] + ".")   # the body repeats the contents title, then "."


def test_the_fixture_is_unchanged_snapshot_bytes():
    snap = (Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots" / "or-ors-327-372.html").read_bytes()
    snap_lines = snap.splitlines(keepends=True)
    fix_lines = PAGE.splitlines(keepends=True)
    head = fix_lines[:1181]
    assert head == snap_lines[:1181]
    body_start = fix_lines.index(snap_lines[9927], 1181)
    body = fix_lines[body_start:body_start + 361]
    assert body == snap_lines[9927:10288]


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


def test_identity_refuses_text_that_prints_a_later_operative_date():
    later = ors(SLICE) + ("Note: The amendments to 327.372 by section 5, chapter 1, Oregon Laws 2027, become "
                          "operative July 1, 2999.\n")
    with pytest.raises(ValueError, match="2999-07-01"):
        states.check_identity(entry(), later, "html")
    past = later.replace("2999", "2001")
    states.check_identity(entry(), past, "html")


def test_identity_for_a_range_requires_the_last_cited_section_to_be_the_last_body_heading():
    text = ors({"section_start": "327.367", "section_end_before": "327.376"})
    src = entry(citation="ORS 327.367 to 327.372", slice={"section_start": "327.367", "section_end_before": "327.376"})
    states.check_identity(src, text, "html")
    # the slice runs past the cited range: the same text is not "ORS 327.367 to 327.367"
    with pytest.raises(ValueError, match="not ORS 327.367 to 327.367"):
        states.check_identity({**src, "citation": "ORS 327.367 to 327.367"}, text, "html")
    with pytest.raises(ValueError, match="not ORS 327.367"):
        states.check_identity({**src, "citation": "ORS 327.367"}, text, "html")


CHAPTER_SRC = {"id": "or-ors-327", "jurisdiction": "oregon", "doc_type": "statute", "citation": "ORS chapter 327",
               "title": "Chapter 327 — State Financing of Early Learning and Elementary and Secondary Education (2025 Edition)"}


def test_a_chapter_page_of_another_edition_is_not_the_edition_in_the_seed_title():
    states.check_identity(CHAPTER_SRC, ors(), "html")
    newer = ors().replace("2025 EDITION", "2027 EDITION")
    with pytest.raises(ValueError, match="edition"):
        states.check_identity(CHAPTER_SRC, newer, "html")
    with pytest.raises(ValueError, match="edition"):
        states.check_identity({**CHAPTER_SRC, "title": CHAPTER_SRC["title"].replace("(2025 Edition)", "")}, ors(), "html")


def test_a_paragraph_is_read_by_the_tree_reader_so_a_greater_than_sign_in_an_attribute_is_not_text():
    """#116 item 2: the ORS paragraph flattener is `html_reader`, not a tag-stripping regex (which ends a tag at the `>`
    inside an attribute value and keeps the rest of the tag as words)."""
    marked = PAGE.replace(b"shall distribute moneys", b'shall <a title="a>b">distribute</a> moneys', 1)
    assert marked != PAGE
    got = states.to_text(marked, "html", "statute", jurisdiction="oregon", slice_=SLICE, host="www.oregonlegislature.gov")
    assert got == ors(SLICE)
