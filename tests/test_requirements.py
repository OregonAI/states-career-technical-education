"""Seam: requirements.txt, the one place the toolkit pin lives (the CI jobs that import src.ingest install it)."""
import re
from pathlib import Path

import corpus_toolkit  # noqa: F401  (the venv under test)
from importlib.metadata import version

ROOT = Path(__file__).resolve().parent.parent


def _lines():
    return [l.strip() for l in (ROOT / "requirements.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]


def test_the_toolkit_pin_names_the_installed_release_with_the_reader_extras():
    pins = [l for l in _lines() if l.startswith("corpus-toolkit")]
    assert len(pins) == 1
    m = re.fullmatch(r"corpus-toolkit\[([a-z,]+)\] @ git\+https://github\.com/OregonAI/corpus-toolkit@v(\S+)", pins[0])
    assert m, pins[0]
    assert {"mcp", "semantic", "xlsx", "pdf"} <= set(m.group(1).split(","))
    assert m.group(2) == version("corpus-toolkit")


def test_openpyxl_and_pypdf_come_from_the_toolkits_extras_not_a_pin_of_this_repo():
    assert not [l for l in _lines() if l.lower().startswith(("openpyxl", "pypdf"))]


def test_this_repo_does_not_lock_its_dependency_tree_so_et_xmlfile_comes_in_unpinned_with_openpyxl():
    assert not [l for l in _lines() if l.lower().startswith("et_xmlfile")]
