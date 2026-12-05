"""Seam: src.states (source_version) for the month an SCDE document prints about itself: `Updated June 2026` on a
guide's cover, `Revision 1.4 – November 2026` on the modernized programs guide's, `April 2026` under each page of the
Perkins plan, `| May 2022` in a notice's footer. The cover and footer lines below are the printed lines of the files
fetched 2026-12-04."""
import pytest

from src import states

from test_south_carolina_perkins_plan import APPENDIX_A, BLOCK_A, plan


def version(text, doc_type="procedure", fmt="pdf"):
    return states.source_version(text, doc_type, "south-carolina", fmt)


@pytest.mark.parametrize("text, want", [
    ("Student Reporting Procedures Guide for\n  PowerSchool Data Entry\n   Office of Career Readiness\n    Updated November 2026\n",
     "November 2026"),
    ("CTE Federal Perkins V Guidelines\n\nOffice of Career Readiness\n\n\nUpdated June 2026\n\nSouth Carolina Department of Education\n",
     "June 2026"),
    ("South Carolina Modernized\n  Career and Technical\n   Education Programs\n     September 2026\n"
     "     Revision 1.4 – November 2026\nIntroduction\n", "Revision 1.4 – November 2026"),
    ("last paragraph.\n\n  Office of Career and Technical Education (OCTE) | May 2022\n", "May 2022"),
])
def test_a_guide_prints_the_month_it_was_updated_and_that_is_its_version(text, want):
    assert version(text) == want


def test_a_plan_block_prints_the_month_of_the_plan_under_each_page():
    assert version(plan(BLOCK_A), "perkins_plan") == "April 2026"
    assert version(plan(APPENDIX_A), "perkins_plan") == "April 2026"


def test_a_source_that_prints_no_such_line_has_no_version_of_its_own():
    assert version("OFFICE OF CAREER AND TECHNOLOGY EDUCATION\n\nMANAGEMENT GUIDELINES for CATE EQUIPMENT\n") == ""


# Printed lines of the files fetched 2026-12-05 (pdftotext -layout of the cover; pandoc plain text for the Word file).
def test_a_cover_month_printed_with_a_comma_is_its_version_as_printed():
    cover = ("South Carolina Career and\n   Technical Education\n  Secondary Program\n       Review\n       Handbook\n\n"
             "         April, 2026\n                    South Carolina CTE\n")
    assert version(cover) == "April, 2026"


def test_a_cover_that_prints_only_a_full_date_has_that_date_as_its_version():
    cover = ("Expanding Dual Credit Opportunities\n for Career and Technical Education\n  (CTE) Completer Status\n"
             "  Pursuant to State Board of Education Regulation 43-234\n\n                     January 30, 2025\n\n\n"
             "                      Ellen E. Weaver\n")
    assert version(cover) == "January 30, 2025"


def test_a_word_file_prints_its_updated_month_on_the_cover_too():
    text = "Career and Technical Education \n\n High Quality Measures\n\nOffice of Career Readiness\n\nUpdated June 2025\n\nSouth Carolina Department of Education\n"
    assert version(text, fmt="docx") == "June 2025"


def test_a_full_date_inside_a_sentence_is_not_a_version():
    assert version("The plan was approved by ED on July 3, 2019 and amended later.\n") == ""


def test_a_cover_month_wins_over_a_full_date_printed_in_a_page_footer():
    # The School Counseling and Career Guidance Model prints `June 2026` on its cover and `September 16, 2026` in its footers.
    text = ("School Counseling and\n Career Guidance Model\n\n          June 2026\n\nlater pages\n\n"
            "  South Carolina Department of Education\n   September 16, 2026\n")
    assert version(text) == "June 2026"


def test_a_sentence_that_ends_a_line_with_a_full_date_is_not_a_version():
    assert version("The plan was approved by the department on\nthe last day, July 3, 2019\n") == ""
