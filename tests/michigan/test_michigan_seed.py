"""Seam: the Michigan seed list (_meta/sources/michigan.yml) against the Michigan hooks: every section entry is one the
identity check can read, its id and url name the same section, and the entries that could not be read are stubs
with a reason."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "michigan.yml").read_text(encoding="utf-8"))["sources"]
SECTIONS = [s for s in SEED if re.fullmatch(r"MCL \d+\.\d+[a-z]?", s["citation"])]


def test_every_seeded_section_has_an_id_and_url_naming_its_section_number():
    assert SECTIONS
    for s in SECTIONS:
        number = s["citation"].removeprefix("MCL ")
        dashed = number.replace(".", "-")
        assert s["id"] == f"mi-mcl-{dashed}", s["id"]
        assert s["url"] == f"https://www.legislature.mi.gov/Laws/MCL?objectName=mcl-{dashed}", s["id"]
        assert s["doc_type"] == "statute" and s["format"] == "html"
        assert s["identity_text"], f"{s['id']}: the section's printed caption is what the page must print"


def test_the_only_stub_is_the_perkins_plan_the_host_refused_and_the_order_is_a_document():
    # Executive Order No. 2007-4 was a stub until the shared reader could read its layout table (#97); its snapshot
    # was restored from git history on 2026-12-05 and the order became a document.
    stubs = {s["id"]: s for s in SEED if s.get("stub")}
    assert sorted(stubs) == ["mi-perkins-plan"]
    plan = stubs["mi-perkins-plan"]
    assert "403" in plan["stub_reason"] and "NOT confirmed" in plan["stub_reason"]
    assert plan["doc_type"] == "perkins_plan" and plan["issuing_body"]
    order = next(s for s in SEED if s["id"] == "mi-eo-2007-04")
    assert order["doc_type"] == "executive_order" and order["url"].endswith("objectName=2007-EO-04")


def test_every_watch_entry_is_an_index_page_and_not_a_document():
    watch = [s for s in SEED if s.get("watch_only")]
    assert watch and all(s["id"].startswith("watch-mi-") for s in watch)


def test_no_michigan_entry_sets_a_date_that_was_not_read():
    assert all(not s.get("last_verified") and not s.get("verified_by") for s in SEED)
