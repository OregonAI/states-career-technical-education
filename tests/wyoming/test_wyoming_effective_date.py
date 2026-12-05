"""Seam: src.states.effective_date for Wyoming's whole-PDF policies. Fixtures are single pages of the PDFs fetched
2026-12-04: cve-standards-page-1.pdf (title page of the State Board's 2014 Career & Vocational Education standards) and
ctso-page-1.pdf (first page of the Department's CTSO funding guidance)."""
from pathlib import Path

import pytest

from src import states
from src.ingest_common import pdf_to_text

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "wyoming"


def text(name):
    return pdf_to_text((FIX / name).read_bytes())


def test_the_standards_title_page_prints_the_day_they_took_effect():
    t = text("cve-standards-page-1.pdf")
    assert "Effective December 18, 2014" in " ".join(t.split())
    assert states.effective_date(t, "policy", "wyoming") == "2014-12-18"


def test_a_month_without_a_day_is_not_made_into_a_date():
    t = text("ctso-page-1.pdf")
    assert "Effective May 2026" in " ".join(t.split())
    assert states.effective_date(t, "policy", "wyoming") is None


def test_a_label_in_the_middle_of_a_sentence_is_not_a_date():
    assert states.effective_date("The rule is effective December 18, 2014 for districts that opt in.", "policy",
                                 "wyoming") is None


def test_a_rule_that_prints_effective_date_uses_the_shared_reader():
    t = "Chapter 10\n   Effective Date:     07/16/2025 to Current\n   Rule Type: Current Rules & Regulations\n"
    assert states.effective_date(t, "rule", "wyoming") == "2025-07-16"
