"""Seam: the Missouri seed list. The ten stubs whose reason was "the shared reader cannot read the file" were fetched
again on 2026-12-11 (issue #103 readers); the shared reader still refuses the plan, so it stays a stub and its reason records what
the reader answers. The nine rule PDFs are no longer stubs: the running-text columns rule reads them (tests/missouri/test_missouri_rules.py),
and each keeps the chapter's bytes as its own snapshot."""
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


def test_the_nine_rule_pdfs_are_documents_cut_from_their_chapter_by_a_slice():
    for sid in RULES:
        e = ENTRIES[sid]
        assert not e.get("stub") and "stub_reason" not in e, sid
        assert set(e["slice"]) == {"section_start", "section_end_before"}, sid
        assert (ROOT / "rules" / "missouri" / f"{sid}.md").is_file(), sid


# The raw bytes of the three source files are kept as snapshots, as mo-irc-guidance-* and tx-perkins-plan-b keep theirs:
# the Chapter 200 file under the id of its first rule, the Chapter 400 file under the id of its first rule.
import hashlib
import re

SNAP = ROOT / "_meta" / "snapshots"
KEPT = {  # the plan's stub reason points at its kept snapshot; every rule keeps its own copy of the chapter file
    "mo-perkins-v-state-plan": ["mo-perkins-v-state-plan"],
}


def test_the_plans_reason_names_the_kept_snapshot_whose_bytes_hash_to_the_sha256_it_records():
    for snap, ids in KEPT.items():
        raw = (SNAP / f"{snap}.pdf").read_bytes()
        for sid in ids:
            reason = ENTRIES[sid]["stub_reason"]
            assert hashlib.sha256(raw).hexdigest() == re.search(r"sha256 ([0-9a-f]{64})", reason).group(1), sid
            assert f"snapshot kept at _meta/snapshots/{snap}.pdf" in reason, sid
            assert "no snapshot is kept" not in reason, sid
    assert "the same bytes as the 2026-12-04 fetch" in ENTRIES["mo-perkins-v-state-plan"]["stub_reason"]


CHAPTERS = {  # the sha256 the 2026-12-11 fetch recorded (the same bytes as 2026-12-04); every rule of the chapter keeps a copy
    "0211de6278f53bf149e123a122c4b2af6d7d87f707165d9f0d8b32fff5d29bec": RULES[:5],
    "50af042e3494a5e462dbe8fd70df3c559c4521cee3cfce615a6f64095fdcb18d": RULES[5:],
}


def test_every_rule_keeps_its_own_copy_of_its_chapter_file_with_the_bytes_the_fetch_recorded():
    for digest, ids in CHAPTERS.items():
        for sid in ids:
            assert hashlib.sha256((SNAP / f"{sid}.pdf").read_bytes()).hexdigest() == digest, sid


def test_no_seed_text_calls_a_lifted_rule_a_stub():
    text = (ROOT / "_meta" / "sources" / "missouri.yml").read_text()
    assert "5 CSR 20-200.190 (a stub here)" not in text


# ---- the two IRC guidance PDFs, lifted 2026-12-12 (issue #103, src/pdf_pages.py rule 3) ----------------------------------------------
import subprocess
import sys

IRC = {"mo-irc-guidance-2026-27": ("15 to 20, 43 and 47", "ghost-pages"), "mo-irc-guidance-previous": ("8, 9 and 24", "ghost-pages")}


def _doc(sid):
    from corpus_toolkit.repo import parse_frontmatter
    return parse_frontmatter(ROOT / "procedures" / "missouri" / f"{sid}.md")


def test_the_two_irc_guidance_pdfs_are_documents_not_stubs():
    for sid in IRC:
        e = ENTRIES[sid]
        assert not e.get("stub") and "stub_reason" not in e, sid
        assert (ROOT / "procedures" / "missouri" / f"{sid}.md").is_file(), sid


def test_each_irc_document_says_which_pages_were_read_without_their_invisible_text():
    for sid, (pages, _) in IRC.items():
        notes = _doc(sid)[0]["conversion_notes"]
        assert f"PDF pages {pages}" in notes, sid
        assert "invisible" in notes and "left out" in notes, sid
        assert "restored from git history on 2026-12-05, commit 0a393b8" in notes, sid


def test_no_irc_document_prints_the_overlaid_words_twice_or_run_together():
    for sid in IRC:
        body = _doc(sid)[1]
        assert "Tableofof" not in body and "nccer.orgto" not in body and "Thisisis" not in body, sid


def test_the_pages_the_notes_name_are_the_pages_the_band_rule_refuses():
    from src import pdf_pages
    for sid in IRC:
        refused = []
        for n, els in enumerate(pdf_pages._xml_pages((ROOT / "_meta" / "snapshots" / f"{sid}.pdf").read_bytes()), 1):
            try:
                pdf_pages._doubled_bands(els)
            except ValueError:
                refused.append(n)
        from src.states import missouri
        assert tuple(refused) == missouri._INVISIBLE_PAGES[sid], sid
