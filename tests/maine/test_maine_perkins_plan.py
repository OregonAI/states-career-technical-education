"""Seam: src.states (to_text, check_identity, extra_notes) for the blocks of Maine's Perkins V state plan, which the
Department of Education posts as one 122-page PDF (the 2024 update with the 2025 performance-level adjustment).

The fixture tests/fixtures/maine/perkins-plan-pages.pdf is nine pages of that PDF as fetched 2026-12-04 through the corpus
Fetcher (its pages 1, 9, 19, 23, 24, 58, 59, 62 and 80: the title page, the cover page, the opening of section II with the
Plan Guide's prompts 1.a and 1.b, the opening of block 2, 3.a to 3.c, 4.a and the opening of section III), cut out and
rewritten by Ghostscript because the whole file is 4.5 MB. Its text, prompt styling and fonts read as the original's pages."""
from pathlib import Path

import pytest

from src import states
from src.states import maine

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "maine"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()
BLANK_PAGE = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
              b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R/Size 4>>\n%%EOF\n")

COVER = {"section_start": "Maine State Plan (2024 Update)\n", "section_end_before": "II. NARRATIVE DESCRIPTIONS\n"}
BLOCK_A = {"section_start": "II. NARRATIVE DESCRIPTIONS\n", "section_end_before": "2. Program Administration and Implementation\n"}
BLOCK_B = {"section_start": "2. Program Administration and Implementation\n", "section_end_before": "3. Fiscal Responsibility\n"}
BLOCK_C = {"section_start": "3. Fiscal Responsibility\n", "section_end_before": "4. Accountability for Results\n"}
BLOCK_D = {"section_start": "4. Accountability for Results\n", "section_end_before": "III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS\n"}


@pytest.fixture(autouse=True)
def fixture_has_no_picture_pages(monkeypatch):
    """The fixture's nine pages are numbered 1 to 9 here, not as in the whole file, so the whole file's picture-page list
    does not apply to them (every page of the fixture prints text)."""
    monkeypatch.setattr(maine, "_PICTURE_PAGES", frozenset())


def cut(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="maine", slice_=slice_, host="www.maine.gov")


def lines(slice_):
    return [" ".join(l.split()) for l in cut(slice_).splitlines()]


def test_block_a_runs_from_its_section_heading_to_the_line_before_block_b():
    text = cut(BLOCK_A)
    assert text.startswith("II. NARRATIVE DESCRIPTIONS\n\n1. Plan Development and Consultation\n")
    assert "Perkins V Plan Development Timeline" in text
    assert "2. Program Administration and Implementation" not in text


def test_the_cover_block_stops_before_section_ii():
    text = cut(COVER)
    assert text.startswith("Maine State Plan (2024 Update)")
    assert "Update Completed and Submitted May 17, 2024" in text
    assert "B. Eligible Agency (State Board) Submitting Plan on Behalf of State:" in text
    assert "II. NARRATIVE DESCRIPTIONS" not in text


def test_the_plan_guides_prompt_wording_is_left_out_including_a_prompt_that_runs_over_several_lines():
    text = cut(BLOCK_A)
    assert "Describe how the State plan was developed in consultation with the stakeholders" not in text
    assert "1.a." not in text
    assert "Consistent with section 122(e)(1) of Perkins V" not in text
    assert "(Section 122(e)(2) of Perkins V)" not in text
    assert "Describe opportunities for the public to comment" not in text
    assert "Perkins V Plan Development Timeline" in text and "Most comments" in text      # the state's answer stays


def test_the_prompts_of_blocks_c_and_d_set_in_bold_without_italics_are_left_out_too():
    assert "Describe the criteria and process for how the eligible agency will approve eligible recipients" not in cut(BLOCK_C)
    assert "Identify and include at least one (1) of the following indicators" not in cut(BLOCK_D)
    assert lines(BLOCK_C)[0] == "3. Fiscal Responsibility"
    assert lines(BLOCK_D)[0] == "4. Accountability for Results"


