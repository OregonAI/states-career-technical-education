"""Seam: src.states (to_text) for the Revisor of Missouri's section pages (revisor.mo.gov OneSection.aspx).
Fixtures in tests/fixtures/missouri/ are the unchanged bytes fetched through the corpus Fetcher for RSMo 178.420
(one section with a bold heading span and a footnote block) and RSMo 178.550 (a long section whose subdivisions
are `<p class="norm">` paragraphs)."""
from pathlib import Path

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "missouri"
DEFINITIONS = (FIX / "rsmo-178-420.html").read_bytes()
COUNCIL = (FIX / "rsmo-178-550.html").read_bytes()


def statute(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="missouri", host="revisor.mo.gov")


def test_a_section_is_its_heading_and_its_paragraphs_one_line_each_and_nothing_of_the_page_around_it():
    lines = statute(DEFINITIONS).splitlines()
    assert lines[0] == ("178.420. Definitions. — Unless a different meaning is clearly required by the context, the "
                        "following words and phrases as used in sections 178.420 to 178.580 mean:")
    assert lines[1].startswith('(1) "Prevocational education", education of less than college grade')
    assert lines[3] == ('(3) "Vocational education", education of less than college grade, the controlling purpose '
                        'of which is to fit for profitable employment.')
    joined = "\n".join(lines)
    assert "Revisor of Missouri" not in joined and "All versions" not in joined and "bookmark" not in joined


def test_the_history_footnote_after_the_separator_is_part_of_the_section():
    lines = statute(DEFINITIONS).splitlines()
    assert lines[-4:] == ["--------",
                          "(L. 1963 p. 200 § 13-42, A.L. 1991 H.B. 51, et al., A.L. 1995 S.B. 101, A.L. 2013 H.B. 673)",
                          "(Source: RSMo 1959 § 162.010)",
                          "Effective 7-01-14"]


def test_the_soft_hyphens_that_draw_the_separator_are_not_text():
    assert "\xad" not in statute(DEFINITIONS)


def test_subdivisions_stay_in_source_order_with_their_printed_labels():
    lines = statute(COUNCIL).splitlines()
    assert lines[0].startswith('178.550. Career and technical education student protection act — council established')
    assert "(a) DECA;" in lines and "(g) Technology Student Association (TSA);" in lines
    assert lines.index("(a) DECA;") < lines.index("(g) Technology Student Association (TSA);") < lines.index(
        "(9) A school administrator or school superintendent of a school that offers career and technical education.")


def source(section, **extra):
    return {"id": "mo-rsmo-" + section.replace(".", "-"), "jurisdiction": "missouri", "doc_type": "statute",
            "format": "html", "citation": f"RSMo {section}", "title": "x", **extra}


def test_a_page_that_opens_on_another_section_than_the_one_cited_is_refused():
    # 178.420 prints "Definitions" and the footnote cites "sections 178.420 to 178.580", so a phrase check alone passes.
    wrong = source("178.550", title="Definitions")
    try:
        states.check_identity(wrong, statute(DEFINITIONS))
    except ValueError as e:
        assert "178.550" in str(e)
    else:
        raise AssertionError("the page of section 178.420 was accepted as RSMo 178.550")


def test_the_page_of_the_section_cited_is_accepted_when_it_prints_the_title():
    states.check_identity(source("178.420", title="Definitions"), statute(DEFINITIONS))
    states.check_identity(source("178.550", title="Career and Technical Education Student Protection Act"),
                          statute(COUNCIL))


def test_a_section_number_is_not_matched_as_the_prefix_of_a_longer_one():
    # 178.55 must not be accepted for the page of 178.550.
    try:
        states.check_identity(source("178.55", title="Career and Technical Education Student Protection Act"),
                              statute(COUNCIL))
    except ValueError:
        return
    raise AssertionError("178.55 matched the page of 178.550")


def test_a_page_with_no_section_text_block_is_refused_not_read_as_an_empty_section():
    # A search, error or re-laid-out page must stop the ingest, not commit an empty document.
    try:
        statute(b"<html><body><div class='menu'>Search the statutes</div></body></html>")
    except ValueError as e:
        assert "no section text block" in str(e)
    else:
        raise AssertionError("a page with no div.norm was read as a section")


def test_a_citation_that_is_not_of_the_form_rsmo_number_is_refused():
    try:
        states.check_identity(source("178.420", title="Definitions", citation="Section 178.420"), statute(DEFINITIONS))
    except ValueError as e:
        assert "not of the form" in str(e)
    else:
        raise AssertionError("a citation without the RSMo form was accepted")
