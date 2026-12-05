"""Seam: src.states.to_text for a Nebraska statute page (the Legislature's per-section page at
nebraskalegislature.gov/laws/statutes.php?statute=<number>). Fixtures in tests/fixtures/nebraska are the real
pages fetched through the Fetcher on 2026-12-04."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "nebraska"


def to_text(name):
    return states.to_text((FIX / name).read_bytes(), "html", "statute", jurisdiction="nebraska",
                          host="nebraskalegislature.gov")


def test_a_section_page_is_its_heading_its_paragraphs_and_its_source_history():
    lines = to_text("rs-79-777.html").splitlines()
    assert lines[0] == ("79-777. Career academy; establishment and operation; duties; funding; department; "
                        "define standards and criteria.")
    assert lines[1].startswith("(1) Any school district, with the approval of the State Department of Education, "
                               "may establish and operate a career academy.")
    assert lines[-3:] == ["(5) The State Board of Education may adopt and promulgate rules and regulations to carry "
                          "out this section.",
                          "Source",
                          "- Laws 2012, LB870, § 4."]


def test_a_page_that_is_not_a_section_is_refused():
    """A landing page, a firewall page or a soft 404 answers 200 (spec, Corpus rules 10): without the statute panel
    there is no section to mirror."""
    page = b"<html><head><title>Not found</title></head><body><p>The page you requested was not found.</p></body></html>"
    with pytest.raises(ValueError, match="no statute panel"):
        states.to_text(page, "html", "statute", jurisdiction="nebraska", host="nebraskalegislature.gov")


def src(cite, title, **kw):
    return {"id": "ne-rs-x", "jurisdiction": "nebraska", "doc_type": "statute", "format": "html",
            "citation": cite, "title": title, **kw}


TITLE_777 = "Career academy; establishment and operation; duties; funding; department; define standards and criteria."


def test_the_page_must_print_the_section_the_citation_names():
    text = to_text("rs-79-777.html")
    states.check_identity(src("Nebraska Revised Statute 79-777", TITLE_777), text, "html")
    with pytest.raises(ValueError, match="not Nebraska Revised Statute 79-778: it prints section 79-777"):
        states.check_identity(src("Nebraska Revised Statute 79-778", TITLE_777), text, "html")


def test_a_section_number_is_not_matched_by_prefix():
    """85-121 is not 85-121.04, and 85-121.04 is not 85-121."""
    text = to_text("rs-85-121.04.html")
    states.check_identity(src("Nebraska Revised Statute 85-121.04", "Program review; required."), text, "html")
    with pytest.raises(ValueError, match="not Nebraska Revised Statute 85-121: it prints section 85-121.04"):
        states.check_identity(src("Nebraska Revised Statute 85-121", "Program review; required."), text, "html")


def test_a_repealed_section_is_refused_because_only_law_in_force_is_mirrored():
    text = to_text("rs-79-321-repealed.html")
    assert text.splitlines()[0].startswith("79-321. Repealed.")
    with pytest.raises(ValueError, match="repealed"):
        states.check_identity(src("Nebraska Revised Statute 79-321", "Repealed."), text, "html")


def test_a_source_history_keeps_every_enacting_act_and_the_operative_date_as_printed():
    lines = to_text("rs-85-1539.html").splitlines()
    i = lines.index("Source")
    assert lines[i:] == ["Source",
                         "- Laws 1989, LB 305, § 2;",
                         "- R.S.Supp.,1992, § 79-2663;",
                         "- Laws 1993, LB 239, § 61;",
                         "- Laws 2012, LB946, § 22;",
                         "- Laws 2013, LB211, § 4;",
                         "- Laws 2026, LB1072, § 225.",
                         "- Operative Date: July 1, 2026"]


def test_a_cross_reference_is_kept():
    assert to_text("rs-85-121.04.html").splitlines()[-2:] == [
        "Cross References",
        "- Coordinating Commission for Postsecondary Education Act, see section 85-1401."]


FULL_79_777 = """79-777. Career academy; establishment and operation; duties; funding; department; define standards and criteria.
(1) Any school district, with the approval of the State Department of Education, may establish and operate a career academy. The purpose of a career academy is to provide students with a career-based educational curriculum. A school district may partner with another school district, an educational service unit, a learning community, a postsecondary educational institution, or a private entity in the establishment and operation of a career academy.
(2) A career academy established pursuant to subsection (1) of this section shall:
(a) Recruit students who seek a career-based curriculum, which curriculum shall be based on criteria determined by the department;
(b) Recruit and hire instructors based on their expertise in career-based education; and
(c) Provide a rigorous academic curriculum with a transition component to prepare students for the workforce, including, but not limited to, internships, job training, and skills training.
(3) In addition to funding from the establishing school district or any of the district's partners, a career academy may also receive private donations for operating expenses.
(4) The department shall define standards and criteria for (a) the establishment, evaluation, and continuing approval of career academies, (b) career-based curriculum utilized by career academies, (c) the necessary data elements and collection of data pertaining to career academies, including, but not limited to, the number of students enrolled in a career academy and their grade levels, and (d) the establishment of advisory boards consisting of business and education representatives to provide guidance and direction for the operation of career academies.
(5) The State Board of Education may adopt and promulgate rules and regulations to carry out this section.
Source
- Laws 2012, LB870, § 4.
"""


def test_a_section_is_mirrored_whole_with_no_paragraph_dropped():
    """The whole section as the page prints it (every paragraph, in order): a hook that loses a middle paragraph fails."""
    assert to_text("rs-79-777.html") == FULL_79_777
