"""Seam: src.states (to_text, check_identity, extra_notes) for the blocks of Connecticut's 2026-2029 Perkins V state plan,
which CSDE posts as one 128-page PDF cut at its own printed headings.

tests/fixtures/connecticut/perkins-plan-pages.pdf is twelve pages of the PDF fetched 2026-12-03 through the corpus Fetcher
(its pages 1, 4, 5, 6, 7, 8, 35, 36, 37, 38, 127 and 128: the title page, the cover page and its signature page, the opening
of section II.A and II.B, the end of VI and the start of the appendices, and the last two pages of the file), written out
page by page with pypdf. `pdftotext -layout` of each page is identical, character for character, to that page of the
original. ctecs-policy-6001-page-1.pdf is a different instrument (page 1 of a CTECS policy), unchanged bytes."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "connecticut"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()
OTHER = (FIX / "ctecs-policy-6001-page-1.pdf").read_bytes()

BLOCK_A = {"section_start": "II. Narrative Descriptions",
           "section_end_before": "B. Program Administration and Implementation"}


def cut(slice_, raw=PLAN):
    return states.to_text(raw, "pdf", "perkins_plan", jurisdiction="connecticut", slice_=slice_,
                          host="portal.ct.gov")


def test_block_a_runs_from_the_section_heading_to_the_line_before_block_b():
    text = cut(BLOCK_A)
    lines = text.splitlines()
    assert lines[0].split() == ["II.", "Narrative", "Descriptions"]
    assert "A. Plan Development and Consultation" in [l.strip() for l in lines]
    assert "Stakeholder engagement" in text
    assert "B. Program Administration and Implementation" not in text


def test_a_start_that_is_not_a_printed_line_is_refused_not_guessed():
    with pytest.raises(ValueError, match="section_start"):
        cut({"section_start": "Z. A Heading The Plan Does Not Print",
             "section_end_before": "B. Program Administration and Implementation"})


def test_an_end_that_is_not_printed_after_the_start_is_refused_not_guessed():
    with pytest.raises(ValueError, match="section_end_before"):
        cut({"section_start": "II. Narrative Descriptions", "section_end_before": "Q. Nothing Prints This"})
    # the end must come after the start: the cover's own heading is printed before block A
    with pytest.raises(ValueError, match="section_end_before"):
        cut({"section_start": "B. Program Administration and Implementation",
             "section_end_before": "II. Narrative Descriptions"})


def test_ligatures_are_written_as_letters_and_trailing_space_is_removed():
    text = cut({"section_start": "I. Cover Page", "section_end_before": "II. Narrative Descriptions"})
    assert "Submitting Perkins V State Plan" in text      # the PDF prints the "tti" of Submitting as a ligature glyph
    assert "Office of Career, Technical, and Adult Education" not in text   # that title page line is outside this cut
    assert not any(0xFB00 <= ord(c) <= 0xFB06 for c in text)
    assert all(l == l.rstrip() for l in text.splitlines())


LAST = {"section_start": "O. Sample Career Pathway", "section_end_before": "(end of file)"}


def test_the_last_appendix_runs_to_the_end_of_the_file():
    text = cut(LAST)
    lines = text.splitlines()
    assert lines[0].strip() == "O. Sample Career Pathway"
    assert "Connecticut Dual Credit Opportunities" in text     # the file's last page
    assert lines[-1].strip() != ""
    assert "(end of file)" not in text


def test_an_end_of_file_marker_does_not_hide_a_start_that_is_not_printed():
    with pytest.raises(ValueError, match="section_start"):
        cut({"section_start": "P. Not An Appendix", "section_end_before": "(end of file)"})


def test_a_pdf_that_is_not_the_plan_is_refused_even_when_it_prints_the_start_line():
    other_cut = {"section_start": "Promotion and Graduation Requirements", "section_end_before": "(end of file)"}
    assert "Promotion and Graduation Requirements" in states.to_text(
        OTHER, "pdf", "policy", jurisdiction="connecticut", host="files.smartsites.parentsquare.com")
    with pytest.raises(ValueError, match="not the Connecticut Perkins V state plan"):
        cut(other_cut, OTHER)


def test_the_whole_plan_title_is_what_the_identity_check_looks_for():
    # the title is printed over four lines of the title page; the cut that holds none of it is still from this file
    text = cut({"section_start": "I. Cover Page", "section_end_before": "II. Narrative Descriptions"})
    assert "Connecticut Strengthening" not in text
    assert text.splitlines()[0].strip() == "I. Cover Page"


def src(title, slice_):
    return {"id": "ct-perkins-plan-x", "jurisdiction": "connecticut", "doc_type": "perkins_plan", "title": title,
            "citation": "Connecticut Perkins V State Plan 2026-2029", "slice": slice_, "format": "pdf"}


def test_a_block_is_the_cited_one_when_it_prints_its_title_as_a_line_of_its_own():
    entry = src("A. Plan Development and Consultation", BLOCK_A)
    states.check_identity(entry, cut(BLOCK_A))                      # does not raise


def test_a_block_that_does_not_print_its_title_is_refused():
    entry = src("B. Program Administration and Implementation", BLOCK_A)
    with pytest.raises(ValueError, match="is not the cited instrument"):
        states.check_identity(entry, cut(BLOCK_A))


def test_a_title_that_only_appears_inside_a_longer_line_is_not_a_line_of_its_own():
    entry = src("Plan Development", BLOCK_A)
    with pytest.raises(ValueError, match="is not the cited instrument"):
        states.check_identity(entry, cut(BLOCK_A))


def test_the_curator_notes_name_the_cut_and_what_the_text_layer_does_not_carry():
    entry = src("A. Plan Development and Consultation", BLOCK_A)
    note = states.hook("connecticut", "extra_notes")(entry, "pdf", cut(BLOCK_A), None, "")
    assert "'II. Narrative Descriptions'" in note and "'B. Program Administration and Implementation'" in note
    assert "signatures" in note and "Pictures are not transcribed" in note
    # the grant system pages (Appendix K) are printed text, not screenshots: the only pictures are the ones pdfimages lists
    assert "screenshots" not in note
    assert "PDF pages 1, 43, 76, 81 and 82" in note
    last = states.hook("connecticut", "extra_notes")(src("O. Sample Career Pathway", LAST), "pdf", cut(LAST), None, "")
    assert "to the end of the file" in last
    assert states.hook("connecticut", "extra_notes")({"doc_type": "policy"}, "pdf", "", None, "") == ""


def test_a_ctecs_policy_prints_the_month_it_was_issued_which_is_its_version():
    text = states.to_text(OTHER, "pdf", "policy", jurisdiction="connecticut", host="files.smartsites.parentsquare.com")
    assert states.source_version(text, "policy", "connecticut", "pdf") == "Issued: September 2024"
    assert states.effective_date(text, "policy", "connecticut") is None      # "Issued" is not an effective date
    assert states.source_version("Approved nothing", "policy", "connecticut", "pdf") == ""


class CountingFetcher:
    """Stands in for the Fetcher: `snapshot` writes the bytes to dest the way the real one does and counts requests."""
    def __init__(self, body):
        self.body, self.requests = body, []

    def snapshot(self, url, dest, refetch=False):
        self.requests.append(url)
        Path(dest).parent.mkdir(parents=True, exist_ok=True)
        Path(dest).write_bytes(self.body)
        return self.body, True


def test_every_block_of_the_plan_is_read_from_one_request_for_the_file(tmp_path):
    from src.states import connecticut
    connecticut._plan_cache.clear()
    fetcher = CountingFetcher(PLAN)
    url = "https://portal.ct.gov/-/media/sde/cte/connecticut-perkins-state-plan-2026-2029.pdf"
    got = []
    for name in ("ct-perkins-plan-ii-a", "ct-perkins-plan-ii-b", "ct-perkins-plan-v"):
        entry = {"id": name, "url": url, "slice": BLOCK_A}
        got.append(connecticut.snapshot(entry, fetcher, tmp_path / f"{name}.pdf", False))
    assert fetcher.requests == [url]
    assert all(raw == PLAN and fresh for raw, fresh in got)
    assert all((tmp_path / f"{n}.pdf").read_bytes() == PLAN for n in ("ct-perkins-plan-ii-a", "ct-perkins-plan-ii-b", "ct-perkins-plan-v"))


def test_a_cached_snapshot_on_disk_is_not_fetched_again(tmp_path):
    from src.states import connecticut
    connecticut._plan_cache.clear()
    fetcher = CountingFetcher(PLAN)
    dest = tmp_path / "ct-perkins-plan-ii-a.pdf"
    dest.write_bytes(PLAN)
    raw, fresh = connecticut.snapshot({"id": "x", "url": "https://u/plan.pdf", "slice": BLOCK_A}, fetcher, dest, False)
    assert (raw, fresh, fetcher.requests) == (PLAN, False, [])


def test_an_entry_that_is_not_a_slice_of_the_plan_is_fetched_the_ordinary_way():
    from src.states import connecticut
    assert connecticut.snapshot({"id": "x", "url": "https://u/a.pdf"}, CountingFetcher(b""), Path("/nonexistent/x.pdf"), False) is None


APPENDIX_L_EXCERPT = ("This policy applies to all employees including administrators, staff, and faculty at all institutions within\n"
                      "the CSCU system.\nEffective Date: June 26, 2025\n\nPurpose\n")


def test_a_date_printed_inside_a_policy_a_plan_block_reproduces_is_not_the_blocks_effective_date():
    # Appendix L reproduces the system's dual/concurrent enrollment policy, which prints its own effective date
    assert states.effective_date(APPENDIX_L_EXCERPT, "perkins_plan", "connecticut") is None
    # the shared label reader still serves the state's other document types
    assert states.effective_date(APPENDIX_L_EXCERPT, "policy", "connecticut") == "2025-06-26"


# ---- the whole-line match, the first-occurrence rule and the end-of-file cut --------------------------------------
# The fixture leaves out the plan's table-of-contents page (page 3) and holds each heading once. These tests put those
# back around the fixture's own text: the page-3 lines below are copied from the fetched PDF (`pdftotext -layout`, with
# its fi ligature written as the PDF prints it), and `pdf_to_text` is the one shared reader that is stood in for.

TOC_PAGE = """Table of Contents
  I.     Cover Page ..................................................................................................................... 1
  II.    Narrative Descriptions ................................................................................................... 3
         A. Plan Development and Consultation ........................................................................ 3
         B. Program Administration and Implementation ........................................................... 5
         C. Fiscal Responsibility ................................................................................................. 17
  V.     State Determined Performance Levels (SDPL)............................................................. 30
  VII. Appendices .................................................................................................................. 33
