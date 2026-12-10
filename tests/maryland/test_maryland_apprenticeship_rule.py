"""Seam: the Maryland seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "maryland.yml").read_text(encoding="utf-8"))
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def item(*needles):
    return next(i for i in LEFT_OUT if all(n in i for n in needles))


def test_the_apprenticeship_sections_are_not_decided_and_the_one_request_and_the_reason_are_recorded():
    i = item("18-1801 to 18-1808", "owner decision 2026-12-09")
    assert "Apprenticeship law and registration are in no corpus (spec, Out)" not in i
    for n in ["6-120", "6-126", "11-212", "18-2706"]:
        assert n in i
    assert "not requested" in i and "GetSections" in i and "one request" in i
