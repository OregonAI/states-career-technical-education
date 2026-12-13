"""Seam: src.eval_questions (validate, run_leg, build_baseline, check, main) and the committed files under
_meta/eval/. Each test states one thing the expected-documents check owes the owner. Built in the shape of
states-government-it's tests/test_eval_questions.py (PR #63)."""
import re
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
NOTE = REPO / "docs" / "research" / "05-analyst-questions.md"

# Level words in the note's "**Level:**" line, and the repo tags they stand for (_meta/domain.yml).
LEVEL_WORDS = {"Both": ["level-secondary", "level-postsecondary"], "Post": ["level-postsecondary"],
               "Sec": ["level-secondary"], "Post (adult)": ["level-postsecondary", "level-adult"]}


def note_questions() -> dict:
    """{number: {"text", "tags", "level words"}} read from the research note's section 3, independently of the
    code under test."""
    text = NOTE.read_text(encoding="utf-8")
    sec = text.split("## 3. The questions", 1)[1].split("\n## 4. ", 1)[0]
    out = {}
    for block in re.split(r"^### Q(?=\d+\. )", sec, flags=re.M)[1:]:
        number = int(re.match(r"(\d+)\. ", block).group(1))
        level = re.search(r"^\*\*Level:\*\* (.+?)\. \*\*Tags:\*\* (.+?)\. \*\*From 03", block, re.M)
        question = re.search(r"^\*\*Question\.\*\* (.+)$", block, re.M)
        out[number] = {"text": question.group(1).strip(), "level": level.group(1),
                       "heading": re.match(r"\d+\. (.+)", block).group(1).strip(),
                       "tags": re.findall(r"`([a-z-]+)`", level.group(2))}
    return out


def committed_questions() -> list:
    return yaml.safe_load((REPO / "_meta" / "eval" / "questions.yml").read_text(encoding="utf-8"))["questions"]


def test_the_note_holds_twenty_four_questions():
    assert sorted(note_questions()) == list(range(1, 25))


def test_committed_questions_are_the_24_of_the_research_note_verbatim():
    want = note_questions()
    got = {q["number"]: q["text"] for q in committed_questions()}
    assert got == {n: v["text"] for n, v in want.items()}


def test_each_question_carries_the_notes_tags_and_level_from_the_repos_vocabulary():
    vocabulary = set(yaml.safe_load((REPO / "_meta" / "domain.yml").read_text(encoding="utf-8"))["tags"])
    want = note_questions()
    for q in committed_questions():
        n = q["number"]
        assert q["tags"] == want[n]["tags"], n
        assert q["level"] == LEVEL_WORDS[want[n]["level"]], n
        assert set(q["tags"]) | set(q["level"]) <= vocabulary, n


def test_each_question_carries_the_notes_short_heading_verbatim():
    want = note_questions()
    for q in committed_questions():
        assert q["heading"] == want[q["number"]]["heading"], q["number"]
    assert want[2]["heading"] == "Secondary and postsecondary shares of Perkins formula funds"


# ---- a tiny corpus with real documents on disk -------------------------------------------------------

from src import eval_questions as ev  # noqa: E402  (the seam under test; absent until the module exists)

DOC_OR = ("The Department shall approve each career and technical education program of study before it\n"
          "is funded.\n\nThe board sets standards for every program.")
DOC_OR2 = "Community colleges shall report work-based learning placements to the commission."
DOC_WA = "The Washington   state board for community and technical colleges approves new programs."
GAP = "Seed entry for the plan, held as a stub."


def write_doc(root: Path, state: str, doc_id: str, body: str, folder="statutes", mode="verbatim",
              notes="Curator note text that is not the source."):
    p = root / folder / state / f"{doc_id}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    fm = {"schema_version": 1, "corpus": "states-career-technical-education", "jurisdiction": state,
          "id": doc_id, "title": f"Title of {doc_id}", "doc_type": "statute", "citation": f"Cite {doc_id}",
          "source_url": "https://example.gov/x", "source_format": "html", "retrieved": "2026-12-01",
          "status": "current", "content_mode": mode}
    p.write_text("---\n" + yaml.safe_dump(fm) + "---\n\n## At a glance\n\nGlance.\n\n## Full text\n\n" + body
                 + "\n\n## Curator notes\n\n" + notes + "\n")


