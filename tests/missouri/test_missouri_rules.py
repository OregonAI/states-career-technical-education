"""Seam: src.states.to_text for a rule of the Secretary of State's Code of State Regulations, cut from a chapter PDF
(5 CSR 20-200 and 20-400, two printed columns). The chapters are the held snapshots `_meta/snapshots/mo-5-csr-20-200-160.pdf`
and `mo-5-csr-20-400-660.pdf`. Each expected first and last line below was read off the rendered page (`pdftoppm -r 90`),
not taken from the reader."""
from pathlib import Path

import pytest

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
SNAP = ROOT / "_meta" / "snapshots"
C200 = (SNAP / "mo-5-csr-20-200-160.pdf").read_bytes()
C400 = (SNAP / "mo-5-csr-20-400-660.pdf").read_bytes()


def rule(raw, start, end):
    return states.to_text(raw, "pdf", "rule", jurisdiction="missouri", slice_={"section_start": start, "section_end_before": end},
                          host="www.sos.mo.gov")


H = "5 CSR 20-200.{} {}"
R160 = ("5 CSR 20-200.160 State Plan for Career Education", "5 CSR 20-200.170 Implementation of Vocational Educational\nPrograms")
R170 = (R160[1], "5 CSR 20-200.180 Area Career Center Service Regions")
R180 = (R170[1], "5 CSR 20-200.190 Vocational-Technical Education\nEnhancement Grant Award Program")
R190 = (R180[1], "5 CSR 20-200.200 Flag Etiquette")
R280 = ("5 CSR 20-200.280 Private School Agriculture Programs", "5 CSR 20-200.290 Physical Fitness Challenge/Assessment")


def test_a_rule_that_crosses_a_page_runs_from_its_heading_to_the_end_of_its_history_note_in_reading_order():
    text = rule(C200, *R160)
    lines = text.splitlines()
    assert lines[0] == "5 CSR 20-200.160 State Plan for Career Education"
    assert lines[-2:] == ["*Original authority: 161.092, RSMo 1963, amended 1973, 2002, 2003 and 178.430,", "RSMo 1963."]
    i = lines.index("legislation and subsequent amendments enacted by the United")        # left column of page 3
    j = lines.index("the United States Department of Education. It serves as a guide")              # right column of page 3
    k = lines.index("effective Feb. 26, 1995. Amended: Filed Oct. 29, 1999, effective Jan.")        # left column of page 4
    assert i < j < k
    assert "Op. Atty. Gen." not in text and "5 CSR 20-200.170" not in text.replace("Moved to 5 CSR 20-200.170", "")


def test_the_running_header_and_footer_of_a_page_the_rule_crosses_stay_where_the_page_prints_them():
    lines = rule(C200, *R160).splitlines()
    foot = [n for n, l in enumerate(lines) if "CODE OF STATE REGULATIONS" in l]
    assert len(foot) == 1 and lines[foot[0] + 1] == "Secretary of State"
    assert "(10/31/24)" in lines[foot[0]] and lines[foot[0] + 2].startswith("DIVISION 20")


def test_a_rule_that_ends_at_the_foot_of_a_column_ends_at_its_note_not_at_the_annotation_in_the_next_column():
    lines = rule(C200, *R170).splitlines()
    assert lines[0] == "5 CSR 20-200.170 Implementation of Vocational Educational"
    assert lines[1] == "Programs"
    assert lines[-1] == "*Original authority: 178.430, RSMo 1963."


def test_a_rule_whose_next_heading_is_on_the_same_page_ends_at_its_note():
    lines = rule(C200, *R180).splitlines()
    assert lines[-3:] == ["*Original authority: 161.092, RSMo 1963, amended 1973, 2002, 2003, 2013, 2014;",
                          "178.510, RSMo 1963; and 178.530, RSMo 1963, amended 1977, 1991, 1995, 2012, 2013,", "2019."]
    lines = rule(C200, *R190).splitlines()
    assert lines[0].split() == "5 CSR 20-200.190 Vocational-Technical Education".split()          # the heading is justified: its gaps are print's
    assert lines[1] == "Enhancement Grant Award Program"
    assert lines[-2:] == ["*Original authority: 161.092, RSMo 1963, amended 1973; and 178.585, RSMo 1993,", "amended 1995."]


def test_a_rule_that_starts_at_the_foot_of_one_page_and_ends_on_the_next_is_whole():
    lines = rule(C200, *R280).splitlines()
    assert lines[0] == "5 CSR 20-200.280 Private School Agriculture Programs"
    assert lines[-2:] == ["*Original authority: 161.092, RSMo 1963, amended 1973, 2002, 2003 and 178.530,",
                          "RSMo 1963, amended 1977, 1991, 1995, 2012."]
    assert sum("CODE OF STATE REGULATIONS" in l for l in lines) == 1


# ---- refusals ----------------------------------------------------------------------------------------------------------------

def test_a_rule_with_a_page_the_columns_rule_refuses_is_refused_naming_the_page_and_the_condition():
    """Flag Etiquette (200.200) runs over pages 7 to 9, a full-width table of flag codes: no gutter."""
    with pytest.raises(ValueError) as e:
        rule(C200, "5 CSR 20-200.200 Flag Etiquette", "5 CSR 20-200.210 Student Assessment")
    assert "page 7" in str(e.value) and "[gutter]" in str(e.value)


def test_a_heading_that_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="not printed"):
        rule(C200, "5 CSR 20-200.999 Nothing", R160[1])


