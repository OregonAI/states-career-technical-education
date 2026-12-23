"""Seam: src.states.to_text, effective_date and check_identity for a Michigan executive order, as the Legislature's
archive serves it (legislature.mi.gov/Home/GetObject?objectName=<year>-EO-<number>). Fixtures in
tests/fixtures/michigan are the real pages fetched through the Fetcher on 2026-12-04; both are Windows-1252 files."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "michigan"


def to_text(name):
    return states.to_text((FIX / name).read_bytes(), "html", "executive_order", jurisdiction="michigan",
                          host="www.legislature.mi.gov")


def test_an_order_is_one_line_per_paragraph_without_the_archive_page_furniture():
    lines = to_text("eo-2000-07.html").splitlines()
    assert lines[:5] == [
        "EXECUTIVE ORDER No. 2000 - 7",
        "Executive Order No. 2000 - 7",
        "MICHIGAN COUNCIL ON TECHNICAL EXCELLENCE",
        "COUNCIL FOR CAREER PREPARATION STANDARDS",
        "DEPARTMENT OF CAREER DEVELOPMENT"]
    assert lines[5].startswith("WHEREAS, it is necessary in the interests of efficient administration")
    text = "\n".join(lines)
    assert "Release Date" not in text and "Last Update" not in text and "Copyright" not in text


def test_a_file_in_windows_1252_keeps_its_curly_quotes_and_its_copyright_sign_is_not_text():
    text = to_text("eo-2000-07.html")
    assert "\ufffd" not in text and "\u00c2" not in text


def test_a_page_that_declares_windows_1252_is_read_as_windows_1252():
    # 0x92 is the right single quotation mark in Windows-1252 and not valid UTF-8.
    page = (b'<html><head><meta http-equiv="Content-Type" content="text/html; charset=windows-1252"></head>'
            b"<body><p>the Governor\x92s order</p></body></html>")
    assert states.to_text(page, "html", "executive_order", jurisdiction="michigan",
                          host="www.legislature.mi.gov") == "the Governor\u2019s order\n"


def test_a_page_that_starts_with_a_utf8_byte_order_mark_does_not_carry_the_mark_into_its_text():
    page = "\ufeff<html><body><p>the Governor\u2019s order</p></body></html>".encode("utf-8")
    assert states.to_text(page, "html", "executive_order", jurisdiction="michigan",
                          host="www.legislature.mi.gov") == "the Governor\u2019s order\n"


def test_an_order_that_prints_its_effective_date_gives_it():
    # "the provisions of this Executive Order are effective July 1, 2007 at 12:01 a.m."
    assert states.effective_date(to_text("eo-2007-04.html"), "executive_order", "michigan") == "2007-07-01"


def test_a_statute_gets_no_effective_date_from_the_order_hook():
    assert states.effective_date("effective July 1, 2007", "statute", "michigan") is None


def test_an_order_with_no_effective_date_label_gives_none():
    assert states.effective_date(to_text("eo-2000-07.html"), "executive_order", "michigan") is None


def src(citation, title):
    return {"id": "mi-x", "jurisdiction": "michigan", "doc_type": "executive_order", "format": "html",
            "citation": citation, "title": title}


def test_an_order_must_print_its_number_and_title():
    text = to_text("eo-2000-07.html")
    title = "MICHIGAN COUNCIL ON TECHNICAL EXCELLENCE"  # the seed's identity_text: the page prints it in capitals
    states.check_identity(src("Executive Order No. 2000-7", title), text)
    with pytest.raises(ValueError, match="is not Executive Order No. 2000-70"):
        states.check_identity(src("Executive Order No. 2000-70", title), text)
    with pytest.raises(ValueError, match="is not the cited instrument"):
        states.check_identity(src("Executive Order No. 2000-7", "Something Else Entirely"), text)


def test_the_shared_reader_reads_eo_2007_4_as_paragraphs_not_a_few_lines():
    from corpus_toolkit import html_reader
    lines = html_reader.render(html_reader.parse((FIX / "eo-2007-04.html").read_bytes()))
    assert len(lines) > 20
