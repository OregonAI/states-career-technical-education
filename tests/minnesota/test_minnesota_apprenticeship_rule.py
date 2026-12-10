"""Seam: the Minnesota seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "minnesota.yml").read_text(encoding="utf-8"))
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def item(*needles):
    return next(i for i in LEFT_OUT if all(n in i for n in needles))


def test_178_036_is_left_out_on_the_first_builds_quoted_sentence_and_the_address_gap_is_recorded():
    i = item("178.036", "owner decision 2026-12-09")
    assert "every apprenticeship instructor must meet the Department of Education" in i
    assert "not re-read" in i and "no address" in i
