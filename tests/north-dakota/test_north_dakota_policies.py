"""Seam: src.states (effective_date, source_version, extra_notes, notes) for the State Board's policies and the Department's
procedures, which are whole PDFs read by the shared reader.

The fixtures in tests/fixtures/north-dakota/ are the PDFs as fetched on 2026-12-04 through the corpus Fetcher from
www.cte.nd.gov, unchanged bytes: the Secondary Program Funding Policy (Budget & Finance page), the Equipment and
Instructional Materials Policies and Procedures and the Secondary Licensing & Certification Policy."""
from pathlib import Path

from src import states
from src.ingest_common import pdf_to_text

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "north-dakota"
FUNDING = pdf_to_text((FIX / "secondary-program-funding-policy.pdf").read_bytes())
EQUIPMENT = pdf_to_text((FIX / "equipment-instructional-materials-policy.pdf").read_bytes())
LICENSING = pdf_to_text((FIX / "secondary-licensing-policy.pdf").read_bytes())


def test_a_policy_that_prints_its_effective_date_with_a_label_has_it():
    assert states.effective_date(FUNDING, "policy", "north-dakota") == "2026-07-01"


def test_a_policy_cover_that_prints_effective_and_a_date_without_a_label_has_it():
    """The 2018 equipment policy's cover reads `Effective October 15, 2018`, with no colon or `Date`."""
    assert states.effective_date(EQUIPMENT, "policy", "north-dakota") == "2018-10-15"


def test_a_policy_that_prints_no_effective_date_has_none():
    assert states.effective_date(LICENSING, "policy", "north-dakota") is None


def test_the_approval_line_a_policy_prints_is_its_version_as_printed():
    assert states.source_version(FUNDING, "policy", "north-dakota", "pdf") == "Approved Date: October 27, 2025"
    assert states.source_version(LICENSING, "policy", "north-dakota", "pdf") == "Approved Date: 4/28/2025 (Updated: 8/1/2025)"
    assert states.source_version(EQUIPMENT, "policy", "north-dakota", "pdf") == ""


def _notes(src, text=""):
    from src.ingest import conversion_notes
    return conversion_notes(src, "pdf", text or "x " * 40)


def test_a_plan_block_says_how_it_was_cut_and_that_the_guides_prompts_are_left_out():
    sl = {"section_start": "State Plan, Program Year 2026–2027\nNorth Dakota\nNarrative Descriptions – Plan Development and Consultation",
          "section_end_before": "State Plan, Program Year 2026–2027\nNorth Dakota\nNarrative Descriptions – Program Administration and Implementation"}
    notes = _notes({"doc_type": "perkins_plan", "jurisdiction": "north-dakota", "slice": sl, "id": "nd-perkins-plan-a",
                    "title": "Narrative Descriptions – Plan Development and Consultation"})
    assert "one 43-page PDF" in notes
    assert "the lines from the first printed 'State Plan, Program Year 2026–2027 North Dakota Narrative Descriptions – Plan Development" in notes
    assert "prompt wording" in notes and "left out" in notes
    assert "the Department's responses" in notes


def test_a_statute_slice_says_which_sections_it_holds_and_that_page_footers_are_kept():
    sl = {"section_start": "15-10-57. Unified", "section_end_before": "15-10-58. Workforce"}
    notes = _notes({"doc_type": "statute", "jurisdiction": "north-dakota", "slice": sl, "id": "nd-x", "title": "T"})
    assert "from the first printed '15-10-57. Unified' to the line before the first printed '15-10-58. Workforce'" in notes
    assert "Page No." in notes
    whole = _notes({"doc_type": "statute", "jurisdiction": "north-dakota", "id": "nd-y", "title": "T"})
    assert "from the first printed" not in whole and "Page No." in whole


def test_a_policy_has_no_note_beyond_the_shared_pdf_reading():
    assert "Page No." not in _notes({"doc_type": "policy", "jurisdiction": "north-dakota", "id": "nd-z", "title": "T"})


def version(text):
    return states.source_version(text, "procedure", "north-dakota", "pdf")


FOOTER = "North Dakota Department of Career and Technical Education         www.cte.nd.gov            5/22/2020        Page {}"


def test_a_procedure_that_prints_a_revision_date_has_it_as_printed():
    """The lines are as the snapshots of the Department's procedures print them (the build's reading of 2026-12-04)."""
    assert version("PROCEDURES GUIDE\n\n                                         Revised 11/5/2020\n\nThe North Dakota") == "Revised 11/5/2020"
    assert version("Fiscal Activity Schedule\n                                                   (Revised June 2026)\n") == "Revised June 2026"
    assert version("Emerging Technology Guidelines and Policies\n"
                   "                                        February 15, 2006/Revised June 23, 2026\n") == "February 15, 2006/Revised June 23, 2026"


def test_a_procedure_whose_pages_all_carry_the_same_footer_date_has_it_and_one_that_disagrees_has_none():
    same = "\n".join(["text", FOOTER.format(1), "more text", FOOTER.format(2)])
    assert version(same) == "5/22/2020"
    area = "        North Dakota Department of Career and Technical Education                   August 2025               Page 1\n"
    assert version(area) == "August 2025"
    assert version("\n".join([FOOTER.format(1), FOOTER.format(2).replace("5/22/2020", "6/1/2021")])) == ""


def test_a_procedure_that_prints_no_revision_date_has_none():
    assert version("Standards of Quality\n\nThe visit team reviews the program.\n") == ""
