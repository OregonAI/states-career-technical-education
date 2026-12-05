"""Seam: the committed seed list (_meta/sources/maine.yml) against the hooks that read it."""
from pathlib import Path

import pytest
import yaml

from src.states import maine

SEED = Path(__file__).resolve().parent.parent.parent / "_meta" / "sources" / "maine.yml"
ENTRIES = yaml.safe_load(SEED.read_text())["sources"]
DOCS = [e for e in ENTRIES if not e.get("stub") and not e.get("watch_only")]


def test_every_plan_block_opens_on_the_heading_its_seed_entry_names_as_its_identity():
    blocks = [e for e in DOCS if e["doc_type"] == "perkins_plan"]
    assert blocks
    for e in blocks:
        assert e["identity_text"].strip() == e["slice"]["section_start"].strip(), e["id"]


def test_a_check_that_the_identity_matches_the_cut_start_can_fail():
    e = next(e for e in DOCS if e["doc_type"] == "perkins_plan")
    assert e["identity_text"].strip() != "III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS"


def test_every_plan_entry_with_pictures_in_the_notes_is_a_seeded_entry():
    ids = {e["id"] for e in ENTRIES}
    assert set(maine._PICTURES) <= ids


def test_every_statute_entry_opens_on_its_section_or_chapter_heading():
    for e in DOCS:
        if e["doc_type"] == "statute":
            assert e["identity_text"].startswith(("§", "MRS Title 20-A, Chapter")), e["id"]
            assert (e["format"] == "pdf") == e["identity_text"].startswith("MRS"), e["id"]


def test_a_slice_of_a_statute_names_both_markers_and_they_differ():
    for e in DOCS:
        if e["doc_type"] == "statute" and e.get("slice"):
            s = e["slice"]
            assert s["section_start"] and s["section_end_before"] and s["section_start"] != s["section_end_before"], e["id"]


def test_the_ids_carry_the_state_code():
    assert all(e["id"].startswith(("me-", "watch-me-")) for e in ENTRIES)
