"""Seam: src.ingest.frontmatter_for and _meta/corpus.yml. Spec, Corpus rules 3: an Oregon document copied from an
instrument executive-regulatory-frameworks (ERF) also holds records that ERF's id. The seed entry carries it as one
id (a section or a rule) or a list (a chapter or a division of many); the document carries it as the seed has it,
and the server serves the field."""
from corpus_toolkit.repo import parse_frontmatter

from seedutil import make_corpus, make_fetcher
from src import ingest as ing
from src.ingest_common import CONFIG
from test_ingest import ROUTES, SRC_PDF


def fm_of(tmp_path, **extra):
    src = {**SRC_PDF, **extra}
    cfg = make_corpus(tmp_path, [src])
    with make_fetcher(cfg, ROUTES) as f:
        path = ing.ingest(src, f, False, cfg)
    return parse_frontmatter(path)[0]


def test_a_single_erf_id_is_copied_to_the_document(tmp_path):
    assert fm_of(tmp_path, erf_id="ors-327.372")["erf_id"] == "ors-327.372"


def test_a_list_of_erf_ids_is_copied_in_order(tmp_path):
    assert fm_of(tmp_path, erf_id=["ors-344.055", "ors-344.059"])["erf_id"] == ["ors-344.055", "ors-344.059"]


def test_an_entry_with_no_erf_id_gets_no_field(tmp_path):
    assert "erf_id" not in fm_of(tmp_path)


def test_the_server_is_configured_to_serve_erf_id():
    assert "erf_id" in CONFIG.mcp_extra_document_fields


def test_check_reports_an_erf_id_that_is_not_the_seed_entrys(tmp_path):
    src = {**SRC_PDF, "erf_id": "ors-327.372"}
    cfg = make_corpus(tmp_path, [src])
    with make_fetcher(cfg, ROUTES) as f:
        path = ing.ingest(src, f, False, cfg)
    assert ing.check([src], cfg) == []
    path.write_text(path.read_text().replace("erf_id: ors-327.372", "erf_id: ors-999.999"))     # hand edit
    assert any("erf_id" in m and "ors-999.999" in m for m in ing.check([src], cfg))
    path.write_text(path.read_text().replace("erf_id: ors-999.999", "erf_id: ors-327.372"))
    assert ing.check([src], cfg) == []
    assert any("erf_id" in m for m in ing.check([{**src, "erf_id": ["ors-1.1", "ors-1.2"]}], cfg))   # seed changed, no re-ingest
    assert any("erf_id" in m for m in ing.check([{k: v for k, v in src.items() if k != "erf_id"}], cfg))
