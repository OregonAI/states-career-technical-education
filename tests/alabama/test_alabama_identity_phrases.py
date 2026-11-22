"""Seam: src.states.check_identity over the committed Alabama seed list and snapshots. An identity check that
accepts another seeded document's text checks nothing for a URL typo or a sibling file served at the URL
(docs/spec.md, Corpus rules 10), so every entry must refuse every other entry's committed text."""
from pathlib import Path

import pytest
import yaml

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = [s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "alabama.yml").read_text(encoding="utf-8"))["sources"]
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


def _next_edition(text: str) -> str:
    return text.replace("2025-26", "2026-27").replace("2025-2026", "2026-2027")


@pytest.mark.parametrize("src", [s for s in SEED if "2025-26" in s["title"]], ids=lambda s: s["id"])
def test_an_entry_whose_title_names_an_edition_refuses_the_next_editions_text(src):
    # the year is in the printed title, so an identity phrase that leaves it out would accept next year's file
    assert "2025-26" in src.get("identity_text", src["title"])
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src, _next_edition(TEXTS[src["id"]]), src.get("format"))
