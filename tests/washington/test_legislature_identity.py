"""Seam: src.states (check_identity, effective_date, source_version) for the Legislature's RCW and WAC pages, on the
fixtures described in test_legislature_pages.py."""
import pytest

from src import states
from tests.washington.test_legislature_pages import RCW, WAC_FINANCE, WAC_SKILL, text

CHAPTER = {"id": "wa-rcw-28a-700", "jurisdiction": "washington", "doc_type": "statute", "format": "html",
           "citation": "RCW chapter 28A.700", "title": "Chapter 28A.700 RCW — Secondary Career and Technical Education"}


def sl(a, b):
    return {"section_start": a, "section_end_before": b}


def rule(num, title, a, b, cite=None):
    return {"id": "x", "jurisdiction": "washington", "doc_type": "rule", "format": "html",
            "citation": cite or f"WAC {num}", "title": f"WAC {num}: {title}", "slice": sl(a, b)}


def test_a_chapter_is_the_cited_chapter_when_its_heading_is_the_seed_title():
    states.check_identity(CHAPTER, text(RCW), "html")
    with pytest.raises(ValueError, match="not RCW chapter 28A.700"):
        states.check_identity({**CHAPTER, "title": "Chapter 28A.700 RCW — Some Other Title"}, text(RCW), "html")
    with pytest.raises(ValueError, match="not RCW chapter 28A.245"):
        states.check_identity({**CHAPTER, "citation": "RCW chapter 28A.245",
                               "title": "Chapter 28A.245 RCW — Skill Centers"}, text(RCW), "html")


def test_a_rule_chapter_is_checked_the_same_way():
    src = {"id": "wa-wac-392-600", "jurisdiction": "washington", "doc_type": "rule", "format": "html",
           "citation": "WAC chapter 392-600", "title": "Chapter 392-600 WAC — Washington State Skill Center Rules"}
    states.check_identity(src, text(WAC_SKILL, "rule"), "html")
    with pytest.raises(ValueError, match="not WAC chapter 392-600"):
        states.check_identity({**src, "title": "Chapter 392-600 WAC — Skill Centers"}, text(WAC_SKILL, "rule"), "html")


def test_a_slice_is_the_cited_section_when_it_opens_on_it_and_its_caption_is_in_the_seed_title():
    src = rule("392-121-138", "Full-time equivalent enrollment of vocational education students.",
               "392-121-138", "392-121-139")
    states.check_identity(src, text(WAC_FINANCE, "rule", src["slice"]), "html")
    with pytest.raises(ValueError, match="not WAC 392-121-138"):
        states.check_identity({**src, "title": "WAC 392-121-138: Some other caption."},
                              text(WAC_FINANCE, "rule", src["slice"]), "html")


def test_a_slice_cut_from_another_section_is_not_the_cited_instrument():
    src = rule("392-121-187", "Technical college direct-funded enrollment.", "392-121-138", "392-121-139")
    with pytest.raises(ValueError, match="not WAC 392-121-187"):
        states.check_identity(src, text(WAC_FINANCE, "rule", src["slice"]), "html")


def test_a_range_requires_the_last_cited_section_to_be_the_last_heading_of_the_slice():
    src = rule("392-121-570", "Vocational indirect cost limit—Applicable code provisions—Purpose—Effective date. (and 5 following sections)",
               "392-121-570", CHAPTER_END, cite="WAC 392-121-570 to 392-121-578")
    t = text(WAC_FINANCE, "rule", src["slice"])
    states.check_identity(src, t, "html")
    with pytest.raises(ValueError, match="not WAC 392-121-570 to 392-121-572"):
        states.check_identity({**src, "citation": "WAC 392-121-570 to 392-121-572"}, t, "html")


def test_a_repealed_or_decodified_section_is_not_in_force():
    src = rule("392-121-138", "Repealed by 2025 c 1.", "392-121-138", "392-121-139")
    t = "392-121-138 Repealed by 2025 c 1.\n[ 2025 c 1 s 2.]\n"
    with pytest.raises(ValueError, match="not in force"):
        states.check_identity(src, t, "html")


def test_a_statute_slice_checks_the_rcw_number_form():
    src = {"id": "wa-rcw-28a-700-160", "jurisdiction": "washington", "doc_type": "statute", "format": "html",
           "citation": "RCW 28A.700.160", "title": "RCW 28A.700.160: Courses for sixth grade students permitted—Funding limited.",
           "slice": sl("28A.700.160", "28A.700.900")}
    states.check_identity(src, text(RCW, slice_=src["slice"]), "html")


def test_a_citation_this_state_does_not_read_is_left_to_the_shared_title_check():
    src = {"id": "x", "jurisdiction": "washington", "doc_type": "statute", "citation": "Chapter 12", "title": "Some Act"}
    assert states.hook("washington", "check_identity")(src, "Some Act\n", "page") is False


def test_a_single_rule_takes_the_effective_date_of_its_newest_history_entry():
    t = text(WAC_FINANCE, "rule", sl("392-121-187", "392-121-188"))
    assert states.effective_date(t, "rule", "washington") == "2026-09-12"
    t = text(WAC_FINANCE, "rule", sl("392-121-138", "392-121-139"))
    assert states.effective_date(t, "rule", "washington") == "2008-02-24"


def test_a_rule_with_several_sections_or_a_whole_chapter_has_no_single_effective_date():
    assert states.effective_date(text(WAC_FINANCE, "rule", sl("392-121-570", CHAPTER_END)), "rule", "washington") is None
    assert states.effective_date(text(WAC_SKILL, "rule"), "rule", "washington") is None


def test_a_newest_history_entry_that_prints_no_effective_date_gives_none():
    t = ("392-121-033 Title.\nBody.\n[Statutory Authority: RCW 28A.41.170. WSR 88-03-013 (Order 88-8), § 392-121-033, "
         "filed 1/11/88. Statutory Authority: RCW 1. WSR 80-01-001, § 392-121-033, filed 1/1/80, effective 2/1/80.]\n")
    assert states.effective_date(t, "rule", "washington") is None


def test_a_statute_never_gets_an_effective_date():
    assert states.effective_date(text(RCW), "statute", "washington") is None


def test_a_rule_chapter_prints_its_last_update_as_the_source_version():
    assert states.source_version(text(WAC_SKILL, "rule"), "rule", "washington", "html") == "Last update: 1/22/10"
    assert states.source_version(text(WAC_FINANCE, "rule", sl("392-121-138", "392-121-139")), "rule", "washington", "html") == ""
    assert states.source_version(text(RCW), "statute", "washington", "html") == ""


CHAPTER_END = "Legislative questions or comments"
