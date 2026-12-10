"""Seam: the Alabama seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "alabama.yml").read_text(encoding="utf-8"))
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def item(*needles):
    return next(i for i in LEFT_OUT if all(n in i for n in needles))


def test_executive_order_732_was_read_and_is_left_out_with_its_sentence_and_the_four_requests():
    i = item("Order 732", "owner decision 2026-12-09")
    assert "The primary purpose of the pilot program shall be to provide an additional pathway" in i and "Class A or Class B teaching certificate" in i
    assert "EO-732-K-12-Teacher-Registered-Apprenticeship-Pilot-Program-1.18.23.pdf" in i and "four requests" in i
    assert "is apprenticeship, in no corpus (spec, Out)" not in i.split("Order 717")[0]
