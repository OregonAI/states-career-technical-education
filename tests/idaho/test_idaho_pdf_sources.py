"""Seam: src.states (to_text for a sliced PDF, check_identity, effective_date, source_version) for Idaho's PDF
sources: the chapter PDF of Idaho Code, IDAPA chapters, Board policies, the Governor's order and the Division's guides.
Fixtures in tests/fixtures/idaho/ are unchanged excerpts of the text the shared reader (`pdf_to_text`) made from PDFs
fetched 2026-11-19 through the corpus Fetcher: `head-<id>.txt` is the first lines of the document; the two
`*-excerpt.txt` files are lines of the whole text; the line ranges are in `EXCERPTS` in test_idaho_identity_phrases.py,
which checks them against the committed snapshots. The slice cut is `src.states.idaho.slice_text`, which `to_text`
applies to the PDF's text."""
from pathlib import Path

import pytest

from src import states
from src.states import idaho

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "idaho"


def head(name):
    return (FIX / f"head-{name}.txt").read_text(encoding="utf-8")


RULE = (FIX / "idapa-08-02-02-excerpt.txt").read_text(encoding="utf-8")
POLICY = (FIX / "policy-iii-g-excerpt.txt").read_text(encoding="utf-8")
POLICY_Q = (FIX / "policy-iii-q-excerpt.txt").read_text(encoding="utf-8")
POLICY_Y = (FIX / "policy-iii-y-excerpt.txt").read_text(encoding="utf-8")
RULE_SLICE = {"section_start": "04. Career Technical Certification Requirements.",
              "section_end_before": "05. Postsecondary Specialist Certificate."}
POLICY_4 = {"section_start": "4. Career Technical Program Proposal Submission and Approval",
            "section_end_before": "5. Sunset Clause for Academic and Career Technical Program Approval"}
POLICY_8 = {"section_start": "8. Career Technical Program Reduction, Termination, Prioritization, and Inactivation",
            "section_end_before": "9. Program Exemption Process"}
POLICY_Q3 = {"section_start": "3. Career Technical Program Admission", "section_end_before": idaho.END_OF_PDF}
POLICY_Y2C = {"section_start": "c. Microcredentials", "section_end_before": "d. International Baccalaureate (IB)"}
POLICY_Y3D = {"section_start": "d. Microcredential Standards", "section_end_before": idaho.END_OF_PDF}


def src(id_, doc_type, citation, title, **kw):
    return {"id": id_, "jurisdiction": "idaho", "doc_type": doc_type, "format": "pdf", "citation": citation,
            "title": title, **kw}


# ---- slices ------------------------------------------------------------------------------

def test_a_rule_slice_runs_from_its_subsection_to_the_line_before_the_next_subsection():
    lines = idaho.slice_text(RULE, "rule", RULE_SLICE).splitlines()
    assert lines[0].split()[:4] == ["04.", "Career", "Technical", "Certification"]
    assert lines[-1].startswith("technical certificate are eligible to teach")
    assert not any("Postsecondary Specialist Certificate" in l for l in lines)


def test_a_policy_slice_runs_from_its_numbered_heading_to_the_line_before_the_next_heading():
    four = idaho.slice_text(POLICY, "policy", POLICY_4).splitlines()
    assert four[0] == "4. Career Technical Program Proposal Submission and Approval"
    assert four[-1] == "      request of IDCTE for Board approval."
    eight = idaho.slice_text(POLICY, "policy", POLICY_8).splitlines()
    assert eight[0].startswith("8. Career Technical Program Reduction")
    assert "9. Program Exemption Process" not in eight


def test_a_slice_may_run_to_the_end_of_the_pdf_when_its_section_is_the_last():
    three = idaho.slice_text(POLICY_Q, "policy", POLICY_Q3).splitlines()
    assert three[0] == "3. Career Technical Program Admission"
    assert three[-1].endswith("be clearly defined and published for each program.")
    y3d = idaho.slice_text(POLICY_Y, "policy", POLICY_Y3D).splitlines()
    assert y3d[0] == "   d. Microcredential Standards" and y3d[-1].endswith("degree.")
    y2c = idaho.slice_text(POLICY_Y, "policy", POLICY_Y2C).splitlines()
    assert y2c[0] == "   c.   Microcredentials" and not any("International Baccalaureate" in l for l in y2c)


