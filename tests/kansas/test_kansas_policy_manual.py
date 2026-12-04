"""Seam: src.states (to_text, check_identity, source_version) for slices of the Kansas Board of Regents Policy Manual
(https://kansasregents.gov/resources/PDF/About/Policies_ByLaws_Missions/11232026_Policy_Manual.pdf, 186 pages, 'Rev. 11/23/2026'),
cut at its printed section headings. tests/fixtures/kansas/policy-manual-pages.pdf holds pages vii (table of contents) and
136 to 139, 156, 174 to 177 of the bytes fetched 2026-12-04 through the corpus Fetcher, each page unchanged (pdfseparate and
pdfunite): Chapter III.A.5 (approval of programs for community colleges, technical colleges and the Institute of Technology),
III.A.10 (definition of certificate) and the manual's last section, III.D.2 (Kansas Technology Innovation and Internship Grants)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "kansas"
MANUAL = (FIX / "policy-manual-pages.pdf").read_bytes()

A5 = {"section_start": "5    APPROVAL OF PROGRAMS FOR COMMUNITY COLLEGES, TECHNICAL COLLEGES AND WASHBURN\n",
      "section_end_before": "6    APPROVAL OF CREDIT COURSES FOR COMMUNITY COLLEGES, TECHNICAL COLLEGES, AND\n"}
A10 = {"section_start": "10   DEFINITION OF CERTIFICATE FOR COMMUNITY COLLEGES AND TECHNICAL COLLEGES\n",
       "section_end_before": "11   COLLABORATIVE PROGRAM/DEGREE\n"}
D2 = {"section_start": "2    KANSAS TECHNOLOGY INNOVATION AND INTERNSHIP GRANTS\n",
      "section_end_before": "Kansas Board of Regents                                        177"}


def policy(slice_, raw=MANUAL):
    return states.to_text(raw, "pdf", "policy", jurisdiction="kansas", slice_=slice_, host="kansasregents.gov")


def test_a_section_is_the_lines_from_its_heading_to_the_next_sections_heading_page_furniture_kept_as_extracted():
    text = policy(A5)
    assert text.startswith("5    APPROVAL OF PROGRAMS FOR COMMUNITY COLLEGES, TECHNICAL COLLEGES AND WASHBURN\n")
    assert "Board approval is required for the establishment of new degree and" in text
    assert "Program approval does not indicate eligibility for Perkins funds." in text
    assert "Policy Manual (Rev. 11/23/2026)" in text            # a page footer inside the section stays as extracted
    assert "APPROVAL OF CREDIT COURSES" not in text


def test_the_manuals_last_section_ends_before_the_last_pages_footer():
    text = policy(D2)
    assert text.rstrip().endswith("for grants.")
    assert "Grants are awarded on a" in text and "Kansas Board of Regents                                        177" not in text


def test_a_short_section_is_just_its_heading_and_text():
    assert policy(A10).splitlines()[-1].endswith("not exceeding 15 semester hours.")


def test_the_version_is_the_revision_the_manual_prints_on_every_page():
    assert states.source_version(policy(A5), "policy", "kansas", "pdf") == "Rev. 11/23/2026"


def test_a_section_is_the_cited_one_when_its_heading_is_a_line_of_the_text():
    src = {"id": "ks-x", "jurisdiction": "kansas", "doc_type": "policy", "citation": "KBOR Policy Manual, Ch. III.A.10",
           "title": "DEFINITION OF CERTIFICATE FOR COMMUNITY COLLEGES AND TECHNICAL COLLEGES", "slice": A10, "format": "pdf"}
    states.check_identity(src, policy(A10))
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**src, "title": "COLLABORATIVE PROGRAM/DEGREE"}, policy(A10))


def test_a_pdf_that_is_not_the_policy_manual_is_not_cut():
    with pytest.raises(ValueError, match="not the Kansas Board of Regents Policy Manual"):
        policy(A10, (FIX / "plan-pages.pdf").read_bytes())
