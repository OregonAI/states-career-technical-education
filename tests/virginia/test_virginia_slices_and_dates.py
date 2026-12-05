"""Seams: the seed entries' slices applied to real Law-portal bytes through src.states.to_text, and the printed dates
read through src.states.effective_date and source_version. The fixtures are real bytes fetched 2026-12-04 from
.../chapter13.2/section22.1-253.13:1/ and :4/ and .../chapter29/section23.1-2904/; the slice markers are read from
_meta/sources/virginia.yml, so a marker moved there without its page fails here and not only in the gate."""
from pathlib import Path

import yaml

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "virginia"
SEED = {s["id"]: s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "virginia.yml").read_text())["sources"]}


def sliced(fixture, entry_id):
    src = SEED[entry_id]
    assert not src.get("stub")
    return states.to_text((FIX / fixture).read_bytes(), "html", "statute", jurisdiction="virginia",
                          host="law.lis.virginia.gov", slice_=src["slice"]).splitlines()


def test_standard_1_subdivision_d_11_is_one_line_under_the_sections_heading():
    lines = sliced("code-section-22.1-253.13-1.html", "va-code-22-1-253-13-1-notice")
    assert lines[0].startswith("§ 22.1-253.13:1. Standard 1.")
    assert lines[1] == ""
    assert lines[2].startswith("11. A plan to notify students and their parents of the availability of dual enrollment")
    assert "career and technical education programs, including internships" in lines[2]
    assert len(lines) == 3


def test_standard_4_subdivision_d_12_is_credit_for_industry_certifications_and_the_completer_definition():
    lines = sliced("code-section-22.1-253.13-4.html", "va-code-22-1-253-13-4-credit")
    assert lines[0].startswith("§ 22.1-253.13:4. Standard 4.")
    assert lines[2].startswith("12. Provide for the award of credit for passing scores on industry certifications")
    assert any(l.startswith('For the purposes of this subdivision, "career and technical education completer" means') for l in lines)
    assert lines[-1].startswith("b. Permit students completing career and technical education programs")
    assert "13. Provide for the waiver" not in "\n".join(lines)


def test_standard_4_subsection_e_1_is_the_career_and_technical_education_diploma_seal():
    lines = sliced("code-section-22.1-253.13-4.html", "va-code-22-1-253-13-4-seal")
    assert lines[2].startswith("E. In the exercise of its authority to recognize exemplary performance by providing for diploma seals:")
    assert lines[3].startswith("1. The Board shall develop criteria for recognizing exemplary performance in career and technical education")
    assert len(lines) == 4


def test_the_community_college_boards_duty_1_is_cut_from_its_other_duties():
    lines = sliced("code-section-23.1-2904.html", "va-code-23-1-2904")
    assert lines[0] == "§ 23.1-2904. State Board; duties."
    assert lines[2].startswith("In addition to the duties of governing boards of public institutions of higher education")
    assert lines[3].startswith("1. Be the state agency with primary responsibility for coordinating workforce training")
    assert len(lines) == 4


def test_a_rule_takes_the_newest_effective_date_its_historical_note_prints():
    text = (ROOT / "_meta" / "snapshots" / "va-8vac20-23-710.txt").read_text()
    assert states.effective_date(text, "rule", "virginia") == "2024-10-24"


def test_a_note_that_lists_a_later_amendment_gives_that_amendments_date():
    text = (ROOT / "_meta" / "snapshots" / "va-8vac20-23-270.txt").read_text()
    assert states.effective_date(text, "rule", "virginia") == "2024-10-25"


def test_a_whole_chapter_has_no_single_effective_date():
    text = (ROOT / "_meta" / "snapshots" / "va-8vac20-120.txt").read_text()
    assert states.effective_date(text, "rule", "virginia") is None


def test_a_statute_never_gets_an_effective_date():
    text = (ROOT / "_meta" / "snapshots" / "va-code-22-1-227-01.txt").read_text()
    assert states.effective_date(text, "statute", "virginia") is None


def test_the_guidelines_pdf_prints_the_date_the_board_adopted_it_and_that_is_its_source_version():
    text = (ROOT / "_meta" / "snapshots" / "va-acp-guidelines.txt").read_text()
    assert states.source_version(text, "procedure", "virginia", "pdf") == \
        "Adopted by the Virginia Board of Education on September 17, 2009"
    assert states.effective_date(text, "procedure", "virginia") is None


def test_a_rule_has_no_source_version():
    text = (ROOT / "_meta" / "snapshots" / "va-8vac20-23-710.txt").read_text()
    assert states.source_version(text, "rule", "virginia", "html") == ""