def test_a_slice_whose_start_is_not_printed_once_is_refused():
    with pytest.raises(ValueError, match="printed 0 times"):
        idaho.slice_text(RULE, "rule", {**RULE_SLICE, "section_start": "09. Nothing."})
    with pytest.raises(ValueError, match="printed 2 times"):
        idaho.slice_text(POLICY + POLICY, "policy", POLICY_4)


def test_a_slice_whose_end_does_not_follow_is_refused():
    with pytest.raises(ValueError, match="does not follow"):
        idaho.slice_text(RULE, "rule", {**RULE_SLICE, "section_end_before": "07. Nothing."})


def test_a_rule_slice_must_sit_under_section_015_of_chapter_08_02_02():
    other = RULE.replace("015.      IDAHO EDUCATOR CREDENTIAL.", "014.      SOMETHING ELSE.")
    with pytest.raises(ValueError, match="015"):
        idaho.slice_text(other, "rule", RULE_SLICE)
    with pytest.raises(ValueError, match="08.02.02"):
        idaho.slice_text(RULE.replace("08.02.02", "08.02.03"), "rule", RULE_SLICE)


def test_a_policy_slice_must_be_from_a_subsection_this_state_cuts_from():
    with pytest.raises(ValueError, match="III.G, III.Q or III.Y"):
        idaho.slice_text(POLICY.replace("SUBSECTION: G.", "SUBSECTION: H."), "policy", POLICY_4)
    with pytest.raises(ValueError, match="III.G, III.Q or III.Y"):
        idaho.slice_text(POLICY_Q.replace("SUBSECTION: Q.", "SUBSECTION: R."), "policy", POLICY_Q3)


def test_a_pdf_slice_for_a_source_this_state_does_not_know_is_refused():
    with pytest.raises(ValueError, match="no PDF slice"):
        states.to_text(b"%PDF-1.4", "pdf", "procedure", jurisdiction="idaho", slice_=RULE_SLICE)


# ---- identity ---------------------------------------------------------------------------

CHAPTER = src("id-idc-33-22", "statute", "Idaho Code, Title 33, Chapter 22", "Chapter 22: Vocational Education -- Federal Aid")
R55 = src("id-idapa-55-01-04", "rule", "IDAPA 55.01.04",
          "55.01.04 – Rules Governing Idaho Quality Program Standards Incentive Grants and Agricultural Education Program Start-Up Grants")
RULE_15 = src("id-idapa-08-02-02-015-04", "rule", "IDAPA 08.02.02.015.04",
              "08.02.02.015.04 – Career Technical Certification Requirements (Rules Governing Uniformity)", slice=RULE_SLICE)
VII_A = src("id-sboe-policy-vii-a", "policy", "Idaho State Board of Education Governing Policies and Procedures, Section VII.A",
            "Governing Policies and Procedures, Section VII.A. General Policies and Definitions")
G4 = src("id-sboe-policy-iii-g-4", "policy", "Idaho State Board of Education Governing Policies and Procedures, Section III.G, section 4",
         "Governing Policies and Procedures, Section III.G. Postsecondary Program Review and Approval: Section 4, Career Technical Program Proposal Submission and Approval",
         slice=POLICY_4)
EO = src("id-eo-2026-05", "executive_order", "Executive Order No. 2026-05",
         "Executive Order No. 2026-05: Creation of the State Workforce PELL Coordinating Council")
Q3 = src("id-sboe-policy-iii-q-3", "policy", "Idaho State Board of Education Governing Policies and Procedures, Section III.Q, section 3",
         "Governing Policies and Procedures, Section III.Q. Admission Standards: Section 3, Career Technical Program Admission",
         slice=POLICY_Q3)
Y2C = src("id-sboe-policy-iii-y-2c", "policy", "Idaho State Board of Education Governing Policies and Procedures, Section III.Y, section 2(c)",
          "Governing Policies and Procedures, Section III.Y. Advanced Opportunities: Section 2(c), Microcredentials", slice=POLICY_Y2C)
Y3D = src("id-sboe-policy-iii-y-3d", "policy", "Idaho State Board of Education Governing Policies and Procedures, Section III.Y, section 3(d)",
          "Governing Policies and Procedures, Section III.Y. Advanced Opportunities: Section 3(d), Microcredential Standards", slice=POLICY_Y3D)
TAC = src("id-idcte-tac-guidance", "procedure",
          "Idaho Division of Career Technical Education, Technical Advisory Committee Guidance Document, effective July 1, 2026",
          "Technical Advisory Committee Guidance Document")
HANDBOOK = src("id-idcte-perkins-subrecipient-handbook", "procedure", "Perkins V Subrecipient Handbook, October 21, 2026",
               "Perkins V Subrecipient Handbook")
