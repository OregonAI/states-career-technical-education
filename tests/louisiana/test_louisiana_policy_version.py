"""Seam: src.states.source_version for an LCTCS policy PDF (Policy 1.003 fixture, fetched 2026-12-04 through the corpus Fetcher,
unchanged bytes). The policy's header block prints `Last Revision:` with a date; the document records it as printed."""
from pathlib import Path

from src import states
from src.ingest_common import pdf_to_text

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "louisiana"
POLICY = pdf_to_text((FIX / "lctcs-policy-1-003.pdf").read_bytes())


def version(text, doc_type="policy"):
    return states.source_version(text, doc_type, "louisiana", "pdf")


def test_a_policy_records_the_last_revision_date_it_prints():
    assert "Last Revision" in POLICY
    assert version(POLICY) == "12/09/2020"


def test_a_policy_that_prints_no_last_revision_has_no_version():
    assert version("Effective Date: 05/10/2000\nsome text\n") == ""


def test_the_plan_is_not_read_for_a_policy_revision_line():
    assert version("Last Revision: 01/02/2020\n", doc_type="perkins_plan") == ""
