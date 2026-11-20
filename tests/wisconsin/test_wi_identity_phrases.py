"""Seam: src.states.check_identity over the committed Wisconsin seed list and snapshots. An identity check that
accepts another seeded document's text checks nothing for a URL typo or a sibling file served at the URL
(docs/spec.md, Corpus rules 10), so every entry must refuse every other entry's committed text."""
from pathlib import Path

import pytest
import yaml

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = [s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "wisconsin.yml").read_text(encoding="utf-8"))["sources"]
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


def test_no_sliced_entry_lists_no_text_pages():
    """The shared PDF reader checks `no_text_pages` against the file; the Wisconsin cut does not (the hook is not
    given the entry), and the ingester would print an unchecked list into the document's notes as fact. A sliced
    entry's text-less pages are refused inside the cut instead (`_cut_pages`), so the list must stay empty."""
    assert [s["id"] for s in SEED if s.get("slice") and s.get("no_text_pages")] == []
