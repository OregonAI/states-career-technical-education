"""Seam: src.states.to_text, check_identity, effective_date and source_version for Alabama's PDFs: ACCS policies
and procedures (two are one section of a procedure, cut by `slice`), State Board resolutions, ALSDE handbooks.
Fixtures are real bytes fetched 2026-11-20; the two sliced procedures are whole PDFs (the slice is the seed entry's, the cut is the hook's)."""
from pathlib import Path

import pytest

from src import states
from src.ingest_common import pdf_to_text

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "alabama"

S706 = {"section_start": "Nontraditional Credit: Career and Technical Education",
        "section_end_before": "Awarding Credit Through Prior Learning Assessment"}
S712 = {"section_start": "Associate in Applied Science (AAS) Degree:",
        "section_end_before": "General Education Short-Term Certificate:"}


def cut(name, slice_):
    return states.to_text((FIX / name).read_bytes(), "pdf", "procedure", jurisdiction="alabama", slice_=slice_,
                          host="www.accs.edu")


def test_706_slice_is_the_title_block_then_item_3_to_the_line_before_item_4():
    lines = cut("accs-procedure-706-01.pdf", S706).splitlines()
    assert lines[:4] == ["CHANCELLOR’S PROCEDURE FOR POLICY", "706.01: CREDIT AWARDED THROUGH NON-TRADITIONAL MEANS:",
                         "GENERAL", ""]
    assert lines[4] == "3.     Nontraditional Credit: Career and Technical Education"
    assert lines[-1] == "documents/)."
    assert not any("Awarding Credit Through Prior Learning Assessment" in l for l in lines)
    assert "Evaluation of military transcripts" not in "\n".join(lines)


def test_712_slice_starts_at_the_first_award_definition_and_stops_before_the_general_education_certificate():
    text = cut("accs-procedure-712-01.pdf", S712)
    lines = text.splitlines()
    assert lines[:3] == ["June 10, 2024", "CHANCELLOR’S PROCEDURE FOR POLICY", "712.01: DEGREES AND CERTIFICATES"]
    assert lines[4].startswith("Associate in Applied Science (AAS) Degree: An undergraduate award")
    assert "CTE Short-Term Certificate (STC)" in text
    assert "Associate in Arts (AA) Degree" not in text
    assert "General Education Short-Term Certificate" not in text and "Area V" not in text


S712_CHARTS = {"section_start": "Associate in Applied Science (AAS) Degree",
               "section_end_before": "GE Short-Term Certificate"}


def test_a_line_that_is_the_whole_label_is_the_start_before_a_line_that_only_begins_with_it():
    # the definitions say `Associate in Applied Science (AAS) Degree: An undergraduate award`, the chart's heading is
    # the label alone: the two entries of one file are told apart by the colon
    text = cut("accs-procedure-712-01.pdf", S712_CHARTS)
    lines = text.splitlines()
    assert lines[:3] == ["June 10, 2024", "CHANCELLOR’S PROCEDURE FOR POLICY", "712.01: DEGREES AND CERTIFICATES"]
    assert lines[4].strip() == "Associate in Applied Science (AAS) Degree"
    for kept in ("Secondary Technical Specialty", "Associate in Applied Technology (AAT) Degree", "CTE Short-Term Certificate"):
        assert kept in text
    for cut_away in ("Associate in Arts (AA) Degree", "Associate in Science (AS) Degree", "GE Short-Term Certificate"):
        assert cut_away not in text


def test_the_two_712_slices_share_no_line_of_award_text():
    # (a page number or footer date may repeat: only lines of words are compared)
    a = {l.strip() for l in cut("accs-procedure-712-01.pdf", S712).splitlines()[4:] if len(l.split()) > 3}
    b = {l.strip() for l in cut("accs-procedure-712-01.pdf", S712_CHARTS).splitlines()[4:] if len(l.split()) > 3}
    assert a & b == set()


@pytest.mark.parametrize("change", [{"section_start": "Nontraditional Credit: Something Else"},
                                    {"section_end_before": "A heading the page does not have"}])
def test_a_slice_whose_start_or_end_is_not_on_the_page_is_refused_not_guessed(change):
    with pytest.raises(ValueError, match="slice"):
        cut("accs-procedure-706-01.pdf", {**S706, **change})


def test_a_pdf_slice_for_a_document_that_is_not_a_procedure_is_refused():
    with pytest.raises(ValueError, match="slice"):
        states.to_text((FIX / "accs-policy-105-01.pdf").read_bytes(), "pdf", "policy", jurisdiction="alabama",
                       slice_=S706, host="www.accs.edu")


def test_the_pdf_cut_is_made_only_for_the_systems_own_host():
    with pytest.raises(ValueError, match="slice"):
        states.to_text((FIX / "accs-procedure-712-01.pdf").read_bytes(), "pdf", "procedure", jurisdiction="alabama",
                       slice_=S712, host="www.alabamaachieves.org")


def test_the_sliced_text_is_accepted_as_its_procedure_and_a_title_deep_in_the_body_is_not_its_heading():
    src = {"id": "x", "jurisdiction": "alabama", "doc_type": "procedure", "format": "pdf",
           "title": "t", "identity_text": "712.01: DEGREES AND CERTIFICATES"}
    states.check_identity(src, cut("accs-procedure-712-01.pdf", S712), "pdf")
    body_mention = "Awards\n" + "\n".join(f"line {i}" for i in range(200)) + "\n712.01: DEGREES AND CERTIFICATES\n"
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src, body_mention, "pdf")


def test_an_acc_policy_prints_its_effective_date_and_no_version():
    text = pdf_to_text((FIX / "accs-policy-105-01.pdf").read_bytes())
    assert states.effective_date(text, "policy", "alabama") == "2016-04-13"
    assert states.source_version(text, "policy", "alabama", "pdf") == ""


def test_a_chancellors_procedure_that_prints_a_date_above_its_title_has_it_as_its_version():
    text = cut("accs-procedure-712-01.pdf", S712)
    assert states.source_version(text, "procedure", "alabama", "pdf") == "June 10, 2024"
    assert states.effective_date(text, "procedure", "alabama") is None


def test_a_document_whose_pages_all_print_one_revision_date_has_it_as_its_version():
    text = "2025-26 TAPE Process and FAQs:\nRevised May 19, 2025\nbody\nRevised May 19, 2025\n"
    assert states.source_version(text, "procedure", "alabama", "pdf") == "Revised May 19, 2025"
    mixed = text + "Revised June 1, 2025\n"
    assert states.source_version(mixed, "procedure", "alabama", "pdf") == ""


def test_a_resolution_is_its_heading_and_another_resolutions_text_is_refused():
    text = pdf_to_text((FIX / "sboe-resolution-202307-architecture.pdf").read_bytes())
    src = {"id": "r", "jurisdiction": "alabama", "doc_type": "policy", "format": "pdf", "title": "t",
           "identity_text": "RESOLUTION FOR REVISION OF 2022 CAREER AND TECHNICAL EDUCATION STATE COURSE OF STUDY "
                           "(Career Cluster: Architecture and Construction)"}
    states.check_identity(src, text, "pdf")
    other = {**src, "identity_text": src["identity_text"].replace("Architecture and Construction", "Finance")}
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(other, text, "pdf")
