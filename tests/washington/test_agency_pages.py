"""Seam: src.states (to_text, check_identity, source_version, effective_date) for the non-Legislature web pages: the
SBCTC Policy Manual chapter page, the DOL WIOA State Plan Portal's Perkins block nodes and OSPI's CTE pages.
Fixtures in tests/fixtures/washington/ are whole lines of the committed snapshots (fetched 2026-11-19):
sbctc-chapter-4-excerpt.html from wa-sbctc-policy-4-20-10.html (title, the opening of the accordion, the 4.20 and
4.40 items, the heading of 4.50, `</main>`), dol-perkins-block-a-excerpt.html from wa-perkins-plan-ii-a.html (title
and the page's main element), ospi-course-equivalencies-excerpt.html from wa-ospi-statewide-course-equivalencies.html
(title, the heading, body and the first rows of the table, the last rows and `</main>`), ospi-cte-approval-excerpt.html
from wa-ospi-cte-approval.html (the heading, the newsletter link, the callout, `</main>` and the first line of the footer)."""
from pathlib import Path

import pytest

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "washington"
SBCTC = (FIX / "sbctc-chapter-4-excerpt.html").read_bytes()
DOL = (FIX / "dol-perkins-block-a-excerpt.html").read_bytes()
OSPI = (FIX / "ospi-course-equivalencies-excerpt.html").read_bytes()
OSPI_APPROVAL = (FIX / "ospi-cte-approval-excerpt.html").read_bytes()


def text(raw, doc_type, slice_=None, host=""):
    return states.to_text(raw, "html", doc_type, jurisdiction="washington", slice_=slice_, host=host)


# ---- SBCTC Policy Manual ------------------------------------------------------------------------

S40 = {"section_start": "4.40 Professional-Technical Programs", "section_end_before": "4.50 Basic Education for Adults"}
S4201 = {"section_start": "4.20.10 Professional-technical certificates and degrees",
         "section_end_before": "4.20.20 Direct transfer agreement degrees"}


def sbctc(sl):
    return text(SBCTC, "policy", sl, "www.sbctc.edu")


def test_a_policy_slice_runs_from_its_heading_to_the_line_before_the_next_heading():
    lines = sbctc(S40).splitlines()
    assert lines[0] == "4.40 Professional-Technical Programs"
    assert lines[1].startswith("All professional-technical degree and certificate programs must be approved by the")
    assert "4.40.10 Centers of Excellence" in lines
    assert "4.50 Basic Education for Adults" not in lines


def test_a_list_item_is_one_line_and_a_table_row_is_one_line_with_cells_joined_by_a_bar():
    lines = sbctc(S40).splitlines()
    assert any(l.startswith("1. Sets rules/procedures/guidelines, developed in cooperation with the college system,") for l in lines)
    assert "Action | Description | Revision Date" in lines


def test_a_policy_slice_whose_heading_is_not_on_the_page_is_refused():
    with pytest.raises(ValueError, match="4.99"):
        sbctc({"section_start": "4.99 Nothing", "section_end_before": "4.50 Basic Education for Adults"})
    with pytest.raises(ValueError, match="4.99"):
        sbctc({"section_start": S40["section_start"], "section_end_before": "4.99 Nothing"})


def test_a_policy_page_without_the_accordion_is_refused():
    with pytest.raises(ValueError, match="accordion"):
        text(b"<html><body><main>x</main></body></html>", "policy", S40, "www.sbctc.edu")


POLICY = {"id": "wa-sbctc-policy-4-40", "jurisdiction": "washington", "doc_type": "policy", "format": "html",
          "citation": "SBCTC Policy Manual 4.40 to 4.40.30", "slice": S40,
          "title": "SBCTC Policy Manual: 4.40 Professional-Technical Programs (4.40.10 Centers of Excellence; "
                   "4.40.20 Advisory Committees for Professional-Technical programs; 4.40.30 Apprenticeship Programs)"}


