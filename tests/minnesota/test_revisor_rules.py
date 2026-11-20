"""Seam: src.states.to_text, check_identity, effective_date and source_version for the Revisor's rule pages. Fixtures are
real bytes fetched 2026-11-19: the whole page region of https://www.revisor.mn.gov/rules/8710.0325/ (a single part) and the
start of https://www.revisor.mn.gov/rules/3505/full (the chapter heading, its table of parts, and part 3505.1000)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "minnesota"
PART = (FIX / "rule-8710-0325.html").read_bytes()
CHAPTER = (FIX / "rule-3505-excerpt.html").read_bytes()
INDEX = (FIX / "rule-3505-index.html").read_bytes()   # https://www.revisor.mn.gov/rules/3505/, the table of parts only

PART_SRC = {"id": "mn-rule-8710-0325", "jurisdiction": "minnesota", "doc_type": "rule", "citation": "Minn. R. 8710.0325",
            "title": "8710.0325 SHORT-CALL SUBSTITUTE LICENSE",
            "identity_text": "8710.0325 SHORT-CALL SUBSTITUTE LICENSE."}
CHAPTER_SRC = {"id": "mn-rule-3505", "jurisdiction": "minnesota", "doc_type": "rule", "citation": "Minn. R. chapter 3505",
               "title": "CHAPTER 3505, SECONDARY VOCATIONAL EDUCATION",
               "identity_text": "CHAPTER 3505, SECONDARY VOCATIONAL EDUCATION"}


def rule(raw):
    return states.to_text(raw, "html", "rule", jurisdiction="minnesota", host="www.revisor.mn.gov")


def test_a_part_is_its_heading_subparts_items_and_the_authority_history_and_publication_lines():
    lines = rule(PART).splitlines()
    assert lines[:3] == ["Minnesota Administrative Rules", "8710.0325 SHORT-CALL SUBSTITUTE LICENSE.",
                         lines[2]]
    assert lines[2].startswith("Subpart 1. ")
    assert any(l.startswith("Subp. 2. ") for l in lines)
    assert any(l.startswith("A. ") for l in lines)
    assert lines[-3].startswith("Statutory Authority: MS s ")
    assert lines[-2] == "History: 43 SR 463; 47 SR 986"
    assert lines[-1] == "Published Electronically: August 31, 2023"


def test_a_part_prints_no_effective_date_and_its_publication_date_is_its_version():
    text = rule(PART)
    assert states.effective_date(text, "rule", "minnesota") is None
    assert states.source_version(text, "rule", "minnesota", "html") == "Published Electronically: August 31, 2023"


def test_a_chapter_has_its_table_of_parts_as_rows_and_one_publication_line_per_part_so_no_single_version():
    text = rule(CHAPTER)
    lines = text.splitlines()
    assert lines[:4] == ["Minnesota Administrative Rules", "CHAPTER 3505, SECONDARY VOCATIONAL EDUCATION",
                         "DEPARTMENT OF EDUCATION", "Table of Parts"]
    assert "3505.0200 | [Repealed, 12 SR 2746]" in lines
    assert "3505.1000 | DEFINITIONS." in lines
    assert any(l.startswith("3505.1000 DEFINITIONS.") for l in lines)
    assert states.source_version(text, "rule", "minnesota", "html") == ""


def test_the_part_and_the_chapter_are_accepted_as_themselves():
    states.check_identity(PART_SRC, rule(PART), "html")
    states.check_identity(CHAPTER_SRC, rule(CHAPTER), "html")


def test_a_part_is_not_accepted_as_another_part_or_as_the_chapter_and_a_chapter_is_not_a_part():
    other = {**PART_SRC, "citation": "Minn. R. 8710.0320", "identity_text": "8710.0320 OUT-OF-FIELD PERMISSION."}
    for src, text in ((other, rule(PART)), (CHAPTER_SRC, rule(PART)), (PART_SRC, rule(CHAPTER))):
        with pytest.raises(ValueError, match="not the cited instrument"):
            states.check_identity(src, text, "html")


def test_a_statute_page_is_not_a_rule():
    statute = states.to_text((FIX / "stat-136f-37.html").read_bytes(), "html", "statute", jurisdiction="minnesota",
                             host="www.revisor.mn.gov")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(PART_SRC, statute, "html")


def test_the_chapters_table_of_parts_is_not_the_chapter():
    """The Revisor's chapter index prints the same two heading lines as the whole chapter (/full) but holds no
    part text: it must not be committed as Minn. R. chapter 3505 (a lost '/full' in the seed URL would do it)."""
    index = rule(INDEX)
    assert index.splitlines()[:2] == ["Minnesota Administrative Rules", "CHAPTER 3505, SECONDARY VOCATIONAL EDUCATION"]
    assert "Published Electronically" not in index
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(CHAPTER_SRC, index, "html")


def test_a_chapter_is_not_accepted_as_another_chapter():
    other = {**CHAPTER_SRC, "citation": "Minn. R. chapter 3517"}
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(other, rule(CHAPTER), "html")


def test_a_part_whose_citation_disagrees_with_its_heading_is_refused():
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**PART_SRC, "citation": "Minn. R. 8710.0320"}, rule(PART), "html")


@pytest.mark.parametrize("src, raw", [(PART_SRC, PART), (CHAPTER_SRC, CHAPTER)])
def test_a_rule_page_whose_first_line_is_not_the_rule_heading_is_refused(src, raw):
    _, _, rest = rule(raw).partition("\n")
    with pytest.raises(ValueError, match="first line"):
        states.check_identity(src, "2026 Minnesota Statutes\n" + rest, "html")
