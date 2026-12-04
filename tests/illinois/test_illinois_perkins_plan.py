"""Seam: src.states.to_text / check_identity / extra_notes for the blocks of Illinois' Perkins V state plan, which ISBE
posts as one 89-page PDF (SFY 2025-28) and cuts here at the Plan Guide's blocks (II.A to II.D).

The fixture tests/fixtures/illinois/perkins-plan-pages.pdf is fourteen pages of the PDF fetched 2026-12-04 through the
corpus Fetcher (its pages 1, 4, 6, 11, 13, 14, 15, 18, 22, 27, 69, 76, 84 and 89: the title page, the opening of the introduction,
of section II, of III, IV, IX and X, two pages whose prompts are set in the body font, a page of X that sets the state's own italic bullets, and the last page), written out by Ghostscript because the whole file is 1.4 MB.
`pdftotext -layout` of the fourteen pages is identical, character for character, to those pages of the original."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "illinois"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()

COVER = {"section_start": "Illinois Perkins V State Plan\n",
         "section_end_before": "III. Plan Development and Consultation\n"}
BLOCK_A = {"section_start": "III. Plan Development and Consultation\n",
           "section_end_before": "IV.    Program Administration and Implementation of CTE Programs\n"}
BLOCK_B = {"section_start": "IV.    Program Administration and Implementation of CTE Programs\n",
           "section_end_before": "IX. Funding\n"}
BLOCK_C = {"section_start": "IX. Funding\n", "section_end_before": "X. Accountability for Results\n"}
BLOCK_D = {"section_start": "X. Accountability for Results\n", "section_end_before": "[end of the file]"}


def cut(slice_, raw=PLAN, doc_type="perkins_plan"):
    return states.to_text(raw, "pdf", doc_type, jurisdiction="illinois", slice_=slice_, host="www.isbe.net")


def test_the_cover_block_runs_from_the_title_page_to_the_line_before_block_a():
    text = cut(COVER)
    assert text.startswith("Illinois Perkins V State Plan\n")
    assert "State Fiscal Years 2025-28" in text
    assert "This document details the Illinois State Plan for the administration" in text
    assert "III. Plan Development and Consultation" not in text


def test_the_plan_guides_prompt_wording_is_left_out_of_the_cover_block():
    text = cut(COVER)
    assert "Describe the State's strategic vision and set of goals" not in text
    assert "State Plan Guide II.B.1.b" not in text
    assert "Vision: Illinois will empower and support all students" in text        # the state's answer stays


def test_a_prompt_that_runs_over_several_lines_and_a_list_inside_it_go_in_full():
    text = cut(BLOCK_B)
    assert "approving locally developed programs of" not in text
    assert "promote continuous improvement in academic achievement" not in text
    assert "State Plan Guide" not in text


def test_the_states_own_italic_activity_lines_stay():
    assert "Activity 1: ISBE and ICCB will continue to develop additional model programs" in cut(BLOCK_B)


def test_the_states_own_italic_bullets_that_cite_no_guide_item_stay():
    text = " ".join(cut(BLOCK_D).split())
    assert "Percentage of CTE concentrators graduating from high school having attained postsecondary credits" in text
    assert "State Plan Guide" not in text


def _pdf(*lines):
    """A one-page PDF that prints the lines in the standard Helvetica (no italic, so the reader finds no prompt)."""
    body = "BT /F1 12 Tf 72 700 Td 40 TL " + " ".join(f"({l}) Tj T*" for l in lines) + " ET"
    return (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
            b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>endobj\n"
            + f"4 0 obj<</Length {len(body)}>>stream\n{body}\nendstream\nendobj\n".encode()
            + b"5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj\ntrailer<</Root 1 0 R/Size 6>>\n%%EOF\n")


def test_a_guide_citation_the_reader_did_not_take_out_is_refused_not_committed():
    raw = _pdf("Illinois Perkins V State Plan", "Describe how the State plan was developed. (State Plan Guide II.A.1.) Then the state answers.",
               "III. Plan Development and Consultation", "The end.")
    with pytest.raises(ValueError, match="Plan Guide"):
        cut({"section_start": "Illinois Perkins V State Plan\n", "section_end_before": "III. Plan Development"}, raw=raw)


def test_a_prompt_set_in_the_body_font_goes_with_its_citation_and_the_heading_above_it_stays():
    text = " ".join(cut(BLOCK_A).split())
    assert "Consistent with section 122(e)(1) of Perkins V" not in text
    assert "State Plan Guide" not in text
    assert "c. Notice of Objections" in text


def test_a_bulleted_prompt_in_the_body_font_is_taken_out_item_by_item():
    text = " ".join(cut(BLOCK_B).split())
    assert "Provide a copy of the comprehensive local needs assessment template" not in text
    assert "i. Comprehensive Local Needs Assessment" in text


def test_no_italic_line_of_eight_words_remains_except_the_states_own_bullets(tmp_path):
    """A second, plainer reading of `pdftohtml -xml`: every element in italics and not bold, of eight words or more
    (the prompts; the state's own italic lines are `Activity` lines in bold italics and short sub-headings)."""
    import html
    import re
    import subprocess
    pdf = tmp_path / "plan.pdf"
    pdf.write_bytes(PLAN)
    xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], capture_output=True).stdout.decode()
    italic = [" ".join(html.unescape(re.sub(r"<[^>]+>", "", m)).split())
              for m in re.findall(r"<text [^>]*>(<i>.*?)</text>", xml) if "<b>" not in m]
    italic = [t for t in italic if len(t.split()) >= 8]
    assert len(italic) >= 20                                    # the fixture really does carry the guide's prompts
    kept = " ".join(" ".join(cut(s) for s in (COVER, BLOCK_A, BLOCK_B, BLOCK_C, BLOCK_D)).split())
    still_there = [t for t in italic if t in kept]
    own = ("Percentage of CTE concentrators graduating from high school having attained postsecondary credits in relevant "
           "Career and Technical Education programs and programs of study earned through a dual or concurrent "
           "enrollment program or another transfer agreement. The percentage of CTE concentrators graduating from high "
           "school having participated in work-based learning.").lower()
    assert [t for t in still_there if t.lower() not in own] == []                  # only the state's own bullet is italic and kept


