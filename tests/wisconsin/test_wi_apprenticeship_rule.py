"""Seam: the Wisconsin seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "wisconsin.yml").read_text(encoding="utf-8"))
SOURCES = {s["id"]: s for s in SEED["sources"]}
LEFT_OUT = " ".join(" ".join(i["text"].split()) for i in SEED["left_out"])


def test_106_07_high_school_seniors_in_apprenticeship_programs_is_held_cut_from_the_held_chapter_pdf():
    s = SOURCES["wi-stat-106-07"]
    assert s["url"] == SOURCES["wi-stat-106-13"]["url"] and s["sha256"] == SOURCES["wi-stat-106-13"]["sha256"]
    assert not s.get("stub") and s["format"] == "pdf" and s["doc_type"] == "statute"
    assert s["slice"] == {"section_start": "106.07", "section_end_before": "SUBCHAPTER II"}
    assert {"work-based-learning", "level-secondary"} <= set(s["tags"])
    assert "apprenticeship scope rule" in s["why_relevant"] and "2026-12-09" in s["why_relevant"]
    text = (ROOT / "_meta" / "snapshots" / "wi-stat-106-07.txt").read_text(encoding="utf-8")
    assert text.startswith("106.07 Participation by high school seniors in ap-")
    assert text.rstrip().endswith("History: 2017 a. 273.") and "SUBCHAPTER" not in text
    assert "Agrees to award high school credit to the high school se-\nnior for the hours of related instruction" in text


def test_the_rest_of_subchapter_I_is_left_out_with_the_rule_and_the_sentence_that_decides_it():
    assert "owner decision 2026-12-09" in LEFT_OUT
    assert "106.07 (participation by high school seniors in apprenticeship programs) is held" in LEFT_OUT
    for n in ["106.015", "106.025", "106.05"]:
        assert n in LEFT_OUT
    assert "registered apprenticeship law: apprentice contracts, ratios, plumber apprenticeships, completion awards and high school seniors" not in LEFT_OUT
