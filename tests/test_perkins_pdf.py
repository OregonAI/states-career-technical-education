"""Seam: src.perkins_pdf, what the states that cut a Perkins V plan out of one PDF share: the printed lines of
`pdftotext -layout`, the font styling `pdftohtml -xml` reports, the removal of the Plan Guide's prompt lines, and the cut.
Fixtures are real bytes: Alaska's DEED plan (pages 33 to 41, with the prompts in blue italics) and its `pdftohtml -xml`
of page 36, copied unchanged; the shared EIS memo PDF."""
import subprocess
from pathlib import Path

import pytest

from src import perkins_pdf

FIX = Path(__file__).resolve().parent / "fixtures"
PLAN = (FIX / "alaska" / "perkins-plan-pages.pdf").read_bytes()
PAGE_36_XML = (FIX / "alaska" / "perkins-plan-page-36.xml").read_text(encoding="utf-8")


def test_a_key_is_a_lines_letters_and_digits_so_pdftotext_and_pdftohtml_lines_match():
    assert perkins_pdf.key("a. include a proposal for such an alternative formula; and") == "aincludeaproposalforsuchanalternativeformulaand"
    assert perkins_pdf.key("conﬁgured  Plan") == perkins_pdf.key("configured plan")


def test_the_layout_pages_are_the_pdf_pages_as_pdftotext_prints_them():
    pages = perkins_pdf.layout_pages(PLAN)
    assert len(pages) == 9
    assert "\f" not in "".join(pages)
    assert pages[6].split("\n")[0].strip() == "B. Program Administration and Implementation"
    assert pages[-1].split("\n")[0].strip() == "C. Fiscal Responsibility"


def test_the_elements_of_the_xml_carry_their_page_position_font_and_text():
    els = perkins_pdf.elements(PAGE_36_XML)
    first = els[4]
    assert (first.page, first.top, first.left, first.font) == (36, 107, 81, "1")
    assert first.text.startswith("In Alaska, charter schools are authorized as part of local school districts")


def test_the_fonts_of_the_xml_give_each_ones_family_and_colour():
    fonts = perkins_pdf.fontspecs(PAGE_36_XML)
    assert fonts["3"] == {"family": "BXNGLG+Calibri", "color": "#2e5395"}
    assert fonts["0"]["color"] == "#000000"


def blue_italic(fonts):
    return lambda e: fonts[e.font]["color"] == "#2e5395" and "<i>" in e.inner and bool(e.text.strip())


def test_a_flagged_line_is_every_piece_of_text_within_a_few_points_of_the_first_flagged_ones_top():
    els = perkins_pdf.elements(PAGE_36_XML)
    lines = perkins_pdf.flagged_lines(els, blue_italic(perkins_pdf.fontspecs(PAGE_36_XML)))
    assert lines.count("a. include a proposal for such an alternative formula; and") == 2


def test_a_line_is_flagged_once_however_many_flagged_elements_it_has():
    els = perkins_pdf.elements(PAGE_36_XML)
    flag = blue_italic(perkins_pdf.fontspecs(PAGE_36_XML))
    lines = perkins_pdf.flagged_lines(els, flag)
    assert sum(1 for e in els if flag(e)) > len(lines)


def test_prompt_lines_are_removed_from_the_layout_text_by_their_keys():
    pages = perkins_pdf.layout_pages(PLAN)
    line = next(l for l in pages[6].split("\n") if "Program Administration" in l)
    out = perkins_pdf.remove_prompt_lines(list(pages), [(7, [perkins_pdf.key(line)])])
    assert line not in out[6].split("\n") and len(out[6].split("\n")) == len(pages[6].split("\n")) - 1
    assert out[:6] == pages[:6] and out[7:] == pages[7:]


def test_a_prompt_line_the_layout_text_does_not_print_is_refused():
    with pytest.raises(ValueError, match="prompt line 'thislineisnotthere' .*page 7.* not found in the layout text"):
        perkins_pdf.remove_prompt_lines(perkins_pdf.layout_pages(PLAN), [(7, ["thislineisnotthere"])])


def test_with_ordered_keys_each_is_searched_for_below_the_one_before():
    pages = ["alpha\nbeta\nalpha\ngamma"]
    assert perkins_pdf.remove_prompt_lines(list(pages), [(1, ["alpha", "alpha"])]) == ["beta\ngamma"]
    with pytest.raises(ValueError, match="not found"):
        perkins_pdf.remove_prompt_lines(list(pages), [(1, ["gamma", "alpha"])], ordered=True)


LAYOUT = "\n".join(perkins_pdf.layout_pages(PLAN))