def test_a_block_is_the_cited_block_when_it_opens_on_its_identity_text():
    src = {"id": "il-perkins-plan-a", "jurisdiction": "illinois", "doc_type": "perkins_plan", "format": "pdf",
           "title": "Plan Development and Consultation", "citation": "x", "slice": BLOCK_A,
           "identity_text": "III. Plan Development and Consultation"}
    states.check_identity(src, cut(BLOCK_A), "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**src, "identity_text": "X. Accountability for Results"}, cut(BLOCK_A), "pdf")


def test_a_plan_block_note_names_the_cut_and_the_prompts_left_out():
    from src import ingest
    n = ingest.conversion_notes({"id": "il-p", "jurisdiction": "illinois", "doc_type": "perkins_plan", "citation": "x",
                                 "title": "t", "slice": BLOCK_C}, "pdf", "text")
    assert "IX. Funding" in n and "X. Accountability for Results" in n and "prompt wording" in n


def test_a_block_that_runs_to_the_last_page_says_so_in_its_note():
    from src import ingest
    n = ingest.conversion_notes({"id": "il-p", "jurisdiction": "illinois", "doc_type": "perkins_plan", "citation": "x",
                                 "title": "t", "slice": BLOCK_D}, "pdf", "text")
    assert "to the last page of the file" in n


def test_a_block_that_only_mentions_the_identity_text_is_not_that_block():
    src = {"id": "il-perkins-plan-a", "jurisdiction": "illinois", "doc_type": "perkins_plan", "format": "pdf",
           "title": "t", "citation": "x", "slice": BLOCK_A, "identity_text": "Plan Development and Consultation"}
    with pytest.raises(ValueError, match="does not open on"):
        states.check_identity(src, cut(BLOCK_B), "pdf")


def test_a_block_that_prints_the_identity_text_further_down_is_not_that_block():
    """`opens on` and `contains` differ only for text the block prints after its first line: block B prints this
    sentence, but does not open on it."""
    src = {"id": "il-perkins-plan-b", "jurisdiction": "illinois", "doc_type": "perkins_plan", "format": "pdf",
           "title": "t", "citation": "x", "slice": BLOCK_B,
           "identity_text": "Activity 1: ISBE and ICCB will continue to develop additional model programs"}
    assert "Activity 1: ISBE and ICCB will continue to develop additional model programs" in " ".join(cut(BLOCK_B).split())
    with pytest.raises(ValueError, match="does not open on"):
        states.check_identity(src, cut(BLOCK_B), "pdf")
