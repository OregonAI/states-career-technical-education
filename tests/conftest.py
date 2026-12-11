"""Puts tests/ on the import path so tests in `tests/<state>/` can use `seedutil`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


import hashlib

import pytest


@pytest.fixture
def chapter_page_fixtures_cleared(monkeypatch):
    """The page extracts of the Missouri chapters in tests/fixtures/pdf-pages carry the footer's small-capital t and f that the
    chapters' own clearances cover (`_meta/ligature-clearances.yml`), but their bytes differ, so the ligature-glyph check that
    `read_running_columns` runs would refuse them. Tests of what the columns rule reads clear them here, beside the real
    clearances; a test of the refusal itself does not use this fixture."""
    from src import pdf_ligatures
    real = pdf_ligatures.load_clearances()
    extra = []
    for path in sorted((Path(__file__).resolve().parent / "fixtures" / "pdf-pages").glob("mo-csr-*.pdf")):
        raw = path.read_bytes()
        found = pdf_ligatures.wide_glyph_uses(raw)
        if found:
            extra.append({"name": f"fixture {path.name}", "date": "2026-12-11", "pdf_sha256": hashlib.sha256(raw).hexdigest(),
                          "glyphs": len(found), "uses": sum(g.uses for g in found), "evidence": "the footer's small capitals"})
    monkeypatch.setattr(pdf_ligatures, "load_clearances", lambda path=None: real + extra)
