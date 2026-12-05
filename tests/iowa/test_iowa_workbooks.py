"""Seam: src.states.to_text over the real workbooks Iowa publishes (the shared Excel reader, src/xlsx_reader.py), and the
documents built from them. Fixtures are the committed snapshots, bytes fetched 2026-12-05 through the corpus Fetcher; the
expected sheets and rows are copied from the published files."""
from pathlib import Path

import pytest
from corpus_toolkit.repo import parse_frontmatter

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent


def _text(sid):
    raw = (ROOT / "_meta" / "snapshots" / f"{sid}.xlsx").read_bytes()
    return states.to_text(raw, "xlsx", "procedure", jurisdiction="iowa")


WORKBOOKS = [
    ('ia-cte-approved-secondary-cip-codes', ['Introduction', 'Agriculture', 'Information Systems'], ['Agriculture, General. | 01.0000 | A program that focuses on the general principles']),
    ('ia-irc-list-by-content-area', ['Purpose', 'Agriculture', 'New for 2026-2027'], ['101 | Private Applicator | Iowa Department of Agriculture & Land Stewardship | Agriculture']),
    ('ia-irc-list-by-tier', ['Purpose', 'Tier 1', 'Tier 2', 'Tier 3', 'New for 2026-2027'], ['103 | Food Safety & Science | American Meat Science Association | Agriculture']),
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
