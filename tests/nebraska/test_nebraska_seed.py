"""Seam: the Nebraska seed list (_meta/sources/nebraska.yml) against the Nebraska hooks: every statute entry is one
the identity check can read, its id and url name the section its citation names, and no entry sets a date that was not read."""
from pathlib import Path

import yaml

from src.states import nebraska

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "nebraska.yml").read_text(encoding="utf-8"))["sources"]
STATUTES = [s for s in SEED if s["doc_type"] == "statute" and not s.get("watch_only")]
PATTERN = "https://nebraskalegislature.gov/laws/statutes.php?statute="    # printed as links by the State Board's Duties page


def problems(entries):
    out = []
    for s in entries:
        m = nebraska._CITE.fullmatch(s["citation"])
        if not m:
            out.append(f"{s['id']}: citation {s['citation']!r}")
            continue
        number = m.group(1)
        if s["id"] != "ne-rs-" + number.replace(".", "-"):
            out.append(f"{s['id']}: id does not name {number}")
        if s["url"] != PATTERN + number:
            out.append(f"{s['id']}: url does not name {number}")
    return out


def test_every_seeded_statute_cites_a_section_and_its_id_and_url_name_the_same_section():
    assert len(STATUTES) == 8
    assert problems(STATUTES) == []


def test_the_check_fails_on_an_entry_whose_url_names_another_section():
    broken = dict(STATUTES[0], url=PATTERN + "79-999")
    assert problems([broken]) == [f"{broken['id']}: url does not name 79-745"]


def test_every_stub_gives_a_reason_and_an_issuer_and_has_no_document():
    stubs = [s for s in SEED if s.get("stub")]
    assert len(stubs) >= 2
    for s in stubs:
        assert s["stub_reason"].strip() and s["issuing_body"].strip(), s["id"]
        assert not list(ROOT.glob(f"*/nebraska/{s['id']}.md")), s["id"]


def test_the_plan_is_a_stub_because_its_published_address_does_not_serve_it():
    plan = next(s for s in SEED if s["id"] == "ne-perkins-plan")
    assert plan["stub"] is True and plan["doc_type"] == "perkins_plan"
    assert "404" in plan["stub_reason"]


def test_no_nebraska_entry_sets_a_date_that_was_not_read():
    assert all(not s.get("last_verified") and not s.get("verified_by") for s in SEED)


def test_the_state_boards_career_and_technical_education_statute_is_seeded():
    """The Duties page lists 79-310 to 79-321 for 'Act as the State Board of Vocational Education'; 79-319 (additional
    powers) is the section that names career and technical education laws and funding."""
    assert any(s["id"] == "ne-rs-79-319" for s in STATUTES)


def test_the_monitoring_manuals_are_held_like_the_revision_workbook():
    """They are procedure (purposes, assurances, evidence), not a blank form: held, as the reVISION Workbook is."""
    by_id = {s["id"]: s for s in SEED}
    for i in ("ne-perkins-monitoring-manual-standalone", "ne-perkins-monitoring-manual-consortium",
              "ne-perkins-monitoring-manual-community-college", "ne-revision-workbook"):
        assert not by_id[i].get("stub"), i


def test_the_middle_grades_course_standards_are_held_and_tagged_for_the_middle_grades():
    held = [s for s in SEED if s["id"].startswith("ne-ms-") and not s.get("stub")]
    assert len(held) == 10      # 8 read from PDFs and the two Excel workbooks (ne-ms-business-entrepreneurship-standards, ne-ms-keyboarding-standards)
    assert all("level-middle-grades" in s["tags"] for s in held)
    assert "level-middle-grades" in next(s for s in SEED if s["id"] == "ne-cte-administrators-guide")["tags"]
