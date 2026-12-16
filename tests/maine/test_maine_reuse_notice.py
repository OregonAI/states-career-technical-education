"""Seam: src.ingest.conversion_notes for Maine's Revised Statutes (owner ruling 2026-12-15: statutes are held, and the
state's notice is printed on the document). Maine requires a disclaimer on republication; the chapter PDFs print it
and the 18 section pages do not, so a section page's note says what its own page prints and borrows nothing."""
from pathlib import Path

from src import ingest, states

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "maine"
SNAP = ROOT / "_meta" / "snapshots"
DISCLAIMER_OPENING = "All copyrights and other rights to statutory text are reserved by the State of Maine."


def note(src, fixture, fmt, doc_type="statute"):
    raw = (FIX / fixture).read_bytes()
    src = {"id": "me-x", "jurisdiction": "maine", "doc_type": doc_type, "citation": "x", "title": "x",
           "url": "https://www.mainelegislature.org/legis/statutes/20-A/title20-Asec4725.html", **src}
    return ingest.conversion_notes(src, fmt, states.to_text(raw, fmt, doc_type, jurisdiction="maine",
                                                            slice_=src.get("slice"), host="www.mainelegislature.org"))


def test_a_section_page_note_says_the_page_prints_no_disclaimer_and_only_links_it():
    n = note({}, "ms-4725.html", "html")
    assert "prints no republication disclaimer" in n
    assert "'Maine Law & Disclaimer'" in n
    assert "me-ms-20a-ch229" in n and "me-ms-20a-ch313" in n
    assert DISCLAIMER_OPENING not in n          # nothing is borrowed from another page


def test_a_sliced_section_page_note_keeps_its_cut_sentence_and_gains_the_same_notice():
    n = note({"slice": {"section_start": "2-A. Regional school calendars; plan; rules.",
                        "section_end_before": "3. Noncompliance."}}, "ms-4801.html", "html")
    assert "'3. Noncompliance.'" in n and "prints no republication disclaimer" in n


def test_a_chapter_pdf_note_is_unchanged_because_its_full_text_prints_the_disclaimer():
    n = note({}, "ms-ch229.pdf", "pdf")
    assert "disclaimer" not in n.lower()


def test_the_claim_matches_the_held_snapshots():
    pages = sorted(SNAP.glob("me-ms-20a-*.html"))
    assert len(pages) == 18
    for p in pages:
        s = p.read_text(encoding="utf-8", errors="replace")
        assert "reserved by the State of Maine" not in s and "Maine Law &amp; Disclaimer" in s, p.name
    for ch in ("ch229", "ch313"):
        assert DISCLAIMER_OPENING in " ".join((SNAP / f"me-ms-20a-{ch}.txt").read_text(encoding="utf-8").split())


def test_a_section_page_note_does_not_say_the_page_prints_no_disclaimer_text_of_any_kind():
    # the footer prints a different sentence (no legal advice); only the State's republication disclaimer is absent
    n = note({}, "ms-4725.html", "html")
    assert "prints no disclaimer text" not in n
    assert "prints none of that disclaimer's text" in n
    footer = "cannot provide legal advice or interpretation of Maine law to the public"
    for p in sorted(SNAP.glob("me-ms-20a-*.html")):
        assert footer in " ".join(p.read_text(encoding="utf-8", errors="replace").split()), p.name
