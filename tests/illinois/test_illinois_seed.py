"""Seam: the seed list _meta/sources/illinois.yml against the reader in src/states/illinois.py."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "illinois.yml").read_text(encoding="utf-8"))
SOURCES = SEED["sources"]
SLICED = [s for s in SOURCES if s.get("slice") and s["format"] == "pdf"]      # the plan blocks; the School Code sections are HTML slices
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


# ---- the ilga.gov sources after PR #90 (the host's TLS chain supplement), read 2026-12-04 -------------------

BY_ID = {s["id"]: s for s in SOURCES}
LEFT_OUT = " ".join(" ".join(i["text"].split()) for i in SEED["left_out"])
HEADER = (ROOT / "_meta" / "sources" / "illinois.yml").read_text(encoding="utf-8").split("\nsources:")[0]


def reason(sid):
    return " ".join(BY_ID[sid]["stub_reason"].split())


def test_public_act_104_0249_is_held_as_a_document_read_from_its_own_page():
    e = BY_ID["il-pa-104-0249"]
    assert not e.get("stub") and "stub_reason" not in e and e["format"] == "html"
    assert e["url"] == "https://www.ilga.gov/Legislation/PublicActs/View/104-0249"
    assert "was not read" not in e["why_relevant"]


def test_public_act_104_0250_is_a_document_now_that_the_reader_marks_the_words_its_page_strikes_through():
    e = BY_ID["il-pa-104-0250"]
    assert not e.get("stub") and "stub_reason" not in e and e["issuing_body"] and e["format"] == "html"
    assert e["url"] == "https://www.ilga.gov/Legislation/PublicActs/View/104-0250"
    assert "text was not read" not in e["why_relevant"]
    assert "[deleted: ...]" in HEADER


def test_the_community_college_act_stub_names_the_404_and_the_address_the_site_now_serves_it_at():
    e = BY_ID["il-pcca"]
    assert e["stub"] is True and e["issuing_body"]
    assert e["url"] == ("https://www.ilga.gov/Legislation/ILCS/Articles?ActID=1150&ChapterID=18"
                        "&Chapter=HIGHER%20EDUCATION&MajorTopic=EDUCATION")
    r = reason("il-pcca")
    assert "404" in r and "ilcs3.asp?ActID=1150&ChapterID=18" in r and "Article II" in r and "TLS chain incomplete" not in r


def test_no_stub_header_or_left_out_item_says_the_general_assemblys_host_refuses_any_more():
    for text in (HEADER, LEFT_OUT, *(reason(s["id"]) for s in SOURCES if s.get("stub") and "ilga.gov" in s["url"])):
        assert "refused the Fetcher on every request" not in text
        assert "which this repo does not have" not in text
        assert "TLS chain incomplete" not in text


def test_the_school_code_sections_are_cut_from_article_pages_on_www_ilga_gov_and_open_on_their_own_heading():
    ilcs = [s for s in SOURCES if s["id"].startswith("il-ilcs-")]
    assert [s["citation"] for s in ilcs] == ["105 ILCS 5/2-3.175", "105 ILCS 5/2-3.210", "105 ILCS 5/10-19.05", "105 ILCS 5/27-610"]
    for s in ilcs:
        assert not s.get("stub") and s["format"] == "html" and s["doc_type"] == "statute"
        assert s["url"].startswith("https://www.ilga.gov/legislation/ILCS/details?") and "ActID=1005" in s["url"]
        assert s["slice"]["section_start"] == f"({s['citation']})"
        assert s["slice"]["section_end_before"].startswith("(105 ILCS 5/") and s["slice"]["section_end_before"] != s["slice"]["section_start"]


def test_the_two_administrative_code_sections_are_held_from_the_pages_the_part_page_prints():
    rules = [s for s in SOURCES if s["doc_type"] == "rule" and not s.get("stub")]
    assert [s["citation"] for s in rules] == ["23 Ill. Adm. Code 1.737", "23 Ill. Adm. Code 1.738"]
    for s in rules:
        assert not s.get("stub") and s["format"] == "html" and not s.get("slice")
        assert s["url"].startswith("https://www.ilga.gov/commission/jcar/admincode/023/023000010G0")


def test_the_unseeded_school_code_and_rule_sections_are_named_with_their_reason():
    text = " ".join(" ".join(i["text"].split()) for i in SEED["left_out"])
    for name in ["2-3.175", "27-605", "27.500", "Postsecondary and Workforce Readiness Act", "Dual Credit Quality Act"]:
        assert name in text, name
    assert "renumbered" in text.lower() and "27-22.05" in text and "2-3.206" in text and "2-3.210" in text


def test_2_3_175_is_held_under_the_apprenticeship_scope_rule_and_its_text_ties_to_school_and_college():
    """Owner ruling 2026-12-05: held when apprenticeship is part of a secondary or postsecondary CTE program. The section's own
    text (read from the held Article 2 page) has high school or college related instruction, a diploma and a graduation waiver."""
    s = next(s for s in SOURCES if s["citation"] == "105 ILCS 5/2-3.175")
    assert s["id"] == "il-ilcs-105-5-2-3-175" and not s.get("stub")
    text = (ROOT / "_meta" / "snapshots" / f"{s['id']}.txt").read_text(encoding="utf-8")
    assert text.startswith("(105 ILCS 5/2-3.175)\nSec. 2-3.175. Registered apprenticeship program.")
    assert "met either by a high school or a public community college" in text and "high school diploma" in text
    assert "2-3.176" not in text
    other = next(s for s in SOURCES if s["citation"] == "105 ILCS 5/2-3.210")
    assert s["url"] == other["url"]            # the same Article 2 page


def test_27_605_and_27_500_are_left_out_with_the_owner_ruling_the_address_and_what_27_500_is():
    items = [" ".join(i["text"].split()) for i in SEED["left_out"]]
    t605 = next(i for i in items if "27-605" in i and "owner ruling 2026-12-05" in i)
    assert "SeqStart=177500000" in t605           # the Article 27 page that prints it
    t500 = next(i for i in items if "27.500" in i and "Group 5" in i)
    assert "no address" in t500 and "not requested" in t500
    assert "OPEN QUESTION FOR THE OWNER: the scope test is applied two ways" not in " ".join(items)
    assert "apprenticeship scope rule" in " ".join(items)
