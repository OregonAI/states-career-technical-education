"""Seam: src.states.to_text for an Arizona statute page (the Legislature's per-section page at
azleg.gov/ars/<title>/<number>.htm). Fixtures in tests/fixtures/arizona are the real pages fetched through the
Fetcher on 2026-12-03 (15-203's is a cut of the real page to the paragraphs the slice test reads)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "arizona"


def read(name: str) -> bytes:
    return (FIX / name).read_bytes()


def to_text(name, slice_=None):
    return states.to_text(read(name), "html", "statute", jurisdiction="arizona", slice_=slice_,
                          host="www.azleg.gov")


def test_a_section_page_is_its_heading_then_one_line_per_paragraph():
    assert to_text("ars-15-781.html") == (
        "15-781. Definitions\n"
        "In this article, unless the context otherwise requires:\n"
        "1. \"Career and technical education and vocational education\" means vocational and technical preparation "
        "programs for pupils in grades nine through twelve.\n"
        "2. \"Occupation\" means the principal employment, paid or unpaid, of a person.\n"
        "3. \"Program improvement services\" means those activities, services and functions carried out to develop, "
        "support and improve the quality of career and technical education and vocational education programs, "
        "including teacher education, curriculum, guidance and administration.\n"
        "4. \"Program standards\" means models designed to serve as a guide in the establishment, maintenance and "
        "evaluation of quality career and technical, vocational, and technical education programs.\n"
        "5. \"Training provider\" means an agency, council or organization providing career and technical education "
        "and vocational education or employment training, or both.\n"
        "6. \"Unpaid employment\" means work in recognized occupations for which there is no direct financial "
        "compensation.\n"
        "7. \"Vocational and technical preparation\" means an organized set of specialized courses which is directly "
        "related to the preparation of persons for occupations that normally do not require a baccalaureate or "
        "advanced degree for paid or unpaid employment or advancement and which is designed in total to provide a "
        "pupil with sufficient skills for entry into an occupation.\n")


def test_a_page_that_is_not_a_section_is_refused():
    """A landing page, a firewall page or a soft 404 answers 200 (spec, Corpus rules 10): without the Legislature's
    green section number in the first paragraph there is no section to mirror."""
    page = b"<HTML><HEAD><TITLE>Not found</TITLE></HEAD><BODY><p>The page you requested was not found.</p></BODY></HTML>"
    with pytest.raises(ValueError, match="no section heading"):
        states.to_text(page, "html", "statute", jurisdiction="arizona", host="www.azleg.gov")


def test_the_table_of_a_funding_section_keeps_its_rows_as_printed():
    text = to_text("ars-15-943.02.html")
    assert text.splitlines()[:2] == ["15-943.02. Base support level for career technical education districts",
                                     "A. The base support level for each career technical education district shall be "
                                     "computed as follows:"]
    assert "9-12 1.339 x ________ = ________" in text.splitlines()


def src(cite, title="Definitions", **kw):
    return {"id": "az-ars-x", "jurisdiction": "arizona", "doc_type": "statute", "format": "html",
            "citation": cite, "title": title, **kw}


def test_the_page_must_print_the_section_the_citation_names():
    text = to_text("ars-15-781.html")
    states.check_identity(src("A.R.S. 15-781"), text, "html")
    with pytest.raises(ValueError, match="not A.R.S. 15-782: it prints section 15-781"):
        states.check_identity(src("A.R.S. 15-782"), text, "html")


def test_a_section_number_is_not_matched_by_prefix():
    """15-78 is not 15-781, and 15-781 is not 15-781.02."""
    text = to_text("ars-15-781.html")
    with pytest.raises(ValueError, match="not A.R.S. 15-78:"):
        states.check_identity(src("A.R.S. 15-78"), text, "html")
    with pytest.raises(ValueError, match="not A.R.S. 15-781.02:"):
        states.check_identity(src("A.R.S. 15-781.02"), text, "html")


def test_the_page_must_also_print_the_seed_title():
    text = to_text("ars-15-781.html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src("A.R.S. 15-781", title="Powers and duties"), text, "html")


SLICE = {"section_start": "24. For purposes of federal law", "section_end_before": "25. Develop and maintain"}


def test_a_slice_is_the_heading_the_subsection_lead_in_and_the_paragraphs_of_the_cut():
    """15-203 is the State Board's general powers: only paragraph 24 (it serves as the state board for vocational and
    technological education) is CTE law. The lead-in `A. The state board of education shall:` stays, so the
    paragraph keeps its subject."""
    assert to_text("ars-15-203-excerpt.html", SLICE) == (
        "15-203. Powers and duties; definition\n"
        "A. The state board of education shall:\n"
        "24. For purposes of federal law, serve as the state board for vocational and technological education and "
        "meet at least four times each year solely to execute the powers and duties of the state board for "
        "vocational and technological education.\n")


def test_a_slice_whose_start_or_end_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="section_start .* is not printed"):
        to_text("ars-15-203-excerpt.html", {**SLICE, "section_start": "99. Nothing"})
    with pytest.raises(ValueError, match="section_end_before .* is not printed after"):
        to_text("ars-15-203-excerpt.html", {**SLICE, "section_end_before": "23. Adopt rules"})


def test_a_sliced_citation_names_its_section_by_the_printed_heading():
    text = to_text("ars-15-203-excerpt.html", SLICE)
    states.check_identity(src("A.R.S. 15-203(A)(24)", title="Powers and duties; definition"), text, "html")
    with pytest.raises(ValueError, match="not A.R.S. 15-204"):
        states.check_identity(src("A.R.S. 15-204(A)(24)", title="Powers and duties"), text, "html")


def test_a_statute_citation_the_hook_cannot_parse_is_refused_not_skipped():
    """A citation in another form would otherwise skip the number check and leave only the title check."""
    text = to_text("ars-15-781.html")
    with pytest.raises(ValueError, match="not a citation of the form A.R.S. <number>"):
        states.check_identity(src("ARS 15-781"), text, "html")


def page(*paras):
    """A page shaped like the Legislature's: the green section heading, then one <p> per paragraph."""
    body = "".join(f"<p>{p}</p>" for p in paras)
    return ("<HTML><BODY><p><font color=GREEN>15-999.</font> Test section</p>" + body + "<p>&nbsp;</p></BODY></HTML>").encode()


