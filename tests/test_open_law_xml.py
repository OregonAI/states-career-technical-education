"""Seam: src.open_law_xml.read_section, the one reader of the Open Law library XML that Maryland's Division of State
Documents (maryland-dsd/law-xml-codified) and the Council of the District of Columbia (DCCouncil/law-xml-codified) publish
as their bulk downloads. A section or regulation number goes in, the section's legal text comes out in document order,
and an element the reader does not know is an error, never a silent drop.

The fixtures are real files, the unchanged bytes the corpus Fetcher returned from raw.githubusercontent.com at the pinned
commits (Maryland 24036759808448b5626880d37ff6ab49d16b06e8, the District 16f4863fb21ba899769dd630c2f2c3747a599c16).
Expected lines are written out from the files by hand, not derived by the code under test; the completeness test counts
words with a regular expression over the raw bytes, a different path from the parser's."""
import re
from collections import Counter
from pathlib import Path

import pytest

from src import open_law_xml as olx

FIX = Path(__file__).resolve().parent / "fixtures"
MD, DC = FIX / "maryland", FIX / "district-of-columbia"


def md(name):
    return (MD / name).read_bytes()


def dc(section):
    return (DC / f"dc-code-{section}.xml").read_bytes()


# ---- a whole D.C. section (the file's root is the section) -------------------------------------------------

def test_a_section_is_its_number_its_heading_and_one_line_per_paragraph_with_the_numbering_first():
    s = olx.read_section(dc("38-2612"), "38-2612")
    assert (s.number, s.heading, s.container) == ("38-2612", "CTE Grant Program Fund.", "")
    assert s.lines == [
        "(a)(1) There is established the CTE Grant Program Fund, which shall be administered by OSSE in accordance with "
        "subsections (c) and (d) of this section.",
        "(b) The Fund shall consist of the revenue from the following sources:",
        "(1) Annual appropriations, if any; and",
        "(2) Grants, gifts, or subsidies from public or private sources.",
        "(c) Except as provided in subsection (d) of this section, the Fund shall be used solely for the purposes set forth "
        "in § 38-2611(a).",
        "(d) The OSSE shall not use more than 5% of the funds in the Fund to pay the administrative expenses associated "
        "with managing the CTE grant program.",
        "(e)(1) The money deposited into the Fund, and interest earned, shall not revert to the unrestricted fund balance "
        "of the General Fund at the end of a fiscal year, or at any other time.",
        "(2) Subject to authorization by Congress, any funds appropriated in the Fund shall be continually available "
        "without regard to fiscal year limitation.",
    ]


def test_the_history_the_page_shows_is_kept_and_the_history_the_file_hides_is_not():
    s = olx.read_section(dc("38-2612"), "38-2612")
    assert [(a.kind, a.text) for a in s.annotations] == [
        ("History", "Oct. 21, 2000, D.C. Law 13-176, § 7f"),
        ("History", "as added Feb. 22, 2014, D.C. Law 20-87, § 2(c), 61 DCR 309"),
    ]                               # the third History annotation carries display="false"


def test_the_editors_annotations_are_not_the_section_and_do_not_reach_its_lines():
    s = olx.read_section(dc("38-2612"), "38-2612")
    assert not any("Educator Evaluation" in l or "Section References" in l for l in s.lines)
    assert not any("Educator Evaluation" in a.text for a in s.annotations)


def test_an_amendment_the_file_records_only_as_attributes_is_written_from_them_and_its_register_cite_is_not_guessed():
    s = olx.read_section(dc("38-2612.02"), "38-2612.02")
    assert [a.text for a in s.annotations] == [
        "Oct. 21, 2000, D.C. Law 13-176, § 7f-2",
        "as added 2026-10-02, D.C. Law 26-189, §4012",
    ]


def test_text_set_directly_under_the_section_with_no_paragraph_is_a_line_of_it():
    s = olx.read_section(dc("38-1011.05"), "38-1011.05")
    assert s.heading == "Rules."
    assert len(s.lines) == 1 and s.lines[0].startswith("The Mayor, pursuant to subchapter I of Chapter 5 of Title 2 [§ 2-501 et seq.], may issue rules")


def test_a_paragraph_of_a_long_section_is_one_line_and_its_subparagraphs_follow_it():
    lines = olx.read_section(dc("38-2602"), "38-2602").lines
    i = next(i for i, l in enumerate(lines) if l.startswith("(21) Implement and administer the CTE grant program"))
    assert lines[i] == ("(21) Implement and administer the CTE grant program established by § 38-2611 and administer the "
                        "CTE Grant Program Fund established by § 38-2612;")
    assert lines[i + 1].startswith("(22) Administer the Healthy Schools Fund")


def test_the_number_asked_for_must_be_the_files_own():
    with pytest.raises(ValueError, match="38-2611"):
        olx.read_section(dc("38-2612"), "38-2611")


# ---- a Maryland chapter file (container, then one section per regulation) --------------------------------------

