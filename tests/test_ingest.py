"""Seam: src.ingest, the flow every state shares (the network is faked with httpx.MockTransport). Fixtures
in tests/fixtures/shared/ are real bytes. State-specific text and identity tests are in tests/<state>/.
HTML needs a state's cleanup, so these tests add a throwaway state module found by name, as a real one is."""
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest
from corpus_toolkit.repo import parse_frontmatter
from corpus_toolkit.sources.fetch import FetchError

from seedutil import make_corpus, make_fetcher
from src import ingest as ing
from src import states

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "shared"
PDF = (FIX / "eis-memo-cloud.pdf").read_bytes()
# A real PDF structure with one blank page: what a scan without a text layer looks like to pdftotext.
BLANK_PDF = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
             b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
             b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>endobj\n"
             b"trailer<</Root 1 0 R>>\n%%EOF\n")

NEVERLAND = textwrap.dedent('''
    def to_text(raw, fmt, doc_type, slice_, host):
        return raw.decode().strip() + "\\n" if fmt == "html" else None

    def notes(src, fmt, text):
        return "Ingestland html is read as is."
''')
HANDBOOK = ("Ingestland Program Approval Handbook\nEffective Date: March 3, 2025\n"
            "A program is approved when the board finds it meets the standards.\n")


@pytest.fixture(autouse=True)
def ingestland(tmp_path_factory, monkeypatch):
    d = tmp_path_factory.mktemp("states")
    (d / "ingestland.py").write_text(NEVERLAND)
    monkeypatch.setattr(states, "__path__", [*states.__path__, str(d)])
    monkeypatch.setattr(states, "_modules", None)
    yield
    monkeypatch.setattr(states, "_modules", None)
    sys.modules.pop("src.states.ingestland", None)     # a throwaway state must not leak into another test file


SRC_PDF = {"id": "or-eis-memo-cloud", "url": "https://example.gov/cloud.pdf", "format": "pdf",
           "citation": "State CIO Memo, 2022-08-12", "title": "Mandatory Cloud Services",
           "doc_type": "policy", "jurisdiction": "oregon", "issuing_body": "Enterprise Information Services",
           "tags": ["governance", "level-secondary"], "why_relevant": "A state memo."}
SRC_PLAN = dict(SRC_PDF, id="or-perkins-plan-2a", url="https://example.gov/plan.pdf", doc_type="perkins_plan",
                citation="Perkins V State Plan, II.A", title="Mandatory Cloud Services",
                tags=["accountability", "level-secondary", "level-postsecondary"])
SRC_HTML = {"id": "nv-handbook", "url": "https://example.gov/handbook.html", "format": "html",
            "citation": "Program Approval Handbook", "title": "Ingestland Program Approval Handbook",
            "doc_type": "procedure", "jurisdiction": "ingestland", "issuing_body": "Ingestland Board",
            "tags": ["program-approval", "level-postsecondary"], "why_relevant": "How programs are approved."}
ROUTES = {SRC_PDF["url"]: (200, PDF), SRC_PLAN["url"]: (200, PDF),
          SRC_HTML["url"]: (200, HANDBOOK.encode())}
ALL = [SRC_PDF, SRC_PLAN, SRC_HTML]


def corpus(tmp_path):
    return make_corpus(tmp_path, ALL)


# ---- to_text: one function per source format ----

def test_pdf_text_is_layout_text_without_form_feeds_or_trailing_space():
    t = ing.to_text(PDF, "pdf", "policy", jurisdiction="oregon")
    assert "Mandatory Cloud Services" in t
    assert "\f" not in t and "\n\n\n" not in t
    assert all(line == line.rstrip() for line in t.splitlines())


def test_pdf_without_a_text_layer_is_refused_not_mirrored_empty():
    with pytest.raises(ValueError, match="text layer"):
        ing.to_text(BLANK_PDF, "pdf", "policy", jurisdiction="oregon")


def test_html_from_a_state_with_no_module_is_refused_rather_than_guessed():
    with pytest.raises(ValueError, match="no module"):
        ing.to_text(b"<html><body>x</body></html>", "html", "policy", jurisdiction="nowhere")


# ---- dates are transcribed, never guessed ----

