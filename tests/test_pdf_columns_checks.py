"""Seam: `src.pdf_pages.read_running_columns` (opt-in, used by Missouri's module) runs the same two refusals as every other PDF reader:
the replacement character (U+FFFD, a lost ligature) and the ligature glyph the font reads as one letter (`src/pdf_ligatures.py`),
unless proven or cleared. The columns rule was written before those checks existed. Seam two: `states.to_text` for a Missouri rule
over the held chapters, whose clearances (`_meta/ligature-clearances.yml`) are what let them be read."""
from pathlib import Path

import pytest

from src import pdf_ligatures, pdf_pages, states
from src.pdf_pages import RunningFrame, read_running_columns

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "pdf-pages"
SNAP = ROOT / "_meta" / "snapshots"
FRAME = RunningFrame(header_bottom=72, footer_top=751)


def clearance_file(tmp_path, monkeypatch, raw: bytes) -> None:
    """Records a clearance for exactly these bytes, as `_meta/ligature-clearances.yml` does."""
    import hashlib
    found = pdf_ligatures.wide_glyph_uses(raw)
    path = tmp_path / "clearances.yml"
    path.write_text("clearances:\n  - name: test\n    date: 2026-12-11\n    pdf_sha256: " + hashlib.sha256(raw).hexdigest()
                    + f"\n    glyphs: {len(found)}\n    uses: {sum(g.uses for g in found)}\n    evidence: test\n", encoding="utf-8")
    monkeypatch.setattr(pdf_ligatures, "CLEARANCES_PATH", path)


def test_a_chapter_page_with_an_uncleared_wide_glyph_is_refused():
    raw = (FIX / "mo-csr-200-page-4.pdf").read_bytes()
    assert [g.letter for g in pdf_ligatures.wide_glyph_uses(raw)] == ["t", "f"]
    with pytest.raises(ValueError, match="ligature"):
        read_running_columns(raw, FRAME)


def test_the_same_page_is_read_once_a_clearance_covers_its_bytes(tmp_path, monkeypatch):
    raw = (FIX / "mo-csr-200-page-4.pdf").read_bytes()
    clearance_file(tmp_path, monkeypatch, raw)
    assert len(read_running_columns(raw, FRAME)) == 1


def test_a_cached_read_does_not_skip_the_check(tmp_path, monkeypatch):
    raw = (FIX / "mo-csr-200-page-4.pdf").read_bytes()
    with monkeypatch.context() as m:
        clearance_file(tmp_path, m, raw)
        read_running_columns(raw, FRAME)
    with pytest.raises(ValueError, match="ligature"):
        read_running_columns(raw, FRAME)


def test_a_page_whose_text_layer_has_a_replacement_character_is_refused(tmp_path, monkeypatch):
    """District of Columbia's plan, page 48 (one column of prose, which this rule used to refuse for its gutter; its text layer
    holds U+FFFD, so the PDF is refused whole now)."""
    raw = (FIX / "dc-plan-page-48.pdf").read_bytes()
    clearance_file(tmp_path, monkeypatch, raw)             # the glyph check is satisfied: only the replacement character is left
    with pytest.raises(ValueError, match="U\\+FFFD"):
        read_running_columns(raw, FRAME)


def test_missouri_refuses_a_chapter_whose_clearance_is_gone(tmp_path, monkeypatch):
    monkeypatch.setattr(pdf_ligatures, "CLEARANCES_PATH", tmp_path / "none.yml")
    raw = (SNAP / "mo-5-csr-20-200-160.pdf").read_bytes()
    with pytest.raises(ValueError, match="ligature"):
        states.to_text(raw, "pdf", "rule", jurisdiction="missouri", host="www.sos.mo.gov",
                       slice_={"section_start": "5 CSR 20-200.160 State Plan for Career Education",
                               "section_end_before": "5 CSR 20-200.170 Implementation of Vocational Educational\nPrograms"})