def test_a_cut_runs_from_the_start_marker_to_the_first_end_marker_after_it():
    start, stop = perkins_pdf.cut_between(LAYOUT, "B. Program Administration and Implementation\n", "C. Fiscal Responsibility\n")
    assert LAYOUT[start:stop].startswith("B. Program Administration and Implementation\n")
    assert "C. Fiscal Responsibility" not in LAYOUT[start:stop] and LAYOUT[stop:].lstrip().startswith("C. Fiscal Responsibility")


def test_the_end_of_file_marker_runs_the_cut_to_the_last_character():
    start, stop = perkins_pdf.cut_between(LAYOUT, "C. Fiscal Responsibility\n", "[end of file]", end_of_file="[end of file]")
    assert stop == len(LAYOUT) and start < stop


def test_a_marker_that_is_not_printed_is_refused():
    with pytest.raises(ValueError, match="section_start 'Z. Nothing' is not printed in the PDF"):
        perkins_pdf.cut_between(LAYOUT, "Z. Nothing", "C. Fiscal Responsibility")
    with pytest.raises(ValueError, match="section_end_before 'D. Accountability' is not printed after the section start"):
        perkins_pdf.cut_between(LAYOUT, "B. Program Administration and Implementation", "D. Accountability")


def test_an_end_marker_is_only_looked_for_after_the_start_marker():
    with pytest.raises(ValueError, match="not printed after"):
        perkins_pdf.cut_between(LAYOUT, "C. Fiscal Responsibility", "Strengthening Career and Technical Education")


def test_a_line_marker_is_a_whole_printed_line_with_spacing_and_case_ignored():
    lines = LAYOUT.split("\n")
    start, stop = perkins_pdf.cut_lines(lines, {"section_start": "b.  program administration AND implementation",
                                                "section_end_before": "C. Fiscal Responsibility"})
    assert lines[start].strip() == "B. Program Administration and Implementation"
    assert lines[stop].strip() == "C. Fiscal Responsibility"


def test_a_line_that_only_begins_with_the_marker_is_not_the_marker():
    with pytest.raises(ValueError, match="section_start 'B. Program Administration' is not printed in the PDF"):
        perkins_pdf.cut_lines(LAYOUT.split("\n"), {"section_start": "B. Program Administration",
                                                   "section_end_before": "C. Fiscal Responsibility"})


def test_a_line_marker_may_span_lines_and_blank_lines_between_them_are_ignored():
    lines = LAYOUT.split("\n")
    i = next(n for n, l in enumerate(lines) if l.strip() == "B. Program Administration and Implementation")
    nxt = next(l.strip() for l in lines[i + 1:] if l.strip())
    start, _ = perkins_pdf.cut_lines(lines, {"section_start": f"B. Program Administration and Implementation\n{nxt}",
                                             "section_end_before": "C. Fiscal Responsibility"})
    assert start == i


def test_the_end_of_file_marker_runs_a_line_cut_to_the_last_line():
    lines = LAYOUT.split("\n")
    _, stop = perkins_pdf.cut_lines(lines, {"section_start": "C. Fiscal Responsibility", "section_end_before": "<end of file>"},
                                    end_of_file="<end of file>")
    assert stop == len(lines)


def test_an_element_a_few_points_off_a_flagged_line_is_part_of_the_line_and_one_further_off_is_not():
    els = perkins_pdf.elements(PAGE_36_XML)
    flag = blue_italic(perkins_pdf.fontspecs(PAGE_36_XML))
    first = next(e for e in els if flag(e))
    line = perkins_pdf.flagged_lines(els, flag)[0]
    own = lambda off, text: first._replace(top=first.top + off, left=first.left + 900, inner=text, text=text)
    lines = perkins_pdf.flagged_lines(els + [own(4, "FOUR"), own(3, "THREE"), own(6, "SIX")], flag)
    assert lines[0] == f"{line} FOUR THREE"


def test_only_the_flagged_pieces_of_a_line_are_the_prompt_when_the_states_own_text_shares_its_line():
    els = perkins_pdf.elements(PAGE_36_XML)
    flag = blue_italic(perkins_pdf.fontspecs(PAGE_36_XML))
    first = next(e for e in els if flag(e))
    line = perkins_pdf.flagged_lines(els, flag)[0]
    plain = first._replace(left=first.left + 900, inner="the state's own words", text="the state's own words")
    assert not flag(plain)
    assert perkins_pdf.flagged_lines(els + [plain], flag)[0] == f"{line} the state's own words"
    assert perkins_pdf.flagged_lines(els + [plain], flag, only_flagged=True)[0] == line


