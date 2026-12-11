"""Seam: `src.pdf_pages.read_running_columns`, the opt-in rule that reads true two-column running text (Missouri's Code of State
Regulations chapters, InDesign files whose columns share one baseline grid, which the panel rule refuses on purpose).

A page is read as a header read across the page, the left column top to bottom, the right column top to bottom, and a footer read
across the page, ONLY when (a) the body band between the running header and the footer has one vertical gutter that no word
crosses, (b) the words of the left column then the right column, ordered by geometry (`pdftotext -bbox`), spell exactly the
characters `pdftotext -raw` gives for the same band (the order the text is stored in the file), (c) the page's letters and digits
are those `pdftotext -layout` prints, and (d) the header, the body and the footer are three runs of the stored text and nothing
else. Any other page is refused with the condition that failed. The expected lines below were read off the rendered pages
(`pdftoppm -r 80`), not taken from the reader."""
import re
from pathlib import Path

import pytest

from src import pdf_pages
from src.pdf_pages import ColumnsRefusal, RunningFrame, read_running_columns

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "pdf-pages"
FRAME = RunningFrame(header_bottom=72, footer_top=751)      # the held Missouri chapters: header ends at 59.9, body at 749.0, footer from 753.2


def page(name: str):
    pages = read_running_columns((FIX / name).read_bytes(), FRAME)
    assert len(pages) == 1
    return pages[0]


def lines(text: str) -> list[str]:
    return [l.strip() for l in text.splitlines() if l.strip()]


def test_a_recto_page_is_the_header_then_the_left_column_then_the_right_then_the_footer():
    got = lines(page("mo-csr-200-page-3.pdf").text)
    assert got[0].startswith("5 CSR 20-200") and "DIVISION 20" in got[0]          # the running header, across the page
    heading = got.index("5 CSR 20-200.160 State Plan for Career Education")       # the left column's last heading
    left_last = got.index("Education. The plan is submitted to, and with the approval of,")
    right_first = got.index("the United States Department of Education. It serves as a guide")
    right_last = got.index("17, 1990, effective Nov. 30, 1990. Amended: Filed Nov. 22, 1994,")
    assert got.index("5 CSR 20-200.110 Standards and Operational Requirements") < heading < left_last < right_first < right_last
    assert right_last == len(got) - 3                                                # then only the two footer lines
    assert got[-2].startswith("John R. Ashcroft") and "CODE OF STATE REGULATIONS" in got[-2] and got[-1] == "Secretary of State"


def test_a_verso_page_continues_the_sentence_that_the_recto_page_ends_on_and_keeps_its_own_edges():
    got = lines(page("mo-csr-200-page-4.pdf").text)
    assert got[0].startswith("DIVISION 20") and "5 CSR 20-200" in got[0]            # verso: the halves of the header swap
    assert got[2] == "effective Feb. 26, 1995. Amended: Filed Oct. 29, 1999, effective Jan."      # the first line of the left column
    right_first = got.index("Op. Atty. Gen. No. 96, Wheeler, (6-15-55). House Bill No.")
    assert got[right_first - 1] == "*Original authority: 178.430, RSMo 1963."                      # the last line of the left column
    assert got[-3] == "(6) Any sending school district altering an affiliation with an"           # the last line of the right column
    assert got[-2].startswith("4") and "CODE OF STATE REGULATIONS" in got[-2] and "John R. Ashcroft" in got[-2]
    assert got[-1] == "Secretary of State"


def test_a_line_that_ends_in_a_hyphen_is_kept_with_its_hyphen_and_the_next_line_is_not_joined_to_it():
    """Chapter 400's lists break words at a line's end (`Security/Au-` then `dit...`): as for a single column, nothing is mended."""
    got = lines(page("mo-csr-400-page-61.pdf").text)
    i = got.index("(XII) Computer and Information Systems Security/Au-")
    assert got[i + 1].startswith("dit")
    assert got.count("(XII) Computer and Information Systems Security/Au-") == 1