def test_a_policy_slice_is_the_cited_policy_when_its_headings_are_the_seed_titles():
    states.check_identity(POLICY, sbctc(S40), "html")


def test_a_policy_slice_cut_from_another_policy_is_not_the_cited_instrument():
    with pytest.raises(ValueError, match="not SBCTC Policy Manual 4.40"):
        states.check_identity(POLICY, sbctc(S4201), "html")
    with pytest.raises(ValueError, match="not SBCTC Policy Manual 4.40"):
        states.check_identity({**POLICY, "title": POLICY["title"].replace("4.40.30 Apprenticeship Programs", "4.40.30 Other")},
                              sbctc(S40), "html")


def test_a_policy_with_a_citation_this_state_does_not_read_is_left_to_the_shared_check():
    assert states.hook("washington", "check_identity")({**POLICY, "citation": "Policy 4"}, "x\n", "page") is False


def test_a_policy_slice_prints_no_effective_date_or_version():
    assert states.effective_date(sbctc(S40), "policy", "washington") is None
    assert states.source_version(sbctc(S40), "policy", "washington", "html") == ""


# ---- DOL WIOA State Plan Portal -----------------------------------------------------------------

PLAN = {"id": "wa-perkins-plan-ii-a", "jurisdiction": "washington", "doc_type": "perkins_plan", "format": "html",
        "citation": "Washington WIOA Combined State Plan, PYs 2026-2027 (Mod), Perkins Career and Technical Education Program, narrative a.",
        "title": "Washington PYs 2026-2027 (Mod): Perkins Career and Technical Education Program, a. Plan Development and Consultation"}


def dol(raw=DOL):
    return text(raw, "perkins_plan", None, "wioaplans.dol.gov")


def test_a_plan_block_is_the_portal_title_the_narrative_label_and_the_states_answer():
    lines = dol().splitlines()
    assert lines[0] == ("Washington PYs 2026-2027 (Mod) - Perkins Career and Technical Education Program - "
                        "Plan Development and Consultation - 1facf6fa-9b3d-4835-a267-5b14451f37ee")
    assert lines[1] == "Narrative: a."
    assert lines[2] == "Introduction"
    assert lines[3].startswith("The Washington state Perkins plan uses an industry-informed, universally focused approach")


def test_a_plan_block_leaves_out_the_portals_prompt_the_navigation_and_the_footer():
    t = dol()
    assert "(c) PLAN DEVELOPMENT" not in t          # the federal prompt, a separate element of the page
    assert "Section 122(c)(1) of Perkins V" not in t
    assert "View corresponding narrative" not in t
    assert "Current Narrative" not in t
    assert "Navigate sections" not in t and "Next" not in t.splitlines()
    assert t.rstrip().splitlines()[-1].startswith("For the 2026/2027 State Plan submission, Washington puts forward")


def test_a_list_item_is_one_line_in_source_order():
    lines = dol().splitlines()
    assert "- The Washington state agencies entrusted with administering the Perkins plan are committed to the following values, which prioritize equity and access for individuals served by Perkins:" in lines
    assert "- Using quantitative and qualitative data to inform decisions," in lines      # a bullet the browser draws


def test_a_block_with_an_empty_answer_is_refused():
    empty = DOL.replace(b'plan-answer__value--not-empty">', b'plan-answer__value">Narrative not saved yet.</div><div hidden>', 1)
    with pytest.raises(ValueError, match="no answer"):
        dol(empty)


def test_a_page_with_no_answer_element_is_refused():
    with pytest.raises(ValueError, match="no answer"):
        dol(b"<html><head><title>x - y - z</title></head><body>none</body></html>")


def test_a_plan_block_passes_identity_when_title_block_and_letter_are_printed():
    states.check_identity(PLAN, dol(), "html")