def entry(number, doc_id, quote, why="It answers the question.", where="section 1"):
    return {"number": number, "expected": [{"id": doc_id, "where": where, "why": why, "quote": quote}]}


def none_entry(number, kind="no-provision-in-held-documents", reason="The held documents name no such body.",
               seed=None):
    e = {"number": number, "expected": [], "none_kind": kind, "none_reason": reason}
    if seed:
        e["seed"] = seed
    return e


def write_expected(root, state, qs):
    (root / "_meta" / "eval" / "expected" / f"{state}.yml").write_text(
        yaml.safe_dump({"jurisdiction": state, "questions": qs}))


def edit_expected(root, state, fn):
    p = root / "_meta" / "eval" / "expected" / f"{state}.yml"
    d = yaml.safe_load(p.read_text())
    fn(d["questions"])
    p.write_text(yaml.safe_dump(d))


def make_repo(tmp_path: Path) -> Path:
    import shutil
    root = tmp_path
    (root / "_meta" / "eval" / "expected").mkdir(parents=True)
    shutil.copy(REPO / "_meta" / "corpus.yml", root / "_meta" / "corpus.yml")
    write_doc(root, "oregon", "or-a", DOC_OR)
    write_doc(root, "oregon", "or-b", DOC_OR2)
    write_doc(root, "washington", "wa-a", DOC_WA)
    seed = root / "_meta" / "sources"
    seed.mkdir()
    (seed / "oregon.yml").write_text(yaml.safe_dump({
        "sources": [{"id": "or-plan-stub", "stub": True, "stub_reason": "portal"}, {"id": "or-a"}, {"id": "or-b"},
                    {"id": "watch-or-index", "watch_only": True}],
        "left_out": [{"text": "Oregon agreement with the community colleges: a form, not a document."}]}))
    (seed / "washington.yml").write_text(yaml.safe_dump({"sources": [{"id": "wa-a"}]}))
    questions = [{"number": 1, "text": "career and technical education program of study approved",
                  "heading": "program of study", "tags": [], "level": []},
                 {"number": 2, "text": "community colleges report work-based learning placements",
                  "heading": "work-based learning", "tags": [], "level": []},
                 {"number": 3, "text": "state board for community and technical colleges approves",
                  "heading": "state board", "tags": [], "level": []}]
    (root / "_meta" / "eval" / "questions.yml").write_text(yaml.safe_dump({"questions": questions}))
    write_expected(root, "oregon", [
        entry(1, "or-a", "approve each career and technical education  program of study"),
        entry(2, "or-b", "report work-based learning placements"),
        none_entry(3)])
    write_expected(root, "washington", [
        none_entry(1), none_entry(2),
        entry(3, "wa-a", "state board for community and technical colleges approves")])
    return root


@pytest.fixture
def repo(tmp_path):
    return make_repo(tmp_path)


def test_valid_expected_files_have_no_errors(repo):
    assert ev.validate(repo) == []


def test_quote_matches_after_whitespace_collapse(repo):
    # DOC_WA has three spaces, the quote one; this quote spans a paragraph break in OR
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].update(
        quote="funded. The board sets standards"))
    assert ev.validate(repo) == []


def test_broken_quote_is_named(repo):
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].update(quote="approve each Perkins plan"))
    out = ev.validate(repo)
    assert len(out) == 1 and "oregon" in out[0] and "or-a" in out[0] and "quote" in out[0]


def test_a_quote_found_only_in_the_curator_notes_is_not_found(repo):
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].update(quote="Curator note text"))
    assert any("quote" in e for e in ev.validate(repo))


