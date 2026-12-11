"""Seam: the Georgia seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "georgia.yml").read_text(encoding="utf-8"))
LEFT_OUT = [" ".join(i["text"].split()) for i in SEED["left_out"]]


def item(*needles):
    return next(i for i in LEFT_OUT if all(n in i for n in needles))


SOURCES = SEED["sources"]


def entry(sid):
    return next(e for e in SOURCES if e["id"] == sid)


def test_rural_teaching_apprenticeship_grant_160_1_4_323_is_seeded_with_its_deciding_sentence_and_the_decision():
    e = entry("ga-rule-160-1-4-323")
    assert e["slice"] == {"section_start": "Rule 160-1-4-.323 ", "section_end_before": "Rule 160-1-4-.324 "}
    assert e["url"] == "https://rules.sos.ga.gov/gac/160-1-4" and e["doc_type"] == "rule" and "stub" not in e
    assert e["title"] == "Rule 160-1-4-.323 Rural Teaching Apprenticeship Grant"
    # same held page and hash as its seeded sibling rules: no request was made for it
    assert e["sha256"] == entry("ga-rule-160-1-4-294")["sha256"]
    why = " ".join((e["why_relevant"] + " " + e["currency_note"]).split())
    assert "registered teaching apprenticeships and pre-apprenticeships in rural Georgia" in why
    assert "Grant funds must be used to develop or expand rural Georgia pre-apprenticeship programs or registered teaching apprenticeship programs" in why
    assert "supervisor's recommendation" in why and "owner on 2026-12-11" in why
    assert not e.get("last_verified") and not e.get("verified_by")


def names_323_as_left_out(text):
    return ".323" in text


def test_the_left_out_check_catches_323_wherever_it_is_named():
    assert names_323_as_left_out("rules .307 and .312 (two grants). Rule .323 is now seeded.")
    assert not names_323_as_left_out("rules .307 and .312 (two grants).")


def test_160_1_4_323_is_no_longer_left_out_but_307_and_312_still_are():
    left = " ".join(" ".join(LEFT_OUT).split())
    assert "Rule 160-1-4-.323 was read again" not in left and "stays out for now" not in left
    i = item("160-1-4", "rules .307 and .312 (")
    assert not names_323_as_left_out(i)