# ---- heading lines that carry the Plan Guide's wording (owner decision 2026-12-09, "Keep the plan") -------------------------
# Fixture: the real `pdftohtml -xml` of pages 39, 52, 55, 56, 60, 67 and 68 of New York's plan (the PDF kept as
# `_meta/snapshots/ny-perkins-plan-a.pdf`), with the fontspecs the earlier pages declare copied in unchanged.
NY_PAGES_XML = (FIX / "new-york" / "plan-pages-39-52-55-56-60-67-68.xml").read_text(encoding="utf-8")


def ny_heading_type(xml):
    return perkins_pdf.heading_type(xml, 18)


def ny_runs(xml=NY_PAGES_XML):
    heading = ny_heading_type(xml)
    return [(page, run) for page, els in perkins_pdf.by_page(perkins_pdf.elements(xml)).items()
            for run in perkins_pdf.heading_guide_lines(els, heading)]


def test_a_fonts_size_is_read_from_the_xml_beside_its_family_and_colour():
    assert perkins_pdf.font_sizes(NY_PAGES_XML)["58"] == 17
    assert set(perkins_pdf.font_sizes(NY_PAGES_XML).values()) >= {17, 18, 21}


def test_flagged_lines_at_gives_each_line_its_top_and_flagged_lines_is_the_same_lines_without_it():
    els = perkins_pdf.elements(PAGE_36_XML)
    flag = blue_italic(perkins_pdf.fontspecs(PAGE_36_XML))
    at = perkins_pdf.flagged_lines_at(els, flag)
    assert [text for _, text in at] == perkins_pdf.flagged_lines(els, flag)
    assert all(isinstance(top, int) for top, _ in at)


def test_a_heading_that_joins_the_states_label_to_a_clause_of_the_guide_is_one_run_of_lines():
    """H: the plan's own label (`B3a ii.`), then the Guide's clause, set in the type the plan sets its own headings in, closing the
    way the Guide's sentences do (a semicolon, a dash or a section citation). A clause wrapped over lines is one run."""
    found = {(page, run[0]): run for page, run in ny_runs()}
    assert found[(52, "B3a i. will be provided with equal access to activities assisted under this Act;")] == [
        "B3a i. will be provided with equal access to activities assisted under this Act;"]
    assert found[(55, "B3a ii. will not be discriminated against on the basis of status as a member of a special")] == [
        "B3a ii. will not be discriminated against on the basis of status as a member of a special", "population;"]
    assert found[(60, "C2b and among any consortia that may be formed among secondary schools and eligible")][-1] == (
        "skills needed to succeed in the workplace. (Section 122(d)(8) of Perkins V)")
    assert found[(68, "D3 b an explanation for the State determined levels of performance that meet each of the")][-1] == (
        "statutory requirements in (Section 113(b)(3)(A)(i)(III) of Perkins V)")


def test_the_label_may_be_set_with_no_space_after_it_and_the_clause_may_be_a_stem_in_a_larger_bold_type():
    firsts = [run[0] for _, run in ny_runs()]
    assert "C2a.Secondary: among career and technical education at the secondary level, or career and" in firsts
    assert "B2c. i-vii Describe how the eligible agency will—" in firsts


def test_the_fixture_pages_hold_exactly_these_seven_runs_and_no_title_is_one_of_them():
    runs = ny_runs()
    assert [(page, run[0][:11]) for page, run in runs] == [
        (39, "B2c. i-vii "), (52, "B3a i. will"), (55, "B3a ii. wil"), (56, "B3a v. will"),
        (60, "C2a.Seconda"), (60, "C2b and amo"), (68, "D3 b an exp")]
    heading = ny_heading_type(NY_PAGES_XML)
    titles = [line for els in perkins_pdf.by_page(perkins_pdf.elements(NY_PAGES_XML)).values()
              for line in perkins_pdf.flagged_lines(els, heading, only_flagged=True)]
    for title in ("B3a iii-iv Special population programming", "C2 Fund distribution", "D3c Description of SDPL alignment and baseline",
                  "D3 a Public comment process."):
        assert title in titles, title                                      # they are in the heading type and open with a label
        assert not any(title == line for _, run in runs for line in run), title


def test_a_prompt_line_in_body_type_is_not_a_heading_line_even_when_it_closes_like_a_clause():
    """P: the footnote line printed on PDF page 67 is the tail of a Guide prompt the plan retypes in 14 pt footnote type. No label opens it and it
    is not set in the heading type, so the rule leaves it alone (the module refuses the block that holds it)."""
    assert not any("27 statutory requirements" in line for _, run in ny_runs() for line in run)
    body = perkins_pdf.by_page(perkins_pdf.elements(NY_PAGES_XML))[67]
    assert any("statutory requirements for consultation on State determined performance levels" in e.text for e in body)