def test_unknown_id_is_named(repo):
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].update(id="or-nope"))
    out = ev.validate(repo)
    assert len(out) == 1 and "or-nope" in out[0] and "unknown" in out[0]


def test_stub_id_is_refused_as_a_stub(repo):
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"].append(
        {"id": "or-plan-stub", "where": "x", "why": "x", "quote": "anything"}))
    out = ev.validate(repo)
    assert len(out) == 1 and "or-plan-stub" in out[0] and "stub" in out[0]


def test_watch_only_entry_is_refused_as_an_index_page(repo):
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"].append(
        {"id": "watch-or-index", "where": "x", "why": "x", "quote": "anything"}))
    out = ev.validate(repo)
    assert len(out) == 1 and "watch-or-index" in out[0] and "watch" in out[0]


def test_content_mode_stub_document_is_refused(repo):
    write_doc(repo, "oregon", "or-c", "No text held.", mode="stub")
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"].append(
        {"id": "or-c", "where": "x", "why": "x", "quote": "No text held."}))
    out = ev.validate(repo)
    assert len(out) == 1 and "or-c" in out[0] and "stub" in out[0]


def test_id_of_another_jurisdiction_is_refused(repo):
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"].append(
        {"id": "wa-a", "where": "x", "why": "x", "quote": "board"}))
    out = ev.validate(repo)
    assert len(out) == 1 and "wa-a" in out[0] and "washington" in out[0]


def test_each_expected_document_needs_a_why_and_a_where(repo):
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].pop("why"))
    assert any("why" in e for e in ev.validate(repo))
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].update(why="ok"))
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].pop("where"))
    assert any("where" in e for e in ev.validate(repo))


def test_missing_question_is_named(repo):
    edit_expected(repo, "washington", lambda qs: qs.pop(1))
    out = ev.validate(repo)
    assert len(out) == 1 and "washington" in out[0] and "question 2" in out[0]


def test_question_with_neither_documents_nor_reason_fails(repo):
    edit_expected(repo, "oregon", lambda qs: (qs[2].pop("none_reason"), qs[2].pop("none_kind")))
    out = ev.validate(repo)
    assert any("question 3" in e and "none_reason" in e for e in out)


def test_question_with_documents_and_a_reason_fails(repo):
    edit_expected(repo, "oregon", lambda qs: qs[0].update(none_reason="x", none_kind="not-in-corpus"))
    assert any("both" in e for e in ev.validate(repo))


def test_none_kind_must_be_one_of_the_two_corpus_claims(repo):
    edit_expected(repo, "oregon", lambda qs: qs[2].update(none_kind="the state has no such law"))
    assert any("none_kind" in e for e in ev.validate(repo))


def test_a_reason_may_not_claim_the_state_has_no_provision(repo):
    for claim in ("Oregon has no provision on this.", "The state has no law on it.", "Washington does not regulate this."):
        edit_expected(repo, "oregon", lambda qs: qs[2].update(none_reason=claim))
        assert any("claim" in e for e in ev.validate(repo)), claim


def test_not_in_corpus_must_cite_a_stub_watch_or_left_out_entry(repo):
    edit_expected(repo, "oregon", lambda qs: qs[2].update(none_kind="not-in-corpus", none_reason="Held as a stub."))
    assert any("seed" in e for e in ev.validate(repo))
    for ref in ("or-plan-stub", "watch-or-index", "agreement with the community colleges"):
        edit_expected(repo, "oregon", lambda qs: qs[2].update(seed=[ref]))
        assert ev.validate(repo) == [], ref
    edit_expected(repo, "oregon", lambda qs: qs[2].update(seed=["or-a"]))     # a real document is not a gap
    assert any("seed" in e for e in ev.validate(repo))
    edit_expected(repo, "oregon", lambda qs: qs[2].update(seed=["or-missing"]))
    assert any("seed" in e for e in ev.validate(repo))


