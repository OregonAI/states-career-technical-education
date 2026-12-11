"""Seam: src.check_crosswalk.check(crosswalk, root) -> list of error strings (and problems(), its structural
part), and the committed _meta/perkins-crosswalk.yml read through it.

The one list of Guide items is src.check_crosswalk.GUIDE, taken from docs/research/07-plan-structure.md
section 1.1 (key = the Perkins V citation the Guide prints for the item); the tests below pin its size and
the rows that matter. The unit tests build a tiny tree and break one rule each, so every rule is shown able
to fail."""
import copy
import hashlib
from pathlib import Path

import pytest
import yaml

from src import check_crosswalk as c

ROOT = Path(__file__).resolve().parent.parent
STATES = ["oregon", "washington", "wisconsin", "minnesota"]


def write_doc(root, state, doc_id, text, doc_type="perkins_plan", jurisdiction=None, folder="perkins-plans"):
    d = root / folder / state
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{doc_id}.md").write_text(
        f"---\nid: {doc_id}\njurisdiction: {jurisdiction or state}\ndoc_type: {doc_type}\n---\n\n# T\n\n"
        f"## Full text\n\n{text}\n\n## Curator notes\n\nNOTES-ONLY-TEXT\n")


def write_seed(root, state, stubs=()):
    d = root / "_meta" / "sources"
    d.mkdir(parents=True, exist_ok=True)
    srcs = [{"id": f"{state[:2]}-perkins-plan-a", "doc_type": "perkins_plan"}]
    srcs += [{"id": s, "doc_type": "perkins_plan", "stub": True} for s in stubs]
    (d / f"{state}.yml").write_text(yaml.safe_dump({"sources": srcs, "left_out": []}))


@pytest.fixture
def tree(tmp_path):
    write_doc(tmp_path, "oregon", "or-perkins-plan-a",
              "Intro line\nAchieving Our Vision\nThe state consulted\n  with over 1,000 partners.\nAfter")
    write_doc(tmp_path, "washington", "wa-perkins-plan-a", "Section 122 (c)\nWe consulted everyone.")
    write_seed(tmp_path, "oregon", stubs=["or-perkins-plan-portal"])
    write_seed(tmp_path, "washington", stubs=["wa-perkins-plan-portal"])
    return tmp_path


def good():
    answered = {"coverage": "answered", "answers": [
        {"doc": "or-perkins-plan-a", "heading": "Achieving Our Vision",
         "quote": "The state consulted with over 1,000 partners."}]}
    none = {"coverage": "none", "gap": {"kind": "no-passage", "text": "No such passage."}}
    stubbed = {"coverage": "none", "gap": {"kind": "stub", "stub": "wa-perkins-plan-portal",
                                           "text": "Held in the Perkins portal."}}
    return {
        "items": [
            {"key": "A", "guide": "I", "topic": "t", "states": {"oregon": answered, "washington": stubbed}},
            {"key": "B", "guide": "II", "topic": "t", "states": {"oregon": none, "washington": {
                "coverage": "answered", "answers": [{"doc": "wa-perkins-plan-a", "heading": "Section 122 (c)",
                                                     "quote": "We consulted everyone."}]}}},
        ],
    }


def run(cw, tree):
    """Problems of `cw` against the tree. The documents block is stamped from the tree first, unless the
    test sets one itself, so each test breaks one rule and the hash rule has its own tests below."""
    if "documents" not in cw:
        cw["documents"] = c.document_hashes(cw, tree, ["oregon", "washington"])
    return c.problems(cw, tree, expected_keys=["A", "B"], states=["oregon", "washington"])


def test_a_clean_crosswalk_has_no_problems(tree):
    assert run(good(), tree) == []


def test_a_document_id_that_does_not_exist_is_reported(tree):
    cw = good()
    cw["items"][0]["states"]["oregon"]["answers"][0]["doc"] = "or-perkins-plan-zzz"
    assert any("or-perkins-plan-zzz" in p for p in run(cw, tree))


def test_a_document_of_another_state_is_reported(tree):
    cw = good()
    cw["items"][0]["states"]["oregon"]["answers"][0]["doc"] = "wa-perkins-plan-a"
    assert any("wa-perkins-plan-a" in p and "oregon" in p for p in run(cw, tree))


