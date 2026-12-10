"""Seam: _meta/domain.yml, the domain pack, read as the seed check and the agents read it.

Expected values are literals taken from docs/spec.md (Scope and the tag table), never recomputed from
the file under test."""
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
DOMAIN = yaml.safe_load((ROOT / "_meta" / "domain.yml").read_text())

SPEC_TAGS = {
    "governance", "funding", "program-approval", "programs-of-study", "work-based-learning",
    "credentials", "credit-transfer", "accountability", "educators", "special-populations",
    "career-advising", "level-secondary", "level-postsecondary", "level-adult",
    "level-middle-grades", "combined-plan",
}
SPEC_TYPES = {"statute", "rule", "executive_order", "policy", "perkins_plan", "procedure"}


def test_the_tag_vocabulary_is_exactly_the_sixteen_tags_of_the_spec():
    assert set(DOMAIN["tags"]) == SPEC_TAGS
    assert len(DOMAIN["tags"]) == 16


@pytest.mark.parametrize("tag", sorted(SPEC_TAGS))
def test_every_tag_has_a_description(tag):
    assert isinstance(DOMAIN["tags"][tag], str) and DOMAIN["tags"][tag].strip()


def test_the_instrument_types_are_the_six_of_the_spec_each_described():
    assert set(DOMAIN["instrument_types"]) == SPEC_TYPES
    assert all(str(v).strip() for v in DOMAIN["instrument_types"].values())


def test_the_scope_statement_names_cte_and_perkins_v():
    scope = " ".join(DOMAIN["scope"].split())
    assert "career and technical education" in scope and "Perkins V" in scope


def test_the_inclusion_test_has_the_two_legs_obligated_party_and_subject():
    legs = DOMAIN["inclusion_test"]
    assert len(legs) == 2
    assert "obligated party" in legs[0].lower() and "state-level body" in legs[0]
    assert "licensing board" in legs[0]
    assert "section 3(5)" in legs[1]


def test_the_cte_term_list_holds_the_terms_the_spec_names_and_is_a_list_of_strings():
    terms = DOMAIN["cte_terms"]
    assert isinstance(terms, list) and all(isinstance(t, str) for t in terms)
    assert {"career and technical education", "technical education", "vocational",
            "tiered technical course"} <= set(terms)
    assert len(terms) == len(set(terms))


def test_the_system_mission_rule_covers_a_technical_college_only_system():
    rule = " ".join(DOMAIN["system_mission_rule"].split())
    assert "technical-college-only" in rule and "mission" in rule and "exceptions" in rule


def test_the_out_list_names_every_exclusion_of_the_spec():
    out = " ".join(DOMAIN["out_of_scope"]).lower()
    for needle in ("dual credit", "academic program approval", "student aid", "adult education",
                   "apprenticeship", "wioa title i", "customized training", "general k-12",
                   "individual colleges", "perkins v itself", "car narrative", "bills not yet enacted"):
        assert needle in out, needle


def test_domain_yml_lists_no_states_because_they_are_the_files_in_sources():
    assert "states" not in DOMAIN


OWNER_RULE = ("A section is held when it governs apprenticeship as part of a secondary or postsecondary CTE program; "
              "general labour-side apprenticeship law is left out.")


def test_the_apprenticeship_scope_rule_is_written_once_as_an_owner_ruling():
    rule = " ".join(" ".join(DOMAIN["out_of_scope"]).split())
    assert rule.count("Apprenticeship scope rule") == 1
    assert "owner ruling 2026-12-05" in rule


def test_the_owner_s_rule_stands_alone_and_the_builders_term_test_is_superseded_by_the_2026_12_09_decision():
    rule = " ".join(" ".join(DOMAIN["out_of_scope"]).split())
    spec = " ".join((ROOT / "docs" / "spec.md").read_text(encoding="utf-8").split())
    for text in (rule, spec):
        assert OWNER_RULE in text
        after = text.split(OWNER_RULE, 1)[1]
        assert "pending the owner" not in text
        assert "2026-12-09" in after and "Sure, apply the apprenticeship rule" in after
        assert "superseded" in after and "term test" in after and "does not decide" in after
