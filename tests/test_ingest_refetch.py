"""Seam: src.ingest.ingest on a re-fetch (the network is faked with httpx.MockTransport): `retrieved` advances and the
mirrored text is replaced exactly when the fetched bytes differ from what was held (the committed raw file, else the
manifest's `sha256`), and not otherwise.
The last tests pin that the manifest `sha256` is the hash record_snapshot compares (corpus-toolkit v1.40.0, #241)."""
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest
from corpus_toolkit import config as config_mod
from corpus_toolkit.repo import content_hash, hash_snapshot, parse_frontmatter
from corpus_toolkit.sources.manifest import record_baseline
from corpus_toolkit.sources.snapshots import record_snapshot

from seedutil import make_corpus, make_fetcher
from src import ingest as ing
from src import states

ROOT = Path(__file__).resolve().parent.parent


def today():
    """The date now, read where a test uses it: a value fixed at import fails a gate run that crosses midnight."""
    return time.strftime("%Y-%m-%d")


OLD_DAY = "2026-01-01"

REFETCHLAND = textwrap.dedent('''
    import re

    def to_text(raw, fmt, doc_type, slice_, host):
        if fmt != "html":
            return None
        s = re.sub(r'<p data-k="2">.*?</p>', "", raw.decode())     # this state's reader drops marked paragraphs
        return re.sub(r"<[^>]+>", "\\n", s).replace("\\n\\n", "\\n").strip() + "\\n"

    def notes(src, fmt, text):
        return "Refetchland html is read as is."
''')
SRC = {"id": "rf-handbook", "url": "https://example.gov/handbook.html", "format": "html",
       "citation": "Program Approval Handbook", "title": "Refetchland Program Approval Handbook",
       "doc_type": "procedure", "jurisdiction": "refetchland", "issuing_body": "Refetchland Board",
       "tags": ["program-approval", "level-postsecondary"], "why_relevant": "How programs are approved."}
V1 = "Refetchland Program Approval Handbook\nEffective Date: March 3, 2025\nA program is approved by the board.\n"
V2 = "Refetchland Program Approval Handbook\nEffective Date: May 9, 2026\nA program is approved by the council.\n"


@pytest.fixture(autouse=True)
def refetchland(tmp_path_factory, monkeypatch):
    d = tmp_path_factory.mktemp("states")
    (d / "refetchland.py").write_text(REFETCHLAND)
    monkeypatch.setattr(states, "__path__", [*states.__path__, str(d)])
    monkeypatch.setattr(states, "_modules", None)
    yield
    monkeypatch.setattr(states, "_modules", None)
    sys.modules.pop("src.states.refetchland", None)


def entry(cfg, sid):
    """The seed entry as `run` hands it to `ingest`: from the manifest, with the recorded `sha256`."""
    return next(s for _, g in config_mod.load_source_manifest_group_files(cfg) for s in g["sources"] if s["id"] == sid)


def ingest_once(cfg, body, refetch, src=None):
    with make_fetcher(cfg, {SRC["url"]: (200, body.encode())}) as f:
        return ing.ingest(src or entry(cfg, SRC["id"]), f, refetch, cfg)


def backdate(doc):
    doc.write_text(doc.read_text().replace(f"retrieved: '{today()}'", f"retrieved: '{OLD_DAY}'"))
    assert parse_frontmatter(doc)[0]["retrieved"] == OLD_DAY


def first_ingest(tmp_path):
    cfg = make_corpus(tmp_path, [dict(SRC, sha256="")])
    doc = ingest_once(cfg, V1, False)
    backdate(doc)
    return cfg, doc


def test_a_first_fetch_writes_the_document_dated_today_with_its_text(tmp_path):
    cfg = make_corpus(tmp_path, [dict(SRC, sha256="")])
    doc = ingest_once(cfg, V1, False)
    fm, body = parse_frontmatter(doc)
    assert fm["retrieved"] == today()
    assert "approved by the board" in body
    assert (cfg.snapshot_dir / "rf-handbook.txt").read_text() == V1


def test_a_refetch_that_brings_changed_bytes_advances_retrieved_and_replaces_the_text(tmp_path):
    cfg, doc = first_ingest(tmp_path)
    ingest_once(cfg, V2, True)
    fm, body = parse_frontmatter(doc)
    assert fm["retrieved"] == today()
    assert "approved by the council" in body and "approved by the board" not in body
    assert (cfg.snapshot_dir / "rf-handbook.txt").read_text() == V2
    assert ing.check([entry(cfg, "rf-handbook")], cfg) == []