def test_the_guides_item_titles_of_block_b_stay_and_the_prompts_under_them_go():
    text = cut(BLOCK_B)
    assert "2.a. State’s Vision for Education and Workforce Development" in lines(BLOCK_B)
    assert "2.a.i." not in text


def test_a_page_with_no_text_layer_that_is_not_a_page_known_to_be_a_picture_is_refused():
    with pytest.raises(ValueError, match="no text layer"):
        cut(BLOCK_A, BLANK_PAGE)


def test_a_pdf_that_is_not_the_maine_plan_is_refused(monkeypatch):
    monkeypatch.setattr(maine, "_PLAN_IDENTITY", "Alaska Perkins V Plan")
    with pytest.raises(ValueError, match="not the Maine"):
        cut(BLOCK_A)


def test_a_marker_the_pdf_does_not_print_is_an_error_not_a_guess():
    with pytest.raises(ValueError, match="not printed"):
        cut({"section_start": "II. NARRATIVE DESCRIPTIONS\n", "section_end_before": "7. Nothing Of The Kind\n"})


def seed(title, slice_, **kw):
    return {"id": "me-perkins-plan-a", "jurisdiction": "maine", "doc_type": "perkins_plan", "title": title, "format": "pdf",
            "citation": "Maine Perkins V State Plan (2024 update)", "identity_text": slice_["section_start"].strip(), "slice": slice_, **kw}


def test_a_block_is_the_cited_one_when_it_opens_on_its_own_heading():
    s = seed("II.1 Plan Development and Consultation", BLOCK_A)
    states.check_identity(s, cut(BLOCK_A), "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(seed("x", BLOCK_A, identity_text="III. ASSURANCES"), cut(BLOCK_A), "pdf")


def test_the_curator_notes_name_the_cut_the_left_out_prompts_and_the_pictures_of_that_block():
    from src import ingest
    s = seed("V. State determined performance levels", BLOCK_A, id="me-perkins-plan-sdpl")
    notes = ingest.conversion_notes(s, "pdf", cut(BLOCK_A))
    assert "'II. NARRATIVE DESCRIPTIONS'" in notes and "'2. Program Administration and Implementation'" in notes
    assert "prompt wording" in notes
    assert "88, 89 and 90" in notes                                      # the 2025 adjustment tables are screenshots
    other = ingest.conversion_notes(seed("A", BLOCK_A, id="me-perkins-plan-a"), "pdf", cut(BLOCK_A))
    assert "88, 89 and 90" not in other and "no pictures" in other


def _with_extra_page(monkeypatch, text="7"):
    """The fixture's pages plus one more page (page 10) that prints only `text`: a page number, as a picture page does."""
    real = maine.perkins_pdf.layout_pages
    monkeypatch.setattr(maine.perkins_pdf, "layout_pages", lambda raw: [*real(raw), text])


def test_a_page_with_only_a_page_number_that_is_not_a_known_picture_is_refused_by_name(monkeypatch):
    _with_extra_page(monkeypatch)
    with pytest.raises(ValueError, match=r"page\(s\) 10 have no text layer"):
        cut(BLOCK_A)


def test_the_same_page_is_read_when_it_is_a_known_picture(monkeypatch):
    _with_extra_page(monkeypatch)
    monkeypatch.setattr(maine, "_PICTURE_PAGES", frozenset({10}))
    assert cut(BLOCK_A).startswith("II. NARRATIVE DESCRIPTIONS")


def test_a_page_listed_as_a_picture_that_prints_text_is_refused_not_dropped_silently(monkeypatch):
    monkeypatch.setattr(maine, "_PICTURE_PAGES", frozenset({1}))        # page 1 is the title page, with text
    with pytest.raises(ValueError, match=r"page\(s\) 1 are listed as pictures but now print text"):
        cut(BLOCK_A)