def test_a_regulation_is_found_by_its_number_in_the_chapter_file_with_its_chapter_heading():
    s = olx.read_section(md("comar-13a-04-02.xml"), ".01")
    assert (s.container, s.prefix, s.number, s.heading) == (
        "Chapter 02 Secondary School Career and Technical Education", "Regulation", ".01", "Scope.")
    assert len(s.lines) == 3
    assert s.lines[0].startswith("A. Each local school system shall assure that students have equal access to career and "
                                 "technical education programs without regard to sex, race, color, national origin")
    assert s.lines[2] == ("C. Each local school system that develops career and technical education programs shall do so "
                          "in accordance with the career and technical education development standards in Regulation "
                          ".03A of this chapter.")
    assert s.annotations == []              # the chapter's own Authority and history notes belong to the chapter


def test_nested_paragraphs_keep_their_own_numbering_one_line_each():
    lines = olx.read_section(md("comar-13a-04-10.xml"), ".01").lines
    assert lines[0] == "A. Each local school system shall:"
    assert lines[1].startswith("(1) Provide in the public schools equal access to and equitable support")
    assert lines[2] == ("(2) Ensure that before grade 9 each student shall develop an individual academic and career plan "
                        "and update it annually.")
    assert lines[3].startswith("B. Career Development Program.")


def test_the_sections_that_follow_in_the_file_are_named_so_a_slice_can_be_checked():
    assert olx.following_number(md("comar-13a-04-02.xml"), ".01") == ".02"
    assert olx.following_number(md("comar-13a-04-02.xml"), ".06") is None
    assert olx.following_number(md("comar-eo-2023.xml"), ".22") == ".21"      # the year file runs from .22 down to .01


def test_a_regulation_the_chapter_does_not_hold_is_refused():
    with pytest.raises(ValueError, match=r"\.07"):
        olx.read_section(md("comar-13a-04-02.xml"), ".07")


def test_an_order_in_a_year_file_is_its_own_section_with_the_line_under_its_heading_and_its_administrative_history():
    s = olx.read_section(md("comar-eo-2023.xml"), ".22")
    assert (s.container, s.prefix, s.number, s.heading) == ("Executive Orders 2023", "Executive Order", ".22",
                                                            "Governor's Workforce Development Board")
    assert s.lines[0] == "(Rescinds Executive Order 01.01.2015.19)"
    assert s.lines[1] == "A. Establishment. There is a Governor's Workforce Development Board (the “Board”)."
    assert s.lines[2] == "B. Duties and Responsibilities."
    assert s.lines[3].startswith("(1) The Board shall serve as the Governor’s chief strategic and policy-making body")
    assert s.lines[-1].startswith("F. This Executive Order shall be implemented in a manner that is consistent")
    assert [(a.kind, a.subtype, a.text) for a in s.annotations] == [
        ("History", "Administrative History", "Effective Date: December 21, 2023.")]
    assert not any("Overdose" in l or "Preparedness" in l for l in s.lines)       # the neighbouring orders are not it


# ---- nothing is dropped silently ---------------------------------------------------------------------------------

def swap(raw, old, new):
    assert old in raw
    return raw.replace(old, new, 1)


def test_an_element_the_reader_does_not_know_inside_the_section_is_an_error_not_a_dropped_paragraph():
    raw = swap(dc("38-2612"), b"<para>\n    <num>(d)</num>", b"<table><row/></table><para>\n    <num>(d)</num>")
    with pytest.raises(ValueError, match="table"):
        olx.read_section(raw, "38-2612")


def test_an_element_the_reader_does_not_know_inside_a_text_is_an_error_too():
    raw = swap(dc("38-2612"), b"Annual appropriations, if any;", b"Annual <sup>appropriations</sup>, if any;")
    with pytest.raises(ValueError, match="sup"):
        olx.read_section(raw, "38-2612")


def test_an_unknown_element_in_another_section_of_the_same_file_does_not_matter():
    raw = swap(md("comar-13a-04-02.xml"), b'<section>\n    <prefix>Regulation</prefix>\n    <num>.02</num>',
               b'<section>\n    <prefix>Regulation</prefix>\n    <num>.02</num><table/>')
    assert olx.read_section(raw, ".01").number == ".01"
    with pytest.raises(ValueError, match="table"):
        olx.read_section(raw, ".02")


def test_an_annotation_type_the_reader_has_no_ruling_for_is_an_error():
    raw = swap(dc("38-2612"), b'type="Section References"', b'type="Brand New Kind"')
    with pytest.raises(ValueError, match="Brand New Kind"):
        olx.read_section(raw, "38-2612")


def test_bytes_that_are_not_the_xml_of_a_section_are_refused():
    for bad in (b"<html><body>Request Rejected</body></html>", b"", b"\xff\xfe not xml",
                b"<?xml version='1.0' encoding='utf-8'?><section", md("comar-13a-04-02.xml")[:2000]):
        with pytest.raises(ValueError):
            olx.read_section(bad, ".01")