QUICK = src("id-idcte-state-grants-quick-sheet", "procedure", "IDCTE State Grants Quick Sheet, January 2026",
            "IDCTE State Grants - Quick Sheet", identity_text="IDCTE State Grants - Quick Sheet")
CERTS = src("id-idcte-approved-industry-certifications", "procedure",
            "Approved Industry Certifications (Idaho Division of Career Technical Education)", "Approved Industry Certifications")


QUICK_TEXT = (FIX / "quick-sheet-excerpt.txt").read_text(encoding="utf-8")


def ok(s, text):
    states.check_identity(s, text, "pdf")


def refused(s, text, match):
    with pytest.raises(ValueError, match=match):
        states.check_identity(s, text, "pdf")


def test_each_pdf_is_the_cited_instrument_when_it_prints_the_number_or_title_at_its_head():
    ok(CHAPTER, head("idc-33-22"))
    ok(R55, head("idapa-55-01-04"))
    ok(VII_A, head("sboe-policy-vii-a"))
    ok(EO, head("eo-2026-05"))
    ok(TAC, head("idcte-tac-guidance"))
    ok(HANDBOOK, head("idcte-perkins-subrecipient-handbook"))
    ok(QUICK, QUICK_TEXT)
    ok(CERTS, head("idcte-approved-industry-certifications"))
    ok(Q3, idaho.slice_text(POLICY_Q, "policy", POLICY_Q3))
    ok(Y2C, idaho.slice_text(POLICY_Y, "policy", POLICY_Y2C))
    ok(Y3D, idaho.slice_text(POLICY_Y, "policy", POLICY_Y3D))
    ok(RULE_15, idaho.slice_text(RULE, "rule", RULE_SLICE))
    ok(G4, idaho.slice_text(POLICY, "policy", POLICY_4))


def test_the_chapter_pdf_of_another_chapter_is_refused():
    refused({**CHAPTER, "citation": "Idaho Code, Title 33, Chapter 23", "title": "Chapter 23: Vocational Education -- Federal Aid"},
            head("idc-33-22"), "not Idaho Code, Title 33, Chapter 23")


def test_a_rule_chapter_that_prints_another_number_is_refused():
    refused({**R55, "citation": "IDAPA 55.01.03"}, head("idapa-55-01-04"), "not IDAPA 55.01.03")


def test_a_policy_for_another_subsection_is_refused():
    refused({**VII_A, "title": "Governing Policies and Procedures, Section VII.B. Program Delivery",
             "citation": "Idaho State Board of Education Governing Policies and Procedures, Section VII.B"},
            head("sboe-policy-vii-a"), "not Idaho State Board of Education Governing Policies and Procedures, Section VII.B")


def test_a_policy_slice_for_another_section_is_refused():
    eight = idaho.slice_text(POLICY, "policy", POLICY_8)
    refused(G4, eight, "not Idaho State Board of Education Governing Policies and Procedures, Section III.G, section 4")


def test_a_rule_slice_for_another_subsection_is_refused():
    refused({**RULE_15, "citation": "IDAPA 08.02.02.015.05"}, idaho.slice_text(RULE, "rule", RULE_SLICE), "015.05")


def test_an_order_for_another_number_is_refused():
    refused({**EO, "citation": "Executive Order No. 2026-06", "title": EO["title"].replace("2026-05", "2026-06")},
            head("eo-2026-05"), "not Executive Order No. 2026-06")


def test_a_policy_slice_for_another_paragraph_of_iii_y_is_refused():
    refused(Y3D, idaho.slice_text(POLICY_Y, "policy", POLICY_Y2C), "not Idaho State Board of Education Governing Policies")
    refused({**Q3, "citation": Q3["citation"].replace("III.Q", "III.Y")}, idaho.slice_text(POLICY_Q, "policy", POLICY_Q3), "III.Y")


# ---- the edition a citation names ------------------------------------------------------------

def test_a_citation_that_names_a_date_is_the_edition_the_text_prints_at_its_head():
    refused({**TAC, "citation": TAC["citation"].replace("July 1, 2026", "July 1, 2024")}, head("idcte-tac-guidance"), "July 1, 2024")
    refused({**HANDBOOK, "citation": "Perkins V Subrecipient Handbook, October 21, 2024"},
            head("idcte-perkins-subrecipient-handbook"), "October 21, 2024")
    refused({**QUICK, "citation": "IDCTE State Grants Quick Sheet, January 2024"}, QUICK_TEXT, "January 2024")
    # the printed date is taken from the first lines, not from prose further down
    refused(HANDBOOK, "Perkins V Subrecipient Handbook\n" + "x\n" * 90 + "OCTOBER 21, 2026\n", "October 21, 2026")


