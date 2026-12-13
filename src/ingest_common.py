"""Helpers every state's ingester shares: bytes to text for PDFs, the date patterns, and the paths and
configuration. Nothing here is one state's: a state's cleanup (its HTML, its section cuts, its identity
checks) lives in `src/states/<state>.py`. Adapted from OregonAI/states-government-it `src/ingest_common.py`
with its Oregon and California page readers and its DAS policy-number pattern left out."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from corpus_toolkit import config as config_mod


ROOT = Path(__file__).resolve().parent.parent


CONFIG = config_mod.load(ROOT / "_meta" / "corpus.yml")


MIN_PDF_WORDS = 30   # below this a PDF is a scan (or an image-only page), not a text document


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


# ---- bytes to text: PDF here, Word in the toolkit, HTML in each state --------------------

# pdftotext emits a typographic ligature glyph where a PDF used one ("conﬁgured"). It is the
# same letters, but keyword search cannot match "conﬁgured" against "configured".
_LIGATURES = {"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi",
              "\ufb04": "ffl", "\ufb05": "st", "\ufb06": "st"}


def restore_ligature_holes(text: str, holes: dict[str, str] | None = None) -> str:
    """`text` with each word of `holes` (a word with U+FFFD in it, to the word it is) written as the word it is, then a
    refusal if any U+FFFD is left. A font with no Unicode mapping for a ligature glyph (`ti`, `ft`) makes pdftotext write the
    replacement character ("alloca\ufffdons"); a text with one is not the instrument's words, so the source becomes a stub
    unless the caller has PROVEN what each hole is from the PDF itself (the same word printed intact elsewhere, the glyph's
    shape) and passes it here. A word is replaced only as a whole word, so "a\ufffder" never reaches inside "ma\ufffder"."""
    for hole, word in (holes or {}).items():
        if "\ufffd" not in hole or "\ufffd" in word:
            raise ValueError(f"a ligature mapping must map a word holding U+FFFD to a word without it, not {hole!r}: {word!r}")
        text = re.sub(rf"(?<![^\W\d_]){re.escape(hole)}(?![^\W\d_])", lambda _: word, text)
    if "\ufffd" in text:
        at = text.index("\ufffd")
        raise ValueError(f"the PDF's text layer has a character no font maps (U+FFFD, a lost ligature) near "
                         f"{text[max(0, at - 20):at + 20]!r}: what it stands for is not proven, make the entry a stub")
    return text


def tool_text(stdout: bytes, tool: str) -> str:
    """What a poppler tool (`pdftotext`, `pdftohtml`) printed, as text. Strict: the tools write UTF-8, and write U+FFFD
    themselves (a ligature no font maps) as valid UTF-8, which this keeps for the callers' own refusal or proven mapping
    (`restore_ligature_holes`). Bytes that are NOT UTF-8 are refused (ValueError, so the source stays a stub), never turned
    into U+FFFD, where a mapping that names U+FFFD words would restore them as if the PDF had drawn them."""
    try:
        return stdout.decode("utf-8")
    except UnicodeDecodeError as e:
        raise ValueError(f"{tool} wrote bytes that are not valid UTF-8 (byte 0x{stdout[e.start]:02x} at offset {e.start}): "
                         "its text cannot be read as the PDF's words, make the entry a stub") from None


def pdf_to_text(raw: bytes, no_text_pages=(), ligature_holes: dict[str, str] | None = None,
                ligature_glyphs: dict[tuple[str, int], dict[int, int]] | None = None) -> str:
    """`pdftotext -layout`, as the drift detector reads PDFs, with form feeds and trailing
    space removed and ligature glyphs written as their letters. Page headers, footers and
    column layout are kept: removing furniture per document would be editing the instrument.
    A page with no words (a scanned page) makes the whole PDF a refusal, because the text
    would silently lack that page; only pages the seed entry lists in `no_text_pages` (a
    figure, a blank page or a scanned form it has looked at) are let through, and a listed page
    that does have text is refused too, so the list stays true. A text with a replacement character (U+FFFD: a ligature
    the font does not map) is refused unless `ligature_holes` names every such word, see `restore_ligature_holes`. A PDF that draws a
    glyph its font reads as one letter (t f i l h) yet sets about two letters wide (the "tt" of "Commitee") is refused too, unless
    `ligature_glyphs` carries the caller's proof of that glyph or a clearance is recorded for the file, see `pdf_ligatures`; the
    proof only lets the PDF be read: the caller rewrites the words it proved."""
    text = tool_text(subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True,
                          check=True).stdout, "pdftotext")
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()
    empty = [n for n, page in enumerate(pages, 1) if not page.split()]
    listed = sorted(set(no_text_pages))
    if [n for n in empty if n not in listed]:
        raise ValueError(f"PDF page(s) {', '.join(str(n) for n in empty if n not in listed)} "
                         f"have no text layer (a scan): needs OCR, make the entry a stub, or list the "
                         f"page as no_text_pages if it is a figure or blank")
    if [n for n in listed if n not in empty]:
        raise ValueError(f"seed entry lists page(s) {', '.join(str(n) for n in listed if n not in empty)} "
                         f"as no_text_pages but the PDF has text there")
    text = text.translate(str.maketrans(_LIGATURES))
    from src.pdf_pages import repair_pages        # doubled layers and two-panel pages are rewritten, see its docstring
    pages = repair_pages(raw, [p.translate(str.maketrans(_LIGATURES)) for p in pages])
    text = "\f".join(pages)
    text = "\n".join(line.rstrip() for line in text.replace("\f", "\n").split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text).strip("\n") + "\n"
    text = restore_ligature_holes(text, ligature_holes)
    from src.pdf_ligatures import check_ligature_glyphs
    check_ligature_glyphs(raw, ligature_glyphs)
    if len(text.split()) < MIN_PDF_WORDS:
        raise ValueError("PDF has no text layer (a scan): needs OCR, make the entry a stub")
    return text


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
