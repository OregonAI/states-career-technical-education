"""Seam: the Utah seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "utah.yml").read_text(encoding="utf-8"))
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def item(*needles):
    return next(i for i in LEFT_OUT if all(n in i for n in needles))


def test_r277_333_was_read_and_is_left_out_with_its_sentence_and_the_two_requests():
    i = item("R277-333", "owner decision 2026-12-09")
    assert "allows a teacher to earn a professional license through an approved apprenticeship program" in i
    assert "R277-333.php" in i and "two requests" in i
    assert "(educator preparation; apprenticeship is in no corpus)" not in i
