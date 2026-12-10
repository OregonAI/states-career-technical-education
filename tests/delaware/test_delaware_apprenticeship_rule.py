"""Seam: the Delaware seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "delaware.yml").read_text(encoding="utf-8"))
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def test_chapters_45_and_46_were_read_and_stay_out_with_the_deciding_sentences_and_the_requests_recorded():
    item = next(i for i in LEFT_OUT if "Chapters 45 (Grow Your Own Educator Program)" in i)
    assert "owner decision 2026-12-09" in item and "Chapter 46 is apprenticeship law (spec, Scope: out)" not in item
    assert "The purpose of this program is to support educator recruitment and increase the pipeline of qualified educators" in item
    assert "Create apprenticeship programs in education" in item
    assert "c045/index.html" in item and "c046/index.html" in item and "title14/index.html" in item
    assert not any(s["id"] in ("de-14-c45", "de-14-c46") for s in SEED["sources"])
