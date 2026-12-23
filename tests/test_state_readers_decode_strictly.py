"""Seam: each state's HTML reader function, called with page bytes (issue #108). A page's bytes are decoded by the shared
`html_reader.decode`: a byte its declared charset cannot decode is an `UndecodableBytes` error, never a U+FFFD written into
the mirror and never a bare UnicodeDecodeError. 0x81 is undefined in windows-1252."""
import importlib

import pytest

from corpus_toolkit.html_reader import UndecodableBytes

BAD = b'<html><head><meta charset="windows-1252"></head><body><main><h1>Title</h1><p>bad \x81 byte</p></main></body></html>'

READERS = [
    ("california", "ctc_leaflet_to_text", ()),
    ("colorado", "policy_html_to_text", ()),
    ("colorado", "dcts_html_to_text", ()),
    ("florida", "fs_html_to_text", ()),
    ("delaware", "code_html_to_text", ()),
    ("idaho", "idc_html_to_text", ()),
    ("idaho", "manual_html_to_text", ()),
    ("oregon", "ors_html_to_text", ()),
    ("oregon", "oar_html_to_text", ()),
    ("wisconsin", "dpi_html_to_text", ()),
    ("indiana", "statute_html_to_text", ({"section_start": "1", "section_end_before": "2"},)),
]


@pytest.mark.parametrize("state,name,extra", READERS, ids=[f"{s}.{n}" for s, n, _ in READERS])
def test_a_byte_the_declared_charset_cannot_decode_is_refused_not_replaced(state, name, extra):
    reader = getattr(importlib.import_module(f"src.states.{state}"), name)
    with pytest.raises(UndecodableBytes, match="0x81"):
        reader(BAD, *extra)
