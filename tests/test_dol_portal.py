"""Seam: src.dol_portal, the readers of a Perkins block on the DOL WIOA State Plan Portal that the state modules share.
The pages are real bytes: the committed snapshots in `_meta/snapshots/` (fetched 2026-11-19 to 2026-12-03). Where a test
compares with the committed `.txt` beside a snapshot, that document is what the shared readers derive from it; it is the
text the state readers produced before they were shared only where the shared readers changed nothing (not for
mn-perkins-plan-a and -b, which #87 corrects). These tests read the snapshots directly, so a yearly re-fetch that changes
a page has them fail until the expected lines are looked at again (docs/spec.md, Perkins plans 3); the tests that add a
paragraph to a page use the committed copy in `tests/fixtures/shared/`."""
from pathlib import Path

import pytest

from src import dol_portal

SNAPSHOTS = Path(__file__).resolve().parent.parent / "_meta" / "snapshots"


def page(sid):
    return (SNAPSHOTS / f"{sid}.html").read_bytes()


def committed(sid):
    return (SNAPSHOTS / f"{sid}.txt").read_text(encoding="utf-8")


def test_without_a_prompt_rule_every_word_of_the_answer_is_kept():
    assert dol_portal.portal_to_text(page("ar-perkins-plan-a")) == committed("ar-perkins-plan-a")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = dol_portal.portal_to_text(page("ar-perkins-plan-a")).splitlines()
    assert lines[:4] == ["Plan: Arkansas PYs 2026-2027 (Mod)", "Section: Perkins Career and Technical Education Program",
                         "Narrative: a.", "a. Plan Development and Consultation"]


def test_a_page_without_a_plan_answer_is_refused():
    with pytest.raises(ValueError, match="plan answer"):
        dol_portal.portal_to_text(b"<html><body><h1>Access denied</h1></body></html>")


def test_a_prompt_rule_drops_the_prompt_the_state_pasted_and_keeps_the_states_own_words():
    with_prompt = dol_portal.portal_to_text(page("mn-perkins-plan-c"))
    text = dol_portal.portal_to_text(page("mn-perkins-plan-c"), prompt=dol_portal.OverlapPrompt(bold_italic=True))
    assert "Describe the criteria and process for how the eligible agency will approve eligible recipients" in with_prompt
    assert "Describe the criteria and process for how the eligible agency will approve eligible recipients" not in text
    assert text == committed("mn-perkins-plan-c")


@pytest.mark.parametrize("sid", ["de-perkins-plan-b", "de-perkins-plan-c", "de-perkins-plan-d", "id-perkins-plan-a"])
def test_the_stream_reader_reads_the_answer_as_lines_with_the_page_title_first(sid):
    assert dol_portal.portal_blocks_to_text(page(sid)) == committed(sid)


def test_a_short_line_of_the_states_own_text_is_not_dropped_with_the_prompt_lines_around_it():
    """Minnesota's block b lists its five strategic directions in an item `Career pathways` whose sub-item is
    `Programs of study`. Each line is shorter than five words and both are words of the portal's prompt, so the pair was
    taken for a pasted prompt and left out of the committed document."""
    text = dol_portal.portal_to_text(page("mn-perkins-plan-b"),
                                     prompt=dol_portal.OverlapPrompt(bold_italic=True))
    lines = text.splitlines()
    at = lines.index("- Career pathways")
    assert lines[at:at + 4] == ["- Career pathways", "  - Programs of study", "- Career preparation",
                                "  - Work-based learning (WBL)"]


def test_a_numbered_item_of_the_states_keeps_its_number_from_the_portals_list_start():
    text = dol_portal.portal_to_text(page("mn-perkins-plan-a"),
                                     prompt=dol_portal.OverlapPrompt(bold_italic=True))
    assert "2. State Leadership: the secondary/postsecondary split of state leadership funds" in text


def lines_of(sid, **rule):
    return dol_portal.portal_to_text(page(sid), prompt=dol_portal.OverlapPrompt(**rule)).splitlines()


def test_a_heading_the_state_set_in_bold_is_kept_though_its_words_are_a_title_of_the_plan_guide():
    """Alabama's block b sets `Required Uses of State Leadership Funds` (the title of the Guide's Text Box 2) in bold
    and underline over its own paragraph; Minnesota's sets `Meeting the Needs of Special Populations` (the Guide's B.3) in
    bold. Each is six words of the portal's prompt, and was dropped with it for being five words or more."""
    al = lines_of("al-perkins-plan-b")
    at = al.index("Required Uses of State Leadership Funds")
    assert al[at + 1].startswith("The use of state leadership funds will be used to support")
    mn = lines_of("mn-perkins-plan-b", bold_italic=True)
    at = mn.index("Meeting the Needs of Special Populations")
    assert mn[at + 1].startswith("MDE's Equity Statement follows:")


