"""Seam: the New Hampshire seed list (_meta/sources/new-hampshire.yml). The Department of Education's host refused the
Fetcher (HTTP 403), so the list holds one stub and no document: the stub must say why, with the refusal as the
Fetcher reported it, and must not claim anything that was read; every left-out item is recorded."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
FILE = ROOT / "_meta" / "sources" / "new-hampshire.yml"


def _seed():
    return yaml.safe_load(FILE.read_text(encoding="utf-8"))


def test_the_perkins_plan_is_a_stub_that_names_the_refusal_and_the_host():
    plan = next(s for s in _seed()["sources"] if s["id"] == "nh-perkins-plan")
    assert plan["stub"] is True and plan["doc_type"] == "perkins_plan" and plan["jurisdiction"] == "new-hampshire"
    assert "HTTP 403" in plan["stub_reason"] and "www.education.nh.gov" in plan["stub_reason"]
    assert plan["issuing_body"]


def test_the_plan_stub_carries_all_four_levels():
    plan = next(s for s in _seed()["sources"] if s["id"] == "nh-perkins-plan")
    assert {"level-secondary", "level-postsecondary", "level-adult", "level-middle-grades"} <= set(plan["tags"])


def test_nothing_unread_becomes_a_document_or_a_watch_entry():
    sources = _seed()["sources"]
    assert all(s.get("stub") for s in sources)
    assert not any(s.get("watch_only") for s in sources)


def test_the_unreached_instrument_types_are_recorded_as_left_out():
    leads = [item["text"] for item in _seed()["left_out"]]
    for lead in ("Perkins V plan files", "New Hampshire statutes", "Administrative rules", "Executive orders",
                 "State Board of Education and Community College System board policy", "Procedures that an instrument",
                 "A \"NEW HAMPSHIRE STATE PLAN 2020-2023\""):
        assert sum(t.startswith(lead) for t in leads) == 1, lead


def test_the_plan_item_records_the_issue_evidence_and_the_portal_nodes_as_leads():
    item = next(i["text"] for i in _seed()["left_out"] if i["text"].startswith("Perkins V plan files"))
    assert "may not" not in item
    assert "without Perkins" in item and "452041" in item and "585326" in item


def test_the_refusal_is_reported_as_the_fetcher_saw_it_with_no_curl_fallback_claim():
    plan = next(s for s in _seed()["sources"] if s["id"] == "nh-perkins-plan")
    assert "fell back" not in plan["stub_reason"] and "plain 403" in plan["stub_reason"]
    assert "fell back" not in FILE.read_text(encoding="utf-8")


def test_no_new_hampshire_entry_sets_a_date_that_was_not_read():
    assert all(not s.get("last_verified") and not s.get("verified_by") for s in _seed()["sources"])