def test_a_refetch_that_brings_identical_bytes_moves_nothing(tmp_path):
    cfg, doc = first_ingest(tmp_path)
    before = {p.name: p.read_bytes() for p in [doc, *cfg.snapshot_dir.iterdir()]}
    ingest_once(cfg, V1, True)
    assert parse_frontmatter(doc)[0]["retrieved"] == OLD_DAY
    assert {p.name: p.read_bytes() for p in [doc, *cfg.snapshot_dir.iterdir()]} == before


def test_a_hook_that_returns_a_plain_tuple_is_judged_from_the_held_raw_file(tmp_path, monkeypatch):
    """A state's own `snapshot` hook returns (raw, fresh), which has no previous_content_hash: the held raw file is used."""
    cfg, doc = first_ingest(tmp_path)
    hook = {"value": None}

    def snapshot(src, fetcher, dest, refetch):      # as the real hooks do: write the raw file, return a plain tuple
        dest.write_bytes(hook["value"].encode())
        return hook["value"].encode(), True
    real = states.hook
    monkeypatch.setattr(states, "hook", lambda j, name: snapshot if name == "snapshot" else real(j, name))
    for body, want_date, want in ((V1, OLD_DAY, "board"), (V2, today(), "council")):
        hook["value"] = body
        with make_fetcher(cfg, {}) as f:
            ing.ingest(entry(cfg, "rf-handbook"), f, True, cfg)
        fm, text = parse_frontmatter(doc)
        assert (fm["retrieved"], want in text) == (want_date, True)


def hook_returns(cfg, monkeypatch, body):
    """Re-fetch through a `snapshot` hook that writes `body` to the raw file and returns it as a plain tuple."""
    def snapshot(src, fetcher, dest, refetch):
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(body.encode())
        return body.encode(), True
    real = states.hook
    monkeypatch.setattr(states, "hook", lambda j, name: snapshot if name == "snapshot" else real(j, name))
    with make_fetcher(cfg, {}) as f:
        ing.ingest(entry(cfg, "rf-handbook"), f, True, cfg)


def test_a_hook_refetch_advances_retrieved_when_the_baseline_was_already_moved_to_the_new_bytes(tmp_path, monkeypatch):
    """A drift run can refresh the manifest `sha256` before the re-fetch: what was held is the committed raw file (#151)."""
    cfg, doc = first_ingest(tmp_path)
    assert (cfg.snapshot_dir / "rf-handbook.html").read_bytes() == V1.encode()
    record_baseline(cfg, "rf-handbook", content_hash(V2.encode(), "html"))
    hook_returns(cfg, monkeypatch, V2)
    fm, body = parse_frontmatter(doc)
    assert "approved by the council" in body
    assert fm["retrieved"] == today()


def test_a_first_fetch_through_a_hook_holds_nothing_and_is_dated_today(tmp_path, monkeypatch):
    cfg = make_corpus(tmp_path, [dict(SRC, sha256="")])
    assert not (cfg.snapshot_dir / "rf-handbook.html").exists()
    hook_returns(cfg, monkeypatch, V1)
    doc = next(tmp_path.rglob("rf-handbook.md"))
    assert parse_frontmatter(doc)[0]["retrieved"] == today()
    assert consistent(cfg, "rf-handbook", doc)


@pytest.mark.parametrize("baseline", [V1, V2], ids=["baseline-of-the-held-bytes", "baseline-of-other-bytes"])
def test_a_hook_that_returns_unchanged_bytes_as_fresh_moves_neither_retrieved_nor_the_text(tmp_path, monkeypatch, baseline):
    """Some hooks say True on every re-fetch: the held bytes decide, whatever the manifest `sha256` says."""
    cfg, doc = first_ingest(tmp_path)
    record_baseline(cfg, "rf-handbook", content_hash(baseline.encode(), "html"))
    before = doc.read_bytes()
    hook_returns(cfg, monkeypatch, V1)
    assert doc.read_bytes() == before
    assert consistent(cfg, "rf-handbook", doc)


@pytest.mark.parametrize("error", [subprocess.CalledProcessError(1, "pdftotext"), IndexError("changed page"),
                                   KeyboardInterrupt(), ValueError("refused")], ids=lambda e: type(e).__name__)