@pytest.mark.parametrize("text, want", [
    ("EFFECTIVE DATE        PAGE NUMBER\n May 1, 2025\nREVIEWED DATE\n June 2, 2026", "2025-05-01"),
    ("Effective Date: January 15, 2024", "2024-01-15"),
    ("DIVISION: Enterprise  EFFECTIVE DATE:      01-01-2010", "2010-01-01"),
    ("Budget categories  Effective: March 12, 2026\nPage 2", "2026-03-12"),
    ("The order is effective immediately. Date: March 3, 2020", None),
    ("DIVISION: Enterprise  EFFECTIVE DATE:      09-08-08", None),
    ("Date: August 12, 2022\nRe: cloud", None),
    ("no dates here", None),
])
def test_effective_date_only_when_labelled_and_unambiguous(text, want):
    assert ing.effective_date(text) == want


def test_a_statute_never_gets_an_effective_date_from_the_shared_reader():
    assert ing.effective_date("Effective Date: January 15, 2024", "statute") is None


# ---- ingest, with the network faked ----

def test_document_goes_to_type_state_id_with_seed_tags_and_jurisdiction(tmp_path):
    cfg = corpus(tmp_path)
    with make_fetcher(cfg, ROUTES) as f:
        policy = ing.ingest(SRC_PDF, f, False, cfg)
        plan = ing.ingest(SRC_PLAN, f, False, cfg)
        handbook = ing.ingest(SRC_HTML, f, False, cfg)
    assert policy == tmp_path / "policies" / "oregon" / "or-eis-memo-cloud.md"
    assert plan == tmp_path / "perkins-plans" / "oregon" / "or-perkins-plan-2a.md"
    assert handbook == tmp_path / "procedures" / "ingestland" / "nv-handbook.md"
    fm, body = parse_frontmatter(handbook)
    assert fm["jurisdiction"] == "ingestland" and fm["doc_type"] == "procedure"
    assert fm["tags"] == ["program-approval", "level-postsecondary"]
    assert fm["citation"] == "Program Approval Handbook" and fm["source_url"] == SRC_HTML["url"]
    assert fm["effective_date"] == "2025-03-03"
    assert fm["last_verified"] == "" and fm["verified_by"] == ""
    assert fm["content_mode"] == "verbatim" and fm["status"] == "current"
    assert "NON-AUTHORITATIVE" in body and "## Full text" in body and "Ingestland html is read as is." in body


def test_full_text_is_the_committed_snapshot_text(tmp_path):
    cfg = corpus(tmp_path)
    with make_fetcher(cfg, ROUTES) as f:
        out = ing.ingest(SRC_HTML, f, False, cfg)
    _, body = parse_frontmatter(out)
    full = body.split("## Full text\n", 1)[1].split("\n## ", 1)[0].strip()
    assert full == (tmp_path / "_meta" / "snapshots" / "nv-handbook.txt").read_text().strip()


def test_written_documents_of_every_type_pass_the_toolkit_gates_including_perkins_plan(tmp_path):
    cfg = corpus(tmp_path)
    with make_fetcher(cfg, ROUTES) as f:
        for s in ALL:
            ing.ingest(s, f, False, cfg)
    for tool in ("corpus-validate-frontmatter", "corpus-verify-provenance"):
        r = subprocess.run([str(Path(sys.executable).parent / tool), "--config",
                            str(tmp_path / "_meta" / "corpus.yml")],
                           capture_output=True, text=True, cwd=tmp_path)
        assert r.returncode == 0, r.stdout + r.stderr


def test_rerun_uses_the_snapshot_and_keeps_retrieved(tmp_path):
    cfg = corpus(tmp_path)
    calls = []
    with make_fetcher(cfg, ROUTES, calls) as f:
        out = ing.ingest(SRC_PDF, f, False, cfg)
        first = parse_frontmatter(out)[0]["retrieved"]
        ing.ingest(SRC_PDF, f, False, cfg)
    assert len(calls) == 1
    assert parse_frontmatter(out)[0]["retrieved"] == first


def test_a_refusal_is_raised_and_writes_nothing(tmp_path):
    cfg = corpus(tmp_path)
    with make_fetcher(cfg, {SRC_PDF["url"]: (403, b"no")}) as f:
        with pytest.raises(FetchError):
            ing.ingest(SRC_PDF, f, False, cfg)
    assert not list(tmp_path.rglob("*.md")) and not (tmp_path / "_meta" / "snapshots").exists()


