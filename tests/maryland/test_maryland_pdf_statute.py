"""Seam: src.states (to_text, check_identity) and src.ingest.conversion_notes for a run of Annotated Code sections cut from
the General Assembly's Education Article PDF (the whole article, 2105 pages). The PDF is the real one the apprenticeship fix
pass fetched on 2026-12-09 (_meta/snapshots/md-ed-18-1801-to-18-1809.pdf)."""
from pathlib import Path

import pytest

from src import ingest, states

RAW = (Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots" / "md-ed-18-1801-to-18-1809.pdf").read_bytes()
SLICE = {"section_start": "§18–1801.", "section_end_before": "§18–1901."}
SRC = {"id": "md-ed-18-1801-to-18-1809", "jurisdiction": "maryland", "doc_type": "statute", "format": "pdf",
       "citation": "Annotated Code of Maryland, Education Article, §§ 18-1801 to 18-1809", "identity_text": "§18–1801.",
       "title": "Education Article §§ 18-1801 to 18-1809", "slice": SLICE}


def text(slice_=SLICE):
    return states.to_text(RAW, "pdf", "statute", jurisdiction="maryland", slice_=slice_, host="mgaleg.maryland.gov")


def test_a_run_of_sections_is_cut_from_the_article_pdf_from_its_first_heading_to_the_next_subtitle():
    t = text()
    assert t.startswith("§18–1801.")
    assert "“Program” means the Apprenticeship Incentive Program." in t
    assert "A youth apprenticeship program approved by the State" in t
    assert t.rstrip().endswith("the provisions of this subtitle.")
    assert "§18–1809." in t and "§18–1901." not in t and "ABLE account holder" not in t


def test_a_marker_the_pdf_does_not_print_is_a_refusal_not_a_guess():
    with pytest.raises(ValueError, match="not printed in the PDF"):
        text({**SLICE, "section_start": "§18–1800."})
    with pytest.raises(ValueError, match="section_end_before"):
        text({**SLICE, "section_end_before": "§99–9999."})


def test_one_section_is_a_run_of_its_own_ended_by_the_next_heading():
    t = text({"section_start": "§18–1802.", "section_end_before": "§18–1803."})
    assert t.startswith("§18–1802.") and "Apprenticeship Program”" in t and "§18–1803." not in t


def test_the_cut_is_the_cited_run_and_no_other():
    states.check_identity(SRC, text(), "pdf")
    with pytest.raises(ValueError, match="is not the cited"):
        states.check_identity({**SRC, "citation": SRC["citation"].replace("1801", "1802")}, text(), "pdf")
    with pytest.raises(ValueError, match="is not the cited"):
        states.check_identity({**SRC, "citation": SRC["citation"].replace("1809", "1808")}, text(), "pdf")


def test_the_note_says_it_is_a_cut_of_the_article_pdf_with_its_markers():
    n = ingest.conversion_notes(SRC, "pdf", text())
    assert "Education Article PDF" in n and "§18–1801." in n and "§18–1901." in n and "page numbers" in n
