"""Seam: src.states (to_text, check_identity) and src.ingest.conversion_notes for the Montana Code Annotated's section
pages (one section per page, mca.legmt.gov). Fixtures in tests/fixtures/montana/ are the unchanged bytes of pages fetched
on 2026-12-11 through the corpus Fetcher, from an earlier fetch than the committed snapshots: they differ from the snapshots only in the
host's bot-defence token, which the reader drops. The 20-15-105 fixture tests the reader on lettered items; that section is seeded by owner ruling 2026-12-12. The expected lines below were read from those pages' markup by hand."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "montana"
HOST = "mca.legmt.gov"
S328 = (FIX / "mca-20-7-328.html").read_bytes()
S330 = (FIX / "mca-20-7-330.html").read_bytes()
S105 = (FIX / "mca-20-15-105.html").read_bytes()


def mca(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="montana", host=HOST)


def src(cite, title, ident):
    return {"id": "mt-mca-x", "jurisdiction": "montana", "doc_type": "statute", "format": "html",
            "citation": cite, "title": title, "identity_text": ident}


def test_a_short_section_is_its_catchline_paragraphs_and_history_one_line_each():
    assert mca(S328).splitlines() == [
        "20-7-328. Legislative intent. (1) It is the intent of the legislature that the administration of the programs "
        "authorized by the Carl D. Perkins Career and Technical Education Improvement Act of 2006 provide a seamless "
        "system of services to those people seeking to improve their career and technical skills.",
        "(2) It is the intent of the legislature that the superintendent of public instruction and the commissioner work "
        "cooperatively in providing that system of career and technical services at both the secondary and "
        "postsecondary levels.",
        "(3) It is the intent of the legislature that the development of the state plan for career and technical "
        "education be a cooperative effort of the superintendent of public instruction and the commissioner in "
        "consultation with teachers, students, and institutions or agencies that provide the services and activities.",
        "History: En. Sec. 1, Ch. 460, L. 1999; amd. Sec. 43, Ch. 2, L. 2009.",
    ]


def test_a_section_with_nested_subsections_keeps_every_line_in_page_order():
    lines = mca(S330).splitlines()
    assert lines[0].startswith("20-7-330. Creation of state plan committee -- meetings -- report. (1) (a) The commissioner "
                               "of higher education and the superintendent of public instruction shall form")
    assert "(ii) one representative of the labor community." in lines
    assert "(iii) the state workforce innovation board." in lines
    assert lines[-2].startswith("(4) The board of regents shall report the results of the meetings")
    assert lines[-1] == ("History: En. Sec. 3, Ch. 460, L. 1999; amd. Sec. 1, Ch. 130, L. 2001; amd. Sec. 45, Ch. 2, L. 2009; "
                         "amd. Sec. 1, Ch. 538, L. 2025.")
    assert len(lines) == 22          # 21 paragraphs and the History line


def test_a_section_with_lettered_items_is_read_whole():
    lines = mca(S105).splitlines()
    assert lines[1] == ("(a) tuition rates for in-district students, out-of-district students who are residents of the "
                        "state of Montana, and students who are not residents of the state of Montana;")
    assert lines[3] == "(c) incidental fees, including building fees, for students in the community college."


def test_20_15_105_is_its_exact_heading_first_and_last_sentence_and_the_ruled_phrase():
    lines = mca(S105).splitlines()
    assert lines[0].startswith("20-15-105. Courses of instruction -- tuition and fees. (1) A community college district "
                               "shall provide instruction in transfer, career and technical, and adult postsecondary education, ")
    assert lines[0].endswith("upon approval of the board of regents, prescribe:")
    assert lines[-2] == ("(2) The board of trustees of a community college district may prescribe other fees it considers "
                         "necessary to maintain courses, taking into consideration other funds available under law for the "
                         "support of courses.")
    assert lines[-1] == ("History: En. 75-8119 by Sec. 466, Ch. 5, L. 1971; amd. Sec. 8, Ch. 406, L. 1971; amd. Sec. 4, Ch. 121, "
                         "L. 1977; R.C.M. 1947, 75-8119; amd. Sec. 11, Ch. 351, L. 2021.")
    assert len(lines) == 6
    assert "career and technical, and adult postsecondary education" in lines[0]
    states.check_identity(src("MCA 20-15-105", "Courses of instruction -- tuition and fees",
                              "20-15-105. Courses of instruction -- tuition and fees."), mca(S105), "html")


def test_no_navigation_script_or_footer_is_in_the_text():
    assert b"Disclaimer" in S328 and b"navbar" in S328 and b"TSPD" in S328     # the fixture holds the furniture
    text = mca(S328)
    for furniture in ("Disclaimer", "MCA Contents", "Montana Legislature", "Toggle navigation", "function", "TSPD",
                      "Montana Code Annotated 2025", "TITLE 20. EDUCATION"):
        assert furniture not in text


@pytest.mark.parametrize("name", ["mca-root.html", "arm-root-script-shell.html"])
def test_a_page_with_no_section_is_refused(name):
    with pytest.raises(ValueError, match="no section"):
        mca((FIX / name).read_bytes())


def test_the_index_page_of_the_code_is_not_a_section_and_the_script_shell_has_no_text():
    assert b"Table of Contents" in (FIX / "mca-root.html").read_bytes()
    shell = (FIX / "arm-root-script-shell.html").read_bytes()
    assert b'<div id="root"></div>' in shell and len(shell) < 1000


def test_a_page_is_the_cited_section_when_its_first_line_opens_on_the_number_and_catchline():
    states.check_identity(src("MCA 20-7-328", "Legislative intent", "20-7-328. Legislative intent."), mca(S328), "html")


def test_a_page_that_is_another_section_or_only_begins_with_the_number_is_refused():
    with pytest.raises(ValueError, match="not the cited"):
        states.check_identity(src("MCA 20-7-329", "Eligible agency", "20-7-329. Eligible agency for federal vocational education requirements."), mca(S328), "html")
    with pytest.raises(ValueError, match="not the cited"):
        states.check_identity(src("MCA 20-7-32", "Legislative intent", "20-7-32. Legislative intent."), mca(S328), "html")


def test_a_statute_entry_without_identity_text_is_refused():
    with pytest.raises(ValueError, match="identity_text"):
        states.check_identity(src("MCA 20-7-328", "Legislative intent", ""), mca(S328), "html")


def test_the_curator_note_says_how_the_page_was_read():
    note = ingest.conversion_notes(src("MCA 20-7-328", "Legislative intent", "20-7-328. Legislative intent."), "html", mca(S328))
    assert "mca.legmt.gov" in note and "History" in note
    assert "menus" in note and "footer" in note
