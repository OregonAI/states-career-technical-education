"""Seam: the committed seed list (_meta/sources/vermont.yml) against the hooks that read it."""
from pathlib import Path

import yaml

from src.ingest_common import _squash
from src.states import vermont

SEED = Path(__file__).resolve().parent.parent.parent / "_meta" / "sources" / "vermont.yml"
ENTRIES = yaml.safe_load(SEED.read_text())["sources"]
DOCS = [e for e in ENTRIES if not e.get("stub") and not e.get("watch_only")]


def opens_on(identity, start):
    """A cut's identity heading is the heading its section_start opens (the start may be the first printed line of a heading that
    wraps)."""
    return _squash(identity).startswith(_squash(start))


def test_the_ids_carry_the_state_code():
    assert all(e["id"].startswith(("vt-", "watch-vt-")) for e in ENTRIES)


def test_every_cut_rule_names_the_heading_it_opens_on_and_the_heading_starts_with_its_section_start():
    cuts = [e for e in DOCS if e.get("slice") and e["doc_type"] == "rule"]
    assert len(cuts) == 8
    for e in cuts:
        assert e["identity_text"] and opens_on(e["identity_text"], e["slice"]["section_start"]), e["id"]
        assert e["slice"]["section_start"] != e["slice"]["section_end_before"], e["id"]


def test_a_plan_slice_runs_to_the_end_of_the_file_and_starts_where_the_modules_prompt_list_is_keyed():
    plans = [e for e in DOCS if e.get("slice") and e["doc_type"] == "perkins_plan"]
    assert {e["id"] for e in plans} == {"vt-perkins-plan-2020", "vt-perkins-plan-revisions-2024"}
    for e in plans:
        assert e["slice"]["section_end_before"] == vermont.END_OF_FILE, e["id"]
        assert e["slice"]["section_start"] in vermont._PROMPTS, e["id"]


def test_the_opening_check_can_fail():
    assert not opens_on("5340 Apprenticeship License", "5350 Temporary Licenses")


def test_every_statute_entry_names_the_chapter_line_its_page_prints_second():
    for e in DOCS:
        if e["doc_type"] == "statute":
            assert e["identity_text"].startswith("Chapter 0"), e["id"]
            assert e["url"].startswith("https://legislature.vermont.gov/statutes/fullchapter/16/"), e["id"]


def test_a_stub_gives_its_true_reason_and_a_watched_page_is_not_a_document():
    for e in ENTRIES:
        if e.get("stub"):
            assert e["stub_reason"].strip() and e["issuing_body"].strip(), e["id"]
        if e.get("watch_only"):
            assert not e.get("sha256") and e["id"].startswith("watch-vt-"), e["id"]


def test_no_entry_records_a_verification():
    assert not any(e.get("last_verified") or e.get("verified_by") for e in ENTRIES)