def test_a_plan_block_of_another_block_or_year_is_not_the_cited_instrument():
    with pytest.raises(ValueError, match="not the cited"):
        states.check_identity({**PLAN, "title": PLAN["title"].replace("a. Plan Development and Consultation",
                                                                      "b. Program Administration and Implementation")}, dol(), "html")
    with pytest.raises(ValueError, match="not the cited"):
        states.check_identity({**PLAN, "title": PLAN["title"].replace("2026-2027", "2024-2027")}, dol(), "html")
    with pytest.raises(ValueError, match="not the cited"):
        states.check_identity({**PLAN, "title": PLAN["title"].replace(", a. ", ", c. ")}, dol(), "html")


def test_a_plan_block_prints_its_plan_name_as_the_source_version_and_no_effective_date():
    assert states.source_version(dol(), "perkins_plan", "washington", "html") == "PYs 2026-2027 (Mod)"
    assert states.effective_date(dol(), "perkins_plan", "washington") is None


# ---- OSPI -----------------------------------------------------------------------------------------

def ospi():
    return text(OSPI, "procedure", None, "ospi.k12.wa.us")


def test_an_ospi_page_is_its_heading_callout_body_and_tables():
    lines = ospi().splitlines()
    assert lines[0] == "Statewide Course Equivalencies"
    assert "Contact Information" in lines
    assert "Statewide Equivalencies" in lines
    assert "CIP Code | CTE Course/Framework | Equivalency | Program Area" in lines
    assert "110701 | AI Literacy for Civic Engagement | Social Studies | Business & Marketing" in lines
    assert lines[-1] == "480508 | Welding Technology II | Lab Science | Skilled & Technical Sciences"


def test_an_ospi_page_drops_the_newsletter_sign_up_link_and_everything_after_its_main_element():
    t = text(OSPI_APPROVAL, "procedure", None, "ospi.k12.wa.us")
    assert t.splitlines()[0] == "CTE Course and Program Approval"
    assert "21st Century Skills" in t.splitlines()                  # the callout in the main element stays
    assert "Sign up for our email newsletters" not in t             # the link the fixture prints before the callout
    assert "Trending Topics" not in t                               # the site footer, after </main>


def test_an_ospi_page_is_the_cited_page_when_it_prints_the_identity_text():
    src = {"id": "wa-ospi-statewide-course-equivalencies", "jurisdiction": "washington", "doc_type": "procedure",
           "format": "html", "citation": "x", "title": "OSPI, Statewide Course Equivalencies (CTE)",
           "identity_text": "Statewide Course Equivalencies"}
    states.check_identity(src, ospi(), "html")
    with pytest.raises(ValueError, match="not the cited"):
        states.check_identity({**src, "identity_text": "CTE Course and Program Approval"}, ospi(), "html")


def test_an_ospi_page_without_its_heading_is_refused():
    with pytest.raises(ValueError, match="heading"):
        text(b"<html><body><main>nothing</main></body></html>", "procedure", None, "ospi.k12.wa.us")


def test_the_fixtures_are_unchanged_snapshot_lines():
    for fixture, snap in (("sbctc-chapter-4-excerpt.html", "wa-sbctc-policy-4-20-10.html"),
                          ("dol-perkins-block-a-excerpt.html", "wa-perkins-plan-ii-a.html"),
                          ("ospi-course-equivalencies-excerpt.html", "wa-ospi-statewide-course-equivalencies.html"),
                          ("ospi-cte-approval-excerpt.html", "wa-ospi-cte-approval.html")):
        snap_lines = (ROOT / "_meta" / "snapshots" / snap).read_bytes().splitlines(keepends=True)
        pos = 0
        for line in (FIX / fixture).read_bytes().splitlines(keepends=True):
            pos = snap_lines.index(line, pos) + 1


# ---- the Plan Guide's prompts that Washington pasted into its own answer (spec, Perkins plans 2) ----------------
# The full snapshot of block a: its answer repeats three of the portal's prompts (lines 13, 33 and 35 of the answer).

DOL_FULL = (FIX / "dol-perkins-block-a-full.html").read_bytes()


