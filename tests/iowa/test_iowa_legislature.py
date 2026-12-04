"""Seam: src.states (to_text, check_identity, effective_date) for the Legislature's PDFs of the Iowa Code (2026 edition) and the
Iowa Administrative Code, fetched through the corpus Fetcher from the addresses printed on the Department of Education's pages and
inside those PDFs.

Fixtures in tests/fixtures/iowa/ are the real files: iac-281-46-6.pdf, iac-281-46-10.pdf (the dated copy 07-09-2025 that the RPP
technical-assistance document links), iac-281-21-62.pdf, code-256-11b.pdf and code-260c-14.pdf whole; code-256-pages.pdf is pages
68 to 74, 89 and 90 of the 139-page chapter 256 PDF and code-256-11-pages.pdf is pages 3 and 4 of the 13-page section 256.11 PDF,
each rewritten by Ghostscript (`pdftotext -layout` of those pages is identical, character for character, to the originals)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "iowa"
CH256 = (FIX / "code-256-pages.pdf").read_bytes()
S25611 = (FIX / "code-256-11-pages.pdf").read_bytes()
S25611B = (FIX / "code-256-11b.pdf").read_bytes()
R46_6 = (FIX / "iac-281-46-6.pdf").read_bytes()
R46_10 = (FIX / "iac-281-46-10.pdf").read_bytes()
C46 = (FIX / "iac-281-46-chapter.pdf").read_bytes()
S260C48 = (FIX / "code-260c-48.pdf").read_bytes()

PART_2 = {"section_start": "256.125 Definitions.\n", "section_end_before": "256.138 through 256.144 Reserved."}
SEC_161 = {"section_start": "256.161 Work-based learning program supervisor certificates.\n",
           "section_end_before": "256.162 National certification.\n"}


def to_text(raw, doc_type, slice_=None):
    return states.to_text(raw, "pdf", doc_type, jurisdiction="iowa", slice_=slice_, host="www.legis.iowa.gov")


def src(doc_type, citation, title, slice_=None, **kw):
    return {"id": "ia-x", "jurisdiction": "iowa", "doc_type": doc_type, "citation": citation, "title": title,
            "format": "pdf", "url": "https://www.legis.iowa.gov/docs/x.pdf", "slice": slice_, **kw}


def test_a_statute_range_opens_on_its_first_section_and_closes_on_its_last():
    text = to_text(CH256, "statute", PART_2)
    assert text.startswith("256.125 Definitions.\n")
    assert "256.137 Career academy." in text
    assert "256.138 through" not in text and "PART 3" not in text
    assert text.endswith("Referred to in \u00a7256.125, 257.51\n")
    states.check_identity(src("statute", "Iowa Code 256.125 - 256.137", "Community Colleges and Post-Secondary Readiness Bureau",
                              PART_2, identity_text="256.127 State board for career and technical education."), text)


def test_a_statute_range_whose_last_heading_is_not_the_cited_one_is_refused():
    text = to_text(CH256, "statute", PART_2)
    with pytest.raises(ValueError, match="256.137"):
        states.check_identity(src("statute", "Iowa Code 256.125 - 256.136", "Part 2", PART_2), text)


def test_a_whole_section_is_the_page_with_that_one_heading():
    text = to_text(S25611B, "statute")
    states.check_identity(src("statute", "Iowa Code 256.11B", "Career and technical education instruction — nonpublic schools"), text)
    with pytest.raises(ValueError, match="256.11"):                       # 256.11B is not 256.11
        states.check_identity(src("statute", "Iowa Code 256.11", "Educational standards"), text)


def test_a_rule_is_the_file_that_opens_on_that_rule():
    text = to_text(R46_6, "rule")
    states.check_identity(src("rule", "281 IAC 46.6", "Career and technical education program approval and review"), text)
    with pytest.raises(ValueError, match="46.10"):
        states.check_identity(src("rule", "281 IAC 46.10", "Regional career and technical education planning partnerships"), text)


PARA_H = {"section_start": "h. (1) A minimum of three sequential units in at least four of the following six career and\n",
          "section_end_before": "i. Two units in the fine arts"}


def test_a_paragraph_cut_from_inside_a_section_comes_from_that_sections_own_file():
    text = to_text(S25611, "statute", PARA_H)
    assert text.startswith("h. (1) A minimum of three sequential units")
    assert "(f) Business, finance, marketing, and management." in text
    assert "(4) This paragraph “h” does not apply to the teaching of career and technical education" in text
    assert "i. Two units in the fine arts" not in text
    entry = src("statute", "Iowa Code 256.11(5)(h)", "Educational standards: career and technical education service areas",
                PARA_H, url="https://www.legis.iowa.gov/docs/code/256.11.pdf",
                identity_text="h. (1) A minimum of three sequential units in at least four of the following six career and")
    states.check_identity(entry, text)
    with pytest.raises(ValueError, match="not Iowa Code 256.11"):
        states.check_identity({**entry, "url": "https://www.legis.iowa.gov/docs/code/256.7.pdf"}, text)


def test_a_section_cut_ends_where_the_next_section_begins_and_keeps_its_own_history_line():
    text = to_text(CH256, "statute", SEC_161)
    assert text.startswith("256.161 Work-based learning program supervisor certificates.\n")
    assert text.rstrip().endswith("Referred to in §256.145")
    assert "256.162" not in text


def test_the_last_amendment_a_rule_prints_is_its_effective_date():
    assert states.effective_date(to_text(R46_6, "rule"), "rule", "iowa") == "2025-05-21"
    # a history line that wraps onto a second line, and a copy dated 07-09-2025 whose last amendment is later than 46.6's
    assert states.effective_date(to_text(R46_10, "rule"), "rule", "iowa") == "2025-08-13"


def test_a_statute_has_no_effective_date_and_a_rule_without_a_history_line_has_none():
    assert states.effective_date(to_text(S25611B, "statute"), "statute", "iowa") is None
    assert states.effective_date("281—46.6(256) Title.\nBody.\n", "rule", "iowa") is None


def test_a_wrapped_reference_to_another_rule_at_the_start_of_a_line_is_not_a_heading():
    # 46.10's subrule on advisory councils wraps so that a line begins "281—46.8(258) and establishing regional ..."
    text = to_text(R46_10, "rule")
    assert "\n281—46.8(258) and establishing" in text
    states.check_identity(src("rule", "281 IAC 46.10", "Regional career and technical education planning partnerships"), text)


def test_a_rule_text_that_opens_on_its_heading_is_identified():
    states.check_identity(src("rule", "281 IAC 46.6", "Career and technical education program approval and review"), "281\u201446.6(256) Career and technical education program approval and review.\nBody.\n")


def test_a_whole_chapter_is_identified_by_its_rules_from_46_1_to_46_13_and_a_rule_file_is_not_the_chapter():
    text = to_text(C46, "rule")
    entry = src("rule", "281 IAC chapter 46", "Career and technical education")
    states.check_identity(entry, text)
    with pytest.raises(ValueError, match="chapter 46"):
        states.check_identity(entry, to_text(R46_6, "rule"))                 # one rule is not the chapter
    with pytest.raises(ValueError, match="chapter 49"):
        states.check_identity({**entry, "citation": "281 IAC chapter 49"}, text)    # another chapter's number


def test_a_chapter_does_not_count_a_wrapped_reference_to_a_rule_as_a_rule():
    text = to_text(C46, "rule")
    assert "\n281\u201446.5(256) in offering" in text                        # 46.4 wraps onto a line that begins like a heading
    states.check_identity(src("rule", "281 IAC chapter 46", "Career and technical education"), text)


def test_a_chapters_effective_date_is_the_latest_amendment_any_of_its_rules_prints():
    # 46.6 alone ends 5/21/25; the chapter's 46.10 was amended effective 8/13/25
    assert states.effective_date(to_text(C46, "rule"), "rule", "iowa") == "2025-08-13"
    two = ("281\u201446.1(256) A.\nBody.\n[ARC 1C, IAB 1/1/24, effective 2/2/24]\n\n"
           "281\u201446.2(256) B.\nBody.\n[ARC 2C, IAB 1/1/20, effective 3/3/20]\n")
    assert states.effective_date(two, "rule", "iowa") == "2024-02-02"      # the last rule's date is not the latest


PARA_48_1A = {"section_start": "a. (1) Instructors in the subject area of career and technical education",
              "section_end_before": "b. Instructors in the subject area of arts and sciences"}


def test_a_paragraph_of_260c_48_is_cut_from_that_sections_own_file():
    text = to_text(S260C48, "statute", PARA_48_1A)
    assert text.startswith("a. (1) Instructors in the subject area of career and technical education")
    assert "(2) For purposes of subparagraph (1)" in text and "arts and sciences" not in text
    entry = src("statute", "Iowa Code 260C.48(1)(a)", "Standards for accrediting community college programs", PARA_48_1A,
                url="https://www.legis.iowa.gov/docs/code/260C.48.pdf",
                identity_text="a. (1) Instructors in the subject area of career and technical education")
    states.check_identity(entry, text)


def test_the_notes_of_a_rule_say_its_date_is_the_latest_amendment_in_the_history_lines_printed():
    from src import ingest
    entry = src("rule", "281 IAC chapter 46", "Career and technical education")
    notes = ingest.conversion_notes(entry, "pdf", to_text(C46, "rule"))
    assert "the latest date an amendment in the history lines the text prints took effect" in notes