def test_a_quote_not_in_the_named_document_is_reported(tree):
    cw = good()
    cw["items"][0]["states"]["oregon"]["answers"][0]["quote"] = "The state never said this."
    assert any("quote" in p and "never said" in p for p in run(cw, tree))


def test_a_heading_not_in_the_named_document_is_reported(tree):
    cw = good()
    cw["items"][0]["states"]["oregon"]["answers"][0]["heading"] = "Achieving Nothing"
    assert any("heading" in p and "Achieving Nothing" in p for p in run(cw, tree))


def test_a_quote_that_comes_before_its_heading_is_reported(tree):
    cw = good()
    cw["items"][0]["states"]["oregon"]["answers"][0]["quote"] = "Intro line"
    assert any("before" in p for p in run(cw, tree))


def test_text_outside_the_full_text_section_does_not_count(tree):
    cw = good()
    cw["items"][0]["states"]["oregon"]["answers"][0]["quote"] = "NOTES-ONLY-TEXT"
    assert any("quote" in p for p in run(cw, tree))


def test_a_guide_item_missing_is_reported(tree):
    cw = good()
    del cw["items"][1]
    assert any("B" in p and "missing" in p for p in run(cw, tree))


def test_a_guide_item_twice_is_reported(tree):
    cw = good()
    cw["items"].append(copy.deepcopy(cw["items"][0]))
    assert any("A" in p and "twice" in p for p in run(cw, tree))


def test_an_item_that_is_not_a_guide_item_is_reported(tree):
    cw = good()
    cw["items"][1]["key"] = "Z"
    assert any("Z" in p for p in run(cw, tree))


def test_a_state_left_out_of_an_item_is_reported(tree):
    cw = good()
    del cw["items"][0]["states"]["washington"]
    assert any("washington" in p and "A" in p for p in run(cw, tree))


def test_none_without_a_gap_is_reported(tree):
    cw = good()
    del cw["items"][1]["states"]["oregon"]["gap"]
    assert any("gap" in p for p in run(cw, tree))


def test_a_stub_gap_must_name_a_stub_of_that_state(tree):
    cw = good()
    cw["items"][0]["states"]["washington"]["gap"]["stub"] = "wa-perkins-plan-a"
    assert any("stub" in p and "wa-perkins-plan-a" in p for p in run(cw, tree))
    cw = good()
    cw["items"][0]["states"]["washington"]["gap"]["stub"] = "or-perkins-plan-portal"
    assert any("stub" in p and "or-perkins-plan-portal" in p for p in run(cw, tree))


def test_an_answered_item_with_no_answer_is_reported(tree):
    cw = good()
    cw["items"][0]["states"]["oregon"]["answers"] = []
    assert any("answers" in p for p in run(cw, tree))


def test_a_none_item_that_lists_answers_is_reported(tree):
    cw = good()
    cw["items"][1]["states"]["oregon"]["answers"] = cw["items"][0]["states"]["oregon"]["answers"]
    assert any("answers" in p for p in run(cw, tree))


def test_a_related_passage_is_checked_like_an_answer_and_says_why(tree):
    cw = good()
    rel = {"doc": "or-perkins-plan-a", "heading": "Achieving Our Vision", "quote": "After", "why": "Looks close."}
    cw["items"][1]["states"]["oregon"]["related"] = [rel]
    assert run(cw, tree) == []
    cw["items"][1]["states"]["oregon"]["related"] = [dict(rel, quote="Not in the text.")]
    assert any("related 1" in p and "quote" in p for p in run(cw, tree))
    cw["items"][1]["states"]["oregon"]["related"] = [{k: v for k, v in rel.items() if k != "why"}]
    assert any("related 1" in p and "why" in p for p in run(cw, tree))


def test_a_listed_stub_that_is_not_a_stub_of_the_state_is_reported(tree):
    cw = good()
    cw["stubs"] = {"oregon": {"or-perkins-plan-portal": "x"}, "washington": {"or-perkins-plan-portal": "x"}}
    assert any("stubs" in p and "washington" in p for p in run(cw, tree))
    cw["stubs"] = {"oregon": {"or-perkins-plan-portal": "x"}, "washington": {"wa-perkins-plan-portal": "x"}}
    assert run(cw, tree) == []


def test_an_unknown_coverage_value_is_reported(tree):
    cw = good()
    cw["items"][0]["states"]["oregon"]["coverage"] = "present"
    assert any("coverage" in p for p in run(cw, tree))


