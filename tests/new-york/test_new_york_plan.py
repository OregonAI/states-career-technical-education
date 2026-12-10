"""Seam: src.states.to_text for New York's Perkins V plan, one PDF (90 pages) that NYSED posts and that marks the Plan Guide's
blocks A to D. Each block is its own document, cut at the plan's own heading lines; the federal Plan Guide's prompt wording
(the italic lines under each heading that retype the Guide) is left out of the text (spec, Perkins plans 2), and the state's own
headings, answers and statutory text boxes stay. The tests read the snapshot the corpus keeps (`_meta/snapshots`)."""
from pathlib import Path

import pytest

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
PLAN = (ROOT / "_meta" / "snapshots" / "ny-perkins-plan-a.pdf").read_bytes()
HOST = "www.nysed.gov"
END = "(end of file)"
A = {"section_start": "The University of the State of New York", "section_end_before": "B. PROGRAM ADMINISTRATION AND IMPLEMENTATION"}
B = {"section_start": "B. PROGRAM ADMINISTRATION AND IMPLEMENTATION", "section_end_before": "C. FISCAL RESPONSIBILITY"}
C = {"section_start": "C. FISCAL RESPONSIBILITY", "section_end_before": "PART D: ACCOUNTABILITY FOR RESULTS"}
D = {"section_start": "PART D: ACCOUNTABILITY FOR RESULTS", "section_end_before": "III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS"}
FORMS = {"section_start": "III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS", "section_end_before": END}


def read(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="new-york", slice_=slice_, host=HOST)


def test_block_a_opens_on_the_cover_and_ends_before_block_b():
    text = read(A)
    assert text.splitlines()[0].strip() == "The University of the State of New York"
    assert "A. PLAN DEVELOPMENT AND CONSULTATION" in text and "A3 Opportunities for Public Comment" in text
    last = [line for line in text.splitlines() if line.strip()][-1]
    assert "B1a" not in text.split("A1 Plan development")[-1] and "73" not in last
    assert "B. PROGRAM ADMINISTRATION AND IMPLEMENTATION" not in text.split("A. PLAN DEVELOPMENT AND CONSULTATION")[-1]


def test_the_guide_prompt_under_a_heading_is_left_out_and_the_states_answer_beside_it_stays():
    text = read(A)
    assert "A1 Plan development in consultation with stakeholders" in text
    assert "Describe how the State Plan was developed in consultation with the stakeholders" not in text
    assert "The New York State Education Department (NYSED) developed the Perkins State Plan in consultation" in text
    assert "Describe opportunities for the public to comment in person and in writing on the State plan." not in text
    assert "(Section 122(d)(14) of Perkins V)" not in text


def test_a_prompt_that_continues_over_several_lines_and_pages_of_block_b_is_left_out_whole():
    text = read(B)
    for prompt in ("Provide a summary of State-supported workforce development activities",
                   "Describe the State's strategic vision and set of goals for preparing an educated and skilled",
                   "make information on approved programs of study and career pathways (including career",
                   "(Section 122(d)(4)(C) of Perkins V)"):
        assert prompt not in text, prompt
    assert "B1a Summary of workforce development activities in New York" in text
    assert "B2b i. Program Approval Process" in text


def test_prompts_the_plan_retypes_in_plain_or_bold_type_are_left_out_too():
    assert "B3a Describe the eligible agency" not in read(B) and "members of special populations—" not in read(B)
    d = read(D)
    assert "c. a description of how the State determined levels of performance set by the" not in d
    assert "describe the process that will be used to establish a baseline for those levels" not in d
    assert "You must include a summary of the above recommendations" not in read(A)
    assert "SUMMARY OF PUBLIC COMMENTS" in read(A) and "D3c Description of SDPL alignment and baseline" in d


