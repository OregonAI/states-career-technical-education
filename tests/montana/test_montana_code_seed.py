"""Seam: the Montana seed list's statute entries and the left_out record of the 2026-12-11 owner decision (issue #49):
the Code was seeded from the approved host, the Rules host answered with a script shell and was stopped, executive
orders stay a recorded gap."""
from pathlib import Path

import yaml

from src import ingest, states

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "montana.yml").read_text(encoding="utf-8"))
STATUTES = [s for s in SEED["sources"] if s["doc_type"] == "statute"]
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]
HEADER = "\n".join(l for l in (ROOT / "_meta" / "sources" / "montana.yml").read_text(encoding="utf-8").splitlines() if l.startswith("#"))
SEEDED = ["20-7-301", "20-7-303", "20-7-305", "20-7-306", "20-7-307", "20-7-308", "20-7-309", "20-7-320", "20-7-321",
          "20-7-328", "20-7-329", "20-7-330", "20-7-335", "20-15-105"]


def left(*needles):
    return next(i for i in LEFT_OUT if all(n in i for n in needles))


def test_the_fourteen_sections_are_seeded_from_the_codes_own_host():
    assert [s["citation"] for s in STATUTES] == [f"MCA {c}" for c in SEEDED]
    for s in STATUTES:
        assert s["url"].startswith("https://mca.legmt.gov/bills/mca/title_0200/")
        assert s["format"] == "html" and s["jurisdiction"] == "montana" and s["recheck"] == "quarterly"
        assert s["identity_text"].startswith(s["citation"].removeprefix("MCA ") + ". ")


def test_every_seeded_section_has_its_document_and_text_and_they_are_current():
    for s in STATUTES:
        assert (ROOT / "statutes" / "montana" / f"{s['id']}.md").is_file()
        assert (ROOT / "_meta" / "snapshots" / f"{s['id']}.html").is_file()
    assert ingest.check(STATUTES) == []


def test_every_document_text_is_the_reader_s_cut_of_its_snapshot():
    for s in STATUTES:
        raw = (ROOT / "_meta" / "snapshots" / f"{s['id']}.html").read_bytes()
        text = states.to_text(raw, "html", "statute", jurisdiction="montana", host="mca.legmt.gov")
        assert (ROOT / "_meta" / "snapshots" / f"{s['id']}.txt").read_text(encoding="utf-8") == text
        assert text.startswith(s["identity_text"])


def test_the_owner_approval_of_the_two_hosts_is_recorded_with_its_date():
    assert "2026-12-11, owner decision" in HEADER and "owner approved the host" in HEADER
    assert "https://archive.legmt.gov/bills/mca/" in HEADER and "https://rules.mt.gov/" in HEADER
    assert "redirected to https://mca.legmt.gov/bills/mca/" in HEADER
    assert "must supply" not in " ".join(LEFT_OUT) and "owner must supply" not in HEADER


def test_the_rules_host_is_recorded_as_stopped_with_its_status_bytes_and_date():
    i = left("rules.mt.gov", "script shell")
    for needle in ("HTTP 200", "894 bytes", "2026-12-11", "no other address", "no rule is seeded"):
        assert needle in i, needle
    assert len((ROOT / "tests" / "fixtures" / "montana" / "arm-root-script-shell.html").read_bytes()) == 894


def test_executive_orders_stay_a_recorded_gap():
    i = left("executive orders", "not approved")
    assert "gap recorded on 2026-12-04 stands" in i
    assert not [s for s in SEED["sources"] if s["doc_type"] == "executive_order"]


def test_the_sections_named_in_the_old_entry_are_each_seeded_or_left_out_with_a_reason():
    code = left("Montana Code Annotated, Title 20")
    for c in ("20-15-103", "20-15-108", "20-15-305", "20-7-310", "20-7-334"):
        assert c in code
    assert not [s for s in STATUTES if s["citation"] in ("MCA 20-15-103", "MCA 20-15-108", "MCA 20-15-305", "MCA 20-7-334")]
    for c in SEEDED:
        assert any(s["citation"] == f"MCA {c}" for s in STATUTES)


def test_the_header_claims_a_term_only_for_sections_that_print_one():
    assert "every entry relies on terms already in cte_terms" not in HEADER
    assert "20-15-105" in HEADER and "owner" in HEADER


def test_20_15_105_is_held_by_the_owner_ruling_of_2026_12_12_and_no_term_was_added():
    s = next(s for s in STATUTES if s["citation"] == "MCA 20-15-105")
    assert s["url"] == "https://mca.legmt.gov/bills/mca/title_0200/chapter_0150/part_0010/section_0050/0200-0150-0010-0050.html"
    assert s["identity_text"] == "20-15-105. Courses of instruction -- tuition and fees."
    assert "owner ruling 2026-12-12" in " ".join(s["why_relevant"].split())
    assert "career and technical, and adult postsecondary education" in " ".join(s["why_relevant"].split())
    assert not s.get("last_verified") and not s.get("verified_by")
    assert "not a new term" in HEADER and "owner ruling 2026-12-12" in HEADER
    terms = yaml.safe_load((ROOT / "_meta" / "domain.yml").read_text(encoding="utf-8"))["cte_terms"]
    assert not [t for t in terms if "adult postsecondary" in t or t == "agricultural education"]


def test_the_other_rulings_of_2026_12_12_are_recorded_in_left_out():
    for c in ("20-15-103", "20-15-108", "20-15-305"):
        assert c in left("Montana Code Annotated, Title 20")
    code = left("Montana Code Annotated, Title 20")
    assert "owner ruled on 2026-12-12" in code and "stay out" in code
    assert "agricultural education" in code and "not added as a term" in code and "20-7-334" in code
    arm = left("rules.mt.gov", "script shell")
    assert "2026-12-12" in arm and "no other official address" in arm
    assert "or elsewhere" not in arm and "until the owner supplies one" not in arm
    assert "2026-12-12" not in left("executive orders", "not approved")