def test_a_page_of_each_chapter_and_the_last_rule_of_chapter_200_are_read():
    for name in ("mo-csr-200-page-14.pdf", "mo-csr-400-page-61.pdf"):
        assert isinstance(page(name), pdf_pages.ColumnsPage), name
    got = lines(page("mo-csr-200-page-14.pdf").text)
    assert "5 CSR 20-200.280 Private School Agriculture Programs" in got


# ---- refusals: each condition can fail ---------------------------------------------------------------------------------------

def refused(name: str, frame: RunningFrame = FRAME):
    got = read_running_columns((FIX / name).read_bytes(), frame)[0]
    assert isinstance(got, ColumnsRefusal), "page was read, not refused"
    return got


def test_a_contents_page_whose_columns_are_stored_row_by_row_is_refused_for_its_order():
    """Chapter 400 page 4 (contents): it has a gutter, but the stored order runs across the columns, the left column then the
    right is not that order, and reading it so would pair no rule with its page."""
    got = refused("mo-csr-400-page-4.pdf")
    assert got.condition == "order" and "first differ" in got.reason and got.page == 1


def test_a_page_without_one_clean_gutter_is_refused_for_its_gutter():
    """Chapter 400 page 22 has five strips no word crosses (a table's columns, not two columns); chapter 200 page 7 is a
    full-width table of flag codes."""
    assert refused("mo-csr-400-page-22.pdf").condition == "gutter"
    got = refused("mo-csr-200-page-7.pdf")
    assert got.condition == "gutter" and "not one gutter" in got.reason


def test_a_single_column_page_is_refused_and_left_to_pdftotext_layout():
    """District of Columbia's plan, page 48: one column of prose. It is not columns, so it is refused here and the shared reader
    keeps printing it as it did."""
    assert refused("dc-plan-page-48.pdf").condition == "gutter"


def test_a_table_that_the_panel_rule_keeps_whole_is_refused_too():
    """Page 80 of Missouri's state plan, the panel rule's worst near miss (six columns, one row per line)."""
    assert refused("mo-state-plan-page-80.pdf").condition == "gutter"


def test_a_two_panel_page_is_the_panel_rules_alone():
    """South Carolina's two lists: the panel rule reads them, so this rule refuses them."""
    path = ROOT / "_meta" / "snapshots" / "sc-scde-perkins-v-nontraditional-programs.pdf"
    got = read_running_columns(path.read_bytes(), FRAME)[0]
    assert got.condition == "other rule"


def test_a_frame_edge_that_crosses_a_word_refuses_the_page():
    assert refused("mo-csr-200-page-3.pdf", RunningFrame(90, 751)).condition == "frame"


def test_a_frame_that_cuts_the_body_off_from_the_stored_text_refuses_the_page():
    """A footer edge at 624 points puts the last lines of both columns into the footer: they are not one run of the stored text."""
    got = refused("mo-csr-200-page-3.pdf", RunningFrame(72, 624))
    assert got.condition == "runs"


def test_a_page_whose_read_text_lost_a_letter_is_refused_for_its_letters(monkeypatch):
    real = pdf_pages._crop

    def lossy(raw, n, top, bottom, left, right):
        return real(raw, n, top, bottom, left, right).replace("Education", "Educatio", 1)
    monkeypatch.setattr(pdf_pages, "_crop", lossy)
    pdf_pages.read_running_columns.cache_clear()
    try:
        assert refused("mo-csr-200-page-3.pdf").condition == "letters"
    finally:
        monkeypatch.undo()
        pdf_pages.read_running_columns.cache_clear()


# ---- opt-in: nothing else changes ---------------------------------------------------------------------------------------------

def test_the_shared_pdf_reader_still_prints_a_columns_page_as_pdftotext_layout_does():
    """The rule is opt-in (a state module calls it). pdf_to_text reads the same page exactly as before: the two columns line by line."""
    import subprocess
    from src.ingest_common import pdf_to_text
    path = FIX / "mo-csr-200-page-3.pdf"
    plain = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, check=True).stdout.decode("utf-8")
    want = "\n".join(l.rstrip() for l in plain.replace("\f", "\n").split("\n")).strip("\n") + "\n"
    assert pdf_to_text(path.read_bytes(), ()) == re.sub(r"\n{3,}", "\n\n", want)
