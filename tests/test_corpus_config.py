"""Seam: _meta/corpus.yml as the toolkit loads it (corpus_toolkit.config.load), the one reader that counts."""
from pathlib import Path

import yaml
from corpus_toolkit import config as config_mod

ROOT = Path(__file__).resolve().parent.parent
CFG = config_mod.load(ROOT / "_meta" / "corpus.yml")
RAW = yaml.safe_load((ROOT / "_meta" / "corpus.yml").read_text())
DOMAIN = yaml.safe_load((ROOT / "_meta" / "domain.yml").read_text())


def test_the_corpus_is_named_for_the_repo_and_is_a_document_corpus():
    assert CFG.id == "states-career-technical-education"
    assert CFG.archetype == "document"


def test_perkins_plan_is_a_declared_verbatim_doc_type_and_procedure_is_not_redeclared():
    assert CFG.extra_doc_types == {"perkins_plan": True}


def test_each_instrument_type_has_one_content_root_of_its_own():
    roots = {r.doc_type: r.path for r in CFG.content_roots}
    assert roots == {"statute": "statutes", "rule": "rules", "executive_order": "executive-orders",
                     "policy": "policies", "perkins_plan": "perkins-plans", "procedure": "procedures"}


def test_the_content_root_doc_types_are_the_domain_instrument_types():
    assert {r.doc_type for r in CFG.content_roots} == set(DOMAIN["instrument_types"])


def test_the_disclaimer_marker_and_front_door_are_set():
    assert CFG.disclaimer_marker == "NON-AUTHORITATIVE"
    assert CFG.authoritative_source.startswith("https://github.com/OregonAI/states-career-technical-education")


def test_provenance_thresholds_are_declared():
    assert RAW["provenance"]["coverage_fail_threshold"] == 0.70


def test_the_server_is_configured_under_mcp_and_no_field_is_hidden_under_plugins():
    # states-government-it#68: the toolkit reads extra_document_fields only from `mcp:`.
    assert RAW["mcp"]["server_name"] == "states-career-technical-education"
    assert "extra_document_fields" not in (RAW.get("plugins") or {})
    # whichever fields are declared, the toolkit reads exactly the ones under `mcp:`
    assert CFG.mcp_extra_document_fields == list(RAW["mcp"].get("extra_document_fields") or [])


def test_the_toolkit_would_serve_an_extra_field_declared_under_mcp(tmp_path):
    raw = dict(RAW, mcp=dict(RAW["mcp"], extra_document_fields=["text_source"]))
    (tmp_path / "_meta").mkdir()
    (tmp_path / "_meta" / "corpus.yml").write_text(yaml.safe_dump(raw))
    assert config_mod.load(tmp_path / "_meta" / "corpus.yml").mcp_extra_document_fields == ["text_source"]


def test_the_manifest_path_is_set_exactly_when_a_state_has_a_seed_file():
    # The toolkit refuses an empty manifest directory ("Refusing to report zero sources as success"), so
    # corpus-generate-status cannot run on it. Until the first state file exists the key is null; the
    # moment one exists it must be set, or the drift run and STATUS.md go blind to that state.
    states = sorted((ROOT / "_meta" / "sources").glob("*.yml"))
    if states:
        assert CFG.source_manifest_path == ROOT / "_meta" / "sources"
    else:
        assert CFG.source_manifest_path is None
