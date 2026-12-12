"""Seam: src.states.to_text for Kentucky's Administrative Regulation pages (apps.legislature.ky.gov/law/kar/...).

The fixtures in tests/fixtures/kentucky are whole pages fetched through the corpus Fetcher on 2026-12-04:
705 KAR 4:081 (a short rule, flat sections), 705 KAR 4:041 (nested sections and an incorporation by reference)
and 780 KAR 2:140 (superscript ordinals). Expected lines are the printed text of those pages."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "kentucky"
R081 = (FIX / "kar-705-4-081.html").read_bytes()
R041 = (FIX / "kar-705-4-041.html").read_bytes()
R2140 = (FIX / "kar-780-2-140.html").read_bytes()
R231 = (FIX / "kar-705-4-231.html").read_bytes()
R3020 = (FIX / "kar-780-3-020.html").read_bytes()
R6100 = (FIX / "kar-780-6-100.html").read_bytes()
R3072 = (FIX / "kar-780-3-072.html").read_bytes()


def read(raw):
    return states.to_text(raw, "html", "rule", jurisdiction="kentucky", host="apps.legislature.ky.gov")


def test_a_rule_page_reads_as_its_citation_its_metadata_its_sections_and_its_history():
    lines = read(R081).splitlines()
    assert lines[0] == "705 KAR 4:081. FFA Leadership Training Center."
    assert lines[1] == "RELATES TO: KRS 151B.025, 156.029"
    assert lines[2] == "STATUTORY AUTHORITY: KRS 156.029, 156.070"
    assert lines[3].startswith("NECESSITY, FUNCTION, AND CONFORMITY: KRS 151B.025 retains with the State Board")
    assert lines[4].startswith("Section 1. The Kentucky FFA Leadership Training Center at Hardinsburg shall be operated")
    assert lines[-1] == ("HISTORY: (705 KAR 004:081. 20 Ky.R. 3390; eff. 8-4-1994; Crt eff. 11-16-2018; "
                         "Crt eff. 6-9-2025.)")


def test_nested_items_follow_their_section_in_source_order_and_the_incorporation_is_read():
    lines = read(R041).splitlines()
    i = lines.index("Section 2. Cooperative education shall meet the minimum requirements established in this section.")
    assert lines[i + 1] == ("(1) To participate in cooperative education, a student shall be at least sixteen (16) "
                            "years of age.")
    assert lines[i + 2].startswith("(a) A student who is under eighteen (18) shall secure a verification of age")
    assert "Section 5. Incorporation by Reference." in lines
    assert '(1) "Kentucky Work-Based Learning Manual", August 2023, is incorporated by reference.' in lines


def test_the_hidden_pre_engrossment_copy_and_the_site_furniture_are_not_read():
    text = read(R041)
    assert text.count("Section 2. Cooperative education shall meet the minimum requirements") == 1
    assert text.count("HISTORY:") == 1
    assert "Show Changes" not in text and "Download PDF" not in text and "Page Generated" not in text


def test_a_superscript_ordinal_is_read_inline():
    assert "between the eleventh (11th) and fifteenth (15th) instructional day" in read(R2140)


def test_a_page_that_is_not_a_regulation_is_refused():
    index = (FIX / "kar-705-004-index.html").read_bytes()
    with pytest.raises(ValueError, match="no regular-content block"):
        read(index)


def test_the_technical_amendment_line_the_page_prints_above_the_regulation_is_read_after_the_citation():
    lines = read(R041).splitlines()
    assert lines[0] == "705 KAR 4:041. Work-based learning program standards."
    assert lines[1] == "Technical Amendment: 8/23/2023"


def test_the_filing_addendum_under_the_history_is_read_as_one_line_per_item():
    lines = read(R231).splitlines()
    assert lines[-2] == "FILED WITH LRC: January 8, 2024"
    assert lines[-1].startswith("CONTACT PERSON: Todd G. Allen, General Counsel, Kentucky Department of Education")
    assert lines[-1].endswith("regcomments@education.ky.gov.")
    assert lines[-3].startswith("HISTORY: (20 Ky.R. 3391")


def test_the_signature_lines_the_hearing_notice_and_the_impact_analysis_the_page_prints_after_the_history_are_read():
    lines = read(R3020).splitlines()
    i = next(n for n, line in enumerate(lines) if line.startswith("HISTORY:"))
    assert lines[i + 1].startswith("This is to certify that the chief state school officer has reviewed and recommended")
    assert lines[i + 2] == "JASON E. GLASS, Ed.D., Commissioner & Chief Learner"
    assert lines[i + 3] == "LU YOUNG, Chairperson"
    assert lines[i + 4] == "APPROVED BY AGENCY: February 11, 2022"
    assert lines[i + 6].startswith("PUBLIC HEARING AND COMMENT PERIOD: A public hearing on this proposed administrative regulation")
    assert lines[i + 8] == "REGULATORY IMPACT ANALYSIS AND TIERING STATEMENT"
    assert lines[i + 9] == "Contact Person: Todd Allen"
    assert lines[i + 10] == "(1) Provide a brief summary of:"
    assert lines[i + 11].startswith("(a) What this administrative regulation does: This administrative regulation establishes "
                                    "the compensation plan for all certified and equivalent staff")


def test_a_section_the_page_leaves_unclosed_does_not_swallow_the_items_under_it():
    # 780 KAR 6:100 prints subsections (3) and (5) with an unclosed text span; their items (a) and (b) are lines of their own
    lines = read(R6100).splitlines()
    for number, item in (("(3)", "(a) If an appealing employee retains counsel subsequent to filing an appeal, the attorney "
                                  "shall file a written entry of appearance."),
                         ("(5)", "(a) Subpoena forms shall be available in the office of the secretary of the board and "
                                  "shall be issued by the secretary of the board.")):
        assert lines[lines.index(item) - 1] == number
    assert not any("(a)If" in line or "(a)Subpoena" in line or "(a)The" in line for line in lines)


def test_a_table_in_a_section_is_read_one_line_per_row_with_the_cells_joined_by_a_bar():
    lines = read(R3072).splitlines()
    i = lines.index("(a) Each full-time employee, except teachers and principals, shall accumulate annual leave at the "
                    "following rate:")
    assert lines[i + 1:i + 4] == ["Months of Service | Annual Leave Days", "0-59 months | 1 day per month",
                                  "60-119 months | 1 1/4 days per month"]
    assert lines[i + 6] == "240 months & over | 2 days per month"


def test_a_fragment_is_read_by_the_tree_reader_so_a_greater_than_sign_in_an_attribute_is_not_text():
    """#116 item 2: the fragment flattener is `html_reader`, not a tag-stripping regex (which ends a tag at the `>` inside
    an attribute value and keeps the rest of the tag as words)."""
    marked = R081.replace(b"The Kentucky FFA Leadership", b'The <a title="a>b">Kentucky</a> FFA Leadership')
    assert marked != R081
    assert read(marked) == read(R081)
