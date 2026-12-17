"""Seam: src.states.to_text, check_identity, effective_date and ingest.conversion_notes for Maryland's regulations and
executive orders, read from the Division of State Documents' bulk XML (github.com/maryland-dsd/law-xml-codified, the
files at commit 24036759808448b5626880d37ff6ab49d16b06e8). The fixtures are the unchanged bytes the corpus Fetcher got
from raw.githubusercontent.com on 2026-12-16, with the repository's license.md at the same commit. Expected lines are
written out from the files, not derived by the code under test."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "maryland"
COMMIT = "24036759808448b5626880d37ff6ab49d16b06e8"
BASE = f"https://raw.githubusercontent.com/maryland-dsd/law-xml-codified/{COMMIT}/us/md/exec/comar"
HOST = "raw.githubusercontent.com"


def fx(name):
    return (FIX / name).read_bytes()


def src(cite, title, num, nxt, file="13A/04/02", doc_type="rule", **more):
    return {"id": "md-x", "jurisdiction": "maryland", "doc_type": doc_type, "citation": cite, "title": title,
            "format": "xml", "url": f"{BASE}/{file}.xml", "slice": {"section_start": num, "section_end_before": nxt}, **more}


REG01 = src("COMAR 13A.04.02.01", "Secondary School Career and Technical Education: .01 Scope.", ".01", ".02",
            identity_text=".01 Scope.")
EO22 = src("COMAR 01.01.2023.22", "Governor's Workforce Development Board", ".22", ".21", file="01/01/2023",
           doc_type="executive_order", identity_text="Executive Order .22")


def read(entry, name):
    return states.to_text(fx(name), "xml", entry["doc_type"], jurisdiction="maryland", slice_=entry["slice"], host=HOST)


def test_a_regulation_is_its_chapter_heading_its_own_heading_and_its_paragraphs_one_per_line():
    lines = read(REG01, "comar-13a-04-02.xml").splitlines()
    assert lines[:3] == ["Chapter 02 Secondary School Career and Technical Education", ".01 Scope.",
                         lines[2]] and lines[2].startswith("A. Each local school system shall assure that students")
    assert len(lines) == 5 and lines[3].startswith("B. Each local school system shall make career awareness")
    assert lines[4].startswith("C. Each local school system that develops career and technical education programs")


def test_the_chapters_other_regulations_are_not_in_a_regulations_document():
    text = read(REG01, "comar-13a-04-02.xml")
    assert ".02 Definitions." not in text and "Articulation agreement" not in text


def test_the_last_regulation_of_a_chapter_is_cut_with_the_end_of_the_file_as_its_end():
    entry = src("COMAR 13A.04.02.06", "x: .06 Federal Funds.", ".06", "<end of file>", identity_text=".06 Federal Funds.")
    lines = read(entry, "comar-13a-04-02.xml").splitlines()
    assert lines[1] == ".06 Federal Funds." and lines[-1].startswith("C. Equity.")


def test_an_order_is_its_year_its_number_its_title_its_own_line_its_paragraphs_and_its_administrative_history():
    lines = read(EO22, "comar-eo-2023.xml").splitlines()
    assert lines[:4] == ["Executive Orders 2023", "Executive Order .22", "Governor's Workforce Development Board",
                         "(Rescinds Executive Order 01.01.2015.19)"]
    assert lines[4] == "A. Establishment. There is a Governor's Workforce Development Board (the “Board”)."
    assert lines[-2:] == ["Administrative History", "Effective Date: December 21, 2023."]


def test_a_slice_whose_end_is_not_the_next_section_of_the_file_is_refused():
    with pytest.raises(ValueError, match="section_end_before"):
        read({**REG01, "slice": {"section_start": ".01", "section_end_before": ".03"}}, "comar-13a-04-02.xml")
    with pytest.raises(ValueError, match="section_end_before"):
        read({**REG01, "slice": {"section_start": ".06", "section_end_before": ".07"}}, "comar-13a-04-02.xml")


def test_a_regulation_entry_with_no_slice_is_refused_because_a_chapter_file_holds_many():
    with pytest.raises(ValueError, match="slice"):
        states.to_text(fx("comar-13a-04-02.xml"), "xml", "rule", jurisdiction="maryland", slice_=None, host=HOST)


def test_a_page_that_is_not_the_xml_of_a_chapter_is_refused():
    with pytest.raises(ValueError):
        states.to_text(b"<html><body>Request Rejected</body></html>", "xml", "rule", jurisdiction="maryland",
                       slice_=REG01["slice"], host=HOST)


def test_the_file_is_the_cited_regulation_or_order():
    states.check_identity(REG01, read(REG01, "comar-13a-04-02.xml"), "xml")
    states.check_identity(EO22, read(EO22, "comar-eo-2023.xml"), "xml")


@pytest.mark.parametrize("change", [{"citation": "COMAR 13A.04.02.02"},      # another regulation of the chapter
                                    {"citation": "COMAR 13A.04.03.01"},      # another chapter
                                    {"citation": "COMAR 13A.05.02.01"},      # another subtitle
                                    {"citation": "COMAR 13B.04.02.01"},      # another title
                                    {"citation": "13A.04.02.01"},            # not a COMAR citation
                                    {"url": f"{BASE}/13A/04/10.xml"}])       # a file of another chapter
def test_another_regulation_is_refused(change):
    with pytest.raises(ValueError, match="is not the cited"):
        states.check_identity({**REG01, **change}, read(REG01, "comar-13a-04-02.xml"), "xml")


def test_another_order_is_refused_even_when_its_identity_text_is_printed():
    with pytest.raises(ValueError, match="is not the cited executive order"):
        states.check_identity({**EO22, "citation": "COMAR 01.01.2023.21"}, read(EO22, "comar-eo-2023.xml"), "xml")


def test_an_order_prints_its_effective_date_in_its_administrative_history_and_a_regulation_prints_none():
    assert states.effective_date(read(EO22, "comar-eo-2023.xml"), "executive_order", "maryland") == "2023-12-21"
    assert states.effective_date(read(REG01, "comar-13a-04-02.xml"), "rule", "maryland") is None


# ---- the curator note: the source, its licence in the repository's own words, the official page as text ---------

LICENCE = ("The content in this commit is licensed under the CC-BY-SA 4.0 license with copyright held by the State of "
           "Maryland. The content in this commit will be dedicated to the public domain under the CC0 1.0 license 180 days "
           "after publication.")


def note(entry, name):
    return ingest.conversion_notes(entry, "xml", read(entry, name))


def test_the_licence_words_in_the_note_are_the_words_of_license_md_at_the_commit():
    plain = " ".join(__import__("re").sub(r"<[^>]*>", "", fx("law-xml-codified-license.md").decode()).split())
    assert plain == LICENCE
    assert LICENCE in note(REG01, "comar-13a-04-02.xml")


def test_a_regulation_note_names_the_repository_the_commit_the_publication_date_and_the_official_page_as_text():
    n = note(REG01, "comar-13a-04-02.xml")
    assert f"github.com/maryland-dsd/law-xml-codified" in n and COMMIT in n and "2026-06-19" in n
    assert "2026-12-16" in n and "180 days" in n
    assert "https://regs.maryland.gov/us/md/exec/comar/13A.04.02.01" in n and "not requested" in n
    assert "publication/2026-12-10" in n and "byte-identical" in n
    assert "cross references" in n                       # said to be computed by the site, not in the file
    assert "title and subtitle names" in n and "not in the chapter file" in n


def test_an_order_note_says_the_file_has_changed_since_and_what_the_file_alone_shows_of_rescission():
    n = note(EO22, "comar-eo-2023.xml")
    assert "https://regs.maryland.gov/us/md/exec/comar/01.01.2023.22" in n
    assert "has changed since" in n and "byte-identical" not in n
    assert "no note that this order" in n and "rescinded or amended" in n


def test_the_note_is_refused_for_a_file_that_is_not_pinned_to_a_full_commit():
    bad = {**REG01, "url": "https://raw.githubusercontent.com/maryland-dsd/law-xml-codified/main/us/md/exec/comar/13A/04/02.xml"}
    with pytest.raises(ValueError, match="commit"):
        ingest.conversion_notes(bad, "xml", read(REG01, "comar-13a-04-02.xml"))
