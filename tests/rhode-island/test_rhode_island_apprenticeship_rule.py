"""Seam: the Rhode Island seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "rhode-island.yml").read_text(encoding="utf-8"))
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def test_chapter_16_112_was_read_and_is_left_out_with_the_deciding_sentence_and_the_requests_recorded():
    item = next(i for i in LEFT_OUT if "16-112" in i)
    assert "Its sections were not read" not in item and "apprenticeship law is in no corpus" not in item
    assert "owner decision 2026-12-09" in item
    assert "nontraditional pathways to earning a bachelor's degree" in item and "credits earned through apprenticeships" in item
    assert "16-112-1.htm" in item and "4 section pages" in item
    assert not any(s["id"].startswith("ri-rigl-16-112") for s in SEED["sources"])
