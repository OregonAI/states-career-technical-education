"""Seam: src.states (to_text, check_identity, effective_date, source_version) for the Idaho Legislature's section
pages (one Idaho Code section per page). Fixtures in tests/fixtures/idaho/ are unchanged bytes cut from pages fetched
2026-11-19 through the corpus Fetcher: the page head through </title>, then the statute region (`pgbrk`), then
everything after the region's embedded `</body></html>` to the end of the file (the "How current is this law?" link, the
footer with the legislator finder, and the page's scripts), for section 33-1614. The reader must stop
at that embedded `</body>`: the tests below fail on a reader that does not."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "idaho"
S1614 = (FIX / "idc-33-1614.html").read_bytes()
HOST = "legislature.idaho.gov"


def idc(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="idaho", host=HOST)


SRC_1614 = {"id": "id-idc-33-1614", "jurisdiction": "idaho", "doc_type": "statute", "format": "html",
            "citation": "Idaho Code section 33-1614", "title": "33-1614: Career exploration"}


def test_a_section_page_is_the_statute_region_one_line_per_source_paragraph():
    lines = idc(S1614).splitlines()
    assert lines[:4] == ["TITLE 33", "EDUCATION", "CHAPTER 16", "COURSES OF INSTRUCTION"]
    assert lines[4].startswith("33-1614. Career exploration. (1) Starting in fiscal year 2024, every student in "
                               "grade 7 or grade 8 enrolled in an Idaho public school district")
    assert lines[4].endswith("as online courses, or as hybrid courses consisting of a combination of online and "
                             "in-person instruction.")
    assert lines[-2:] == ["History:", "[33-1614, added 2023, ch. 243, sec. 1, p. 743.]"]
    assert ("(6) Professional development funding provided pursuant to section 33-1002, Idaho Code, may be used "
            "to provide professional development to career exploration course instructors.") in lines


def test_no_navigation_script_or_footer_is_in_the_text():
    assert b"Maintained By" in S1614 and b"Legislator" in S1614.split(b"</body></html>")[1]    # the fixture holds the footer
    text = idc(S1614)
    for furniture in ("Legislator", "How current", "function", "Maintained By", "\u00a9"):
        assert furniture not in text


def test_a_page_whose_statute_region_has_no_embedded_body_end_is_refused():
    """Without the `</body></html>` the page embeds after the statute, the first `</body>` is the page's own end and the
    region would run through the footer and scripts: the reader refuses it rather than commit them."""
    broken = S1614.replace(b"</body></html>", b"", 1)
    assert broken != S1614
    with pytest.raises(ValueError, match="page furniture"):
        idc(broken)


def test_a_page_with_no_statute_region_is_refused():
    with pytest.raises(ValueError, match="no statute region"):
        idc(b"<html><body>Access denied</body></html>")


def test_a_section_page_is_the_cited_section_when_it_prints_the_number_and_the_title():
    states.check_identity(SRC_1614, idc(S1614), "html")


def test_a_page_for_another_section_is_not_the_cited_section():
    with pytest.raises(ValueError, match="not Idaho Code section 33-1615"):
        states.check_identity({**SRC_1614, "citation": "Idaho Code section 33-1615",
                               "title": "33-1615: Career exploration"}, idc(S1614), "html")


def test_a_section_whose_title_differs_from_the_page_is_not_the_cited_section():
    with pytest.raises(ValueError, match="not Idaho Code section 33-1614"):
        states.check_identity({**SRC_1614, "title": "33-1614: Something else"}, idc(S1614), "html")


def test_a_statute_prints_no_effective_date_and_no_version():
    text = idc(S1614)
    assert states.effective_date(text, "statute", "idaho") is None
    assert states.source_version(text, "statute", "idaho", "html") == ""


def test_a_seed_title_writes_a_dash_as_a_double_hyphen_and_the_page_prints_it_as_a_dash():
    src = {**SRC_1614, "citation": "Idaho Code section 33-9999", "title": "33-9999: Alpha -- Beta -- Gamma"}
    states.check_identity(src, "TITLE 33\n33-9999. ALPHA \u2014 BETA \u2014 GAMMA. The text.\n", "html")


def test_a_table_in_the_statute_region_is_one_line_per_row_and_its_words_keep_their_order():
    """#116 item 2: the region is read by `html_reader` (a regex over <div> printed each cell of a table on its own line;
    Idaho Code 33-1004B's four allocation tables). The words and their order are those of the source."""
    page = (b'<html><body><div class="pgbrk"><div>(c) Effective July 1, 2021, the allocation shall be:</div>'
            b'<table><tr><td><div>Base</div></td><td><div>Allocation</div></td></tr>'
            b'<tr><td><div>Residency</div></td><td><div>$40,369</div></td></tr></table><div>(d) Next.</div></div></body></html>')
    assert idc(page).splitlines() == ["(c) Effective July 1, 2021, the allocation shall be:", "Base | Allocation",
                                      "Residency | $40,369", "(d) Next."]


def test_a_paragraph_is_read_by_the_tree_reader_so_a_greater_than_sign_in_an_attribute_is_not_text():
    """#116 item 2: a tag-stripping regex ends a tag at the `>` inside an attribute value and keeps the rest as words."""
    marked = S1614.replace(b"Career exploration", b'<a title="a>b">Career</a> exploration', 1)
    assert marked != S1614
    assert idc(marked) == idc(S1614)
