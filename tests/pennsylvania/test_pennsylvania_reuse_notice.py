"""Seam: src.ingest.conversion_notes for the Pennsylvania Code (www.pacodeandbulletin.gov), owner ruling 2026-12-15:
rules are held and the state's notice is printed on the document. A section page prints the notice, quoted as the page
prints it; a chapter PDF prints none, so its note quotes the seed file's record of the site and says the site's pages print it."""
from pathlib import Path

import yaml

from src import ingest, states

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "pennsylvania"
SNAP = ROOT / "_meta" / "snapshots"
NOTICE = "No part of the information on this site may be reproduced for profit or sold for profit."
HOST = "www.pacodeandbulletin.gov"


def note(fixture, fmt, src_extra=None, doc_type="rule", url="https://www.pacodeandbulletin.gov/x"):
    raw = (FIX / fixture).read_bytes()
    src = {"id": "pa-x", "jurisdiction": "pennsylvania", "doc_type": doc_type, "citation": "x", "title": "x",
           "url": url, **(src_extra or {})}
    return ingest.conversion_notes(src, fmt, states.to_text(raw, fmt, doc_type, jurisdiction="pennsylvania",
                                                            slice_=src.get("slice"),
                                                            host=url.split("/")[2]))


def test_a_section_page_note_prints_the_sites_reproduction_notice_as_the_page_prints_it():
    n = note("pacode-4-31.html", "html")
    assert f"'{NOTICE}'" in n
    assert "The page prints this reproduction notice" in n


def test_a_chapter_pdf_note_quotes_the_seed_files_record_and_says_the_sites_pages_print_it():
    n = note("pacode-ch49-pages.pdf", "pdf", {"slice": {"section_start": "Subchapter C. CAREER AND TECHNICAL EDUCATION\nCERTIFICATION",
                                                       "section_end_before": "Subchapter D. OUT-OF-STATE APPLICANTS\n"}})
    assert f"'{NOTICE[:-1]}'" in n and f"'{NOTICE}'" not in n      # the seed file records it without the full stop
    assert "The PDF does not print the site's reproduction notice" in n and "the site's section pages print it" in n


def test_a_pennsylvania_document_from_another_site_has_no_such_sentence():
    n = note("dol-plan-a.html", "html", {"doc_type": "perkins_plan"}, "perkins_plan", url="https://wioaplans.dol.gov/x")
    assert "reproduced for profit" not in n


def test_the_claims_match_the_held_snapshots_and_the_seed_file():
    for k in range(31, 36):
        s = (SNAP / f"pa-22-pa-code-4-{k}.html").read_text(encoding="utf-8")
        assert f'<div class="disclaimer-hide">{NOTICE}</div>' in s, k
    for sid in ("49-c", "ch-338", "ch-339"):
        assert "reproduced for profit" not in (SNAP / f"pa-22-pa-code-{sid}.txt").read_text(encoding="utf-8")
    seed = yaml.safe_load((ROOT / "_meta" / "sources" / "pennsylvania.yml").read_text(encoding="utf-8"))
    assert any(f"'{NOTICE[:-1]}'" in " ".join(x["text"].split()) for x in seed["left_out"])
