"""Seam: src.states (to_text, check_identity, effective_date, extra_notes) for the North Dakota Century Code, read from the
Legislature's chapter PDFs.

The fixtures in tests/fixtures/north-dakota/ (t15c20-1.pdf, t15c20-2.pdf, t15-1c01.pdf, t15-1c14.pdf, t15c10.pdf) are the chapter PDFs as
served on 2026-12-04 through the corpus Fetcher from https://ndlegis.gov/cencode/<name>, unchanged bytes. The Century Code
index page prints each chapter's address (`/cencode/t15c20-1.pdf#nameddest=15-20p1-01`)."""
from pathlib import Path

import pytest

from src import states
from src.ingest_common import pdf_to_text

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "north-dakota"
CH_15_20_1 = (FIX / "t15c20-1.pdf").read_bytes()
CH_15_20_2 = (FIX / "t15c20-2.pdf").read_bytes()
CH_15_1_14 = (FIX / "t15-1c14.pdf").read_bytes()
CH_15_10 = (FIX / "t15c10.pdf").read_bytes()
CH_15_1_01 = (FIX / "t15-1c01.pdf").read_bytes()

END = "[end of file]"
AREA_DIRECTORS = {"section_start": "15.1-14-23. Area career and technology center - Director - Evaluation.",
                  "section_end_before": END}
SBHE_57 = {"section_start": "15-10-57. Unified workforce, vocational, and technical education program system.",
           "section_end_before": "15-10-58. Workforce education advisory council"}


def cut(slice_, raw):
    return states.to_text(raw, "pdf", "statute", jurisdiction="north-dakota", slice_=slice_, host="ndlegis.gov")


def src(cite, title, slice_=None):
    s = {"id": "nd-x", "jurisdiction": "north-dakota", "doc_type": "statute", "citation": cite, "title": title, "format": "pdf"}
    return {**s, "slice": slice_} if slice_ else s


def test_a_chapter_pdf_holds_one_section_after_another_and_a_slice_opens_on_its_first_section():
    text = cut(AREA_DIRECTORS, CH_15_1_14)
    lines = text.splitlines()
    assert lines[0].strip() == "15.1-14-23. Area career and technology center - Director - Evaluation."
    assert "15.1-14-32. Area career and technology center - Director - Employed for less than two" in [l.strip() for l in lines]
    assert "15.1-14-22." not in text
    assert text.rstrip().endswith("Page No. 8")          # the Legislature's page footer is kept as extracted


def test_a_slice_that_ends_before_the_next_section_does_not_carry_it():
    text = cut(SBHE_57, CH_15_10)
    assert text.splitlines()[0].strip().startswith("15-10-57. Unified workforce, vocational, and technical")
    assert "The board shall limit administrative costs by" in text
    assert "15-10-58" not in text


def test_a_slice_whose_start_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="is not printed"):
        cut(SBHE_57, CH_15_20_1)


def whole(raw):
    return pdf_to_text(raw)


def test_a_whole_chapter_is_the_file_that_opens_on_that_chapters_heading():
    s = src("N.D.C.C. ch. 15-20.1", "Career and Technical Education")
    states.check_identity(s, whole(CH_15_20_1), "pdf")
    with pytest.raises(ValueError, match="is not N.D.C.C. ch. 15-20.1"):
        states.check_identity(s, whole(CH_15_20_2), "pdf")          # a sibling chapter served at the url


def test_a_whole_chapter_may_not_print_a_section_of_another_chapter():
    text = whole(CH_15_20_1).replace("15-20.1-25.", "15-21-25.")
    with pytest.raises(ValueError, match="is not N.D.C.C. ch. 15-20.1"):
        states.check_identity(src("N.D.C.C. ch. 15-20.1", "Career and Technical Education"), text, "pdf")


def test_a_section_range_opens_on_its_first_section_and_ends_on_its_last():
    s = src("N.D.C.C. §§ 15.1-14-23 to 15.1-14-32", "Area career and technology center directors", AREA_DIRECTORS)
    states.check_identity({**s, "identity_text": "Area career and technology center - Director - Evaluation"},
                          cut(AREA_DIRECTORS, CH_15_1_14), "pdf")
    short = {"section_start": AREA_DIRECTORS["section_start"],
             "section_end_before": "15.1-14-32. Area career and technology center - Director - Employed for less"}
    with pytest.raises(ValueError, match="is not N.D.C.C. §§ 15.1-14-23 to 15.1-14-32"):
        states.check_identity({**s, "slice": short, "identity_text": "Evaluation"}, cut(short, CH_15_1_14), "pdf")


def test_a_single_section_is_the_slice_with_that_one_heading():
    s = src("N.D.C.C. § 15-10-57", "Unified workforce, vocational, and technical education program system", SBHE_57)
    states.check_identity(s, cut(SBHE_57, CH_15_10), "pdf")
    with pytest.raises(ValueError, match="is not N.D.C.C. § 15-10-58"):
        states.check_identity({**s, "citation": "N.D.C.C. § 15-10-58"}, cut(SBHE_57, CH_15_10), "pdf")


BLANK_PAGE = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
              b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R/Size 4>>\n%%EOF\n")


def test_a_chapter_pdf_with_a_page_that_has_no_text_layer_is_refused_not_cut():
    """The shared PDF reader's refusal (a scan would silently lack that page) holds for a section slice as well."""
    with pytest.raises(ValueError, match="no text layer"):
        cut(SBHE_57, BLANK_PAGE)


JOINT_MEETINGS = {"section_start": "15.1-01-02. Joint meetings",
                  "section_end_before": "15.1-01-03. State board of public school education"}


def test_the_joint_meetings_section_is_one_section_that_names_the_career_and_technical_education_board():
    text = cut(JOINT_MEETINGS, CH_15_1_01)
    assert text.splitlines()[0].strip().startswith("15.1-01-02. Joint meetings")
    assert "Coordinating elementary and secondary education programs, career and technical" in text
    assert "15.1-01-01." not in text and "15.1-01-03." not in text
    states.check_identity({**src("N.D.C.C. § 15.1-01-02", "Joint meetings", JOINT_MEETINGS), "identity_text": "Joint meetings"},
                          text, "pdf")