def test_a_next_heading_that_is_not_printed_after_the_rule_is_refused():
    with pytest.raises(ValueError, match="not printed after"):
        rule(C200, R160[0], "5 CSR 20-200.999 Nothing")


def test_a_chapter_file_whose_pages_are_cut_off_before_the_end_of_the_note_is_refused(tmp_path):
    """Page 3 alone holds the start of 5 CSR 20-200.160 and no next heading after it."""
    one = (ROOT / "tests" / "fixtures" / "pdf-pages" / "mo-csr-200-page-3.pdf").read_bytes()
    with pytest.raises(ValueError):
        rule(one, *R160)


# ---- version facts and identity ----------------------------------------------------------------------------------------------
R660 = ("5 CSR 20-400.660 Certification Requirements for Career\nEducation (Secondary) 7-12 Certificates",
        "5 CSR 20-400.670 Certification Requirements for Career\nEducation (Adult) Certificate")
R670 = (R660[1], "5 CSR 20-400.680 Certification Requirements for Career\nEducation (Secondary/Adult) Certificates")
R680 = (R670[1], "5 CSR 20-400.690 Certification Requirements for Career\nContinuous Career Education Certificate")
R690 = (R680[1], "5 CSR 20-400.700 Certification Requirements for Adult\nEducation and Literacy")

# (chapter, markers, effective date = the last `effective` date of the history note as printed, the page date line the cut holds)
NINE = {
    "mo-5-csr-20-200-160": (C200, R160, "2011-08-16", "10/31/24"),     # Moved to 5 CSR 20-200.160, effective Aug. 16, 2011.
    "mo-5-csr-20-200-170": (C200, R170, "2011-08-16", ""),             # Moved to 5 CSR 20-200.170, effective Aug. 16, 2011.; one column of page 4: its footer is below the cut
    "mo-5-csr-20-200-180": (C200, R180, "2024-11-30", "10/31/24"),     # Amended: Filed May 15, 2024, effective Nov. 30, 2024.
    "mo-5-csr-20-200-190": (C200, R190, "2011-08-16", "10/31/24"),     # Moved to 5 CSR 20-200.190, effective Aug. 16, 2011.
    "mo-5-csr-20-200-280": (C200, R280, "2013-05-30", "11/30/23"),     # Original rule filed Oct. 25, 2012, effective May 30, 2013.
    "mo-5-csr-20-400-660": (C400, R660, "2024-11-30", "4/30/26"),      # Amended: Filed May 15, 2024, effective Nov. 30, 2024.
    "mo-5-csr-20-400-670": (C400, R670, "2024-11-30", "4/30/26"),
    "mo-5-csr-20-400-680": (C400, R680, "2014-05-30", ""),             # Original rule filed Oct. 29, 2013, effective May 30, 2014.; its page's date line is below the cut
    "mo-5-csr-20-400-690": (C400, R690, "2014-05-30", "4/30/26"),
}


@pytest.mark.parametrize("sid", NINE)
def test_the_effective_date_is_the_last_one_the_history_note_prints_and_the_version_is_the_page_date_line(sid):
    raw, (start, end), effective, version = NINE[sid]
    text = rule(raw, start, end)
    assert states.effective_date(text, "rule", "missouri") == effective
    assert states.source_version(text, "rule", "missouri", "pdf") == version


def test_effective_dates_are_not_guessed_when_the_note_prints_them_out_of_order():
    out_of_order = "5 CSR 20-200.999 X\n\nAUTHORITY: section 1, RSMo. Original rule filed Aug. 1, 2011, effective Aug. 16, 2011.\nAmended: Filed Jan. 2, 2005, effective Feb. 1, 2005.\n\n*Original authority: 1, RSMo 1963.\n"
    assert states.effective_date(out_of_order, "rule", "missouri") is None


def seed(sid, title, citation, text):
    return {"id": sid, "title": title, "citation": citation, "doc_type": "rule", "jurisdiction": "missouri", "format": "pdf",
            "slice": {"section_start": "x", "section_end_before": "y"}}


def test_the_identity_check_wants_the_cited_heading_an_authority_paragraph_and_the_original_authority_note():
    text = rule(C200, *R180)
    src = seed("mo-5-csr-20-200-180", "Area Career Center Service Regions", "5 CSR 20-200.180", text)
    states.check_identity(src, text)
    for bad_title in ("Area Career Centres", "Private School Agriculture Programs"):
        with pytest.raises(ValueError, match="heading"):
            states.check_identity({**src, "title": bad_title}, text)
    with pytest.raises(ValueError, match="heading"):
        states.check_identity({**src, "citation": "5 CSR 20-200.190"}, text)
    with pytest.raises(ValueError, match="AUTHORITY"):
        states.check_identity(src, text.replace("AUTHORITY:", "AUTHOR:"))
    with pytest.raises(ValueError, match="Original authority"):
        states.check_identity(src, text[:text.index("*Original authority:")])


@pytest.mark.parametrize("sid", NINE)
def test_every_one_of_the_nine_cut_texts_is_the_cited_rule(sid):
    """The seed entry's own citation and title against the text it cuts; the layout prints no gap before `*Original authority:` in
    some rules (400.690), which is still a paragraph of its own."""
    import yaml
    seed_ = {e["id"]: e for e in yaml.safe_load((ROOT / "_meta" / "sources" / "missouri.yml").read_text())["sources"]}[sid]
    raw, (start, end), _, _ = NINE[sid]
    assert seed_["slice"] == {"section_start": start, "section_end_before": end}
    text = rule(raw, start, end)
    states.check_identity(seed_, text, "pdf")
