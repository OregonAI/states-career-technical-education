"""Seam: src.states.source_version for California's sources: the date each prints about itself, as printed.
The fixtures are the bytes the Fetcher returned on 2026-12-03 (the memorandum cut to its first page; the State Plan and the handbook are read from the committed snapshots)."""
from pathlib import Path

from src import states
from src.ingest_common import pdf_to_text

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "california"


SNAP = Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots"


def version_of_pdf(path, doc_type):
    text = pdf_to_text(path.read_bytes())
    return states.source_version(text, doc_type, "california", "pdf")


def test_a_leaflet_version_is_the_last_updated_line_it_prints():
    text = states.to_text((FIX / "ctc-cl-888.html").read_bytes(), "html", "policy",
                          jurisdiction="california", host="www.ctc.ca.gov")
    assert states.source_version(text, "policy", "california", "html") == "Last Updated: Oct 16, 2026 @ 8:52 am"


def test_the_state_plan_for_cte_version_is_the_adoption_date_its_cover_prints():
    assert version_of_pdf(SNAP / "ca-cte-state-plan-2023.pdf", "policy") == "Adopted on March 10, 2023"


def test_a_chancellors_office_memo_version_is_the_date_under_its_memorandum_heading_and_its_number():
    assert version_of_pdf(FIX / "wed-26-34-page-1.pdf", "procedure") == "WED 26-34, May 4, 2026"


def test_the_project_directors_handbook_version_is_the_last_updated_line_its_cover_prints():
    # the committed snapshot is the PDF the Fetcher returned (the handbook's first page alone is 1 MB, too large for a fixture)
    assert version_of_pdf(SNAP / "ca-cccco-perkins-pd-handbook.pdf", "procedure") == "Last Updated: September 2026"