def test_a_prompt_the_state_pasted_into_its_answer_is_left_out_with_the_portals_own():
    t = dol(DOL_FULL)
    assert "Describe how the State plan was developed in consultation" not in t
    assert "Consistent with section 122(e)(1) of Perkins V" not in t
    assert "Describe opportunities for the public to comment" not in t
    assert t.splitlines()[2] == "Introduction"                         # the state's own words stay
    assert "- Using quantitative and qualitative data to inform decisions," in t.splitlines()


def test_a_prompt_is_left_out_with_its_item_number_and_when_the_state_reworded_its_start():
    numbered = DOL_FULL.replace(b"<p style=\"font-weight: bold; \">Introduction</p>", (
        b"<p style=\"font-weight: bold; \">Introduction</p>"
        b"<p>(b) Describe how the State plan was developed in consultation with the stakeholders and in accordance "
        b"with the procedures in section 122(c)(2) of Perkins V.</p>"
        b"<p>Provide instructional support for registered apprenticeships across the state.</p>"), 1)
    t = dol(numbered)
    assert "Describe how the State plan was developed" not in t
    assert "Provide instructional support for registered apprenticeships across the state." in t.splitlines()


def test_prompt_matching_cannot_remove_the_states_own_answer():
    """A check must be able to fail: with the portal's prompt element emptied nothing is recognised as a prompt, so
    the pasted prompts stay. That is the only way the lines above can stay in."""
    no_prompt = DOL_FULL.replace(b'class="plan-description', b'class="plan-xdescription')
    assert "Describe opportunities for the public to comment" in dol(no_prompt)


def test_an_outline_heading_that_is_also_in_the_prompt_stays_and_its_numbered_prompt_does_not():
    heading = DOL_FULL.replace(b"<p style=\"font-weight: bold; \">Introduction</p>", (
        b"<p style=\"font-weight: bold; \">Introduction</p><p>Describe opportunities for the public</p>"
        b"<p>1. Describe opportunities for the public to comment in person and in writing on the State plan.</p>"), 1)
    lines = dol(heading).splitlines()
    assert "Describe opportunities for the public" in lines      # short, capitalised, no closing punctuation: a heading
    assert not any(l.startswith("1. Describe opportunities") for l in lines)


def test_a_numbered_outline_heading_stays():
    numbered = DOL_FULL.replace(b"<p style=\"font-weight: bold; \">Introduction</p>", (
        b"<p style=\"font-weight: bold; \">Introduction</p><p>2. Describe opportunities for the public</p>"), 1)
    assert "2. Describe opportunities for the public" in dol(numbered).splitlines()


def test_a_guide_item_the_current_guide_dropped_but_the_state_still_pasted_is_left_out():
    """Block II.D's answer repeats the Guide's item (d)(12), which the page's own prompt no longer prints (the item sits
    in block II.B's prompt of the same plan, as `e.`); the state-local list of known prompts covers it."""
    item = ("Describe how the eligible agency will involve parents, academic and career and technical education teachers, "
            "administrators, faculty, career guidance and academic counselors, local business (including small businesses), "
            "labor organizations, and representatives of Indian Tribes and Tribal organizations, as appropriate, in the "
            "planning, development, implementation, and evaluation of its career and technical education programs.")
    page = DOL_FULL.replace(b"<p style=\"font-weight: bold; \">Introduction</p>",
                            b"<p style=\"font-weight: bold; \">Introduction</p><p>" + item.encode() + b"</p>", 1)
    assert item not in dol(page)


