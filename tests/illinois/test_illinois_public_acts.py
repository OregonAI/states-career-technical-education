"""Seam: src.states.to_text, check_identity and the conversion notes for a Public Act page on www.ilga.gov. The fixtures
are real bytes fetched 2026-12-04 through the corpus Fetcher: https://www.ilga.gov/Legislation/PublicActs/View/104-0249
(an act that adds one new Section to the School Code; every word of it is underlined) and .../104-0250 (an act that
changes Section 10-19.05; the page strikes through the words the act deletes and underlines the words it adds)."""
from pathlib import Path

import pytest

from src import ingest, states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "illinois"
PA_249 = (FIX / "public-act-104-0249.html").read_bytes()
PA_250 = (FIX / "public-act-104-0250.html").read_bytes()
SRC = {"id": "il-pa-104-0249", "jurisdiction": "illinois", "doc_type": "statute", "format": "html",
       "citation": "Public Act 104-0249", "title": "Public Act 104-0249",
       "url": "https://www.ilga.gov/Legislation/PublicActs/View/104-0249"}


def act(raw):
    return states.to_text(raw, "html", "statute", jurisdiction="illinois", host="www.ilga.gov")


def test_an_act_is_the_pages_enrolled_text_one_line_per_printed_line_without_the_sites_menus():
    lines = act(PA_249).splitlines()
    assert lines[:4] == ["Public Act 104-0249", "HB2801 Enrolled | LRB104 08192 LNS 18242 b", "AN ACT concerning education.",
                         "Be it enacted by the People of the State of Illinois,"]
    assert "Select Language" not in "\n".join(lines) and "Afrikaans" not in "\n".join(lines)
    assert lines[-2] == "fell."


def test_words_the_page_sets_in_separate_elements_keep_the_space_between_them():
    text = act(PA_249)
    assert "Section 5. The School Code is amended by adding Section" in text
    assert "Sec. 2-3.206. Career and technical education opportunity" in text
    assert "list. By July 1, 2026, the State Board of Education shall" in text


def test_the_pages_effective_date_field_follows_the_act_as_the_last_line():
    assert act(PA_249).splitlines()[-1] == "Effective Date: 1/1/2026"


def test_the_acts_lines_are_not_repeated_by_the_tables_that_hold_them():
    lines = act(PA_249).splitlines()
    assert len(lines) == len(set(lines)) and lines.count("fell.") == 1


def test_words_an_act_strikes_through_are_written_in_deleted_marks_and_the_words_it_adds_in_added_marks():
    """Public Act 104-0250 prints `<u>approved</u>` and then `<strike>directed</strike>`: unmarked, a plain-text reading says
    'approved directed by an educator', which is not the law the act enacts. The expected lines are read off the rows of the
    fixture's bytes by hand."""
    lines = act(PA_250).splitlines()
    assert "and Workforce Readiness Act, [deleted: or any work-based learning]" in lines
    assert "[deleted: experience] in which student participation and learning" in lines
    assert "outcomes are [added: approved] [deleted: directed] by an educator licensed" in lines
    assert "Participation [deleted: in a work-based learning experience] may" in lines
    assert "include, but is not limited to, scheduled events of [added: local,]" in lines
    assert "[added: associations,] [deleted: State FFA associations, the National FFA]" in lines
    assert ("competitions[added: ,] [deleted: or] exhibitions[added: , or conferences]. [deleted: The student]") in lines


def test_every_struck_and_every_underlined_run_of_the_page_is_marked_once():
    """Counted from the fixture's bytes, not from the reader: 20 `<strike>` and 28 `<u>` runs in the act."""
    text = act(PA_250)
    assert text.count("[deleted: ") == PA_250.count(b"<strike>") == 20
    assert text.count("[added: ") == PA_250.count(b"<u>") == 28


def test_a_deletion_that_runs_over_several_lines_is_marked_on_each_line_it_runs_over():
    lines = act(PA_250).splitlines()
    run = [l for l in lines if l.startswith("[deleted: ") and l.endswith("]")]
    assert "[deleted: and the student's parent or legal guardian shall be]" in run
    assert "[deleted: student's teacher.]" in run


def test_without_the_marked_runs_the_act_reads_as_the_law_it_enacts():
    """Dropping every deleted run and unwrapping every added run leaves 'approved by an educator licensed', not
    'approved directed by an educator licensed'."""
    import re
    text = act(PA_250)
    law = re.sub(r"\[deleted: [^\]]*\]", "", text)
    law = re.sub(r"\[added: ([^\]]*)\]", r"\1", law)
    law = " ".join(law.split())
    assert "outcomes are approved by an educator licensed" in law
    assert "approved directed" not in law
    assert "[deleted" not in law and "[added" not in law


def _tiny_act(row: str) -> bytes:
    return ('<html><body class="xsl"><table class="xsl"><tr><td>' + row + '</td></tr></table></body></html>').encode()


