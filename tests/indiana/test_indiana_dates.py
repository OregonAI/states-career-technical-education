"""Seam: src.states.source_version / effective_date for Indiana's PDFs. The texts are read from the committed snapshots
(_meta/snapshots/in-cte-funding-memo-2026-27.txt, in-cte-adoption-form-guidance.txt, in-workforce-pell-policy.txt), not
retyped: MEMO and PELL are the first lines of the file (what a reader of the header sees), FORM is the whole file, since the
`Updated` line is on its pages."""
from pathlib import Path

from src import states

SNAPS = Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots"


def snap(name: str) -> str:
    return (SNAPS / f"{name}.txt").read_text(encoding="utf-8")


def head(name: str, lines: int) -> str:
    return "\n".join(snap(name).split("\n")[:lines]) + "\n"


MEMO = head("in-cte-funding-memo-2026-27", 8)
FORM = snap("in-cte-adoption-form-guidance")
PELL = head("in-workforce-pell-policy", 6)


def version(text, doc_type="procedure"):
    return states.source_version(text, doc_type, "indiana", "pdf")


def test_a_memo_prints_its_date_in_a_header_label_and_that_is_its_version():
    assert version(MEMO) == "Date: December 10, 2025"


def test_a_guidance_file_that_prints_updated_on_each_page_has_that_date_as_its_version():
    assert version(FORM) == "Updated August 19, 2026"


def test_a_file_that_prints_neither_has_no_version():
    assert version(PELL, "policy") == ""


def test_a_date_deep_in_the_text_is_not_the_files_version():
    assert version("Heading\n" + "line\n" * 40 + "Date: January 2, 2020\n") == ""


def test_no_effective_date_is_taken_from_a_memo_date_or_a_sentence_about_federal_law():
    assert states.effective_date(MEMO, "procedure", "indiana") is None
    assert states.effective_date(PELL, "policy", "indiana") is None