def test_the_guides_item_titles_pasted_with_their_label_are_still_left_out():
    """The same pages paste the Guide's own item titles in bold, each with its number (`2. Implementing Career ...`).
    A typed label is the Guide's, so those stay out: only the state's unlabelled heading is kept."""
    al = lines_of("al-perkins-plan-b")
    assert not [l for l in al if l.startswith(("2. Implementing Career and Technical", "3. Meeting the Needs"))]
    mn = lines_of("mn-perkins-plan-b", bold_italic=True)
    assert not [l for l in mn if l.startswith(("2. Implementing Career and Technical", "3. Meeting the Needs"))]


# ---- the edges of the prompt rule: Minnesota's block a (the committed fixture, real bytes) with one paragraph added ----

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "shared" / "dol-portal-mn-a.html"
ANSWER = b'<div  class="plan-answer__value plan-answer__value--not-empty">'


def with_paragraph(html: str, **rule) -> list[str]:
    """The lines of block a's answer with `html` as its first paragraph (every word used below is a run of the portal's
    prompt, `... Describe how the State plan was developed in consultation with the stakeholders ...`)."""
    raw = FIXTURE.read_bytes().replace(ANSWER, ANSWER + html.encode(), 1)
    return dol_portal.portal_to_text(raw, prompt=dol_portal.OverlapPrompt(**rule)).splitlines()


@pytest.mark.parametrize("words, dropped", [("plan was developed in", False), ("plan was developed in consultation", True),
                                            ("plan was developed in consultation with", True)])
def test_a_run_of_the_prompt_is_dropped_from_five_words_and_a_shorter_one_could_be_the_states_own(words, dropped):
    assert (words in with_paragraph(f"<p>{words}</p>", bold_italic=True)) is not dropped


def test_a_bold_line_with_a_full_stop_is_a_sentence_and_not_a_heading():
    line = "plan was developed in consultation with the stakeholders."
    assert line not in with_paragraph(f"<p><strong>{line}</strong></p>")
    assert "plan was developed in consultation with the stakeholders" in with_paragraph(
        "<p><strong>plan was developed in consultation with the stakeholders</strong></p>")


def test_a_plain_line_that_repeats_the_prompt_is_not_a_heading_whatever_its_length():
    assert "plan was developed in consultation with the stakeholders" not in with_paragraph(
        "<p>plan was developed in consultation with the stakeholders</p>")


def test_only_a_state_that_names_bold_italics_as_its_prompt_mark_drops_a_paragraph_set_in_them():
    own = "<p><strong><em>Our own words set in bold italics.</em></strong></p>"
    assert "Our own words set in bold italics." not in with_paragraph(own, bold_italic=True)
    assert "Our own words set in bold italics." in with_paragraph(own)


# ---- the prompt rule on the blocks stubbed for it in #97 (real bytes: the committed snapshots) -------------------------

def va(block):
    return lines_of(f"va-perkins-plan-{block}")


def test_a_bullet_of_the_states_own_that_begins_in_the_guides_words_is_kept_whole():
    """Virginia's block b lists the State Leadership activities, and the first bullet starts with a dozen words of the
    Guide's own wording and goes on in the state's. The run is not a whole block of the prompt, so it is not a pasted
    prompt followed by an answer and nothing is cut from the bullet."""
    lines = va("b")
    assert ("- Preparation for nontraditional fields in current and emerging professions, programs for special populations, "
            "and other activities that expose students, including special populations, to high-skill, high-wage, or "
            "in-demand occupations that result in postsecondary certificates") in " ".join(lines)
    assert ("- Include the opportunity for secondary education students to participate in dual or concurrent enrollment "
            "programs or other ways to acquire postsecondary education credits.") in lines


def test_the_guide_item_labels_the_state_typed_before_its_prompts_do_not_hide_them():
    """Virginia typed the Guide's own item codes (`II.B.2.c.vi.`) before the prompts it pasted into block b."""
    lines = va("b")
    assert not [l for l in lines if l.startswith("II.B.")]