def test_spaces_just_inside_a_marked_run_separate_the_words_around_it_and_stay_outside_the_mark():
    """Made-up row: the only space between `law` and `old` is inside the struck run, as is the only one after `new`
    and `of` for the added run. They must survive, outside the marks."""
    lines = act(_tiny_act("the law<strike> old </strike>stands and<u> new </u>text")).splitlines()
    assert lines == ["the law [deleted: old] stands and [added: new] text"]
    assert act(_tiny_act("x<strike>old </strike>y")).splitlines() == ["x[deleted: old] y"]
    assert act(_tiny_act("<strike>z</strike>x<u> new</u>y")).splitlines() == ["[deleted: z]x [added: new]y"]


def test_other_markup_for_the_same_thing_is_read_the_same_way():
    """The brief's three kinds of strike markup and its insert markup, made from the real bytes."""
    want = act(PA_250)
    assert act(PA_250.replace(b"<strike>", b"<s>").replace(b"</strike>", b"</s>")) == want
    assert act(PA_250.replace(b"<strike>", b"<del>").replace(b"</strike>", b"</del>")) == want
    assert act(PA_250.replace(b"<u>", b"<ins>").replace(b"</u>", b"</ins>")) == want
    styled = PA_250.replace(b"<strike>", b'<span style="text-decoration: line-through">').replace(b"</strike>", b"</span>")
    assert act(styled) == want


def test_an_act_that_only_adds_a_section_is_read_exactly_as_before_the_marks_were_written():
    """Public Act 104-0249 has no strike markup (every word of it is underlined as an addition): its text, and so its
    document, must not change. The committed text is what the reader gave before this change."""
    committed = (Path(__file__).resolve().parent.parent.parent / "_meta" / "snapshots" / "il-pa-104-0249.txt").read_text(encoding="utf-8")
    assert act(PA_249) == committed
    assert "[added" not in act(PA_249) and "[deleted" not in act(PA_249)


def test_a_page_with_no_act_table_is_refused():
    with pytest.raises(ValueError, match="Public Act"):
        act(b"<html><body><h1>404</h1><p>Page not found</p></body></html>")


def test_the_cut_is_the_cited_act_and_no_other():
    states.check_identity(SRC, act(PA_249))
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "citation": "Public Act 104-0250", "title": "Public Act 104-0250"}, act(PA_249))


def test_the_conversion_notes_say_what_is_not_transcribed_and_where_the_effective_date_comes_from():
    notes = ingest.conversion_notes(SRC, "html", act(PA_249))
    assert "underlin" in notes and "not transcribed" in notes
    assert "Effective Date" in notes and "not part of the enrolled text" in notes


def test_the_notes_claim_nothing_about_the_acts_sections_and_name_the_field_that_is_empty():
    """The hook serves every Public Act page, so it may not say what only one act is (that its words are one new Section)."""
    notes = ingest.conversion_notes(SRC, "html", act(PA_249))
    assert "one new Section" not in notes and "its one" not in notes
    assert "the document's effective_date is empty" in notes and "Effective Date: 1/1/2026" in notes


def test_a_statute_prints_no_effective_date_through_the_shared_reader():
    assert states.effective_date(act(PA_249), "statute", "illinois") is None


SRC_250 = {**SRC, "id": "il-pa-104-0250", "citation": "Public Act 104-0250", "title": "Public Act 104-0250",
           "url": "https://www.ilga.gov/Legislation/PublicActs/View/104-0250"}


def test_the_notes_of_an_amendatory_act_state_the_marking_convention_in_one_sentence():
    notes = ingest.conversion_notes(SRC_250, "html", act(PA_250))
    convention = [s for s in notes.split(". ") if "[deleted:" in s]
    assert len(convention) == 1
    assert "[deleted: ...]" in convention[0] and "[added: ...]" in convention[0]
    assert "strik" in convention[0] and "underlin" in convention[0]
    assert "underlining is not transcribed" not in notes      # it is transcribed now, in [added: ...]


def test_the_notes_say_both_marks_are_unwrapped_and_both_kinds_are_marked_on_each_line():
    """Reading the act as law needs both steps: drop the deleted runs and unwrap the added ones. A run of either kind that
    spans printed lines is marked on each."""
    notes = ingest.conversion_notes(SRC_250, "html", act(PA_250))
    convention = [s for s in notes.split(". ") if "[deleted:" in s][0]
    assert "on each" in convention and "added" in convention
    assert "without the deleted runs" in convention
    assert "unwrapped" in convention
    assert "[added: ...]" in convention and "over several" in convention
    assert "deleted or added run" in convention


def test_the_notes_of_an_act_with_no_strike_markup_still_say_the_underlining_is_not_transcribed():
    notes = ingest.conversion_notes(SRC, "html", act(PA_249))
    assert "underlin" in notes and "not transcribed" in notes and "[deleted:" not in notes
