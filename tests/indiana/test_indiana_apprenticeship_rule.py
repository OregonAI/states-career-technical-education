"""Seam: the Indiana seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "indiana.yml").read_text(encoding="utf-8"))
SOURCES = {s["id"]: s for s in SEED["sources"]}
LEFT_OUT = " ".join(" ".join(i["text"].split()) for i in SEED["left_out"])


def test_the_1999_ivy_tech_apprenticeship_decision_is_held_as_a_commission_policy_at_the_address_the_policies_page_printed():
    s = SOURCES["in-che-ivy-tech-apprenticeship-1999"]
    assert not s.get("stub") and s["format"] == "pdf" and s["doc_type"] == "policy"
    assert s["url"] == "https://www.in.gov/dA/1972a8f417/9908015i.pdf?language_id=1"
    assert {"program-approval", "work-based-learning", "level-postsecondary"} <= set(s["tags"])
    assert "apprenticeship scope rule" in s["why_relevant"] and "2026-12-09" in s["why_relevant"]
    text = (ROOT / "_meta" / "snapshots" / "in-che-ivy-tech-apprenticeship-1999.txt").read_text(encoding="utf-8")
    assert "Friday, August 13, 1999" in text and "Key Academic Understandings" in text
    assert "approved as a Technical Certificate (T.C.) and as an Associate in Applied Science (A.A.S.)" in " ".join(text.split())


def test_the_left_out_item_no_longer_says_not_decided_and_records_the_policies_page_request():
    assert "it is an owner decision whether to seed it as a policy" not in LEFT_OUT
    assert "owner decision 2026-12-09" in LEFT_OUT and "in-che-ivy-tech-apprenticeship-1999" in LEFT_OUT


def test_the_1999_decision_records_that_its_listing_is_the_only_sign_it_is_in_force_and_that_it_names_1999_bodies():
    note = " ".join(SOURCES["in-che-ivy-tech-apprenticeship-1999"]["currency_note"].split())
    assert "only sign that it is in force is that listing" in note
    assert "Ivy Tech State College" in note and "Bureau of Apprenticeship and Training" in note and "1999 names" in note
