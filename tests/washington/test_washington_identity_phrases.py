"""Seam: src.states.check_identity over the committed Washington seed list and snapshots. An identity check that
accepts another seeded document's text checks nothing for a URL typo or a sibling file served at the URL
(docs/spec.md, Corpus rules 10), so every entry must refuse every other entry's committed text."""
from pathlib import Path

import pytest
import yaml

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = [s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "washington.yml").read_text(encoding="utf-8"))["sources"]
        if not s.get("stub") and not s.get("watch_only")]
TEXTS = {s["id"]: (ROOT / "_meta" / "snapshots" / f"{s['id']}.txt").read_text(encoding="utf-8") for s in SEED}


@pytest.mark.parametrize("src", SEED, ids=lambda s: s["id"])
def test_an_entry_accepts_its_own_text_and_no_other_documents(src):
    states.check_identity(src, TEXTS[src["id"]], src.get("format"))
    accepted = []
    for other, text in TEXTS.items():
        if other == src["id"]:
            continue
        try:
            states.check_identity(src, text, src.get("format"))
            accepted.append(other)
        except ValueError:
            pass
    assert accepted == []
