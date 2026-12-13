"""Seam: the committed snapshot texts and documents. A table row whose first cell is empty starts at its pipe
(`| b`), as the shared HTML reader and the toolkit's Word and Excel readers write it (corpus-toolkit#251, v1.40.2).
A line of spaces then a pipe is a stale text. `ingest --check` accepts a Word text that differs only in
whitespace, so this test is what catches one."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = ("statutes", "rules", "policies", "procedures", "perkins-plans", "executive-orders")
INDENTED = re.compile(r"^ +\|", re.M)

# Not a stale row; each is named so a new one cannot hide here.
KEPT = {
    # pdftotext -layout prints these page-number lines indented, in the PDF's own layout
    "la-perkins-plan-app-f",
    # Pennsylvania's block c is a stub restored from history in the #97 work, not re-derived (a stub has no document)
    "pa-perkins-plan-c",
    # Held for the owner: re-deriving changes the crosswalk's content-hash pin (or-perkins-plan-app-h) or sits in the
    # same pilot state (or-wbl-handbook); see changelog.d/table-row-leading-space-116.md
    "or-perkins-plan-app-h",
    "or-wbl-handbook",
}


def _stale(paths):
    return sorted(p.stem for p in paths if INDENTED.search(p.read_text(encoding="utf-8")) and p.stem not in KEPT)


def test_no_snapshot_text_has_a_row_that_starts_with_spaces_before_its_pipe():
    assert _stale((ROOT / "_meta" / "snapshots").glob("*.txt")) == []


def test_no_document_has_a_row_that_starts_with_spaces_before_its_pipe():
    docs = [p for f in FOLDERS for p in (ROOT / f).rglob("*.md")]
    assert docs
    assert _stale(docs) == []
