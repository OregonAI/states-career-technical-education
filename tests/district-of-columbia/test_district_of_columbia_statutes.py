"""Seam: src.states.to_text, check_identity and notes for the D.C. Code's sections, read from the Council's bulk XML
(github.com/DCCouncil/law-xml-codified, the files at commit 16f4863fb21ba899769dd630c2f2c3747a599c16, one per section). The
fixtures are the unchanged bytes the corpus Fetcher got from raw.githubusercontent.com on 2026-12-16: § 38-2612 (a short
whole section), § 38-2612.01 (a section with a defined-terms list), § 38-2602 (a long section of which the seed list takes
two paragraphs), § 38-2608 (of which it takes subsection (f)) and § 38-2612.02 (an amendment the file records only as
attributes). Expected text is written out from the files, not derived by the code under test."""
import importlib
from pathlib import Path

import pytest

from src import ingest, states

DC = importlib.import_module("src.states.district-of-columbia")
FIX = Path(__file__).resolve().parent.parent / "fixtures" / "district-of-columbia"
HOST = "raw.githubusercontent.com"
COMMIT = "16f4863fb21ba899769dd630c2f2c3747a599c16"
BASE = f"https://raw.githubusercontent.com/DCCouncil/law-xml-codified/{COMMIT}/us/dc/council/code/titles/38/sections"


def page(section):
    return (FIX / f"dc-code-{section}.xml").read_bytes()


def cut(section, slice_=None):
    return states.to_text(page(section), "xml", "statute", jurisdiction="district-of-columbia", slice_=slice_, host=HOST)


def src(citation, title, section, **more):
    return {"id": "dc-code-x", "jurisdiction": "district-of-columbia", "doc_type": "statute", "citation": citation,
            "title": title, "format": "xml", "url": f"{BASE}/{section}.xml", **more}


# ---- a whole section ----------------------------------------------------------------------------

def test_a_section_is_its_heading_its_paragraphs_and_the_credit_line():
    lines = cut("38-2612").splitlines()
    assert lines[0] == "§ 38-2612. CTE Grant Program Fund."
    assert lines[1] == ("(a)(1) There is established the CTE Grant Program Fund, which shall be administered by OSSE in "
                        "accordance with subsections (c) and (d) of this section.")
    assert lines[-1] == ("(Oct. 21, 2000, D.C. Law 13-176, § 7f; as added Feb. 22, 2014, D.C. Law 20-87, § 2(c), "
                         "61 DCR 309)")
    assert len(lines) == 10      # heading, eight paragraphs, credit


def test_an_amendment_the_file_holds_only_as_attributes_is_in_the_credit_line_without_a_register_cite():
    assert cut("38-2612.02").splitlines()[-1] == ("(Oct. 21, 2000, D.C. Law 13-176, § 7f-2; as added 2026-10-02, "
                                                  "D.C. Law 26-189, §4012)")


def test_the_editors_annotations_after_the_credit_are_not_the_section():
    text = cut("38-2612")
    assert "Section References" not in text
    assert "Effect of Amendments" not in text
    assert "Educator Evaluation Data Collection" not in text      # the Temporary Legislation note


def test_a_cite_inside_a_paragraph_keeps_its_words_and_a_defined_term_list_keeps_its_order():
    lines = cut("38-2612.01").splitlines()
    assert "(c) Except as provided in subsection (d) of this section" not in " ".join(lines)   # that is § 38-2612
    assert any(l.startswith('(2) "CTE" means career and technical education programming funded by a grant') for l in lines)
    assert lines.index("(d) For the purposes of this section, the term:") < lines.index(
        '(8) "Work-based learning" shall have the same meaning as provided in section 3(55) of the Carl D. Perkins '
        'Vocational and Technical Education Act of 2006, approved August 12, 2006 (120 Stat.685; 20 U.S.C. § 2302(55)).')


def test_bytes_that_are_not_a_code_section_are_refused():
    with pytest.raises(ValueError):
        states.to_text(b"<html><body><h1>Just a moment...</h1><p>Checking your browser</p></body></html>",
                       "xml", "statute", jurisdiction="district-of-columbia", slice_=None, host=HOST)


def test_a_file_with_a_container_root_is_refused_because_a_section_entry_is_one_section_file():
    with pytest.raises(ValueError, match="container"):
        states.to_text((FIX.parent / "maryland" / "comar-13a-04-02.xml").read_bytes(), "xml", "statute",
                       jurisdiction="district-of-columbia", slice_=None, host=HOST)


# ---- a paragraph or subsection of a long section ---------------------------------------------------

P21 = {"section_start": "(21) Implement and administer the CTE grant program",
       "section_end_before": "(22) Administer the Healthy Schools Fund"}
P29 = {"section_start": "(29) Have the authority to issue grants",
       "section_end_before": "(29A) Have the authority to increase access"}
SUB_F = {"section_start": "(f) OSSE shall provide funding for all costs associated with the 24-hour vocational",
         "section_end_before": "(g) OSSE shall deem valid all diplomas"}


def test_a_slice_is_the_sections_heading_and_the_printed_lines_from_start_to_the_line_before_the_end():
    assert cut("38-2602", P21) == (
        "§ 38-2602. Responsibilities.\n"
        "(21) Implement and administer the CTE grant program established by § 38-2611 and administer the CTE Grant "
        "Program Fund established by § 38-2612;\n")


