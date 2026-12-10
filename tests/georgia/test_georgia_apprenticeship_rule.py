"""Seam: the Georgia seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "georgia.yml").read_text(encoding="utf-8"))
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def item(*needles):
    return next(i for i in LEFT_OUT if all(n in i for n in needles))


def test_rural_teaching_apprenticeship_grant_160_1_4_323_is_left_out_with_its_sentence():
    i = item("160-1-4", "Rural Teaching Apprenticeship", "owner decision 2026-12-09")
    assert "The creation of registered teaching apprenticeship programs will address educator shortages by filling teacher pipelines" in i
    assert "from the held 160-1-4 page" in i