def test_question_number_outside_the_list_fails(repo):
    edit_expected(repo, "oregon", lambda qs: qs.append(none_entry(99)))
    assert any("99" in e for e in ev.validate(repo))


def test_no_expected_files_fails(repo):
    for p in (repo / "_meta" / "eval" / "expected").glob("*.yml"):
        p.unlink()
    assert ev.validate(repo)


# ---- the retrieval leg -------------------------------------------------------------------------------

def test_keyword_leg_marks_a_cell_pass_when_an_expected_document_is_in_the_top(repo):
    res = ev.run_leg(repo, "keyword", cutoff=5)
    cell = res["cells"]["oregon"]["1"]
    assert cell["passed"] is True and cell["top"][0] == "or-a" and cell["expected"] == ["or-a"]


def test_cells_exist_only_where_documents_are_expected(repo):
    res = ev.run_leg(repo, "keyword", cutoff=5)
    assert sorted(res["cells"]["oregon"]) == ["1", "2"]
    assert sorted(res["cells"]["washington"]) == ["3"]


def test_a_query_that_finds_nothing_is_a_fail_with_an_empty_top(repo):
    q = repo / "_meta" / "eval" / "questions.yml"
    d = yaml.safe_load(q.read_text())
    d["questions"][0]["text"] = "zzzz qqqq unmatched words"
    q.write_text(yaml.safe_dump(d))
    cell = ev.run_leg(repo, "keyword", cutoff=5)["cells"]["oregon"]["1"]
    assert cell["passed"] is False and cell["top"] == []


def test_results_are_restricted_to_the_jurisdiction(repo):
    write_doc(repo, "washington", "wa-b", DOC_OR)   # same words, other state
    cell = ev.run_leg(repo, "keyword", cutoff=5)["cells"]["oregon"]["1"]
    assert "wa-b" not in cell["top"]


def test_cutoff_limits_how_far_down_an_expected_document_counts(repo):
    for i in range(3):
        write_doc(repo, "oregon", f"or-x{i}", "career and technical education program of study approved " * 6)
    deep = ev.run_leg(repo, "keyword", cutoff=1)["cells"]["oregon"]["1"]
    wide = ev.run_leg(repo, "keyword", cutoff=5)["cells"]["oregon"]["1"]
    assert len(deep["top"]) == 1 and len(wide["top"]) == 4 and wide["passed"] is True


def test_the_default_cutoff_is_five_as_in_states_government_it():
    assert ev.CUTOFF == 5


def test_rates_overall_per_state_and_per_question(repo):
    res = ev.run_leg(repo, "keyword", cutoff=5)
    assert res["overall"] == {"passed": 3, "cells": 3}
    assert res["per_state"]["oregon"] == {"passed": 2, "cells": 2}
    assert res["per_question"]["3"] == {"passed": 1, "cells": 1}


def test_hybrid_leg_is_unavailable_without_embeddings(repo):
    res = ev.run_leg(repo, "hybrid", cutoff=5)
    assert res["available"] is False and "embeddings" in res["reason"]


# ---- the baseline and the gate -----------------------------------------------------------------------

def write_baseline(repo):
    import json
    (repo / "_meta" / "eval" / "baseline.json").write_text(json.dumps(ev.build_baseline(repo)))


def test_baseline_records_the_keyword_leg_per_cell(repo):
    base = ev.build_baseline(repo)
    assert base["mode"] == "keyword" and base["cutoff"] == 5
    assert base["cells"]["oregon"]["1"]["passed"] is True
    assert base["overall"] == {"passed": 3, "cells": 3}


def test_check_passes_when_nothing_changed(repo):
    write_baseline(repo)
    assert ev.check(repo)[0] == []


def test_check_fails_without_a_baseline(repo):
    assert any("baseline" in e for e in ev.check(repo)[0])


def test_check_fails_on_a_broken_quote(repo):
    write_baseline(repo)
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].update(quote="not in the text"))
    assert any("quote" in e for e in ev.check(repo)[0])


