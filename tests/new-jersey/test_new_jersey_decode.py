"""Seam: src.states.to_text for NJDOE's web pages reads the page's bytes as the shared reader does (#116 item 3): in the charset
the page declares, and a byte its charset cannot decode raises `UndecodableBytes`, never a bare UnicodeDecodeError and
never U+FFFD. Fixture: cte-dms-overview.html, the unchanged bytes fetched through the corpus Fetcher."""
from pathlib import Path

import pytest

from src import states
from corpus_toolkit.html_reader import UndecodableBytes

PAGE = (Path(__file__).resolve().parent.parent / "fixtures" / "new-jersey" / "cte-dms-overview.html").read_bytes()
ANCHOR = b"The CTE-DMS is designed"


def read(raw):
    return states.to_text(raw, "html", "procedure", jurisdiction="new-jersey", host="www.nj.gov")


def test_a_page_that_declares_windows_1252_is_read_in_it():
    assert ANCHOR in PAGE
    text = PAGE.decode("utf-8").replace(ANCHOR.decode(), ANCHOR.decode() + " it\u2019s")
    in_utf8 = read(PAGE.replace(ANCHOR, ANCHOR + " it\u2019s".encode()))
    in_1252 = read(b'<meta charset="windows-1252">' + text.encode("cp1252"))
    assert "it\u2019s" in in_1252
    assert in_1252 == in_utf8


def test_a_byte_the_charset_cannot_decode_is_refused_by_name():
    broken = PAGE.replace(ANCHOR, ANCHOR + b" \x81")
    with pytest.raises(UndecodableBytes, match="0x81"):
        read(broken)
