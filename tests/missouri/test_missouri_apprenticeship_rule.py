"""Seam: the Missouri seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "missouri.yml").read_text(encoding="utf-8"))
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def item(*needles):
    return next(i for i in LEFT_OUT if all(n in i for n in needles))


def test_registered_youth_apprenticeships_pages_were_read_and_are_left_out_as_description_not_instrument():
    i = item("Registered Youth Apprenticeships", "owner decision 2026-12-09")
    assert "apprenticeship registration is in no corpus" not in i
    assert "can learn more by contacting DESE" in i and "three requests" in i
    assert "missouri-career-pathways" in i and "registered-youth-apprenticeships-rya" in i
