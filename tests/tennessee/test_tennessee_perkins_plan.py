"""Seam: src.states (to_text) for the blocks of Tennessee's Perkins V state plan, which the Department of Education posts
as one 93-page PDF (FY24_Perkins_V_State_Plan_2-2.pdf, fetched 2026-12-04 through the corpus Fetcher).

The fixture tests/fixtures/tennessee/plan-pages.pdf is 34 pages of that PDF (its pages 1, 2, 13 to 21, 23, 37, 41, 42, 49,
50, 64 to 67, 69 to 71, 73, 74, 79, 80 and 85 to 90), rewritten by Ghostscript with the pictures reduced because the
whole file is 1.4 MB. `pdftotext -layout` of each of the 34 pages is identical, character for character, to the same
page of the original."""
from pathlib import Path

import pytest

from src import states
from src.states import tennessee

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "tennessee"
PLAN = (FIX / "plan-pages.pdf").read_bytes()

COVER = {"section_start": "Tennessee Department of Education | 2024-2028\n",
         "section_end_before": "A. Plan Development and Coordination\n"}
BLOCK_A = {"section_start": "A. Plan Development and Coordination\n",
           "section_end_before": "B. Program Administration and Implementation\n"}


def cut(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="tennessee", slice_=slice_, host="www.tn.gov")


def test_the_cover_runs_from_the_title_page_to_the_line_before_block_a():
    text = cut(COVER)
    assert text.startswith("Tennessee Department of Education | 2024-2028\n")
    assert "B. Eligible Agency (State Board)" in text
    assert "Candi Collier" in text                       # a name in the public record, as published
    assert "A. Plan Development and Coordination" not in text


def test_block_a_starts_at_its_heading_and_stops_before_block_b():
    text = cut(BLOCK_A)
    assert text.splitlines()[0] == "A. Plan Development and Coordination"
    assert "Through ongoing consultation and partnership with TBR" in text
    assert "B. Program Administration and Implementation" not in text


def test_the_plan_guides_prompt_wording_is_left_out_of_a_block():
    text = cut(BLOCK_A)
    assert "Describe how the State plan was developed in consultation with the stakeholders" not in text
    assert "Consistent with section 122(e)(1) of Perkins V" not in text       # a prompt that runs over eight lines
    assert "(Section 122(e)(2) of Perkins V)" not in text
    assert "Describe the opportunities for the public to comment" not in text
    assert "The Perkins V State Plan has motivated stakeholders" in text         # the state's answer stays
    assert "Through ongoing consultation and partnership with TBR" in text
    assert "A. Plan Development and Coordination" in text.splitlines()          # the block's own heading stays


BLOCK_B = {"section_start": "B. Program Administration and Implementation\n",
           "section_end_before": "C. Fiscal Responsibility\n"}


def test_item_titles_stay_and_the_prompt_under_each_goes():
    lines = [" ".join(l.split()) for l in cut(BLOCK_B).splitlines()]
    assert lines[0] == "B. Program Administration and Implementation"
    assert "1. State’s Vision for Education and Workforce Development" in lines
    assert "3. Meeting the Needs of Special Populations" in lines
    assert "4. Preparing Teachers and Faculty" in lines
    assert not any("Section 122(d)(1) of Perkins V" in l for l in lines)
    assert not any(l.startswith("A. Describe the eligible agency’s program strategies for special populations") for l in lines)
    assert not any("(Section 122(d)(6) of Perkins V)" in l for l in lines)
    assert any(l.startswith("Tennessee is committed to meeting the educational needs of all students") for l in lines)
    assert any(l.startswith("In 2019, the TSBE approved the first") for l in lines)


def test_a_prompt_the_page_no_longer_prints_is_an_error_not_a_silent_gap(monkeypatch):
    monkeypatch.setattr(tennessee, "_PROMPTS", [(16, "1. Describe how the State plan was", "this line is not printed")])
    with pytest.raises(ValueError, match="page 16"):
        cut(BLOCK_A)


