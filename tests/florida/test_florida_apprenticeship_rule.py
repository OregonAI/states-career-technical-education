"""Seam: the Florida seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "florida.yml").read_text(encoding="utf-8"))
SOURCES = {s["id"]: s for s in SEED["sources"]}
LEFT_OUT = " ".join(" ".join(i["text"].split()) for i in SEED["left_out"])
CH_1011_LINK = "index.cfm?App_mode=Display_Statute&URL=1000-1099/1011/1011.html"


def test_1011_802_is_held_cut_whole_from_the_chapter_page_the_held_section_page_links():
    s = SOURCES["fl-fs-1011-802"]
    assert not s.get("stub") and s["format"] == "html" and s["doc_type"] == "statute"
    assert s["url"] == "http://www.leg.state.fl.us/statutes/" + CH_1011_LINK
    assert f'href="{CH_1011_LINK}"' in (ROOT / "_meta" / "snapshots" / "fl-fs-1011-801.html").read_text(encoding="utf-8")
    assert s["slice"] == {"section_start": "1011.802", "section_end_before": "1011.803"}
    assert {"work-based-learning", "funding"} <= set(s["tags"])
    assert "apprenticeship scope rule" in s["why_relevant"] and "2026-12-09" in s["why_relevant"]
    text = (ROOT / "_meta" / "snapshots" / "fl-fs-1011-802.txt").read_text(encoding="utf-8")
    assert text.startswith("1011.802 Florida Pathways to Career Opportunities Grant Program.")
    assert "grants to high schools, career centers, charter technical career centers, Florida College System institutions" in text
    assert "1011.803" not in text


def test_1012_555_was_read_and_stays_out_and_the_rules_are_named_as_not_read():
    assert "owner decision 2026-12-09" in LEFT_OUT
    assert "1012.555" in LEFT_OUT and "an alternative pathway for individuals to enter the teaching profession" in LEFT_OUT
    assert "6A-20.046" in LEFT_OUT and "6A-5.067" in LEFT_OUT and "not read" in LEFT_OUT
    assert "Statutes and rules, apprenticeship (in no corpus" not in LEFT_OUT