def test_bytes_the_xml_declares_utf_8_but_are_not_are_refused_never_replaced():
    raw = swap(dc("38-2612"), b"Annual appropriations", b"Annual \xe9appropriations")
    with pytest.raises(ValueError):
        olx.read_section(raw, "38-2612")


FILES = [("dc", p) for p in sorted(DC.glob("dc-code-*.xml"))] + [("md", p) for p in sorted(MD.glob("comar-*.xml"))]


def words(markup):
    markup = re.sub(r"</?(?:cite|u|strong)\b[^>]*>", "", markup)         # inline markup runs into its neighbours
    return Counter(re.sub(r"<[^>]*>", " ", markup).replace(")(", ") (").split())   # `(e)(1)` is two numbers joined


@pytest.mark.parametrize("kind, path", [f for f in FILES if f[0] == "dc"], ids=lambda x: getattr(x, "name", x))
def test_every_word_between_the_heading_and_the_annotations_of_a_dc_section_is_in_its_lines(kind, path):
    raw = path.read_text(encoding="utf-8")
    number = re.search(r"<num>([^<]+)</num>", raw).group(1)
    body = raw[raw.index("</heading>") + len("</heading>"):raw.index("<annotations>")]
    got = words(" ".join(olx.read_section(raw.encode(), number).lines))
    want = words(body)
    # the only words of the file's markup that the reader does not print are the paragraph numbers' own (they are printed too)
    assert want - got == Counter(), f"{path.name}: words in the file and not in the lines: {want - got}"
    assert got - want == Counter(), f"{path.name}: words in the lines and not in the file: {got - want}"


@pytest.mark.parametrize("name, number", [("comar-13a-04-02.xml", n) for n in (".01", ".02", ".03", ".04", ".05", ".06")]
                         + [("comar-13a-04-10.xml", ".01")] + [("comar-13a-12-03.xml", n) for n in (".01", ".02", ".03", ".04", ".05")]
                         + [("comar-eo-2023.xml", ".22")])
def test_every_word_of_a_regulations_paragraphs_is_in_its_lines(name, number):
    raw = md(name).decode("utf-8")
    start = re.search(rf"<section[^>]*>\s*<prefix>[^<]*</prefix>\s*<num>{re.escape(number)}</num>", raw)
    end = raw.index("</section>", start.start())
    chunk = raw[start.start():end]
    chunk = chunk[chunk.index("</heading>") + len("</heading>"):]
    if "<annotations" in chunk:
        chunk = chunk[:chunk.index("<annotations")]
    got = words(" ".join(olx.read_section(raw.encode(), number).lines))
    want = words(chunk)
    assert want - got == Counter(), f"{name} {number}: words in the file and not in the lines: {want - got}"
    assert got - want == Counter(), f"{name} {number}: words in the lines and not in the file: {got - want}"


def test_a_file_whose_root_is_one_section_names_its_own_number_and_a_container_has_none():
    assert olx.sole_number(dc("38-2612.01")) == "38-2612.01"
    with pytest.raises(ValueError, match="container"):
        olx.sole_number(md("comar-13a-04-02.xml"))


# ---- what the reader must refuse rather than drop (review of cte-bulk) ---------------------------------------

def test_an_unknown_element_inside_a_nested_paragraph_is_an_error():
    raw = swap(dc("38-2612"), b"<num>(2)</num>", b"<num>(2)</num><table/>")
    with pytest.raises(ValueError, match="table"):
        olx.read_section(raw, "38-2612")


@pytest.mark.parametrize("old,new", [
    (b"<heading>CTE Grant Program Fund.</heading>", b"<heading>CTE Grant Program Fund.</heading>stray words"),
    (b"<para>", b"<para>stray words"),
    (b"<annotations>", b"<annotations>stray words"),
])
def test_words_set_loose_in_a_section_a_paragraph_or_the_annotations_are_an_error_not_a_drop(old, new):
    raw = swap(dc("38-2612"), old, new)
    with pytest.raises(ValueError, match="loose text"):
        olx.read_section(raw, "38-2612")


def test_loose_words_after_a_child_of_a_paragraph_are_an_error():
    raw = swap(dc("38-2612"), b"<num>(d)</num>", b"<num>(d)</num>stray words")
    with pytest.raises(ValueError, match="loose text"):
        olx.read_section(raw, "38-2612")


def test_aftertext_in_a_paragraph_is_a_line_of_its_own():
    raw = swap(dc("38-2612"), b"<para>\n    <num>(d)</num>",
               b"<para>\n    <num>(z)</num><text>Zed.</text><aftertext>After words.</aftertext></para><para>\n    <num>(d)</num>")
    lines = olx.read_section(raw, "38-2612").lines
    assert lines[lines.index("(z) Zed.") + 1] == "After words."


def test_a_history_annotation_the_file_leaves_incomplete_is_a_value_error():
    raw = swap(dc("38-2612.02"), b'doc="D.C. Law 26-189"', b'')
    with pytest.raises(ValueError, match="History"):
        olx.read_section(raw, "38-2612.02")
