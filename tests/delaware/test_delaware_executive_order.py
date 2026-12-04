"""Seam: src.states.check_identity and effective_date for Delaware's Executive Order Number One (2025), a PDF the governor's
site serves. Fixture tests/fixtures/delaware/head-eo-2025-01.txt is the first 16 lines of the shared PDF reader's output for
the file fetched 2026-12-04 through the corpus Fetcher (https://governor.delaware.gov/wp-content/uploads/sites/219/2025/01/
executive-order-01.pdf). The order prints the date it was approved, not an effective date."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "delaware"
HEAD = (FIX / "head-eo-2025-01.txt").read_text(encoding="utf-8")
SRC = {"id": "de-eo-2025-01", "jurisdiction": "delaware", "doc_type": "executive_order", "format": "pdf",
       "citation": "Executive Order Number One (Governor Matthew Meyer, January 21, 2025)",
       "title": "Committing to Increasing Youth Apprenticeships and Earn-and-Learn Opportunities",
       "identity_text": "EXECUTIVE ORDER NUMBER ONE TO: HEADS OF ALL STATE DEPARTMENTS AND AGENCIES RE: COMMITTING TO "
                       "INCREASING YOUTH APPRENTICESHIPS AND EARN-AND- LEARN OPPORTUNITIES"}


def test_the_order_is_the_cited_one_or_nothing_is_written():
    states.check_identity(SRC, HEAD, "pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(SRC, HEAD.replace("NUMBER ONE", "NUMBER TEN"), "pdf")


def test_a_date_the_order_prints_as_approved_is_not_an_effective_date():
    assert states.effective_date("APPROVED this 21st day of January, 2025.", "executive_order", "delaware") is None
