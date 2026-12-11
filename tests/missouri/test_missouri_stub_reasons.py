"""Seam: the Missouri seed list. The ten stubs whose reason was "the shared reader cannot read the file" were fetched
again on 2026-12-11 (issue #103 readers); the shared reader still refuses or interleaves them, so they stay stubs, and
each reason records what the reader now answers. A stub with the old wave-5 reason would claim a state nobody checked."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
ENTRIES = {e["id"]: e for e in yaml.safe_load((ROOT / "_meta" / "sources" / "missouri.yml").read_text())["sources"]}
RULES = [f"mo-5-csr-20-{n}" for n in ("200-160", "200-170", "200-180", "200-190", "200-280",
                                         "400-660", "400-670", "400-680", "400-690")]


def test_the_plan_stays_a_stub_and_says_what_the_reader_answered_on_the_second_fetch():
    e = ENTRIES["mo-perkins-v-state-plan"]
    assert e["stub"] is True
    for needle in ("2026-12-11", "58 of its 65 pages", "REFUSES", "4bdc239337764486"):
        assert needle in e["stub_reason"], needle


def test_the_nine_rule_pdfs_stay_stubs_and_say_the_panel_rule_does_not_fire():
    for sid in RULES:
        e = ENTRIES[sid]
        assert e["stub"] is True, sid
        assert "2026-12-11" in e["stub_reason"] and "finds no two-panel page" in e["stub_reason"], sid
        assert "Fetched 2026-12-04" not in e["stub_reason"], sid


# The raw bytes of the three source files are kept as snapshots, as mo-irc-guidance-* and tx-perkins-plan-b keep theirs:
# the Chapter 200 file under the id of its first rule, the Chapter 400 file under the id of its first rule.
import hashlib
import re

SNAP = ROOT / "_meta" / "snapshots"
KEPT = {  # id of the entry that holds the file name -> ids whose reasons point at it
    "mo-perkins-v-state-plan": ["mo-perkins-v-state-plan"],
    "mo-5-csr-20-200-160": [f"mo-5-csr-20-{n}" for n in ("200-160", "200-170", "200-180", "200-190", "200-280")],
    "mo-5-csr-20-400-660": [f"mo-5-csr-20-{n}" for n in ("400-660", "400-670", "400-680", "400-690")],
}


def test_each_reason_names_the_kept_snapshot_whose_bytes_hash_to_the_sha256_it_records():
    for snap, ids in KEPT.items():
        raw = (SNAP / f"{snap}.pdf").read_bytes()
        for sid in ids:
            reason = ENTRIES[sid]["stub_reason"]
            assert hashlib.sha256(raw).hexdigest() == re.search(r"sha256 ([0-9a-f]{64})", reason).group(1), sid
            assert f"snapshot kept at _meta/snapshots/{snap}.pdf" in reason, sid
            assert "no snapshot is kept" not in reason, sid


def test_each_reason_says_the_bytes_equal_the_2026_12_04_bytes():
    for ids in KEPT.values():
        for sid in ids:
            assert "the same bytes as the 2026-12-04 fetch" in ENTRIES[sid]["stub_reason"], sid