def test_a_footnote_number_the_state_typed_before_the_guides_footnote_does_not_hide_it():
    """South Dakota's block b pastes the Guide's footnote about the `section 132` typographical error as two paragraphs, the
    first headed by the footnote's number (`7`, set in spaces, not the portal's `1`)."""
    lines = lines_of("sd-perkins-plan-b")
    assert not [l for l in lines if "typographical error" in l or l.startswith(("134. Therefore", "Therefore, eligible agencies"))]


def test_the_words_a_state_set_before_a_pasted_text_box_are_dropped_with_it_when_they_read_on_into_it():
    """Texas's block d pastes the Guide's Text Box 7 with its lead-in `PUBLIC COMMENT.—` in a list of its own: three
    words, and a state's own three words stay (`Secondary`), but these read on into the box that follows in the prompt."""
    lines = lines_of("tx-perkins-plan-d")
    assert not [l for l in lines if "PUBLIC COMMENT" in l or "Text Box 7" in l]
    assert "TEA solicited public comment regarding SDPLs from February 9, 2024–April 9, 2024, per section 113(b)(3)(B)." in lines


def test_a_heading_the_state_numbered_in_its_own_outline_is_kept_though_it_reads_on_into_the_guides_prompt():
    """Ohio's block b heads the item `j. Preparing Teachers and Faculty` (its own outline letter; the Guide prints `4.`),
    two blocks after its own `i.Meeting the Needs of Special Populations`, and the Guide's prompt follows. Texas's block b
    sets the same title as a bold list item numbered `3.`. The Guide's own `4. Preparing Teachers and Faculty` pasted
    ahead of its prompt (Alabama) is still dropped with it."""
    oh = lines_of("oh-perkins-plan-b")
    assert "j. Preparing Teachers and Faculty" in oh
    assert any(l.startswith("i.") and "Meeting the Needs of Special Populations" in l for l in oh)
    tx = lines_of("tx-perkins-plan-b")
    assert "3. Preparing Teachers and Faculty" in tx
    al = lines_of("al-perkins-plan-b")
    assert "4. Preparing Teachers and Faculty" not in al


def test_initials_such_as_i_d_are_not_taken_for_a_typed_list_marker():
    """`I.D.` and `v.a.` are words, not a Guide item code; `II.D.` and `I.B.2.` are (the Guide's items run II.B to II.D)."""
    for text in ("I.D. cards are required ", "v.a. benefits are listed "):
        assert not dol_portal._MARKER.match(text), text
    for text in ("II.D. Accountability for Results ", "II.B.2.c. Describe ", "1. Describe ", "ii. Describe ", "i. Describe "):
        assert dol_portal._MARKER.match(text), text


def test_a_page_that_declares_iso_8859_1_is_read_as_windows_1252_as_browsers_do():
    """The stream reader decodes with the shared `html_reader.decode`: a real block (de-perkins-plan-b) whose head
    declares iso-8859-1, and whose answer holds the byte 0x92, shows the right single quotation mark a browser shows."""
    # the block's own bytes are UTF-8; re-encoded as windows-1252 (a character it lacks as a numeric reference) so that
    # the declaration is true and every byte decodes
    raw = page("de-perkins-plan-b").decode("utf-8").encode("cp1252", errors="xmlcharrefreplace")
    raw = raw.replace(b"<head>", b'<head><meta charset="iso-8859-1">', 1)
    at = raw.index(b'class="plan-answer__value')
    end = raw.index(b">", at) + 1
    raw = raw[:end] + b"<p>The state\x92s own sentence.</p>" + raw[end:]
    assert "The state\u2019s own sentence." in dol_portal.portal_blocks_to_text(raw).splitlines()


# ---- the stubbed plan blocks that hold P lines (owner decision 2026-12-09, "Keep the plan") ---------------------------------
# A block held back only for heading lines that join the state's own label to the Guide's wording (H) is held with them kept as
# published. These blocks print Guide wording in the body, behind the Guide's own item letters or numbers or as a pasted text box
# (P), so they stay stubs. Each line is one the shared reader still prints from the kept snapshot and the seed reason names.
import yaml

_P_LINES = {
    "sd-perkins-plan-c": ("south-dakota", ["4. If the eligible agency will award reserve funds to eligible recipients under section 112(c) of Perkins V"]),
    "tx-perkins-plan-b": ("texas", ["Text Box 1: Statutory Requirements for State plan Consultation", "1. IN GENERAL.", "Text Box 2: Required Uses of State Leadership Funds"]),
    "tx-perkins-plan-c": ("texas", ["1. each eligible recipient will enhance academic achievement;", "6. If the eligible agency will award reserve funds"]),
    "va-perkins-plan-c": ("virginia", ["II.C.8. If the eligible agency will award reserve funds to eligible recipients under section 112 (c) of Perkins V"]),
}


