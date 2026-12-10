"""Seam: the Maryland seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "maryland.yml").read_text(encoding="utf-8"))
SOURCES = {s["id"]: s for s in SEED["sources"]}
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def item(*needles):
    return next(i for i in LEFT_OUT if all(n in i for n in needles))


def test_the_youth_apprenticeship_subtitle_is_held_from_the_article_pdf_the_seed_list_already_recorded():
    s = SOURCES["md-ed-18-1801-to-18-1809"]
    assert s["url"] == "https://mgaleg.maryland.gov/2027RS/Statute_Web/ged/ged.pdf" and s["format"] == "pdf"
    assert item("first fetched 2026-12-04, 200", "md-ed-18-1801-to-18-1809")          # the address was recorded before this pass
    assert s["slice"] == {"section_start": "§18–1801.", "section_end_before": "§18–1901."}
    assert "owner may reverse" in s["why_relevant"] and "18-1803(b)(2)" in s["why_relevant"]
    text = (ROOT / "_meta" / "snapshots" / "md-ed-18-1801-to-18-1809.txt").read_text(encoding="utf-8")
    assert text.startswith("§18–1801.") and "§18–1901." not in text


def test_every_section_the_first_build_left_unread_is_decided_with_its_sentence_and_the_13_request_offer_is_gone():
    i = item("18-1801 to 18-1809", "owner decision 2026-12-09")
    assert "13 requests" not in i and "not requested" not in i and "GetSections" not in i and "is withdrawn" in i
    for n in ["6-120", "6-126", "11-212", "18-2706", "18-3301 to 18-3304"]:
        assert n in i.split("OUT:")[1]
    assert "to qualify for an initial certificate an individual shall" in i
    assert "The purpose of this section is to implement the Workforce Pell Grant Program in the State" in i
    assert "There is a Teacher Development and Retention Fund" in i
    assert "12 sections" in i and "not 13" in i
