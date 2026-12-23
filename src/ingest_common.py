"""Helpers every state's ingester shares: bytes to text for PDFs, the date patterns, and the paths and
configuration. Nothing here is one state's: a state's cleanup (its HTML, its section cuts, its identity
checks) lives in `src/states/<state>.py`. Adapted from OregonAI/states-government-it `src/ingest_common.py`
with its Oregon and California page readers and its DAS policy-number pattern left out."""
from __future__ import annotations

import re
from pathlib import Path

from corpus_toolkit import config as config_mod
from corpus_toolkit.pdf_ligatures import load_clearances
from corpus_toolkit.pdf_to_text import LIGATURES as _LIGATURES, MIN_PDF_WORDS, restore_ligature_holes, tool_text  # noqa: F401 (the state modules import these from here)
from corpus_toolkit.pdf_to_text import pdf_to_text as toolkit_pdf_to_text


ROOT = Path(__file__).resolve().parent.parent


CONFIG = config_mod.load(ROOT / "_meta" / "corpus.yml")


# Snapshots put back from git history on 2026-12-05 that became documents: id -> (commit that added the file, raw sha256,
# day it was fetched). The one place these facts are kept for the documents' conversion notes.
RESTORED_SNAPSHOTS = {
    "ma-603-cmr-4": ("cfaf30a", "a94a317624a7c8ea9fa6410f00a1e9ea0c61624eb10299b5cf8466a5a661d5f3", "2026-12-04"),
    "mi-eo-2007-04": ("1b68200", "71a5dfc9f484a4798e8222148ea98a2b1c92d14c9dc2e45c6b375f364216d11f", "2026-12-04"),
    "mo-irc-guidance-2026-27": ("0a393b8", "58728e4125b7a17781d2ba56653aeb9593641938f08c1c85084b549df9a991b7", "2026-12-04"),
    "mo-irc-guidance-previous": ("0a393b8", "d923e1ad31df13b310d6f663295682e942ff949e655b8b77e8519d716d0bf2f1", "2026-12-04"),
    "sc-scde-perkins-v-nontraditional-programs": ("7f6dcb1", "78c14342fb6c13347766e68bf4266bf4c30cef4c9cbae7780f161a6afd9a59d9", "2026-12-04"),
    "oh-perkins-plan-d": ("767466a", "221c78e886e2d8d8793a3e45d0175096f7a973271d817c7e00eeffdf3d7e99d7", "2026-12-04"),     # lifted 2026-12-12 (#97)
    "pa-perkins-plan-b": ("5efc9c7", "3741fc02aa8c8b8ccff4d754541db8a3f384c77488c881c03b7972c45f2f8726", "2026-12-04"),     # lifted 2026-12-12 (#97)
}


def restored_note(sid: str) -> str:
    """The sentence a document carries when its snapshot was put back from git history (owner decision 2026-12-05)
    instead of being fetched again: where the bytes came from and when they were really fetched."""
    if sid not in RESTORED_SNAPSHOTS:
        return ""
    commit, sha256, fetched = RESTORED_SNAPSHOTS[sid]
    return (f" The snapshot was restored from git history on 2026-12-05, commit {commit}, sha256 {sha256}, "
            f"originally fetched {fetched}; the bytes are those of the original fetch and were not requested again.")


# ---- bytes to text: PDF, Word and HTML in the toolkit; each state's cleanup in its module ----

# What this corpus examined and cleared for the toolkit's ligature-glyph check (`corpus_toolkit.pdf_ligatures`). The toolkit reads
# no record of its own, so every reader here that runs the check passes these.
CLEARANCES_PATH = ROOT / "_meta" / "ligature-clearances.yml"


def ligature_clearances() -> list[dict]:
    """The recorded clearances, read on every call. No record file means none, and the check then refuses what they cleared."""
    return load_clearances(CLEARANCES_PATH)


def pdf_to_text(raw: bytes, no_text_pages=(), ligature_holes: dict[str, str] | None = None,
                ligature_glyphs: dict[tuple[str, int], dict[int, int]] | None = None) -> str:
    """The toolkit's PDF reader (`corpus_toolkit.pdf_to_text`, which documents the arguments and the refusals) with this corpus's
    recorded clearances."""
    return toolkit_pdf_to_text(raw, no_text_pages, ligature_holes, ligature_glyphs, ligature_clearances())


# ---- what the page itself states --------------------------------------------------------

_MONTHS = ("January|February|March|April|May|June|July|August|September|October|November|"
           "December")


_LONG_DATE = re.compile(rf"\b({_MONTHS})\s+(\d{{1,2}}),\s+(\d{{4}})\b")


_US_DATE = re.compile(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b")   # 1/1/2010 or 01-01-2010


_EFFECTIVE_LABEL = re.compile(r"effective\s+date|\beffective\s*:", flags=re.I)


_DATED = re.compile(rf"^Dated\s+((?:{_MONTHS})\s+\d{{1,2}},\s+\d{{4}})\s*$", flags=re.M)


_LAST_REVIEW = re.compile(rf"^Last Review Date \| ((?:{_MONTHS})\s+\d{{4}})\s*$", flags=re.M)


_REVISION_ROW = re.compile(rf"^([^|\n]+?) \| ((?:{_MONTHS})\s+(?:\d{{1,2}},\s+)?\d{{4}})(?: \|.*)?$")


def _printed_version(text: str) -> str:
    """The date a Word file prints about itself where it prints no effective date: a front-table
    `Last Review Date | July 2024` row, a cover line `Dated April 1, 2025`, or the last row of a
    `Revision History` table headed `Version | Date`. Transcribed as printed; empty when none is."""
    if m := _LAST_REVIEW.search(text):
        return f"Last Review Date: {m.group(1)}"
    if m := _DATED.search(text):
        return f"Dated {m.group(1)}"
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.strip().casefold() == "revision history":
            head = next((n for n in range(i + 1, min(i + 4, len(lines))) if lines[n].strip()), None)
            if head is None or not re.match(r"Version \| Date\b", lines[head]):
                continue
            rows = []
            for row in lines[head + 1:]:
                if not row.strip():
                    break
                if m := _REVISION_ROW.match(row):
                    rows.append(m.groups())
            if rows:
                return f"Version {rows[-1][0].strip()}, {rows[-1][1]}"
    return ""


def _squash(s: str) -> str:
    """Whitespace, case and typographic apostrophes/dashes normalised, for phrase matching."""
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u2013", "-").replace("\u2014", "-")
    return " ".join(s.split()).casefold()