@pytest.mark.parametrize("sid", sorted(_P_LINES))
def test_a_block_that_prints_guide_wording_in_its_body_stays_a_stub_and_its_reason_names_the_lines(sid):
    state, lines = _P_LINES[sid]
    root = Path(__file__).resolve().parent.parent
    entry = next(s for s in yaml.safe_load((root / "_meta" / "sources" / f"{state}.yml").read_text(encoding="utf-8"))["sources"] if s["id"] == sid)
    assert entry["stub"] is True and not (root / "perkins-plans" / state / f"{sid}.md").exists()
    reason = " ".join(entry["stub_reason"].split())
    assert "Classified on 2026-12-09" in reason and "owner's decision" in reason and "stays a stub" in reason
    printed = [line.strip() for line in dol_portal.portal_to_text(page(sid), dol_portal.OverlapPrompt()).splitlines()]
    for line in lines:
        assert any(p.startswith(line) for p in printed), line          # the reader prints it, so the block is not clean
        assert line in reason, line                                    # and the stub names it


def test_a_text_that_prints_an_escaped_entity_is_mirrored_as_printed_not_unescaped_twice():
    """The page source `&amp;lt;` is the text `&lt;`; reading it once more would write `<`."""
    raw = (b'<html><head><title>Plan: X - 0a1b2c3d-0a1b-0a1b-0a1b-0a1b2c3d4e5f | WIOA State Plan Portal</title></head>'
           b'<body><h3>a. Block</h3><div class="plan-answer__value"><p>Use &amp;lt;b&amp;gt; for bold</p></div></div></body></html>')
    assert dol_portal.portal_blocks_to_text(raw).splitlines()[-1] == "Use &lt;b&gt; for bold"


# ---- #97 part 1: retyped prompts and prompts of another block -----------------------------------------------------

def test_a_prompt_the_state_retyped_with_career_technical_education_for_cte_is_dropped():
    """Ohio's block d sets the Guide's three quality-indicator options in bold with its own letters (`a.`) and writes
    `career-technical education` where the Guide's prompt has `CTE`; the Guide's `An explanation for the State determined levels
    ...` follows the state's public-comment sentence in the same paragraph, after a line break."""
    lines = lines_of("oh-perkins-plan-d")
    assert not [l for l in lines if l.startswith(("a. the percentage of career-technical education concentrators",
                                                  "b. the percentage of career-technical education concentrators",
                                                  "c. the percentage of career-technical education concentrators"))]
    # the state's own words around them stay whole
    assert not [l for l in lines if l.startswith("b. an explanation for the State determined levels")]
    assert any(l.startswith("The public comment period for the State-determined levels of performance opened on December 5, 2023") for l in lines)
    assert any(l.startswith("The following tables provide a summary description of the baseline") for l in lines)
    assert any(l.startswith("The State of Ohio will use the percentage of Career-Technical Education concentrators") for l in lines)


def test_a_short_heading_that_spells_cte_out_is_not_taken_for_a_prompt():
    """Georgia's block b heads a sub-item `ii. expand access to career-technical education for special populations;`
    (the Guide prints `CTE`): nine words, too few to tell a retyped prompt from the state's own heading."""
    assert "ii. expand access to career-technical education for special populations;" in lines_of("ga-perkins-plan-b")


def test_a_prompt_of_another_block_pasted_into_the_answer_is_dropped():
    """Pennsylvania's block c (fiscal responsibility) pastes the Guide's block d prompts (`(1) Identify and include at least
    one (1) of the following indicators ...`, `(5) Describe the procedure ...`, Text Box 7's list) into its answer. The portal
    prints block c's own prompt only, so the reader compares a block with the prompts every held portal page prints."""
    lines = lines_of("pa-perkins-plan-c")
    for opening in ("(1) Identify and include at least one (1) of the following indicators", "(A) the percentage of CTE concentrators",
                    "(5) Describe the procedure the eligible agency adopted", "(8) Describe how the eligible agency will address disparities"):
        assert not [l for l in lines if l.startswith(opening)], opening
    # Pennsylvania's own words about the fiscal answer stay
    assert any(l.startswith("Steel Center for Career and Technical Education |") for l in lines)