def test_check_fails_on_an_unknown_id(repo):
    write_baseline(repo)
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].update(id="or-nope"))
    assert any("unknown" in e for e in ev.check(repo)[0])


def test_check_fails_on_a_stub_id(repo):
    write_baseline(repo)
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].update(id="or-plan-stub"))
    assert any("stub" in e for e in ev.check(repo)[0])


def test_check_fails_on_a_missing_question(repo):
    write_baseline(repo)
    edit_expected(repo, "oregon", lambda qs: qs.pop(0))
    assert any("question 1" in e for e in ev.check(repo)[0])


def test_check_fails_on_a_regressed_cell(repo):
    write_baseline(repo)
    # the expected document still holds its quote, but six better matches now crowd it out of the top five
    for i in range(6):
        write_doc(repo, "oregon", f"or-y{i}", "career and technical education program of study approved " * 9)
    errs = ev.check(repo)[0]
    assert any("regress" in e and "oregon" in e and "question 1" in e for e in errs)


def test_check_does_not_fail_because_the_pass_rate_is_low(repo):
    q = repo / "_meta" / "eval" / "questions.yml"
    d = yaml.safe_load(q.read_text())
    for x in d["questions"]:
        x["text"] = "zzzz qqqq unmatched words"
    q.write_text(yaml.safe_dump(d))
    write_baseline(repo)                      # baseline records 0 of 3
    errs, report = ev.check(repo)
    assert errs == [] and report["overall"] == {"passed": 0, "cells": 3}


def test_check_fails_when_the_baseline_is_out_of_date_with_the_expected_files(repo):
    write_baseline(repo)
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"].append(
        {"id": "or-b", "where": "x", "why": "x", "quote": "report work-based learning placements"}))
    assert any("out of date" in e for e in ev.check(repo)[0])


def test_check_fails_when_a_question_text_changes_after_the_baseline(repo):
    write_baseline(repo)
    q = repo / "_meta" / "eval" / "questions.yml"
    d = yaml.safe_load(q.read_text())
    d["questions"][1]["text"] = "something else entirely"
    q.write_text(yaml.safe_dump(d))
    assert any("out of date" in e for e in ev.check(repo)[0])


def test_a_newly_passing_cell_does_not_fail_the_check(repo):
    q = repo / "_meta" / "eval" / "questions.yml"
    good = q.read_text()
    d = yaml.safe_load(good)
    d["questions"][0]["text"] = "aliens zzzz"
    q.write_text(yaml.safe_dump(d))
    write_baseline(repo)                      # question 1 fails in this baseline
    q.write_text(good)                        # ...and now passes
    errs = ev.check(repo)[0]
    assert all("regress" not in e for e in errs)


def test_main_check_exit_codes(repo, capsys):
    assert ev.main(["--check"], root=repo) == 1             # no baseline yet
    assert ev.main(["--write-baseline"], root=repo) == 0
    assert (repo / "_meta" / "eval" / "baseline.json").exists()
    assert ev.main(["--check"], root=repo) == 0
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].update(id="or-nope"))
    assert ev.main(["--check"], root=repo) == 1


def test_write_baseline_refuses_invalid_expected_files(repo):
    edit_expected(repo, "oregon", lambda qs: qs[0]["expected"][0].update(id="or-nope"))
    assert ev.main(["--write-baseline"], root=repo) == 1
    assert not (repo / "_meta" / "eval" / "baseline.json").exists()


# ---- the committed files -----------------------------------------------------------------------------

def test_committed_expected_files_are_the_four_pilot_states():
    names = sorted(p.stem for p in (REPO / "_meta" / "eval" / "expected").glob("*.yml"))
    assert names == ["minnesota", "oregon", "washington", "wisconsin"]


def test_committed_expected_files_are_valid_and_the_baseline_is_current():
    errors, _ = ev.check(REPO)
    assert errors == []


