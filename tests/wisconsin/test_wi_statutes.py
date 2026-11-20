"""Seam: src.states (to_text, check_identity, source_version, effective_date) for Wisconsin's statute chapter PDFs
(docs.legis.wisconsin.gov/statutes/statutes/<chapter>.pdf), fetched 2026-11-19. The PDFs print two columns, so they are
read with pdftotext -raw (reading order, line-end hyphens kept). Fixtures in tests/fixtures/wisconsin/ are whole pages
of the fetched files, cut out with pdfseparate and pdfunite, page content unchanged:
  stat-38-excerpt.pdf  = pages 1 (contents list, 38.001, 38.01) and 21 (38.31 to 38.34) of 38.pdf
  stat-115-excerpt.pdf = page 6 of 115.pdf (115.28 (29) to (36))"""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "wisconsin"
CH38 = (FIX / "stat-38-excerpt.pdf").read_bytes()
CH115 = (FIX / "stat-115-excerpt.pdf").read_bytes()
TCS9 = (FIX / "rule-tcs-9.pdf").read_bytes()


def statute(raw, start, end):
    return states.to_text(raw, "pdf", "statute", jurisdiction="wisconsin",
                          slice_={"section_start": start, "section_end_before": end},
                          host="docs.legis.wisconsin.gov")


def entry(**kw):
    src = {"id": "wi-stat-38-32", "jurisdiction": "wisconsin", "doc_type": "statute", "citation": "Wis. Stat. 38.32",
           "title": "38.32 Technical college instructor occupational competency program.",
           "format": "pdf", "slice": {"section_start": "38.32", "section_end_before": "38.33"}}
    src.update(kw)
    return src


def test_a_section_slice_runs_from_its_body_heading_to_the_line_before_the_next_heading():
    lines = statute(CH38, "38.32", "38.33").splitlines()
    assert lines[0] == "38.32 Technical college instructor occupational com-"
    assert lines[1] == "petency program. (1) The board shall establish a technical"
    assert lines[-2:] == ["History: 1983 a. 370; 1989 a. 56; 1991 a. 39; 1993 a. 399; 2013 a. 20; 2015 a.", "329."]


def test_the_contents_list_entry_is_not_taken_for_the_section():
    text = statute(CH38, "38.33", "38.34")
    assert text.startswith("38.33 Professional development grants. (1) From the\n")
    assert "Mission and purpose" not in text


def test_the_section_number_is_matched_whole_so_38_01_does_not_start_at_38_001():
    text = statute(CH38, "38.001", "38.01")
    assert text.splitlines()[0].startswith("38.001 Mission and purpose. (1) The legislature finds it")
    assert text.rstrip().endswith("Green Bay Education Ass’n v. DPI, 154 Wis. 2d 655, 453 N.W.2d 915\n(Ct. App. 1990).")


def test_line_end_hyphens_are_kept_as_the_pdf_prints_them():
    text = statute(CH38, "38.001", "38.01")
    assert "which fos-\nters economic development" in text
    assert "fulltime" not in text


def test_a_subsection_slice_runs_from_its_printed_first_line_to_the_line_before_its_end_line():
    text = statute(CH115, "(30) CAREER AND TECHNICAL STUDENT ORGANIZATIONS.", "(31) ACCOMMODATION OF RELIGIOUS BELIEFS.")
    lines = text.splitlines()
    assert lines[0] == "(30) CAREER AND TECHNICAL STUDENT ORGANIZATIONS. (a)"
    assert lines[-2:] == ["and career and technical student organizations team consisting of",
                          "those educational consultants specified in par. (b)."]
    assert not any(l.startswith("(31)") for l in lines)


def test_a_start_that_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="38.99"):
        statute(CH38, "38.99", "38.33")


def test_an_end_that_does_not_follow_the_start_is_refused():
    with pytest.raises(ValueError, match="38.001"):
        statute(CH38, "38.33", "38.001")


