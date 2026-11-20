"""Seam: src.states.source_version for the SBCTC PAR Guidelines PDF, which prints its own version mark. The fixture is a
single unchanged line of the committed text snapshot: the page header line of _meta/snapshots/wa-sbctc-par-guidelines.txt
(line 42)."""
from pathlib import Path

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "washington"


def version(name):
    return states.source_version((FIX / name).read_text(), "procedure", "washington", "pdf")


def test_a_header_that_prints_effective_and_last_revision_months_is_the_source_version():
    assert version("par-guidelines-header.txt") == "Effective February 2012 / Last revision September 2026"


def test_a_procedure_that_prints_neither_has_no_version():
    assert states.source_version("Some guidance\nwith no marks\n", "procedure", "washington", "pdf") == ""


def test_the_fixture_lines_are_unchanged_snapshot_lines():
    for fixture, snap, n in (("par-guidelines-header.txt", "wa-sbctc-par-guidelines.txt", 42),):
        line = (ROOT / "_meta" / "snapshots" / snap).read_text().splitlines()[n - 1]
        assert (FIX / fixture).read_text().rstrip("\n") == line
