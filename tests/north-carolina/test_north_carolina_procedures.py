"""Seam: src.states (source_version, effective_date) and src.ingest.conversion_notes for North Carolina's two procedure PDFs and
the one rule, driven by the real seed entries. tests/fixtures/north-carolina/ holds unchanged pages of the bytes fetched
2026-12-04 through the corpus Fetcher: pages 1-2 of the DPI Fiscal and Policy Guide and pages 1 and 6 (the Publication Change
History) of NCCCS's 2026-2027 Perkins Handbook."""
from pathlib import Path

import yaml

from src import ingest, states
from src.ingest_common import pdf_to_text

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "north-carolina"
SEED = {s["id"]: s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "north-carolina.yml").read_text(encoding="utf-8"))["sources"]}
GUIDE = pdf_to_text((FIX / "fiscal-guide-pages.pdf").read_bytes())
HANDBOOK = pdf_to_text((FIX / "perkins-handbook-pages.pdf").read_bytes())


def version(text, doc_type="procedure"):
    return states.source_version(text, doc_type, "north-carolina", "pdf")


def test_the_guides_version_is_the_month_its_cover_prints():
    assert version(GUIDE) == "August 2026"


def test_the_handbooks_version_is_the_last_row_of_its_publication_change_history_not_the_covers_april():
    assert "April 2026" in HANDBOOK.split("Publication Change History")[0]      # the cover prints the first edition's month
    assert version(HANDBOOK) == "2.0 October 2026"


def test_a_pdf_that_prints_neither_has_no_version():
    assert version("Course Inventory\n© July 2025\nThis document goes into effect in July 2026.\n") == ""


def test_a_rules_effective_date_is_the_date_its_history_note_prints():
    text = "1D SBCCC 300.10 Work-Based Learning\n(a) Definition.\n\nHistory Note: Authority G.S. 115D 5;\n          Eff. September 1, 2018.\n"
    assert states.effective_date(text, "rule", "north-carolina") == "2018-09-01"


def test_an_amended_rule_takes_the_last_date_its_history_note_prints():
    text = "History Note: Authority G.S. 115D 5;\n          Eff. September 1, 2018;\n          Amended Eff. July 1, 2021.\n"
    assert states.effective_date(text, "rule", "north-carolina") == "2021-07-01"


def test_a_rule_without_a_history_note_date_gets_none_and_a_procedure_is_left_to_the_shared_reader():
    assert states.effective_date("(a) Definition. Work-Based Learning involves\n", "rule", "north-carolina") is None
    assert states.effective_date("Effective: June 3, 2026\n", "procedure", "north-carolina") == "2026-06-03"


def test_the_guides_notes_say_page_93_is_an_image_of_the_sparknc_mou():
    notes = ingest.conversion_notes(SEED["nc-cte-fiscal-policy-guide"], "pdf", GUIDE)
    assert "PDF page 93 (printed page 91, Appendix N) is an image of a Memorandum of Understanding between SparkNC" in notes
    assert "holds only the heading 'Appendix N' for it" in notes
    other = ingest.conversion_notes(SEED["nc-nccs-perkins-handbook"], "pdf", HANDBOOK)
    assert "SparkNC" not in other
