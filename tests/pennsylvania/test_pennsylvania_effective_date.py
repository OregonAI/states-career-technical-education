"""Seam: src.states.effective_date for Pennsylvania's sources. The cover text is cut from the snapshot of PDE's Perkins
Local Application Funding Guidelines (fetched 2026-12-04), which prints the date as a cover line `Effective July 1, 2026 –
June 30, 2027`, with no colon after the word."""
from src import states

COVER = """  Perkins Local Application Funding
              Guidelines
          Effective July 1, 2026 – June 30, 2027

          COMMONWEALTH OF PENNSYLVANIA
"""


def eff(text, doc_type):
    return states.effective_date(text, doc_type, jurisdiction="pennsylvania")


def test_a_guideline_cover_line_effective_followed_by_a_date_range_gives_the_first_date():
    assert eff(COVER, "procedure") == "2026-07-01"


def test_a_procedure_that_prints_no_effective_cover_line_has_no_date():
    assert eff("Process for Requesting New Industry Credentials\nSubmit the request in July 1, 2026.\n", "procedure") is None


def test_the_word_effective_inside_a_sentence_is_not_a_label():
    text = "The funding guidelines are effective July 1, 2026 for every eligible recipient.\n"
    assert eff(text, "procedure") is None


def test_a_rule_has_no_single_date_even_when_an_amendment_note_prints_one():
    text = "§ 339.1. Purpose.\nSource\nEffective date: January 1, 2020. The amendment was adopted.\n"
    assert eff(text, "rule") is None
