"""Seam: the document built from SCDE's Nontraditional CTE Programs list (sc-scde-perkins-v-nontraditional-programs), a one-page PDF
of two lists side by side, read by the shared panel rule (corpus_toolkit.pdf_pages). The fixture is the committed snapshot, fetched
2026-12-04. Expected values are copied from the printed page."""
from pathlib import Path

from corpus_toolkit.repo import parse_frontmatter

from src import ingest, states

ROOT = Path(__file__).resolve().parent.parent.parent
SID = "sc-scde-perkins-v-nontraditional-programs"


def _doc():
    docs = list(ROOT.glob(f"procedures/south-carolina/{SID}.md"))
    assert len(docs) == 1
    return parse_frontmatter(docs[0])


def test_the_document_is_a_verbatim_mirror_of_the_snapshot_text():
    fm, body = _doc()
    text = states.to_text((ROOT / "_meta" / "snapshots" / f"{SID}.pdf").read_bytes(), "pdf", "procedure",
                          jurisdiction="south-carolina")
    assert fm["source_format"] == "pdf" and fm["content_mode"] == "verbatim"
    assert text.rstrip("\n") in body


def test_the_female_list_comes_before_the_male_list_and_each_row_keeps_its_code_and_title():
    _, body = _doc()
    lines = [l.strip() for l in body.splitlines()]
    assert lines.index("Nontraditional Programs for Females") < lines.index("010205     Agricultural Mechanics and Technology") \
        < lines.index("Nontraditional Programs for Males") < lines.index("520401    Administrative Services")
    assert "480508     Welding Technology" in lines and "511600    Practical Nursing" in lines


def test_the_curator_note_says_the_two_lists_are_read_one_after_the_other():
    fm, _ = _doc()
    assert "one after the other" in fm["conversion_notes"] and "left" in fm["conversion_notes"]
