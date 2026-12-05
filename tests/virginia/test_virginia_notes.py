"""Seam: src.ingest.conversion_notes for Virginia's html sources: the curator note says how each page was read."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "virginia"


def notes(fixture, doc_type, url, **extra):
    raw = (FIX / fixture).read_bytes()
    host = url.split("/")[2]
    slice_ = extra.get("slice")
    text = states.to_text(raw, "html", doc_type, jurisdiction="virginia", host=host, slice_=slice_)
    src = {"id": "va-x", "jurisdiction": "virginia", "doc_type": doc_type, "citation": "x", "title": "x", "url": url, **extra}
    return ingest.conversion_notes(src, "html", text)


def test_a_plan_block_note_names_the_portal_node_and_the_prompts_left_out():
    n = notes("dol-plan-a.html", "perkins_plan", "https://wioaplans.dol.gov/node/543921")
    assert "portal node" in n and "prompt" in n and "pasted" in n


def test_a_code_section_note_names_what_was_read_and_what_was_left_out():
    n = notes("code-section-22.1-227.01.html", "statute", "http://law.lis.virginia.gov/vacode/title22.1/chapter13/section22.1-227.01/")
    assert "history note" in n and "print date" in n and "Virginia Law" in n


def test_a_sliced_section_note_says_which_lines_were_cut_and_that_the_section_is_longer():
    n = notes("code-section-22.1-253.13-1.html", "statute", "http://law.lis.virginia.gov/vacode/title22.1/chapter13.2/section22.1-253.13:1/",
              slice={"section_start": "F. The Board shall, in collaboration", "section_end_before": "H. Each local school board"})
    assert "'F. The Board shall, in collaboration'" in n and "'H. Each local school board'" in n
    assert "The rest of the section is not part of this document" in n


def test_a_rule_note_names_the_article_read():
    n = notes("admincode-8vac20-23-710.html", "rule", "http://law.lis.virginia.gov/admincode/title8/agency20/chapter23/section710/")
    assert "Administrative Code" in n and "print date" in n


def test_a_rule_note_says_how_its_effective_date_was_read():
    n = notes("admincode-8vac20-23-710.html", "rule", "http://law.lis.virginia.gov/admincode/title8/agency20/chapter23/section710/")
    assert "newest `eff.` date" in n
