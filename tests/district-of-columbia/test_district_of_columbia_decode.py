"""Seam: src.states.to_text for the D.C. Code's section XML refuses bytes the XML cannot decode (#116 item 3): never a
bare UnicodeDecodeError and never U+FFFD in a document. Fixture: dc-code-38-2612.xml, the unchanged bytes fetched
through the corpus Fetcher from the Council's bulk download."""
from pathlib import Path

import pytest

from src import states

FILE = (Path(__file__).resolve().parent.parent / "fixtures" / "district-of-columbia" / "dc-code-38-2612.xml").read_bytes()
ANCHOR = b"There is established the CTE Grant Program Fund"


def read(raw):
    return states.to_text(raw, "xml", "statute", jurisdiction="district-of-columbia", host="raw.githubusercontent.com")


def test_a_file_in_its_declared_utf_8_is_read_with_its_curly_quotes_intact():
    assert ANCHOR in FILE
    text = read(FILE.replace(ANCHOR, ANCHOR + " it’s".encode()))
    assert "it’s" in text and "�" not in text


def test_a_byte_utf_8_cannot_decode_is_refused_not_replaced():
    with pytest.raises(ValueError):
        read(FILE.replace(ANCHOR, ANCHOR + b" \x81"))