def test_the_states_own_italic_text_and_the_statutes_quoted_in_it_are_not_taken_for_prompts():
    text = read(B)
    assert "Increase access to high-quality CTE programs" in text
    assert "The board of education of each school district and of each board of cooperative" in text
    assert "Opportunity to apply academic concepts to real-world situations:" in text


def test_blocks_c_and_d_lose_their_prompts_and_keep_their_tables():
    c, d = read(C), read(D)
    assert "Describe the criteria and process for how the eligible agency will approve eligible recipients" not in c
    assert "C1a academic achievement" in c
    assert "Provide a written response to the comments regarding State determined performance levels" not in d
    assert "D4 Responding to public comments" in d
    assert "\n\n\n" not in c and "\n\n\n" not in d


def test_the_forms_block_runs_from_the_assurances_to_the_end_of_the_file():
    text = read(FORMS)
    assert text.startswith("III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS\n")
    assert "ATTACHMENT 1: NEW YORK STATE" in text and "Attachment 2" in text


def test_the_five_blocks_leave_no_line_of_the_plan_uncovered_and_no_line_in_two():
    from src import perkins_pdf
    printed = [line for page in perkins_pdf.layout_pages(PLAN) for line in page.split("\n") if line.strip()]
    held = [line for s in (A, B, C, D, FORMS) for line in read(s).splitlines() if line.strip()]
    assert len(held) == len(printed) - 201          # 201 printed lines are the Guide's prompts (the spans in the module)


def test_a_pdf_that_is_not_the_plan_is_refused_so_no_prompt_is_left_in_unseen():
    other = (ROOT / "tests" / "fixtures" / "new-york" / "memo-who-can-teach.pdf").read_bytes()
    with pytest.raises(ValueError, match="shorter than the New York plan"):
        read(A, other)


def test_a_block_without_a_prompt_list_for_its_markers_is_refused():
    with pytest.raises(ValueError, match="no cut"):
        read({"section_start": "A1 Plan development in consultation with stakeholders", "section_end_before": END})


def test_a_span_that_holds_no_text_is_an_error_not_a_silent_gap(monkeypatch):
    import importlib
    module = importlib.import_module("src.states.new-york")
    monkeypatch.setattr(module, "_PROMPT_SPANS", {**module._PROMPT_SPANS, 4: [(1, 2)]})
    with pytest.raises(ValueError, match="page 4 prints no text at 1-2"):
        read(A)


def test_a_prompt_line_the_layout_text_does_not_print_is_an_error_so_the_guides_wording_never_stays_unseen(monkeypatch):
    import importlib
    module = importlib.import_module("src.states.new-york")
    monkeypatch.setattr(module.perkins_pdf, "layout_pages", lambda raw: ["a layout the prompts are not printed in"] * 90)
    with pytest.raises(ValueError, match="not found in the layout text"):
        read(A)


# ---- what a held plan document may still print -------------------------------------------------------------------------------
import re

import yaml

CITED = re.compile(r"\(Section\s+\d+\s*\([a-z]\)[^)]*(?:\([^)]*\))*[^)]*of Perkins V\)\.?\s*$")


# the one printed line in each of these heading runs that closes on a section citation (the lines the owner's decision of 2026-12-09 keeps)
HELD_HEADING_LINES = {
    "ny-perkins-plan-b": {"settings that support competitive, integrated employment. (Section 122(d)(9) of Perkins V)"},
    "ny-perkins-plan-c": {"skills needed to succeed in the workplace. (Section 122(d)(8) of Perkins V)"},
}


def held_plan_documents():
    seed = yaml.safe_load((ROOT / "_meta" / "sources" / "new-york.yml").read_text(encoding="utf-8"))["sources"]
    held = [s["id"] for s in seed if s["doc_type"] == "perkins_plan" and not s.get("stub") and not s.get("watch_only")]
    return {i: (ROOT / "perkins-plans" / "new-york" / f"{i}.md").read_text(encoding="utf-8") for i in held}