def test_a_document_that_is_not_a_perkins_plan_is_reported(tree):
    write_doc(tree, "oregon", "or-a-procedure", "Achieving Our Vision\nThe state consulted", doc_type="procedure")
    cw = good()
    cw["items"][0]["states"]["oregon"]["answers"][0]["doc"] = "or-a-procedure"
    assert any("or-a-procedure" in p and "perkins_plan" in p for p in run(cw, tree))


def test_a_document_whose_jurisdiction_is_another_state_is_reported(tree):
    write_doc(tree, "oregon", "or-misfiled", "Achieving Our Vision\nThe state consulted", jurisdiction="washington")
    cw = good()
    cw["items"][0]["states"]["oregon"]["answers"][0]["doc"] = "or-misfiled"
    assert any("or-misfiled" in p and "oregon" in p for p in run(cw, tree))


def test_an_answered_item_that_also_gives_a_gap_is_reported(tree):
    cw = good()
    cw["items"][0]["states"]["oregon"]["gap"] = {"kind": "no-passage", "text": "Something missing."}
    assert any("answered" in p and "gap" in p for p in run(cw, tree))


def test_a_gap_kind_that_is_not_known_is_reported(tree):
    cw = good()
    cw["items"][1]["states"]["oregon"]["gap"]["kind"] = "other"
    assert any("kind" in p for p in run(cw, tree))


def test_a_gap_with_empty_text_is_reported(tree):
    cw = good()
    cw["items"][1]["states"]["oregon"]["gap"]["text"] = "  "
    assert any("text" in p for p in run(cw, tree))


def test_a_related_passage_may_be_a_held_procedure_of_the_same_state_and_no_other(tree):
    write_doc(tree, "oregon", "or-guide", "How to apply", doc_type="procedure", folder="procedures")
    write_doc(tree, "washington", "wa-guide", "How to apply", doc_type="procedure", folder="procedures")
    rel = {"doc": "or-guide", "heading": "How to apply", "quote": "How to apply", "why": "A guide, not the plan."}
    cw = good()
    cw["items"][1]["states"]["oregon"]["related"] = [rel]
    assert run(cw, tree) == []
    cw["items"][1]["states"]["oregon"]["related"] = [dict(rel, doc="wa-guide")]
    assert any("wa-guide" in p for p in run(cw, tree))


def test_an_answer_may_not_be_a_procedure_even_of_the_same_state(tree):
    write_doc(tree, "oregon", "or-guide", "How to apply", doc_type="procedure", folder="procedures")
    cw = good()
    cw["items"][0]["states"]["oregon"]["answers"] = [{"doc": "or-guide", "heading": "How to apply",
                                                      "quote": "How to apply"}]
    assert any("or-guide" in p and "perkins_plan" in p for p in run(cw, tree))


def test_a_key_that_is_a_prefix_of_another_is_not_that_row(tree):
    cw = good()
    cw["items"][1]["key"] = "A"
    problems = c.problems(cw, tree, expected_keys=["A", "AB"], states=["oregon", "washington"])
    assert any("'AB'" in p and "missing" in p for p in problems)
    assert any("'A'" in p and "twice" in p for p in problems)


# --- the document hashes: a changed plan must not leave "none" cells standing ----------------------------


def sha(text):
    return hashlib.sha256(" ".join(text.split()).encode()).hexdigest()


OR_TEXT = "Intro line\nAchieving Our Vision\nThe state consulted\n  with over 1,000 partners.\nAfter"


def test_the_hash_of_a_document_is_the_sha256_of_its_collapsed_full_text(tree):
    got = c.document_hashes(good(), tree, ["oregon", "washington"])
    assert got["or-perkins-plan-a"] == sha(OR_TEXT)
    assert got["wa-perkins-plan-a"] == sha("Section 122 (c)\nWe consulted everyone.")


def test_text_outside_the_full_text_section_does_not_change_the_hash(tree):
    before = c.document_hashes(good(), tree, ["oregon", "washington"])
    path = tree / "perkins-plans" / "oregon" / "or-perkins-plan-a.md"
    path.write_text(path.read_text().replace("NOTES-ONLY-TEXT", "Other notes."))
    assert c.document_hashes(good(), tree, ["oregon", "washington"]) == before


