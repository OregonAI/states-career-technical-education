"""Seam: src.states (to_text, check_identity, source_version, notes) for the pages of kansasregents.gov (Joomla): the
Coordinated Institutions rules (one rule a page, `?start=N`) and the Program Alignment pages. Fixtures in
tests/fixtures/kansas/ are cut from the bytes fetched 2026-12-04 through the corpus Fetcher: each file is the page's
`<title>` and its `<main>` element, unchanged (the menus, scripts and footer around them are not kept). K.A.R. 88-26-5
and 88-26-6 are `?start=5` and `?start=6` of the rules page; the two alignment pages are Welding Technology and
Respiratory Care."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "kansas"
RULE5 = (FIX / "kar-88-26-5.html").read_bytes()
RULE6 = (FIX / "kar-88-26-6.html").read_bytes()
WELDING = (FIX / "alignment-welding.html").read_bytes()
RESP = (FIX / "alignment-respiratory.html").read_bytes()


def page(raw, doc_type):
    return states.to_text(raw, "html", doc_type, jurisdiction="kansas", host="kansasregents.gov")


def rule_src(cite, title):
    return {"id": "ks-x", "jurisdiction": "kansas", "doc_type": "rule", "citation": cite, "title": title}


def test_a_rule_page_is_the_pages_heading_then_the_rule_one_line_per_subsection():
    lines = page(RULE5, "rule").splitlines()
    assert lines[0] == "Coordinated Institutions Rules & Regulations - 88-26-5 Graduation or completion requirements"
    assert lines[1].startswith("88-26-5. Graduation or completion requirements. (a) Any community college may award")
    assert lines[2].startswith("(b) Any community college or technical college may award the associate in applied science")
    assert lines[-1].endswith("(Authorized by K.S.A. 72-7514, 74-32,140, and K.S.A. 2014 Supp. 74-32,141; implementing "
                              "K.S.A. 71-801, 74-32,140, and K.S.A. 2014 Supp. 74-32,141; effective Oct. 29, 2004; "
                              "amended April 10, 2015.)")


def test_the_pages_counter_and_previous_next_pager_are_not_the_rule():
    text = page(RULE5, "rule")
    assert "Page 6 of 9" not in text and "Prev" not in text and "88-26-4 Credit" not in text


def test_a_rule_page_is_the_cited_rule_when_it_prints_that_number_and_caption():
    states.check_identity(rule_src("K.A.R. 88-26-5", "K.A.R. 88-26-5. Graduation or completion requirements"),
                          page(RULE5, "rule"), "html")
    states.check_identity(rule_src("K.A.R. 88-26-6", "K.A.R. 88-26-6. Approval of programs"), page(RULE6, "rule"), "html")


def test_a_page_that_is_another_rule_is_not_the_cited_instrument():
    with pytest.raises(ValueError, match="not K.A.R. 88-26-6"):
        states.check_identity(rule_src("K.A.R. 88-26-6", "K.A.R. 88-26-6. Approval of programs"), page(RULE5, "rule"), "html")
    with pytest.raises(ValueError, match="caption"):
        states.check_identity(rule_src("K.A.R. 88-26-5", "K.A.R. 88-26-5. Approval of programs"), page(RULE5, "rule"), "html")


def test_the_version_is_the_authority_and_history_as_the_rule_prints_them():
    assert states.source_version(page(RULE5, "rule"), "rule", "kansas", "html") == "effective Oct. 29, 2004; amended April 10, 2015"
    assert states.effective_date(page(RULE5, "rule"), "rule", "kansas") is None      # a rule's print has no Effective: label


def test_an_alignment_page_is_its_heading_then_its_paragraphs_with_table_rows_and_link_targets():
    lines = page(WELDING, "procedure").splitlines()
    assert lines[0] == "Welding Technology"
    assert lines[1] == "Information on the alignment requirements for the Welding Technology Program"
    assert any(l.startswith("CIP Code: 48.0508") for l in lines)
    assert ("Fall 2022 Program Alignment Map [/resources/PDF/Program_Alignment/WeldingTechnology_Alignment_Map_rev.2024.pdf]"
            " (pdf) Revised 6/14/24") in lines
    assert ("Shielded Metal Arc Welding(SMAW) | 3 credit hours [/resources/PDF/Common_Core_Course_SMAW.pdf] (pdf)") in lines
    assert "Courses | Credit Hours" in lines
    assert "Welding Safety and/or OSHA 10 or OSHA 30 | 1-3 credit hours" in lines
    assert any(l.startswith("The Welding Technology realignment was approved by the Kansas Board of Regents on March 17, 2021.")
               for l in lines)


def test_an_alignment_pages_menus_breadcrumbs_and_footer_are_not_the_page():
    text = page(RESP, "procedure")
    assert "Program Alignment" not in text.splitlines()          # the breadcrumb is not read
    assert "Skip to content" not in text and "Subscribe" not in text
    assert text.splitlines()[0] == "Respiratory Care"
    assert "No common courses aligned" in text


def test_an_alignment_page_is_the_cited_page_when_its_heading_is_the_identity_text():
    src = {"id": "ks-x", "jurisdiction": "kansas", "doc_type": "procedure", "citation": "KBOR Program Alignment page",
           "title": "Program Alignment: Welding Technology", "identity_text": "Welding Technology"}
    states.check_identity(src, page(WELDING, "procedure"), "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**src, "identity_text": "Respiratory Care"}, page(WELDING, "procedure"), "html")


def test_an_alignment_page_check_is_kansas_own_and_needs_the_pages_second_line_as_well():
    src = {"id": "ks-x", "jurisdiction": "kansas", "doc_type": "procedure", "format": "html",
           "citation": "KBOR Program Alignment page", "title": "Program Alignment: Welding Technology",
           "identity_text": "Welding Technology"}
    text = page(WELDING, "procedure")
    assert states.check_identity(src, text, "html") is not False
    with pytest.raises(ValueError, match="its heading is"):          # another page's heading
        states.check_identity({**src, "identity_text": "Respiratory Care"}, text, "html")
    lines = text.splitlines()
    lines[1] = "Welding Technology is a program of the Board."       # right heading, not an alignment page's lead line
    with pytest.raises(ValueError, match="its heading is"):
        states.check_identity(src, "\n".join(lines), "html")


def test_a_page_with_no_article_body_is_refused():
    with pytest.raises(ValueError, match="no article body"):
        page(b"<html><title>Not found</title><main><h1>404</h1></main></html>", "procedure")


NURSING = (FIX / "alignment-practical-nursing.html").read_bytes()


def test_an_ordered_list_prints_its_numbers_not_bullets():
    # Practical Nursing's eight program outcomes are an <ol> (no start attribute): the numbers are part of the text.
    lines = page(NURSING, "procedure").splitlines()
    assert lines[lines.index("At the completion of the Practical Nursing program, the graduate will demonstrate the following in a structured setting:") + 1].startswith(
        "1. Relationship-centered care: provide nursing care")
    assert any(l.startswith("8. Leadership: use leadership skills") for l in lines)
    assert not any(l.startswith("- Relationship-centered care") for l in lines)


def test_an_ordered_list_that_starts_at_another_number_counts_from_it_and_a_bullet_list_stays_bulleted():
    # Synthetic markup (no page fetched in this run has a start attribute): the reader must honour it.
    raw = (b'<title>T</title><main><h1>Heading</h1><div class="com-content-article__body">'
           b'<ol start="3"><li>three</li><li>four</li></ol><ul><li>dot</li></ul></div></main>')
    assert page(raw, "procedure").splitlines() == ["Heading", "3. three", "4. four", "- dot"]


# Three pages cut from the committed snapshots in the way the others are (the `<title>` and `<main>`, unchanged bytes).
POLICE = (FIX / "alignment-police-science.html").read_bytes()
NURSE = (FIX / "alignment-associate-degree-nurse.html").read_bytes()
MLT = (FIX / "alignment-medical-laboratory-technology.html").read_bytes()


def test_words_the_page_breaks_with_a_br_in_a_table_cell_are_not_run_together():
    # The cell prints `Psychology<br /><strong><em>OR</em></strong> Mental Health`: three words, not `PsychologyOR`.
    assert ("General Psychology/Abnormal Psychology OR Mental Health Crisis Response/Intervention | 3 credit hours"
            in page(POLICE, "procedure").splitlines())


def test_a_cell_with_br_breaks_and_a_link_keeps_its_words_apart_and_the_links_target_after_its_text():
    assert ("Microbiology (KRSN BIO2040) Or Pathophysiology | 4-5 credit hours "
            "[https://kansasregents.org/academic_affairs/transfer-articulation] Or 3-4 credit hours"
            in page(NURSE, "procedure").splitlines())


def test_a_row_whose_last_cell_is_empty_ends_in_its_bar_with_no_trailing_space():
    lines = page(MLT, "procedure").splitlines()
    assert "MLT Clinical Practicum |" in lines and "Or Clinical Internship I and II |" in lines
    assert not any(l != l.rstrip() for l in lines)
