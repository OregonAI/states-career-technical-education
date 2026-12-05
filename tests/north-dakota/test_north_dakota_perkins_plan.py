"""Seam: src.states (to_text, check_identity, source_version, extra_notes) for the blocks of North Dakota's Perkins V
state plan, which the State Board for Career and Technical Education posts as one 43-page Perkins portal export (PDF).

The fixture tests/fixtures/north-dakota/perkins-plan.pdf is that file, byte for byte, fetched 2026-12-04 through the
corpus Fetcher from https://www.cte.nd.gov/sites/www/files/documents/Perkins/ND_State_Perkins_Plan.pdf."""
from pathlib import Path

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "north-dakota"
PLAN = (FIX / "perkins-plan.pdf").read_bytes()

HEAD = "State Plan, Program Year 2026–2027\nNorth Dakota\n"
BLOCK_A = {"section_start": HEAD + "Narrative Descriptions – Plan Development and Consultation",
           "section_end_before": HEAD + "Narrative Descriptions – Program Administration and Implementation"}


def cut(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="north-dakota", slice_=slice_, host="www.cte.nd.gov")


def test_block_a_runs_from_its_page_heading_to_the_line_before_block_b():
    text = cut(BLOCK_A)
    lines = [" ".join(l.split()) for l in text.splitlines()]
    assert lines[:3] == ["State Plan, Program Year 2026–2027", "North Dakota",
                         "Narrative Descriptions – Plan Development and Consultation"]
    assert any(l.startswith("The State Plan was developed in consultation with all groups required by Perkins V.") for l in lines)
    assert "Narrative Descriptions – Program Administration and Implementation" not in lines


def test_the_plan_guides_prompt_wording_is_left_out_of_a_block():
    text = cut(BLOCK_A)
    assert "Describe how the State plan was developed in consultation with the stakeholders" not in text
    assert "consultation under section 122(c)(1) of Perkins V." not in text          # a prompt that runs onto a third line
    assert "122(e)(2) of Perkins V)" not in text
    assert "Describe opportunities for the public to comment" not in text
    assert "Section 122(d)(14) of" not in text
    assert "The State Plan was developed in consultation with all groups required by Perkins V." in text   # the answer stays


def test_the_states_own_bold_responses_to_public_comments_stay_with_their_label():
    """Pages 8 to 12 print the Department's responses to the 2019 public comments in the prompts' bold face; they are the
    state's words, not the Guide's."""
    lines = [" ".join(l.split()) for l in cut(BLOCK_A).splitlines()]
    assert "Response" in lines
    assert any(l.startswith("The Comprehensive Local Needs Assessment (CLNA) is a federal mandate.") for l in lines)
    assert "The dollar amounts will not change. The eligible recipient’s allocation is still based on the same formula as was" in lines


def heading(name):
    return HEAD + name


BLOCK_D = {"section_start": heading("Narrative Descriptions – Accountability for Results"),
           "section_end_before": heading("Statutory Assurances")}
OTHER = (FIX / "another-states-plan-front-pages.pdf").read_bytes()    # the front pages of a Perkins plan that is not North Dakota's
BLANK_PAGE = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
              b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R/Size 4>>\n%%EOF\n")


def test_block_d_runs_over_the_files_one_blank_page_and_stops_before_the_assurances():
    """Page 36 of the file has no text and no picture (a rendering of it is white throughout, checked 2026-12-04): it sits
    between the last answer of block D and the Statutory Assurances page."""
    text = cut(BLOCK_D)
    lines = [" ".join(l.split()) for l in text.splitlines()]
    assert lines[2] == "Narrative Descriptions – Accountability for Results"
    assert any(l.startswith("The State of North Dakota has determined our secondary program quality indicator") for l in lines)
    assert [l for l in lines if l][-1] == "CTE for any interested eligible recipient."
    assert "Statutory Assurances" not in lines


def test_block_d_leaves_out_the_guides_prompt_on_page_35():
    """Page 35 is the last page of prompts: its item II.D.5 prompt (section 122(d)(11) of Perkins V) must be removed too, so
    the prompt pages run to 35 and not 34."""
    text = cut(BLOCK_D)
    assert "Section 122(d)(11)" not in text
    assert "Describe how the eligible agency will address disparities or gaps in performance" not in text


def test_a_pdf_with_no_text_layer_is_refused_not_cut():
    import pytest
    with pytest.raises(ValueError, match="no text layer"):
        cut(BLOCK_D, raw=BLANK_PAGE)


def test_another_states_plan_is_refused():
    import pytest
    with pytest.raises(ValueError, match="not the North Dakota Perkins V plan"):
        cut(BLOCK_A, raw=OTHER)


def src(title, slice_):
    return {"id": "nd-perkins-plan-x", "jurisdiction": "north-dakota", "doc_type": "perkins_plan", "title": title,
            "citation": "North Dakota Perkins V State Plan, FY 2026", "identity_text": "PERKINS V STATE PLAN FOR YEAR 1",
            "slice": slice_, "format": "pdf"}


def test_a_block_must_print_its_own_title_as_a_line_of_its_own():
    import pytest
    title = "Narrative Descriptions – Plan Development and Consultation"
    states.check_identity(src(title, BLOCK_A), cut(BLOCK_A), "pdf")
    with pytest.raises(ValueError, match="is not a line of the block cut from it"):
        states.check_identity(src("Narrative Descriptions – Fiscal Responsibility", BLOCK_A), cut(BLOCK_A), "pdf")


