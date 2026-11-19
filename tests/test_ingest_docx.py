"""Seams: src.ingest.derive / docx_to_text / check for the instruments an agency publishes only as a
Word file (.docx). The reader is a copy of states-government-it's src/ingest_docx.py (see its header), and
these are the tests of it that need no state: its other fixtures belonged to Washington and California. The text is read with pandoc (JSON syntax tree, rendered here), one line per
paragraph, heading, list item and table row, cells joined by ` | `, the same shape as the Department of
Technology pages.

The fixture is real bytes fetched 2026-11-11 through the toolkit Fetcher: WaTech's Metadata Standard 187.10
(a standard with four tables, a revision history and a footnote part)."""
import os
import shutil
from pathlib import Path

import pytest

from seedutil import write_seed
from src import ingest as ing
from src import ingest_docx as docx
from src import states

FIX = Path(__file__).resolve().parent / "fixtures" / "shared"
METADATA = (FIX / "wa-metadata-standard-187-10.docx").read_bytes()

SRC = {"id": "wa-data-01-02-s", "format": "docx", "doc_type": "procedure", "jurisdiction": "washington",
       "url": "https://watech.wa.gov/sites/default/files/2023-09/187_10_MetadataStandard_Approved%252003102020.docx",
       "citation": "WaTech Standard DATA-01-02-S", "title": "Metadata Standard",
       "identity_text": "Standard 187.10 - Metadata Standard"}

# Skipped without pandoc on a developer machine only: in CI (CI=true) a missing pandoc fails these tests.
needs_pandoc = pytest.mark.skipif(shutil.which("pandoc") is None and not os.environ.get("CI"),
                                  reason="pandoc not installed")


@needs_pandoc
def test_a_word_file_is_read_as_one_line_per_paragraph_and_table_row():
    fmt, text = ing.derive(SRC, METADATA)
    assert fmt == "docx"
    lines = text.splitlines()
    assert lines[0] == "Standard 187.10 - Metadata Standard"
    assert "Purpose" in lines
    assert "Element | Description | Format/Example" in lines
    assert "March 10, 2020 | Approved by Technology Services Board" in lines
    assert lines[-1] == "APPROVING AUTHORITY: Jim Weaver, State CIO & Chair TSB"
    assert not any(l != l.rstrip() or "+--" in l for l in lines)


@needs_pandoc
def test_a_cell_with_several_paragraphs_stays_on_its_rows_line():
    _, text = ing.derive(SRC, METADATA)
    row = next(l for l in text.splitlines() if l.startswith("Title | A name given to the resource."))
    assert row.endswith("Format: Character Example: Water Rights Applications")


@needs_pandoc
def test_a_word_file_that_is_not_the_cited_instrument_is_refused():
    with pytest.raises(ValueError, match="not the cited instrument"):
        ing.derive(dict(SRC, identity_text="Standard 162.00"), METADATA)


def test_bytes_that_are_not_a_word_file_are_refused_not_guessed():
    with pytest.raises(ValueError):
        docx.docx_to_text(b"PK\x03\x04 not really a word file")


def test_an_unknown_construct_in_the_syntax_tree_is_refused(monkeypatch):
    tree = {"pandoc-api-version": [1, 23], "meta": {}, "blocks": [{"t": "Mystery", "c": []}]}
    with pytest.raises(ValueError, match="Mystery"):
        docx.render_pandoc_ast(tree)


def test_the_rendering_of_lists_notes_and_inlines():
    s = lambda w: {"t": "Str", "c": w}
    sp = {"t": "Space"}
    para = lambda *w: {"t": "Para", "c": list(w)}
    tree = {"blocks": [
        para(s("Intro"), sp, {"t": "Note", "c": [para(s("A"), sp, s("note"))]}),
        {"t": "OrderedList", "c": [[3, {"t": "LowerAlpha"}, {"t": "OneParen"}],
                                   [[para(s("first"))], [para(s("second")), {"t": "BulletList", "c": [[para(s("inner"))]]}]]]},
        {"t": "HorizontalRule"},
        para(s("Link:"), sp, {"t": "Link", "c": [["", [], []], [s("text")], ["https://x", ""]]},
             {"t": "LineBreak"}, {"t": "Image", "c": [["", [], []], [s("logo")], ["a.png", ""]]}, s("end")),
    ]}
    assert docx.render_pandoc_ast(tree) == (
        "Intro [1]\n\nc) first\nd) second\n   • inner\n\nLink: text\nend\n\n[1] A note\n")


def test_same_words_in_a_different_layout_are_the_same_text():
    assert docx.same_words("a | b\n\nc d\n", "a  |  b c\nd")
    assert not docx.same_words("a | b c", "a | b d")
    assert not docx.same_words("a b", "a b c")


