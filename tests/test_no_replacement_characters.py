"""No committed document or snapshot text holds U+FFFD (#103 review S3).

The corpus mirrors verbatim; a replacement character is a glyph the reader could not map, not a word of the instrument. The HTML
reader refuses undecodable bytes and the shared PDF reader refuses a text layer with U+FFFD unless the caller proved what it
stands for (`ingest_common.restore_ligature_holes`), so none reaches a file."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = ("statutes", "rules", "executive-orders", "policies", "perkins-plans", "procedures")


def test_no_document_and_no_snapshot_text_holds_a_replacement_character():
    files = [p for f in FOLDERS for p in (ROOT / f).rglob("*.md")] + list((ROOT / "_meta" / "snapshots").glob("*.txt"))
    assert files
    assert [str(p.relative_to(ROOT)) for p in files if "�" in p.read_text(encoding="utf-8")] == []