def test_a_scan_without_text_writes_no_document_and_no_snapshot(tmp_path):
    cfg = corpus(tmp_path)
    with make_fetcher(cfg, {SRC_PDF["url"]: (200, BLANK_PDF)}) as f:
        with pytest.raises(ValueError, match="text layer"):
            ing.ingest(SRC_PDF, f, False, cfg)
    assert not list(tmp_path.rglob("*.md"))
    assert not list((tmp_path / "_meta" / "snapshots").glob("*.txt"))


def test_a_source_with_no_content_root_for_its_type_is_refused(tmp_path):
    cfg = corpus(tmp_path)
    with pytest.raises(ValueError, match="no content root"):
        ing.doc_path(dict(SRC_PDF, doc_type="agreement"), cfg)


# ---- which entries are fetched ----

@pytest.mark.parametrize("extra, want", [
    ({}, True), ({"stub": True, "stub_reason": "x"}, False), ({"watch_only": True}, False),
    ({"jurisdiction": "washington"}, False)])
def test_only_non_stub_non_watch_entries_of_the_state_are_ingested(extra, want):
    assert ing.ingestable(dict(SRC_PDF, **extra), "oregon") is want


def test_ingestable_takes_every_state_unless_one_is_named():
    oregon, wash = {"id": "a", "jurisdiction": "oregon"}, {"id": "b", "jurisdiction": "washington"}
    stub = {"id": "c", "jurisdiction": "washington", "stub": True}
    assert [ing.ingestable(s, None) for s in (oregon, wash, stub)] == [True, True, False]
    assert [ing.ingestable(s, "washington") for s in (oregon, wash)] == [False, True]


def test_run_reports_failures_and_keeps_going(tmp_path):
    cfg = corpus(tmp_path)
    srcs = [SRC_PDF, dict(SRC_PLAN, url="https://example.gov/refused"), SRC_HTML]
    routes = dict(ROUTES, **{"https://example.gov/refused": (403, b"")})
    with make_fetcher(cfg, routes) as f:
        done, failed = ing.run(srcs, f, False, cfg)
    assert [p.name for p in done] == ["or-eis-memo-cloud.md", "nv-handbook.md"]
    assert [i for i, _ in failed] == ["or-perkins-plan-2a"]


# ---- the bytes must be the instrument the seed entry cites (docs/spec.md, Corpus rules 10) ----

@pytest.mark.parametrize("title, identity_text, ok", [
    ("Mandatory Cloud Services", None, True),
    ("mandatory   cloud\nservices", None, True),               # case and spacing
    ("A Different Memo", None, False),
    ("Mandatory Cloud Services’", None, False),           # not the printed text
    ("Seed Title", "printed  title here", True),               # identity_text overrides the title
    ("Mandatory Cloud Services", "absent phrase", False),      # and is not OR-ed with it
])
def test_the_default_identity_check_needs_the_title_or_the_identity_text_in_the_bytes(title, identity_text, ok):
    text = "Mandatory Cloud Services\nPrinted Title Here\n"
    src = dict(SRC_PDF, title=title, **({"identity_text": identity_text} if identity_text else {}))
    if ok:
        ing.check_identity(src, text)
    else:
        with pytest.raises(ValueError, match="not the cited instrument"):
            ing.check_identity(src, text)


def test_every_doc_type_gets_the_default_check_and_a_firewall_page_is_refused(tmp_path):
    for doc_type in ("statute", "rule", "executive_order", "policy", "perkins_plan", "procedure"):
        src = dict(SRC_PDF, doc_type=doc_type, title="Executive Order 24-01")
        ing.check_identity(src, "Executive Order 24-01\nText")
        with pytest.raises(ValueError, match="not the cited instrument"):
            ing.check_identity(src, "Access Denied. Your request was blocked by the firewall.")


def test_a_page_that_is_not_the_cited_instrument_is_refused_and_leaves_nothing(tmp_path):
    cfg = corpus(tmp_path)
    wrong = dict(SRC_HTML, title="Some Other Handbook")
    with make_fetcher(cfg, ROUTES) as f:
        with pytest.raises(ValueError, match="not the cited instrument"):
            ing.ingest(wrong, f, False, cfg)
    assert not list(tmp_path.rglob("*.md"))
    assert not list((tmp_path / "_meta" / "snapshots").glob("*"))


# ---- --check: the committed files are what the ingester derives ----

def ingested(tmp_path):
    cfg = corpus(tmp_path)
    with make_fetcher(cfg, ROUTES) as f:
        done, failed = ing.run(ALL, f, False, cfg)
    assert not failed
    return cfg


