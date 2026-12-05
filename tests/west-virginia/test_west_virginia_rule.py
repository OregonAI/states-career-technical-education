"""Seam: src.ingest.derive and src.ingest.doc_dates for the Council's Series 1 procedural rule (135CSR1). The fixture
in tests/fixtures/west-virginia/ is the unchanged PDF fetched 2026-12-04 through the corpus Fetcher from the Council's
Rules & Policies page (3 pages)."""
from pathlib import Path

import pytest

from src import ingest

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "west-virginia"
RAW = (FIX / "135csr1.pdf").read_bytes()
TITLE = ("Strengthening Career and Technical Education for the 21st Century Act (Perkins V) Funding Formula for West "
         "Virginia Council for Community and Technical College Education and West Virginia State Board of Education")
SRC = {"id": "wv-135csr1", "jurisdiction": "west-virginia", "doc_type": "rule", "format": "pdf",
       "citation": "135CSR1", "title": TITLE, "url": "https://wvctcs.edu/wp-content/uploads/2023/07/Series-1-Final-File-2021.pdf"}


def test_the_rule_is_read_whole_from_its_title_to_its_last_section():
    fmt, text = ingest.derive(SRC, RAW)
    assert fmt == "pdf"
    assert "135CSR1" in text.splitlines()[0]
    assert "§135-1-1. General." in text and "§135-1-5. Revision of Formula." in text
    assert "5.3. Any revisions must be approved by the State Board of Education." in text


def test_the_rule_prints_its_effective_date_and_it_is_read_as_the_effective_date():
    _, text = ingest.derive(SRC, RAW)
    eff, _ = ingest.doc_dates(SRC, text)
    assert eff == "2021-07-07"


def test_another_rule_series_is_not_series_1():
    with pytest.raises(ValueError, match="not the cited instrument"):
        ingest.derive({**SRC, "title": "Series 2 Performance-Based Funding Formula"}, RAW)
