"""Seam: src.states.to_text, check_identity and notes for the D.C. Code's section pages (code.dccouncil.gov, the Council's
D.C. Law Library). The fixtures are the pages as the corpus Fetcher returned them on 2026-12-04: § 38-2612 (a short whole
section), § 38-2612.01 (a section with a defined-terms list), § 38-2602 (a long section of which the seed list takes two
paragraphs) and § 38-2608 (of which it takes subsection (f)). Expected text is written out from the printed page, not
derived by the code under test."""
import importlib
from pathlib import Path

import pytest

from src import states

DC = importlib.import_module("src.states.district-of-columbia")
FIX = Path(__file__).resolve().parent.parent / "fixtures" / "district-of-columbia"
HOST = "code.dccouncil.gov"


def page(name):
    return (FIX / name).read_bytes()


def cut(name, slice_=None):
    return states.to_text(page(name), "html", "statute", jurisdiction="district-of-columbia", slice_=slice_, host=HOST)


def src(citation, title, **more):
    return {"id": "dc-code-x", "jurisdiction": "district-of-columbia", "doc_type": "statute", "citation": citation,
            "title": title, "format": "html", **more}


# ---- a whole section ----------------------------------------------------------------------------

def test_a_section_is_its_heading_its_paragraphs_and_the_credit_line():
    lines = cut("dc-code-38-2612.html").splitlines()
    assert lines[0] == "§ 38–2612. CTE Grant Program Fund."
    assert lines[1] == ("(a)(1) There is established the CTE Grant Program Fund, which shall be administered by OSSE in "
                        "accordance with subsections (c) and (d) of this section.")
    assert lines[-1] == ("(Oct. 21, 2000, D.C. Law 13-176, § 7f; as added Feb. 22, 2014, D.C. Law 20-87, § 2(c), "
                         "61 DCR 309.)")
    assert len(lines) == 10      # heading, eight paragraphs, credit


def test_the_editors_annotations_after_the_credit_are_not_the_section():
    text = cut("dc-code-38-2612.html")
    assert "Section References" not in text
    assert "Effect of Amendments" not in text
    assert "Educator Evaluation Data Collection" not in text      # the Temporary Legislation note
    assert "Powered by the non-profit Open Law Library" not in text
    assert "Previous" not in text.splitlines()


def test_a_link_inside_a_paragraph_keeps_its_words_and_a_defined_term_list_keeps_its_order():
    lines = cut("dc-code-38-2612-01.html").splitlines()
    assert "(c) Except as provided in subsection (d) of this section" not in " ".join(lines)   # that is § 38-2612
    assert any(l.startswith("(2) \"CTE\" means career and technical education programming funded by a grant") for l in lines)
    assert lines.index("(d) For the purposes of this section, the term:") < lines.index(
        "(8) \"Work-based learning\" shall have the same meaning as provided in section 3(55) of the Carl D. Perkins "
        "Vocational and Technical Education Act of 2006, approved August 12, 2006 (120 Stat.685; 20 U.S.C. § 2302(55)).")


def test_a_page_that_is_not_a_code_section_is_refused():
    with pytest.raises(ValueError, match="no section heading"):
        states.to_text(b"<html><body><h1>Just a moment...</h1><p>Checking your browser</p></body></html>",
                       "html", "statute", jurisdiction="district-of-columbia", slice_=None, host=HOST)


# ---- a paragraph or subsection of a long section ---------------------------------------------------

P21 = {"section_start": "(21) Implement and administer the CTE grant program",
       "section_end_before": "(22) Administer the Healthy Schools Fund"}
P29 = {"section_start": "(29) Have the authority to issue grants",
       "section_end_before": "(29A) Have the authority to increase access"}
SUB_F = {"section_start": "(f) OSSE shall provide funding for all costs associated with the 24-hour vocational",
         "section_end_before": "(g) OSSE shall deem valid all diplomas"}


