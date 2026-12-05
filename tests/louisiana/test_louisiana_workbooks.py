"""Seam: src.states.to_text over the real workbooks Louisiana publishes (the shared Excel reader, src/xlsx_reader.py), and the
documents built from them. Fixtures are the committed snapshots, bytes fetched 2026-12-05 through the corpus Fetcher; the
expected sheets and rows are copied from the published files."""
from pathlib import Path

import pytest
from corpus_toolkit.repo import parse_frontmatter

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent


def _text(sid):
    raw = (ROOT / "_meta" / "snapshots" / f"{sid}.xlsx").read_bytes()
    return states.to_text(raw, "xlsx", "procedure", jurisdiction="louisiana")


WORKBOOKS = [
    ('la-wic-ibc-state-focus-list', ['State Focus List', 'LDOE Bundles'], ['Adobe Certiport/Pearson Vue | Adobe Certified Professional | Information | 27-1024 | NAICS 51']),
]


@pytest.mark.parametrize("sid,sheets,rows", WORKBOOKS)
def test_the_workbook_is_read_as_its_visible_sheets_in_order_with_its_rows(sid, sheets, rows):
    lines = _text(sid).splitlines()
    positions = [lines.index(s) for s in sheets]
    assert positions == sorted(positions)
    for row in rows:
        assert any(l.startswith(row) or l == row for l in lines), row
    assert not any(l != l.rstrip() for l in lines)


@pytest.mark.parametrize("sid,sheets,rows", WORKBOOKS)
def test_the_document_is_a_verbatim_xlsx_mirror_of_the_snapshot_text(sid, sheets, rows):
    docs = list(ROOT.glob(f"procedures/*/{sid}.md"))
    assert len(docs) == 1
    fm, body = parse_frontmatter(docs[0])
    assert fm["source_format"] == "xlsx" and fm["content_mode"] == "verbatim"
    assert _text(sid).rstrip("\n") in body
