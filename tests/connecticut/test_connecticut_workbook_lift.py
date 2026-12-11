"""Seam: src.states.to_text over the workbook Connecticut's State Department of Education publishes (the toolkit's shared Excel reader), and the document built
from it. The fixture is the committed snapshot, the bytes the corpus Fetcher got on 2026-12-11 (HTTP 200, 179,647 bytes);
the sheets and rows below are copied from the published file, and the row count is the count of rows that hold text read
from the workbook with openpyxl itself, not with the reader under test."""
from pathlib import Path

import yaml
from corpus_toolkit.repo import parse_frontmatter

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
SID = "ct-sced-course-list"
SHEETS = ['Cluster Mappings (eff 26-27)', 'Education', 'Public Service & Safety', 'Healthcare & Human Services', 'Advanced Manufacturing', 'Construction', 'Supply Chain & Transportation', 'Digital Technology', 'Management & Entrepreneurship', 'Marketing & Sales', 'Arts, Entertainment, & Design', 'Hospitality, Events, & Tourism', 'Agriculture', 'Energy & Natural Resources', 'Financial Services']
ROWS = ['Energy and the Environment | 03012 | Energy & Natural Resources | 1 |  |  |  |  |  |  | x', 'Child Care | 19051 | Child Care courses provide']
ROW_COUNT = 1545
SHA256 = "ce7fe392e76a8db8b941f2eb51df287101afd9144920da7182caaf5a0ae2d1b7"


def _raw():
    return (ROOT / "_meta" / "snapshots" / f"{SID}.xlsx").read_bytes()


def _text():
    return states.to_text(_raw(), "xlsx", "procedure", jurisdiction="connecticut")


def test_the_snapshot_is_the_bytes_that_were_fetched():
    import hashlib
    assert hashlib.sha256(_raw()).hexdigest() == SHA256


def test_every_visible_sheet_is_read_in_workbook_order_and_each_row_that_has_text_is_one_line():
    lines = _text().splitlines()
    positions = [lines.index(s) for s in SHEETS]
    assert positions == sorted(positions)
    for row in ROWS:
        assert any(l.startswith(row) for l in lines), row
    assert sum(1 for l in lines if l.strip()) - len(SHEETS) == ROW_COUNT
    assert not any(l != l.rstrip() for l in lines)


def test_the_entry_is_a_document_now_not_a_stub_and_the_document_mirrors_the_snapshot_text():
    seed = yaml.safe_load((ROOT / "_meta" / "sources" / "connecticut.yml").read_text())["sources"]
    entry = next(e for e in seed if e["id"] == SID)
    assert not entry.get("stub") and not entry.get("stub_reason")
    docs = list(ROOT.glob(f"procedures/connecticut/{SID}.md"))
    assert len(docs) == 1
    fm, body = parse_frontmatter(docs[0])
    assert fm["source_format"] == "xlsx" and fm["content_mode"] == "verbatim"
    assert fm["retrieved"] == "2026-12-11"
    assert _text().rstrip("\n") in body


def test_source_version_is_the_edition_the_first_sheet_prints_as_printed():
    """The first sheet is named 'Cluster Mappings (eff 26-27)'; the workbook prints no other date or edition."""
    assert states.source_version(_text(), "procedure", "connecticut", "xlsx") == "eff 26-27"
    fm, _ = parse_frontmatter(ROOT / "procedures" / "connecticut" / f"{SID}.md")
    assert fm["source_version"] == "eff 26-27"
    assert fm["effective_date"] is None


def test_a_workbook_whose_first_sheet_prints_no_edition_has_no_source_version():
    assert states.source_version("Sheet One\nA | B\n", "procedure", "connecticut", "xlsx") == ""
