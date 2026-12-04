"""Seam: the Montana seed list against the committed snapshot of the plan PDF. The eight blocks the seed list cuts
from the file must open on their own headings and together hold every printed line of the file, except the running
header that ends four of them (the next block opens at the top of a page)."""
from collections import Counter
from pathlib import Path

import yaml

from src import perkins_pdf, states

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "montana.yml").read_text(encoding="utf-8"))
PLAN_BLOCKS = [s for s in SEED["sources"] if s["doc_type"] == "perkins_plan" and s.get("slice")]
SNAPSHOT = (ROOT / "_meta" / "snapshots" / "mt-perkins-plan-cover.pdf").read_bytes()
HEADER = "MONTANA MULTI-YEAR STATE PLAN 2024-2027"


def cut(src):
    return states.to_text(SNAPSHOT, "pdf", "perkins_plan", jurisdiction="montana", slice_=src["slice"], host="www.mus.edu")


def test_the_plan_is_cut_into_eight_blocks_in_the_order_of_the_file():
    assert [s["id"] for s in PLAN_BLOCKS] == [
        "mt-perkins-plan-cover", "mt-perkins-plan-a-plan-development", "mt-perkins-plan-b-program-administration",
        "mt-perkins-plan-c-fiscal-responsibility", "mt-perkins-plan-d-accountability", "mt-perkins-plan-assurances",
        "mt-perkins-plan-budget", "mt-perkins-plan-appendices"]
    assert len({s["url"] for s in PLAN_BLOCKS}) == 1


def test_every_block_opens_on_the_heading_its_entry_names():
    for src in PLAN_BLOCKS:
        states.check_identity(src, cut(src))


def test_the_blocks_hold_every_printed_line_of_the_file_but_four_running_headers():
    printed = Counter(line.strip() for page in perkins_pdf.layout_pages(SNAPSHOT) for line in page.split("\n") if line.strip())
    held = Counter(line.strip() for src in PLAN_BLOCKS for line in cut(src).split("\n") if line.strip())
    assert printed - held == Counter({HEADER: 4})          # the headers of pages 7, 49, 51 and 52, each ending a block
    assert held - printed == Counter()                      # nothing in a block that the file does not print


def test_the_committed_texts_are_the_cuts_of_the_snapshot():
    for src in PLAN_BLOCKS:
        assert (ROOT / "_meta" / "snapshots" / f"{src['id']}.txt").read_text(encoding="utf-8") == cut(src)
