#!/usr/bin/env python3
"""The ingester for this corpus: official state sources in, documents at <type>/<state>/<id>.md out.
Adapted from OregonAI/states-government-it `src/ingest.py`, without its OCR path (no scanned source is
seeded yet: add `src/ingest_ocr.py` and its wiring test-first when one is).

  python3 src/ingest.py                    # every seed entry (all states) that is not a stub or watch-only
  python3 src/ingest.py --state washington # one state
  python3 src/ingest.py --refetch          # ignore cached snapshots
  python3 src/ingest.py --limit 3          # first three, while shaping it
  python3 src/ingest.py --check            # offline: committed text and documents are current

Built from the toolkit's ingest primitives (corpus-toolkit ADR-0016): `Fetcher` fetches with
the toolkit's honest User-Agent and per-host rate limit, `record_snapshot` writes the
snapshot, both hashes and the drift baseline, `write_document` validates before it writes.
This file is the shared flow: which entries (the seed list), the document and its notes, `--check`.
How bytes become text, and what a state's pages print, is each state's module in `src/states/`
(discovered by name, see its `__init__`); PDFs are shared (`ingest_common`), Word files and Excel workbooks are the toolkit's
(`corpus_toolkit.docx_to_text`, `corpus_toolkit.xlsx_to_text`).

A refusal, a scan with no text layer, or a page that is not the cited instrument is reported
and the entry is skipped: the seed entry is then marked a stub by hand, with the reason.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # `python3 src/ingest.py` finds `src.*`

from corpus_toolkit import config as config_mod
from corpus_toolkit.documents import DocumentError, write_document
from corpus_toolkit.repo import content_hash, parse_frontmatter
from corpus_toolkit.sources.fetch import UNSUPPORTED, FetchError, Fetcher, sniff
from corpus_toolkit.sources.snapshots import record_snapshot, retrieved_date

from src import perkins_links, states
from corpus_toolkit.html_reader import UndecodableBytes
from src.ingest_common import CONFIG, ROOT, _printed_version
from corpus_toolkit.docx_to_text import same_words
from src.states import check_identity, effective_date, source_version, to_text

# ---- the document -----------------------------------------------------------------------

def doc_path(src: dict, config=CONFIG) -> Path:
    root = config.expected_root_for(src["doc_type"])
    if root is None:
        raise ValueError(f"{src['id']}: no content root for doc_type {src['doc_type']!r}")
    return config.root / root.path / src["jurisdiction"] / f"{src['id']}.md"


def conversion_notes(src: dict, fmt: str, text: str) -> str:
    notes = _conversion_notes(src, fmt, text)
    state = src["jurisdiction"]
    if h := states.hook(state, "extra_notes"):
        notes += h(src, fmt, text, effective_date(text, src["doc_type"], state),
                   source_version(text, src["doc_type"], state, fmt))
    if fmt == "docx" and _printed_version(text) and source_version(text, src["doc_type"], src["jurisdiction"], fmt) == _printed_version(text):
        notes += (" source_version is the date the Word file prints about itself, as printed (a review date, a "
                  "cover date or the last row of its revision history); it prints no effective date.")
    return notes


def _hidden_skipped(text: str) -> str:
    """The notes sentence on hidden rows and columns, with the count the reader wrote at the end of the text."""
    from corpus_toolkit.xlsx_to_text import HIDDEN_SKIPPED_PREFIX
    for line in reversed(text.splitlines()):
        if line.startswith(HIDDEN_SKIPPED_PREFIX):
            rows, cols = (int(x.split()[0]) for x in line[len(HIDDEN_SKIPPED_PREFIX):].split(", "))
            return (f"{rows} hidden row{'' if rows == 1 else 's'} and {cols} hidden column{'' if cols == 1 else 's'} "
                    f"held text and were not mirrored (the last line of the text counts them).")
    return "No hidden row or column held text."


def _conversion_notes(src: dict, fmt: str, text: str) -> str:
    if fmt == "docx":
        return ("Text extracted from the Word file (.docx) with pandoc's docx reader, tracked changes accepted "
                "and the result rendered one line per paragraph, heading, list item and table row (a table "
                "row's cells are joined by ' | '; list markers are written out as the file numbers them, bullets "
                "as a bullet character; footnotes follow the text as [n]). Text boxes (such as a cover-page "
                "title) are read once, after the paragraph that holds them, and a title in the file's Title "
                "style is read as a line. Running headers and footers and pictures are not read. Headings "
                "carry no markup.")
    if fmt == "xlsx":
        return ("Text read from the Excel workbook (.xlsx) with openpyxl (the toolkit's corpus_toolkit.xlsx_to_text): "
                "every visible sheet in workbook order, each under a line naming the sheet as the workbook names it (spaces around the name dropped). "
                "Each row that has text is one line, its cells joined by ' | ' (a row with no text is left out; "
                  "an empty cell between two filled ones is kept so columns stay aligned); a merged cell is written "
                  "once, where the merge starts. Cell text is as the workbook stores it, whitespace inside a cell "
                  "collapsed to one space; a formula is read as the result the workbook cached, never as the formula; "
                  "numbers follow their cell's format where it is a plain decimal, zero-padded, thousands-separated, dollar or "
                  "percent format (any other number format shows the stored number); a date is written as its cell's "
                  "format shows it where that format is only year, month and day (such as m/d/yyyy or mm-dd-yy), "
                  "otherwise in ISO form (YYYY-MM-DD, with the time of day only when the cell has one). A hidden "
                  "sheet that holds text is mirrored after the visible sheets, under a line "
                  "'Sheet (hidden in the workbook): <name>'. Hidden rows and hidden columns are not read. "
                  + _hidden_skipped(text) +
                  " Comments, pictures, charts, headers and footers are not read.")
    if fmt == "pdf" and src.get("slice") and (h := states.hook(src["jurisdiction"], "notes")):
        if (text_ := h(src, fmt, text)) is not None:           # a state that cuts a rule from a PDF in its own way says how it read it
            return text_
    if fmt == "pdf":
        pages = sorted(set(src.get("no_text_pages") or ()))
        return ("Text extracted with pdftotext -layout (page headers, footers and column layout "
                "kept as extracted; form feeds and trailing spaces removed; ligature glyphs such "
                "as fi and fl written as their letters)."
                + (f" Pages {', '.join(str(n) for n in pages)} of the PDF have no text layer "
                   f"(figures, blank pages or scanned forms) and add no text here." if pages else ""))
    if h := states.hook(src["jurisdiction"], "notes"):
        if (text_ := h(src, fmt, text)) is not None:
            return text_
    raise ValueError(f"{src['id']}: no conversion notes for format {fmt!r}, doc_type {src['doc_type']!r}, "
                     f"state {src['jurisdiction']!r}: add a `notes` hook to src/states/{src['jurisdiction']}.py")


def body_for(src: dict, text: str, notes: str, config=CONFIG) -> str:
    return (f"> **{config.disclaimer_marker}.** This is a convenience copy for machine reading. "
            f"The official text is published at the source URL above. Verify at source before "
            f"relying on it.\n\n"
            f"# {src['title']} ({src['citation']})\n\n"
            f"## At a glance\n\n{src['why_relevant'].strip()}\n\n"
            f"## Full text\n\n{text.rstrip()}\n\n"
            f"## Curator notes\n\n{notes}\n")


def ingestable(src: dict, state: str | None) -> bool:
    """A seed entry that becomes a document: not a stub, not watch-only, in `state` (every state
    when none is named, so `--check` in the gate covers every state's documents)."""
    return (isinstance(src, dict) and (state is None or src.get("jurisdiction") == state)
            and not src.get("stub") and not src.get("watch_only"))


def derive(src: dict, raw: bytes) -> tuple[str, str]:
    """Raw bytes to (format, text), with the identity check: the one place bytes become the
    text that is committed, shared by `ingest` and `--check`."""
    declared = src.get("format") or "html"
    fmt = sniff(raw, declared)                       # the bytes decide, the manifest is corrected
    if fmt in UNSUPPORTED - {"docx", "xlsx"}:
        raise ValueError(f"{fmt} is not a format this corpus can read")
    if fmt != declared:
        print(f"  {src['id']}: manifest says {declared}, bytes say {fmt} -- correct the manifest")
    try:
        text = to_text(raw, fmt, src["doc_type"], jurisdiction=src["jurisdiction"],
                       slice_=src.get("slice"),
                       host=urllib.parse.urlsplit(src.get("url") or "").hostname or "",
                       no_text_pages=src.get("no_text_pages") or ())
    except UndecodableBytes as e:                    # the corpus mirrors verbatim: never a replacement character
        raise UndecodableBytes(f"{src['id']}: {e}") from None
    if "\ufffd" in text:                              # a reader may pass one through; none is ever published
        at = text.index("\ufffd")
        raise ValueError(f"{src['id']}: the text holds a replacement character (U+FFFD) near "
                         f"{text[max(0, at - 30):at + 30]!r}: a source byte was lost, so the document is not the source's words")
    check_identity(src, text, fmt)
    return fmt, text


def doc_dates(src: dict, text: str) -> tuple[str | None, str]:
    """(effective_date, source_version) the text prints, transcribed as printed."""
    return (effective_date(text, src["doc_type"], src["jurisdiction"]),
            source_version(text, src["doc_type"], src["jurisdiction"], src.get("format") or ""))


def frontmatter_for(src: dict, fmt: str, text: str, snap, path: Path, config=CONFIG) -> dict:
    """The document's frontmatter: everything the seed entry, the snapshot and the text determine."""
    eff, version = doc_dates(src, text)
    fm = {
        "id": src["id"],
        "jurisdiction": src["jurisdiction"],
        "title": src["title"],
        "doc_type": src["doc_type"],
        "citation": src["citation"],
        "authority_level": src.get("authority_level", ""),
        "issuing_body": src["issuing_body"] if src.get("issuing_body") else "",
        "source_url": src["url"],
        "source_format": fmt,
        "retrieved": retrieved_date(snap.fresh, path, snap.raw_path),
        "source_sha256": snap.sha256,
        "effective_date": eff,
        "source_version": version,
        "status": "current",
        "content_mode": "verbatim",
        "conversion_notes": conversion_notes(src, fmt, text),
        "maintainer": src.get("maintainer", ""),
        "relationships": {"implements": [], "implemented_by": [],
                          "references_external": perkins_links.links_for(text, doc_type=src["doc_type"]), "related": [], "supersedes": []},
        "tags": list(src["tags"]),
    }
    if src.get("erf_id"):          # the matching executive-regulatory-frameworks record(s): one id or a list
        fm["erf_id"] = src["erf_id"]
    return fm


def link_problems(sid: str, fm: dict, text: str) -> list[str]:
    """The Perkins Act links (issue #141) are derived from the document's own text: report a document whose
    federal-reference links are not exactly the ones its text cites."""
    have = [e for e in (fm.get("relationships") or {}).get("references_external") or []
            if e.startswith(perkins_links.PREFIX)]
    want = perkins_links.links_for(text, doc_type=fm.get("doc_type"))
    if have == want:
        return []
    return [f"{sid}: references_external has federal-reference links {have}, its text cites {want} "
            f"(run python3 src/perkins_links.py)"]


def ingest(src: dict, fetcher: Fetcher, refetch: bool, config=CONFIG) -> Path:
    sid = src["id"]
    declared = src.get("format") or "html"
    snap_path = config.snapshot_dir / f"{sid}.{declared}"
    txt_path = config.snapshot_dir / f"{sid}.txt"
    held = snap_path.read_bytes() if snap_path.is_file() else None      # before a hook or the fetch overwrites it
    held_txt = txt_path.read_bytes() if txt_path.is_file() else None    # Fetcher.snapshot drops it on changed bytes
    custom = states.hook(src["jurisdiction"], "snapshot")      # fetching that is not one GET of the url
    got = custom(src, fetcher, snap_path, refetch) if custom else None
    if got is None:
        got = fetcher.snapshot(src["url"], snap_path, refetch=refetch)
    raw, fresh = got
    try:
        fmt, text = derive(src, raw)
    except BaseException:                            # a refusal, a reader bug, pdftotext failing, Ctrl-C
        # Keep no snapshot of bytes that were never read: the next run would take them for what was held (#151).
        if fresh:
            for path, before in ((snap_path, held), (txt_path, held_txt)):
                if before is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_bytes(before)
        raise
    # What was held before this fetch: the hash of the committed raw file, else the manifest's `sha256` (a source with no
    # raw file on disk). The file comes first because a drift run may already have moved the baseline to the new bytes
    # (#151). `record_snapshot` then judges `fresh` from that hash, so `retrieved` advances and a stale .txt is replaced
    # when a re-fetch brings changed bytes.
    previous = content_hash(held, fmt, config.volatile_patterns) if held is not None else src.get("sha256") or None
    if fresh and not hasattr(got, "previous_content_hash"):
        # A state hook that returns a plain tuple has already written the new raw file and, unlike Fetcher.snapshot,
        # did not drop the old .txt. A change the drift hash ignores (markup, layout) reads as not fresh below, and the
        # old .txt, its source_sha256 and `retrieved` would stay while the body is written from this run's text.
        # Dropping it makes record_snapshot write the text this run derived, so body, .txt and hash always agree.
        txt_path.unlink(missing_ok=True)
    snap = record_snapshot(config, sid, raw, fmt, text, previous_content_hash=previous)
    path = doc_path(src, config)
    return write_document(config, path, frontmatter_for(src, fmt, text, snap, path, config),
                          body_for(src, text, conversion_notes(src, fmt, text), config))


def check(sources, config=CONFIG) -> list[str]:
    """Offline: re-derive each committed snapshot's text and document from its raw bytes and
    report every file that differs. Catches a changed `to_text`, and a `.txt` (with its hash)
    or a document edited by hand. Returns problem strings; empty means current."""
    problems: list[str] = []
    for src in sources:
        sid = src["id"]
        declared = src.get("format") or "html"
        raw_path = next((p for p in [config.snapshot_dir / f"{sid}.{declared}"]
                         + sorted(config.snapshot_dir.glob(f"{sid}.*"))
                         if p.suffix != ".txt" and p.is_file()), None)
        txt_path = config.snapshot_dir / f"{sid}.txt"
        doc = doc_path(src, config)
        if raw_path is None:
            problems.append(f"{sid}: raw snapshot missing in {config.snapshot_dir.name}/")
            continue
        try:
            fmt, text = derive(src, raw_path.read_bytes())
        except (ValueError, subprocess.CalledProcessError) as e:
            problems.append(f"{sid}: cannot re-derive text from the snapshot: {e}")
            continue
        if fmt == "docx" and txt_path.is_file() and same_words(txt_path.read_text(encoding="utf-8"), text):
            # The committed text was made by the maintainer's pandoc; CI's is another release and may lay
            # the same words out differently. The same words in the same order are current; any other
            # difference is reported below. The document is then compared with the committed text.
            text = txt_path.read_text(encoding="utf-8")
        if not txt_path.is_file():
            problems.append(f"{sid}: {sid}.txt missing")
        elif txt_path.read_text(encoding="utf-8") != text:
            problems.append(f"{sid}: {sid}.txt differs from to_text(raw snapshot)")
        if not doc.is_file():
            problems.append(f"{sid}: document {doc.relative_to(config.root)} missing")
            continue
        fm, body = parse_frontmatter(doc)
        notes = conversion_notes(src, fmt, text)
        if body.strip() != body_for(src, text, notes, config).strip():
            problems.append(f"{sid}: document body differs from what the ingester derives "
                            f"from the snapshot and seed entry")
        problems += link_problems(sid, fm, text)
        eff, version = doc_dates(src, text)
        for key, want in (("effective_date", eff), ("source_version", version),
                          ("source_format", fmt), ("conversion_notes", notes),
                          ("erf_id", src.get("erf_id") or None)):
            if fm.get(key) != want:
                problems.append(f"{sid}: document frontmatter {key} is {fm.get(key)!r}, "
                                f"the ingester derives {want!r}")
    return problems


def orphans(all_sources, config=CONFIG) -> list[str]:
    """Documents and seed entries must agree, over the whole seed list (not one state's): every
    .md under a content root belongs to a non-stub, non-watch-only entry, and a stub entry has no
    document ("a stub is a seed entry with no document file"; an entry removed from the list takes
    its document with it). Returns problem strings; empty means they agree."""
    problems: list[str] = []
    expected = {}
    for src in all_sources:
        if not isinstance(src, dict):
            continue
        try:
            path = doc_path(src, config)
        except (ValueError, KeyError):
            continue
        if ingestable(src, None):
            expected[path] = src["id"]
        elif src.get("stub") and path.is_file():
            problems.append(f"{src['id']}: stub entry has a document file "
                            f"{path.relative_to(config.root)}: remove the file or the stub flag")
    for root in config.content_roots:
        for md in sorted((config.root / root.path).rglob("*.md")):
            if md not in expected:
                problems.append(f"{md.relative_to(config.root)}: document has no ingestable seed "
                                f"entry (removed, or marked stub or watch-only)")
    return problems


def make_fetcher(config, cls=Fetcher):
    """The corpus's one Fetcher, built as states-government-it builds its own (owner decision 2026-11-19: the
    same toolkit fetch rules): the toolkit's honest User-Agent and per-host rate limit, plus its curl transport
    when a host challenges the Python client (`curl_on_challenge`, ADR-0018), which sends the same User-Agent.
    The pinned toolkit (v1.38.0) has the flag, so it is passed directly. A host that still refuses is a stub."""
    return cls(config, curl_on_challenge=True)


def run(sources, fetcher, refetch, config=CONFIG):
    """Ingest every source; a failure is recorded and the rest still run."""
    done, failed = [], []
    for src in sources:
        try:
            out = ingest(src, fetcher, refetch, config)
            print(f"ok  {out.relative_to(config.root)}")
            done.append(out)
        except (FetchError, DocumentError, ValueError, subprocess.CalledProcessError) as e:
            print(f"FAILED {src.get('id')}: {type(e).__name__}: {e}", file=sys.stderr)
            failed.append((src.get("id"), e))
    return done, failed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--state", default=None, help="one state (default: every state in the seed list)")
    ap.add_argument("--refetch", action="store_true")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--check", action="store_true",
                    help="offline: re-derive every committed text and document from the "
                         "raw snapshots and fail if any differs")
    args = ap.parse_args()
    everything = [s for _, g in config_mod.load_source_manifest_group_files(CONFIG)
                  for s in (g.get("sources") or [])]
    sources = [s for s in everything if ingestable(s, args.state)][:args.limit]
    if args.check:
        problems = check(sources) + (orphans(everything) if args.state is None and args.limit is None else [])
        for m in problems:
            print(m)
        print(f"{len(problems)} ingest problem(s)" if problems
              else f"ingest current: {len(sources)} documents re-derived from their snapshots")
        return 1 if problems else 0
    with make_fetcher(CONFIG) as fetcher:
        done, failed = run(sources, fetcher, args.refetch)
    print(f"{len(done)} ingested, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