def test_a_pdf_that_is_not_the_plan_has_no_block_to_cut():
    other = b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n" \
            b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R/Size 4>>\n%%EOF\n"
    with pytest.raises(ValueError, match="not printed"):
        cut(BLOCK_A, other)


def test_the_cover_gives_the_date_the_plan_takes_effect_and_the_other_blocks_none():
    assert states.effective_date(cut(COVER), "perkins_plan", "tennessee") == "2024-07-01"   # "in effect from July 1, 2024"
    assert states.effective_date(cut(BLOCK_A), "perkins_plan", "tennessee") is None


def test_the_edition_is_the_month_and_year_every_page_footer_prints():
    assert states.source_version(cut(BLOCK_A), "perkins_plan", "tennessee", "pdf") == "April 2024"
    assert states.source_version(cut(COVER), "perkins_plan", "tennessee", "pdf") == "April 2024"


def test_the_notes_name_the_cut_and_say_the_prompts_and_the_page_pictures_are_not_in_it():
    from src import ingest
    src = {"id": "tn-perkins-plan-a", "jurisdiction": "tennessee", "doc_type": "perkins_plan", "format": "pdf",
           "title": "A. Plan Development and Coordination", "slice": BLOCK_A}
    notes = ingest.conversion_notes(src, "pdf", cut(BLOCK_A))
    assert notes.startswith("Text extracted with pdftotext -layout")
    assert "from the first printed 'A. Plan Development and Coordination' to the line before the first printed " \
           "'B. Program Administration and Implementation'" in notes
    assert "prompt wording" in notes and "left out" in notes
    assert "not in the text layer" in notes          # the cover title, the large section headings, the chart on page 85


def test_every_listed_prompt_is_found_on_its_page_of_the_whole_plan_and_no_citation_of_one_remains():
    """The fixture holds only some pages; the committed snapshot of the whole file (the fetched bytes) has all of them."""
    import re
    from src import perkins_pdf
    whole = (Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots" / "tn-perkins-plan-a.pdf").read_bytes()
    pages = perkins_pdf.layout_pages(whole)
    assert len(pages) == 93
    after = tennessee.remove_prompts(pages)                 # raises when a listed prompt is not printed on its page
    assert sum(a != b for a, b in zip(pages, after)) == len({p for p, _, _ in tennessee._PROMPTS})
    for number in range(16, 65):
        assert not re.search(r"\(Section \d+\s?\(\w\)\S* of Perkins V|\(Section \d+\(", after[number - 1]), number


WHOLE = (Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots" / "tn-perkins-plan-a.pdf").read_bytes()
EVERYTHING = {"section_start": "Tennessee Department of Education | 2024-2028\n", "section_end_before": "(end of file)"}

# Prompts that print no "(Section ...)" citation, so the citation scan above cannot see them (first line of each, as printed).
UNCITED = ["G. Include a copy of the local application", "H. Include a copy of the comprehensive local needs",
           "I. Provide the eligible agency’s definition", "4. For the upcoming program year, provide",
           "If the eligible agency will award", "Please note that the inclusion of", "As part of the procedures for determining"]


def printed_lines(text):
    return [" ".join(l.split()) for l in text.splitlines()]


def test_every_prompt_the_hook_lists_is_gone_from_the_whole_plan_and_the_uncited_ones_too():
    lines = printed_lines(cut(EVERYTHING, WHOLE))
    for number, first, _ in tennessee._PROMPTS:
        assert not any(tennessee._starts(l, first) for l in lines), (number, first)
    for first in UNCITED:
        assert not any(l.startswith(first) for l in lines), first


def test_the_whole_plan_text_has_no_run_of_blank_lines_where_prompts_were_cut():
    assert "\n\n\n" not in cut(EVERYTHING, WHOLE)


def test_a_short_prompt_marker_names_a_whole_line_and_a_long_one_the_start_of_a_line():
    assert tennessee._starts("   Perkins V)", "Perkins V)")
    assert not tennessee._starts("Perkins V) and the state’s own answer", "Perkins V)")      # short: the whole line
    assert tennessee._starts("1. Provide a summary of State-supported workforce development activities", "1. Provide a summary of State-supp")
