"""Seam: the curator notes a Code section's document carries (states.hook(...,'notes')) and the shared ingester's
refusal when the state has none."""
from src import states

JUR = "district-of-columbia"


def notes(src):
    return states.hook(JUR, "notes")(src, "html", "")


def test_a_whole_section_says_what_was_read_and_what_was_left_out():
    n = notes({"doc_type": "statute", "jurisdiction": JUR})
    assert "D.C. Law Library" in n and "credit line" in n
    assert "Section References" in n and "Emergency Legislation, Temporary Legislation" in n


def test_a_slice_says_it_is_part_of_a_section_and_that_the_credit_line_belongs_to_the_whole():
    n = notes({"doc_type": "statute", "jurisdiction": JUR, "slice": {"section_start": "(f)", "section_end_before": "(g)"}})
    assert "heading" in n and "first printed paragraph beginning '(f)'" in n and "before the first beginning '(g)'" in n
    assert "credit line" in n and "left out" in n
    assert "that follows the text" not in n                                  # a slice does not read the credit line


def test_a_source_this_state_has_no_notes_for_gives_none():
    assert notes({"doc_type": "rule", "jurisdiction": JUR}) is None