# ---- ingest and --check for a Word file ---------------------------------------------------
import httpx
import yaml
from corpus_toolkit import config as config_mod
from corpus_toolkit.repo import parse_frontmatter
from corpus_toolkit.sources.fetch import Fetcher

ROOT = Path(__file__).resolve().parent.parent


def _ingested(tmp_path):
    (tmp_path / "_meta").mkdir()
    shutil.copy(ROOT / "_meta" / "corpus.yml", tmp_path / "_meta" / "corpus.yml")
    write_seed(tmp_path, [SRC])
    cfg = config_mod.load(tmp_path / "_meta" / "corpus.yml")
    handler = lambda request: httpx.Response(200, content=METADATA)
    with Fetcher(cfg, min_interval=0, transport=httpx.MockTransport(handler), sleep=lambda s: None) as f:
        ing.ingest(dict(SRC, tags=["program-approval", "level-postsecondary"], why_relevant="Metadata for open data.",
                        issuing_body="WaTech"), f, False, cfg)
    return cfg


@needs_pandoc
def test_a_word_file_is_ingested_with_the_word_file_as_snapshot_and_says_how_it_was_read(tmp_path):
    cfg = _ingested(tmp_path)
    fm, body = parse_frontmatter(ing.doc_path(SRC, cfg))
    assert fm["source_format"] == "docx" and fm["content_mode"] == "verbatim"
    assert fm["effective_date"] is None
    assert "pandoc" in fm["conversion_notes"] and "headers and footers" in fm["conversion_notes"]
    assert (cfg.snapshot_dir / "wa-data-01-02-s.docx").read_bytes() == METADATA
    assert "OCR" not in fm["conversion_notes"]


@needs_pandoc
def test_check_passes_when_another_pandoc_lays_the_same_words_out_differently(tmp_path, monkeypatch):
    cfg = _ingested(tmp_path)
    src = dict(SRC, tags=["program-approval", "level-postsecondary"], why_relevant="Metadata for open data.", issuing_body="WaTech")
    assert ing.check([src], cfg) == []
    real = docx.docx_to_text
    monkeypatch.setattr(states, "docx_to_text", lambda raw: " ".join(real(raw).split("\n")) + "\n")
    assert ing.check([src], cfg) == []


@needs_pandoc
def test_check_fails_when_one_word_of_the_committed_text_differs(tmp_path):
    cfg = _ingested(tmp_path)
    src = dict(SRC, tags=["program-approval", "level-postsecondary"], why_relevant="Metadata for open data.", issuing_body="WaTech")
    txt = cfg.snapshot_dir / "wa-data-01-02-s.txt"
    txt.write_text(txt.read_text().replace("Approved by Technology", "Rejected by Technology", 1))
    assert any("wa-data-01-02-s" in m and ".txt" in m for m in ing.check([src], cfg))


def test_without_pandoc_the_word_file_is_refused_with_the_remedy(monkeypatch):
    monkeypatch.setenv("PATH", "")
    with pytest.raises(ValueError, match="pandoc is not installed"):
        docx.docx_to_text(METADATA)


# ---- the date a Word file prints, when it prints no effective date ------------------------------------
# Two layouts, lines as `docx_to_text` renders them from real files (fetched 2026-11-11): the cover of
# WaTech's DES clauses and the revision history of Oregon's Attachment A.

def test_a_cover_that_says_dated_is_a_source_version_never_an_effective_date():
    cover = "Generative AI Contract Clauses\nfor\nIT Procurement Contracts\nfor\nWashington State Agencies\n\nDated April 1, 2025\n"
    assert ing.source_version(cover, "policy", "washington", "docx") == "Dated April 1, 2025"
    assert ing.effective_date(cover, "policy", "washington") is None


def test_a_revision_history_table_gives_its_last_row_as_the_source_version():
    text = ("Revision History\n\nVersion | Date | Change Log\n1.0 | June 12, 2026 | Initial version\n\nOverview\n")
    assert ing.source_version(text, "policy", "oregon", "docx") == "Version 1.0, June 12, 2026"
    two = text.replace("Initial version\n", "Initial version\n1.1 | July 2, 2026 | Fix\n")
    assert ing.source_version(two, "policy", "oregon", "docx") == "Version 1.1, July 2, 2026"


def test_text_with_no_printed_date_keeps_an_empty_source_version():
    assert ing.source_version("Policy\n\nA paragraph about revision history.\n", "policy", "oregon", "docx") == ""


def test_a_revision_table_on_a_web_page_or_pdf_is_not_read_as_its_version():
    text = "Revision History\n\nVersion | Date | Change Log\n1.0 | June 12, 2026 | Initial version\n"
    assert ing.source_version(text, "policy", "california", "html") == ""
    assert ing.source_version(text, "policy", "oregon", "pdf") == ""
