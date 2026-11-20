"""Seam: src.states (to_text, check_identity, source_version, extra_notes) for the blocks of Alaska's approved Perkins V
state plan, which DEED posts as one 133-page PDF cut at the Plan Guide's own blocks.

The fixture tests/fixtures/alaska/perkins-plan-pages.pdf is nine pages of the PDF fetched 2026-11-20 through the corpus
Fetcher (its pages 1, 4, 6, 7, 9, 10, 13, 14 and 31: the title page, the cover page, the Plan Guide's two checklist
tables, the opening of section II, block A with its prompts, block B's opening and block C's opening), written out by
Ghostscript because the whole file is 1.9 MB. `pdftotext -layout` of the nine pages is identical, character for
character, to those pages of the original. awib-resolution-10-01.pdf is a different instrument, unchanged bytes."""
from pathlib import Path

import pytest

from src import states
from src.states import alaska

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "alaska"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()
OTHER = (FIX / "awib-resolution-10-01.pdf").read_bytes()
BLANK_PAGE = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
              b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R/Size 4>>\n%%EOF\n")

COVER = {"section_start": "Strengthening Career and Technical Education\n",
         "section_end_before": "II. Narrative Descriptions\nIn January 2018"}
BLOCK_A = {"section_start": "II. Narrative Descriptions\nIn January 2018",
           "section_end_before": "B. Program Administration and Implementation\n"}
BLOCK_B = {"section_start": "B. Program Administration and Implementation\n",
           "section_end_before": "C. Fiscal Responsibility\n"}


def cut(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="alaska", slice_=slice_, host="education.alaska.gov")


def src(title, slice_):
    return {"id": "ak-perkins-plan-x", "jurisdiction": "alaska", "doc_type": "perkins_plan", "title": title,
            "citation": "Alaska Perkins V State Plan, FY 2020-23", "identity_text": "Alaska Perkins V Plan",
            "slice": slice_, "format": "pdf"}


def test_block_a_runs_from_the_section_introduction_to_the_line_before_block_b():
    text = cut(BLOCK_A)
    assert text.startswith("II. Narrative Descriptions\nIn January 2018, the State Board of Education and Early Development")
    assert "A. Plan Development and Consultation" in text.splitlines()
    assert "Alaska participated in a range of activities" in text
    assert "B. Program Administration and Implementation" not in text


def test_the_plan_guides_prompt_wording_is_left_out_of_a_block():
    text = cut(BLOCK_A)
    assert "Describe how the State plan was developed in consultation with the stakeholders" not in text
    assert "Describe opportunities for the public to comment" not in text
    assert "Consistent with section 122(e)(1) of Perkins V" not in text          # a prompt that runs onto a second line
    assert "122(e)(2) of Perkins V)" not in text
    assert "Alaska participated in a range of activities" in text                # the state's answer stays


def test_the_blocks_numbered_item_titles_stay_and_the_prompts_under_them_go():
    lines = [" ".join(l.split()) for l in cut(BLOCK_B).splitlines()]
    assert lines[0] == "B. Program Administration and Implementation"
    assert "1. State\u2019s Vision for Education and Workforce Development" in lines
    assert "Vision Statement" in lines
    assert not any(l.startswith("a. Provide a summary of State-supported workforce development") for l in lines)
    assert not any("Section 122(d)(1) of" in l for l in lines)
    assert any(l.startswith("Over the course of the past several years, a group of organizations") for l in lines)