def test_a_plan_whose_text_changed_fails_and_says_to_re_review_that_state(tree):
    cw = good()
    cw["documents"] = c.document_hashes(cw, tree, ["oregon", "washington"])
    assert run(cw, tree) == []
    path = tree / "perkins-plans" / "oregon" / "or-perkins-plan-a.md"
    path.write_text(path.read_text().replace("After", "After, and a new passage the crosswalk never saw."))
    msgs = [p for p in run(cw, tree) if "or-perkins-plan-a" in p]
    assert msgs and "re-review" in msgs[0] and "oregon" in msgs[0] and "--stamp" in msgs[0]


def test_a_plan_that_is_not_quoted_anywhere_is_hashed_too(tree):
    write_doc(tree, "oregon", "or-perkins-plan-appendix", "Nothing quoted from here.")
    cw = good()
    cw["documents"] = {"or-perkins-plan-a": sha(OR_TEXT),
                       "wa-perkins-plan-a": sha("Section 122 (c)\nWe consulted everyone.")}
    assert any("or-perkins-plan-appendix" in p and "no recorded hash" in p for p in run(cw, tree))


def test_a_recorded_hash_for_a_document_no_longer_tracked_is_reported(tree):
    cw = good()
    cw["documents"] = dict(c.document_hashes(cw, tree, ["oregon", "washington"]), **{"or-gone": "0" * 64})
    assert any("or-gone" in p for p in run(cw, tree))


def test_stamping_records_the_hashes_and_is_idempotent(tree):
    cw = good()
    text = "states:\n- oregon\nitems: []\n"
    stamped = c.stamp_text(text, c.document_hashes(cw, tree, ["oregon", "washington"]))
    again = c.stamp_text(stamped, c.document_hashes(cw, tree, ["oregon", "washington"]))
    assert stamped == again
    assert yaml.safe_load(stamped)["documents"]["or-perkins-plan-a"] == sha(OR_TEXT)
    assert stamped.startswith(text)


# --- the declared counts ---------------------------------------------------------------------------------


def test_declared_counts_that_differ_from_the_rows_are_reported():
    cw = good()
    cw["states"] = ["oregon", "washington"]
    cw["coverage"] = c.summary(cw)
    assert c.coverage_problems(cw) == []
    cw["coverage"]["oregon"]["answered"] += 1
    assert any("oregon" in p for p in c.coverage_problems(cw))


def test_summary_of_a_row_that_misses_a_state_does_not_raise():
    cw = good()
    cw["states"] = ["oregon", "washington"]
    del cw["items"][0]["states"]["washington"]
    assert c.summary(cw)["washington"] == {"answered": 1, "partial": 0, "none": 0}


def test_check_reports_a_missing_state_instead_of_raising(tree):
    cw = good()
    cw["states"] = ["oregon", "washington"]
    cw["coverage"] = {}
    del cw["items"][0]["states"]["washington"]
    cw["documents"] = c.document_hashes(cw, tree, ["oregon", "washington"])
    got = c.check(cw, tree, expected_keys=["A", "B"], states=["oregon", "washington"])
    assert any("washington" in p and "missing" in p for p in got)


# --- the committed crosswalk -------------------------------------------------------------------------

CW = yaml.safe_load((ROOT / "_meta" / "perkins-crosswalk.yml").read_text())


def test_the_guide_has_thirty_five_rows_each_key_once():
    assert len(c.GUIDE) == 35 and len({k for k, _ in c.GUIDE}) == 35
    assert c.GUIDE_KEYS == [k for k, _ in c.GUIDE]


def test_the_two_rows_without_a_statutory_citation_are_the_named_exceptions():
    # Note 07 section 1.1 prints 34 CFR 76.104 for III.B; III.C (four forms) prints no single citation.
    keyed = {number: key for key, number in c.GUIDE}
    assert keyed["III.B"] == "34 CFR 76.104" and keyed["III.C"] == "Guide III.C"
    assert keyed["II.A.2"] == "122(e)" and keyed["IV"] == "112" and keyed["V"] == "113(b)"


def test_every_guide_item_appears_once_with_its_guide_number():
    assert [(i["key"], i["guide"]) for i in CW["items"]] == c.GUIDE


def test_the_crosswalk_covers_the_four_pilot_states():
    assert CW["states"] == STATES


def test_the_committed_crosswalk_has_no_problems():
    assert c.check(CW, ROOT) == []
