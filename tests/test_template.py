"""Seam: _meta/templates/document.md against this repo. The template is what documents.md tells agents to
start from; nothing else compares its `corpus:` with config.id (the toolkit fills it with setdefault)."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = (ROOT / "_meta" / "templates" / "document.md").read_text()


def test_the_template_names_this_corpus_not_a_sibling():
    corpus_id = yaml.safe_load((ROOT / "_meta" / "corpus.yml").read_text())["corpus"]["id"]
    assert re.search(rf'^corpus: "{re.escape(corpus_id)}"$', TEMPLATE, flags=re.M)
    assert "states-government-it" not in TEMPLATE


def test_the_template_points_only_at_files_and_keys_this_repo_has():
    assert "domain.yml `states`" not in TEMPLATE
    for m in re.findall(r"\bsrc/[\w/]+\.py", TEMPLATE):
        assert (ROOT / m).is_file(), m
