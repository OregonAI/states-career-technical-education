"""Seam: src.states (to_text, check_identity, effective_date) for the Coordinating Board's PDFs: the Career and
Technical Education Guidelines, and a program-of-study curriculum.

Fixtures: cte-guidelines-pages-1-6.pdf is pages 1 to 6 of the 68-page Guidelines fetched through the corpus Fetcher on
2026-12-04 (its title page, contents and the opening of chapter 1 with its effective date), written out by Ghostscript because the whole
file is 0.9 MB; `pdftotext -layout` of the six pages is identical to those pages of the original. thecb-plumbing-pos.pdf
is the unchanged bytes of the Plumbing Program of Study."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "texas"
GUIDELINES = (FIX / "cte-guidelines-pages-1-6.pdf").read_bytes()
PLUMBING = (FIX / "thecb-plumbing-pos.pdf").read_bytes()


def text_of(raw, doc_type="procedure"):
    return states.to_text(raw, "pdf", doc_type, jurisdiction="texas", host="reportcenter.highered.texas.gov")


def test_the_guidelines_effective_date_is_the_one_chapter_1_states():
    text = text_of(GUIDELINES)
    assert "C. Effective Date" in text
    assert states.effective_date(text, "procedure", "texas") == "2025-04-01"


def test_a_program_of_study_prints_no_effective_date():
    assert states.effective_date(text_of(PLUMBING), "procedure", "texas") is None


def test_a_program_of_study_file_is_refused_as_another_program_of_study():
    entry = {"id": "tx-thecb-pos-x", "jurisdiction": "texas", "doc_type": "procedure", "format": "pdf",
             "title": "Plumbing Program of Study", "citation": "THECB Plumbing Program of Study"}
    states.check_identity(entry, text_of(PLUMBING))
    with pytest.raises(ValueError, match="Pipefitting Program of Study"):
        states.check_identity({**entry, "title": "Pipefitting Program of Study"}, text_of(PLUMBING))
