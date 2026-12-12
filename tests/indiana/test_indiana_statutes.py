"""Seam: src.states (to_text, check_identity) for Indiana Code title files (iga.in.gov/ic/2026/Title_<n>.html).
Fixture: tests/fixtures/indiana/ic-title-20-excerpt.html is cut, with unchanged bytes, from the Title 20 page
(page head; the heading, contents list and first sections of IC 20-37-3 up to the first section of IC 20-37-4; the
headings and text of IC 20-37-4-1, 20-43-8-7.5 (both printed versions) to 20-43-8-8, and 20-27-12.1-1 to -3, with the heading of -3)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "indiana"
PAGE = (FIX / "ic-title-20-excerpt.html").read_bytes()
CH3 = {"section_start": "20-37-3-1", "section_end_before": "20-37-4-1"}


def ic(slice_, page=PAGE):
    return states.to_text(page, "html", "statute", jurisdiction="indiana", slice_=slice_, host="iga.in.gov")


def entry(**kw):
    src = {"id": "in-ic-20-37-3", "jurisdiction": "indiana", "doc_type": "statute", "citation": "IC 20-37-3",
           "title": "IC 20-37-3: Chapter 3. Reporting of Students Enrolled in Work Based Learning Courses",
           "identity_text": "Sec. 1. This chapter applies to a student enrolled in a work based learning course",
           "slice": CH3}
    src.update(kw)
    return src


def test_a_chapter_slice_runs_from_its_first_section_heading_to_the_line_before_the_next_chapter():
    lines = ic(CH3).splitlines()
    assert lines[0] == "IC 20-37-3-1 Application"
    assert lines[1] == ("Sec. 1. This chapter applies to a student enrolled in a work based learning course "
                        "after December 31, 2023.")
    assert lines[2] == "As added by P.L.250-2023, SEC.40."
    assert "IC 20-37-3-4 Completion of work based learning course" in lines
    assert not any("20-37-4" in l or "Virtual" in l for l in lines)       # the next chapter's heading and contents row


def test_each_paragraph_is_one_line_and_each_section_starts_after_a_blank_line():
    text = ic(CH3)
    assert "IC 20-37-3-3 Reporting requirement; work based learning course; employment" in text.splitlines()
    assert ("Sec. 3. An employer employing a student enrolled in a work based learning course in conjunction "
            "with the student's employment shall report the employment of the student to the department of "
            "workforce development in the manner prescribed by the department of workforce development under "
            "IC 22-4.1-4-14.") in text.splitlines()
    assert "\n\nIC 20-37-3-2 " in text


def test_a_section_printed_twice_keeps_both_versions_with_their_notes():
    text = ic({"section_start": "20-43-8-7.5", "section_end_before": "20-43-8-8"})
    assert text.count("IC 20-43-8-7.5 ") == 2
    assert "Note: This version of section amended by P.L.74-2026, SEC.153. See also following version of this section amended by P.L.159-2026, SEC.17." in text
    assert "(a) The commission for higher education shall designate each career and technical education program as:" in text


def test_a_repealed_section_is_kept_as_printed():
    lines = ic({"section_start": "20-27-12.1-1", "section_end_before": "20-27-12.1-3"}).splitlines()
    assert lines[:2] == ["IC 20-27-12.1-1 Repealed", "As added by P.L.155-2020, SEC.11. Repealed by P.L.216-2021, SEC.21."]


def test_a_slice_whose_start_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="20-37-9-9"):
        ic({"section_start": "20-37-9-9", "section_end_before": "20-37-4-1"})


def test_a_slice_whose_end_does_not_follow_is_refused():
    with pytest.raises(ValueError, match="20-99-1-1"):
        ic({"section_start": "20-37-3-1", "section_end_before": "20-99-1-1"})


def test_a_title_page_is_not_returned_whole_so_a_missing_slice_is_refused():
    with pytest.raises(ValueError):
        states.to_text(PAGE, "html", "statute", jurisdiction="indiana", slice_=None, host="iga.in.gov")


def test_a_slice_stops_at_the_next_chapter_heading_even_when_the_named_end_section_is_further_on():
    # The named end is two chapters on; the slice still stops at the first chapter heading after its start.
    text = ic({"section_start": "20-37-3-4", "section_end_before": "20-43-8-8"})
    assert "IC 20-37-3-4 Completion of work based learning course" in text
    assert "Chapter 4. Virtual" not in text
    assert "IC 20-37-4-1" not in text


def check(src, slice_=None):
    src = entry(**src)
    text = ic(slice_ or src["slice"])
    states.check_identity(src, text, "html")


def test_a_chapter_slice_of_the_cited_chapter_passes():
    check({})


def test_bytes_of_another_chapter_are_refused_for_a_chapter_citation():
    with pytest.raises(ValueError, match="not IC 20-37-4"):
        check({"citation": "IC 20-37-4"})


def test_a_slice_that_runs_into_another_chapter_is_refused():
    text = ("IC 20-37-3-1 Application\nSec. 1. This chapter applies to a student enrolled in a work based learning "
            "course\n\nIC 20-37-4-1 Conditions\nSec. 1. x\n")
    with pytest.raises(ValueError, match="20-37-4-1"):
        states.check_identity(entry(), text, "html")


def test_a_section_citation_needs_exactly_that_section_and_a_range_its_first_and_last():
    one = {"citation": "IC 20-27-12.1-2", "slice": {"section_start": "20-27-12.1-2", "section_end_before": "20-27-12.1-3"},
           "identity_text": "Sec. 2. As used in this chapter"}
    check(one)
    with pytest.raises(ValueError, match="not IC 20-27-12.1-3"):
        check({**one, "citation": "IC 20-27-12.1-3"})
    rng = {"citation": "IC 20-27-12.1-1 to IC 20-27-12.1-2", "slice": one["slice"] | {"section_start": "20-27-12.1-1"},
           "identity_text": "Sec. 2. As used in this chapter"}
    check(rng)
    with pytest.raises(ValueError, match="not IC 20-27-12.1-1 to IC 20-27-12.1-3"):
        check({**rng, "citation": "IC 20-27-12.1-1 to IC 20-27-12.1-3"})


def test_the_text_must_print_the_identity_text():
    with pytest.raises(ValueError, match="not the cited instrument"):
        check({"identity_text": "Sec. 9. A phrase this chapter does not print"})


def test_a_slice_of_only_repealed_sections_is_not_in_force():
    only = {"citation": "IC 20-27-12.1-1", "slice": {"section_start": "20-27-12.1-1", "section_end_before": "20-27-12.1-2"},
            "identity_text": "Repealed by P.L.216-2021"}
    with pytest.raises(ValueError, match="repealed"):
        check(only)


def test_an_unrecognised_statute_citation_is_refused_rather_than_trusted_on_a_title():
    with pytest.raises(ValueError, match="citation"):
        check({"citation": "Indiana Code, Title 20"})


def test_the_conversion_notes_say_how_the_title_file_was_cut_and_flag_two_printed_versions():
    from src.ingest import conversion_notes
    text = ic(CH3)
    notes = conversion_notes(entry(), "html", text)
    assert "IC 20-37-3" in notes and "20-37-3-1" in notes and "20-37-4-1" in notes
    assert "two versions" not in notes
    twice = {"section_start": "20-43-8-7.5", "section_end_before": "20-43-8-8"}
    both = conversion_notes(entry(slice=twice), "html", ic(twice))
    assert "two versions" in both


def test_a_paragraph_is_read_as_the_tree_reader_reads_it_so_a_greater_than_sign_in_an_attribute_is_not_text():
    """#116 item 2: the paragraph flattener is `html_reader`, not a tag-stripping regex (which ends a tag at the `>` inside
    an attribute value and keeps the rest of the tag as words)."""
    marked = PAGE.replace(b"As added by P.L.250-2023, SEC.40.", b'<a title="a>b">As added</a> by P.L.250-2023, SEC.40.', 1)
    assert marked != PAGE
    assert ic(CH3, marked) == ic(CH3)
