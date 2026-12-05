"""Seam: src.states (to_text, check_identity, source_version) for the Nevada Legislature's chapter pages of the Nevada
Revised Statutes (www.leg.state.nv.us/NRS/NRS-<chapter>.html), cut to a section range.

tests/fixtures/nevada/nrs-388-excerpt.html is cut from the unchanged bytes of NRS-388.html fetched 2026-12-04 through the
corpus Fetcher (863 KB): the page head and the first table-of-contents row, the contents rows of NRS 388.340 and 388.342,
the body from the source note before the "CAREER AND TECHNICAL EDUCATION" heading through NRS 388.342, then the last source
note of NRS 388.402, the "PUPILS WHO ARE ENGLISH LEARNERS" heading and the opening of NRS 388.405. Runs of the page between
those pieces are not in it."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "nevada"
NRS = (FIX / "nrs-388-excerpt.html").read_bytes()

CTE_DIVISION = {"section_start": "CAREER AND TECHNICAL EDUCATION", "section_end_before": "PUPILS WHO ARE ENGLISH LEARNERS"}


def cut(raw, slice_, doc_type="statute"):
    return states.to_text(raw, "html", doc_type, jurisdiction="nevada", slice_=slice_, host="www.leg.state.nv.us")


def test_a_statute_slice_opens_with_the_pages_heading_then_runs_from_the_division_heading_to_the_next_one():
    lines = cut(NRS, CTE_DIVISION).splitlines()
    assert lines[:3] == ["[Rev. 9/9/2026 12:47:39 PM--2026R1]", "CHAPTER 388 - SYSTEM OF PUBLIC INSTRUCTION",
                         "CAREER AND TECHNICAL EDUCATION"]
    assert lines[3] == "Administration of Career and Technical Education; Gift Fund for Career and Technical Education"
    assert lines[4].startswith("NRS 388.340 Superintendent of Public Instruction to employ personnel")
    assert lines[-1] == "(Added to NRS by 2025, 2756)"
    assert not any("PUPILS WHO ARE ENGLISH LEARNERS" in l or "NRS 388.405" in l for l in lines)


def test_the_contents_rows_are_not_read_so_a_section_slice_begins_in_the_body():
    one = cut(NRS, {"section_start": "NRS 388.342 ", "section_end_before": "(Added to NRS by 2025"}).splitlines()
    assert one[2].startswith("NRS 388.342 Superintendent of Public Instruction to appoint person to oversee programs.")
    assert one[2].endswith("shall appoint a person to oversee programs of career and technical education.")
    assert one[3] == "(Added to NRS by 2013, 2770; A 2017, 503)"
    assert len(one) == 4
    assert sum(l.startswith("NRS 388.340") for l in cut(NRS, CTE_DIVISION).splitlines()) == 1


def test_a_marker_the_page_does_not_print_is_an_error_not_a_guess():
    with pytest.raises(ValueError, match="begins no line of the page"):
        cut(NRS, {"section_start": "NRS 388.999 ", "section_end_before": "PUPILS"})
    with pytest.raises(ValueError, match="begins no line after"):
        cut(NRS, {"section_start": "NRS 388.342 ", "section_end_before": "NRS 388.998 "})


def src(citation, identity="career and technical education", doc_type="statute"):
    return {"id": "nv-nrs-x", "jurisdiction": "nevada", "doc_type": doc_type, "citation": citation,
            "title": "title", "identity_text": identity, "format": "html"}


def test_the_text_must_print_the_sections_the_citation_names_first_and_last():
    text = cut(NRS, CTE_DIVISION)
    states.check_identity(src("NRS 388.340 - 388.342"), text)                  # first and last heading as cited
    one = cut(NRS, {"section_start": "NRS 388.342 ", "section_end_before": "(Added to NRS by 2025"})
    states.check_identity(src("NRS 388.342"), one)
    with pytest.raises(ValueError, match="is not NRS 388.343"):
        states.check_identity(src("NRS 388.343"), one)
    with pytest.raises(ValueError, match="is not NRS 388.340 - 388.402"):
        states.check_identity(src("NRS 388.340 - 388.402"), text)             # the page ends at 388.342 here
    with pytest.raises(ValueError, match="prints no section heading"):
        states.check_identity(src("NRS 388.342"), "CHAPTER 388 - SYSTEM OF PUBLIC INSTRUCTION\nSign in to continue\n")


# ---- the Nevada Administrative Code: the same Legislature layout, `NAC n.n` headings -------------------------------

NAC = (FIX / "nac-389-excerpt.html").read_bytes()
TWO_RULES = {"section_start": "NAC 389.672 ", "section_end_before": "NAC 389.674 "}


def test_a_rule_slice_keeps_the_revision_stamp_and_chapter_heading_and_leaves_out_the_contents_rows():
    lines = cut(NAC, TWO_RULES, "rule").splitlines()
    assert lines[:2] == ["[Rev. 8/26/2026 9:34:42 AM]", "CHAPTER 389 - ACADEMICS AND TEXTBOOKS"]
    assert lines[2].startswith("NAC 389.672 Academic credit for a course of study in career and technical education")
    assert "(NRS 385.080, 385.114, 388.360" in lines[2]
    assert sum(l.startswith("NAC 389.6") for l in lines) == 2
    assert lines[-1].startswith("(Added to NAC by")
    assert not any(l.startswith("389.67") for l in lines)                     # a contents row has no `NAC ` prefix


def test_a_rules_sections_are_cited_with_nac_not_nrs():
    text = cut(NAC, TWO_RULES, "rule")
    states.check_identity(src("NAC 389.672 - 389.673", doc_type="rule"), text)
    with pytest.raises(ValueError, match="is not NRS 389.672 - 389.673"):
        states.check_identity(src("NRS 389.672 - 389.673", doc_type="rule"), text)


def test_the_pages_revision_stamp_is_the_source_version_and_no_effective_date_is_read():
    statute_text = cut(NRS, CTE_DIVISION)
    rule_text = cut(NAC, TWO_RULES, "rule")
    assert states.source_version(statute_text, "statute", "nevada", "html") == "Rev. 9/9/2026 12:47:39 PM--2026R1"
    assert states.source_version(rule_text, "rule", "nevada", "html") == "Rev. 8/26/2026 9:34:42 AM"
    assert states.source_version("no stamp here\n", "rule", "nevada", "html") == ""
    # a rule's history prints `eff.` dates of its amendments, and its prose may say "Effective: ...": neither is the rule's
    assert states.effective_date(rule_text + "Effective: January 1, 2030\n", "rule", "nevada") is None


def test_the_last_section_of_a_page_ends_at_the_end_of_the_file():
    lines = cut(NRS, {"section_start": "NRS 388.405 ", "section_end_before": "(end of file)"}).splitlines()
    assert lines[:2] == ["[Rev. 9/9/2026 12:47:39 PM--2026R1]", "CHAPTER 388 - SYSTEM OF PUBLIC INSTRUCTION"]
    assert lines[2].startswith("NRS 388.405 Legislative declaration; duty of State Board to adopt regulations")
    assert len(lines) == 3


def test_the_conversion_notes_say_how_the_page_was_read():
    note = states.hook("nevada", "notes")(src("NRS 388.340 - 388.342"), "html", cut(NRS, CTE_DIVISION))
    assert "table-of-contents rows" in note and "revision stamp" in note and "Windows-1252" in note
    assert "Legislature's chapter page" in note


def test_a_marker_opens_a_slice_only_where_a_line_begins_with_it_not_where_an_earlier_line_cites_it():
    # The shape of NAC-389.html: a list item of NAC 389.550 cites "NAC 389.800" in its text, lines before the section itself.
    page = ("<html><body><p>[Rev. 8/26/2026 9:34:42 AM]</p><p>CHAPTER 389 - ACADEMICS AND TEXTBOOKS</p>"
            "<p>5. Career and technical education, as described in NAC 389.800 and 389.803.</p>"
            "<p>NAC 389.800 Program of career and technical education: General requirements.</p>"
            "<p>(Added to NAC by Bd. of Education, eff. 1-1-2000)</p><p>NAC 389.803 Next rule.</p></body></html>").encode()
    lines = cut(page, {"section_start": "NAC 389.800 ", "section_end_before": "NAC 389.803 "}, "rule").splitlines()
    assert lines == ["[Rev. 8/26/2026 9:34:42 AM]", "CHAPTER 389 - ACADEMICS AND TEXTBOOKS",
                     "NAC 389.800 Program of career and technical education: General requirements.",
                     "(Added to NAC by Bd. of Education, eff. 1-1-2000)"]
