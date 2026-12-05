"""Seam: the seed list _meta/sources/new-york.yml. New York's official host (www.nysed.gov) is read through the chain supplement
(_meta/tls-chain/www.nysed.gov.pem) since 2026-12-05. These tests keep the list honest: what is a document, what is a stub and
why, what the owner must supply."""
from pathlib import Path
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "new-york.yml").read_text(encoding="utf-8"))
SOURCES = SEED["sources"]
DOCS = [s for s in SOURCES if not s.get("stub") and not s.get("watch_only")]
STUBS = [s for s in SOURCES if s.get("stub")]
ROOTS = {"statute": "statutes", "rule": "rules", "executive_order": "executive-orders", "policy": "policies",
         "perkins_plan": "perkins-plans", "procedure": "procedures"}


def test_the_plan_is_five_documents_cut_from_one_pdf_and_each_carries_the_four_levels():
    plan = [s for s in DOCS if s["doc_type"] == "perkins_plan"]
    assert [s["id"] for s in plan] == [f"ny-perkins-plan-{k}" for k in ("a", "b", "c", "d", "forms")]
    assert len({s["url"] for s in plan}) == 1 and all(s["format"] == "pdf" for s in plan)
    for s in plan:
        assert {"level-secondary", "level-postsecondary", "level-adult", "level-middle-grades"} <= set(s["tags"]), s["id"]
        assert s["slice"]["section_start"] == s["identity_text"], s["id"]
    ends = [s["slice"]["section_end_before"] for s in plan]
    starts = [s["slice"]["section_start"] for s in plan]
    assert starts[1:] == ends[:-1] and ends[-1] == "(end of file)"           # the blocks run on from one another, no gap


def test_the_plan_documents_say_the_edition_in_force_is_unverified():
    for s in SOURCES:
        if s["id"].startswith("ny-perkins-plan-"):
            assert "UNVERIFIED" in s["currency_note"], s["id"]


def test_every_document_is_read_from_the_departments_host_and_a_stub_is_not_a_document():
    for s in DOCS:
        assert urlsplit(s["url"]).hostname == "www.nysed.gov", s["id"]
    for s in STUBS:
        assert s["stub_reason"].strip() and s["issuing_body"].strip(), s["id"]
        assert not (ROOT / ROOTS[s["doc_type"]] / "new-york" / f"{s['id']}.md").exists(), s["id"]


def test_the_education_law_stub_names_the_refusal_it_got_and_that_nothing_else_was_tried():
    stub = next(s for s in STUBS if s["id"] == "ny-edn-4601")
    assert "Cloudflare managed challenge" in stub["stub_reason"] and "403" in stub["stub_reason"]
    assert "no retry, no other client" in stub["stub_reason"] and "no unofficial copy" in stub["stub_reason"]


def test_the_allocations_stub_keeps_its_snapshot_and_names_the_shared_reader_gap():
    stub = next(s for s in STUBS if s["id"] == "ny-perkins-allocations-2026-27")
    assert "pdf_to_text" in stub["stub_reason"] and "U+FFFD" in stub["stub_reason"]
    assert (ROOT / "_meta" / "snapshots" / "ny-perkins-allocations-2026-27.pdf").is_file()


def test_every_form_is_a_stub_by_type_and_names_the_page_that_printed_its_address():
    forms = [s for s in STUBS if s["id"].startswith(("ny-perkins-application-form", "ny-perkins-final-narrative-template",
                                                     "ny-perkins-clna-workbook", "ny-perkins-fund-use", "ny-cte-program-approval-workbook"))]
    assert len(forms) == 7
    for s in forms:
        assert "forms and blank templates" in s["stub_reason"] and "Page:" in s["stub_reason"], s["id"]


def test_a_cut_regulation_names_the_line_it_opens_on_and_the_two_markers():
    rules = [s for s in DOCS if s["doc_type"] == "rule"]
    assert {s["id"] for s in rules} == {"ny-nycrr-100-5-d-6", "ny-nycrr-100-4-c"}
    for s in rules:
        assert s["slice"]["section_start"] == s["identity_text"] and s["slice"]["section_end_before"], s["id"]


def test_the_verification_fields_stay_empty_and_no_page_is_watched():
    assert not any(k in s for s in SOURCES for k in ("last_verified", "verified_by"))
    assert not any(s.get("watch_only") for s in SOURCES)


def test_left_out_names_what_the_owner_must_supply_and_what_was_not_fetched():
    text = " ".join(item["text"] for item in SEED["left_out"])
    assert "The owner must supply" in text and "Education Law" in text and "Executive orders" in text
    assert "regents.nysed.gov" in text and "No index page is watched" in text
    assert "COVID-19" in text and "NOCTI cut score lists" in text and "instructional modules" in text


def test_data_fields_carry_no_caveat_that_belongs_in_a_currency_note():
    for s in SOURCES:
        for key in ("title", "citation"):
            assert "UNVERIFIED" not in s[key] and "ticket" not in s[key].lower(), (s["id"], key)