def test_a_citation_with_no_date_has_no_edition_to_check():
    ok(CERTS, head("idcte-approved-industry-certifications"))


def test_the_certifications_guide_is_the_cited_instrument_though_its_title_wraps_over_two_lines():
    refused({**CERTS, "title": "Approved Industry Credentials"}, head("idcte-approved-industry-certifications"), "not the cited instrument")


def test_a_guide_whose_title_is_printed_only_deep_in_the_text_is_refused():
    refused(TAC, "x\n" * 30 + "Technical Advisory Committee Guidance Document\n", "not the cited instrument")


# ---- dates ------------------------------------------------------------------------------

def test_a_policy_prints_its_month_as_its_version_and_no_effective_date():
    for name, want in (("sboe-policy-vii-a", "August 2026"), ("sboe-policy-vii-d", "October 2024")):
        text = head(name)
        assert states.source_version(text, "policy", "idaho", "pdf") == want
        assert states.effective_date(text, "policy", "idaho") is None


def test_a_policy_slice_prints_the_months_of_its_own_running_header_as_its_version():
    """A slice starts below the policy's heading, but the page header inside it prints the month on every page (the
    committed text of the two III.G slices, whose headers are at their lines 44 and 96, and 17)."""
    snap = FIX.parent.parent.parent / "_meta" / "snapshots"
    four = (snap / "id-sboe-policy-iii-g-4.txt").read_text(encoding="utf-8")
    eight = (snap / "id-sboe-policy-iii-g-8.txt").read_text(encoding="utf-8")
    assert states.source_version(four, "policy", "idaho", "pdf") == "August 2025"
    assert states.source_version(eight, "policy", "idaho", "pdf") == "August 2025"
    # a slice that prints no running header prints no month; two different months are not one version
    assert states.source_version(idaho.slice_text(POLICY_Y, "policy", POLICY_Y3D), "policy", "idaho", "pdf") == ""
    mixed = four + "SUBSECTION: G. Postsecondary Program Review and Approval    May 2026\n"
    assert states.source_version(mixed, "policy", "idaho", "pdf") == ""


def test_a_sheet_that_prints_its_month_alone_on_a_line_and_a_list_that_prints_its_update_date_have_that_version():
    assert states.source_version(QUICK_TEXT, "procedure", "idaho", "pdf") == "January 2026"
    certs = (FIX / "certifications-excerpt.txt").read_text(encoding="utf-8")
    assert states.source_version(certs, "procedure", "idaho", "pdf") == "Updated 10/22/2026"
    assert states.source_version(certs + "IDCTE Approved Industry Certifications | Updated 9/1/2026   Page |3\n",
                                 "procedure", "idaho", "pdf") == ""


def test_a_guide_that_labels_its_effective_date_in_its_first_lines_has_one():
    assert states.effective_date(head("idcte-tac-guidance"), "procedure", "idaho") == "2026-07-01"


def test_an_effective_label_deep_in_the_text_is_prose_not_the_documents_date():
    text = "Title\n" * 30 + "Effective: July 1, 2030\n"
    assert states.effective_date(text, "procedure", "idaho") is None


def test_a_handbook_prints_its_cover_date_as_its_version():
    assert states.source_version(head("idcte-perkins-subrecipient-handbook"), "procedure", "idaho", "pdf") == "October 21, 2026"


# ---- notes ------------------------------------------------------------------------------

def test_the_notes_of_a_slice_say_where_it_starts_and_stops_and_the_statute_note_says_how_tables_read():
    extra = states.hook("idaho", "extra_notes")
    rule = extra(RULE_15, "pdf", idaho.slice_text(RULE, "rule", RULE_SLICE), None, "")
    assert "04. Career Technical Certification Requirements." in rule and "05. Postsecondary Specialist Certificate." in rule
    assert "rest of the PDF is not here" in rule
    last = extra(Q3, "pdf", idaho.slice_text(POLICY_Q, "policy", POLICY_Q3), None, "")
    assert "3. Career Technical Program Admission" in last and "to the end of the PDF" in last
    assert extra(CHAPTER, "pdf", head("idc-33-22"), None, "") == ""
    statute = states.hook("idaho", "notes")({"doc_type": "statute"}, "html", "")
    assert "table cell" in statute