def test_the_expected_documents_check_is_a_gate_in_both_gates_sh_and_ci():
    gates = (REPO / "scripts" / "gates.sh").read_text()
    ci = (REPO / ".github" / "workflows" / "ci.yml").read_text()
    assert 'run "analyst questions" python3 src/eval_questions.py --check' in gates
    assert "      - run: python3 src/eval_questions.py --check" in ci


def test_the_committed_baseline_records_the_four_pilot_states_and_a_cutoff_of_five():
    import json
    base = json.loads((REPO / "_meta" / "eval" / "baseline.json").read_text())
    assert base["cutoff"] == 5 and base["mode"] == "keyword"
    assert sorted(base["per_state"]) == ["minnesota", "oregon", "washington", "wisconsin"]


# ---- the number: keyword leg split, the headings leg, and the baseline that covers both -------------------

def junk_question_texts(repo):
    q = repo / "_meta" / "eval" / "questions.yml"
    d = yaml.safe_load(q.read_text())
    for x in d["questions"]:
        x["text"] = "zzzz qqqq unmatched words"
    q.write_text(yaml.safe_dump(d))


def test_a_question_without_a_heading_is_named(repo):
    q = repo / "_meta" / "eval" / "questions.yml"
    d = yaml.safe_load(q.read_text())
    d["questions"][0].pop("heading")
    q.write_text(yaml.safe_dump(d))
    assert any("heading" in e and "1" in e for e in ev.validate(repo))


def test_the_headings_leg_queries_with_the_short_heading_not_the_question(repo):
    junk_question_texts(repo)
    full = ev.run_leg(repo, "keyword", cutoff=5)
    short = ev.run_leg(repo, "keyword", cutoff=5, query="heading")
    assert full["overall"]["passed"] == 0 and short["overall"] == {"passed": 3, "cells": 3}
    assert short["query"] == "heading" and full["query"] == "question"


def test_misses_split_into_nothing_returned_and_other_documents_returned(repo):
    junk_question_texts(repo)                                   # three cells, all return nothing
    res = ev.run_leg(repo, "keyword", cutoff=5)
    assert res["split"] == {"hit": 0, "nothing_returned": 3, "other_returned": 0}
    q = repo / "_meta" / "eval" / "questions.yml"
    d = yaml.safe_load(q.read_text())
    d["questions"][0]["text"] = "work-based learning placements"  # returns or-b, not the expected or-a
    q.write_text(yaml.safe_dump(d))
    res = ev.run_leg(repo, "keyword", cutoff=5)
    assert res["split"] == {"hit": 0, "nothing_returned": 2, "other_returned": 1}


def test_the_printed_leg_names_the_split_and_the_query(repo, capsys):
    write_baseline(repo)
    assert ev.main(["--check"], root=repo) == 0
    out = capsys.readouterr().out
    assert "nothing returned" in out and "other documents returned" in out
    assert "full question" in out and "short headings" in out


def test_baseline_covers_both_keyword_legs(repo):
    base = ev.build_baseline(repo)
    assert base["cells"]["oregon"]["1"]["passed"] is True
    heads = base["headings_leg"]
    assert heads["query"] == "heading" and heads["overall"] == {"passed": 3, "cells": 3}
    assert heads["cells"]["washington"]["3"]["passed"] is True


def test_check_fails_on_a_regression_in_the_headings_leg(repo):
    write_baseline(repo)
    q = repo / "_meta" / "eval" / "questions.yml"
    d = yaml.safe_load(q.read_text())
    d["questions"][0]["heading"] = "zzzz"
    q.write_text(yaml.safe_dump(d))
    write_baseline_keep = ev._fingerprint(repo)
    import json
    b = json.loads((repo / "_meta" / "eval" / "baseline.json").read_text())
    b["expected_fingerprint"] = write_baseline_keep           # the headings changed, the rest is current
    (repo / "_meta" / "eval" / "baseline.json").write_text(json.dumps(b))
    errs = ev.check(repo)[0]
    assert any("regression" in e and "headings" in e and "question 1" in e for e in errs)


