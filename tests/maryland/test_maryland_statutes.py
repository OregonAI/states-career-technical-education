"""Seam: src.states.to_text and check_identity for Maryland's Annotated Code pages. The fixtures are real bytes the
Fetcher returned on 2026-12-04 from https://mgaleg.maryland.gov/mgawebsite/Laws/StatuteText?article=ged&section=21-203&enactments=false
and section=21-207 (whole pages), and the first 30,000 bytes of https://mgaleg.maryland.gov/mgawebsite/Laws/Statutes
(the Legislature's statutes landing page, which is not a statute)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "maryland"
S203 = (FIX / "ed-21-203.html").read_bytes()
S207 = (FIX / "ed-21-207.html").read_bytes()
LANDING = (FIX / "mga-statutes-landing-head.html").read_bytes()

SRC_203 = {"id": "md-ed-21-203", "jurisdiction": "maryland", "doc_type": "statute",
           "citation": "Annotated Code of Maryland, Education Article, § 21-203", "title": "Education Article § 21-203",
           "identity_text": "§21–203."}


def statute(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="maryland", host="mgaleg.maryland.gov")


def test_a_section_is_the_article_name_its_number_and_its_paragraphs_one_per_line():
    lines = statute(S203).splitlines()
    assert lines[:2] == ["Article - Education", "§21–203."]
    assert lines[2] == "(a) Career and technical education programs in the public schools shall:"
    assert "(1) Offer a sequence of academic and occupational courses, career development, and work experience to prepare students to begin careers and to pursue lifelong learning; and" in lines


def test_the_pages_menus_buttons_and_footer_are_not_the_section():
    text = statute(S207)
    assert text.splitlines()[-1].endswith("that leads to an industry recognized certificate or credential.")
    for chrome in ("Previous", "Next", "MyMGA", "Helpful Links", "Validation"):
        assert chrome not in text


def test_a_page_with_no_statute_text_is_refused():
    with pytest.raises(ValueError, match="no statute text"):
        statute(LANDING)


def test_the_page_is_the_cited_section():
    states.check_identity(SRC_203, statute(S203), "the page")      # does not raise


@pytest.mark.parametrize("change", [{"citation": "Annotated Code of Maryland, Education Article, § 21-204"},
                                    {"citation": "Annotated Code of Maryland, Labor and Employment Article, § 21-203"},
                                    {"identity_text": "§21–204."}])
def test_another_section_or_article_is_refused(change):
    with pytest.raises(ValueError, match="is not the cited"):
        states.check_identity({**SRC_203, **change}, statute(S203), "the page")


def test_a_statute_has_no_effective_date_of_its_own():
    assert states.effective_date(statute(S203), "statute", "maryland") is None


# ---- a subsection slice: section 2-205 mixes the State Board's general powers with one CTE provision --------------

S205 = (FIX / "ed-2-205.html").read_bytes()
H = {"section_start": "(h) (1) With the advice of the State Superintendent", "section_end_before": "(i) (1) With the advice of the State Superintendent"}
SRC_205H = {"id": "md-ed-2-205-h", "jurisdiction": "maryland", "doc_type": "statute", "slice": H,
            "citation": "Annotated Code of Maryland, Education Article, § 2-205(h)", "title": "Education Article § 2-205(h)",
            "identity_text": "§2–205."}


def sliced(slice_, raw=S205):
    return states.to_text(raw, "html", "statute", jurisdiction="maryland", slice_=slice_, host="mgaleg.maryland.gov")


def test_a_slice_keeps_the_article_and_section_lines_then_runs_from_its_first_line_to_the_line_before_its_end():
    lines = sliced(H).splitlines()
    assert lines[:3] == ["Article - Education", "§2–205.", lines[2]]
    assert lines[2].startswith("(h) (1) With the advice of the State Superintendent, the State Board shall establish basic policy")
    assert lines[-1].endswith("Enrollment criteria developed for this purpose shall ensure equal access to programs.")
    assert "(a) In addition to the other powers" not in "\n".join(lines) and "shall investigate" not in "\n".join(lines)


def test_the_cut_is_of_the_pages_lines_so_a_line_that_only_looks_like_the_end_is_not_the_end():
    # "(i) Public school officials and teachers;" is inside (h)(2) and starts with "(i) " too
    assert "(i) Public school officials and teachers;" in sliced(H).splitlines()


def test_a_start_or_end_that_is_not_a_line_of_the_page_is_refused_not_guessed():
    with pytest.raises(ValueError, match="section_start"):
        sliced({**H, "section_start": "(z) Nothing prints this"})
    with pytest.raises(ValueError, match="section_end_before"):
        sliced({**H, "section_end_before": "(z) Nothing prints this"})
    with pytest.raises(ValueError, match="section_end_before"):      # an end that is printed only before the start
        sliced({**H, "section_end_before": "(a) In addition to the other powers"})


def test_the_slice_is_the_cited_subsection():
    states.check_identity(SRC_205H, sliced(H), "the page")


def test_a_slice_that_opens_on_another_subsection_than_the_citation_names_is_refused():
    other = {"section_start": "(i) (1) With the advice of the State Superintendent", "section_end_before": "(j) (1) The State Board shall send the Governor"}
    with pytest.raises(ValueError, match="is not the cited"):
        states.check_identity(SRC_205H, sliced(other), "the page")


def test_a_decimal_section_is_the_cited_section_and_its_neighbour_is_not():
    src = {"id": "md-ed-7-205-1", "jurisdiction": "maryland", "doc_type": "statute",
           "citation": "Annotated Code of Maryland, Education Article, § 7-205.1", "title": "x"}
    text = "Article - Education\n§7–205.1.\n(a) x\n"
    states.check_identity(src, text, "the page")
    with pytest.raises(ValueError, match="is not the cited section"):
        states.check_identity({**src, "citation": "Annotated Code of Maryland, Education Article, § 7-205"}, text, "the page")
