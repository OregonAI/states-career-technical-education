"""Seam: `states.to_text` for the Legislature's PDFs (docs.legis.wisconsin.gov), which `wisconsin._raw_pdf_lines` reads itself with
`pdftotext -raw`. The shared checks of the PDF readers apply to it as to every other reader: a glyph that reads as one letter but
is two wide (the "tt" of "Commitee", `corpus_toolkit.pdf_ligatures`) and a replacement character (U+FFFD, a lost ligature) refuse the PDF.
The District of Columbia page 48 (tests/fixtures/pdf-pages, a real page that has both) stands in for a Legislature PDF."""
import hashlib
from pathlib import Path

import pytest
import yaml

from src import ingest_common, states

ROOT = Path(__file__).resolve().parent.parent
PAGE_48 = (ROOT / "fixtures" / "pdf-pages" / "dc-plan-page-48.pdf").read_bytes()
CH38 = (ROOT / "fixtures" / "wisconsin" / "stat-38-excerpt.pdf").read_bytes()


def statute(raw, start="38.32", end="38.33"):
    return states.to_text(raw, "pdf", "statute", jurisdiction="wisconsin",
                          slice_={"section_start": start, "section_end_before": end}, host="docs.legis.wisconsin.gov")


def test_a_legislature_pdf_with_a_wide_single_letter_glyph_is_refused():
    with pytest.raises(ValueError, match=r"VGVLAX\+Calibri.*0x01A9.*stub"):
        statute(PAGE_48)


def test_a_legislature_pdf_whose_text_has_a_replacement_character_is_refused(tmp_path, monkeypatch):
    path = tmp_path / "c.yml"
    path.write_text(yaml.safe_dump({"clearances": [{
        "name": "x-synthetic", "date": "2026-12-11", "pdf_sha256": hashlib.sha256(PAGE_48).hexdigest(), "glyphs": 1, "uses": 3,
        "evidence": "the glyph is cleared so that only the replacement character is left to refuse"}]}))
    monkeypatch.setattr(ingest_common, "CLEARANCES_PATH", path)
    with pytest.raises(ValueError, match="U\\+FFFD"):
        statute(PAGE_48)


def test_a_legislature_pdf_without_either_defect_reads_as_before():
    assert statute(CH38).startswith("38.32 Technical college instructor occupational com-\n")