def test_a_numbered_line_that_mixes_a_guide_sentence_with_a_sentence_of_the_states_own_is_kept():
    """Block II.D's definition of an exiter: its `(ii)` item is the Guide's own (the CTE concentrator's second leg),
    and the state ended it with a sentence of its own, `Exiter: Not enrolled in the CTC system ...`. The whole paragraph
    was left out as a numbered prompt; a line with a sentence the prompt does not contain is the state's to keep."""
    snapshot = (ROOT / "_meta" / "snapshots" / "wa-perkins-plan-ii-d.html").read_bytes()
    lines = dol(snapshot).splitlines()
    exiter = [l for l in lines if "Not enrolled in the CTC system the following year" in l]
    assert exiter == ["(ii) completed such a program if the program encompasses fewer than 12 credits or the equivalent "
                      "in total. Exiter: Not enrolled in the CTC system the following year excluding enrollments in "
                      "baccalaureate programs."]
    assert not any(l.startswith("(i) earned at least 12 credits") for l in lines)      # the Guide's alone: still left out


# ---- the pages are read by the shared html_reader (issue #100): what it adds to Washington's own flattener ----------

def test_a_numbered_list_of_a_policy_keeps_the_numbers_the_page_prints():
    lines = sbctc(S40).splitlines()
    assert any(l.startswith("1. Sets rules/procedures/guidelines, developed in cooperation with the college system,") for l in lines)
    assert any(l.startswith("2. Requires that colleges certify professional-technical staff and faculty") for l in lines)


def test_a_bulleted_list_of_an_ospi_page_keeps_its_bullets():
    assert "- Equivalency Credit Toolkit Implementation Guide (2026)" in ospi().splitlines()


def test_an_image_the_page_prints_with_alt_text_is_disclosed_where_it_sits():
    snapshot = (ROOT / "_meta" / "snapshots" / "wa-ospi-cte-approval.html").read_bytes()
    assert "[Image: Career and Technical Education Logo]" in text(snapshot, "procedure", None, "ospi.k12.wa.us").splitlines()


def test_words_the_page_sets_in_separate_paragraphs_of_one_table_cell_are_not_run_together():
    """Block II.D's table cell prints `... within their four-year cohort.` and `CTE Participant Definition: ...` in two
    paragraphs; the flattener joined them as `cohort.CTE Participant`."""
    snapshot = (ROOT / "_meta" / "snapshots" / "wa-perkins-plan-ii-d.html").read_bytes()
    t = dol(snapshot)
    assert "within their four-year cohort. CTE Participant Definition:" in t
    assert "cohort.CTE" not in t


def test_the_pasted_prompt_rule_reads_a_list_item_without_the_marker_the_reader_adds():
    """A short heading of the state's own is kept when it is a paragraph (the test above); it is kept as a list item too,
    and with its bullet."""
    item = DOL_FULL.replace(b"<p style=\"font-weight: bold; \">Introduction</p>", (
        b"<p style=\"font-weight: bold; \">Introduction</p><ul><li>Describe opportunities for the public</li></ul>"), 1)
    assert "- Describe opportunities for the public" in dol(item).splitlines()


def test_the_prompt_the_page_prints_is_read_without_list_markers_as_the_answer_is():
    """Block a's prompt is an `<ol>`: the markers `1.` and `2.` would sit between its last words of item 1 and the first of
    item 2. A line of the answer that repeats those words across the item boundary is the pasted prompt all the same."""
    across = DOL_FULL.replace(b"<p style=\"font-weight: bold; \">Introduction</p>", (
        b"<p style=\"font-weight: bold; \">Introduction</p><p>Perkins V. Consistent with section 122(e)(1).</p>"), 1)
    assert "Perkins V. Consistent with section 122(e)(1)." not in dol(across).splitlines()


def test_a_pipe_in_a_paragraph_is_text_and_stays_where_the_page_prints_it():
    """Only the empty cells at either end of a table row (a spacer column) are layout; a pipe at the start or end of a
    paragraph is the page's own."""
    page = OSPI_APPROVAL.replace(b"</main>", b"<p>Home | About |</p><p>| leading pipe</p></main>", 1)
    lines = text(page, "procedure", None, "ospi.k12.wa.us").splitlines()
    assert "Home | About |" in lines and "| leading pipe" in lines
