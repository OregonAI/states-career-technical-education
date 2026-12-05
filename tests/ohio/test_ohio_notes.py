"""Seam: the `notes` hook (the curator-notes paragraph describing how Ohio's HTML pages were read). Each kind of
page has its own paragraph, and a kind with none is refused rather than described wrongly."""
import pytest

from src import states


def notes(doc_type):
    return states.hook("ohio", "notes")({"doc_type": doc_type, "id": "x"}, "html", "text")


def test_codes_pages_say_what_was_read_and_what_was_not():
    for doc_type in ("statute", "rule"):
        text = notes(doc_type)
        assert "codes.ohio.gov" in text and "info block" in text
        assert "menus, search forms, pager and version list are not read" in text


def test_a_portal_node_says_the_prompt_is_left_out_and_the_answer_kept_as_published():
    text = notes("perkins_plan")
    assert "WIOA State Plan Portal" in text and "Plan Guide" in text and "left out" in text


def test_a_portal_node_does_not_claim_retyped_prompt_text_is_kept():
    # No held block keeps retyped prompt text (the filter dropped every such line), so the notes must not say it does.
    assert "retyped" not in notes("perkins_plan") and "kept as published" not in notes("perkins_plan")


def test_a_department_page_says_its_content_block_and_modified_line_were_read():
    for doc_type in ("procedure", "policy"):
        text = notes(doc_type)
        assert "content block" in text and "Last Modified" in text


def test_a_kind_of_page_with_no_paragraph_is_refused():
    with pytest.raises(ValueError, match="no notes for doc_type"):
        notes("executive_order")


def extra(doc_id):
    return states.hook("ohio", "extra_notes")({"id": doc_id, "doc_type": "procedure"}, "pdf", "text", None, "")


def test_the_pictures_a_pdf_holds_instead_of_text_are_disclosed_page_by_page():
    # Page images viewed 2026-12-04: the licensure guide's PDF pages 24 to 26 each hold a flow chart as a picture, and
    # the CLNA guidebook's PDF pages 3 and 7 hold two screen shots of the ED STEPS application.
    assert "PDF pages 24, 25 and 26" in extra("oh-ode-cte-licensure-guide") and "flow chart" in extra("oh-ode-cte-licensure-guide")
    assert "PDF pages 3 and 7" in extra("oh-ode-clna-guidebook") and "screen shot" in extra("oh-ode-clna-guidebook")


def test_a_pdf_with_no_known_pictures_gets_no_extra_sentence():
    assert extra("oh-ode-cbi-program-manual") == ""