def test_a_line_with_the_label_and_a_clause_in_body_type_is_not_taken_for_a_heading():
    els = perkins_pdf.by_page(perkins_pdf.elements(NY_PAGES_XML))[52]
    heading = ny_heading_type(NY_PAGES_XML)
    first = next(e for e in els if e.text.startswith("B3a i. will be provided"))
    small = first._replace(font=next(i for i, s in perkins_pdf.font_sizes(NY_PAGES_XML).items() if s == 17))
    assert perkins_pdf.heading_guide_lines([small], heading) == []
    assert perkins_pdf.heading_guide_lines([first], heading) == [["B3a i. will be provided with equal access to activities assisted under this Act;"]]


def test_a_heading_type_line_without_the_plans_label_is_not_a_heading_line_even_when_it_closes_like_a_clause():
    els = perkins_pdf.by_page(perkins_pdf.elements(NY_PAGES_XML))
    heading = ny_heading_type(NY_PAGES_XML)
    first = next(e for e in els[52] if e.text.startswith("B3a i. will be provided"))
    bare = first._replace(text=first.text.replace("B3a i. ", "", 1), inner=first.inner.replace("B3a i. ", "", 1))
    assert bare.text.startswith("will be provided") and heading(bare)
    assert perkins_pdf.heading_guide_lines([bare], heading) == []
    # the Guide's own item letter opens this one (real, 18 pt regular on PDF page 68): not the plan's label
    item = next(e for e in els[68] if e.text.startswith("c. a description of how"))
    assert heading(item) and perkins_pdf.heading_guide_lines([item], heading) == []
    # a label that is only a letter is not the plan's part-and-number label
    lettered = first._replace(text=first.text.replace("B3a i.", "b.", 1), inner=first.inner.replace("B3a i.", "b.", 1))
    assert perkins_pdf.heading_guide_lines([lettered], heading) == []


def test_a_labelled_heading_line_of_fewer_than_four_words_is_a_title_even_when_it_closes_with_a_semicolon():
    els = perkins_pdf.by_page(perkins_pdf.elements(NY_PAGES_XML))[60]
    heading = ny_heading_type(NY_PAGES_XML)
    title = next(e for e in els if e.text.startswith("C2 Fund distribution"))
    for text in ("C2 Fund distribution;", "C2 one two three;"):
        short = title._replace(text=text, inner=text)
        assert perkins_pdf.heading_guide_lines([short], heading) == [], text
    four = title._replace(text="C2 one two three four;", inner="C2 one two three four;")
    assert perkins_pdf.heading_guide_lines([four], heading) == [["C2 one two three four;"]]


# ---- layout_pages refuses a page the shared reader would have repaired (#103 review S4) ----------------------------------

PAGES = FIX / "pdf-pages"


@pytest.mark.parametrize("path, what", [
    (FIX / "pdf-pages" / "mo-irc-previous-page-2.pdf", "a doubled text layer"),
    (FIX.parent.parent / "_meta" / "snapshots" / "sc-scde-perkins-v-nontraditional-programs.pdf", "two panels side by side"),
])
def test_a_page_the_shared_reader_would_repair_is_refused_not_published_unrepaired(path, what):
    """The 21 state modules that cut with `layout_pages` do not apply the repair (their cuts and checks are tied to the
    lines `pdftotext -layout` prints), so a page with a doubled layer or two panels is refused and the source stays a stub."""
    with pytest.raises(ValueError, match="stub"):
        perkins_pdf.layout_pages(path.read_bytes())


@pytest.mark.parametrize("name", ["al-cos-hosp-2024-page-5.pdf", "co-pathways-page-21.pdf", "mo-state-plan-page-80.pdf"])
def test_a_page_the_reader_leaves_alone_is_still_the_page_pdftotext_prints(name):
    raw = (PAGES / name).read_bytes()
    plain = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True, check=True).stdout.decode("utf-8")
    assert perkins_pdf.layout_pages(raw) == plain.split("\f")[:-1]



def test_pdftohtml_xml_can_be_asked_for_points(tmp_path):
    """`zoom=1` makes the XML's units points (the shared PDF reader needs that); with no zoom it is poppler's default 1.5."""
    import re
    height = lambda xml: int(re.search(r'<page number="1" position="absolute" top="0" left="0" height="(\d+)"', xml).group(1))
    assert height(perkins_pdf.pdftohtml_xml(PLAN, zoom=1)) * 1.5 == pytest.approx(height(perkins_pdf.pdftohtml_xml(PLAN)), abs=2)
