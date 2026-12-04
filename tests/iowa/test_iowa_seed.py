"""Seam: the committed Iowa seed list and the plan snapshots it produced (checked against what the ingester wrote, no network)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "iowa.yml").read_text(encoding="utf-8"))
PLAN = [s for s in SEED["sources"] if s["doc_type"] == "perkins_plan" and s.get("slice")]


def test_the_plan_blocks_follow_each_other_and_the_last_runs_to_the_end_of_the_file():
    starts = [s["slice"]["section_start"] for s in PLAN]
    ends = [s["slice"]["section_end_before"] for s in PLAN]
    assert ends[-1] == "[end of file]"
    assert ends[:-1] == starts[1:]                  # each block stops where the next one starts, so none is dropped or doubled
    assert {s["url"] for s in PLAN} == {"https://educate.iowa.gov/media/5786/download?inline"}


def test_no_plan_snapshot_still_carries_a_plan_guide_prompt_tail():
    for s in PLAN:
        text = (ROOT / "_meta" / "snapshots" / f"{s['id']}.txt").read_text(encoding="utf-8")
        assert "of Perkins V)" not in text, s["id"]
        assert "See Text Box" not in text, s["id"]


def test_every_stub_names_a_true_reason_and_no_stub_has_a_document():
    stubs = [s for s in SEED["sources"] if s.get("stub")]
    assert stubs and all(s["stub_reason"] and s["issuing_body"] for s in stubs)
    for s in stubs:
        assert not list(ROOT.glob(f"*/iowa/{s['id']}.md"))


BY_ID = {s["id"]: s for s in SEED["sources"]}


def test_chapter_46_is_seeded_whole_from_the_address_its_neighbours_print_and_no_single_rule_of_it_is():
    chapter = BY_ID["ia-iac-281-46"]
    assert chapter["url"] == "https://www.legis.iowa.gov/docs/iac/chapter/281.46.pdf" and not chapter.get("slice")
    assert chapter["citation"] == "281 IAC chapter 46" and chapter["doc_type"] == "rule"
    assert not [s for s in SEED["sources"] if s["citation"].startswith("281 IAC 46.")]      # no dated copy, no duplicate rule
    assert not any("07-09-2025" in s["url"] for s in SEED["sources"])


def test_a_title_is_the_heading_the_source_prints_and_the_cut_is_said_in_the_citation():
    assert BY_ID["ia-code-256-11-5h"]["title"] == "Educational standards"
    assert BY_ID["ia-code-260c-14-1"]["title"] == "Authority of directors"
    assert BY_ID["ia-code-260c-48-1a"]["title"] == "Standards for accrediting community college programs"
    assert BY_ID["ia-code-260c-48-1a"]["citation"] == "Iowa Code 260C.48(1)(a)"


def test_every_statute_and_rule_document_prints_one_of_the_cte_terms_of_the_inclusion_test():
    import re
    terms = yaml.safe_load((ROOT / "_meta" / "domain.yml").read_text(encoding="utf-8"))["cte_terms"]
    for s in SEED["sources"]:
        if s["doc_type"] not in ("statute", "rule") or s.get("stub") or s.get("watch_only"):
            continue
        text = (ROOT / "_meta" / "snapshots" / f"{s['id']}.txt").read_text(encoding="utf-8")
        assert any(re.search(rf"\b{re.escape(t)}\b", text, flags=0 if t == "CTE" else re.I) for t in terms), s["id"]


def test_256_161_is_left_out_with_the_reason_that_it_prints_no_cte_term():
    assert "ia-code-256-161" not in BY_ID
    assert any("256.161" in item["text"] and "no CTE term" in item["text"] for item in SEED["left_out"])


def test_no_left_out_item_says_an_address_was_not_printed_that_a_fetched_file_prints():
    text = " ".join(item["text"] for item in SEED["left_out"])
    assert "undated current address was not printed" not in text
    assert "printed on no fetched page" not in text
