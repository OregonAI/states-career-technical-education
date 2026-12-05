"""Seam: src.ingest.conversion_notes for South Dakota's portal pages: the curator note says how a block was read."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "south-dakota"


def test_a_plan_block_note_names_the_portal_node_and_the_prompts_left_out():
    raw = (FIX / "dol-plan-a.html").read_bytes()
    src = {"id": "sd-perkins-plan-a", "jurisdiction": "south-dakota", "doc_type": "perkins_plan", "citation": "x",
           "title": "x", "url": "https://wioaplans.dol.gov/node/688286"}
    text = states.to_text(raw, "html", "perkins_plan", jurisdiction="south-dakota", host="wioaplans.dol.gov")
    n = ingest.conversion_notes(src, "html", text)
    assert "portal node" in n and "prompt" in n and "pasted" in n
