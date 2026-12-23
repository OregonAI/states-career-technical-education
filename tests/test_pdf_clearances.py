"""Seam: the PDF readers this corpus calls, and the clearances it hands them (`ingest_common.ligature_clearances`, from
`_meta/ligature-clearances.yml`). The toolkit reads no record of its own (`corpus_toolkit.pdf_ligatures`, whose rules the toolkit
tests), so a reader here that ran the check without passing them would refuse every PDF the record cleared.

The page is page 48 of the District of Columbia's plan: its "tt" glyph reads as "t" ("Commitee"), and its text also has
replacement characters (U+FFFD)."""
import hashlib
from pathlib import Path

import pytest
import yaml

from src import ingest_common, states
from src.ingest_common import pdf_to_text
from src.perkins_pdf import layout_pages

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "_meta" / "snapshots"
PAGE_48 = (ROOT / "tests" / "fixtures" / "pdf-pages" / "dc-plan-page-48.pdf").read_bytes()
DC_GLYPH = ("VGVLAX+Calibri", 0x01A9)
MISSOURI_RULE = {"section_start": "5 CSR 20-200.160 State Plan for Career Education",
                 "section_end_before": "5 CSR 20-200.170 Implementation of Vocational Educational\nPrograms"}


@pytest.fixture
def page_48_cleared(tmp_path, monkeypatch):
    path = tmp_path / "clearances.yml"
    path.write_text(yaml.safe_dump({"clearances": [{"name": "x-synthetic", "date": "2026-12-11", "evidence": "test",
                    "pdf_sha256": hashlib.sha256(PAGE_48).hexdigest(), "glyphs": 1, "uses": 3}]}), encoding="utf-8")
    monkeypatch.setattr(ingest_common, "CLEARANCES_PATH", path)


def holes():
    return states.modules()["district-of-columbia"].LIGATURE_HOLES


def missouri_rule():
    return states.to_text((SNAP / "mo-5-csr-20-200-160.pdf").read_bytes(), "pdf", "rule", jurisdiction="missouri",
                          host="www.sos.mo.gov", slice_=MISSOURI_RULE)


def test_pdf_to_text_refuses_the_page_until_the_record_clears_it():
    with pytest.raises(ValueError, match=r"VGVLAX\+Calibri.*0x01A9.*stub"):
        pdf_to_text(PAGE_48, ligature_holes=holes())


def test_pdf_to_text_reads_the_page_the_record_clears(page_48_cleared):
    assert "Commitee" in pdf_to_text(PAGE_48, ligature_holes=holes())


def test_pdf_to_text_reads_it_when_the_caller_proves_the_glyph():
    text = pdf_to_text(PAGE_48, ligature_holes=holes(), ligature_glyphs={DC_GLYPH: {1: 3}})
    assert "Commitee" in text           # the reader does not rewrite; the caller that proved the glyph restores the words


def test_layout_pages_refuses_the_page_until_the_record_clears_it():
    with pytest.raises(ValueError, match=r"VGVLAX\+Calibri.*0x01A9.*stub"):
        layout_pages(PAGE_48)


def test_layout_pages_reads_the_page_the_record_clears(page_48_cleared):
    [page] = layout_pages(PAGE_48)
    assert "Commitee" in page


def test_layout_pages_reads_it_when_the_caller_proves_the_glyph():
    [page] = layout_pages(PAGE_48, ligature_glyphs={DC_GLYPH: {1: 3}})
    assert "Commitee" in page


def test_missouri_reads_a_chapter_the_record_clears():
    assert missouri_rule().startswith("5 CSR 20-200.160 State Plan for Career Education")


def test_missouri_refuses_a_chapter_whose_clearance_is_gone(tmp_path, monkeypatch):
    monkeypatch.setattr(ingest_common, "CLEARANCES_PATH", tmp_path / "none.yml")
    with pytest.raises(ValueError, match="ligature"):
        missouri_rule()
