"""Seam: src.states (to_text, check_identity) for the blocks of Montana's Perkins V State Plan, which the Office of
the Commissioner of Higher Education (OCHE) posts as one 52-page PDF and the seed list cuts at printed headings.

The fixture tests/fixtures/montana/perkins-plan-pages.pdf is seventeen pages of that PDF fetched 2026-12-04 through the
corpus Fetcher (its pages 1-4, 6, 7, 10, 11, 32, 33, 40, 41 and 48-52), selected and rewritten by Ghostscript
because the whole file is 646 KB. `pdftotext -layout` of the seventeen pages equals those pages of the original
(Ghostscript adds one blank line on page 7)."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "montana"
PLAN = (FIX / "perkins-plan-pages.pdf").read_bytes()

COVER = {"section_start": "I. COVER PAGE\n",
         "section_end_before": "NARRATIVE DESCRIPTIONS\n\nIntroduction\nThe Montana Board of Regents"}


def cut(slice_, raw=PLAN, doc_type="perkins_plan"):
    return states.to_text(raw, "pdf", doc_type, jurisdiction="montana", slice_=slice_, host="www.mus.edu")


def test_the_cover_runs_from_the_cover_page_heading_to_the_page_before_the_narrative():
    text = cut(COVER)
    assert text.startswith("I. COVER PAGE\n")
    assert "Montana Board of Regents of Higher Education" in text
    assert "TABLE OF CONTENTS" in text
    assert "D. Example of a Montana Career Pathway as a Program of Study" in text      # the table of contents' last row
    assert "The Montana Board of Regents of Higher Education (Board of Regents) is the designated state" not in text


END = "(end of file)"
HEADER = "MONTANA MULTI-YEAR STATE PLAN 2024-2027"


def test_the_next_pages_running_header_is_not_the_end_of_a_block():
    text = cut(COVER)
    assert HEADER in text                                  # the header of page 2, which is in the cover block
    assert text.rstrip().splitlines()[-1].strip() == "Page 6 of 52"   # not the header of page 7, where the narrative opens


def test_a_pdf_that_is_not_the_montana_plan_is_refused():
    policy = (FIX / "bor-policy-272.pdf").read_bytes()          # the Regents' Policy 272, fetched 2026-12-04
    with pytest.raises(ValueError, match="is not the Montana Perkins V plan"):
        cut({"section_start": "Policy 272", "section_end_before": "History:"}, raw=policy)


def test_a_page_without_a_text_layer_is_an_error_not_a_silent_gap():
    # the plan's title page (page 3) rendered as a picture between pages 1-2 and 6-7 of the fetched file
    picture = (FIX / "perkins-plan-picture-page.pdf").read_bytes()
    with pytest.raises(ValueError, match=r"PDF page\(s\) 3 have no text layer"):
        cut(COVER, raw=picture)


def test_the_end_marker_of_the_last_block_is_the_end_of_the_file():
    text = cut({"section_start": "APPENDICES\n\nAppendix A", "section_end_before": "(end of file)"})
    assert text.startswith("APPENDICES\n")
    assert text.rstrip().endswith("Page 52 of 52")
    assert "Appendix F: Example of a Montana Career Pathway as a Program of Study" in text


BLOCK_B = {"section_start": "B. PROGRAM ADMINISTRATION AND IMPLEMENTATION\n",
           "section_end_before": "C. FISCAL RESPONSIBILITY\n"}


def entry(title, slice_, **more):
    return {"id": "mt-test", "jurisdiction": "montana", "doc_type": "perkins_plan", "format": "pdf", "title": title,
            "slice": slice_, **more}


def test_a_block_that_opens_on_its_own_heading_is_the_block_the_entry_cites():
    src = entry("B. PROGRAM ADMINISTRATION AND IMPLEMENTATION", BLOCK_B)
    states.check_identity(src, cut(BLOCK_B))                 # raises nothing


def test_a_cut_that_only_mentions_the_heading_is_not_that_block():
    # the cover block's table of contents prints "B. Program Administration and Implementation" as a row
    src = entry("B. PROGRAM ADMINISTRATION AND IMPLEMENTATION", BLOCK_B)
    with pytest.raises(ValueError, match="the cut opens on"):
        states.check_identity(src, cut(COVER))


def notes_of(src):
    return states.hook("montana", "extra_notes")(src, "pdf", "", None, "")


def test_the_curator_notes_name_the_cut_and_say_the_plan_prints_no_guide_prompts():
    notes = notes_of(entry("B. PROGRAM ADMINISTRATION AND IMPLEMENTATION", BLOCK_B))
    assert "the lines from the first printed 'B. PROGRAM ADMINISTRATION AND IMPLEMENTATION' to the line before " \
           "the first printed 'C. FISCAL RESPONSIBILITY'" in notes
    assert "prints none of the federal Plan Guide's prompt wording" in notes


def test_the_curator_notes_of_the_last_block_say_it_runs_to_the_end_of_the_file():
    notes = notes_of(entry("APPENDICES", {"section_start": "APPENDICES\n\nAppendix A", "section_end_before": END}))
    assert "to the end of the file" in notes


def test_a_whole_file_has_no_extra_notes():
    assert notes_of({"doc_type": "policy"}) == ""



def test_the_cover_notes_say_the_signature_and_the_seal_are_pictures():
    # pages 2 and 3 of the fetched file, viewed 2026-12-04: a handwritten signature and the Great Seal of the State
    notes = notes_of(entry("I. COVER PAGE", COVER, id="mt-perkins-plan-cover"))
    assert "signature" in notes and "Great Seal" in notes and "pictures without a text layer" in notes


def test_the_local_application_guide_notes_say_its_travel_table_is_a_picture():
    # page 18 of the fetched file, viewed 2026-12-04: the state's travel rate tables as one page-sized picture
    notes = notes_of({"id": "mt-oche-perkins-local-application-guide-2026-27", "doc_type": "procedure"})
    assert "Appendix 1" in notes and "picture without a text layer" in notes and "tables are not in this text" in notes


def test_trailing_spaces_on_a_printed_line_do_not_stop_a_marker_or_the_running_header_matching(monkeypatch):
    """The seed file's markers are written against the layout text with trailing spaces removed; pdftotext of this
    plan prints none, so a page that does print them is simulated."""
    from src import perkins_pdf
    pages = [f"{HEADER}   \nI. COVER PAGE   \nthe cover text  \n\nB. NEXT BLOCK  \nbody  \n", f"{HEADER}  \nmore  \n"]
    monkeypatch.setattr(perkins_pdf, "layout_pages", lambda raw: pages)
    text = cut({"section_start": "I. COVER PAGE\n", "section_end_before": "B. NEXT BLOCK\n"})
    assert text == "I. COVER PAGE\nthe cover text\n"
    text = cut({"section_start": "B. NEXT BLOCK\n", "section_end_before": "more\n"})
    assert text == "B. NEXT BLOCK\nbody\n"             # the header that opens the page of 'more' is not part of the cut
