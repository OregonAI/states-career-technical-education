"""Seam: src.states.to_text over the workbook the Illinois State Board of Education publishes (the toolkit's shared Excel reader), and the document built
from it. The fixture is the committed snapshot, the bytes the corpus Fetcher got on 2026-12-11 (HTTP 200, 66,949 bytes);
the sheets and rows below are copied from the published file, and the row count is the count of rows that hold text read
from the workbook with openpyxl itself, not with the reader under test."""
from pathlib import Path

import yaml
from corpus_toolkit.repo import parse_frontmatter

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
SID = "il-isbe-irc-list-xlsx"
SHEETS = ['Introduction', 'Career Cluster Info', 'Not Specified', 'Information Technology', 'Manufacturing, Engineering, Tec', 'Health Sciences Technology', 'Human & Public Services', 'Finance & Business Services', 'Agriculture, Foods, Nat Resourc', 'Arts & Communications']
ROWS = ['Industry Recognized Credentials Running List', 'Stukent Social Media Marketing Certification by AMA | AC']
ROW_COUNT = 821
SHA256 = "00a5365dbe938169df77beed92dc14c6d7d194afbaed2dc2adbe1e4f53372031"


def _raw():
    return (ROOT / "_meta" / "snapshots" / f"{SID}.xlsx").read_bytes()


def _text():
    return states.to_text(_raw(), "xlsx", "procedure", jurisdiction="illinois")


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
    seed = yaml.safe_load((ROOT / "_meta" / "sources" / "illinois.yml").read_text())["sources"]
    entry = next(e for e in seed if e["id"] == SID)
    assert not entry.get("stub") and not entry.get("stub_reason")
    docs = list(ROOT.glob(f"procedures/illinois/{SID}.md"))
    assert len(docs) == 1
    fm, body = parse_frontmatter(docs[0])
    assert fm["source_format"] == "xlsx" and fm["content_mode"] == "verbatim"
    assert fm["retrieved"] == "2026-12-11"
    assert _text().rstrip("\n") in body


def test_the_fragment_records_the_four_credential_names_that_changed_since_the_2026_12_04_fetch():
    """Read from the two byte copies (12-04 sha256 1fe7f4d7..., 12-11 the snapshot) with openpyxl: four rows of the
    Agriculture, Foods, Nat Resources sheet differ; docProps modified moved to 2026-12-10."""
    text = (ROOT / "changelog.d" / "illinois-irc-list-lift.md").read_text()
    assert "were not kept" not in text
    assert "re-saved the workbook on 2026-12-10" in text
    for name in ("AMSA Food Safety and Science", "BASF Plant Science", "Ducks Unlimited Ecology Conservation & Manage Cert",
                 "Elanco Animal Medical Application Certification", "Elanco Veterinary Medical Applications Certification"):
        assert name in text, name
    for new in ("AMSA Food Safety and Science Certification", "BASF Plant Science Certification",
                "Ducks Unlimited Ecology Conservation & Manage Certification"):
        assert new in _text()
