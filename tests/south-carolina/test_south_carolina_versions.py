"""Seam: src.states (source_version) for the month an SCDE document prints about itself: `Updated June 2026` on a
guide's cover, `Revision 1.4 – November 2026` on the modernized programs guide's, `April 2026` under each page of the
Perkins plan, `| May 2022` in a notice's footer. The cover and footer lines below are the printed lines of the files
fetched 2026-12-04."""
import pytest

from src import states

from test_south_carolina_perkins_plan import APPENDIX_A, BLOCK_A, plan


def version(text, doc_type="procedure"):
    return states.source_version(text, doc_type, "south-carolina", "pdf")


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
