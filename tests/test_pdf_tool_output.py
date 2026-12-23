"""Seam: every place in this repo that reads the text of a poppler tool decodes it strictly (#116 item 4). The shared
readers' own places are tested in the toolkit.

The tool writes U+FFFD itself (a ligature no font maps) as valid UTF-8, so a replacing decode was never needed to keep
that character; it could only turn bytes that are NOT valid UTF-8 into U+FFFD, which a caller's proven ligature mapping
(`restore_ligature_holes`) would then restore as if the PDF had drawn it. Output that is not UTF-8 is refused (ValueError,
so the source stays a stub)."""
import subprocess
from pathlib import Path

import pytest

from src import perkins_pdf, states
from src.ingest_common import pdf_to_text

SRC = Path(__file__).resolve().parent.parent / "src"
BAD = b"caf\xe9 allocations\n"                  # Latin-1 bytes: not UTF-8


def fake_tool(monkeypatch, stdout: bytes):
    monkeypatch.setattr(subprocess, "run",
                        lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, stdout=stdout, stderr=b""))


def dc():
    return states.modules()["district-of-columbia"]


def wi():
    return states.modules()["wisconsin"]


SEAMS = {
    "pdf_to_text": lambda: pdf_to_text(b"%PDF"),
    "layout_pages": lambda: perkins_pdf.layout_pages(b"%PDF"),
    "wisconsin raw reader": lambda: wi()._raw_pdf_lines(b"%PDF"),
    "district-of-columbia raw page": lambda: dc()._raw_page(b"%PDF", 1),
}


@pytest.mark.parametrize("seam", SEAMS)
def test_output_that_is_not_utf8_is_refused_and_never_replaced(monkeypatch, seam):
    fake_tool(monkeypatch, BAD)
    with pytest.raises(ValueError, match="not valid UTF-8"):
        SEAMS[seam]()


def test_no_committed_document_holds_a_replacement_character():
    """The readers that do not refuse U+FFFD themselves (`layout_pages` serves the readers that restore it from a proven
    mapping) must not publish one: no committed text or document may hold it."""
    root = SRC.parent
    held = [str(p.relative_to(root)) for d in ("_meta/snapshots", "statutes", "rules", "policies", "procedures", "perkins-plans",
                                               "executive-orders") if (root / d).is_dir()
            for p in sorted((root / d).rglob("*")) if p.suffix in (".txt", ".md") and "\ufffd" in p.read_text(encoding="utf-8")]
    assert held == []


def test_no_reader_of_a_poppler_tool_replaces_undecodable_bytes():
    """A source scan that can fail: no replacing decode is left in src/."""
    found = [f"{p.relative_to(SRC.parent)}:{n}" for p in sorted(SRC.rglob("*.py"))
             for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
             if "decode(" in line and ('"replace"' in line or "errors=" in line)]
    assert found == []