def test_the_end_of_file_marker_runs_to_the_last_line():
    text = statute(CH38, "38.34", "[end of file]")
    assert text.startswith("38.34 Funding to expand the oral health care work-\n")
    assert "38.40" not in text.splitlines()[0]


def test_identity_accepts_the_cited_section_and_refuses_another():
    src = entry()
    text = statute(CH38, "38.32", "38.33")
    states.check_identity(src, text, "pdf")
    with pytest.raises(ValueError, match="not the cited instrument|is not"):
        states.check_identity(entry(citation="Wis. Stat. 38.33", slice={"section_start": "38.33", "section_end_before": "38.34"}),
                              text, "pdf")


def test_identity_for_a_citation_naming_two_sections_needs_the_last_heading_to_be_the_second():
    text = statute(CH38, "38.001", "38.01")
    src = entry(id="wi-stat-38-001", citation="Wis. Stat. 38.001", title="x",
                slice={"section_start": "38.001", "section_end_before": "38.01"})
    states.check_identity(src, text, "pdf")
    with pytest.raises(ValueError, match="38.001"):
        states.check_identity({**src, "citation": "Wis. Stat. 38.001 and 38.01"}, text, "pdf")


def test_identity_for_a_subsection_slice_needs_its_first_line_and_a_phrase_from_its_body():
    start = "(30) CAREER AND TECHNICAL STUDENT ORGANIZATIONS."
    text = statute(CH115, start, "(31) ACCOMMODATION OF RELIGIOUS BELIEFS.")
    src = entry(id="wi-stat-115-28-30", citation="Wis. Stat. 115.28 (30)", title="115.28 General duties. (30) CAREER AND TECHNICAL STUDENT ORGANIZATIONS.",
                identity_text="Give priority to assisting school boards to operate career and technical student organizations",
                slice={"section_start": start, "section_end_before": "(31) ACCOMMODATION OF RELIGIOUS BELIEFS."})
    states.check_identity(src, text, "pdf")
    with pytest.raises(ValueError, match="opens on"):
        states.check_identity({**src, "slice": {**src["slice"], "section_start": "(31) ACCOMMODATION OF RELIGIOUS BELIEFS."}}, text, "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**src, "identity_text": "Provide access to an education for employment program"}, text, "pdf")


def test_a_subsection_slice_with_no_identity_phrase_must_print_its_title():
    start = "(30) CAREER AND TECHNICAL STUDENT ORGANIZATIONS."
    text = statute(CH115, start, "(31) ACCOMMODATION OF RELIGIOUS BELIEFS.")
    src = entry(id="wi-stat-115-28-30", citation="Wis. Stat. 115.28 (30)", title="115.28 General duties. (30) CAREER AND TECHNICAL STUDENT ORGANIZATIONS.",
                slice={"section_start": start, "section_end_before": "(31) ACCOMMODATION OF RELIGIOUS BELIEFS."})
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(src, text, "pdf")


def test_the_heading_of_a_section_of_the_technical_college_code_is_read_like_a_pi_heading():
    from src.states import wisconsin
    text = wisconsin.to_text(TCS9, "pdf", "rule", {"section_start": "TCS 9.01", "section_end_before": "TCS 9.02"}, "docs.legis.wisconsin.gov")
    assert text.startswith("TCS 9.01 Purpose.")
    src = {"id": "wi-tcs-9-01", "jurisdiction": "wisconsin", "doc_type": "rule", "citation": "Wis. Admin. Code s. TCS 9.01",
           "title": "TCS 9.01 Purpose.", "slice": {"section_start": "TCS 9.01", "section_end_before": "TCS 9.02"}}
    states.check_identity(src, text, "pdf")


def test_a_statute_slice_has_no_effective_date_and_no_version():
    text = statute(CH38, "38.32", "38.33")
    assert states.effective_date(text, "statute", "wisconsin") is None
    assert states.source_version(text, "statute", "wisconsin", "pdf") == ""
