"""Seam: src.states (to_text, check_identity, source_version, notes) for the Assignment Credential Manual, a knitted
HTML file whose tables are data widgets (JSON in <script> elements, filled in by script in a browser).
Fixture tests/fixtures/idaho/assignment-manual-excerpt.html is unchanged bytes cut from the file fetched 2026-11-19
through the corpus Fetcher: the head through </title>, the page's opening text, the Agriculture Small Engine Repair
section with its widget (the widget's <script> follows its <div>), the Endorsement Lookup section, and the closing tags."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "idaho"
PAGE = (FIX / "assignment-manual-excerpt.html").read_bytes()
SRC = {"id": "id-idcte-assignment-credential-manual", "jurisdiction": "idaho", "doc_type": "procedure",
       "format": "html", "citation": "Idaho CTE Assignment Credential Manual, school year 2026-2027",
       "title": "Idaho CTE Assignment Credential Manual"}


def manual(raw=PAGE):
    return states.to_text(raw, "html", "procedure", jurisdiction="idaho", host="cte.idaho.gov")


def test_the_manual_is_its_headings_paragraphs_and_the_tables_its_widgets_hold():
    lines = manual().splitlines()
    assert lines[:3] == ["Idaho CTE Assignment Credential Manual", "For school year 20262027", "Updated: 2026-06-23"]
    assert "• A numeric code (assignment code)" in lines
    i = lines.index("Agriculture Small Engine Repair")
    assert lines[i + 1] == "ClassLevel | AssignmentCode | AssignmentTitle | AssignmentDescription | AssignmentNote | Endorsements"
    row = lines[i + 2]
    assert row.startswith("Introductory | 184010 | Introduction to Agricultural Mechanics | Agriculture Mechanics/Equipment/Structures courses")
    assert row.endswith("| | 0108 CTE OS - Animal Health & Veterinary Sci (6-12); 0109 CTE OS - Ag Business Mgmt (6-12); "
                        "0110 CTE OS - Agricultural Production (6-12); 0114 CTE OS - Farm & Ranch Management (6-12); "
                        "0120 CTE OS - Agricultural Leadership and Communications (6-12); 0130 CTE OS - Agricultural Power "
                        "Machinery (6-12); 0131 CTE OS - Agriculture, Structural, and Mechanical Systems (6-12); "
                        "0150 CTE OS - Horticulture (6-12); 0161 CTE OS - Aquaculture (6-12); 0170 CTE OS - Forest Products (6-12); "
                        "0174 CTE OS - Natural Resource Management (6-12); 6236 CTE OS - Certified Welding (6-12); "
                        "6310 CTE OS - Small Engine Repair (6-12); 9921 CTE - Agriculture Science and Technology (6-12)")
    assert len([l for l in lines if l.startswith(("Introductory |", "Intermediate |", "Capstone |", "Work Based Learning |"))]) == 7


def test_scripts_styles_and_the_logo_are_not_text():
    text = manual()
    assert "function" not in text and "htmlwidget" not in text and "base64" not in text


def test_a_widget_whose_data_is_missing_is_refused():
    page = PAGE.replace(b'data-for="htmlwidget-c206a1360fae1ccc187e"', b'data-for="htmlwidget-other"')
    with pytest.raises(ValueError, match="htmlwidget-c206a1360fae1ccc187e"):
        manual(page)


def test_a_page_that_is_not_the_knitted_manual_is_refused():
    """Any other HTML page (an Idaho Code section page, a portal block, a firewall page) has a <body> and would be read
    whole, navigation and all: the reader wants the knitted page's own markers (the pandoc generator and a table widget)."""
    for other in ((FIX / "idc-33-1614.html").read_bytes(), (FIX / "perkins-block-c.html").read_bytes(),
                  b"<html><head><title>x</title></head><body><p>Access denied</p></body></html>"):
        with pytest.raises(ValueError, match="not the knitted Assignment Credential Manual|no <body>"):
            manual(other)
    with pytest.raises(ValueError, match="not the knitted Assignment Credential Manual"):
        manual(PAGE.replace(b'class="datatables html-widget', b'class="other html-widget'))


def test_a_page_with_no_body_is_refused():
    with pytest.raises(ValueError, match="no <body>"):
        manual(PAGE[:PAGE.index(b"<body")])


def test_the_manual_is_the_cited_instrument_when_it_prints_its_title_at_its_head():
    states.check_identity(SRC, manual(), "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "Idaho CTE Something Else"}, manual(), "html")


def test_the_manual_of_another_school_year_is_not_the_cited_edition():
    states.check_identity(SRC, manual(), "html")
    with pytest.raises(ValueError, match="2027-2028"):
        states.check_identity({**SRC, "citation": "Idaho CTE Assignment Credential Manual, school year 2027-2028"},
                              manual(), "html")


def test_the_notes_describe_the_widgets_and_what_was_not_read():
    note = states.hook("idaho", "notes")(SRC, "html", manual())
    assert "data widgets" in note and "' | '" in note and "Scripts, styles" in note


def test_the_manual_prints_its_update_date_as_its_version_and_no_effective_date():
    text = manual()
    assert states.source_version(text, "procedure", "idaho", "html") == "Updated: 2026-06-23"
    assert states.effective_date(text, "procedure", "idaho") is None
