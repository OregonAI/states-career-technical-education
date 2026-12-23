"""Puts tests/ on the import path so tests in `tests/<state>/` can use `seedutil`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


import hashlib

import pytest
import yaml


@pytest.fixture
def chapter_page_fixtures_cleared(tmp_path, monkeypatch):
    """The page extracts of the Missouri chapters in tests/fixtures/pdf-pages carry the footer's small-capital t and f that the
    chapters' own clearances cover (`_meta/ligature-clearances.yml`), but their bytes differ, so the ligature-glyph check that
    `read_running_columns` runs would refuse them. Tests of what Missouri's module reads from them clear them here, beside the
    real clearances; a test of the refusal itself does not use this fixture."""
    from corpus_toolkit.pdf_ligatures import wide_glyph_uses
    from src import ingest_common
    records = ingest_common.ligature_clearances()
    for path in sorted((Path(__file__).resolve().parent / "fixtures" / "pdf-pages").glob("mo-csr-*.pdf")):
        raw = path.read_bytes()
        found = wide_glyph_uses(raw)
        if found:
            records.append({"name": f"fixture {path.name}", "date": "2026-12-11", "pdf_sha256": hashlib.sha256(raw).hexdigest(),
                            "glyphs": len(found), "uses": sum(g.uses for g in found), "evidence": "the footer's small capitals"})
    record_file = tmp_path / "ligature-clearances.yml"
    record_file.write_text(yaml.safe_dump({"clearances": records}), encoding="utf-8")
    monkeypatch.setattr(ingest_common, "CLEARANCES_PATH", record_file)
