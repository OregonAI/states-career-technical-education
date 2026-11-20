"""Seam: src.states.check_identity over the committed Idaho seed list and snapshots. An identity check that
accepts another seeded document's text checks nothing for a URL typo or a sibling file served at the URL
(docs/spec.md, Corpus rules 10), so every entry must refuse every other entry's committed text."""
from pathlib import Path

import pytest
import yaml

from src import states
from src.ingest_common import pdf_to_text

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = [s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "idaho.yml").read_text(encoding="utf-8"))["sources"]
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


EXCERPTS = {
    "idapa-08-02-02-excerpt.txt": ("id-idapa-08-02-02-015-04", [(1, 3), (313, 314), (566, 572), (703, 706), (762, 763)]),
    "policy-iii-g-excerpt.txt": ("id-sboe-policy-iii-g-4", [(1, 4), (318, 334), (440, 446), (504, 516), (539, 544)]),
    "policy-iii-q-excerpt.txt": ("id-sboe-policy-iii-q-3", [(1, 5), (179, 217)]),
    "policy-iii-y-excerpt.txt": ("id-sboe-policy-iii-y-2c", [(1, 5), (69, 80), (329, 347)]),
    "quick-sheet-excerpt.txt": ("id-idcte-state-grants-quick-sheet", [(1, 2), (33, 36)]),
    "certifications-excerpt.txt": ("id-idcte-approved-industry-certifications", [(1, 3), (36, 39)]),
}


def test_the_fixtures_are_unchanged_bytes_of_the_committed_snapshots():
    """Every fixture is cut from a committed snapshot; a changed snapshot (a re-fetch) must be looked at here."""
    fix = ROOT / "tests" / "fixtures" / "idaho"
    snap = ROOT / "_meta" / "snapshots"
    for name, sid, ext in (("idc-33-1614.html", "id-idc-33-1614", "html"),):
        raw = (snap / f"{sid}.{ext}").read_bytes()
        pieces = (fix / name).read_bytes().split(b'<div class="pgbrk"')
        assert pieces[0] in raw and b'<div class="pgbrk"' + pieces[1] in raw
    for name, sid in (("perkins-block-c.html", "id-perkins-plan-c"), ("perkins-block-a.html", "id-perkins-plan-a")):
        raw = (snap / f"{sid}.html").read_bytes()
        title, _, rest = (fix / name).read_bytes().partition(b"\n")
        assert title in raw and rest in raw
    manual = (snap / "id-idcte-assignment-credential-manual.html").read_bytes()
    lines = (fix / "assignment-manual-excerpt.html").read_bytes().splitlines()
    assert all(line in manual for line in lines if line.strip())
    # The text fixtures are the stated lines (1-based, inclusive ranges) of what the shared PDF reader makes of the
    # snapshot (the committed .txt of a sliced entry is only its slice), in that order.
    for name, (sid, ranges) in EXCERPTS.items():
        full = pdf_to_text((snap / f"{sid}.pdf").read_bytes()).splitlines()
        want = [line for first, last in ranges for line in full[first - 1:last]]
        assert (fix / name).read_text(encoding="utf-8").splitlines() == want, name
    for path in sorted(fix.glob("head-*.txt")):
        sid = "id-" + path.stem[len("head-"):]
        assert pdf_to_text((snap / f"{sid}.pdf").read_bytes()).startswith(path.read_text(encoding="utf-8"))
