"""Seam: what the seed list rests on for Mississippi's Perkins plan on the DOL WIOA State Plan Portal.

The fixture is cut from the bytes the Fetcher returned for https://wioaplans.dol.gov/node/452016 on 2026-12-04:
the page's title, its heading and every section link. The 255 /node/ anchors are verbatim and in the page's order; the
surrounding ul/li wrapper is synthetic (added by hand), not the portal's markup. The helpers below are defined in this
file, so these tests check the reading of the fixture and the shape of the check, not any production code. The plan's own Word file answers the combined-plan
question (partner program 'Career and technical education programs ... (Perkins V)': 'No'); that answer is cited in
the seed file and was read from the published plan, not from this page."""
import re
from pathlib import Path

from corpus_toolkit.html_reader import find_all, parse

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "mississippi"
PAGE = (FIX / "portal-452016-sections.html").read_bytes()


def section_titles(raw: bytes) -> list[str]:
    """The text of every section link of a portal plan page, one string each."""
    tree = parse(raw)
    return [a.text() for a in find_all(tree, lambda n: n.tag == "a" and re.fullmatch(r"/node/\d+", n.attrs.get("href", "")))]


def perkins_sections(raw: bytes) -> list[str]:
    return [t for t in section_titles(raw) if re.search(r"perkins|career and technical", t, re.I)]


def test_the_page_is_mississippis_2024_2027_plan_and_lists_its_sections():
    assert b"<title>Mississippi PYs 2024-2027 | WIOA State Plan Portal</title>" in PAGE
    titles = section_titles(PAGE)
    assert len(titles) > 200
    assert any("Adult Education and Literacy Activities" in t for t in titles)


def test_the_plan_has_no_perkins_section():
    assert perkins_sections(PAGE) == []


def test_the_check_can_fail_a_plan_that_has_a_perkins_section_is_reported():
    broken = PAGE.replace(b"</ul>", b'<li><a href="/node/999">Perkins Career and Technical Education Program</a></li></ul>')
    assert perkins_sections(broken) == ["Perkins Career and Technical Education Program"]
