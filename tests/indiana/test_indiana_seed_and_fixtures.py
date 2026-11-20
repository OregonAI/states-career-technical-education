"""Seams: src.states.check_identity over the committed Indiana seed list and snapshots (every entry refuses every other
entry's committed text, so a URL typo or a sibling file served at the URL is caught), the seed list's identity phrases, and
that the fixtures are unchanged bytes of the committed snapshots."""
import subprocess
from pathlib import Path

import pytest
import yaml

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "indiana"
ALL = yaml.safe_load((ROOT / "_meta" / "sources" / "indiana.yml").read_text(encoding="utf-8"))["sources"]
SEED = [s for s in ALL if not s.get("stub") and not s.get("watch_only")]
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


def test_identity_phrases_are_unique_across_the_states_documents():
    phrases = [(s.get("identity_text") or s["title"]) for s in SEED]
    assert len(phrases) == len(set(phrases))


def test_the_html_fixture_is_unchanged_bytes_of_the_committed_title_20_snapshot():
    snap = (ROOT / "_meta" / "snapshots" / "in-ic-20-37-3.html").read_bytes()
    fixture = (FIX / "ic-title-20-excerpt.html").read_bytes()
    body_open = fixture.index(b"<body>") + len(b"<body>")
    assert fixture[:body_open] == snap[:snap.index(b"<body>") + len(b"<body>")]
    rest = fixture[body_open:-len(b"</body></html>")]
    markers = (b'<div class="chapter" id="20-37-3"', b'<div class="section" id="20-37-4-1"',
               b'<div class="section" id="20-43-8-7.5"', b'<div class="section" id="20-27-12.1-1"')
    cuts = sorted(rest.index(m) for m in markers) + [len(rest)]
    assert cuts[0] == 0                              # the body is nothing but the four runs
    for start, stop in zip(cuts, cuts[1:]):
        assert rest[start:stop] in snap, f"the run at fixture offset {start} is not contiguous bytes of the snapshot"


def test_the_pdf_fixture_pages_are_the_committed_plans_pages():
    snap = ROOT / "_meta" / "snapshots" / "in-perkins-plan-a.pdf"
    fixture = FIX / "perkins-plan-excerpt.pdf"
    for fix_page, snap_page in enumerate((2, 3, 4, 5, 49, 50), 1):
        want = subprocess.run(["pdftotext", "-layout", "-f", str(snap_page), "-l", str(snap_page), str(snap), "-"],
                              capture_output=True, check=True).stdout
        got = subprocess.run(["pdftotext", "-layout", "-f", str(fix_page), "-l", str(fix_page), str(fixture), "-"],
                             capture_output=True, check=True).stdout
        assert got == want
