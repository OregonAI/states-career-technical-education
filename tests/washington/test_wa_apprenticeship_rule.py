"""Seam: the Washington seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "washington.yml").read_text(encoding="utf-8"))
SOURCES = {s["id"]: s for s in SEED["sources"]}
LEFT_OUT = " ".join(" ".join(i["text"].split()) for i in SEED["left_out"])


def test_28a_300_900_preapprenticeship_and_youth_apprenticeship_for_high_school_students_is_held_from_the_held_chapter_page():
    s = SOURCES["wa-rcw-28a-300-900"]
    other = SOURCES["wa-rcw-28a-300-380"]
    assert s["url"] == other["url"] and s["sha256"] == other["sha256"]
    assert not s.get("stub") and s["format"] == "html" and s["doc_type"] == "statute"
    assert s["slice"] == {"section_start": "28A.300.900", "section_end_before": "Legislative questions or comments"}
    assert {"work-based-learning", "level-secondary"} <= set(s["tags"])
    assert "apprenticeship scope rule" in s["why_relevant"] and "2026-12-09" in s["why_relevant"]
    text = (ROOT / "_meta" / "snapshots" / "wa-rcw-28a-300-900.txt").read_text(encoding="utf-8")
    assert text.startswith("28A.300.900 Registered preapprenticeship and youth apprenticeship recommendations.")
    assert "preapprenticeship and registered youth apprenticeship opportunities for high school students" in text
    assert "28A.300.910" not in text


def test_28a_630_145_and_155_are_held_from_the_section_pages_the_held_chapter_page_prints():
    held = (ROOT / "_meta" / "snapshots" / "wa-rcw-28a-300-900.html").read_text(encoding="utf-8")
    for n in ("145", "155"):
        s = SOURCES[f"wa-rcw-28a-630-{n}"]
        assert f"href='http://app.leg.wa.gov/RCW/default.aspx?cite=28A.630.{n}'" in held      # the address is printed on a held page
        assert s["url"] == f"http://app.leg.wa.gov/RCW/default.aspx?cite=28A.630.{n}"
        assert not s.get("stub") and s["doc_type"] == "statute" and "slice" not in s
        assert "apprenticeship scope rule" in s["why_relevant"] and "2026-12-09" in s["why_relevant"]
        text = (ROOT / "_meta" / "snapshots" / f"wa-rcw-28a-630-{n}.txt").read_text(encoding="utf-8")
        assert text.startswith(f"28A.630.{n} Regional apprenticeship preparation pilot program")
    t145 = (ROOT / "_meta" / "snapshots" / "wa-rcw-28a-630-145.txt").read_text(encoding="utf-8")
    assert "(c) Provide students with preferred or direct entry into an aligned state registered apprenticeship program; and" in t145


def test_28a_630_is_no_longer_recorded_as_unread():
    assert "their text was not read" not in LEFT_OUT
    assert "no held page prints it" not in LEFT_OUT and "its address is not recorded" not in LEFT_OUT


def test_28b_50_020_is_held_whole_because_the_repo_has_no_subsection_slice_for_washington_and_the_owner_may_reverse_it():
    s = SOURCES["wa-rcw-28b-50-020"]
    other = SOURCES["wa-rcw-28b-50-531"]
    assert s["url"] == other["url"] and s["sha256"] == other["sha256"]
    assert s["slice"] == {"section_start": "28B.50.020", "section_end_before": "28B.50.030"}
    why = " ".join(s["why_relevant"].split())
    assert "Provide or coordinate related and supplemental instruction for apprentices at community and technical colleges" in why
    assert "whole section" in why and "subsection (4)" in why
    assert "reviewer" in why and "supervisor" in why and "owner may reverse" in why
    text = (ROOT / "_meta" / "snapshots" / "wa-rcw-28b-50-020.txt").read_text(encoding="utf-8")
    assert text.startswith("28B.50.020 Purpose.") and "(4) Provide or coordinate related and supplemental instruction for apprentices" in text
    assert "28B.50.030" not in text.split("\n")[0] and "28B.50.030 " not in text
    assert "28B.50.020 (the purposes of the community and technical college system" not in LEFT_OUT
