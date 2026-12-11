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