def test_the_guide_prompts_the_reader_knows_are_the_ones_the_held_portal_pages_print():
    """`src/plan_guide_prompts.txt` is not typed: it is every block of the Guide's prompt that a held portal page prints apart
    from the answer (`div.plan-description`) at five words or more, as `dol_portal._segments` reads them. A page re-fetched with a
    new prompt fails here until the file is written again (`dol_portal.write_guide_prompts()`)."""
    pages = [p.read_bytes() for p in sorted(SNAPSHOTS.glob("*.html")) if b"plan-description" in p.read_bytes()]
    assert pages
    assert dol_portal.guide_prompts_from(pages) == dol_portal.GUIDE_PROMPTS
    assert len(dol_portal.GUIDE_PROMPTS) > 100


def test_a_paragraph_whose_every_sentence_is_a_sentence_of_the_prompt_is_dropped_though_the_state_added_one():
    """Pennsylvania's block b pastes the Guide's item G with a sentence of its own making inserted: `See Text Box 3 for the
    requirements of the comprehensive local needs assessment` where the Guide prints `Text Box 5` (the state wrote both). Each
    sentence is a sentence of the Guide's prompt, as near as the state's retyping left it; the state's `See Appendix D.` after it stays."""
    lines = lines_of("pa-perkins-plan-b")
    assert not [l for l in lines if l.startswith("G. Include a copy of the comprehensive local needs assessment")]
    assert "See Appendix D." in lines
    assert "See Appendix C for the Postsecondary Local Application template." in lines


_LIFTED = {"oh-perkins-plan-d": "ohio", "pa-perkins-plan-b": "pennsylvania"}
_RESERVE_FUNDS = "If the eligible agency will award reserve funds to eligible recipients under section 112(c) of Perkins V"


def test_pennsylvania_block_c_still_carries_the_reserve_funds_prompt_so_it_stays_a_stub():
    """No portal page prints the Guide's section 112(c) reserve-funds prompt, so the filter cannot match it; Pennsylvania's block c
    holds it as `8. If the eligible agency will award ...` (italic paragraph, then the state's answer). The block stays a stub
    until the owner decides what is done with that prompt (it is also in sd, tx, va block c and three held documents)."""
    root = Path(__file__).resolve().parent.parent
    assert any(l.startswith("8. " + _RESERVE_FUNDS) for l in lines_of("pa-perkins-plan-c"))
    entry = next(s for s in yaml.safe_load((root / "_meta" / "sources" / "pennsylvania.yml").read_text(encoding="utf-8"))["sources"]
                 if s["id"] == "pa-perkins-plan-c")
    assert entry.get("stub") is True
    assert "112(c)" in entry["stub_reason"] and "(d) Accountability for Results" in entry["stub_reason"]
    assert not (root / "perkins-plans" / "pennsylvania" / "pa-perkins-plan-c.md").exists()


@pytest.mark.parametrize("sid", sorted(_LIFTED))
def test_a_lifted_block_holds_no_reserve_funds_prompt(sid):
    """The independent check below measures only against prompts a portal page prints; this one names a Guide prompt none prints."""
    assert not [l for l in lines_of(sid) if _RESERVE_FUNDS in l]


@pytest.mark.parametrize("sid", sorted(_LIFTED))
def test_a_block_the_reader_now_reads_clean_is_a_document_and_holds_no_long_run_of_the_guides_words(sid):
    """The two blocks (#97) that held back only for retyped or other-block prompts are documents. Checked apart from the filter's own
    rules: no line of the text has a run of 25 words or more in common with the prompts the held portal pages print (the largest
    run left is 24 words, Ohio's `Note: Each eligible recipient shall agree ...`, which quotes the statute's Text Box 8 in the state's
    own paragraph; a pasted prompt is 20 to 160 words and was found at its whole length)."""
    import difflib
    import re
    root = Path(__file__).resolve().parent.parent
    state = _LIFTED[sid]
    entry = next(s for s in yaml.safe_load((root / "_meta" / "sources" / f"{state}.yml").read_text(encoding="utf-8"))["sources"] if s["id"] == sid)
    assert not entry.get("stub") and (root / "perkins-plans" / state / f"{sid}.md").is_file()
    short = lambda words: re.sub(r"\bcareer (?:and )?technical education\b", "cte", " ".join(words)).split()
    guide = short(" ".join(dol_portal.GUIDE_PROMPTS).split())
    for line in dol_portal.portal_to_text(page(sid), dol_portal.OverlapPrompt()).splitlines():
        words = short(dol_portal._words(line))
        if len(words) >= 25:
            run = max(b.size for b in difflib.SequenceMatcher(None, words, guide, autojunk=False).get_matching_blocks())
            assert run < 25, line