@pytest.mark.parametrize("through", ["hook", "fetcher"])
def test_a_refetch_that_dies_reading_the_new_bytes_leaves_what_was_held(tmp_path, monkeypatch, through, error):
    """Otherwise the next run reads the new bytes as held and `retrieved` keeps its old date (#151)."""
    cfg, doc = first_ingest(tmp_path)
    held = {p.name: p.read_bytes() for p in cfg.snapshot_dir.iterdir()}

    def refetch():
        if through == "hook":
            hook_returns(cfg, monkeypatch, V2)
        else:
            ingest_once(cfg, V2, True)

    def dies(src, raw):
        raise error
    with monkeypatch.context() as m:
        m.setattr(ing, "derive", dies)
        with pytest.raises(type(error)):
            refetch()
    assert {p.name: p.read_bytes() for p in cfg.snapshot_dir.iterdir()} == held
    refetch()
    fm, body = parse_frontmatter(doc)
    assert "approved by the council" in body
    assert fm["retrieved"] == today()
    assert consistent(cfg, "rf-handbook", doc)


def test_a_first_fetch_that_dies_reading_the_bytes_leaves_no_snapshot(tmp_path, monkeypatch):
    cfg = make_corpus(tmp_path, [dict(SRC, sha256="")])

    def dies(src, raw):
        raise IndexError("changed page")
    monkeypatch.setattr(ing, "derive", dies)
    with pytest.raises(IndexError):
        hook_returns(cfg, monkeypatch, V1)
    assert not list(cfg.snapshot_dir.iterdir())


# ---- the manifest `sha256` is the content_hash record_snapshot compares, for every format this corpus holds ----

def real_entries():
    cfg = config_mod.load(ROOT / "_meta" / "corpus.yml")
    by_fmt = {}
    for _, g in config_mod.load_source_manifest_group_files(cfg):
        for s in g.get("sources") or []:
            if ing.ingestable(s, None) and s.get("sha256"):
                raw = next(p for p in cfg.snapshot_dir.glob(f"{s['id']}.*") if p.suffix != ".txt")
                by_fmt.setdefault(raw.suffix[1:], (s, raw))
    return cfg, by_fmt


@pytest.mark.parametrize("fmt", ["html", "pdf", "docx", "xlsx"])
def test_the_manifest_sha256_is_the_hash_record_snapshot_compares_for_the_same_bytes(fmt, tmp_path):
    real, by_fmt = real_entries()
    src, raw_path = by_fmt[fmt]
    raw = raw_path.read_bytes()
    assert content_hash(raw, fmt, real.volatile_patterns or ()) == src["sha256"]
    cfg = make_corpus(tmp_path, [src])
    fmt_, text = ing.derive(src, raw)
    snap = record_snapshot(cfg, src["id"], raw, fmt_, text, baseline=False, previous_content_hash=src["sha256"])
    assert (snap.fresh, snap.content_hash) == (False, src["sha256"])


# ---- a republished PDF whose detector hash moves while this corpus's text does not (corpus-toolkit#246) ----------

def ligature_pdf(ligature: bool) -> bytes:
    """A one-page PDF. With `ligature` the word forms "fi" are drawn as one glyph that its ToUnicode map says is U+FB01:
    pdftotext -layout (the detector's hash) then prints the ligature, while pdf_to_text (this corpus's text) maps it back."""
    words = ("Refetchland Program Approval Handbook. The first certified financial definition is specific to the file. "
             + " ".join(f"Item {i}: the office files a first notice." for i in range(12)))
    lines = textwrap.wrap(words, 60)
    if ligature:
        lines = [l.replace("fi", "\\001") for l in lines]
    stream = "BT /F1 9 Tf 40 760 Td 14 TL " + " ".join(f"({l}) '" for l in lines) + " ET"
    cmap = ("/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CMapName /R def "
            "1 begincodespacerange <00> <FF> endcodespacerange 1 beginbfchar <01> <FB01> endbfchar "
            "1 beginbfrange <20> <7E> <0020> endbfrange endcmap CMapName currentdict /CMap defineresource pop end end")
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream",
            "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /ToUnicode 6 0 R /Encoding << /Type /Encoding "
            "/BaseEncoding /WinAnsiEncoding /Differences [1 /fi] >> >>",
            f"<< /Length {len(cmap)} >>\nstream\n{cmap}\nendstream"]
    out = b"%PDF-1.4\n"
    offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += f"{i} 0 obj\n{o}\nendobj\n".encode()
    x = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode() + b"".join(f"{o:010d} 00000 n \n".encode() for o in offs)
    return out + f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n".encode()


