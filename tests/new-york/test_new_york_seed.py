"""Seam: the seed list _meta/sources/new-york.yml. New York's official host (www.nysed.gov) failed the Fetcher's TLS
verification, so no instrument was read: the list holds one stub and no document. These tests keep it honest."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "new-york.yml").read_text(encoding="utf-8"))
SOURCES = SEED["sources"]


def test_nothing_is_held_as_a_document_because_no_byte_was_read():
    assert SOURCES and all(s.get("stub") or s.get("watch_only") for s in SOURCES)


def test_every_stub_gives_a_true_reason_naming_the_host_and_the_refusal():
    for s in SOURCES:
        if s.get("stub"):
            assert "www.nysed.gov" in s["stub_reason"] and "TLS chain incomplete" in s["stub_reason"], s["id"]
            assert s["issuing_body"].strip(), s["id"]


def test_no_document_file_exists_for_a_stub():
    for s in SOURCES:
        for root in ("statutes", "rules", "executive-orders", "policies", "perkins-plans", "procedures"):
            assert not (ROOT / root / "new-york" / f"{s['id']}.md").exists(), s["id"]


def test_the_plan_stub_carries_the_four_levels_and_the_verification_fields_stay_empty():
    plan = next(s for s in SOURCES if s["doc_type"] == "perkins_plan")
    assert {"level-secondary", "level-postsecondary", "level-adult", "level-middle-grades"} <= set(plan["tags"])
    assert not any(k in s for s in SOURCES for k in ("last_verified", "verified_by"))


def test_left_out_names_what_the_owner_must_supply():
    text = " ".join(item["text"] for item in SEED["left_out"])
    assert "_meta/tls-chain/www.nysed.gov.pem" in text and "owner must supply" in text


def test_stub_format_matches_the_source_at_its_url_not_the_file_it_may_lead_to():
    for s in SOURCES:
        if s["url"].rstrip("/").rsplit("/", 1)[-1].endswith(".pdf"):
            assert s["format"] == "pdf", s["id"]
        else:
            assert s["format"] == "html", s["id"]


def test_data_fields_carry_no_caveat_and_no_unfetched_edition_date():
    # Title, citation and issuing_body flow into graph and MCP output; caveats belong in stub_reason only.
    for s in SOURCES:
        for key in ("title", "citation", "issuing_body"):
            value = s[key].lower()
            assert "(" not in value and "ticket" not in value and "not confirmed" not in value, (s["id"], key)
        assert "2025" not in s["title"] and "2025" not in s["citation"], s["id"]


def test_issuing_body_names_only_the_host_the_url_is_on():
    for s in SOURCES:
        assert s["issuing_body"] == "www.nysed.gov", s["id"]