def test_no_line_the_pdf_sets_in_the_guides_blue_italics_remains_except_the_headings(tmp_path):
    """The blue italics are found here by a second, plainer reading of `pdftohtml -xml`: every element in the guide's
    colour (#2e5395) and italic, grouped by page and top; a line of five words or more that is not a heading."""
    import html
    import re
    import subprocess
    pdf = tmp_path / "plan.pdf"
    pdf.write_bytes(PLAN)
    xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], capture_output=True).stdout.decode()
    blue_fonts = set(re.findall(r'<fontspec id="(\d+)"[^>]*color="#2e5395"', xml))
    lines = {}
    page = 0
    for m in re.finditer(r'<page number="(\d+)"|<text top="(\d+)"[^>]*font="(\d+)">(.*?)</text>', xml):
        if m.group(1):
            page = int(m.group(1))
        elif m.group(3) in blue_fonts and "<i>" in m.group(4):
            lines.setdefault((page, m.group(2)), []).append(html.unescape(re.sub(r"<[^>]+>", "", m.group(4))))
    prompts = [" ".join(" ".join(parts).split()) for parts in lines.values()]
    prompts = [p for p in prompts if len(p.split()) >= 5 and not re.match(r"[A-D]\. |1\. State\u2019s Vision", p)]
    assert len(prompts) >= 10                                   # the fixture really does carry the guide's prompts
    kept = " ".join(" ".join(cut(s) for s in (COVER, BLOCK_A, BLOCK_B)).split())
    still_there = [p for p in prompts if p in kept]
    assert still_there == []


def test_the_cover_block_stops_before_the_plan_guides_checklist_tables():
    text = cut(COVER)
    assert text.startswith("Strengthening Career and Technical Education\n")
    assert "COVER PAGE" in text
    assert "Table 1: Checklist" not in text and "Table 2: Checklist" not in text
    assert text.rstrip().splitlines()[-1].strip().endswith("No")       # the fixture's last cover page is item G's check boxes


def test_a_marker_that_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="section_end_before .* is not printed"):
        cut({**BLOCK_B, "section_end_before": "D. Accountability for Results\n"})
    with pytest.raises(ValueError, match="section_start .* is not printed"):
        cut({**BLOCK_B, "section_start": "Z. Nothing\n"})


def test_a_file_that_is_not_the_alaska_plan_is_refused():
    with pytest.raises(ValueError, match="not the Alaska Perkins V plan"):
        cut(BLOCK_B, OTHER)


def test_a_page_with_no_text_layer_that_is_not_one_the_state_lists_is_refused():
    with pytest.raises(ValueError, match="no text layer"):
        cut(BLOCK_B, BLANK_PAGE)


def test_a_prompt_line_the_layout_text_does_not_print_is_refused(monkeypatch):
    real = alaska._prompt_lines
    monkeypatch.setattr(alaska, "_prompt_lines", lambda raw: [(p, k + [alaska._key("A prompt line that is nowhere in the text")])
                                                               for p, k in real(raw)])
    with pytest.raises(ValueError, match="prompt line .* not found"):
        cut(BLOCK_B)


def test_a_block_is_the_cited_block_when_its_title_is_printed_in_it():
    states.check_identity(src("B. Program Administration and Implementation", BLOCK_B), cut(BLOCK_B), "pdf")
    states.check_identity(src("A. Plan Development and Consultation", BLOCK_A), cut(BLOCK_A), "pdf")
    states.check_identity(src("I. COVER PAGE", COVER), cut(COVER), "pdf")


def test_a_cut_that_is_another_block_is_not_the_cited_instrument():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src("C. Fiscal Responsibility", BLOCK_B), cut(BLOCK_B), "pdf")


def test_the_cover_block_prints_the_version_of_the_plan_and_no_other_block_does():
    assert states.source_version(cut(COVER), "perkins_plan", "alaska", "pdf") == "Approved July 1, 2020"
    assert states.source_version(cut(BLOCK_A), "perkins_plan", "alaska", "pdf") == ""


def test_the_curator_note_says_what_was_cut_and_what_was_left_out():
    note = alaska.extra_notes(src("B. Program Administration and Implementation", BLOCK_B), "pdf", cut(BLOCK_B), None, "")
    assert "Plan Guide" in note and "prompt" in note and "B. Program Administration and Implementation" in note


def test_a_prompt_line_the_page_prints_twice_is_found_twice():
    """Page 36 of the PDF (`pdftohtml -xml`, unchanged) prints the prompt line `a. include a proposal for such an
    alternative formula; and` under item 6 and again under item 7: each is a line to leave out."""
    xml = (FIX / "perkins-plan-page-36.xml").read_text(encoding="utf-8")
    [(page, keys)] = alaska._prompt_lines_from_xml(xml)
    assert page == 36
    assert keys.count(alaska._key("a. include a proposal for such an alternative formula; and")) == 2
