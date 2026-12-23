"""Seam: `corpus_toolkit.pdf_ligatures.check_ligature_glyphs` over every PDF snapshot the repo holds.

A held PDF that draws a wide single-letter glyph must be accounted for: proven by the module that reads it (the District of
Columbia plan's "tt" glyph), cleared by a record in `_meta/ligature-clearances.yml`, or the PDF of a stub. This is what makes
the readers' refusal a property of the whole corpus: a PDF added later that the check flags fails here until it is proven or
cleared, and a clearance whose file or counts no longer match fails here too, so a record cannot go stale unseen."""
import hashlib
import importlib
from pathlib import Path

import yaml

import pdfsynth as syn
from corpus_toolkit import pdf_ligatures
from src.ingest_common import ligature_clearances

ROOT = Path(__file__).resolve().parent.parent
DC = importlib.import_module("src.states.district-of-columbia")
NY = importlib.import_module("src.states.new-york")


def stub_ids() -> set[str]:
    out = set()
    for path in (ROOT / "_meta" / "sources").glob("*.yml"):
        out |= {s["id"] for s in yaml.safe_load(path.read_text(encoding="utf-8"))["sources"] if s.get("stub")}
    return out


def unaccounted(snapshots: Path, clearances: list[dict]) -> list[str]:
    """The snapshot names whose PDF the check refuses, one per distinct file, leaving out the glyphs the District of Columbia plan
    and New York's allocations table prove and the stubs."""
    seen, out = set(), []
    stubs = stub_ids()
    for path in sorted(snapshots.glob("*.pdf")):
        raw = path.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        if sha in seen:
            continue
        seen.add(sha)
        try:
            proven = (DC.LIGATURE_GLYPHS if path.stem.startswith("dc-perkins-plan")
                      else NY.LIGATURE_GLYPHS if path.stem == "ny-perkins-allocations-2026-27" else None)
            pdf_ligatures.check_ligature_glyphs(raw, proven=proven, clearances=clearances)
        except ValueError:
            if path.stem not in stubs:
                out.append(path.name)
    return out


def test_every_held_pdf_is_proven_cleared_or_a_stub():
    assert unaccounted(ROOT / "_meta" / "snapshots", ligature_clearances()) == []


def test_without_the_clearances_the_check_refuses_the_three_files_they_clear(tmp_path):
    for sid in ("hi-har-8-54-9-6", "id-eo-2026-05", "ak-cte-plan-2018-addendum"):
        (tmp_path / f"{sid}.pdf").write_bytes((ROOT / "_meta" / "snapshots" / f"{sid}.pdf").read_bytes())
    assert unaccounted(tmp_path, []) == ["ak-cte-plan-2018-addendum.pdf", "hi-har-8-54-9-6.pdf", "id-eo-2026-05.pdf"]
    assert unaccounted(tmp_path, ligature_clearances()) == []


def test_a_pdf_added_with_a_wide_glyph_is_not_accounted_for(tmp_path):
    font = syn.type0_font("AAAAAA+Calibri", {1: 335, 2: 634}, {1: "t", 2: "t"})
    (tmp_path / "xx-new.pdf").write_bytes(syn.pdf([({"F1": font}, "BT /F1 12 Tf " + syn.hexstr(1, 1, 2) + " Tj ET")]))
    assert unaccounted(tmp_path, []) == ["xx-new.pdf"]


def test_every_clearance_matches_a_held_file_and_what_the_check_finds_in_it_now():
    for rec in ligature_clearances():
        for sid in rec["snapshots"]:
            raw = (ROOT / "_meta" / "snapshots" / f"{sid}.pdf").read_bytes()
            assert hashlib.sha256(raw).hexdigest() == rec["pdf_sha256"], rec["name"]
            found = pdf_ligatures.wide_glyph_uses(raw)
            assert (len(found), sum(g.uses for g in found)) == (rec["glyphs"], rec["uses"]), rec["name"]


def test_the_dc_plan_and_the_ny_allocations_table_are_proven_by_their_modules():
    plan = (ROOT / "_meta" / "snapshots" / "dc-perkins-plan-b.pdf").read_bytes()
    pdf_ligatures.check_ligature_glyphs(plan, proven=DC.LIGATURE_GLYPHS, clearances=[])
    ny = (ROOT / "_meta" / "snapshots" / "ny-perkins-allocations-2026-27.pdf").read_bytes()
    assert sorted(g.uses for g in pdf_ligatures.wide_glyph_uses(ny)) == [2, 21]
    pdf_ligatures.check_ligature_glyphs(ny, proven=NY.LIGATURE_GLYPHS, clearances=[])


def test_the_ny_allocations_table_is_found_in_both_faces_all_23_uses():
    """BHSQCW+Calibri-Bold draws its "tt" glyph (0x01A9) 21 times and its plain "t" (0x019A) 13 times, SJETGO+Calibri 2:
    the reference is the narrowest code drawn, so the ligature is found however often it is drawn."""
    ny = (ROOT / "_meta" / "snapshots" / "ny-perkins-allocations-2026-27.pdf").read_bytes()
    assert sorted((g.font, g.code, g.uses) for g in pdf_ligatures.wide_glyph_uses(ny)) == [
        ("BHSQCW+Calibri-Bold", 0x01A9, 21), ("SJETGO+Calibri", 0x01A9, 2)]


def test_the_hawaii_har_pdf_is_flagged_and_cleared_as_a_scan_with_recognised_text():
    """A ClearScan scan (Courier New subsets, one code and width per recognised glyph): under the narrowest-drawn reference the rule
    finds 22 glyphs and 22,917 uses, ordinary letters 0.95 to 1.04 times the font's median advance. The clearance is the supervisor's
    ruling, put to the owner; it also records the one word garbled under a date stamp (page 16, outside the held document)."""
    raw = (ROOT / "_meta" / "snapshots" / "hi-har-8-54-9-6.pdf").read_bytes()
    found = pdf_ligatures.wide_glyph_uses(raw)
    assert (len(found), sum(g.uses for g in found)) == (22, 22917)
    assert max(g.width for g in found) == 598
    [rec] = [r for r in ligature_clearances() if "hi-har" in r["name"]]
    assert rec["snapshots"] == ["hi-har-8-54-9-6"] and "ClearScan" in rec["evidence"] and "scan" in rec["evidence"]
