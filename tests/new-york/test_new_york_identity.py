"""Seam: src.states.check_identity for New York's sources (a cut regulation must open on the subdivision the entry cites;
a page or a PDF must print its title). An HTTP 200 is not proof (spec, Corpus rules 10)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "new-york"
HOST = "www.nysed.gov"
RULE = {"id": "ny-nycrr-100-4-c", "doc_type": "rule", "jurisdiction": "new-york", "title": "x", "format": "html",
        "identity_text": "c. Units of study in grades 7 and 8.",
        "slice": {"section_start": "c. Units of study in grades 7 and 8.",
                  "section_end_before": "d. Grade 8 acceleration for diploma credit."}}


def cut(entry):
    return states.to_text((FIX / "rule-100-4.html").read_bytes(), "html", "rule", jurisdiction="new-york",
                          slice_=entry["slice"], host=HOST)


def test_a_cut_regulation_that_opens_on_the_cited_subdivision_is_the_instrument():
    states.check_identity(RULE, cut(RULE), "html")


def test_a_cut_that_opens_on_another_subdivision_is_refused_even_when_the_words_are_printed_later():
    other = {**RULE, "identity_text": "2. The requirements for technology education, home and career skills"}   # printed in the cut, not where it opens
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(other, cut(RULE), "html")


def test_a_cut_regulation_entry_without_identity_text_is_refused():
    no_id = {k: v for k, v in RULE.items() if k != "identity_text"}
    with pytest.raises(ValueError, match="identity_text"):
        states.check_identity(no_id, cut(RULE), "html")


def test_a_page_that_does_not_print_its_title_is_refused():
    page = states.to_text((FIX / "page-self-study.html").read_bytes(), "html", "procedure", jurisdiction="new-york",
                          slice_=None, host=HOST)
    states.check_identity({"id": "x", "doc_type": "procedure", "jurisdiction": "new-york", "title": "Self-Study"}, page, "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({"id": "x", "doc_type": "procedure", "jurisdiction": "new-york", "title": "Program Faculty"}, page, "html")


def test_a_plan_block_is_the_cited_one_when_it_opens_on_its_heading():
    plan = (Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots" / "ny-perkins-plan-a.pdf").read_bytes()
    block = {"section_start": "C. FISCAL RESPONSIBILITY", "section_end_before": "PART D: ACCOUNTABILITY FOR RESULTS"}
    text = states.to_text(plan, "pdf", "perkins_plan", jurisdiction="new-york", slice_=block, host=HOST)
    entry = {"id": "ny-perkins-plan-c", "doc_type": "perkins_plan", "jurisdiction": "new-york", "title": "x", "format": "pdf",
             "identity_text": "C. FISCAL RESPONSIBILITY", "slice": block}
    states.check_identity(entry, text, "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**entry, "identity_text": "PART D: ACCOUNTABILITY FOR RESULTS"}, text, "pdf")
