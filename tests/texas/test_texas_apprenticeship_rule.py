"""Seam: the Texas seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "texas.yml").read_text(encoding="utf-8"))
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def item(*needles):
    return next(i for i in LEFT_OUT if all(n in i for n in needles))


def test_chapter_133_is_named_as_not_read_because_the_site_serves_no_static_text_and_the_guidelines_sentence_is_quoted():
    i = item("Chapter 133", "owner decision 2026-12-09")
    assert "apprenticeship related instruction: in no corpus" not in i
    assert "not read" in i and "Authorization for state funding of the classroom costs of apprenticeship programs from TWC is found in TEC Chapter 133" in i