def test_check_passes_on_freshly_ingested_files(tmp_path):
    cfg = ingested(tmp_path)
    assert ing.check(ALL, cfg) == []


def test_check_fails_when_the_committed_text_is_not_what_to_text_derives(tmp_path):
    cfg = ingested(tmp_path)
    txt = cfg.snapshot_dir / "nv-handbook.txt"
    txt.write_text(txt.read_text() + "an added line\n")
    out = ing.check(ALL, cfg)
    assert len(out) >= 1 and "nv-handbook" in out[0] and ".txt" in out[0]


def test_check_fails_when_the_document_body_drifts_from_the_text(tmp_path):
    cfg = ingested(tmp_path)
    doc = ing.doc_path(SRC_PLAN, cfg)
    doc.write_text(doc.read_text().replace("## Full text\n\n", "## Full text\n\nAn edited line.\n", 1))
    assert any("or-perkins-plan-2a" in m and "document" in m for m in ing.check(ALL, cfg))


def test_check_fails_on_a_missing_snapshot_or_document(tmp_path):
    cfg = ingested(tmp_path)
    ing.doc_path(SRC_HTML, cfg).unlink()
    (cfg.snapshot_dir / "or-eis-memo-cloud.pdf").unlink()
    out = ing.check(ALL, cfg)
    assert any("nv-handbook" in m for m in out) and any("or-eis-memo-cloud" in m for m in out)


def test_orphans_none_when_every_document_has_an_ingestable_entry_and_no_stub_has_one(tmp_path):
    cfg = ingested(tmp_path)
    assert ing.orphans(ALL, cfg) == []


def test_orphans_fails_when_an_entry_becomes_a_stub_but_its_document_stays(tmp_path):
    cfg = ingested(tmp_path)
    out = ing.orphans([SRC_PDF, SRC_HTML, dict(SRC_PLAN, stub=True, stub_reason="x")], cfg)
    assert any("or-perkins-plan-2a" in m and "stub" in m for m in out)


def test_orphans_fails_when_an_entry_is_removed_but_its_document_stays(tmp_path):
    cfg = ingested(tmp_path)
    out = ing.orphans([SRC_PDF, SRC_HTML], cfg)
    assert out and "or-perkins-plan-2a.md" in out[0] and "no ingestable seed entry" in out[0]


def test_orphans_ignores_watch_only_entries_with_no_document(tmp_path):
    cfg = ingested(tmp_path)
    watch = {"id": "w", "jurisdiction": "oregon", "doc_type": "policy", "watch_only": True}
    assert ing.orphans([*ALL, watch], cfg) == []


def test_check_cli_runs_offline_and_passes_on_this_repo_whatever_it_holds():
    r = subprocess.run([sys.executable, "-m", "src.ingest", "--check"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert re.search(r"ingest current: \d+ documents re-derived", r.stdout), r.stdout


def test_a_page_with_a_byte_that_cannot_be_decoded_stops_the_source_by_name_and_offset():
    """Washington's OSPI page, one byte windows-1252 leaves undefined spliced into its real bytes: derive stops with
    the source's id and the byte's offset instead of committing a replacement character."""
    from corpus_toolkit import config as config_mod
    sources = [s for _, g in config_mod.load_source_manifest_group_files(ing.CONFIG) for s in (g.get("sources") or [])]
    src = next(s for s in sources if s["id"] == "wa-ospi-cte-approval")
    raw = (ROOT / "_meta" / "snapshots" / "wa-ospi-cte-approval.html").read_bytes()
    at = raw.index(b"<body")
    with pytest.raises(ValueError, match=rf"wa-ospi-cte-approval.*byte 0x81 at offset {at}"):
        ing.derive(src, raw[:at] + b"\x81" + raw[at:])


def test_derive_refuses_a_text_with_a_replacement_character_whatever_reader_made_it():
    """#116 review: no path publishes U+FFFD. A reader may pass one through (a valid UTF-8 U+FFFD on a page or in poppler
    output); derive names the source and the place and refuses, so the source is never written with it."""
    page = (HANDBOOK + "An allocation of 5 �ons.\n").encode()
    with pytest.raises(ValueError, match=r"nv-handbook.*U\+FFFD.*5 �ons"):
        ing.derive(SRC_HTML, page)
    assert ing.derive(SRC_HTML, HANDBOOK.encode())[0] == "html"
