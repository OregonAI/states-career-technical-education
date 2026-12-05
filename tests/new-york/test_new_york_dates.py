"""Seam: src.states.source_version and src.states.effective_date for New York's sources. A memo prints its date in its heading
(`Date:`, `DATE:` or a line of its own), a manual or framework prints an `UPDATED` line, the Regents policy prints its date of
submission, the program list prints `Active Programs as of`. The date is taken as printed. None of these prints an effective
date, so none is invented (a memo's date is not an effective date)."""
from pathlib import Path

import pytest

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "new-york"


def pdf_text(raw):
    return states.to_text(raw, "pdf", "policy", jurisdiction="new-york", slice_=None, host="www.nysed.gov")


def version(name):
    return states.source_version(pdf_text((FIX / name).read_bytes()), "policy", "new-york", "pdf")


@pytest.mark.parametrize("name,printed", [
    ("memo-who-can-teach.pdf", "July 2018"),                        # Date: July 2018
    ("memo-nurse-aide-2026.pdf", "June 4, 2026"),                   # DATE:  June 4, 2026
    ("memo-sced-2022.pdf", "August 2022"),                          # DATE: August 2022
    ("memo-career-awareness-2022.pdf", "08/29/2022"),               # DATE:  08/29/2022
    ("memo-credit-2005.pdf", "November 23, 2005"),                  # a date line of its own, as the memo opens
])
def test_a_memo_gives_the_date_its_heading_prints_as_printed(name, printed):
    assert version(name) == printed


def test_a_manual_and_a_framework_give_their_updated_line_as_printed():
    manual = pdf_text((ROOT / "_meta" / "snapshots" / "ny-wbl-manual.pdf").read_bytes())
    framework = pdf_text((ROOT / "_meta" / "snapshots" / "ny-cte-career-financial-framework.pdf").read_bytes())
    assert states.source_version(manual, "procedure", "new-york", "pdf") == "UPDATED 9-2024"
    assert states.source_version(framework, "policy", "new-york", "pdf") == "UPDATED NOVEMBER 2022"


def test_the_regents_policy_page_gives_its_date_of_submission_and_the_list_its_as_of_date():
    text = "2001 Regents Policy on CTE Program Approval\nTitle of Item: Career and Technical Education (CTE) Proposal\nDate of Submission: January 24, 2001\n"
    assert states.source_version(text, "policy", "new-york", "html") == "January 24, 2001"
    assert states.source_version("Active Programs as of 11.16.26\nJMT Area | School\n", "procedure", "new-york", "xlsx") == "Active Programs as of 11.16.26"


def test_a_document_that_prints_no_date_has_no_version_and_no_document_has_an_effective_date():
    page = "Self-Study\nThe self-study is the first step.\nTemplates\n"
    assert states.source_version(page, "procedure", "new-york", "html") == ""
    for name in ("memo-nurse-aide-2026.pdf", "memo-credit-2005.pdf"):
        assert states.effective_date(pdf_text((FIX / name).read_bytes()), "policy", "new-york") is None
    assert states.effective_date("Effective: January 1, 2020\nsomething", "rule", "new-york") is None


def test_a_date_deep_in_the_body_of_a_memo_is_not_its_date():
    text = "\n".join(["line"] * 40 + ["DATE: June 4, 2026"])
    assert states.source_version(text, "policy", "new-york", "pdf") == ""