PDF_SRC = dict(SRC, id="rf-report", url="https://example.gov/report.pdf", format="pdf", title="Refetchland Program Approval Handbook")


def consistent(cfg, sid, doc):
    """Raw, .txt, document and manifest all describe one text: check() is clean, the body mirrors the .txt, the hash is the .txt's."""
    fm, body = parse_frontmatter(doc)
    full = body.split("## Full text\n\n", 1)[1].split("\n\n## Curator notes")[0]
    txt = (cfg.snapshot_dir / f"{sid}.txt").read_text()
    return (ing.check([entry(cfg, sid)], cfg) == [] and txt.rstrip() == full.rstrip()
            and fm["source_sha256"] == hash_snapshot(sid, fm["source_format"], cfg.snapshot_dir))


def test_a_republished_pdf_that_differs_only_in_ligature_glyphs_ingests_and_leaves_the_source_consistent(tmp_path):
    p1, p2 = ligature_pdf(False), ligature_pdf(True)
    assert content_hash(p1, "pdf") != content_hash(p2, "pdf")           # the detector hash moves ...
    assert ing.derive(PDF_SRC, p1)[1] == ing.derive(PDF_SRC, p2)[1]     # ... the text this corpus writes does not
    cfg = make_corpus(tmp_path, [dict(PDF_SRC, sha256="")])
    with make_fetcher(cfg, {PDF_SRC["url"]: (200, p1)}) as f:
        doc = ing.ingest(entry(cfg, "rf-report"), f, False, cfg)
    backdate(doc)
    assert entry(cfg, "rf-report")["sha256"] == content_hash(p1, "pdf")
    with make_fetcher(cfg, {PDF_SRC["url"]: (200, p2)}) as f:
        done, failed = ing.run([entry(cfg, "rf-report")], f, True, cfg)
    assert failed == [] and done == [doc]
    assert (cfg.snapshot_dir / "rf-report.pdf").read_bytes() == p2
    assert consistent(cfg, "rf-report", doc)
    # `retrieved` advances: the bytes the detector watches did change, and the committed raw file is now the new bytes
    assert parse_frontmatter(doc)[0]["retrieved"] == today()


MARKUP_A = '<html><body><h1>Refetchland Program Approval Handbook</h1><p data-k="1">Home</p><p>' + ' '.join(f'Sentence {i} says a program is approved by the board after review.' for i in range(8)) + '</p></body></html>'
MARKUP_B = MARKUP_A.replace('data-k="1"', 'data-k="2"')


def test_a_hook_that_writes_the_raw_file_itself_never_leaves_the_body_ahead_of_the_committed_text(tmp_path, monkeypatch):
    """The real hooks (massachusetts, rhode-island, arkansas, connecticut) write `dest` and return a plain tuple. A change the
    detector hash ignores but the state's reader sees (here: the reader drops a marked paragraph) must still replace the .txt."""
    assert content_hash(MARKUP_A.encode(), "html") == content_hash(MARKUP_B.encode(), "html")
    assert ing.derive(SRC, MARKUP_A.encode())[1] != ing.derive(SRC, MARKUP_B.encode())[1]
    cfg = make_corpus(tmp_path, [dict(SRC, sha256="")])
    doc = ingest_once(cfg, MARKUP_A, False)
    backdate(doc)
    hook = {"value": MARKUP_B}

    def snapshot(src, fetcher, dest, refetch):      # as the real hooks do: write the raw file, return a plain tuple
        dest.write_bytes(hook["value"].encode())
        return hook["value"].encode(), True
    real = states.hook
    monkeypatch.setattr(states, "hook", lambda j, name: snapshot if name == "snapshot" else real(j, name))
    with make_fetcher(cfg, {}) as f:
        ing.ingest(entry(cfg, "rf-handbook"), f, True, cfg)
    assert consistent(cfg, "rf-handbook", doc)
    assert parse_frontmatter(doc)[0]["retrieved"] == OLD_DAY       # the detector hash did not move: nothing the baseline watches changed