def test_the_docs_say_the_hybrid_leg_is_not_gated_and_item_one_is_the_owners_call():
    # The hybrid leg ran once (2026-12-11, embeddings built locally); the docs must not present that single,
    # ungated run as the pilot's pass.
    text = (REPO / "_meta" / "CLAUDE.md").read_text() + (REPO / "changelog.d" / "shared-eval-questions.md").read_text()
    low = " ".join(text.lower().split())
    assert "hybrid leg" in low and "not gated" in low and "69 of 87" in low
    assert "done item 1 is the owner's call" in low
    assert "do not compare" in low and "sibling" in low


def test_check_does_not_claim_no_embeddings_are_built(repo, capsys):
    """The index is built in the image build now; the gate's closing line must not say it is not built."""
    assert ev.main(["--write-baseline"], root=repo) == 0
    capsys.readouterr()
    assert ev.main(["--check"], root=repo) == 0
    out = capsys.readouterr().out
    assert "no embeddings are built" not in out and "NOT been run" not in out
    assert "not gated" in out.lower()


def test_the_unavailable_hybrid_reason_does_not_blame_torch(repo):
    res = ev.run_leg(repo, "hybrid", 5, "question")
    assert res["available"] is False
    assert "torch" not in res["reason"]


def test_the_docs_describe_the_image_built_index_route_not_the_gpu_rebuild():
    text = (REPO / "_meta" / "CLAUDE.md").read_text()
    assert "--backend sentence-transformers" not in text
    low = " ".join(text.lower().split())
    assert "65 of 87" in low and "potion-retrieval-32m" in low and "69 of 87" in low
    assert "corpus_semantic_encoder_url" in low and "corpus_embeddings_dir" in low


# ---- the gate on --write-baseline --------------------------------------------------------------------

def crowd_out_oregon_q1(repo):
    for i in range(6):
        write_doc(repo, "oregon", f"or-y{i}", "career and technical education program of study approved " * 9)


def test_write_baseline_refuses_a_cell_that_flips_from_pass_to_fail(repo, capsys):
    import json
    assert ev.main(["--write-baseline"], root=repo) == 0
    before = (repo / "_meta" / "eval" / "baseline.json").read_text()
    crowd_out_oregon_q1(repo)
    assert ev.main(["--write-baseline"], root=repo) == 1
    out = capsys.readouterr().out
    assert "oregon" in out and "question 1" in out and "--accept-regressions" in out
    assert (repo / "_meta" / "eval" / "baseline.json").read_text() == before


def test_write_baseline_accepts_a_flip_when_asked(repo):
    import json
    assert ev.main(["--write-baseline"], root=repo) == 0
    crowd_out_oregon_q1(repo)
    assert ev.main(["--write-baseline", "--accept-regressions"], root=repo) == 0
    base = json.loads((repo / "_meta" / "eval" / "baseline.json").read_text())
    assert base["cells"]["oregon"]["1"]["passed"] is False


def test_write_baseline_names_a_flip_in_the_headings_leg_too(repo, capsys):
    assert ev.main(["--write-baseline"], root=repo) == 0
    q = repo / "_meta" / "eval" / "questions.yml"
    d = yaml.safe_load(q.read_text())
    d["questions"][1]["heading"] = "zzzz"
    q.write_text(yaml.safe_dump(d))
    assert ev.main(["--write-baseline"], root=repo) == 1
    out = capsys.readouterr().out
    assert "headings" in out and "question 2" in out


def test_write_baseline_without_an_earlier_baseline_is_not_a_flip(repo):
    junk_question_texts(repo)
    assert ev.main(["--write-baseline"], root=repo) == 0


def test_write_baseline_allows_a_cell_that_was_failing_and_still_fails(repo):
    junk_question_texts(repo)
    assert ev.main(["--write-baseline"], root=repo) == 0
    assert ev.main(["--write-baseline"], root=repo) == 0