COVER = {"section_start": "U.S. Department of Education",
         "section_end_before": heading("Narrative Descriptions – Plan Development and Consultation")}
BUDGET = {"section_start": "North Dakota Budget",
          "section_end_before": "North Dakota State Determined Performance Levels - Secondary"}
SDPL_SECONDARY = {"section_start": "North Dakota State Determined Performance Levels - Secondary",
                  "section_end_before": "North Dakota State Determined Performance Levels - Postsecondary"}


def test_the_cover_block_holds_the_review_form_and_the_cover_page_with_the_portals_form_labels():
    """The portal's own form labels on the cover page are set in the Guide's bold face but are not Guide prompts: they stay."""
    lines = [" ".join(l.split()) for l in cut(COVER).splitlines()]
    assert lines[0] == "U.S. Department of Education"
    assert "Cover Page" in lines
    assert "B. Eligible Agency (State Board) Submitting Plan on Behalf of State:" in lines
    assert "F. * Type of Perkins V State Plan Submission - Subsequent Years:" in lines
    assert any("José Figueroa" in l and "04/16/2026" in l for l in lines)
    assert "Narrative Descriptions – Plan Development and Consultation" not in lines


def test_the_cover_block_prints_the_plan_year_as_its_version_and_no_other_block_does():
    assert states.source_version(cut(COVER), "perkins_plan", "north-dakota", "pdf") == "FY 2026 (July 1, 2026 – September 30, 2027)"
    assert states.source_version(cut(BLOCK_A), "perkins_plan", "north-dakota", "pdf") == ""


def test_the_budget_and_the_performance_level_tables_are_cut_as_printed():
    budget = [" ".join(l.split()) for l in cut(BUDGET).splitlines()]
    assert budget[0] == "North Dakota Budget"
    assert "1 Total Perkins V Allocation $ 5909176.00" in budget
    assert "13 Postsecondary Recipients $ 1494283.00" in budget
    sdpl = cut(SDPL_SECONDARY)
    assert "5S3: Program Quality – Participated in Work-Based Learning" in sdpl
    assert "1P1: Post-Program Placement" not in sdpl


def test_no_long_line_the_export_sets_in_the_guides_bold_face_remains_outside_the_departments_responses(tmp_path):
    """A second, plainer reading of `pdftohtml -xml`: every element of pages 4 to 35 in 17-point black bold Arial, grouped by
    page and top into lines; a line of six words or more is a prompt unless it is on one of the pages (8 to 12 and 35, read
    from the file by eye) where the Department's own bold responses to public comments are printed."""
    import html
    import re
    import subprocess
    pdf = tmp_path / "plan.pdf"
    pdf.write_bytes(PLAN)
    xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], capture_output=True).stdout.decode()
    bold = set(re.findall(r'<fontspec id="(\d+)" size="17" family="ArialBold" color="#000000"', xml))
    assert bold
    lines, page = {}, 0
    for m in re.finditer(r'<page number="(\d+)"|<text top="(\d+)"[^>]*font="(\d+)">(.*?)</text>', xml):
        if m.group(1):
            page = int(m.group(1))
        elif m.group(3) in bold and 4 <= page <= 35:
            lines.setdefault((page, round(int(m.group(2)) / 6)), []).append(html.unescape(re.sub(r"<[^>]+>", "", m.group(4))))
    prompts = [" ".join(" ".join(parts).split()) for (pg, _), parts in sorted(lines.items()) if pg not in (8, 9, 10, 11, 12, 35)]
    titles = ("1. State\u2019s Vision for Education and Workforce Development",           # kept on purpose: headings
              "2. Implementing Career and Technical Education Programs and Programs of Study",
              "3. Meeting the Needs of Special Populations", "4. Preparing Teachers and Faculty")
    prompts = [p for p in prompts if len(p.split()) >= 6 and p not in titles]
    assert len(prompts) > 60                                   # the check looks at something
    narrative = " ".join(" ".join(l.split()) for l in "\n".join(
        cut({"section_start": heading("Narrative Descriptions – Plan Development and Consultation"),
             "section_end_before": heading("Statutory Assurances")}).splitlines()).split("\n"))
    assert [p for p in prompts if p in narrative] == []


def test_the_listed_blank_page_must_really_be_blank(tmp_path):
    """A PDF whose page 36 has text (this reader lists it as blank) is refused, so the list stays true. Here page 36 of the
    file is page 1 of the plan again: the plan's first 35 pages, then its pages 1 to 8."""
    import subprocess
    import pytest
    plan = tmp_path / "plan.pdf"
    plan.write_bytes(PLAN)
    subprocess.run(["pdfseparate", "-f", "1", "-l", "35", str(plan), str(tmp_path / "a-%d.pdf")], check=True)
    subprocess.run(["pdfseparate", "-f", "1", "-l", "8", str(plan), str(tmp_path / "b-%d.pdf")], check=True)
    parts = [str(tmp_path / f"a-{n}.pdf") for n in range(1, 36)] + [str(tmp_path / f"b-{n}.pdf") for n in range(1, 9)]
    out = tmp_path / "bad.pdf"
    subprocess.run(["pdfunite", *parts, str(out)], check=True)
    with pytest.raises(ValueError, match="lists page"):
        cut(BLOCK_A, raw=out.read_bytes())