def test_a_slice_is_the_sections_heading_and_the_printed_lines_from_start_to_the_line_before_the_end():
    assert cut("dc-code-38-2602.html", P21) == (
        "§ 38–2602. Responsibilities.\n"
        "(21) Implement and administer the CTE grant program established by § 38-2611 and administer the CTE Grant "
        "Program Fund established by § 38-2612;\n")


def test_a_slice_of_a_paragraph_with_subparagraphs_keeps_them_all_and_stops_before_the_next_paragraph():
    lines = cut("dc-code-38-2602.html", P29).splitlines()
    assert lines[0] == "§ 38–2602. Responsibilities."
    assert lines[1].startswith("(29) Have the authority to issue grants, from funds under its administration")
    assert lines[2] == "(A) Programs implementing career and technical education;"
    assert lines[-1] == "(D) Programs focused on a successful transition to college and careers;"
    assert not any(l.startswith("(29A)") for l in lines)


def test_a_slice_never_carries_the_credit_line_of_the_section_it_is_cut_from():
    assert "D.C. Law" not in cut("dc-code-38-2608.html", SUB_F)
    assert cut("dc-code-38-2608.html", SUB_F).splitlines()[1].endswith("to employ 2 career technical educators at Cardozo and Phelps.")


def test_a_slice_whose_start_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="section_start"):
        cut("dc-code-38-2608.html", {**SUB_F, "section_start": "(z) nothing like this"})


def test_a_slice_whose_end_is_not_printed_after_the_start_is_refused():
    with pytest.raises(ValueError, match="section_end_before"):
        cut("dc-code-38-2608.html", {**SUB_F, "section_end_before": "(h) not printed"})


# ---- identity: the page is the section the entry cites ---------------------------------------------

def check(entry, name, slice_=None):
    text = cut(name, slice_)
    states.check_identity({**entry, "slice": slice_} if slice_ else entry, text, "html")


def test_the_heading_must_carry_the_section_number_the_entry_cites():
    entry = src("D.C. Code § 38-2612", "CTE Grant Program Fund")
    check(entry, "dc-code-38-2612.html")                                        # accepted
    with pytest.raises(ValueError, match="is not D.C. Code § 38-2611"):
        check({**entry, "citation": "D.C. Code § 38-2611", "title": "CTE grant program"}, "dc-code-38-2612.html")


def test_a_slice_is_checked_by_the_heading_of_its_section_and_the_paragraph_it_opens_on():
    entry = src("D.C. Code § 38-2602(b)(21)", "Responsibilities (paragraph (21): the CTE grant program and fund)",
                identity_text="§ 38–2602. Responsibilities.")
    check(entry, "dc-code-38-2602.html", P21)
    with pytest.raises(ValueError, match="is not D.C. Code § 38-2608"):
        check({**entry, "citation": "D.C. Code § 38-2608(f)"}, "dc-code-38-2602.html", P21)


def test_a_section_citation_with_a_decimal_number_is_matched_whole_not_by_its_prefix():
    entry = src("D.C. Code § 38-2612", "CTE and dual enrollment reporting")
    with pytest.raises(ValueError, match="is not D.C. Code § 38-2612"):
        check(entry, "dc-code-38-2612-01.html")           # § 38-2612.01 is not § 38-2612


def test_a_paragraph_is_read_by_the_tree_reader_so_a_greater_than_sign_in_an_attribute_is_not_text():
    """#116 item 2: the fragment flattener is `html_reader`, not a tag-stripping regex (which ends a tag at the `>` inside
    an attribute value and keeps the rest of the tag as words)."""
    raw = page("dc-code-38-2612.html")
    marked = raw.replace(b"There is established the", b'There is <a title="a>b">established</a> the', 1)
    assert marked != raw
    assert states.to_text(marked, "html", "statute", jurisdiction="district-of-columbia", host=HOST) == cut("dc-code-38-2612.html")