"""


def cut_from(text_of_file, slice_):
    from src.states import connecticut
    real = connecticut.pdf_to_text
    connecticut.pdf_to_text = lambda raw: text_of_file(real(raw))
    try:
        return cut(slice_)
    finally:
        connecticut.pdf_to_text = real


def test_a_table_of_contents_line_is_never_the_heading_a_block_starts_or_ends_at():
    # Every heading is also a line of the table of contents, with a dot leader and a page number, ahead of the heading itself.
    text = cut_from(lambda whole: TOC_PAGE + whole, BLOCK_A)
    assert text.splitlines()[0].split() == ["II.", "Narrative", "Descriptions"]
    assert "....." not in text
    assert "Stakeholder engagement" in text                   # the block's own body, not the three contents lines
    assert "B. Program Administration and Implementation" not in text
    appendices = cut_from(lambda whole: TOC_PAGE + whole,
                          {"section_start": "VII. Appendices", "section_end_before": "A. Stakeholder meeting schedule"})
    assert [l.strip() for l in appendices.splitlines() if l.strip()] == ["VII. Appendices", "33"]


def test_a_heading_printed_again_later_does_not_move_the_cut_off_the_first_one():
    again = "\nII. Narrative Descriptions\nA later page that repeats the heading.\nB. Program Administration and Implementation\n"
    text = cut_from(lambda whole: whole + again, BLOCK_A)
    assert "Stakeholder engagement" in text                   # the first II heading starts the cut, not the repeat
    assert "A later page that repeats" not in text            # the first B heading after it ends the cut
    assert "B. Program Administration and Implementation" not in text


def test_the_end_of_file_cut_keeps_the_last_printed_line():
    text = cut(LAST)
    assert text.splitlines()[-1].strip() == "125"             # the file's last page number
    assert text.endswith("125\n")