def sliced(paras, start, end):
    return states.to_text(page(*paras), "html", "statute", jurisdiction="arizona",
                          slice_={"section_start": start, "section_end_before": end}, host="www.azleg.gov")


def test_a_lead_in_is_the_nearest_colon_paragraph_of_a_shallower_level_not_a_sibling_or_a_deeper_one():
    """The cut's subject is the paragraph that opens its list. A colon line of the same or a deeper level between
    that opener and the cut (a sibling `23.`, a `(a)` under it) is not the cut's lead-in."""
    text = sliced(["A. The board shall:", "22. Adopt rules.", "23. Do each of the following:",
                   "(a) Address procedures for each of the following:", "(b) Report.",
                   "24. Serve as the board for vocational education.", "25. Other."],
                  "24. Serve as", "25. Other")
    assert text == ("15-999. Test section\nA. The board shall:\n24. Serve as the board for vocational education.\n")


def test_a_lettered_cut_takes_the_numbered_paragraph_that_opens_its_list_and_a_roman_one_its_letter():
    paras = ["B. Rules shall include:", "1. Procedures:", "(a) Apply.", "3. Allowable uses, including:",
             "(a) Developing programs.", "(b) Hiring.", "(e) Expanding college courses, including:",
             "(i) Advanced placement.", "(ii) Dual credit.", "4. Support."]
    assert sliced(paras, "(a) Developing", "4. Support").splitlines()[1] == "3. Allowable uses, including:"
    assert sliced(paras, "(ii) Dual", "4. Support").splitlines()[1] == "(e) Expanding college courses, including:"


def test_a_paragraph_is_read_by_the_tree_reader_so_a_greater_than_sign_in_an_attribute_is_not_text():
    """#116 item 2: the paragraph flattener is `html_reader`, not a tag-stripping regex (which ends a tag at the `>` inside
    an attribute value and keeps the rest of the tag as words)."""
    page = read("ars-15-781.html")
    marked = page.replace(b"In this article,", b'<a title="a>b">In</a> this article,', 1)
    assert marked != page
    got = states.to_text(marked, "html", "statute", jurisdiction="arizona", host="www.azleg.gov")
    assert got == to_text("ars-15-781.html")
