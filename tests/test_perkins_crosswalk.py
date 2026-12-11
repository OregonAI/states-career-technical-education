"""Seam: src.check_crosswalk.problems(crosswalk, root, expected_keys) -> list of error strings, and the
committed _meta/perkins-crosswalk.yml read through it.

The expected Guide items are literals taken from docs/research/07-plan-structure.md section 1.1 (key =
the Perkins V citation the Guide prints for the item, never recomputed from the file under test). The
unit tests build a tiny tree and break one rule each, so every rule is shown able to fail."""
import copy
from pathlib import Path

import pytest
import yaml

from src import check_crosswalk as c

ROOT = Path(__file__).resolve().parent.parent
STATES = ["oregon", "washington", "wisconsin", "minnesota"]

# The 35 rows of note 07 section 1.1 (29 narrative items, the cover page, III.A, III.B, III.C, IV, V).
# (key, Guide number). III.B and III.C print no statutory citation, so they are keyed by Guide number.
GUIDE = [
    ("3(18)", "I"),
    ("122(c)", "II.A.1"), ("122(e)", "II.A.2"), ("122(d)(14)", "II.A.3"),
    ("122(d)(1)", "II.B.1.a"), ("122(d)(2)", "II.B.1.b"), ("122(d)(3)", "II.B.1.c"),
    ("122(d)(7)", "II.B.1.d"),
    ("122(d)(4)(A)", "II.B.2.a"), ("122(d)(4)(B)", "II.B.2.b"), ("122(d)(4)(C)", "II.B.2.c"),
    ("122(d)(4)(D)", "II.B.2.d"), ("122(d)(12)", "II.B.2.e"), ("134(b)", "II.B.2.f"),
    ("134(c)", "II.B.2.g"), ("135(b)", "II.B.2.h"),
    ("122(d)(9)", "II.B.3.a"), ("122(d)(6)", "II.B.4.a"),
    ("122(d)(5)", "II.C.1"), ("122(d)(8)", "II.C.2"), ("131(a)(3)", "II.C.3"), ("131(b)", "II.C.4"),
    ("132(b)", "II.C.5"), ("112(c)", "II.C.6"), ("211(b)(1)(D)", "II.C.7"),
    ("113(b)(2)(A)(iv)", "II.D.1"), ("113(b)(3)(A)(i)(I)", "II.D.2"), ("122(d)(10)", "II.D.3"),
    ("113(b)(3)(B)(iii)", "II.D.4"), ("122(d)(11)", "II.D.5"),
    ("122(a)(4), 122(d)(13)", "III.A"), ("Guide III.B", "III.B"), ("Guide III.C", "III.C"),
    ("112", "IV"), ("113(b)", "V"),
]
KEYS = [k for k, _ in GUIDE]


def write_doc(root, state, doc_id, text, doc_type="perkins_plan"):
    d = root / "perkins-plans" / state
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{doc_id}.md").write_text(
        f"---\nid: {doc_id}\njurisdiction: {state}\ndoc_type: {doc_type}\n---\n\n# T\n\n"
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


# --- the committed crosswalk -------------------------------------------------------------------------

CW = yaml.safe_load((ROOT / "_meta" / "perkins-crosswalk.yml").read_text())


def test_the_expected_list_is_the_thirty_five_rows_of_note_07():
    assert len(KEYS) == 35 and len(set(KEYS)) == 35


def test_every_guide_item_appears_once_with_its_guide_number():
    assert [(i["key"], i["guide"]) for i in CW["items"]] == GUIDE


def test_the_crosswalk_covers_the_four_pilot_states():
    assert CW["states"] == STATES


def test_the_committed_crosswalk_has_no_problems():
    assert c.problems(CW, ROOT, expected_keys=KEYS, states=STATES) == []


def test_the_declared_coverage_counts_are_the_counts_of_the_items():
    got = c.summary(CW)
    assert got == CW["coverage"]
    for s in STATES:
        assert sum(got[s].values()) == 35
