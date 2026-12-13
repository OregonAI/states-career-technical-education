"""Seam: the committed snapshots, documents and seed list, for the 2026-12-05 owner decision that snapshots earlier fix
passes deleted from main are restored from git history, byte for byte, and not fetched again.

The seed file is the single source: a document's seed entry records the content hash of its snapshot (`sha256`), and a
restored stub's reason records the raw sha256 of the file it put back. No hash of a live source is pinned here, so a
legitimate re-fetch (which rewrites the entry, the document and the note together) does not fail this test."""
import hashlib
import re
from pathlib import Path

import pytest
import yaml
from corpus_toolkit import config as config_mod
from corpus_toolkit.repo import parse_frontmatter
from corpus_toolkit.sources.snapshots import content_hash

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "_meta" / "snapshots"
CFG = config_mod.load(ROOT / "_meta" / "corpus.yml")

# id: (state, extension, kind) -- every snapshot that was restored from history on 2026-12-05
RESTORED = {
    "ma-603-cmr-4": ("massachusetts", "html", "document"),
    "mi-eo-2007-04": ("michigan", "html", "document"),
    "oh-perkins-plan-d": ("ohio", "html", "document"),                       # lifted 2026-12-12 (#97 part 1)
    "pa-perkins-plan-b": ("pennsylvania", "html", "document"),               # lifted 2026-12-12 (#97 part 1)
    "pa-perkins-plan-c": ("pennsylvania", "html", "stub"),                   # still a stub (#97 part 1): the 112(c) reserve-funds prompt and `(d) Accountability for Results`
    "mo-irc-guidance-2026-27": ("missouri", "pdf", "document"),     # lifted 2026-12-12 (#103: partial invisible copies, pdf_pages rule 3)
    "mo-irc-guidance-previous": ("missouri", "pdf", "document"),
    "sc-scde-perkins-v-nontraditional-programs": ("south-carolina", "pdf", "document"),   # lifted 2026-12-11 (#103)
}
DOCS = {i: v for i, v in RESTORED.items() if v[2] == "document"}
STUBS = {i: v for i, v in RESTORED.items() if v[2] == "stub"}
SC_MODEL = ("sc-scde-school-counseling-career-guidance-model-2026", "south-carolina", "pdf")


def entry(sid, state):
    sources = yaml.safe_load((ROOT / "_meta" / "sources" / f"{state}.yml").read_text())["sources"]
    return next(s for s in sources if s["id"] == sid)


def document(sid, state):
    paths = [p for p in ROOT.glob(f"*/{state}/{sid}.md")]
    assert len(paths) == 1, f"{sid}: {len(paths)} documents"
    return parse_frontmatter(paths[0])


def what_it_says(sid):
    state, _, kind = RESTORED[sid]
    return entry(sid, state)["stub_reason"] if kind == "stub" else document(sid, state)[0]["conversion_notes"]


def raw_of(sid, ext):
    return (SNAP / f"{sid}.{ext}").read_bytes()


@pytest.mark.parametrize("sid", DOCS)
def test_a_restored_document_snapshot_hashes_to_the_baseline_its_seed_entry_records(sid):
    state, ext, _ = DOCS[sid]
    assert content_hash(raw_of(sid, ext), ext, getattr(CFG, "volatile_patterns", ()) or ()) == entry(sid, state)["sha256"]
    assert (SNAP / f"{sid}.txt").is_file()


def test_the_sc_counselling_model_snapshot_hashes_to_the_baseline_its_seed_entry_records():
    sid, state, ext = SC_MODEL
    assert content_hash(raw_of(sid, ext), ext, getattr(CFG, "volatile_patterns", ()) or ()) == entry(sid, state)["sha256"]


@pytest.mark.parametrize("sid", STUBS)
def test_a_restored_stub_snapshot_is_the_file_whose_raw_sha256_its_reason_records(sid):
    state, ext, _ = STUBS[sid]
    said = entry(sid, state)["stub_reason"]
    recorded = re.search(r"sha256 ([0-9a-f]{64})", said)
    assert recorded, sid
    assert hashlib.sha256(raw_of(sid, ext)).hexdigest() == recorded.group(1)
    assert (SNAP / f"{sid}.txt").is_file()


@pytest.mark.parametrize("sid", RESTORED)
def test_a_restored_entry_says_which_commit_it_came_from_and_when_it_was_fetched(sid):
    said = what_it_says(sid)
    assert re.search(r"restored from git history on \d{4}-\d\d-\d\d, commit [0-9a-f]{7,40}, sha256 [0-9a-f]{64}, "
                     r"originally fetched \d{4}-\d\d-\d\d", said, flags=re.I), sid


@pytest.mark.parametrize("sid", DOCS)
def test_a_promoted_document_keeps_the_day_its_bytes_were_fetched(sid):
    state, _, _ = DOCS[sid]
    fetched = re.search(r"originally fetched (\d{4}-\d\d-\d\d)", what_it_says(sid)).group(1)
    fm, _ = document(sid, state)
    assert not entry(sid, state).get("stub")
    assert str(fm["retrieved"]) >= fetched and fm["status"] == "current"


@pytest.mark.parametrize("sid", STUBS)
def test_a_restored_stub_says_how_to_carry_the_fetch_day_over_when_it_is_lifted(sid):
    said = entry(sid, STUBS[sid][0])["stub_reason"]
    assert "git keeps no file dates" in said
    assert "modification time" in said and "2026-12-04" in said and "retrieved" in said


@pytest.mark.parametrize("sid", STUBS)
def test_a_restored_stub_stays_a_stub_with_no_document(sid):
    state = STUBS[sid][0]
    assert entry(sid, state)["stub"] is True
    assert not list(ROOT.glob(f"*/{state}/{sid}.md"))
