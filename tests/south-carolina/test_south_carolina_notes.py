"""Seam: src.ingest.conversion_notes for South Carolina's sources: the curator note says how each source was read and,
for a slice, where it was cut."""
from pathlib import Path

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "south-carolina"


def note(src, fixture, fmt):
    raw = (FIX / fixture).read_bytes()
    base = {"id": "sc-x", "jurisdiction": "south-carolina", "citation": "x", "title": "x"}
    src = base | src
    text = states.to_text(raw, fmt, src["doc_type"], jurisdiction="south-carolina", slice_=src.get("slice"), host="h")
    return ingest.conversion_notes(src, fmt, text)


def test_a_code_page_note_says_which_block_was_read_and_what_was_left_out():
    n = note({"doc_type": "statute"}, "t59c059-chapter.html", "html")
    assert "content block" in n and "menus" in n and "scripts" in n and "One line per" in n


def test_a_sliced_code_page_note_says_where_it_was_cut():
    slice_ = {"section_start": "SECTION 59-5-61.", "section_end_before": "SECTION 59-5-63."}
    n = note({"doc_type": "statute", "slice": slice_}, "t59c005-excerpt.html", "html")
    assert "SECTION 59-5-61." in n and "SECTION 59-5-63." in n and "not part of this document" in n


def test_a_sliced_pdf_note_says_where_it_was_cut_and_that_the_rest_is_not_here():
    slice_ = {"section_start": "43–236. Career or Technology Centers/Comprehensive High Schools.",
              "section_end_before": "43–237.1. Adult Education Program."}
    n = note({"doc_type": "rule", "slice": slice_}, "chapter-43-pages.pdf", "pdf")
    assert "pdftotext -layout" in n and "43–236." in n and "43–237.1." in n and "not part of this document" in n


def test_a_whole_pdf_has_the_shared_note_and_no_cut_sentence():
    n = note({"doc_type": "procedure"}, "supplanting-vs-supplementing.pdf", "pdf")
    assert "pdftotext -layout" in n and "cut" not in n


def test_the_reporting_guide_note_discloses_its_screenshot_pages_and_other_pdfs_have_none():
    # Checked 2026-12-04 with pdfimages -list and page images: PDF pages 10-18, 20 and 26 of the 2026-27 SRPG hold
    # screenshots of PowerSchool (dropdown lists, a Quick Export dialog) that have no text layer; every other
    # PDF's pictures are the logo and seal on its cover and page banners.
    srpg = {"id": "sc-scde-cte-student-reporting-procedures-2026-27", "jurisdiction": "south-carolina"}
    n = states.hook("south-carolina", "extra_notes")(srpg, "pdf", "", None, None)
    assert "PDF pages 10, 11, 12, 13, 14, 15, 16, 17, 18, 20 and 26" in n and "screenshot" in n and "no text" in n
    assert states.hook("south-carolina", "extra_notes")({"id": "sc-scde-perkins-v-guidelines"}, "pdf", "", None, None) == ""


def test_the_nontraditional_list_note_says_its_two_lists_are_read_one_after_the_other():
    src = {"id": "sc-scde-perkins-v-nontraditional-programs", "jurisdiction": "south-carolina"}
    n = states.hook("south-carolina", "extra_notes")(src, "pdf", "", None, None)
    assert "one after the other" in n and "females" in n and "males" in n and "interleaved" in n
    assert "restored from git history on 2026-12-05, commit 7f6dcb1" in n


def test_the_nontraditional_list_note_names_the_two_titles_whose_code_prints_between_their_two_lines():
    """As the page prints them (and pdftotext -layout reads a two-line cell): 111003 sits between "Computer and
    Information Systems" and "Security/Information Assurance", 030101 between "Environmental and Natural Resources" and
    "Management". The shared reader does not move them (that would be an edit), so the note says so."""
    src = {"id": "sc-scde-perkins-v-nontraditional-programs", "jurisdiction": "south-carolina"}
    n = " ".join(states.hook("south-carolina", "extra_notes")(src, "pdf", "", None, None).split())
    assert "111003" in n and "030101" in n
    assert "'Computer and Information Systems' / '111003' / 'Security/Information Assurance'" in n
    assert "'Environmental and Natural Resources' / '030101' / 'Management'" in n
    assert "between" in n


def test_the_counseling_model_note_says_why_it_is_held_and_what_it_measured():
    # Owner decision 2026-12-05 ("Ok. Add it."): a pre-K-12 framework for all students, held whole. The counts are
    # whole words measured on the 47-page PDF with pdftotext (see the seed entry's stub history, PR #104).
    src = {"id": "sc-scde-school-counseling-career-guidance-model-2026", "jurisdiction": "south-carolina"}
    n = states.hook("south-carolina", "extra_notes")(src, "pdf", "", None, None)
    assert "pre-K-12" in n and "all students" in n and "owner's decision of 2026-12-05" in n
    assert "'CTE' 3" in n and "'work-based learning' 10" in n and "59-59-40" in n


# Owner ruling 2026-12-15: statutes and rules are held and the state's notice is printed on the document. The Legislature's
# disclaimer page (read 2026-12-15) prints the sentence; the held snapshots link that page or print nothing of it.
LEGISLATURE_NOTICE = ("The Legislature's disclaimer page (https://www.scstatehouse.gov/disclaimer.php, read 2026-12-15) prints: "
                      "'This information is intended for personal, not commercial, uses.'")


def test_a_legislature_code_page_note_prints_the_disclaimer_pages_sentence_and_attributes_it_to_that_page():
    n = note({"doc_type": "statute", "url": "https://www.scstatehouse.gov/code/t59c059.php"}, "t59c059-chapter.html", "html")
    assert LEGISLATURE_NOTICE in n and "the page does not print the sentence" in n


def test_a_legislature_regulations_pdf_note_prints_it_too():
    slice_ = {"section_start": "43–236. Career or Technology Centers/Comprehensive High Schools.",
              "section_end_before": "43–237.1. Adult Education Program."}
    n = note({"doc_type": "rule", "slice": slice_, "url": "https://www.scstatehouse.gov/coderegs/Chapter 43.pdf"},
             "chapter-43-pages.pdf", "pdf")
    assert LEGISLATURE_NOTICE in n and "the PDF does not print the sentence" in n


def test_an_education_department_document_is_not_touched():
    n = note({"doc_type": "procedure", "url": "https://ed.sc.gov/x.pdf"}, "supplanting-vs-supplementing.pdf", "pdf")
    assert "personal, not commercial" not in n and "disclaimer" not in n.lower()


def test_the_claim_matches_the_held_snapshots():
    root = Path(__file__).resolve().parent.parent.parent
    for p in sorted((root / "_meta" / "snapshots").glob("sc-code-*.html")):
        s = p.read_text(encoding="utf-8", errors="replace")
        assert 'href="/disclaimer.php">Disclaimer</a>' in s and "personal, not commercial" not in s, p.name
    assert all("personal, not commercial" not in p.read_text(encoding="utf-8") for p in (root / "_meta" / "snapshots").glob("sc-reg-*.txt"))