def test_a_slice_of_a_paragraph_with_subparagraphs_keeps_them_all_and_stops_before_the_next_paragraph():
    lines = cut("38-2602", P29).splitlines()
    assert lines[0] == "§ 38-2602. Responsibilities."
    assert lines[1].startswith("(29) Have the authority to issue grants, from funds under its administration")
    assert lines[2] == "(A) Programs implementing career and technical education;"
    assert lines[-1] == "(D) Programs focused on a successful transition to college and careers;"
    assert not any(l.startswith("(29A)") for l in lines)


def test_a_slice_never_carries_the_credit_line_of_the_section_it_is_cut_from():
    assert "D.C. Law" not in cut("38-2608", SUB_F)
    assert cut("38-2608", SUB_F).splitlines()[1].endswith("to employ 2 career technical educators at Cardozo and Phelps.")


def test_a_slice_whose_start_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="section_start"):
        cut("38-2608", {**SUB_F, "section_start": "(z) nothing like this"})


def test_a_slice_whose_end_is_not_printed_after_the_start_is_refused():
    with pytest.raises(ValueError, match="section_end_before"):
        cut("38-2608", {**SUB_F, "section_end_before": "(h) not printed"})


# ---- identity: the file is the section the entry cites ---------------------------------------------

def check(entry, section, slice_=None):
    text = cut(section, slice_)
    states.check_identity({**entry, "slice": slice_} if slice_ else entry, text, "xml")


def test_the_heading_must_carry_the_section_number_the_entry_cites():
    entry = src("D.C. Code § 38-2612", "CTE Grant Program Fund", "38-2612")
    check(entry, "38-2612")                                                     # accepted
    with pytest.raises(ValueError, match="is not D.C. Code § 38-2611"):
        check({**entry, "citation": "D.C. Code § 38-2611", "title": "CTE grant program"}, "38-2612")


def test_the_files_address_must_be_the_section_the_entry_cites():
    entry = src("D.C. Code § 38-2612", "CTE Grant Program Fund", "38-2611")        # the right text at another section's address
    with pytest.raises(ValueError, match="is not D.C. Code § 38-2612"):
        check(entry, "38-2612")


def test_a_slice_is_checked_by_the_heading_of_its_section_and_the_paragraph_it_opens_on():
    entry = src("D.C. Code § 38-2602(b)(21)", "Responsibilities (paragraph (21): the CTE grant program and fund)", "38-2602",
                identity_text="§ 38-2602. Responsibilities.")
    check(entry, "38-2602", P21)
    with pytest.raises(ValueError, match="is not D.C. Code § 38-2608"):
        check({**entry, "citation": "D.C. Code § 38-2608(f)"}, "38-2602", P21)


def test_a_section_citation_with_a_decimal_number_is_matched_whole_not_by_its_prefix():
    entry = src("D.C. Code § 38-2612", "CTE and dual enrollment reporting", "38-2612.01")
    with pytest.raises(ValueError, match="is not D.C. Code § 38-2612"):
        check(entry, "38-2612.01")           # § 38-2612.01 is not § 38-2612


# ---- the curator note ---------------------------------------------------------------------------------

def note(entry, section, slice_=None):
    e = {**entry, "slice": slice_} if slice_ else entry
    return ingest.conversion_notes(e, "xml", cut(section, slice_))


def test_a_whole_section_note_names_the_repository_the_commit_the_file_and_the_official_page_as_text():
    n = note(src("D.C. Code § 38-2612", "CTE Grant Program Fund", "38-2612"), "38-2612")
    assert "github.com/DCCouncil/law-xml-codified" in n and COMMIT in n and "publication/2026-05-23.2026-12-15" in n
    assert "us/dc/council/code/titles/38/sections/38-2612.xml" in n
    assert "https://code.dccouncil.gov/us/dc/council/code/sections/38-2612" in n and "not requested" in n
    assert "credit line" in n and "Section References" in n and "Emergency Legislation, Temporary Legislation" in n


def test_the_note_quotes_the_notice_the_sites_own_pages_printed_and_says_the_repository_holds_no_licence_file():
    n = note(src("D.C. Code § 38-2612", "CTE Grant Program Fund", "38-2612"), "38-2612")
    assert ("The codes and laws on this website are in the public domain. Please do not scrape. Instead, bulk download the "
            "HTML or XML.") in n
    assert "2026-12-04" in n and "no licence file" in n


def test_a_slice_note_says_it_is_part_of_a_section_and_that_the_credit_line_belongs_to_the_whole():
    n = note(src("D.C. Code § 38-2608(f)", "x", "38-2608"), "38-2608", SUB_F)
    assert "first printed paragraph beginning '(f) OSSE shall provide" in n and "before the first beginning '(g) OSSE" in n
    assert "credit line" in n and "left out" in n
    assert "that follows the text" not in n


def test_a_note_for_a_file_not_pinned_to_a_full_commit_is_refused():
    bad = src("D.C. Code § 38-2612", "CTE Grant Program Fund", "38-2612",
              url="https://raw.githubusercontent.com/DCCouncil/law-xml-codified/main/us/dc/council/code/titles/38/sections/38-2612.xml")
    with pytest.raises(ValueError, match="commit"):
        note(bad, "38-2612")


def test_a_source_this_state_has_no_notes_for_gives_none():
    assert states.hook("district-of-columbia", "notes")({"doc_type": "rule", "jurisdiction": "district-of-columbia"}, "xml", "") is None
