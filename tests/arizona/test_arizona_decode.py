"""Seam: src.states.to_text for Arizona reads the page's bytes as the shared reader does (#116 item 3): in the charset
the page declares, and a byte its charset cannot decode raises `UndecodableBytes`, never a bare UnicodeDecodeError and
never U+FFFD. Fixture: ars-15-781.html, the unchanged bytes fetched through the corpus Fetcher."""
from pathlib import Path

import pytest

from src import states
from src.html_reader import UndecodableBytes

PAGE = (Path(__file__).resolve().parent.parent / "fixtures" / "arizona" / "ars-15-781.html").read_bytes()
ANCHOR = b"In this article,"


def read(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="arizona", host="www.azleg.gov")


def test_a_page_that_declares_windows_1252_is_read_in_it():
    assert ANCHOR in PAGE
    page = b'<meta charset="windows-1252">' + PAGE.replace(ANCHOR, ANCHOR + b" it\x92s")
    assert "it\u2019s" in read(page)


def test_a_byte_the_charset_cannot_decode_is_refused_by_name():
    broken = PAGE.replace(ANCHOR, ANCHOR + b" \x81")
    with pytest.raises(UndecodableBytes, match="0x81"):
        read(broken)
