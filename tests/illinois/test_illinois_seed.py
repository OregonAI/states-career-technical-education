"""Seam: the seed list _meta/sources/illinois.yml against the reader in src/states/illinois.py."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "illinois.yml").read_text(encoding="utf-8"))
SOURCES = SEED["sources"]
SLICED = [s for s in SOURCES if s.get("slice")]
PLAN = "https://www.isbe.net/Documents/Perkins-Plan-FY2025-2028.pdf"
APPENDICES = "https://www.isbe.net/Documents/Il-Perkins-V-Appendicies.pdf"


def squash(s):
    return " ".join(s.split()).casefold()


def test_every_slice_is_cut_from_one_of_the_two_files_the_reader_knows():
    assert SLICED and all(s["url"] in (PLAN, APPENDICES) and s["format"] == "pdf" for s in SLICED)


def test_every_slice_opens_on_the_text_its_entry_names_as_its_identity():
    for s in SLICED:
        assert squash(s["slice"]["section_start"]).startswith(squash(s["identity_text"])), s["id"]


def test_the_plan_is_cut_into_blocks_that_follow_each_other_without_a_gap_or_overlap():
    plan = [s for s in SLICED if s["url"] == PLAN]
    assert [s["id"] for s in plan] == ["il-perkins-plan-cover", "il-perkins-plan-a", "il-perkins-plan-b",
                                       "il-perkins-plan-c", "il-perkins-plan-d"]
    for one, nxt in zip(plan, plan[1:]):
        assert one["slice"]["section_end_before"] == nxt["slice"]["section_start"]
    assert plan[-1]["slice"]["section_end_before"] == "[end of the file]"


def test_every_perkins_plan_document_carries_the_four_levels_and_no_stub_or_watch_page_is_sliced():
    for s in SOURCES:
        if s["doc_type"] == "perkins_plan" and not s.get("watch_only"):
            assert {"level-secondary", "level-postsecondary", "level-adult", "level-middle-grades"} <= set(s["tags"]), s["id"]
        if s.get("stub") or s.get("watch_only"):
            assert not s.get("slice"), s["id"]


def test_the_header_and_the_entries_leave_the_verification_fields_empty():
    assert not any(k in s for s in SOURCES for k in ("last_verified", "verified_by"))


def test_the_postsecondary_local_application_guidelines_are_held_not_stubbed():
    """Appendix J is ICCB's procedure for colleges applying for Perkins funds (completion process, needs assessment,
    reporting, monitoring), prose that sets obligations, not a blank form."""
    j = next(s for s in SOURCES if s["id"] == "il-perkins-plan-app-j")
    assert not j.get("stub") and j["slice"]["section_end_before"].startswith("Appendix K: ")
    assert squash(j["slice"]["section_start"]).startswith("appendix j: post secondary local application")
