"""Seam: the Nebraska seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "nebraska.yml").read_text(encoding="utf-8"))
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def item(*needles):
    return next(i for i in LEFT_OUT if all(n in i for n in needles))


def test_the_youth_apprenticeship_toolkit_is_left_out_as_a_third_party_advisory_resource():
    i = item("Equity in Youth Apprenticeship Programs Toolkit", "owner decision 2026-12-09")
    assert "napequity.org" in i and "not a state instrument" in i
