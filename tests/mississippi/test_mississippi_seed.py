"""Seam: the Mississippi seed list as the ingester and the shared check read it.

Mississippi holds no document yet: the Department of Education's host refused the Fetcher (HTTP 403), the 2024-2027
combined plan elects no Perkins, and no address of another Mississippi source was printed in any bytes fetched. The
state's entries are stubs and watched pages; a document appearing here without bytes behind it would be a defect."""
import yaml

from src import check_seed_list, ingest
from src.ingest_common import ROOT

SEED = ROOT / "_meta" / "sources" / "mississippi.yml"


def load():
    return yaml.safe_load(SEED.read_text(encoding="utf-8"))


def test_the_seed_list_passes_the_shared_check():
    domain = yaml.safe_load((ROOT / "_meta" / "domain.yml").read_text(encoding="utf-8"))
    assert check_seed_list.check(load(), domain) == []


def test_no_entry_becomes_a_document():
    assert [s["id"] for s in load()["sources"] if ingest.ingestable(s, "mississippi")] == []


def test_the_perkins_plan_is_a_stub_that_says_what_was_seen():
    plan = next(s for s in load()["sources"] if s["id"] == "ms-perkins-plan")
    assert plan["stub"] is True and plan["doc_type"] == "perkins_plan"
    assert "403" in plan["stub_reason"] and "452016" in plan["stub_reason"]


def test_the_watched_page_is_the_portal_plan_page_the_fixture_was_cut_from():
    watched = [s["url"] for s in load()["sources"] if s.get("watch_only")]
    assert watched == ["https://wioaplans.dol.gov/node/452016"]


def test_every_refused_host_is_named_in_the_left_out_record():
    text = " ".join(x["text"] for x in load()["left_out"])
    for host in ("www.mdek12.org", "www.dol.gov", "www2.ed.gov"):
        assert host in text


def test_the_watched_id_carries_the_watch_prefix_and_state_code():
    ids = [s["id"] for s in load()["sources"] if s.get("watch_only")]
    assert ids == ["watch-ms-perkins-plan-index"]


def test_the_watched_page_does_not_claim_to_show_a_new_edition():
    # The portal gives every edition and Mod its own node, so a 2026 plan would not appear on node/452016.
    watched = next(s for s in load()["sources"] if s.get("watch_only"))
    assert "plan map" in watched["why_relevant"]
    assert "2026 modification" not in watched["why_relevant"]
    left_out = " ".join(x["text"] for x in load()["left_out"])
    assert "not watched" in left_out and "plan map" in left_out


def test_the_stub_names_the_office_as_the_ticket_does():
    plan = next(s for s in load()["sources"] if s["id"] == "ms-perkins-plan")
    assert "lead for the eligible agency" not in plan["issuing_body"]
    assert "Board of Education" in plan["issuing_body"]


def test_left_out_does_not_name_an_apprenticeship_appendix():
    assert "apprenticeship" not in " ".join(x["text"] for x in load()["left_out"])