def statutory_assurances(text):
    """The Statutory Assurances list of the forms block: text the eligible agency certifies, each item citing the section of
    Perkins V it restates. It is the one place a held plan document may print a line ending in such a citation."""
    lines = text.splitlines()
    a = next(i for i, line in enumerate(lines) if "A. Statutory Assurances" in line)
    b = next(i for i, line in enumerate(lines) if "B. EDGAR Certifications" in line)
    return set(lines[a:b])


def test_no_line_ending_in_a_perkins_section_citation_survives_in_a_held_plan_document():
    held = held_plan_documents()
    assert held, "no plan document is held"
    for sid, text in held.items():
        body = text.split("## Full text", 1)[1].split("## Curator notes", 1)[0]
        allowed = statutory_assurances(body) if sid.endswith("-forms") else set()
        allowed |= HELD_HEADING_LINES.get(sid, set())             # owner decision 2026-12-09: kept as the state published them
        left = [line.strip() for line in body.splitlines() if CITED.search(line) and line not in allowed]
        assert not left, (sid, left)


def test_the_citation_test_sees_what_it_is_meant_to_see():
    assert CITED.search("skills needed to succeed in the workplace. (Section 122(d)(8) of Perkins V)")
    assert CITED.search("        laws, (Section 122(d)(10) of Perkins V).")
    assert CITED.search("statutory requirements in (Section 113(b)(3)(A)(i)(III) of Perkins V)")
    assert CITED.search("juvenile justice facilities. (Section 122 (d)(13)(D) of Perkins V)")
    assert not CITED.search("The state meets Section 113(b)(3)(A)(i)(III) of Perkins V inasmuch as they")


# ---- heading lines that carry the Plan Guide's wording (owner decision 2026-12-09, "Keep the plan") --------------------------
# H: the plan prints a clause of the Guide's prompt in its heading type, behind its own label. The decision: the block is held as a
# document with those lines kept as published. P: Guide wording outside the heading type (14 pt footnote type), which is not the state's text: the block stays a stub.
import importlib

from src import ingest, perkins_pdf

NY = importlib.import_module("src.states.new-york")
SEED = {s["id"]: s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "new-york.yml").read_text(encoding="utf-8"))["sources"]}
H_LINES = {
    "b": ["B2c. i-vii Describe how the eligible agency will\u2014",
          "B3a i. will be provided with equal access to activities assisted under this Act;",
          "B3a ii. will not be discriminated against on the basis of status as a member of a special\npopulation;",
          "B3a v. will be provided instruction and work-based learning opportunities in integrated\n"
          "settings that support competitive, integrated employment. (Section 122(d)(9) of Perkins V)"],
    "c": ["C2a.Secondary: among career and technical education at the secondary level, or career and\ntechnical education at the "
          "postsecondary and adult level, or both, including how such\ndistribution will most effectively provide students with the "
          "skills needed to succeed in the\nworkplace;",
          "C2b and among any consortia that may be formed among secondary schools and eligible\ninstitutions, and how funds will be "
          "distributed among the members of the consortia, including\nthe rationale for such distribution and how it will most "
          "effectively provide students with the\nskills needed to succeed in the workplace. (Section 122(d)(8) of Perkins V)"],
}
P_LINE_D = "27 statutory requirements for consultation on State determined performance levels under section 113(b)(3)(B) of Perkins V) are:"


def run_text(block_text):
    """The text with each printed line stripped of its indent and trailing space, as a reader sees a heading run."""
    return "\n".join(line.strip() for line in block_text.splitlines())


def test_the_plan_prints_seven_heading_lines_that_carry_guide_wording_and_the_module_names_the_ones_it_keeps():
    runs = NY.plan_heading_runs(PLAN)
    assert [(page, run[0][:11]) for page, run in runs] == [
        (39, "B2c. i-vii "), (52, "B3a i. will"), (55, "B3a ii. wil"), (56, "B3a v. will"), (60, "C2a.Seconda"), (60, "C2b and amo"),
        (68, "D3 b an exp")]
    assert {start: [page for page, _ in lines] for start, lines in NY._KEPT_HEADING_LINES.items()} == {
        B["section_start"]: [39, 52, 55, 56], C["section_start"]: [60, 60], D["section_start"]: [68]}


