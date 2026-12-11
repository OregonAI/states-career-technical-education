"""Seam: src.states.to_text over the workbook the Texas Higher Education Coordinating Board publishes (the toolkit's shared Excel reader), and the document built
from it. The fixture is the committed snapshot, the bytes the corpus Fetcher got on 2026-12-11 (HTTP 200, 33,537 bytes);
the sheets and rows below are copied from the published file, and the row count is the count of rows that hold text read
from the workbook with openpyxl itself, not with the reader under test."""
from pathlib import Path

import yaml
from corpus_toolkit.repo import parse_frontmatter

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
SID = "tx-thecb-wfp-eligible-occupations"
SHEETS = ['WFP Eligible Occupations and Pr']
ROWS = ['SOC Code | SOC Name | CIP Code | CIP Name', '15-1232 | Computer User Support Specialists | 010102 | Agribusiness/Agricultural Business Operations', '13-2082 | Tax Preparers | 521601 | Taxation']
ROW_COUNT = 364
SHA256 = "43938b95bc245f1c799f9547b3433ab22572fbefe4842895aaf3503b3cebac87"


def _raw():
    return (ROOT / "_meta" / "snapshots" / f"{SID}.xlsx").read_bytes()


def _text():
    return states.to_text(_raw(), "xlsx", "procedure", jurisdiction="texas")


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
    seed = yaml.safe_load((ROOT / "_meta" / "sources" / "texas.yml").read_text())["sources"]
    entry = next(e for e in seed if e["id"] == SID)
    assert not entry.get("stub") and not entry.get("stub_reason")
    docs = list(ROOT.glob(f"procedures/texas/{SID}.md"))
    assert len(docs) == 1
    fm, body = parse_frontmatter(docs[0])
    assert fm["source_format"] == "xlsx" and fm["content_mode"] == "verbatim"
    assert fm["retrieved"] == "2026-12-11"
    assert _text().rstrip("\n") in body


def test_the_workbook_and_the_guidelines_that_hold_the_same_363_pairs_link_each_other_and_a_curator_note_puts_it_to_the_owner():
    """Checked pair by pair on 2026-12-11: the 363 SOC/CIP pairs of the workbook equal the 363 of Appendix B of
    tx-thecb-wfp-guidelines, nothing missing on either side (docs/spec.md, Perkins plans, rule 6)."""
    other = "tx-thecb-wfp-guidelines"
    fm, body = parse_frontmatter(ROOT / "procedures" / "texas" / f"{SID}.md")
    assert fm["relationships"]["related"] == [other]
    gfm, _ = parse_frontmatter(ROOT / "procedures" / "texas" / f"{other}.md")
    assert gfm["relationships"]["related"] == [SID]
    notes = body.split("## Curator notes", 1)[1]
    assert "363 SOC/CIP pairs" in notes and "Appendix B of tx-thecb-wfp-guidelines" in notes
    assert "put to the owner" in notes
