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


def test_28b_50_020_stays_out_with_its_sentence_and_28a_630_is_named_as_not_read():
    flat = LEFT_OUT
    assert "owner decision 2026-12-09" in flat
    assert "28B.50.020" in flat and "Provide or coordinate related and supplemental instruction for apprentices at community and technical colleges" in flat
    assert "28A.630.145" in flat and "not read" in flat
    assert "28A.300.900 (registered preapprenticeship and youth apprenticeship recommendations: apprenticeship, in no corpus" not in flat