def test_blocks_b_and_c_keep_every_heading_line_exactly_as_the_plan_prints_it():
    for k, block in (("b", B), ("c", C)):
        text = run_text(read(block))
        for line in H_LINES[k]:
            assert line in text, line


def test_a_heading_line_cut_would_have_taken_the_states_label_with_it_so_the_lines_are_kept_not_removed():
    assert "B3a ii. will not be discriminated" in read(B) and "C2b and among any consortia" in read(C)


def src_of(k):
    return {**SEED[f"ny-perkins-plan-{k}"], "stub": False}


def test_a_block_with_heading_lines_that_carry_guide_wording_is_derived_when_the_decision_stands():
    for k in "bc":
        fmt, text = ingest.derive(src_of(k), PLAN)
        assert fmt == "pdf" and text == read(B if k == "b" else C)


def test_the_conversion_notes_say_the_heading_lines_carry_guide_wording_as_published_and_name_them():
    for k, labels in (("b", ("B2c. i-vii", "B3a i.", "B3a ii.", "B3a v.", "PDF pages 39, 52, 55 and 56")),
                      ("c", ("C2a.", "C2b", "PDF page 60"))):
        src = src_of(k)
        fmt, text = ingest.derive(src, PLAN)
        notes = " ".join(ingest.conversion_notes(src, fmt, text).split())
        assert "carry the federal Plan Guide's wording as the state published them" in notes, k
        assert "owner decision of 2026-12-09" in notes, k
        for label in labels:
            assert label in notes, (k, label)
        assert "stays in the text" not in notes, k


def test_block_a_and_the_forms_have_no_such_line_and_say_nothing_about_them():
    for sid in ("ny-perkins-plan-a", "ny-perkins-plan-forms"):
        src = SEED[sid]
        fmt, text = ingest.derive(src, PLAN)
        assert "heading lines" not in ingest.conversion_notes(src, fmt, text)


def test_block_d_stays_a_stub_because_a_prompt_tail_in_body_type_is_left_in_its_footnote():
    """P: PDF page 67 prints the tail of the removed D3 a prompt as the opening of a footnote. It is the Guide's wording and not the
    state's, no label opens it, and no whole-line cut can take it out without cutting the footnote the state printed."""
    assert P_LINE_D in read(D)
    with pytest.raises(ValueError, match="27 statutory requirements") as e:
        ingest.derive(src_of("d"), PLAN)
    assert "stub" in str(e.value)


def test_the_heading_lines_of_block_d_alone_would_not_have_kept_it_out():
    assert [page for page, _ in NY.plan_heading_runs(PLAN) if page >= 66] == [68]
    assert NY._KEPT_HEADING_LINES[D["section_start"]]


def test_turning_the_decision_off_sends_blocks_b_and_c_back_to_stubs_and_leaves_a_and_the_forms(monkeypatch):
    monkeypatch.setattr(perkins_pdf, "HEADING_LINES_KEPT", False)
    for k in "bc":
        with pytest.raises(ValueError, match="heading lines"):
            ingest.derive(src_of(k), PLAN)
    for sid in ("ny-perkins-plan-a", "ny-perkins-plan-forms"):
        ingest.derive(SEED[sid], PLAN)


def test_a_plan_whose_heading_lines_are_not_the_ones_the_module_names_is_refused(monkeypatch):
    monkeypatch.setattr(NY, "_KEPT_HEADING_LINES", {**NY._KEPT_HEADING_LINES, B["section_start"]: []})
    with pytest.raises(ValueError, match="heading lines"):
        read(B)
